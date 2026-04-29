"""Console-script entry for `eda`.

Thin shim — argparse + business logic live in pipelines.eda.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`eda ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.eda` (and historically `python src/...`) as a fallback path.
"""

from pipelines.eda import main

if __name__ == "__main__":
    raise SystemExit(main())
