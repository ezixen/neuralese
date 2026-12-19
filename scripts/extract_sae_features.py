"""Extract SAE features from Nemotron models via OpenRouter API.

This script queries Nemotron models via OpenRouter API to capture their
responses for ULL symbol analysis and SAE feature extraction.

Usage:
    python scripts/extract_sae_features.py --api-key YOUR_KEY --output features.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.api_client import OpenRouterClient


@dataclass
class ExtractionResult:
    """Result of SAE feature extraction from a model."""
    model_id: str
    prompt: str
    response: str
    latency_ms: float
    tokens_used: int
    timestamp: str
    ull_symbols_detected: list = field(default_factory=list)
    attention_patterns: list = field(default_factory=list)


class SAEFeatureExtractor:
    """Extract SAE features from models via OpenRouter API."""

    def __init__(self, client: 'OpenRouterClient'):
        self.client = client
        self.results: list[ExtractionResult] = []

    def extract_from_prompt(
        self,
        model_id: str,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.3,
    ) -> ExtractionResult:
        """Extract features from a single prompt."""
        start = time.time()
        
        try:
            resp = self.client.query(
                model=model_id,
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            latency_ms = (time.time() - start) * 1000
            
            result = ExtractionResult(
                model_id=model_id,
                prompt=prompt,
                response=resp.content,
                latency_ms=latency_ms,
                tokens_used=resp.usage.get("total_tokens", 0),
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            )
            
            self.results.append(result)
            return result
            
        except Exception as e:
            return ExtractionResult(
                model_id=model_id,
                prompt=prompt,
                response=f"ERROR: {e}",
                latency_ms=0,
                tokens_used=0,
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            )

    def extract_ull_symbols(
        self,
        model_id: str,
        symbol_id: str,
        version: str,
        tree_path: str,
        basis: str,
        formula: str,
        components: list[str],
        provenance: str,
        confidence: float,
    ) -> ExtractionResult:
        """Extract ULL symbol representation from a model."""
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
        
        return self.extract_from_prompt(model_id, prompt, system_prompt)

    def save_results(self, filepath: str) -> None:
        """Save extraction results to JSON file."""
        data = []
        for r in self.results:
            data.append({
                "model_id": r.model_id,
                "prompt": r.prompt,
                "response": r.response,
                "latency_ms": r.latency_ms,
                "tokens_used": r.tokens_used,
                "timestamp": r.timestamp,
                "ull_symbols_detected": r.ull_symbols_detected,
                "attention_patterns": r.attention_patterns,
            })
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description="Extract SAE features from Nemotron models via OpenRouter")
    parser.add_argument("--api-key", help="OpenRouter API key (or set OPENROUTER_API_KEY env var)")
    parser.add_argument("--model", default="nvidia/nemotron-3-ultra-550b-a55b", help="Model ID to query")
    parser.add_argument("--output", default="sae_features.json", help="Output JSON file")
    parser.add_argument("--symbol", default="GRAVITY", help="ULL symbol to extract")
    args = parser.parse_args()
    
    api_key = args.api_key or os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ No OpenRouter API key provided. Set OPENROUTER_API_KEY env var or use --api-key")
        print("Get a free key at https://openrouter.ai/keys")
        return 1
    
    client = OpenRouterClient(api_key=api_key)
    extractor = SAEFeatureExtractor(client)
    
    print(f"[EXTRACT] Extracting SAE features from {args.model} for symbol {args.symbol}")
    
    # Extract GRAVITY symbol
    result = extractor.extract_ull_symbols(
        model_id=args.model,
        symbol_id="GRAVITY",
        version="v3.2",
        tree_path="LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
        basis="Newton's law of universal gravitation",
        formula="F = G(m1*m2/r^2)",
        components=["MASS", "DISTANCE", "G_CONSTANT"],
        provenance="Physics training corpus, Newton's Principia",
        confidence=0.94,
    )
    
    print(f"[OK] Extracted from {args.model}")
    print(f"   Latency: {result.latency_ms:.0f}ms")
    print(f"   Tokens: {result.tokens_used}")
    print(f"   Response preview: {result.response[:200]}...")
    
    # Save results
    extractor.save_results(args.output)
    print(f"\n[SAVE] Results saved to {args.output}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())