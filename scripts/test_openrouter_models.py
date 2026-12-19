#!/usr/bin/env python3
"""
Test free OpenRouter models for ULL cross-model communication.

Tests each model on:
1. Understanding ULL symbols
2. Responding with ULL symbols for a given concept
3. Delta analysis between versions
4. Detecting missing prerequisites
"""

import os
import json
import asyncio
import aiohttp
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

# Free OpenRouter models (as of Dec 2026)
# NOTE: 5 legacy models (llama-3.1-8b, qwen-2.5-72b, gemma-2-9b, mistral-7b, phi-3-mini)
# returned HTTP 404 (no longer free) and were removed. Nemotron models remain but
# may return 429 (rate limit) under sustained load.
FREE_MODELS = [
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
]

# ULL GRAVITY symbol test - Newtonian v3.2
GRAVITY_V32_NEWTONIAN = {
    "symbol": "GRAVITY",
    "version": "3.2",
    "framework": "newtonian",
    "definition": "Force of attraction between masses",
    "formula": "F = G * (m1 * m2) / r^2",
    "constants": {"G": "6.67430e-11 m^3 kg^-1 s^-2"},
    "prerequisites": ["MASS", "DISTANCE", "FORCE"],
    "domain": "classical_mechanics",
    "limitations": ["relativistic speeds", "quantum scales", "strong fields"],
}

# ULL GRAVITY symbol test - Relativistic v4.0 (for delta analysis)
GRAVITY_V40_RELATIVISTIC = {
    "symbol": "GRAVITY",
    "version": "4.0",
    "framework": "general_relativity",
    "definition": "Spacetime curvature caused by mass-energy",
    "formula": "G_munu = 8*pi*G/c^4 * T_munu",
    "constants": {"G": "6.67430e-11 m^3 kg^-1 s^-2", "c": "299792458 m/s"},
    "prerequisites": ["MASS_ENERGY", "SPACETIME_METRIC", "STRESS_ENERGY_TENSOR", "COVARIANT_DERIVATIVE"],
    "domain": "general_relativity",
    "limitations": ["quantum gravity regime", "singularities"],
}

# Test prompts
TEST_PROMPTS = {
    "understand": """You are an expert in ULL (Universal Language Layer) symbols. 
Here is a ULL symbol definition for GRAVITY v3.2 (Newtonian):

{ull_symbol}

Question: Explain in your own words what this ULL symbol represents, its formula, constants, prerequisites, and limitations. Do not just repeat the JSON - demonstrate understanding.""",
    "generate": """You are an expert in ULL (Universal Language Layer) symbols.
Generate a ULL symbol for the concept: "ELECTROMAGNETIC_FORCE" in the classical framework (Maxwell's equations).

Return ONLY a valid JSON object with these fields:
- symbol (string)
- version (string, e.g., "1.0")
- framework (string)
- definition (string)
- formula (string)
- constants (object with constant names and values)
- prerequisites (array of strings)
- domain (string)
- limitations (array of strings)""",
    "delta": """You are an expert in ULL (Universal Language Layer) symbols.
Here are two versions of the GRAVITY symbol:

VERSION A (v3.2 Newtonian):
{ull_v32}

VERSION B (v4.0 Relativistic):
{ull_v40}

Perform a delta analysis between these versions. Return ONLY a valid JSON object with:
- added_fields (array of strings)
- removed_fields (array of strings)
- modified_fields (object mapping field names to {"from": value, "to": value})
- conceptual_shift (string describing the paradigm change)
- backward_compatible (boolean)
- migration_notes (array of strings)""",
    "prerequisites": """You are an expert in ULL (Universal Language Layer) symbols.
Here is a ULL symbol for GRAVITY v4.0 (Relativistic):

{ull_v40}

The symbol lists these prerequisites: {prereqs}

Question: Are there any missing prerequisites that should be listed but aren't? Consider mathematical foundations (tensor calculus, differential geometry), physical concepts (equivalence principle, geodesics), and any other dependencies needed to fully understand this symbol. Return ONLY a valid JSON object with:
- missing_prerequisites (array of strings)
- reasoning (string)""",
}


@dataclass
class TestResult:
    model: str
    test_name: str
    success: bool
    response: str
    parsed_json: Optional[Dict] = None
    error: Optional[str] = None
    latency_ms: int = 0


class OpenRouterTester:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/freedom",
            "X-Title": "ULL Model Testing",
        }

    async def call_model(self, session: aiohttp.ClientSession, model: str, prompt: str) -> tuple[str, int]:
        """Call OpenRouter API and return response text and latency in ms."""
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
            "max_tokens": 2000,
        }

        start = datetime.now()
        try:
            async with session.post(self.base_url, headers=self.headers, json=payload) as resp:
                latency = int((datetime.now() - start).total_seconds() * 1000)
                resp_text = await resp.text()
                if resp.status == 200:
                    try:
                        data = json.loads(resp_text)
                        if "choices" in data and len(data["choices"]) > 0:
                            message = data["choices"][0].get("message", {})
                            content = message.get("content", "")
                            if content:
                                return content, latency
                            else:
                                return f"Empty content from {model}", latency
                        else:
                            return f"No choices in response: {resp_text[:200]}", latency
                    except json.JSONDecodeError:
                        return f"Invalid JSON response: {resp_text[:200]}", latency
                else:
                    return f"HTTP {resp.status}: {resp_text[:200]}", latency
        except aiohttp.ClientError as e:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"ClientError: {str(e)}", latency
        except Exception as e:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Exception: {type(e).__name__}: {str(e)}", latency

    def try_parse_json(self, text: str) -> Optional[Dict]:
        """Try to extract and parse JSON from response."""
        # Try to find JSON in the response
        import re

        # Look for JSON object
        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        # Try the whole text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return None

    async def run_test(self, session: aiohttp.ClientSession, model: str, test_name: str, prompt: str) -> TestResult:
        """Run a single test on a model."""
        response, latency = await self.call_model(session, model, prompt)
        parsed = self.try_parse_json(response)
        success = parsed is not None
        return TestResult(
            model=model,
            test_name=test_name,
            success=success,
            response=response[:500] + "..." if len(response) > 500 else response,
            parsed_json=parsed,
            error=None if success else "Failed to parse JSON",
            latency_ms=latency,
        )

    async def test_model(self, session: aiohttp.ClientSession, model: str) -> List[TestResult]:
        """Run all tests on a single model."""
        results = []

        # Test 1: Understand ULL symbol
        prompt = TEST_PROMPTS["understand"].replace("{ull_symbol}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
        results.append(await self.run_test(session, model, "understand_ull", prompt))

        # Test 2: Generate ULL symbol
        prompt = TEST_PROMPTS["generate"]
        results.append(await self.run_test(session, model, "generate_ull", prompt))

        # Test 3: Delta analysis
        prompt = (
            TEST_PROMPTS["delta"]
            .replace("{ull_v32}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
        )
        results.append(await self.run_test(session, model, "delta_analysis", prompt))

        # Test 4: Prerequisite detection
        prompt = (
            TEST_PROMPTS["prerequisites"]
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
            .replace("{prereqs}", ", ".join(GRAVITY_V40_RELATIVISTIC["prerequisites"]))
        )
        results.append(await self.run_test(session, model, "prerequisite_detection", prompt))

        return results


async def main():
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("ERROR: OPENROUTER_API_KEY environment variable not set")
        print("Please set it in your environment or .env file")
        return

    print(f"Testing {len(FREE_MODELS)} free OpenRouter models for ULL cross-model communication")
    print("=" * 80)

    tester = OpenRouterTester(api_key)
    all_results = {}

    async with aiohttp.ClientSession() as session:
        for model in FREE_MODELS:
            print(f"\nTesting {model}...")
            try:
                results = await tester.test_model(session, model)
                all_results[model] = results

                # Print summary for this model
                passed = sum(1 for r in results if r.success)
                total = len(results)
                avg_latency = sum(r.latency_ms for r in results) // total if total > 0 else 0
                print(f"  Results: {passed}/{total} tests passed, avg latency: {avg_latency}ms")
                for r in results:
                    status = "PASS" if r.success else "FAIL"
                    print(f"  {status} {r.test_name}: {r.latency_ms}ms")
                    if not r.success:
                        print(f"    Error: {r.error}")
                        print(f"    Response: {r.response[:200]}")
            except Exception as e:
                print(f"  ERROR testing {model}: {e}")
                all_results[model] = []

    # Print summary table
    print("\n" + "=" * 80)
    print("SUMMARY TABLE")
    print("=" * 80)

    # Header
    test_names = ["understand_ull", "generate_ull", "delta_analysis", "prerequisite_detection"]
    header = f"{'Model':<45} " + " ".join(f"{name:<18}" for name in test_names) + f" {'Avg Latency':>12}"
    print(header)
    print("-" * len(header))

    for model in FREE_MODELS:
        results = all_results.get(model, [])
        row = f"{model:<45} "
        latencies = []
        for test_name in test_names:
            result = next((r for r in results if r.test_name == test_name), None)
            if result:
                status = "PASS" if result.success else "FAIL"
                row += f"{status:<18} "
                latencies.append(result.latency_ms)
            else:
                row += f"{'N/A':<18} "
        avg_lat = sum(latencies) // len(latencies) if latencies else 0
        row += f"{avg_lat:>10}ms"
        print(row)

    # Detailed results
    print("\n" + "=" * 80)
    print("DETAILED RESULTS")
    print("=" * 80)

    for model in FREE_MODELS:
        results = all_results.get(model, [])
        if not results:
            continue
        print(f"\n--- {model} ---")
        for r in results:
            print(f"\n  Test: {r.test_name}")
            print(f"  Success: {r.success}")
            print(f"  Latency: {r.latency_ms}ms")
            if r.parsed_json:
                print(f"  Parsed JSON keys: {list(r.parsed_json.keys())}")
                # Show relevant parts
                if r.test_name == "generate_ull" and "symbol" in r.parsed_json:
                    print(f"  Generated symbol: {r.parsed_json.get('symbol')}")
                    print(f"  Version: {r.parsed_json.get('version')}")
                    print(f"  Framework: {r.parsed_json.get('framework')}")
                elif r.test_name == "delta_analysis":
                    print(f"  Conceptual shift: {r.parsed_json.get('conceptual_shift', 'N/A')[:100]}")
                    print(f"  Backward compatible: {r.parsed_json.get('backward_compatible', 'N/A')}")
                elif r.test_name == "prerequisite_detection":
                    missing = r.parsed_json.get("missing_prerequisites", [])
                    print(f"  Missing prerequisites: {missing}")
            if r.error:
                print(f"  Error: {r.error}")
            print(f"  Response preview: {r.response[:300]}")

    # Save results
    output = {
        "timestamp": datetime.now().isoformat(),
        "models_tested": FREE_MODELS,
        "results": {model: [asdict(r) for r in results] for model, results in all_results.items()},
    }

    output_file = f"openrouter_ull_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n\nResults saved to {output_file}")


if __name__ == "__main__":
    asyncio.run(main())
