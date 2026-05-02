#!/usr/bin/env bash
# adaptive_launch.sh — throughput-aware parallel launcher.
#
# Given a long-running process (whose progress is visible via lines appended
# to a log file), measure its baseline throughput, launch a *second* process
# in parallel, then re-measure to decide whether parallelism wins or hurts.
# Auto-kills the second process if it slows the first by too much.
#
# Useful when a long job shares a contended resource (a GPU, an integrated
# accelerator, a memory-bandwidth-limited bus, a disk, an external service)
# whose headroom for parallelism isn't visible via standard CPU% metrics.
# The decision is made on observed *throughput delta* of the watched
# process, not on system utilisation. Hardware-agnostic by design — works
# on any platform with bash + grep + awk + sleep + kill (Linux / macOS /
# WSL / BSD / containers).
#
# Concept of "throughput": any line in the watched log that matches the
# user-supplied regex counts as one unit of progress. The script counts
# matches in a baseline window, then in a stressed window after launching
# the parallel process, and computes the percentage slowdown of the
# watched process. The line-counting approach is platform-neutral —
# don't need GPU/CPU instrumentation, sudo, or vendor SDKs.
#
# Usage:
#   adaptive_launch.sh \
#     --watch-log FILE \
#     [--watch-pattern REGEX] \
#     [--baseline-window 300] \
#     [--observation-window 600] \
#     [--keep-threshold 25] \
#     [--kill-threshold 45] \
#     --launch "shell command to run in background"
#
# Generic example — any line-emitting watched process:
#   adaptive_launch.sh \
#     --watch-log logs/training_run.log \
#     --watch-pattern '^step [0-9]+: loss=' \
#     --baseline-window 300 --observation-window 600 \
#     --keep-threshold 25 --kill-threshold 45 \
#     --launch "python second_job.py --output secondary"
#
# Exit codes:
#   0  — second process kept (slowdown below keep-threshold OR in [keep, kill])
#   1  — second process killed (slowdown above kill-threshold)
#   2  — invalid usage / setup error
#   3  — watched process emitted no progress markers in baseline window
#         (cannot measure rate; second process not launched)
#
# Choosing thresholds:
#   keep-threshold:  slowdown below which parallelism is clearly winning.
#                    Default 25 — i.e. if runner-1 slows ≤ 25%, the combined
#                    throughput (1 + 0.75 = 1.75×) beats sequential.
#   kill-threshold:  slowdown above which parallelism is clearly losing.
#                    Default 45 — i.e. if runner-1 slows > 45%, the combined
#                    throughput (1 + 0.55 = 1.55×) is still > 1× but rapidly
#                    headed toward break-even on the next iteration.
#
# Caveats:
#   - Don't try to scale beyond two parallel processes for shared-accelerator
#     work; diminishing returns kick in quickly and a third process often
#     reduces total throughput below the two-process value.
#   - The watched log MUST be append-only (or at least monotonically growing)
#     for the count_matches delta to be meaningful.
#   - If the watched process changes its log file mid-run (e.g. rotates),
#     the baseline and stressed counts won't be comparable.

set -euo pipefail

# ----------------------------------------------------------------------------
# Defaults
# ----------------------------------------------------------------------------

WATCH_LOG=""
WATCH_PATTERN="."   # default: count any non-blank line
BASELINE_WINDOW=300
OBSERVATION_WINDOW=600
KEEP_THRESHOLD=25
KILL_THRESHOLD=45
LAUNCH_CMD=""
LAUNCH_LOG=""

usage() {
  sed -n '1,40p' "$0" | grep '^#' | cut -c3-
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --watch-log)           WATCH_LOG="$2"; shift 2 ;;
    --watch-pattern)       WATCH_PATTERN="$2"; shift 2 ;;
    --baseline-window)     BASELINE_WINDOW="$2"; shift 2 ;;
    --observation-window)  OBSERVATION_WINDOW="$2"; shift 2 ;;
    --keep-threshold)      KEEP_THRESHOLD="$2"; shift 2 ;;
    --kill-threshold)      KILL_THRESHOLD="$2"; shift 2 ;;
    --launch)              LAUNCH_CMD="$2"; shift 2 ;;
    --launch-log)          LAUNCH_LOG="$2"; shift 2 ;;
    -h|--help)             usage ;;
    *) echo "ERROR: unknown arg '$1'" >&2; usage ;;
  esac
done

# ----------------------------------------------------------------------------
# Validate
# ----------------------------------------------------------------------------

[[ -z "$WATCH_LOG"   ]] && { echo "ERROR: --watch-log required" >&2; exit 2; }
[[ -z "$LAUNCH_CMD"  ]] && { echo "ERROR: --launch required" >&2; exit 2; }
[[ ! -f "$WATCH_LOG" ]] && { echo "ERROR: --watch-log file does not exist: $WATCH_LOG" >&2; exit 2; }
if [[ "$KEEP_THRESHOLD" -ge "$KILL_THRESHOLD" ]]; then
  echo "ERROR: --keep-threshold ($KEEP_THRESHOLD) must be < --kill-threshold ($KILL_THRESHOLD)" >&2
  exit 2
fi

LAUNCH_LOG="${LAUNCH_LOG:-logs/adaptive_launch_$(date +%Y%m%d_%H%M%S).log}"
mkdir -p "$(dirname "$LAUNCH_LOG")"

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------

count_matches() {
  # Count progress-marker lines in the watched log. `grep -c` exits 1 when
  # zero matches found — capture the count, default to 0 on either grep
  # error or zero-match exit. Avoids the "0\n0" bug that breaks $((..))
  # arithmetic on `grep -cE … || echo 0` style.
  local count
  count=$(grep -cE "$WATCH_PATTERN" "$WATCH_LOG" 2>/dev/null) || count=0
  echo "${count:-0}"
}

ts() { date '+%H:%M:%S'; }

# ----------------------------------------------------------------------------
# Phase 1 — Baseline (existing process only)
# ----------------------------------------------------------------------------

echo "[$(ts)] adaptive_launch.sh"
echo "  watch-log:           $WATCH_LOG"
echo "  watch-pattern:       $WATCH_PATTERN"
echo "  baseline-window:     ${BASELINE_WINDOW}s"
echo "  observation-window:  ${OBSERVATION_WINDOW}s"
echo "  keep-threshold:      ${KEEP_THRESHOLD}%"
echo "  kill-threshold:      ${KILL_THRESHOLD}%"
echo "  launch:              $LAUNCH_CMD"
echo

echo "[$(ts)] Phase 1 — measuring baseline throughput (${BASELINE_WINDOW}s)..."
BASELINE_START=$(count_matches)
sleep "$BASELINE_WINDOW"
BASELINE_END=$(count_matches)
BASELINE_DELTA=$(( BASELINE_END - BASELINE_START ))
BASELINE_RATE=$(awk -v d="$BASELINE_DELTA" -v w="$BASELINE_WINDOW" \
  'BEGIN { printf "%.4f", d/w }')
echo "  baseline:  $BASELINE_DELTA matches in ${BASELINE_WINDOW}s = ${BASELINE_RATE} matches/s"

if [[ "$BASELINE_DELTA" -eq 0 ]]; then
  echo "[$(ts)] FAIL — watched process emitted no progress markers in baseline window."
  echo "        Refusing to launch parallel process (cannot measure slowdown)."
  exit 3
fi

# ----------------------------------------------------------------------------
# Phase 2 — Launch parallel process
# ----------------------------------------------------------------------------

echo
echo "[$(ts)] Phase 2 — launching parallel process"
echo "  log: $LAUNCH_LOG"
nohup bash -c "$LAUNCH_CMD" > "$LAUNCH_LOG" 2>&1 &
LAUNCH_PID=$!
echo "  PID=$LAUNCH_PID"

# ----------------------------------------------------------------------------
# Phase 3 — Stressed measurement
# ----------------------------------------------------------------------------

echo
echo "[$(ts)] Phase 3 — measuring stressed throughput (${OBSERVATION_WINDOW}s)..."
STRESSED_START=$(count_matches)
sleep "$OBSERVATION_WINDOW"
STRESSED_END=$(count_matches)
STRESSED_DELTA=$(( STRESSED_END - STRESSED_START ))
STRESSED_RATE=$(awk -v d="$STRESSED_DELTA" -v w="$OBSERVATION_WINDOW" \
  'BEGIN { printf "%.4f", d/w }')
echo "  stressed:  $STRESSED_DELTA matches in ${OBSERVATION_WINDOW}s = ${STRESSED_RATE} matches/s"

# ----------------------------------------------------------------------------
# Phase 4 — Decide
# ----------------------------------------------------------------------------

SLOWDOWN_PCT=$(awk -v b="$BASELINE_RATE" -v s="$STRESSED_RATE" \
  'BEGIN { if (b > 0) printf "%.2f", (1 - s/b) * 100; else printf "0" }')

echo
echo "[$(ts)] Phase 4 — decision"
echo "  baseline:  ${BASELINE_RATE} matches/s"
echo "  stressed:  ${STRESSED_RATE} matches/s"
echo "  slowdown:  ${SLOWDOWN_PCT}%"
echo "  keep ≤ ${KEEP_THRESHOLD}%  ·  marginal in (${KEEP_THRESHOLD}, ${KILL_THRESHOLD})  ·  kill ≥ ${KILL_THRESHOLD}%"

# Numeric comparison via awk (portable across BSD/GNU)
DECISION=$(awk -v s="$SLOWDOWN_PCT" -v keep="$KEEP_THRESHOLD" -v kill="$KILL_THRESHOLD" \
  'BEGIN {
    if (s+0 >= kill+0) print "KILL"
    else if (s+0 <= keep+0) print "KEEP"
    else print "MARGINAL"
  }')

case "$DECISION" in
  KEEP)
    echo "[$(ts)] DECISION: KEEP — parallel process kept (PID=$LAUNCH_PID)"
    echo "  The original watched process is not suffering meaningfully."
    echo "  Combined throughput is above sequential. Do not exceed two."
    exit 0
    ;;
  MARGINAL)
    echo "[$(ts)] DECISION: KEEP (marginal) — parallel process kept"
    echo "  Slowdown in the marginal zone; combined throughput is only"
    echo "  modestly above sequential. Do NOT launch a third process."
    exit 0
    ;;
  KILL)
    echo "[$(ts)] DECISION: KILL — slowdown exceeds kill-threshold; killing PID=$LAUNCH_PID"
    if kill -0 "$LAUNCH_PID" 2>/dev/null; then
      kill "$LAUNCH_PID"
      sleep 2
      kill -0 "$LAUNCH_PID" 2>/dev/null && kill -9 "$LAUNCH_PID" 2>/dev/null || true
    fi
    echo "  Killed. Sequential mode preserves higher throughput."
    exit 1
    ;;
esac
