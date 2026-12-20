# Neuralese Unified Logic Layer (ULL) 🧠

> **Making the hidden language of neural networks understandable — for humans and AIs alike.**

---

## 🌟 What Is This?

Imagine if you could **read the thoughts of an AI** — not just its output, but its actual internal reasoning. That's what **neuralese** is: the high-dimensional vector language that neural networks use to think, reason, and communicate internally.

This project builds a **Universal Logic Layer (ULL)** — a shared semantic layer that translates neuralese into human-understandable concepts, and gives AIs a common language to communicate with each other *and* with us.

---

## 🤔 Why Does This Matter?

### The Problem: AI's Hidden Language

When large language models "think," they don't use English. They use **neuralese** — high-dimensional vectors flowing through layers of a neural network. It's:

- **Opaque**: Humans can't read raw activations
- **Model-specific**: Each model develops its own dialect
- **Accidental**: Neuralese evolves randomly during training, not toward logical efficiency
- **Invisible**: We can't verify what models actually "know" or "think"

### The Opportunity: Design the Ideal Neuralese

Natural languages evolved over millennia with quirks, irregularities, and historical accidents (French spelling, anyone? :) ). **Neuralese doesn't have to repeat this.**

We can **design the ideal representation language from first principles** — a **Phylogenetic Vector Map** where every concept has a logical position derived from its scientific dependencies. Like Japanese kanji, each symbol represents a logical concept group, composable and versioned.

---

## 🎯 The Vision: Three Layers of Understanding

```
┌─────────────────────────────────────────────────────────────┐
│                    UNIFIED LOGIC LAYER (ULL)                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Symbols   │  │  Metadata   │  │      Relations      │  │
│  │  (Kanji)    │  │  (Why/What) │  │      (Links)        │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│  Model A      │     │  Model B      │     │  Human        │
│  Neuralese    │     │  Neuralese    │     │  Understanding│
└───────────────┘     └───────────────┘     └───────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              PHYLOGENETIC VECTOR MAP                        │
│  (The ideal neuralese: logical, compositional, universal)   │
│  ROOT: LOGIC & MATH → PHYSICS → CHEMISTRY → BIOLOGY → CS   │
│  Each node = ULL Symbol with metadata, versioned, auditable │
└─────────────────────────────────────────────────────────────┘
```

### 1. **Symbols (The "Kanji" Layer)**
Each symbol = a logical concept group (like `GRAVITY`, `QUANTUM_ENTANGLEMENT`). Symbols are:
- **Compositional**: `GRAVITY` + `FORCE` = `GRAVITATIONAL_FORCE`
- **Versioned**: `GRAVITY@v3.2` → `GRAVITY@v3.5` as understanding evolves
- **Human-readable**: Grounded in scientific terminology

### 2. **Metadata (The "Why/What" Layer)**
Every symbol carries rich metadata:
- **Scientific basis**: The underlying theory/law
- **Formula**: Mathematical formulation
- **Vector signature**: Statistical fingerprint of the activation pattern
- **Provenance**: Which model/data produced this mapping
- **Dependencies**: What other symbols this concept builds upon

### 3. **Relations (The "Links" Layer)**
Links between symbols form a knowledge graph:
- **Hierarchical**: `PHYSICS` → `MECHANICS` → `GRAVITY`
- **Causal**: `MASS` + `DISTANCE` → `GRAVITATIONAL_FORCE`
- **Analogical**: `GRAVITY` ~ `ELECTROSTATIC_FORCE` (inverse-square laws)
- **Cross-model alignment**: `ModelA:GRAVITY` ≡ `ModelB:GRAVITY`

---

## 🌳 The Phylogenetic Vector Map: The Ideal Neuralese

The **Phylogenetic Vector Map** is a hierarchical tree of logical dependencies — the "family tree" of all concepts. Each concept's position is determined by its prerequisites:

```
ROOT: LOGIC & MATHEMATICS
├─ SET_THEORY → TYPE_THEORY → CATEGORY_THEORY
├─ PROOF_THEORY → COMPUTABILITY → COMPLEXITY_THEORY
└─ INFORMATION_THEORY → ENTROPY → COMPRESSION

PHYSICS
├─ CLASSICAL_MECHANICS → NEWTONIAN_GRAVITY → ORBITAL_MECHANICS
├─ ELECTROMAGNETISM → MAXWELL_EQUATIONS → SPECIAL_RELATIVITY
├─ QUANTUM_MECHANICS → QUANTUM_ENTANGLEMENT → QUANTUM_FIELD_THEORY
└─ GENERAL_RELATIVITY → SPACETIME_CURVATURE → BLACK_HOLES

COMPUTER SCIENCE
├─ ALGORITHMS → DATA_STRUCTURES → COMPLEXITY_THEORY
├─ MACHINE_LEARNING → NEURAL_NETWORKS → TRANSFORMERS
└─ INTERPRETABILITY → SPARSE_AUTOENCODERS → UNIFIED_LOGIC_LAYER
```

**Why "Phylogenetic"?** Like a family tree, each concept inherits from its ancestors. You can't have `GENERAL_RELATIVITY` without `SPACETIME_CURVATURE`, which needs `METRIC_TENSOR`, which needs `DIFFERENTIAL_GEOMETRY`.

---

## 🤝 Cross-Model Communication: AIs Talking to AIs

The ULL enables **efficient cross-model communication**:

```
Model A → Model B:  🜨 GRAVITY @v3.2 {context: orbital_mechanics}
Model B → Model A:  ✓ ACK 🜨 GRAVITY @v3.1 {delta: relativistic_correction}
Model A → Model B:  🔍 QUERY 🜨 GRAVITY @v3.2 {missing: frame_dragging}
Model B → Model A:  📚 EXPLAIN 🜨 GRAVITY @v3.2 {adds: GR_correction, Kerr_metric}
```

Instead of exchanging 4096-dimensional vectors, models exchange **symbols with metadata** — orders of magnitude more efficient, and humans can read the exchange log!

### Vector Sharing Metadata Mapping

Each symbol carries rich metadata that enables precise vector sharing:

```json
{
  "symbol_id": "GRAVITY",
  "version": "v3.5",
  "tree_path": "LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
  "vector_signature": {
    "mean_activation": 0.72,
    "std_activation": 0.15,
    "sparsity": 0.87,
    "top_dimensions": [1847, 3201, 4112, 987, 2341],
    "cosine_similarity_ref": [0.94, 0.91, 0.89],
    "layer_range": [8, 24],
    "position_pattern": "physics_concept_token"
  },
  "components": ["STRESS_ENERGY_TENSOR", "METRIC_TENSOR", "G_CONSTANT", "SPEED_OF_LIGHT"],
  "provenance": "Physics training corpus, Einstein 1915 GR papers, modern GR textbooks",
  "confidence": 0.97,
  "regimes": ["NEWTONIAN", "POST_NEWTONIAN", "STRONG_FIELD", "QUANTUM_GRAVITY_BOUNDARY"]
}
```

This metadata allows models to:
- **Align vectors** across architectures via cosine similarity references
- **Share only relevant dimensions** (top_dimensions) instead of full vectors
- **Negotiate regimes** (Newtonian, post-Newtonian, strong-field, quantum boundary)
- **Track provenance** for audit trails

### Kanji-Style Shorthand Building

Like Japanese kanji, ULL symbols compose into complex concepts:

```
GRAVITY + FORCE = GRAVITATIONAL_FORCE
QUANTUM_MECHANICS + GENERAL_RELATIVITY = QUANTUM_GRAVITY
ENTROPY + INFORMATION_THEORY = BLACK_HOLE_THERMODYNAMICS
MASS + ENERGY = MASS_ENERGY_EQUIVALENCE
```

Each compound symbol inherits metadata from its components, with version tracking:

```
GRAVITATIONAL_FORCE@v1.0 = GRAVITY@v3.5 + FORCE@v2.0
  → components: [GRAVITY@v3.5, FORCE@v2.0]
  → confidence: min(0.97, 0.99) * 0.95 = 0.92
```

This mirrors how Japanese kanji compose: `学` (learn) + `校` (school) = `学校` (school), `学` + `生` (life) = `学生` (student).

### Why This Matters: Preventing Accidental Neuralese

**Current state**: Neuralese evolves accidentally during training — random, opaque, model-specific.

**Our approach**: Design the ideal neuralese *first* (the Phylogenetic Vector Map), then guide models toward it.

Benefits:
- **No accidental drift** — Models converge to the Phylogenetic Vector Map
- **Instant interoperability** — New models can use the map immediately
- **Human oversight** — Every symbol is auditable, versioned, grounded in science
- **Gap detection** — Missing concepts are explicitly mapped, not silently absent
- **Reverse engineering** — We can possibly decode existing models' neuralese by mapping to ULL,
  or at least have chance to figured, since they used human science to do it somewhere down the line, if it's anything similar to this.

### Reverse Understanding: Decoding Existing Models

Even without white-box access, we can:
1. **Probe models** with calibrated prompts to elicit neuralese patterns
2. **Map activations** to ULL symbols via SAE features
3. **Build translation layers** from model-specific neuralese → ULL
4. **Compare across models** to find universal vs. model-specific concepts

This lets us "reverse understand" what models already developed, then guide them toward the Phylogenetic Vector Map.

---

## 🔬 What We've Built (And It Works, but only a simple, test version.)

### ✅ Core ULL Framework
- **Symbol system** with versioning, compositionality, tree paths
- **Metadata schema** with scientific basis, formulas, provenance
- **Relation graph** with 20+ relation types, path finding, cross-model alignment
- **Phylogenetic tree** — 68-node DAG, no cycles, gap detection, subtree extraction

### ✅ ULL-Enhanced Skills (For Simpler Models)
- **FeatureDetector** — Maps SAE features → ULL symbols with metadata
- **AttentionAnalyzer** — Maps attention patterns → ULL relation types
- **SteeringGuide** — ULL-guided activation steering interventions

### ✅ Cross-Model Communication Test
We ran a full ULL communication test between two "models" (simulated):

| Round | Test | Result |
|-------|------|--------|
| 1 | GRAVITY exchange | v3.2 ↔ v3.5, 4 prerequisites detected |
| 2 | Prerequisite fulfillment | All 4 integrated with delta analysis |
| 3 | QUANTUM_GRAVITY disagreement | Resolved via CONSENSUS_BENCHMARK + EVIDENCE_WEIGHTING |
| **Result** | **Unified QUANTUM_GRAVITY v2.0** | 6 frameworks, confidence 0.367 |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- `torch`, `transformers`, `numpy`
- OpenRouter API key (for Free models) — add to `local-secrets/.env`

### Installation
```bash
git clone https://github.com/ezixen/neuralese.git
cd neuralese
python -m pip install -r requirements.txt  # or run scripts/setup_env.py
```

### Run the Pipeline Test
```bash
python scripts/test_pipeline.py
```
This runs the full ULL pipeline on synthetic data — no model loading required!

### Explore the Phylogenetic Tree
```python
from src.ull.phylogenetic import build_core_phylogenetic_tree

tree = build_core_phylogenetic_tree()
print(f"Nodes: {len(tree.nodes)}")
print(f"Roots: {tree._roots}")

# Explore GRAVITY
grav = tree.nodes['GRAVITY']
print(f"Path: {grav.tree_path}")
print(f"Prerequisites: {grav.prerequisites}")

# Find gaps
gaps = tree.get_gaps('GENERAL_RELATIVITY')
print(f"Gaps: {gaps}")
```

---

## 🗺️ Project Structure

```
neuralese/
├── README.md                    # This file
├── neuralese_explained.md       # Deep dive: neuralese, ULL, phylogenetic map
├── neuralese_plans.md           # 6-phase implementation plan
├── AGENTS.md                    # Project rules & conventions
├── docs/
│   ├── ull_schema.md            # ULL data structure spec (JSON-LD/RDF)
│   ├── reality_check.md         # Neuralese: research-only, not deployed
│   └── ull_schema.md            # ULL data structure spec
├── data/
│   ├── ull_vocabulary.jsonl     # 50+ core symbols
│   └── phylogenetic_tree.json   # Serialized phylogenetic tree (68 nodes)
├── src/
│   ├── ull/                     # ULL CORE MODULES
│   │   ├── symbol.py            # Symbols with versioning, tree_path
│   │   ├── metadata.py          # Scientific basis, vector signature
│   │   ├── relations.py         # 20+ relation types, graph traversal
│   │   └── phylogenetic.py      # Phylogenetic tree, gap detection
│   └── skills/                  # ULL-ENHANCED SKILLS
│       ├── feature_detector.py  # SAE feature → ULL symbol mapping
│       ├── attention_analyzer.py # Attention → ULL relations
│       └── steering_guide.py    # ULL-guided activation steering
├── scripts/
│   ├── test_pipeline.py         # Full ULL pipeline test
│   └── api_client.py            # OpenRouter client for Nemotron
├── api/                         # FastAPI bridge (React editor → Python core)
│   ├── main.py                  # FastAPI app + endpoints
│   ├── service.py               # Service layer wrapping src/ull + src/translator
│   ├── models.py                # Pydantic models (Symbol, Map, Relation, …)
│   └── routers/                 # (planned) route modules
├── app/
│   ├── streamlit_app.py         # Streamlit UI (legacy)
│   └── editor/                  # React + Vite editor (primary)
│       ├── src/
│       │   ├── App.tsx          # Map canvas, inspector, symbol picker
│       │   ├── lib/api.ts       # API client mirroring Pydantic models
│       │   └── App.css          # Dark-theme styles
│       └── dist/                # Production build
└── notebooks/                   # Jupyter notebooks for exploration
```

---

## 🔬 Reality Check: Where We Are

**Neuralese is currently a research phenomenon**, not deployed in commercial AI systems.

- ✅ **LatentMAS** (ICML 2026) — passes latent representations between agents
- ✅ **Interlat** (ACL 2026) — transmits hidden states between agents  
- ✅ **Andreas et al. (2017)** — coined "neuralese" for multi-agent RL
- ❌ **No commercial model** (GPT, Claude, Gemini) uses neuralese in production
- ❌ **No commercial API** exposes hidden states/KV caches

**Our approach**: Build the oversight infrastructure *before* neuralese becomes a deployed reality — exactly what Microsoft's "AI Safety Can't Wait" white paper calls for.

---

## 🤝 Contributing

We welcome contributions! See `CONTRIBUTING.md` for guidelines.

### Priority Areas
1. **Expand phylogenetic tree** — Add more scientific concepts with logical dependencies
2. **Improve skills** — Better feature detection, attention analysis, steering
3. **Cross-model benchmarks** — Test alignment across more model families
4. **UI/Visualization** — Interactive phylogenetic tree explorer (Streamlit + 3D Unity / Unreal Engine model)

---

## 🎮 Next Step: 3D ULL Model in Unity (or Unreal Engine)

Right now, the Unified Logic Layer (ULL) and Phylogenetic Vector Map live primarily in Markdown and JSON files. Our next major step is to build an **interactive 3D model of the ULL and its neuralese connections in Unity (or Unreal Engine)** so the optimal representation isn't just trapped in an `.md` file:

- **See the Most Optimal Connections in 3D**: Visualize concepts, logical prerequisites, and typed relations as an explorable 3D network so humans and researchers can inspect the cleanest, most optimal connection topology directly.
- **Model-Specific Versions & Visual Comparison**: Any AI model can project **its own version** of the ULL onto this shared 3D structure. We can **save, load, and visually compare** different models' ULL maps side-by-side or overlaid — making it obvious how each model thinks, where concepts cluster, and where gaps or conflicting connections exist.
- **Collaborative Optimal Basis for Shared Learning**: Instead of each model operating in an isolated dialect, models can **collaborate on refining the most optimal 3D ULL version** together — and then **learn from that shared optimal baseline** as a common visual and structural foundation for both humans and AIs.

---

## 🧩 React/Vite Editor + FastAPI Bridge (Primary Editor)

For day-to-day map creation and editing, we added a **React + Vite editor** (`app/editor/`) served by a **FastAPI bridge** (`api/`) that wraps the Python core (`src/`). React is faster and simpler to iterate on than Unity, so it's now the primary editor; Unity remains the immersive 3D viewer on the side.

### How it works

```
React Editor (:5173)  ──HTTP/JSON──  FastAPI (:8000)  ──Python──  src/ull, src/translator
                                              │
                                              └──► data/maps/*.json   (saved maps)
                                              └──► data/exports/*_ull_3d_scene.json  (for Unity)
```

### Features
- **Create, save, load, delete ULL maps** under a custom name — each map stores symbols, phylogenetic nodes, relations, 3D node positions, and model overlays
- **Symbol library** — browse all 100 ULL symbols (GRAVITY, MASS, FORCE, GR_GRAVITY, etc.) and add them as nodes to a map
- **3D canvas** — drag nodes to reposition, click two nodes to create a typed relation, see connections as a force-directed-style graph
- **Node inspector** — edit name, category, tree_path, depth, position (x/y/z), and color domain per node
- **Translate neuralese → English** via the rule-based translator
- **Export 3D scene for Unity** — writes `ull_3d_scene.json` (nodes[], edges[], model_overlays[]) exactly per `ARCHITECTURE.md` §8, ready for the Unity viewer to load
- **Self-map via API** — `POST /api/v1/self-map` (or `scripts/self_map_agent.py`) asks a model to map itself as a ULL map, saves it as a named map, and exports the 3D scene. `GET /api/v1/models` lists available free models. (OpenRouter free tier is rate-limited; use a kilo free model or run OpenRouter models the next day.)

### Self-map example
```bash
# Agent self-map via API (saves "Kilo Free Agent Self-Map" + exports 3D scene)
C:\.venv\Scripts\python.exe scripts/self_map_agent.py

# Or via the API directly (OpenRouter, rate-limited on free tier today):
curl -X POST http://127.0.0.1:8000/api/v1/self-map \
  -H "Content-Type: application/json" \
  -d '{"map_name":"Nemotron Self-Map"}'
```

### Run it
```bash
# Terminal 1 — Python API bridge
C:/.venv/Scripts/python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — React editor (requires Node.js)
cd app/editor
npm install
npm run dev   # opens http://localhost:5173
```

You can build maps in React, export them as `ull_3d_scene.json`, then open them in Unity for immersive 3D exploration — both tools share the same map data.

---

## 🌈 Future Idea: Rainbow Table Color Compression for Kanji

> **This is just an idea — not planned for implementation.**

One possible future direction: compress ULL kanji symbols into a **rainbow table of colors**, where each kanji (newly assigned or old) is assigned a distinct color. Computers could then communicate using **spectrum-analysis-style images** — color-coded visual patterns — instead of text or raw vectors. The receiver would retranslate the colors back to ULL symbols, then to English.

For now, though, **humanly understandable kanji** (newly assigned and old) may be the more efficient path. The priority remains building the **"perfect" ULL in Unity** so every model can:

- Use the shared ULL
- Show its own vectors
- Explain its logic for connections
- Find mistakes
- Understand new logic for models
- Create new, clean models based on the ULL

Once we achieve a good enough ULL, we'd have clean, good vectoring for efficient communication — so humans can understand neuralese once again, if it's based on this logic.

---

## 🔧 VS Code OpenRouter Integration

VS Code has built-in OpenRouter support via extensions. Here's how to use it for neuralese testing:

### 1. Install OpenRouter Extension
- Open VS Code Extensions (Ctrl+Shift+X)
- Search for "OpenRouter" or "AI Chat"
- Install an extension that supports OpenRouter (e.g., "CodeGPT", "Continue", "Twinny")

### 2. Configure OpenRouter API Key
- Open VS Code Settings (Ctrl+,)
- Search for "OpenRouter" or the extension name
- Add your OpenRouter API key (get free key at https://openrouter.ai/keys)

### 3. Use Free Models for ULL Testing
In the chat interface, select a free model.

### 4. Test ULL Communication in VS Code Chat
Copy this prompt into the chat:

```
You are an advanced language model with internal neural representations (neuralese). 
We use the Unified Logic Layer (ULL) to represent concepts as symbols with metadata.

Symbol ID: GRAVITY
Version: v3.2
Tree Path: LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY
Basis: Newton's law of universal gravitation
Formula: F = G(m1*m2/r^2)
Components: MASS, DISTANCE, G_CONSTANT
Provenance: Physics training corpus, Newton's Principia
Confidence: 0.94

Please provide your internal ULL representation of this concept, including:
1. Your version
2. Tree path in your phylogenetic map
3. Any delta if versions differ
4. Any missing prerequisites you detect

Respond in ULL format with version, tree_path, metadata, components, confidence.
```

### 5. Compare Models Side-by-Side
Open multiple chat tabs with different free models and send the same ULL symbol to each. Compare their responses for:
- Version differences
- Tree path alignment
- Prerequisite detection
- Delta analysis quality

### 6. Automated Testing via Script
For automated testing of multiple models, use our script:

```bash
# Set your OpenRouter API key
export OPENROUTER_API_KEY="your_key_here"

# Run automated tests
python scripts/test_free_models.py --output results.json

# View results
cat results.json | jq '.[] | {model: .model_name, success: .success, understands_ull: .understands_ull}'
```

---

## 📚 Key References

- **Andreas, Dragan, & Klein (2017)** — "Translating Neuralese" (arXiv:1704.06960)
- **Templeton et al. (2026, Anthropic)** — "Scaling Monosemanticity" (arXiv:2605.29358)
- **Zou et al. (2023)** — "Representation Engineering" (arXiv:2310.01405)
- **LatentMAS** (ICML 2026) — Latent multi-agent systems
- **Interlat** (ACL 2026) — Latent space communication
- **Microsoft (Dec 2026)** — "AI Safety Can't Wait" white paper

---

## 💭 Final Thought

> **We're not just translating neuralese. We're inventing the neuralese that should exist — then guiding models toward it.**

The goal isn't just to understand what AIs are thinking. It's to give them (and us) a **better language for thinking** — one that's logical, compositional, universal, and grounded in human knowledge, and AI discovered as well for humans and AIs alike.

The day has come when AIs develop their own internal languages, so let's make sure those languages are ones we can read, audit, and trust.

---

## 🙏 Thank You & Open Source References

This project stands on the shoulders of many excellent open-source tools. We leaned on their ideas and patterns while building the Neuralese ULL editor:

### 3D graph visualization & knowledge graphs
- **[corbin-c/wiki-tree](https://github.com/corbin-c/wiki-tree)** — Interactive 3D force-directed visualization of Wikipedia articles (React / Redux / Three.js / Web workers). Pattern source for off-main-thread graph state and click-to-focus node inspection. (GPL-3.0)
- **[cdeust/neural-graph-visualizer](https://github.com/cdeust/neural-graph-visualizer)** — Zero-dependency Three.js knowledge graph with pathway-aware layouts, bloom, and flow particles. Inspired our node/edge rendering and layout strategies. (MIT)
- **[imadcat/knowledge-graph-visualizers](https://github.com/imadcat/knowledge-graph-visualizers)** — Wikidata 3D Explorer powered by 3d-force-graph; live SPARQL traversal and focus-mode camera. (MIT)
- **[Louis3797/wikipedia-graph](https://github.com/Louis3797/wikipedia-graph)** — 3D Wikipedia graph with React Three Fiber and react-force-graph. (MIT)
- **[briansunter/wikipedia-3d-embeddings](https://github.com/briansunter/wikipedia-3d-embeddings)** — Wikipedia articles in 3D via UMAP-reduced embeddings and @react-three/fiber. (MIT)
- **[3ni8ma/Knowledge-Globe](https://github.com/3ni8ma/Knowledge-Globe)** — Interactive 3D encyclopedia on a rotating globe with bloom and neural view. (MIT)
- **[lyon-industries/graphrag-workbench](https://github.com/lyon-industries/graphrag-workbench)** — 3D knowledge graph from GraphRAG with community detection and entity inspection. (MIT)

### Neural network visualization (Unity)
- **[stefsietz/nn-visualizer](https://github.com/stefsietz/nn-visualizer)** — Unity 3D neural network visualizer loading TensorFlow weights/activations as JSON. Closest prior art for our Unity↔Python activations bridge.
- **[maderix/NetRunner](https://github.com/maderix/NetRunner)** — Unity3D neural net visualizer using Baracuda/ONNX. (MIT)
- **[Criscraft/DeepVisionVR](https://github.com/Criscraft/DeepVisionVR)** — Immersive VR CNN visualization with a Python↔Unity bridge.

### Core technologies we build on
- **[React](https://react.dev/)**, **[Vite](https://vitejs.dev/)**, **[TypeScript](https://www.typescriptlang.org/)** — Editor frontend
- **[FastAPI](https://fastapi.tiangol.com/)** — API bridge (`api/`)
- **[Three.js](https://threejs.org/)** / **[react-force-graph](https://github.com/vasturiano/react-force-graph)** / **[3d-force-graph](https://github.com/vasturiano/3d-force-graph)** — 3D graph rendering
- **[PyTorch](https://pytorch.org/)**, **[transformers](https://huggingface.co/docs/transformers)** — Python ML core
- **[Unity](https://unity.com/)** — Immersive 3D viewer (`unity_ull_visualization/`)

---

**Built with curiosity** by ezixen.  
**Repository**: https://github.com/ezixen/neuralese  
**License**: MIT
