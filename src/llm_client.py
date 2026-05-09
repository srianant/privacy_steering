"""Provider-agnostic chat client loaded from config/llm.toml.

Generator scripts call get_client().chat(user=..., system=..., max_tokens=...)
and receive ChatResponse(text, usage, model). Switching vendors is a config edit.

Supported providers: anthropic, openai, local (mlx-lm). SDKs are imported lazily,
so only the selected provider's package needs to be installed.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

CONFIG_PATH = ROOT / "config" / "llm.toml"


@dataclass
class Usage:
    """Token counts returned by the provider. For local models, output_tokens
    is approximate (re-tokenised from the generated string)."""

    input_tokens: int
    output_tokens: int


@dataclass
class ChatResponse:
    """Normalised response across providers. `model` is the server-reported
    model id (e.g. the pinned version an alias resolved to)."""

    text: str
    usage: Usage
    model: str


class LLMClient:
    """Provider-agnostic interface. Subclasses implement chat()."""

    def chat(self, *, user: str, system: str | None = None, max_tokens: int = 4096) -> ChatResponse:
        raise NotImplementedError


class AnthropicClient(LLMClient):
    """Anthropic Messages API wrapper. Reads key from the env var named by api_key_env."""

    def __init__(self, model: str, api_key_env: str = "ANTHROPIC_API_KEY") -> None:
        import anthropic

        key = os.environ.get(api_key_env, "")
        if len(key) < 20:
            raise RuntimeError(f"${api_key_env} missing or invalid")
        self._client = anthropic.Anthropic(api_key=key)
        self._model = model

    def chat(self, *, user: str, system: str | None = None, max_tokens: int = 4096) -> ChatResponse:
        """Single-turn chat. system is passed as top-level `system` per Anthropic API."""
        kwargs = {"model": self._model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": user}]}
        if system:
            kwargs["system"] = system
        r = self._client.messages.create(**kwargs)
        # Empty content blocks happen rarely (e.g. content-filter trigger or
        # tool-only stops); return empty text rather than IndexError.
        text = r.content[0].text if r.content else ""
        return ChatResponse(
            text=text,
            usage=Usage(r.usage.input_tokens, r.usage.output_tokens),
            model=r.model,
        )


class OpenAIClient(LLMClient):
    """OpenAI Chat Completions API wrapper."""

    def __init__(self, model: str, api_key_env: str = "OPENAI_API_KEY") -> None:
        import openai

        key = os.environ.get(api_key_env, "")
        if len(key) < 20:
            raise RuntimeError(f"${api_key_env} missing or invalid")
        self._client = openai.OpenAI(api_key=key)
        self._model = model

    def chat(self, *, user: str, system: str | None = None, max_tokens: int = 4096) -> ChatResponse:
        """Single-turn chat. system injected as a leading role=system message."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user})
        r = self._client.chat.completions.create(model=self._model, max_tokens=max_tokens, messages=messages)
        return ChatResponse(
            text=r.choices[0].message.content or "",
            usage=Usage(r.usage.prompt_tokens, r.usage.completion_tokens),
            model=r.model,
        )


class LocalMLXClient(LLMClient):
    """Local Apple Silicon inference via mlx-lm. Required for workloads under
    PhysioNet / MIMIC DUA that forbid sending data to external APIs."""

    def __init__(self, model: str) -> None:
        from mlx_lm import generate, load

        self._model_id = model
        self._model, self._tokenizer = load(model)
        self._generate = generate

    def chat(self, *, user: str, system: str | None = None, max_tokens: int = 4096) -> ChatResponse:
        """Applies the model's chat template then calls mlx_lm.generate.
        Token counts are re-encoded from strings (not exposed by mlx-lm)."""
        msgs = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": user})
        prompt = self._tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        out = self._generate(self._model, self._tokenizer, prompt=prompt, max_tokens=max_tokens, verbose=False)
        text = out[len(prompt):] if isinstance(out, str) and out.startswith(prompt) else out
        n_in = len(self._tokenizer.encode(prompt))
        n_out = len(self._tokenizer.encode(text))
        return ChatResponse(text=text, usage=Usage(n_in, n_out), model=self._model_id)


def load_config(path: Path | str | None = None) -> dict:
    """Read config/llm.toml (or a caller-supplied path) via stdlib tomllib."""
    p = Path(path) if isinstance(path, str) else (path or CONFIG_PATH)
    with p.open("rb") as f:
        return tomllib.load(f)


class LicenseViolationError(RuntimeError):
    """Raised when a caller asks for a local-only client and the configured
    provider is non-local. Used by datasets whose license forbids sending
    raw text to external API providers (e.g. PhysioNet Credentialed Health
    Data License v1.5 covers MIMIC-IV-Note and Deidentified Medical Text).
    """


def get_client(config_path: Path | None = None,
               *, require_local: bool = False,
               license_context: str | None = None) -> LLMClient:
    """Factory: return the client for the provider named in `provider` field of llm.toml.

    Args:
        config_path: Optional override for the llm.toml path.
        require_local: If True, raise LicenseViolationError when the
            configured provider is anything other than `"local"`. Used by
            data pipelines whose source license forbids external API
            providers — caller MUST pass True when processing
            PhysioNet-credentialed text (MIMIC-IV-Note, Deidentified
            Medical Text), per [docs/LICENSES.md].
        license_context: Optional human-readable name for the license being
            enforced (e.g. "PhysioNet MIMIC-IV-Note v2.2"). Surfaces in the
            error message so the violation is self-documenting in logs.
    """
    cfg = load_config(config_path)
    provider = cfg.get("provider", "anthropic")
    pcfg = cfg.get(provider, {})

    if require_local and provider != "local":
        ctx = f" ({license_context})" if license_context else ""
        raise LicenseViolationError(
            f"Caller required a local LLM provider{ctx}, but config/llm.toml "
            f"specifies provider='{provider}'. The dataset's license forbids "
            f"sending raw text to external providers. Set "
            f"`provider = \"local\"` in config/llm.toml (mlx-lm with a local "
            f"model) before re-running. See docs/LICENSES.md for the policy."
        )

    if provider == "anthropic":
        return AnthropicClient(model=pcfg["model"], api_key_env=pcfg.get("api_key_env", "ANTHROPIC_API_KEY"))
    if provider == "openai":
        return OpenAIClient(model=pcfg["model"], api_key_env=pcfg.get("api_key_env", "OPENAI_API_KEY"))
    if provider == "local":
        return LocalMLXClient(model=pcfg["model"])
    raise ValueError(f"Unknown provider: {provider}")
