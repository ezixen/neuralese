"""Build the base ULL map from exact sciences outward, then save + export 3D scene.

This constructs the "best logic map" starting from the exact sciences
(LOGIC -> MATHEMATICS -> PHYSICS -> CHEMISTRY -> BIOLOGY) and expanding
outward to arts, history, and everything known to humans, with logical
connections between them. Saved as a named map in data/maps/ and exported
as ull_3d_scene.json for Unity consumption.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from api.service import ULLService  # noqa: E402

service = ULLService()

# ---------- Symbols: exact sciences first, then everything known ----------
symbols = [
    # ROOT
    {"id": "LOGIC", "name": "Logic", "version": "v1.0", "category": "logic",
     "description": "The foundation of all reasoning — valid inference and sound argument.",
     "composition": [], "aliases": ["FORMAL_LOGIC"], "confidence": 0.99,
     "provenance": "Aristotle, Organon; Boole, Laws of Thought",
     "tags": ["foundation", "reasoning", "inference"], "tree_path": "LOGIC", "depth": 0},
    {"id": "MATHEMATICS", "name": "Mathematics", "version": "v1.0", "category": "mathematics",
     "description": "The science of structure, quantity, space, and change — the language of exact science.",
     "composition": ["LOGIC"], "aliases": ["MATH"], "confidence": 0.98,
     "provenance": "Euclid, Elements; Newton/Leibniz, calculus",
     "tags": ["formal-science", "language"], "tree_path": "LOGIC/MATHEMATICS", "depth": 1},
    {"id": "SET_THEORY", "name": "Set Theory", "version": "v1.0", "category": "mathematics",
     "description": "Study of sets — collections of objects; basis of modern mathematics.",
     "composition": ["LOGIC"], "aliases": [], "confidence": 0.97,
     "provenance": "Georg Cantor, set theory",
     "tags": ["foundation", "collection"], "tree_path": "LOGIC/MATHEMATICS/SET_THEORY", "depth": 2},
    # PHYSICS
    {"id": "PHYSICS", "name": "Physics", "version": "v1.0", "category": "physics",
     "description": "The natural science of matter, motion, energy, and force.",
     "composition": ["MATHEMATICS"], "aliases": ["NATURAL_PHILOSOPHY"], "confidence": 0.98,
     "provenance": "Galileo, Newton",
     "tags": ["exact-science", "matter", "energy"], "tree_path": "LOGIC/MATHEMATICS/PHYSICS", "depth": 2},
    {"id": "CLASSICAL_MECHANICS", "name": "Classical Mechanics", "version": "v1.0", "category": "physics",
     "description": "Motion of bodies under forces — Newton's laws.",
     "composition": ["PHYSICS", "MATHEMATICS"], "aliases": ["NEWTONIAN_MECHANICS"],
     "confidence": 0.97, "provenance": "Newton, Principia",
     "tags": ["motion", "force", "determinism"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CLASSICAL_MECHANICS", "depth": 3},
    {"id": "GRAVITY", "name": "Gravity", "version": "v3.2", "category": "physics",
     "description": "Universal attractive force between masses.",
     "composition": ["MASS", "DISTANCE", "G_CONSTANT"], "aliases": ["UNIVERSAL_GRAVITATION"],
     "confidence": 0.95, "provenance": "Newton, Principia",
     "tags": ["force", "inverse-square", "fundamental"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CLASSICAL_MECHANICS/GRAVITY", "depth": 4},
    {"id": "GENERAL_RELATIVITY", "name": "General Relativity", "version": "v3.0", "category": "physics",
     "description": "Gravity as spacetime curvature — Einstein's field equations.",
     "composition": ["SPACETIME_CURVATURE", "STRESS_ENERGY_TENSOR", "EINSTEIN_FIELD_EQUATIONS"],
     "aliases": ["GR", "EINSTEIN_GRAVITY"], "confidence": 0.95,
     "provenance": "Einstein, 1915",
     "tags": ["relativity", "spacetime", "geometry"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY", "depth": 3},
    {"id": "QUANTUM_MECHANICS", "name": "Quantum Mechanics", "version": "v3.1", "category": "physics",
     "description": "Physics of the very small — quantized energy, wave-particle duality.",
     "composition": ["QUANTUM_STATE", "SUPERPOSITION", "UNCERTAINTY"], "aliases": ["QM"],
     "confidence": 0.93, "provenance": "Planck, Bohr, Heisenberg, Schrödinger",
     "tags": ["quantum", "probabilistic", "microscopic"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/QUANTUM_MECHANICS", "depth": 3},
    {"id": "THERMODYNAMICS", "name": "Thermodynamics", "version": "v1.0", "category": "physics",
     "description": "Heat, work, temperature, and energy transfer.",
     "composition": ["ENERGY", "ENTROPY"], "aliases": [], "confidence": 0.96,
     "provenance": "Carnot, Clausius, Kelvin",
     "tags": ["energy", "entropy", "laws"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/THERMODYNAMICS", "depth": 3},
    {"id": "ELECTROMAGNETISM", "name": "Electromagnetism", "version": "v1.0", "category": "physics",
     "description": "Electric and magnetic fields and their interactions.",
     "composition": ["CHARGE", "FIELD"], "aliases": ["EM"], "confidence": 0.97,
     "provenance": "Maxwell, Maxwell's equations",
     "tags": ["field", "force", "unification"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/ELECTROMAGNETISM", "depth": 3},
    # CHEMISTRY
    {"id": "CHEMISTRY", "name": "Chemistry", "version": "v1.0", "category": "chemistry",
     "description": "Study of matter, its properties, composition, and reactions.",
     "composition": ["PHYSICS"], "aliases": [], "confidence": 0.96,
     "provenance": "Lavoisier, modern chemistry",
     "tags": ["matter", "reaction", "molecule"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CHEMISTRY", "depth": 3},
    {"id": "ATOM", "name": "Atom", "version": "v1.0", "category": "chemistry",
     "description": "Smallest unit of an element retaining its properties.",
     "composition": ["NUCLEUS", "ELECTRON"], "aliases": [], "confidence": 0.98,
     "provenance": "Dalton, atomic theory",
     "tags": ["matter", "particle"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CHEMISTRY/ATOM", "depth": 4},
    # BIOLOGY
    {"id": "BIOLOGY", "name": "Biology", "version": "v1.0", "category": "biology",
     "description": "The study of life and living organisms.",
     "composition": ["CHEMISTRY", "PHYSICS"], "aliases": ["LIFE_SCIENCES"],
     "confidence": 0.95, "provenance": "Darwin, evolution",
     "tags": ["life", "organism", "evolution"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CHEMISTRY/BIOLOGY", "depth": 4},
    {"id": "EVOLUTION", "name": "Evolution", "version": "v1.0", "category": "biology",
     "description": "Change in heritable traits of populations over generations.",
     "composition": ["GENETICS", "NATURAL_SELECTION"], "aliases": [], "confidence": 0.97,
     "provenance": "Darwin, Wallace",
     "tags": ["change", "heredity", "species"],
     "tree_path": "LOGIC/MATHEMATICS/PHYSICS/CHEMISTRY/BIOLOGY/EVOLUTION", "depth": 5},
    # COMPUTER SCIENCE / AI
    {"id": "COMPUTER_SCIENCE", "name": "Computer Science", "version": "v1.0", "category": "computer_science",
     "description": "Study of computation, algorithms, and information processing.",
     "composition": ["MATHEMATICS", "LOGIC"], "aliases": ["CS"], "confidence": 0.96,
     "provenance": "Turing, von Neumann",
     "tags": ["computation", "algorithm", "information"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE", "depth": 2},
    {"id": "ARTIFICIAL_INTELLIGENCE", "name": "Artificial Intelligence", "version": "v1.0", "category": "computer_science",
     "description": "Systems that perform tasks requiring human-like intelligence.",
     "composition": ["COMPUTER_SCIENCE", "LOGIC", "MATHEMATICS"], "aliases": ["AI"],
     "confidence": 0.94, "provenance": "Turing, McCarthy",
     "tags": ["intelligence", "learning", "automation"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI", "depth": 3},
    {"id": "LARGE_LANGUAGE_MODEL", "name": "Large Language Model", "version": "v1.0", "category": "computer_science",
     "description": "AI trained on text to predict and generate language.",
     "composition": ["ARTIFICIAL_INTELLIGENCE", "NEURAL_NETWORK", "TRANSFORMER"],
     "aliases": ["LLM"], "confidence": 0.92, "provenance": "Vaswani et al., Transformer",
     "tags": ["language", "neural", "generative"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/LLM", "depth": 4},
    {"id": "NEURAL_NETWORK", "name": "Neural Network", "version": "v1.0", "category": "computer_science",
     "description": "Computational model inspired by biological neurons.",
     "composition": ["ARTIFICIAL_INTELLIGENCE", "MATHEMATICS"], "aliases": ["NN"],
     "confidence": 0.95, "provenance": "McCulloch & Pitts",
     "tags": ["neuron", "connectionism", "learning"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/NEURAL_NETWORK", "depth": 4},
    {"id": "TRANSFORMER", "name": "Transformer", "version": "v1.0", "category": "computer_science",
     "description": "Neural network architecture using self-attention.",
     "composition": ["NEURAL_NETWORK", "ATTENTION"], "aliases": [], "confidence": 0.94,
     "provenance": "Vaswani et al., 2017",
     "tags": ["attention", "architecture", "sequence"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/TRANSFORMER", "depth": 5},
    {"id": "ATTENTION", "name": "Attention", "version": "v1.0", "category": "computer_science",
     "description": "Mechanism to weight relevant parts of input differently.",
     "composition": ["NEURAL_NETWORK"], "aliases": ["SELF_ATTENTION"], "confidence": 0.93,
     "provenance": "Bahdanau; Vaswani et al.",
     "tags": ["weighting", "focus"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/ATTENTION", "depth": 5},
    # NEURALESE / ULL meta-layer
    {"id": "NEURALESE", "name": "Neuralese", "version": "v1.0", "category": "computer_science",
     "description": "The internal high-dimensional vector language of neural networks.",
     "composition": ["NEURAL_NETWORK", "ACTIVATION", "VECTOR"], "aliases": ["HIDDEN_LANGUAGE"],
     "confidence": 0.85, "provenance": "Andreas et al., 2017",
     "tags": ["internal", "vector", "opaque"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/NEURALESE", "depth": 5},
    {"id": "UNIFIED_LOGIC_LAYER", "name": "Unified Logic Layer", "version": "v1.0", "category": "computer_science",
     "description": "Shared semantic layer translating neuralese into human-understandable symbols.",
     "composition": ["LOGIC", "SYMBOL", "RELATION"], "aliases": ["ULL"], "confidence": 0.9,
     "provenance": "Neuralese Translator project",
     "tags": ["translation", "shared-language", "audit"],
     "tree_path": "LOGIC/MATHEMATICS/COMPUTER_SCIENCE/AI/ULL", "depth": 5},
    {"id": "SYMBOL", "name": "Symbol", "version": "v1.0", "category": "logic",
     "description": "A logical concept group — versioned, composable, human-readable.",
     "composition": ["LOGIC"], "aliases": ["KANJI"], "confidence": 0.96,
     "provenance": "Neuralese Translator project",
     "tags": ["concept", "versioned", "composable"],
     "tree_path": "LOGIC/SYMBOL", "depth": 1},
    {"id": "RELATION", "name": "Relation", "version": "v1.0", "category": "logic",
     "description": "A typed link between two symbols.",
     "composition": ["LOGIC", "SYMBOL"], "aliases": ["LINK"], "confidence": 0.96,
     "provenance": "Neuralese Translator project",
     "tags": ["link", "typed", "graph"],
     "tree_path": "LOGIC/RELATION", "depth": 1},
    # ARTS / HUMANITIES / HISTORY (outer layers)
    {"id": "ARTS", "name": "Arts", "version": "v1.0", "category": "interdisciplinary",
     "description": "Human creative expression — visual, musical, literary, performing.",
     "composition": ["LANGUAGE", "COGNITION"], "aliases": [], "confidence": 0.8,
     "provenance": "Human culture",
     "tags": ["creativity", "expression", "culture"],
     "tree_path": "LOGIC/COGNITION/ARTS", "depth": 3},
    {"id": "HISTORY", "name": "History", "version": "v1.0", "category": "interdisciplinary",
     "description": "Study of past events and their causal connections.",
     "composition": ["TIME", "HUMAN_SOCIETY", "RECORD"], "aliases": [], "confidence": 0.85,
     "provenance": "Herodotus, historiography",
     "tags": ["past", "narrative", "causality"],
     "tree_path": "LOGIC/COGNITION/HISTORY", "depth": 3},
    {"id": "PHILOSOPHY", "name": "Philosophy", "version": "v1.0", "category": "philosophy",
     "description": "Study of fundamental questions about existence, knowledge, values.",
     "composition": ["LOGIC", "COGNITION"], "aliases": [], "confidence": 0.9,
     "provenance": "Socrates, Plato, Aristotle",
     "tags": ["wisdom", "inquiry", "ethics"],
     "tree_path": "LOGIC/PHILOSOPHY", "depth": 1},
    {"id": "LANGUAGE", "name": "Language", "version": "v1.0", "category": "linguistics",
     "description": "System of communication using symbols and grammar.",
     "composition": ["COGNITION", "SYMBOL"], "aliases": [], "confidence": 0.93,
     "provenance": "Human cognition",
     "tags": ["communication", "symbol", "grammar"],
     "tree_path": "LOGIC/COGNITION/LANGUAGE", "depth": 2},
    {"id": "COGNITION", "name": "Cognition", "version": "v1.0", "category": "interdisciplinary",
     "description": "Mental processes of knowing — perception, memory, reasoning.",
     "composition": ["NEURAL_NETWORK", "PSYCHOLOGY"], "aliases": [], "confidence": 0.85,
     "provenance": "Cognitive science",
     "tags": ["mind", "thinking", "process"],
     "tree_path": "LOGIC/COGNITION", "depth": 1},
    {"id": "PSYCHOLOGY", "name": "Psychology", "version": "v1.0", "category": "interdisciplinary",
     "description": "Science of mind and behavior.",
     "composition": ["BIOLOGY", "COGNITION"], "aliases": [], "confidence": 0.88,
     "provenance": "Wundt, James",
     "tags": ["mind", "behavior", "science"],
     "tree_path": "LOGIC/COGNITION/PSYCHOLOGY", "depth": 2},
    {"id": "HUMAN_SOCIETY", "name": "Human Society", "version": "v1.0", "category": "interdisciplinary",
     "description": "Organized groups of humans with shared culture and institutions.",
     "composition": ["LANGUAGE", "PSYCHOLOGY"], "aliases": ["SOCIETY"], "confidence": 0.85,
     "provenance": "Sociology, anthropology",
     "tags": ["culture", "institution", "group"],
     "tree_path": "LOGIC/COGNITION/HUMAN_SOCIETY", "depth": 2},
    {"id": "ECONOMICS", "name": "Economics", "version": "v1.0", "category": "interdisciplinary",
     "description": "Study of production, distribution, and consumption of goods/services.",
     "composition": ["MATHEMATICS", "HUMAN_SOCIETY"], "aliases": [], "confidence": 0.85,
     "provenance": "Smith, Ricardo",
     "tags": ["value", "market", "allocation"],
     "tree_path": "LOGIC/MATHEMATICS/HUMAN_SOCIETY/ECONOMICS", "depth": 4},
    {"id": "ETHICS", "name": "Ethics", "version": "v1.0", "category": "philosophy",
     "description": "Moral principles governing behavior.",
     "composition": ["PHILOSOPHY", "HUMAN_SOCIETY"], "aliases": ["MORALITY"], "confidence": 0.88,
     "provenance": "Aristotle, Kant",
     "tags": ["right", "wrong", "value"],
     "tree_path": "LOGIC/PHILOSOPHY/ETHICS", "depth": 3},
]

# ---------- Relations ----------
relations = [
    # Logical backbone
    {"source": "LOGIC", "target": "MATHEMATICS", "relation_type": "enables", "confidence": 0.99,
     "evidence": "Mathematics built on formal logic"},
    {"source": "LOGIC", "target": "SET_THEORY", "relation_type": "part_of", "confidence": 0.97},
    {"source": "LOGIC", "target": "SYMBOL", "relation_type": "part_of", "confidence": 0.98},
    {"source": "LOGIC", "target": "RELATION", "relation_type": "part_of", "confidence": 0.98},
    {"source": "LOGIC", "target": "PHILOSOPHY", "relation_type": "enables", "confidence": 0.9},
    # Exact sciences backbone
    {"source": "MATHEMATICS", "target": "PHYSICS", "relation_type": "enables", "confidence": 0.99},
    {"source": "MATHEMATICS", "target": "COMPUTER_SCIENCE", "relation_type": "enables", "confidence": 0.98},
    {"source": "MATHEMATICS", "target": "ECONOMICS", "relation_type": "enables", "confidence": 0.85},
    {"source": "PHYSICS", "target": "CHEMISTRY", "relation_type": "enables", "confidence": 0.96},
    {"source": "PHYSICS", "target": "CLASSICAL_MECHANICS", "relation_type": "part_of", "confidence": 0.98},
    {"source": "CLASSICAL_MECHANICS", "target": "GRAVITY", "relation_type": "includes", "confidence": 0.97},
    {"source": "GRAVITY", "target": "GENERAL_RELATIVITY", "relation_type": "evolves_into", "confidence": 0.9},
    {"source": "PHYSICS", "target": "GENERAL_RELATIVITY", "relation_type": "includes", "confidence": 0.95},
    {"source": "PHYSICS", "target": "QUANTUM_MECHANICS", "relation_type": "includes", "confidence": 0.94},
    {"source": "PHYSICS", "target": "THERMODYNAMICS", "relation_type": "includes", "confidence": 0.95},
    {"source": "PHYSICS", "target": "ELECTROMAGNETISM", "relation_type": "includes", "confidence": 0.95},
    {"source": "CHEMISTRY", "target": "ATOM", "relation_type": "includes", "confidence": 0.98},
    {"source": "CHEMISTRY", "target": "BIOLOGY", "relation_type": "enables", "confidence": 0.94},
    {"source": "BIOLOGY", "target": "EVOLUTION", "relation_type": "includes", "confidence": 0.97},
    {"source": "BIOLOGY", "target": "PSYCHOLOGY", "relation_type": "enables", "confidence": 0.85},
    # AI / neuralese
    {"source": "COMPUTER_SCIENCE", "target": "ARTIFICIAL_INTELLIGENCE", "relation_type": "includes", "confidence": 0.97},
    {"source": "ARTIFICIAL_INTELLIGENCE", "target": "NEURAL_NETWORK", "relation_type": "includes", "confidence": 0.96},
    {"source": "ARTIFICIAL_INTELLIGENCE", "target": "LARGE_LANGUAGE_MODEL", "relation_type": "includes", "confidence": 0.93},
    {"source": "NEURAL_NETWORK", "target": "TRANSFORMER", "relation_type": "evolves_into", "confidence": 0.94},
    {"source": "NEURAL_NETWORK", "target": "ATTENTION", "relation_type": "includes", "confidence": 0.95},
    {"source": "NEURAL_NETWORK", "target": "NEURALESE", "relation_type": "produces", "confidence": 0.88},
    {"source": "LOGIC", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "enables", "confidence": 0.92},
    {"source": "SYMBOL", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "component_of", "confidence": 0.95},
    {"source": "RELATION", "target": "UNIFIED_LOGIC_LAYER", "relation_type": "component_of", "confidence": 0.95},
    {"source": "UNIFIED_LOGIC_LAYER", "target": "NEURALESE", "relation_type": "translates", "confidence": 0.9},
    # Arts/humanities outer layers
    {"source": "LOGIC", "target": "COGNITION", "relation_type": "enables", "confidence": 0.85},
    {"source": "COGNITION", "target": "PSYCHOLOGY", "relation_type": "part_of", "confidence": 0.9},
    {"source": "COGNITION", "target": "LANGUAGE", "relation_type": "produces", "confidence": 0.92},
    {"source": "LANGUAGE", "target": "ARTS", "relation_type": "enables", "confidence": 0.85},
    {"source": "COGNITION", "target": "ARTS", "relation_type": "enables", "confidence": 0.8},
    {"source": "COGNITION", "target": "HISTORY", "relation_type": "enables", "confidence": 0.82},
    {"source": "HUMAN_SOCIETY", "target": "HISTORY", "relation_type": "produces", "confidence": 0.9},
    {"source": "HUMAN_SOCIETY", "target": "ECONOMICS", "relation_type": "produces", "confidence": 0.88},
    {"source": "PHILOSOPHY", "target": "ETHICS", "relation_type": "includes", "confidence": 0.95},
    {"source": "HUMAN_SOCIETY", "target": "ETHICS", "relation_type": "enables", "confidence": 0.85},
]

# ---------- Build map ----------
map_data = {
    "name": "Base ULL Map — Exact Sciences to Everything Known",
    "description": ("Base Unified Logic Layer map built from the exact sciences "
                    "(LOGIC → MATHEMATICS → PHYSICS → CHEMISTRY → BIOLOGY) "
                    "expanding outward to AI, neuralese, arts, history, and "
                    "everything known to humans, with logical connections."),
    "symbols": symbols,
    "nodes": [],
    "relations": relations,
    "map_nodes": [],
    "map_edges": [],
    "model_overlays": [],
    "created_at": "",
    "updated_at": "",
}

import time
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
map_data["created_at"] = now
map_data["updated_at"] = now

# Convert symbols -> phylogenetic nodes + map_nodes
import math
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
        "metadata": {"description": s["description"], "provenance": s["provenance"], "tags": s["tags"]},
    })
    angle = (i / max(len(symbols), 1)) * math.pi * 2
    radius = 260 + (i % 5) * 70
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

# dependents from relations
dependents = {s["id"]: [] for s in symbols}
for r in relations:
    dependents.setdefault(r["source"], []).append(r["target"])
for node in map_data["nodes"]:
    node["dependents"] = dependents.get(node["symbol_id"], [])

# map_edges from relations
name_to_id = {mn["name"]: mn["id"] for mn in map_data["map_nodes"]}
for r in relations:
    map_data["map_edges"].append({
        "source": name_to_id.get(r["source"], r["source"]),
        "target": name_to_id.get(r["target"], r["target"]),
        "relation_type": r["relation_type"],
        "confidence": r["confidence"],
        "is_optimal_backbone": r["relation_type"] in ("enables", "part_of", "evolves_into"),
    })

saved = service.save_map(map_data)
print("Saved map:", saved["name"], "->", saved["file"])
print("Symbols:", len(symbols), "| Relations:", len(relations), "| Nodes:", len(map_data["nodes"]))

# Export 3D scene for Unity
export = service.export_3d_scene(saved["name"], include_overlays=False)
print("Exported 3D scene:", export["export_path"])
print("Scene nodes:", len(export["scene"]["nodes"]), "| edges:", len(export["scene"]["edges"]))
