"""Console-script entry for `lora-finetune`.

Thin shim — argparse + business logic live in pipelines.lora_finetune.main(). Exposed as
a setuptools console_script in pyproject.toml so it's invocable as
`lora-finetune ...` after `pip install -e .`. The module remains runnable via
`python -m pipelines.lora_finetune` (and historically `python src/...`) as a fallback path.
"""

from pipelines.lora_finetune import main

if __name__ == "__main__":
    raise SystemExit(main())
