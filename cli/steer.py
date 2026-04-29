"""Console-script entry for `steer`.

Thin shim — argparse + business logic live in pipelines.steer.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`steer ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.steer` (and historically `python src/...`) as a fallback path.
"""

from pipelines.steer import main

if __name__ == "__main__":
    raise SystemExit(main())
