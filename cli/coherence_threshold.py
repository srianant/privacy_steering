"""Console-script entry for `coherence-threshold`.

Thin shim — argparse + business logic live in eval.coherence_threshold.main(). The
module remains runnable via `python -m eval.coherence_threshold` as a fallback path.
"""

from eval.coherence_threshold import main

if __name__ == "__main__":
    raise SystemExit(main())
