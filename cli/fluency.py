"""Console-script entry for `fluency`.

Thin shim — argparse + business logic live in eval.fluency.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`fluency ...` after `pip install -e .`. The module remains runnable via
`python -m eval.fluency` as a fallback.
"""

from eval.fluency import main

if __name__ == "__main__":
    raise SystemExit(main())
