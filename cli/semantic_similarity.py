"""Console-script entry for `semantic-similarity`.

Thin shim — argparse + business logic live in eval.semantic_similarity.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`semantic-similarity ...` after `pip install -e .`. The module remains runnable via
`python -m eval.semantic_similarity` as a fallback.
"""

from eval.semantic_similarity import main

if __name__ == "__main__":
    raise SystemExit(main())
