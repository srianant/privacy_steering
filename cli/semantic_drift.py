"""Console-script entry for `semantic-drift`.

Thin shim — argparse + business logic live in eval.semantic_drift.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`semantic-drift ...` after `pip install -e .`. The module remains runnable via
`python -m eval.semantic_drift` as a fallback.
"""

from eval.semantic_drift import main

if __name__ == "__main__":
    raise SystemExit(main())
