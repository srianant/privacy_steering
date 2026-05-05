"""Console-script entry for `prompt-diversity`.

Thin shim — argparse + business logic live in eval.prompt_diversity.main(). The
module remains runnable via `python -m eval.prompt_diversity` as a fallback path.
"""

from eval.prompt_diversity import main

if __name__ == "__main__":
    raise SystemExit(main())
