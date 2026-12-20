"""Service layer bridging the Python neuralese core to the React editor API."""

from __future__ import annotations

import json

# Ensure the repo root is on the path so `src` is importable
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.translator import NeuraleseTranslator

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
