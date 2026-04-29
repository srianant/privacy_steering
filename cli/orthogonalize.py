"""Console-script entry for `orthogonalize`.

Thin shim — argparse + business logic live in pipelines.orthogonalize.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`orthogonalize ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.orthogonalize` (and historically `python src/...`) as a fallback path.
"""

from pipelines.orthogonalize import main

if __name__ == "__main__":
    raise SystemExit(main())
