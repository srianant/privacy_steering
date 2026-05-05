"""Console-script entry for `negative-steering`.

Thin shim — argparse + business logic live in eval.negative_steering.main(). The
module remains runnable via `python -m eval.negative_steering` as a fallback path.
"""

from eval.negative_steering import main

if __name__ == "__main__":
    raise SystemExit(main())
