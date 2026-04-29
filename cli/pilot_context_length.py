"""Console-script entry for `pilot-context-length`.

Thin shim — argparse + business logic live in pipelines.pilot_context_length.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`pilot-context-length ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.pilot_context_length` (and historically `python src/...`) as a fallback path.
"""

from pipelines.pilot_context_length import main

if __name__ == "__main__":
    raise SystemExit(main())
