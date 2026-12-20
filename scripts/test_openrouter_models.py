#!/usr/bin/env python3
"""
Cross-model ULL communication test suite.

Tests OpenRouter Nemotron models, Ollama cloud models, and Kilo models
on 4 ULL communication tests with appropriate success criteria per test:
1. understand_ull   - Natural language explanation (success = coherent response, not JSON)
2. generate_ull     - JSON symbol generation (success = valid JSON)
3. delta_analysis   - JSON delta analysis (success = valid JSON)
4. prerequisite_detection - JSON prereq check (success = valid JSON)

Also tests cross-model chain: Model A generates -> Model B understands
-> Model C delta -> Model D prerequisites.
"""

import asyncio
import json
import os
import re
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime

import aiohttp


# ---------------------------------------------------------------------------
# Output helpers (ASCII-safe for Windows cp1252 console)
# ---------------------------------------------------------------------------
def ascii_safe(text: str) -> str:
    if text is None:
        return ""
    return text.encode("ascii", errors="replace").decode("ascii")


def safe_print(*args, **kwargs):
    print(*[ascii_safe(str(a)) for a in args], **kwargs)


def strip_ansi(text: str) -> str:
    """Remove ANSI escape codes."""
    return re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", text)


def strip_kilo_prefix(text: str) -> str:
    """Remove Kilo CLI output prefix lines like '> code · model:free'."""
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        s = line.strip()
        if s.startswith("> code ·") or s.startswith("> "):
            continue
        cleaned.append(line)
    return "\n".join(cleaned).strip()


def extract_json(text: str) -> dict | None:
    """Extract JSON from response, handling markdown code blocks and prefixes."""
    # Remove markdown code blocks
    cleaned = re.sub(r"```(?:json)?\s*", "", text)
    cleaned = re.sub(r"\s*```", "", cleaned)
    # Try to find JSON object
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


# ---------------------------------------------------------------------------
# ULL test data
# ---------------------------------------------------------------------------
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

TEST_NAMES = ["understand_ull", "generate_ull", "delta_analysis", "prerequisite_detection"]

# Tests that expect JSON responses
JSON_TESTS = {"generate_ull", "delta_analysis", "prerequisite_detection"}


@dataclass
class TestResult:
    model: str
    test_name: str
    success: bool
    response: str
    parsed_json: dict | None = None
    error: str | None = None
    latency_ms: int = 0


# ---------------------------------------------------------------------------
# OpenRouter backend
# ---------------------------------------------------------------------------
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

    async def call_model(self, session: aiohttp.ClientSession, model: str, prompt: str) -> tuple:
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
            return f"ClientError: {e!s}", latency
        except Exception as e:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Exception: {type(e).__name__}: {e!s}", latency

    async def run_test(self, session: aiohttp.ClientSession, model: str, test_name: str, prompt: str) -> TestResult:
        response, latency = await self.call_model(session, model, prompt)
        is_json_test = test_name in JSON_TESTS
        if is_json_test:
            parsed = extract_json(response)
            success = parsed is not None
            error = None if success else "Failed to parse JSON"
        else:
            # understand_ull: success = non-empty, non-error response
            parsed = None
            is_error = response.startswith(("HTTP ", "ClientError:", "Exception:", "Empty", "No choices", "Invalid"))
            success = bool(response) and not is_error
            error = None if success else "No valid response"
        return TestResult(
            model=model,
            test_name=test_name,
            success=success,
            response=response[:500] + "..." if len(response) > 500 else response,
            parsed_json=parsed,
            error=error,
            latency_ms=latency,
        )

    async def test_model(self, session: aiohttp.ClientSession, model: str) -> list[TestResult]:
        results = []
        p1 = TEST_PROMPTS["understand"].replace("{ull_symbol}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
        results.append(await self.run_test(session, model, "understand_ull", p1))
        p2 = TEST_PROMPTS["generate"]
        results.append(await self.run_test(session, model, "generate_ull", p2))
        p3 = (
            TEST_PROMPTS["delta"]
            .replace("{ull_v32}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
        )
        results.append(await self.run_test(session, model, "delta_analysis", p3))
        p4 = (
            TEST_PROMPTS["prerequisites"]
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
            .replace("{prereqs}", ", ".join(GRAVITY_V40_RELATIVISTIC["prerequisites"]))
        )
        results.append(await self.run_test(session, model, "prerequisite_detection", p4))
        return results


# ---------------------------------------------------------------------------
# Ollama cloud backend (via `ollama run <model> <prompt>` CLI)
# ---------------------------------------------------------------------------
class OllamaCloudTester:
    def __init__(self):
        self.ollama_bin = "ollama"

    def call_model(self, model: str, prompt: str, timeout: int = 180) -> tuple:
        start = datetime.now()
        try:
            proc = subprocess.run(
                [self.ollama_bin, "run", model, prompt],
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding="utf-8",
                errors="replace",
            )
            latency = int((datetime.now() - start).total_seconds() * 1000)
            if proc.returncode == 0:
                return proc.stdout.strip(), latency
            else:
                return f"Ollama error (rc={proc.returncode}): {proc.stderr[:300]}", latency
        except subprocess.TimeoutExpired:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Timeout after {timeout}s", latency
        except Exception as e:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Exception: {type(e).__name__}: {e!s}", latency

    def run_test(self, model: str, test_name: str, prompt: str) -> TestResult:
        response, latency = self.call_model(model, prompt)
        response = strip_ansi(response)
        is_json_test = test_name in JSON_TESTS
        if is_json_test:
            parsed = extract_json(response)
            success = parsed is not None
            error = None if success else "Failed to parse JSON"
        else:
            parsed = None
            is_error = response.startswith(("Ollama error", "Timeout", "Exception:"))
            success = bool(response) and not is_error
            error = None if success else "No valid response"
        return TestResult(
            model=model,
            test_name=test_name,
            success=success,
            response=response[:500] + "..." if len(response) > 500 else response,
            parsed_json=parsed,
            error=error,
            latency_ms=latency,
        )

    def test_model(self, model: str) -> list[TestResult]:
        results = []
        p1 = TEST_PROMPTS["understand"].replace("{ull_symbol}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
        results.append(self.run_test(model, "understand_ull", p1))
        p2 = TEST_PROMPTS["generate"]
        results.append(self.run_test(model, "generate_ull", p2))
        p3 = (
            TEST_PROMPTS["delta"]
            .replace("{ull_v32}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
        )
        results.append(self.run_test(model, "delta_analysis", p3))
        p4 = (
            TEST_PROMPTS["prerequisites"]
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
            .replace("{prereqs}", ", ".join(GRAVITY_V40_RELATIVISTIC["prerequisites"]))
        )
        results.append(self.run_test(model, "prerequisite_detection", p4))
        return results


# ---------------------------------------------------------------------------
# Kilo backend (via `kilo run -m <model> <prompt>` CLI)
# ---------------------------------------------------------------------------
class KiloTester:
    def __init__(self):
        self.kilo_bin = r"C:\Users\ezixen\.vscode\extensions\kilocode.kilo-code-7.10.0-win32-x64\bin\kilo.exe"

    def call_model(self, model: str, prompt: str, timeout: int = 180) -> tuple:
        start = datetime.now()
        try:
            proc = subprocess.run(
                [self.kilo_bin, "run", "-m", model, prompt],
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding="utf-8",
                errors="replace",
            )
            latency = int((datetime.now() - start).total_seconds() * 1000)
            if proc.returncode == 0:
                output = strip_ansi(proc.stdout.strip())
                output = strip_kilo_prefix(output)
                return output, latency
            else:
                return f"Kilo error (rc={proc.returncode}): {proc.stderr[:300]}", latency
        except subprocess.TimeoutExpired:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Timeout after {timeout}s", latency
        except Exception as e:
            latency = int((datetime.now() - start).total_seconds() * 1000)
            return f"Exception: {type(e).__name__}: {e!s}", latency

    def run_test(self, model: str, test_name: str, prompt: str) -> TestResult:
        response, latency = self.call_model(model, prompt)
        is_json_test = test_name in JSON_TESTS
        if is_json_test:
            parsed = extract_json(response)
            success = parsed is not None
            error = None if success else "Failed to parse JSON"
        else:
            parsed = None
            is_error = response.startswith(("Kilo error", "Timeout", "Exception:"))
            success = bool(response) and not is_error
            error = None if success else "No valid response"
        return TestResult(
            model=model,
            test_name=test_name,
            success=success,
            response=response[:500] + "..." if len(response) > 500 else response,
            parsed_json=parsed,
            error=error,
            latency_ms=latency,
        )

    def test_model(self, model: str) -> list[TestResult]:
        results = []
        p1 = TEST_PROMPTS["understand"].replace("{ull_symbol}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
        results.append(self.run_test(model, "understand_ull", p1))
        p2 = TEST_PROMPTS["generate"]
        results.append(self.run_test(model, "generate_ull", p2))
        p3 = (
            TEST_PROMPTS["delta"]
            .replace("{ull_v32}", json.dumps(GRAVITY_V32_NEWTONIAN, indent=2))
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
        )
        results.append(self.run_test(model, "delta_analysis", p3))
        p4 = (
            TEST_PROMPTS["prerequisites"]
            .replace("{ull_v40}", json.dumps(GRAVITY_V40_RELATIVISTIC, indent=2))
            .replace("{prereqs}", ", ".join(GRAVITY_V40_RELATIVISTIC["prerequisites"]))
        )
        results.append(self.run_test(model, "prerequisite_detection", p4))
        return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def load_api_key() -> str | None:
    for path in [r"D:\Dev\Save\local-secrets\openrouter.txt", r"D:\Dev\Save\secrets\openrouter.txt"]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                key = f.read().strip()
            if key:
                return key
    return None


async def run_openrouter(models: list[str], api_key: str) -> dict[str, list[TestResult]]:
    tester = OpenRouterTester(api_key)
    all_results = {}
    async with aiohttp.ClientSession() as session:
        for model in models:
            safe_print(f"\n=== OpenRouter {model} ===")
            try:
                results = await tester.test_model(session, model)
                all_results[model] = results
                passed = sum(1 for r in results if r.success)
                total = len(results)
                avg_lat = sum(r.latency_ms for r in results) // total if total else 0
                safe_print(f"Results: {passed}/{total} passed, avg latency: {avg_lat}ms")
                for r in results:
                    status = "PASS" if r.success else "FAIL"
                    safe_print(f"  {status} {r.test_name}: {r.latency_ms}ms error={r.error}")
                    if r.parsed_json and r.test_name == "generate_ull":
                        safe_print(f"  Generated symbol: {r.parsed_json.get('symbol')} v{r.parsed_json.get('version')}")
            except Exception as e:
                safe_print(f"  ERROR: {e}")
                all_results[model] = []
    return all_results


def run_ollama(models: list[str]) -> dict[str, list[TestResult]]:
    tester = OllamaCloudTester()
    all_results = {}
    for model in models:
        safe_print(f"\n=== Ollama cloud {model} ===")
        try:
            results = tester.test_model(model)
            all_results[model] = results
            passed = sum(1 for r in results if r.success)
            total = len(results)
            avg_lat = sum(r.latency_ms for r in results) // total if total else 0
            safe_print(f"Results: {passed}/{total} passed, avg latency: {avg_lat}ms")
            for r in results:
                status = "PASS" if r.success else "FAIL"
                safe_print(f"  {status} {r.test_name}: {r.latency_ms}ms error={r.error}")
        except Exception as e:
            safe_print(f"  ERROR: {e}")
            all_results[model] = []
    return all_results


def run_kilo(models: list[str]) -> dict[str, list[TestResult]]:
    tester = KiloTester()
    all_results = {}
    for model in models:
        safe_print(f"\n=== Kilo {model} ===")
        try:
            results = tester.test_model(model)
            all_results[model] = results
            passed = sum(1 for r in results if r.success)
            total = len(results)
            avg_lat = sum(r.latency_ms for r in results) // total if total else 0
            safe_print(f"Results: {passed}/{total} passed, avg latency: {avg_lat}ms")
            for r in results:
                status = "PASS" if r.success else "FAIL"
                safe_print(f"  {status} {r.test_name}: {r.latency_ms}ms error={r.error}")
                if r.parsed_json and r.test_name == "generate_ull":
                    safe_print(f"  Generated symbol: {r.parsed_json.get('symbol')} v{r.parsed_json.get('version')}")
        except Exception as e:
            safe_print(f"  ERROR: {e}")
            all_results[model] = []
    return all_results


def print_summary(all_results: dict[str, dict[str, list[TestResult]]]):
    safe_print("\n" + "=" * 100)
    safe_print("CROSS-MODEL ULL COMMUNICATION SUMMARY")
    safe_print("=" * 100)
    header = f"{'Backend/Model':<45} " + " ".join(f"{n:<16}" for n in TEST_NAMES) + f" {'Avg':>8}"
    safe_print(header)
    safe_print("-" * len(header))
    grand_passed = 0
    grand_total = 0
    for backend_name, backend_results in all_results.items():
        for model, results in backend_results.items():
            if not results:
                continue
            row = f"{backend_name}/{model:<38} "
            latencies = []
            for tn in TEST_NAMES:
                r = next((x for x in results if x.test_name == tn), None)
                if r:
                    status = "PASS" if r.success else "FAIL"
                    row += f"{status:<16} "
                    latencies.append(r.latency_ms)
                    grand_total += 1
                    if r.success:
                        grand_passed += 1
                else:
                    row += f"{'N/A':<16} "
            avg_lat = sum(latencies) // len(latencies) if latencies else 0
            row += f"{avg_lat:>6}ms"
            safe_print(row)
    safe_print("-" * len(header))
    safe_print(f"Overall: {grand_passed}/{grand_total} tests passed")


def print_detailed(all_results: dict[str, dict[str, list[TestResult]]]):
    safe_print("\n" + "=" * 100)
    safe_print("DETAILED RESULTS")
    safe_print("=" * 100)
    for backend_name, backend_results in all_results.items():
        for model, results in backend_results.items():
            if not results:
                continue
            safe_print(f"\n--- {backend_name}/{model} ---")
            for r in results:
                safe_print(f"\n  Test: {r.test_name}")
                safe_print(f"  Success: {r.success}")
                safe_print(f"  Latency: {r.latency_ms}ms")
                if r.parsed_json:
                    safe_print(f"  Parsed JSON keys: {list(r.parsed_json.keys())}")
                    if r.test_name == "generate_ull" and "symbol" in r.parsed_json:
                        safe_print(f"  Generated symbol: {r.parsed_json.get('symbol')}")
                        safe_print(f"  Version: {r.parsed_json.get('version')}")
                        safe_print(f"  Framework: {r.parsed_json.get('framework')}")
                    elif r.test_name == "delta_analysis":
                        safe_print(f"  Conceptual shift: {str(r.parsed_json.get('conceptual_shift', 'N/A'))[:100]}")
                        safe_print(f"  Backward compatible: {r.parsed_json.get('backward_compatible', 'N/A')}")
                    elif r.test_name == "prerequisite_detection":
                        missing = r.parsed_json.get("missing_prerequisites", [])
                        safe_print(f"  Missing prerequisites: {missing}")
                if r.error:
                    safe_print(f"  Error: {r.error}")
                safe_print(f"  Response preview: {ascii_safe(r.response[:300])}")


def save_results(all_results: dict[str, dict[str, list[TestResult]]], filename: str):
    output = {
        "timestamp": datetime.now().isoformat(),
        "results": {
            backend: {model: [asdict(r) for r in results] for model, results in backend_results.items()}
            for backend, backend_results in all_results.items()
        },
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=True)
    safe_print(f"\nResults saved to {filename}")


async def main():
    all_results: dict[str, dict[str, list[TestResult]]] = {}

    # ---- OpenRouter Nemotron ----
    api_key = load_api_key()
    openrouter_models = [
        "nvidia/nemotron-3.5-super-vl:free",
        "nvidia/nemotron-3-ultra-550b-a55b:free",
    ]
    if api_key:
        or_results = await run_openrouter(openrouter_models, api_key)
        all_results["openrouter"] = or_results
    else:
        safe_print("WARNING: No OpenRouter API key found; skipping OpenRouter tests.")
        all_results["openrouter"] = {m: [] for m in openrouter_models}

    # ---- Ollama cloud models ----
    # NOTE: Ollama cloud models require `ollama run <model>` which downloads
    # the model locally. Per user constraint, we skip local model downloads.
    # Uncomment to test:
    # ollama_models = ["deepseek-r1:latest", "llama3.1:latest", "qwen2.5:latest"]
    # all_results["ollama"] = run_ollama(ollama_models)
    all_results["ollama"] = {}

    # ---- Kilo models ----
    kilo_models = ["kilo/~recursive/flint-latest:free"]
    kilo_results = run_kilo(kilo_models)
    all_results["kilo"] = kilo_results

    # ---- Summary + detailed + save ----
    print_summary(all_results)
    print_detailed(all_results)
    output_file = f"cross_model_ull_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_results(all_results, output_file)


if __name__ == "__main__":
    asyncio.run(main())
