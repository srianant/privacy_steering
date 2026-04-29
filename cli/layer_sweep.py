"""Console-script entry for `layer-sweep`.

Thin shim — argparse + business logic live in pipelines.layer_sweep.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`layer-sweep ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.layer_sweep` (and historically `python src/...`) as a fallback path.
"""

from pipelines.layer_sweep import main

if __name__ == "__main__":
    raise SystemExit(main())
