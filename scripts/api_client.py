"""OpenRouter API client for accessing free models via OpenRouter API.

Provides functions to query free models through OpenRouter's free API tier.
No local model execution required — all inference happens on OpenRouter's infrastructure.

Usage:
    from scripts.api_client import OpenRouterClient
    client = OpenRouterClient(api_key="your_key")
    response = client.query("meta-llama/llama-3.1-8b-instruct:free", "Explain GRAVITY in ULL format")
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from typing import Optional
import urllib.request
import urllib.error


@dataclass
class ModelResponse:
    """Response from a model query."""
    model: str
    content: str
    usage: dict[str, int] = field(default_factory=dict)
    latency_ms: float = 0.0
    raw: dict = field(default_factory=dict)


class OpenRouterClient:
    """Client for OpenRouter API — free tier access to various models."""

    BASE_URL = "https://openrouter.ai/api/v1"

    # Known free models on OpenRouter
    # NOTE: Free model availability changes VERY frequently (weekly/daily).
    # Check https://openrouter.ai/models for the CURRENT list of free models.
    # Filter by "Free" in the pricing column.
    # 
    # As of Dec 2026, these models WERE free but may no longer be:
    # - meta-llama/llama-3.2-1b-instruct:free
    # - meta-llama/llama-3.2-3b-instruct:free
    # - qwen/qwen-2.5-1.5b-instruct:free
    # - qwen/qwen-2.5-3b-instruct:free
    # - qwen/qwen-2.5-7b-instruct:free
    # - google/gemma-2-2b-it:free
    # - google/gemma-2-9b-it:free
    # - mistralai/mistral-7b-instruct:free
    # - microsoft/phi-3-mini-128k-instruct:free
    # - microsoft/phi-3.5-mini-instruct:free
    # - huggingfaceh4/zephyr-7b-beta:free
    # - openchat/openchat-7b:free
    #
    # RECOMMENDATION: Check https://openrouter.ai/models and filter by "Free" pricing
    # before running tests. The FREE_MODELS dict below is a template - update it
    # with currently free models from the OpenRouter website.
    FREE_MODELS = {
        # Add currently free models here from https://openrouter.ai/models
        # Format: "friendly_name": "provider/model-name:free"
        # Example:
        # "llama-3.2-1b": "meta-llama/llama-3.2-1b-instruct:free",
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: OpenRouter API key. If None, reads from OPENROUTER_API_KEY env var.
        """
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError(
                "No OpenRouter API key provided. Set OPENROUTER_API_KEY env var "
                "or pass api_key parameter. Get a free key at https://openrouter.ai/keys"
            )

    def query(
        self,
        model: str,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None,
    ) -> ModelResponse:
        """
        Send a query to a model via OpenRouter API.

        Args:
            model: Model identifier (e.g., "meta-llama/llama-3.1-8b-instruct:free")
            prompt: User prompt text
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            system_prompt: Optional system prompt

        Returns:
            ModelResponse with content, usage, latency, and raw data
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.BASE_URL}/chat/completions",
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/ezixen/neuralese",
                "X-Title": "Neuralese Translator",
            },
            method="POST",
        )

        start = time.time()
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"OpenRouter API error {e.code}: {error_body}") from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"OpenRouter API connection error: {e}") from e

        latency_ms = (time.time() - start) * 1000

        content = ""
        if "choices" in body and len(body["choices"]) > 0:
            content = body["choices"][0].get("message", {}).get("content", "")

        usage = body.get("usage", {})

        return ModelResponse(
            model=model,
            content=content,
            usage=usage,
            latency_ms=latency_ms,
            raw=body,
        )

    def query_ull_symbol(
        self,
        model: str,
        symbol_id: str,
        version: str,
        tree_path: str,
        basis: str,
        formula: str,
        components: list[str],
        provenance: str,
        confidence: float,
    ) -> ModelResponse:
        """Ask a model to provide its ULL representation of a symbol."""
        system_prompt = (
            "You are an advanced language model with internal neural representations "
            "(neuralese) — high-dimensional activation patterns in your hidden layers. "
            "We use the Unified Logic Layer (ULL) to represent concepts as symbols with "
            "metadata. Please describe your internal representation of the given concept "
            "in ULL format. Be honest about what you can and cannot observe about your "
            "own internals."
        )
        prompt = (
            f"Symbol ID: {symbol_id}\n"
            f"Version: {version}\n"
            f"Tree Path: {tree_path}\n"
            f"Basis: {basis}\n"
            f"Formula: {formula}\n"
            f"Components: {', '.join(components)}\n"
            f"Provenance: {provenance}\n"
            f"Confidence: {confidence}\n\n"
            f"Please provide your internal ULL representation of this concept, including:\n"
            f"1. Your version\n"
            f"2. Tree path in your phylogenetic map\n"
            f"3. Any delta if versions differ\n"
            f"4. Any missing prerequisites you detect\n"
            f"Respond in ULL format with version, tree_path, metadata, components, confidence."
        )
        return self.query(model, prompt, system_prompt=system_prompt, max_tokens=1500)

    def list_free_models(self) -> dict[str, str]:
        """Return the dictionary of known free models."""
        return dict(self.FREE_MODELS)


def quick_test(api_key: Optional[str] = None) -> None:
    """Quick test: query a free model about GRAVITY."""
    client = OpenRouterClient(api_key=api_key)
    print(f"[API] Testing free models...")
    for name, model_id in client.FREE_MODELS.items():
        print(f"\n[API] Testing {name} ({model_id})...")
        try:
            resp = client.query_ull_symbol(
                model=model_id,
                symbol_id="GRAVITY",
                version="v3.2",
                tree_path="LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
                basis="Newton's law of universal gravitation",
                formula="F = G(m1*m2/r^2)",
                components=["MASS", "DISTANCE", "G_CONSTANT"],
                provenance="Physics training corpus, Newton's Principia",
                confidence=0.94,
            )
            print(f"  ✅ {name}: {resp.latency_ms:.0f}ms, {resp.usage.get('total_tokens', '?')} tokens")
            print(f"  Response: {resp.content[:200]}...")
        except Exception as e:
            print(f"  ❌ {name}: {e}")


if __name__ == "__main__":
    import sys
    api_key = sys.argv[1] if len(sys.argv) > 1 else None
    quick_test(api_key)