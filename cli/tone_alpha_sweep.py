"""Console-script entry for `tone-alpha-sweep`.

Thin shim — argparse + business logic live in pipelines.tone_alpha_sweep.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`tone-alpha-sweep ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.tone_alpha_sweep` (and historically `python src/...`) as a fallback path.
"""

from pipelines.tone_alpha_sweep import main

if __name__ == "__main__":
    raise SystemExit(main())
