"""Cross-model ULL communication test between Nemotron versions.

This script tests cross-model communication between different Nemotron versions
using the ULL framework for symbol exchange and disagreement resolution.

Usage:
    python scripts/cross_model_test.py --api-key YOUR_KEY --output cross_model_results.json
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
class ModelResponse:
    """Response from a model query."""
    model: str
    content: str
    usage: dict[str, int] = field(default_factory=dict)
    latency_ms: float = 0.0
    raw: dict = field(default_factory=dict)


class CrossModelTester:
    """Tests cross-model ULL communication between Nemotron versions."""

    def __init__(self, client: 'OpenRouterClient'):
        self.client = client
        self.results: list[dict] = []

    def test_symbol_exchange(
        self,
        model_a: str,
        model_b: str,
        symbol_id: str,
        version: str,
        tree_path: str,
        basis: str,
        formula: str,
        components: list[str],
        provenance: str,
        confidence: float,
    ) -> dict:
        """Test symbol exchange between two models."""
        print(f"\n[CROSS] Testing {symbol_id} exchange: {model_a} <-> {model_b}")
        
        # Query model A
        print(f"  Querying {model_a}...")
        resp_a = self.client.query_ull_symbol(
            model=model_a,
            symbol_id=symbol_id,
            version=version,
            tree_path=tree_path,
            basis=basis,
            formula=formula,
            components=components,
            provenance=provenance,
            confidence=confidence,
        )
        
        # Query model B
        print(f"  Querying {model_b}...")
        resp_b = self.client.query_ull_symbol(
            model=model_b,
            symbol_id=symbol_id,
            version=version,
            tree_path=tree_path,
            basis=basis,
            formula=formula,
            components=components,
            provenance=provenance,
            confidence=confidence,
        )
        
        # Analyze responses
        result = {
            "symbol_id": symbol_id,
            "model_a": model_a,
            "model_b": model_b,
            "response_a": resp_a.content,
            "response_b": resp_b.content,
            "latency_a_ms": resp_a.latency_ms,
            "latency_b_ms": resp_b.latency_ms,
            "tokens_a": resp_a.usage.get("total_tokens", 0),
            "tokens_b": resp_b.usage.get("total_tokens", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        
        self.results.append(result)
        return result

    def test_disagreement_resolution(
        self,
        model_a: str,
        model_b: str,
        symbol_id: str,
        version_a: str,
        version_b: str,
        tree_path: str,
        basis: str,
        formula: str,
        components: list[str],
        provenance: str,
        confidence: float,
    ) -> dict:
        """Test disagreement resolution between two models on a symbol."""
        print(f"\n[DISAGREEMENT] Testing {symbol_id} resolution: {model_a} (v{version_a}) vs {model_b} (v{version_b})")
        
        # Query both models
        resp_a = self.client.query_ull_symbol(
            model=model_a,
            symbol_id=symbol_id,
            version=version_a,
            tree_path=tree_path,
            basis=basis,
            formula=formula,
            components=components,
            provenance=provenance,
            confidence=confidence,
        )
        
        resp_b = self.client.query_ull_symbol(
            model=model_b,
            symbol_id=symbol_id,
            version=version_b,
            tree_path=tree_path,
            basis=basis,
            formula=formula,
            components=components,
            provenance=provenance,
            confidence=confidence,
        )
        
        result = {
            "symbol_id": symbol_id,
            "model_a": model_a,
            "model_b": model_b,
            "version_a": version_a,
            "version_b": version_b,
            "response_a": resp_a.content,
            "response_b": resp_b.content,
            "latency_a_ms": resp_a.latency_ms,
            "latency_b_ms": resp_b.latency_ms,
            "tokens_a": resp_a.usage.get("total_tokens", 0),
            "tokens_b": resp_b.usage.get("total_tokens", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        
        self.results.append(result)
        return result

    def save_results(self, filepath: str) -> None:
        """Save test results to JSON file."""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description="Cross-model ULL communication test")
    parser.add_argument("--api-key", help="OpenRouter API key (or set OPENROUTER_API_KEY env var)")
    parser.add_argument("--model-a", default="nvidia/nemotron-3-ultra-550b-a55b", help="Model A ID")
    parser.add_argument("--model-b", default="meta-llama/llama-3.2-3b-instruct:free", help="Model B ID")
    parser.add_argument("--symbol", default="GRAVITY", help="ULL symbol to test")
    parser.add_argument("--output", default="cross_model_results.json", help="Output JSON file")
    args = parser.parse_args()
    
    api_key = args.api_key or os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ No OpenRouter API key provided. Set OPENROUTER_API_KEY env var or use --api-key")
        print("Get a free key at https://openrouter.ai/keys")
        return 1
    
    client = OpenRouterClient(api_key=api_key)
    tester = CrossModelTester(client)
    
    print(f"[CROSS] Testing cross-model communication: {args.model_a} <-> {args.model_b}")
    print(f"  Symbol: {args.symbol}")
    
    # Test GRAVITY symbol exchange
    result = tester.test_symbol_exchange(
        model_a=args.model_a,
        model_b=args.model_b,
        symbol_id=args.symbol,
        version="v3.2",
        tree_path="LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
        basis="Newton's law of universal gravitation",
        formula="F = G(m1*m2/r^2)",
        components=["MASS", "DISTANCE", "G_CONSTANT"],
        provenance="Physics training corpus, Newton's Principia",
        confidence=0.94,
    )
    
    print(f"  [OK] Symbol exchange completed")
    print(f"  Model A latency: {result['latency_a_ms']:.0f}ms, tokens: {result['tokens_a']}")
    print(f"  Model B latency: {result['latency_b_ms']:.0f}ms, tokens: {result['tokens_b']}")
    
    # Test QUANTUM_GRAVITY disagreement resolution
    print(f"\n[DISAGREEMENT] Testing QUANTUM_GRAVITY resolution...")
    disagreement = tester.test_disagreement_resolution(
        model_a=args.model_a,
        model_b=args.model_b,
        symbol_id="QUANTUM_GRAVITY",
        version_a="v1.0",
        version_b="v2.8",
        tree_path="LOGIC/MATHEMATICS/PHYSICS/QUANTUM_GRAVITY",
        basis="Quantum theory of gravity",
        formula="Unknown - no complete theory exists",
        components=["QUANTUM_MECHANICS", "GENERAL_RELATIVITY", "PLANCK_SCALE"],
        provenance="Theoretical physics research",
        confidence=0.15,
    )
    
    print(f"  [OK] Disagreement resolution test completed")
    
    # Save results
    tester.save_results(args.output)
    print(f"\n[SAVE] Results saved to {args.output}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())