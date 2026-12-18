"""Test free OpenRouter models for ULL cross-model communication.

This script tests multiple free OpenRouter models for their ability to:
1. Understand ULL symbols
2. Respond with ULL symbols for given concepts
3. Perform delta analysis between versions
5. Detect missing prerequisites

Usage:
    python scripts/test_free_models.py --api-key YOUR_KEY
    # or set OPENROUTER_API_KEY environment variable

NOTE: Free model availability on OpenRouter changes VERY frequently (daily/weekly).
Before running, check https://openrouter.ai/models and filter by "Free" pricing.
Update FREE_MODELS in scripts/api_client.py with currently free models.
"""

from __future__ import annotations

import argparse
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.api_client import OpenRouterClient, quick_test


def get_models_to_test():
    """Get models to test from OpenRouterClient's FREE_MODELS dict."""
    from scripts.api_client import OpenRouterClient
    client = OpenRouterClient(api_key="dummy")  # Won't be used for listing
    models = list(client.FREE_MODELS.items())
    if not models:
        print("⚠️  No free models configured in api_client.py")
        print("   Please check https://openrouter.ai/models and filter by 'Free' pricing")
        print("   Then update FREE_MODELS in scripts/api_client.py")
        return []
    return models


def test_model_ull_communication(client: 'OpenRouterClient', model_name: str, model_id: str) -> dict:
    """Test a single model's ULL communication capabilities."""
    print(f"\n{'='*60}")
    print(f"Testing {model_name} ({model_id})")
    print(f"{'='*60}")
    
    results = {
        "model_name": model_name,
        "model_id": model_id,
        "success": False,
        "response": "",
        "latency_ms": 0,
        "tokens": 0,
        "understands_ull": False,
        "provides_version": False,
        "provides_tree_path": False,
        "detects_prerequisites": False,
        "delta_analysis": False,
    }
    
    try:
        # Test with GRAVITY symbol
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
        
        results["success"] = True
        results["response"] = resp.content
        results["latency_ms"] = resp.latency_ms
        results["tokens"] = resp.usage.get("total_tokens", 0)
        
        # Analyze response for ULL understanding
        content = resp.content.lower()
        results["understands_ull"] = "ull" in content or "symbol" in content or "version" in content
        results["provides_version"] = "version" in content or "v3" in content or "v2" in content
        results["provides_tree_path"] = "tree_path" in content or "tree path" in content
        results["detects_prerequisites"] = "prerequisite" in content or "missing" in content
        results["delta_analysis"] = "delta" in content or "difference" in content or "version" in content
        
        print(f"  ✅ Success: {resp.latency_ms:.0f}ms, {resp.usage.get('total_tokens', '?')} tokens")
        print(f"  Understands ULL: {results['understands_ull']}")
        print(f"  Provides version: {results['provides_version']}")
        print(f"  Provides tree path: {results['provides_tree_path']}")
        print(f"  Detects prerequisites: {results['detects_prerequisites']}")
        print(f"  Delta analysis: {results['delta_analysis']}")
        print(f"  Response preview: {resp.content[:300]}...")
        
    except Exception as e:
        print(f"  [FAILED] {e}")
        results["error"] = str(e)
    
    return results


def main():
    parser = argparse.ArgumentParser(description="Test free OpenRouter models for ULL communication")
    parser.add_argument("--api-key", help="OpenRouter API key (or set OPENROUTER_API_KEY env var)")
    parser.add_argument("--models", nargs="+", help="Specific models to test (default: all free models)")
    parser.add_argument("--output", help="Output JSON file for results")
    args = parser.parse_args()
    
    api_key = args.api_key or os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ No OpenRouter API key provided. Set OPENROUTER_API_KEY env var or use --api-key")
        print("Get a free key at https://openrouter.ai/keys")
        return 1
    
    client = OpenRouterClient(api_key=api_key)
    
    # Get models to test
    if args.models:
        models_to_test = args.models
    else:
        models_to_test = [m[0] for m in get_models_to_test()]
    
    if not models_to_test:
        print("❌ No models to test. Please update FREE_MODELS in scripts/api_client.py")
        print("   Check https://openrouter.ai/models and filter by 'Free' pricing")
        return 1
    
    print(f"Testing {len(models_to_test)} free OpenRouter models for ULL communication...")
    print(f"Models: {', '.join(models_to_test)}")
    
    all_results = []
    for model_name in models_to_test:
        # Find model_id
        model_id = None
        for name, mid in get_models_to_test():
            if name == model_name:
                model_id = mid
                break
        if not model_id:
            print(f"⚠️ Unknown model: {model_name}")
            continue
        
        result = test_model_ull_communication(client, model_name, model_id)
        all_results.append(result)
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"{'Model':<20} {'Success':<8} {'ULL':<5} {'Version':<8} {'TreePath':<9} {'Prereq':<7} {'Delta':<6} {'Latency':<8}")
    print("-" * 80)
    for r in all_results:
        if r["success"]:
            print(f"{r['model_name']:<20} {'[OK]':<8} {'[OK]' if r['understands_ull'] else '[NO]':<5} "
                  f"{'[OK]' if r['provides_version'] else '[NO]':<8} "
                  f"{'[OK]' if r['provides_tree_path'] else '[NO]':<9} "
                  f"{'[OK]' if r['detects_prerequisites'] else '[NO]':<7} "
                  f"{'[OK]' if r['delta_analysis'] else '[NO]':<6} "
                  f"{r['latency_ms']:.0f}ms")
        else:
            print(f"{r['model_name']:<20} {'[FAIL]':<8} {'-':<5} {'-':<8} {'-':<9} {'-':<7} {'-':<6} {'-':<8}")
    
    # Save results if output specified
    if args.output:
        with open(args.output, "w") as f:
            json.dump(all_results, f, indent=2)
        print(f"\nResults saved to {args.output}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())