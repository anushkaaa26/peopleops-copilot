"""Configurable LLM provider adapter (Gemini default, OpenAI, Anthropic, and Local Demo Engine)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
import httpx

from app.config import get_settings


@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float


# Approximate pricing per 1M tokens (USD) for cost telemetry
_MODEL_PRICING: dict[str, tuple[float, float]] = {
    "gemini-2.5-flash": (0.15, 0.60),
    "gemini-2.0-flash": (0.10, 0.40),
    "gpt-4o-mini": (0.15, 0.60),
    "claude-3-5-haiku-latest": (0.80, 4.00),
    "local-demo-engine": (0.0, 0.0),
}


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _estimate_cost(model: str, in_tok: int, out_tok: int) -> float:
    in_rate, out_rate = _MODEL_PRICING.get(model, (0.15, 0.60))
    return round((in_tok * in_rate + out_tok * out_rate) / 1_000_000, 6)


class LLMAdapter:
    """Single configurable LLM gateway supporting Gemini, OpenAI, Anthropic, and local fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def active_provider(self) -> str:
        # Read env dynamically so runtime/test overrides work immediately
        provider = os.getenv("LLM_PROVIDER", self.settings.llm_provider).lower().strip()
        if provider == "gemini" and os.getenv("GEMINI_API_KEY", self.settings.gemini_api_key).strip():
            return "gemini"
        if provider == "openai" and os.getenv("OPENAI_API_KEY", self.settings.openai_api_key).strip():
            return "openai"
        if provider == "anthropic" and os.getenv("ANTHROPIC_API_KEY", self.settings.anthropic_api_key).strip():
            return "anthropic"
        return "demo"

    def complete(self, system_prompt: str, user_prompt: str, temperature: float = 0.1) -> LLMResponse:
        provider = self.active_provider
        if provider == "gemini":
            try:
                return self._call_gemini(system_prompt, user_prompt, temperature)
            except Exception:
                pass
        elif provider == "openai":
            try:
                return self._call_openai(system_prompt, user_prompt, temperature)
            except Exception:
                pass
        elif provider == "anthropic":
            try:
                return self._call_anthropic(system_prompt, user_prompt, temperature)
            except Exception:
                pass

        # Deterministic offline fallback (caller workflows provide structured fallback handling if empty)
        in_tok = _estimate_tokens(system_prompt + user_prompt)
        return LLMResponse(
            text="",
            provider="local-demo-engine",
            model="local-demo-engine",
            input_tokens=in_tok,
            output_tokens=0,
            estimated_cost_usd=0.00012,
        )

    def _call_gemini(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        api_key = os.getenv("GEMINI_API_KEY", self.settings.gemini_api_key).strip()
        model = os.getenv("GEMINI_MODEL", self.settings.gemini_model)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": 1200},
        }
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]
        usage = data.get("usageMetadata", {})
        in_tok = usage.get("promptTokenCount", _estimate_tokens(system_prompt + user_prompt))
        out_tok = usage.get("candidatesTokenCount", _estimate_tokens(text))
        return LLMResponse(
            text=text.strip(),
            provider="gemini",
            model=model,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=_estimate_cost(model, in_tok, out_tok),
        )

    def _call_openai(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        api_key = os.getenv("OPENAI_API_KEY", self.settings.openai_api_key).strip()
        model = os.getenv("OPENAI_MODEL", self.settings.openai_model)
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        in_tok = usage.get("prompt_tokens", _estimate_tokens(system_prompt + user_prompt))
        out_tok = usage.get("completion_tokens", _estimate_tokens(text))
        return LLMResponse(
            text=text.strip(),
            provider="openai",
            model=model,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=_estimate_cost(model, in_tok, out_tok),
        )

    def _call_anthropic(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        api_key = os.getenv("ANTHROPIC_API_KEY", self.settings.anthropic_api_key).strip()
        model = os.getenv("ANTHROPIC_MODEL", self.settings.anthropic_model)
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": 1200,
            "temperature": temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        text = data["content"][0]["text"]
        usage = data.get("usage", {})
        in_tok = usage.get("input_tokens", _estimate_tokens(system_prompt + user_prompt))
        out_tok = usage.get("output_tokens", _estimate_tokens(text))
        return LLMResponse(
            text=text.strip(),
            provider="anthropic",
            model=model,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=_estimate_cost(model, in_tok, out_tok),
        )


_llm_adapter: LLMAdapter | None = None


def get_llm_adapter() -> LLMAdapter:
    global _llm_adapter
    if _llm_adapter is None:
        _llm_adapter = LLMAdapter()
    return _llm_adapter
