"""Console-script entry for `kl-divergence`.

Thin shim — argparse + business logic live in eval.kl_divergence.main(). The
module remains runnable via `python -m eval.kl_divergence` as a fallback path.
"""

from eval.kl_divergence import main

if __name__ == "__main__":
    raise SystemExit(main())
