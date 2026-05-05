"""Console-script entry for `failure-taxonomy`.

Thin shim — argparse + business logic live in eval.failure_taxonomy.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`failure-taxonomy ...` after `pip install -e .`. The module remains runnable via
`python -m eval.failure_taxonomy` as a fallback.
"""

from eval.failure_taxonomy import main

if __name__ == "__main__":
    raise SystemExit(main())
