"""Console-script entry for `vector-quality-check`.

Thin shim — argparse + business logic live in pipelines.vector_quality_check.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`vector-quality-check ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.vector_quality_check` (and historically `python src/...`) as a fallback path.
"""

from pipelines.vector_quality_check import main

if __name__ == "__main__":
    raise SystemExit(main())
