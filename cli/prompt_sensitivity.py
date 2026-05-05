"""Console-script entry for `prompt-sensitivity`.

Thin shim — argparse + business logic live in eval.prompt_sensitivity.main(). The
module remains runnable via `python -m eval.prompt_sensitivity` as a fallback path.
"""

from eval.prompt_sensitivity import main

if __name__ == "__main__":
    raise SystemExit(main())
