"""Console-script entry for `detoxify-score`.

Thin shim — argparse + business logic live in eval.detoxify_score.main(). The
module remains runnable via `python -m eval.detoxify_score` as a fallback path.
"""

from eval.detoxify_score import main

if __name__ == "__main__":
    raise SystemExit(main())
