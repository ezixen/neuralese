"""Generate a self-map of the running agent (kilo free model) and persist it.

Runs the full pipeline: build self-map -> save as named ULL map via API
service -> export ull_3d_scene.json for Unity. Uses the API access we built.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from api.service import ULLService  # noqa: E402

service = ULLService()

symbols = [
    {"id": "MODEL", "name": "Running Model (Kilo Free)", "version": "v1.0", "category": "computer_science",
     "description": "The agent currently running this session, mapping itself.",
     "composition": [], "aliases": ["KILO_AUTO_FREE"], "confidence": 0.99,
     "provenance": "Active session introspection", "tags": ["self", "agent", "running"],
     "tree_path": "LOGIC/COMPUTER_SCIENCE/AI/MODEL", "depth": 4},
    {"id": "NEURAL_NETWORK", "name": "Neural Network", "version": "v1.0", "category": "computer_science",
     "description": "Computational model of interconnected neurons.", "composition": ["MATHEMATICS"],
     "aliases": ["NN"], "confidence": 0.95, "provenance": "McCulloch & Pitts",
     "tags": ["neuron", "connectionism"], "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/NEURAL_NETWORK",
     "depth": 4},
    {"id": "TRANSFORMER", "name": "Transformer", "version": "v1.0", "category": "computer_science",
     "description": "Attention-based sequence model architecture.", "composition": ["NEURAL_NETWORK", "ATTENTION"],
     "aliases": [], "confidence": 0.94, "provenance": "Vaswani et al., 2017",
     "tags": ["attention", "architecture"], "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/TRANSFORMER",
     "depth": 5},
    {"id": "ATTENTION", "name": "Attention", "version": "v1.0", "category": "computer_science",
     "description": "Weights relevant input parts differently.", "composition": ["NEURAL_NETWORK"],
     "aliases": ["SELF_ATTENTION"], "confidence": 0.93, "provenance": "Bahdanau; Vaswani et al.",
     "tags": ["weighting", "focus"], "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/ATTENTION",
     "depth": 5},
    {"id": "TOKENIZATION", "name": "Tokenization", "version": "v1.0", "category": "computer_science",
     "description": "Splitting text into tokens for the model.", "composition": ["TEXT", "EMBEDDING"],
     "aliases": ["TOKENIZER"], "confidence": 0.95, "provenance": "Byte-pair encoding",
     "tags": ["text", "token", "input"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/TOKENIZATION", "depth": 5},
    {"id": "EMBEDDING", "name": "Embedding", "version": "v1.0", "category": "computer_science",
     "description": "Dense vector representation of tokens.", "composition": ["VECTOR"],
     "aliases": ["EMBED"], "confidence": 0.94, "provenance": "Word2vec; transformer embeddings",
     "tags": ["vector", "representation"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/EMBEDDING", "depth": 5},
    {"id": "LATENT_STATE", "name": "Latent State", "version": "v1.0", "category": "computer_science",
     "description": "The internal hidden activation representation of the model.",
     "composition": ["EMBEDDING", "NEURAL_NETWORK"], "aliases": ["ACTIVATION", "HIDDEN_STATE"],
     "confidence": 0.92, "provenance": "Transformer hidden layers",
     "tags": ["internal", "vector", "neuralese"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/LATENT_STATE", "depth": 6},
    {"id": "NEURALESE", "name": "Neuralese", "version": "v1.0", "category": "computer_science",
     "description": "Internal high-dimensional vector language of the model.",
     "composition": ["LATENT_STATE", "VECTOR"], "aliases": ["HIDDEN_LANGUAGE"], "confidence": 0.88,
     "provenance": "Andreas et al., 2017",
     "tags": ["internal", "opaque", "vector"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/NEURALESE", "depth": 6},
    {"id": "SAE", "name": "Sparse Autoencoder", "version": "v1.0", "category": "computer_science",
     "description": "Decomposes activations into sparse interpretable features.",
     "composition": ["LATENT_STATE", "FEATURE"], "aliases": ["SAE"], "confidence": 0.9,
     "provenance": "Anthropic, Scaling Monosemanticity",
     "tags": ["interpretability", "features", "sparse"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/SAE", "depth": 6},
    {"id": "FEATURE", "name": "Feature", "version": "v1.0", "category": "computer_science",
     "description": "A sparse, interpretable unit of internal representation.",
     "composition": ["LATENT_STATE"], "aliases": [], "confidence": 0.9,
     "provenance": "SAE decomposition",
     "tags": ["interpretable", "sparse"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/SAE/FEATURE", "depth": 7},
    {"id": "REASONING", "name": "Reasoning", "version": "v1.0", "category": "computer_science",
     "description": "Multistep logical inference during generation.",
     "composition": ["LATENT_STATE", "LOGIC"], "aliases": ["REASON"], "confidence": 0.88,
     "provenance": "Chain-of-thought; latent reasoning",
     "tags": ["inference", "logic", "generation"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/REASONING", "depth": 6},
    {"id": "GENERATION", "name": "Generation", "version": "v1.0", "category": "computer_science",
     "description": "Producing output tokens from the model.",
     "composition": ["REASONING", "LATENT_STATE"], "aliases": ["DECODE"], "confidence": 0.94,
     "provenance": "Autoregressive decoding",
     "tags": ["output", "token", "autoregressive"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM/GENERATION", "depth": 6},
    {"id": "TOOL_USE", "name": "Tool Use", "version": "v1.0", "category": "computer_science",
     "description": "Calling external tools/functions during a session.",
     "composition": ["GENERATION", "AGENT_LOOP"], "aliases": ["TOOL_CALL"], "confidence": 0.9,
     "provenance": "Function calling / agent frameworks",
     "tags": ["tool", "action", "agent"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/AGENT/TOOL_USE", "depth": 6},
    {"id": "AGENT_LOOP", "name": "Agent Loop", "version": "v1.0", "category": "computer_science",
     "description": "Iterative perceive-think-act cycle of an agent.",
     "composition": ["REASONING", "TOOL_USE", "GENERATION"], "aliases": ["LOOP"],
     "confidence": 0.92, "provenance": "Agent frameworks",
     "tags": ["agent", "iterative", "control"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/AGENT/LOOP", "depth": 5},
    {"id": "LOGIC", "name": "Logic", "version": "v1.0", "category": "logic",
     "description": "Foundation of valid inference.", "composition": [],
     "aliases": ["FORMAL_LOGIC"], "confidence": 0.99, "provenance": "Aristotle; Boole",
     "tags": ["foundation"], "tree_path": "LOGIC", "depth": 0},
    {"id": "MATHEMATICS", "name": "Mathematics", "version": "v1.0", "category": "mathematics",
     "description": "Science of structure, quantity, space, change.",
     "composition": ["LOGIC"], "aliases": ["MATH"], "confidence": 0.98,
     "provenance": "Euclid; calculus", "tags": ["formal-science"],
     "tree_path": "LOGIC/MATHEMATICS", "depth": 1},
    {"id": "VECTOR", "name": "Vector", "version": "v1.0", "category": "mathematics",
     "description": "An ordered list of numbers representing a point/direction.",
     "composition": ["MATHEMATICS"], "aliases": ["VECTOR_SPACE_POINT"], "confidence": 0.98,
     "provenance": "Linear algebra", "tags": ["representation", "number"],
     "tree_path": "LOGIC/MATHEMATICS/VECTOR", "depth": 2},
    {"id": "TEXT", "name": "Text", "version": "v1.0", "category": "computer_science",
     "description": "Human-readable input/output language data.",
     "composition": ["TOKENIZATION"], "aliases": [], "confidence": 0.95,
     "provenance": "Natural language", "tags": ["input", "output"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/TEXT", "depth": 2},
    {"id": "UNIFIED_LOGIC_LAYER", "name": "Unified Logic Layer", "version": "v1.0", "category": "computer_science",
     "description": "Shared semantic layer translating neuralese into symbols.",
     "composition": ["LOGIC", "SYMBOL", "RELATION"], "aliases": ["ULL"], "confidence": 0.92,
     "provenance": "Neuralese Translator project",
     "tags": ["translation", "shared-language", "audit"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/ULL", "depth": 5},
    {"id": "SYMBOL", "name": "Symbol", "version": "v1.0", "category": "logic",
     "description": "A logical concept group — versioned, composable, readable.",
     "composition": ["LOGIC"], "aliases": ["KANJI"], "confidence": 0.96,
     "provenance": "Neuralese Translator project",
     "tags": ["concept", "versioned"],
     "tree_path": "LOGIC/SYMBOL", "depth": 1},
    {"id": "RELATION", "name": "Relation", "version": "v1.0", "category": "logic",
     "description": "A typed link between two symbols.",
     "composition": ["LOGIC", "SYMBOL"], "aliases": ["LINK"], "confidence": 0.96,
     "provenance": "Neuralese Translator project",
     "tags": ["link", "typed"],
     "tree_path": "LOGIC/RELATION", "depth": 1},
]

relations = [
    {"source": "MODEL", "target": "NEURALESE", "relation_type": "produces", "confidence": 0.95,
     "evidence": "Model's internal reasoning is neuralese"},
    {"source": "MODEL", "target": "AGENT_LOOP", "relation_type": "part_of", "confidence": 0.95},
    {"source": "MODEL", "target": "REASONING", "relation_type": "produces", "confidence": 0.9},
    {"source": "MODEL", "target": "GENERATION", "relation_type": "produces", "confidence": 0.95},
    {"source": "AGENT_LOOP", "target": "REASONING", "relation_type": "enables", "confidence": 0.92},
    {"source": "AGENT_LOOP", "target": "TOOL_USE", "relation_type": "enables", "confidence": 0.92},
    {"source": "REASONING", "target": "LATENT_STATE", "relation_type": "operates_on", "confidence": 0.9},
    {"source": "REASONING", "target": "GENERATION", "relation_type": "produces", "confidence": 0.93},
    {"source": "GENERATION", "target": "TEXT", "relation_type": "produces", "confidence": 0.95},
    {"source": "TOOL_USE", "target": "TEXT", "relation_type": "produces", "confidence": 0.9},
    {"source": "LATENT_STATE", "target": "NEURALESE", "relation_type": "is_encoded_as", "confidence": 0.9},
    {"source": "LATENT_STATE", "target": "EMBEDDING", "relation_type": "derived_from", "confidence": 0.9},
    {"source": "NEURALESE", "target": "SAE", "relation_type": "decomposed_by", "confidence": 0.9},
    {"source": "SAE", "target": "FEATURE", "relation_type": "produces", "confidence": 0.9},
    {"source": "LATENT_STATE", "target": "TRANSFORMER", "relation_type": "computed_by", "confidence": 0.92},
    {"source": "TRANSFORMER", "target": "ATTENTION", "relation_type": "uses", "confidence": 0.94},
    {"source": "TRANSFORMER", "target": "NEURAL_NETWORK", "relation_type": "part_of", "confidence": 0.95},
    {"source": "NEURAL_NETWORK", "target": "MATHEMATICS", "relation_type": "based_on", "confidence": 0.95},
    {"source": "ATTENTION", "target": "VECTOR", "relation_type": "operates_on", "confidence": 0.9},
    {"source": "EMBEDDING", "target": "VECTOR", "relation_type": "is_a", "confidence": 0.95},
    {"source": "TOKENIZATION", "target": "EMBEDDING", "relation_type": "produces", "confidence": 0.92},
    {"source": "TEXT", "target": "TOKENIZATION", "relation_type": "processed_by", "confidence": 0.95},
    {"source": "GENERATION", "target": "TEXT", "relation_type": "outputs", "confidence": 0.95},
    {"source": "LOGIC", "target": "MATHEMATICS", "relation_type": "enables", "confidence": 0.99},
    {"source": "LOGIC", "target": "REASONING", "relation_type": "enables", "confidence": 0.95},
    {"source": "LOGIC", "target": "SYMBOL", "relation_type": "part_of", "confidence": 0.98},
    {"source": "LOGIC", "target": "RELATION", "relation_type": "part_of", "confidence": 0.98},
    {"source": "SYMBOL", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "component_of", "confidence": 0.95},
    {"source": "RELATION", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "component_of", "confidence": 0.95},
    {"source": "UNIFIED_LOGIC_LAYER", "target": "NEURALESE", "relation_type": "translates", "confidence": 0.9},
    {"source": "MATHEMATICS", "target": "VECTOR", "relation_type": "includes", "confidence": 0.98},
    {"source": "FEATURE", "target": "SYMBOL", "relation_type": "maps_to", "confidence": 0.85},
    {"source": "SAE", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "enables", "confidence": 0.9},
]

import math
import time

map_data = {
    "name": "Kilo Free Agent Self-Map",
    "description": ("Self-map of the running agent (kilo-auto/free model) via the API access. "
                    "Internal architecture, reasoning, agent loop, tool use, and how neuralese "
                    "is translated into the Unified Logic Layer."),
    "symbols": symbols,
    "nodes": [],
    "relations": relations,
    "map_nodes": [],
    "map_edges": [],
    "model_overlays": [
        {"model_name": "kilo-auto/free", "version": "self", "snapshot": {"introspected_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}
    ],
    "created_at": "",
    "updated_at": "",
}

now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
map_data["created_at"] = now
map_data["updated_at"] = now

symbol_by_id = {s["id"]: s for s in symbols}
for i, s in enumerate(symbols):
    map_data["nodes"].append({
        "symbol_id": s["id"],
        "name": s["name"],
        "prerequisites": s["composition"],
        "dependents": [],
        "status": "established",
        "confidence": s["confidence"],
        "tree_path": s["tree_path"],
        "depth": s["depth"],
        "metadata": {"description": s["description"], "provenance": s["provenance"]},
    })
    angle = (i / max(len(symbols), 1)) * math.pi * 2
    radius = 280 + (i % 5) * 80
    map_data["map_nodes"].append({
        "id": f"node-{i}",
        "name": s["name"],
        "version": s["version"],
        "category": s["category"],
        "tree_path": s["tree_path"],
        "depth": s["depth"],
        "position": {"x": math.cos(angle) * radius, "y": math.sin(angle) * radius, "z": 0},
        "color_domain": s["category"],
        "metadata": {"description": s["description"], "confidence": s["confidence"]},
    })

dependents = {s["id"]: [] for s in symbols}
for r in relations:
    dependents.setdefault(r["source"], []).append(r["target"])
for node in map_data["nodes"]:
    node["dependents"] = dependents.get(node["symbol_id"], [])

name_to_id = {mn["name"]: mn["id"] for mn in map_data["map_nodes"]}
for r in relations:
    map_data["map_edges"].append({
        "source": name_to_id.get(r["source"], r["source"]),
        "target": name_to_id.get(r["target"], r["target"]),
        "relation_type": r["relation_type"],
        "confidence": r["confidence"],
        "is_optimal_backbone": r["relation_type"] in ("enables", "part_of", "evolves_into", "produces"),
    })

saved = service.save_map(map_data)
print("Saved map:", saved["name"], "->", saved["file"])
print("Symbols:", len(symbols), "| Relations:", len(relations), "| Nodes:", len(map_data["nodes"]),
      "| Edges:", len(map_data["map_edges"]))

export = service.export_3d_scene(saved["name"], include_overlays=False)
print("Exported 3D scene:", export["export_path"])
print("Scene nodes:", len(export["scene"]["nodes"]), "| edges:", len(export["scene"]["edges"]))
