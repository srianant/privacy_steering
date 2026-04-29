"""Console-script entry for `extract-vectors`.

Thin shim — argparse + business logic live in pipelines.extract_vectors.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`extract-vectors ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.extract_vectors` (and historically `python src/...`) as a fallback path.
"""

from pipelines.extract_vectors import main

if __name__ == "__main__":
    raise SystemExit(main())
