"""Console-script entry for `sanity-check`.

Thin shim — argparse + business logic live in pipelines.sanity_check.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`sanity-check ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.sanity_check` (and historically `python src/...`) as a fallback path.
"""

from pipelines.sanity_check import main

if __name__ == "__main__":
    raise SystemExit(main())
