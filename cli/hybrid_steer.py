"""Console-script entry for `hybrid-steer`.

Thin shim — argparse + business logic live in pipelines.hybrid_steer.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`hybrid-steer ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.hybrid_steer` (and historically `python src/...`) as a fallback path.
"""

from pipelines.hybrid_steer import main

if __name__ == "__main__":
    raise SystemExit(main())
