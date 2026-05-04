"""Console-script entry for `sae-feature-ablation`.

Thin shim — argparse + business logic live in sae.feature_ablation.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`sae-feature-ablation ...` after `pip install -e .`. The module remains runnable via
`python -m sae.feature_ablation` as a fallback.
"""

from sae.feature_ablation import main

if __name__ == "__main__":
    raise SystemExit(main())
