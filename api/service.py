"""Service layer bridging the Python neuralese core to the React editor API."""

from __future__ import annotations

import json
import math
import os

# Ensure the repo root is on the path so `src` and `scripts` are importable
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.api_client import OpenRouterClient  # noqa: E402
from src.translator import NeuraleseTranslator  # noqa: E402

DATA_DIR = REPO_ROOT / "data"
MAPS_DIR = DATA_DIR / "maps"
MAPS_DIR.mkdir(parents=True, exist_ok=True)

SYMBOLS_PATH = DATA_DIR / "ull_vocabulary.jsonl"
TREE_PATH = DATA_DIR / "phylogenetic_tree.json"


class ULLService:
    """High-level service for the React editor + Unity bridge."""

    def __init__(self) -> None:
        self.translator = NeuraleseTranslator(use_llm=False)
        self._symbols_cache: list[dict[str, Any]] | None = None
        self._tree_cache: dict[str, Any] | None = None
        self._openrouter_client: OpenRouterClient | None = None
        self.nemotron_model = "nvidia/nemotron-3.5-super-vl:free"

    def _openrouter(self) -> OpenRouterClient:
        if self._openrouter_client is None:
            api_key = os.environ.get("OPENROUTER_API_KEY")
            if not api_key:
                raise RuntimeError(
                    "OPENROUTER_API_KEY env var not set. Get a free key at https://openrouter.ai/keys"
                )
            self._openrouter_client = OpenRouterClient(api_key=api_key)
        return self._openrouter_client

    # ------------------------------------------------------------------ #
    # Symbols
    # ------------------------------------------------------------------ #
    def list_symbols(self) -> list[dict[str, Any]]:
        if self._symbols_cache is None:
            symbols: list[dict[str, Any]] = []
            if SYMBOLS_PATH.exists():
                with SYMBOLS_PATH.open("r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            symbols.append(json.loads(line))
            self._symbols_cache = symbols
        return self._symbols_cache

    def get_symbol(self, symbol_id: str) -> dict[str, Any] | None:
        for s in self.list_symbols():
            if s.get("id") == symbol_id:
                return s
        return None

    # ------------------------------------------------------------------ #
    # Phylogenetic tree
    # ------------------------------------------------------------------ #
    def get_tree(self) -> dict[str, Any]:
        if self._tree_cache is None:
            if TREE_PATH.exists():
                with TREE_PATH.open("r", encoding="utf-8") as f:
                    self._tree_cache = json.load(f)
            else:
                self._tree_cache = {"nodes": {}, "edges": []}
        return self._tree_cache

    # ------------------------------------------------------------------ #
    # Maps (save / load / list / delete)
    # ------------------------------------------------------------------ #
    def list_maps(self) -> list[dict[str, Any]]:
        maps: list[dict[str, Any]] = []
        if MAPS_DIR.exists():
            for path in MAPS_DIR.glob("*.json"):
                try:
                    with path.open("r", encoding="utf-8") as f:
                        data = json.load(f)
                    maps.append(
                        {
                            "name": data.get("name", path.stem),
                            "description": data.get("description"),
                            "file": path.name,
                            "created_at": data.get("created_at"),
                            "updated_at": data.get("updated_at"),
                            "symbol_count": len(data.get("symbols", [])),
                            "node_count": len(data.get("nodes", data.get("map_nodes", []))),
                        }
                    )
                except Exception:
                    continue
        maps.sort(key=lambda m: (m.get("updated_at") or ""), reverse=True)
        return maps

    def save_map(self, map_data: dict[str, Any]) -> dict[str, Any]:
        name = map_data.get("name") or f"map-{int(time.time())}"
        safe_name = "".join(c for c in name if c.isalnum() or c in ("-", "_", " ")).strip()
        if not safe_name:
            safe_name = f"map-{int(time.time())}"
        path = MAPS_DIR / f"{safe_name}.json"

        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if path.exists():
            try:
                with path.open("r", encoding="utf-8") as f:
                    existing = json.load(f)
                map_data.setdefault("created_at", existing.get("created_at", now))
            except Exception:
                map_data.setdefault("created_at", now)
        else:
            map_data.setdefault("created_at", now)
        map_data["updated_at"] = now

        payload = dict(map_data)
        payload["name"] = safe_name
        with path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        return {"name": safe_name, "file": path.name, "path": str(path), "updated_at": now}

    def load_map(self, name: str) -> dict[str, Any] | None:
        path = MAPS_DIR / f"{name}.json"
        if not path.exists():
            # Try exact file match
            for p in MAPS_DIR.glob("*.json"):
                if p.stem == name:
                    path = p
                    break
            else:
                return None
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def delete_map(self, name: str) -> bool:
        path = MAPS_DIR / f"{name}.json"
        if path.exists():
            path.unlink()
            return True
        for p in MAPS_DIR.glob("*.json"):
            if p.stem == name:
                p.unlink()
                return True
        return False

    # ------------------------------------------------------------------ #
    # Translation
    # ------------------------------------------------------------------ #
    def translate(self, activations: dict[str, list[float]], model_name: str | None = None, use_llm: bool = False) -> dict[str, Any]:
        self.translator.use_llm = use_llm
        # Produce a rule-based explanation summary from activation magnitudes
        total = 0.0
        count = 0
        top_layer = None
        top_val = 0.0
        for layer, values in activations.items():
            layer_sum = sum(abs(v) for v in values)
            total += layer_sum
            count += len(values)
            if layer_sum > top_val:
                top_val = layer_sum
                top_layer = layer
        mean = (total / count) if count else 0.0
        explanation = (
            f"Rule-based translation for model '{model_name or 'unknown'}': "
            f"{count} activations across {len(activations)} layers, "
            f"mean magnitude {mean:.4f}. "
            f"Strongest layer: {top_layer} (sum {top_val:.4f})."
        )
        return {
            "english": explanation,
            "confidence": 0.6,
            "method": "llm" if use_llm else "rule-based",
        }

    # ------------------------------------------------------------------ #
    # Export 3D scene for Unity
    # ------------------------------------------------------------------ #
    def export_3d_scene(self, map_name: str, include_overlays: bool = False) -> dict[str, Any]:
        map_data = self.load_map(map_name)
        if not map_data:
            raise FileNotFoundError(f"Map '{map_name}' not found")

        symbols = {s["id"]: s for s in self.list_symbols()}
        nodes: list[dict[str, Any]] = []
        for node in map_data.get("nodes", map_data.get("map_nodes", [])):
            node_id = node.get("symbol_id") or node.get("id")
            sym = symbols.get(node_id, {})
            nodes.append(
                {
                    "id": node_id,
                    "name": node.get("name") or sym.get("name", node_id),
                    "version": sym.get("version"),
                    "category": sym.get("category") or node.get("category"),
                    "tree_path": node.get("tree_path") or sym.get("tree_path"),
                    "depth": node.get("depth") or sym.get("depth"),
                    "position": node.get("position", {"x": 0, "y": 0, "z": 0}),
                    "color_domain": node.get("color_domain") or sym.get("category"),
                    "metadata": node.get("metadata", {}),
                }
            )

        edges: list[dict[str, Any]] = []
        for rel in map_data.get("relations", map_data.get("map_edges", [])):
            edges.append(
                {
                    "source": rel.get("source") or rel.get("source_id"),
                    "target": rel.get("target") or rel.get("target_id"),
                    "relation_type": rel.get("relation_type", "related"),
                    "confidence": rel.get("confidence", 1.0),
                    "is_optimal_backbone": rel.get("is_optimal_backbone", False),
                }
            )

        scene = {
            "map_name": map_name,
            "description": map_data.get("description"),
            "nodes": nodes,
            "edges": edges,
            "model_overlays": map_data.get("model_overlays", []) if include_overlays else [],
            "exported_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

        export_dir = DATA_DIR / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        export_path = export_dir / f"{map_name}_ull_3d_scene.json"
        with export_path.open("w", encoding="utf-8") as f:
            json.dump(scene, f, indent=2, ensure_ascii=False)

        return {"scene": scene, "export_path": str(export_path)}

    # ------------------------------------------------------------------ #
    # OpenRouter / Nemotron self-mapping
    # ------------------------------------------------------------------ #
    def self_map_nemotron(self, map_name: str | None = None, model: str | None = None) -> dict[str, Any]:
        """Ask a model via OpenRouter to map itself as a ULL map.

        The model describes its own architecture, concepts, and internal
        connections in ULL format. The response is parsed into symbols,
        nodes, and relations, saved as a named map, and returned.
        """
        client = self._openrouter()
        active_model = model or self.nemotron_model

        system_prompt = (
            "You are Nemotron 3.5 Super, a large language model trained by NVIDIA "
            "researchers. You are being asked to introspect and describe your own "
            "internal architecture and reasoning in the Unified Logic Layer (ULL) "
            "format — a human-readable symbolic representation of neuralese. "
            "Output ONLY valid JSON. Do not include markdown fences, explanations, "
            "or extra text outside the JSON object."
        )

        prompt = (
            "Map yourself (Nemotron 3.5 Super) as a ULL knowledge graph. "
            "Produce a JSON object with this exact schema:\n"
            "{\n"
            '  "name": "Nemotron 3.5 Super Self-Map",\n'
            '  "description": "Nemotron 3.5 Super self-mapped ULL knowledge graph",\n'
            '  "symbols": [\n'
            "    {\"id\": \"NEURAL_NETWORK\", \"name\": \"Neural Network\", \"version\": \"v1.0\", "
            "\"category\": \"computer_science\", \"description\": \"...\", "
            "\"composition\": [], \"aliases\": [], \"confidence\": 0.95, \"provenance\": \"...\", "
            "\"tags\": [], \"tree_path\": \"LOGIC/MATHEMATICS/COMPUTER_SCIENCE/NEURAL_NETWORK\", \"depth\": 2},\n"
            "    ...\n"
            "  ],\n"
            '  "nodes": [\n'
            "    {\"symbol_id\": \"NEURAL_NETWORK\", \"name\": \"Neural Network\", \"prerequisites\": [], "
            "\"dependents\": [\"TRANSFORMER\"], \"status\": \"established\", \"confidence\": 0.95, "
            "\"tree_path\": \"...\", \"depth\": 2, \"metadata\": {}},\n"
            "    ...\n"
            "  ],\n"
            '  "relations": [\n'
            "    {\"source\": \"NEURAL_NETWORK\", \"target\": \"TRANSFORMER\", \"relation_type\": \"evolves_into\", "
            "\"confidence\": 0.9, \"evidence\": \"...\"},\n"
            "    ...\n"
            "  ]\n"
            "}\n\n"
            "Include at least 12 symbols covering: your model identity, transformer "
            "architecture, attention mechanism, layers, embeddings, tokenization, "
            "inference, reasoning, safety alignment, training data, weights, activations, "
            "and output generation. For each symbol give a tree_path showing its logical "
            "position (rooted at LOGIC), depth, category, description, and confidence. "
            "Create typed relations (evolves_into, part_of, causes, enables, requires, "
            "composed_of, alignment) between them. Be honest that you cannot directly "
            "observe your own raw activations — this is a reasoned self-model, not a "
            "measured extraction."
        )

        try:
            resp = client.query(
                model=active_model,
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=2500,
                temperature=0.4,
            )
        except RuntimeError as exc:
            raise RuntimeError(f"Nemotron self-map failed: {exc}") from exc

        # Parse the JSON response
        content = resp.content.strip()
        # Strip any accidental markdown fences
        if content.startswith("```"):
            content = content.split("```", 2)[1] if "```" in content[3:] else content
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()

        try:
            data = json.loads(content)
        except _json.JSONDecodeError:
            # Fallback: wrap raw text as a single symbolic node so nothing is lost
            data = {
                "name": map_name or "Nemotron 3.5 Super Self-Map",
                "description": "Nemotron 3.5 Super self-mapped ULL knowledge graph (raw)",
                "symbols": [],
                "nodes": [
                    {
                        "symbol_id": "NEMOTRON_3_5_SUPER",
                        "name": "Nemotron 3.5 Super",
                        "prerequisites": [],
                        "dependents": [],
                        "status": "established",
                        "confidence": 0.5,
                        "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/NEMOTRON_3_5_SUPER",
                        "depth": 5,
                        "metadata": {"raw_response": content[:2000]},
                    }
                ],
                "relations": [],
            }

        name = map_name or data.get("name") or "Nemotron 3.5 Super Self-Map"

        map_data: dict[str, Any] = {
            "name": name,
            "description": data.get("description", ""),
            "symbols": data.get("symbols", []),
            "nodes": data.get("nodes", []),
            "relations": data.get("relations", []),
            "map_nodes": [],
            "map_edges": [],
            "model_overlays": [
                {
                    "model_name": active_model,
                    "version": "3.5-super",
                    "snapshot": {
                        "latency_ms": resp.latency_ms,
                        "usage": resp.usage,
                        "self_mapped_at": time.strftime(
                            "%Y-%m-%dT%H:%M:%SZ", time.gmtime()
                        ),
                    },
                }
            ],
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

        # Convert symbolic nodes to map_nodes with positions for the 3D canvas
        symbols = {s.get("id"): s for s in map_data["symbols"]}
        for i, node in enumerate(map_data["nodes"]):
            sym = symbols.get(node.get("symbol_id"), {})
            angle = (i / max(len(map_data["nodes"]), 1)) * 3.14159 * 2
            radius = 220 + (i % 4) * 80
            map_data["map_nodes"].append(
                {
                    "id": f"node-{i}",
                    "name": node.get("name") or sym.get("name", node.get("symbol_id")),
                    "version": sym.get("version"),
                    "category": sym.get("category") or node.get("category"),
                    "tree_path": node.get("tree_path") or sym.get("tree_path"),
                    "depth": node.get("depth") or sym.get("depth"),
                    "position": {
                        "x": math.cos(angle) * radius,
                        "y": math.sin(angle) * radius,
                        "z": 0,
                    },
                    "color_domain": sym.get("category") or node.get("category"),
                    "metadata": {
                        "description": sym.get("description", ""),
                        "confidence": sym.get("confidence", 0.5),
                        "prerequisites": node.get("prerequisites", []),
                        "dependents": node.get("dependents", []),
                    },
                }
            )

        # Convert relations to map_edges
        node_id_by_symbol = {
            mn["name"]: mn["id"] for mn in map_data["map_nodes"]
        }
        for rel in map_data["relations"]:
            src = rel.get("source")
            tgt = rel.get("target")
            map_data["map_edges"].append(
                {
                    "source": node_id_by_symbol.get(src, src),
                    "target": node_id_by_symbol.get(tgt, tgt),
                    "relation_type": rel.get("relation_type", "related"),
                    "confidence": rel.get("confidence", 0.5),
                    "is_optimal_backbone": False,
                }
            )

        saved = self.save_map(map_data)
        return {
            "map": map_data,
            "saved": saved,
            "latency_ms": resp.latency_ms,
            "usage": resp.usage,
            "model": active_model,
        }
