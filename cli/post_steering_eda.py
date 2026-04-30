"""Console-script entry for `post-steering-eda`.

Thin shim — argparse + business logic live in pipelines.post_steering_eda.main().
Exposed as a setuptools console_script in pyproject.toml so it's invocable as
`post-steering-eda ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.post_steering_eda` (and historically `python src/...`) as a fallback path.
"""

from pipelines.post_steering_eda import main

if __name__ == "__main__":
    raise SystemExit(main())
