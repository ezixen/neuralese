# Neuralese Unified Logic Layer (ULL) Project Plan

## Project Vision

Build a **Unified Logic Layer (ULL)** with a **Phylogenetic Vector Map** — a shared, human-understandable semantic layer that sits above the raw neuralese of individual models. The ULL assigns **symbols** (like Japanese kanji) to vector groups, attaches **metadata** (what/why/how), defines **relations** (links between concepts), and organizes everything into a **phylogenetic tree of logical dependencies** — the ideal neuralese that should exist.

**Key constraints:**
- **No local model execution** — we use free APIs (OpenRouter) or published research data
- **No new model training** — we use existing models via free APIs
- **Research-first** — build on published papers (Andreas 2017, Templeton 2026, Zou 2023, Nanda 2023, Cunningham 2023, LatentMAS 2026, Interlat 2026)
- **Skills for simpler models** — modular skills that smaller models can use
- **No paid services** — free tiers only
- **Reality-grounded** — neuralese is currently a research phenomenon, not deployed in commercial models

---

## Core Architecture: The ULL Stack with Phylogenetic Map

```
┌─────────────────────────────────────────────────────────────┐
│                    UNIFIED LOGIC LAYER (ULL)                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Symbols   │  │  Metadata   │  │  Relations  │         │
│  │  (Kanji)    │  │  (Why/What) │  │  (Links)    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│  Model A      │     │  Model B      │     │  Model C      │
│  Neuralese    │     │  Neuralese    │     │  Neuralese    │
│  (Raw Vectors)│     │  (Raw Vectors)│     │  (Raw Vectors)│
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

### Three Core Components + Phylogenetic Map

| Component | Purpose | Example |
|-----------|---------|---------|
| **Symbols** | Logical concept groups (kanji-like) | `🜨 GRAVITY`, `🜨 QUANTUM_ENTANGLEMENT` |
| **Metadata** | What/why/how for each symbol | Basis, formula, provenance, confidence |
| **Relations** | Links between symbols | Hierarchical, causal, compositional, analogical, cross-model |
| **Phylogenetic Map** | Tree of logical dependencies | LOGIC → PHYSICS → GRAVITY → NEWTONIAN/GR |

---

## Phase 1: Research, Reality Check & ULL Schema Design (Weeks 1-4)

### Goals
- Survey SAE literature, cross-model alignment papers, representation engineering
- **Document reality check**: Neuralese is research-only (LatentMAS, Interlat, Andreas 2017), not deployed
- Define ULL data structures: Symbol, Metadata, Relation schemas (JSON-LD/RDF)
- **Add phylogenetic tree structure to ULL schema** (parent/child dependencies, logical prerequisites)
- Build prototype: SAE → ULL symbol mapper on synthetic data
- Create initial symbol vocabulary from physics/math/CS ontologies

### Deliverables
- [ ] `docs/ull_schema.md` — ULL data structure specification (with phylogenetic tree fields)
- [ ] `src/ull/symbol.py` — Symbol class with versioning, compositionality, **tree position fields**
- [ ] `src/ull/metadata.py` — Metadata schema (basis, formula, provenance, confidence, **tree_path**)
- [ ] `src/ull/relations.py` — Relation types (hierarchical, causal, compositional, analogical, cross-model, **tree_edges**)
- [ ] `src/ull/phylogenetic.py` — **NEW: Phylogenetic tree structure, logical dependency resolution, gap detection**
- [ ] `data/ull_vocabulary.jsonl` — Initial symbol vocabulary (physics, math, CS, neuralese)
- [ ] `notebooks/01_ull_schema_design.ipynb` — Schema exploration notebook
- [ ] `docs/reality_check.md` — **NEW: Documented reality check with sources**

### Success Criteria
- ULL schema supports versioning, compositionality, cross-model alignment, **phylogenetic tree position**
- Initial vocabulary covers 100+ core scientific concepts with **tree_path** metadata
- Schema validates against JSON-LD/RDF standards
- Reality check document cites all sources (Snopes, Axios, Mashable, ACL 2026, ICML 2026)

---

## Phase 2: Symbol Extraction, Metadata & Phylogenetic Tree Construction (Weeks 5-8)

### Goals
- Extract SAE features from Nemotron 3.5 Super / Ultra 3.0 via OpenRouter API
- Map features to ULL symbols with metadata (basis, formula, provenance)
- Build FeatureDetector skill: detects active ULL symbols in neuralese
- Build AttentionAnalyzer skill: maps attention patterns to ULL relations
- **Construct phylogenetic tree** from scientific dependency graphs (prerequisite graphs from textbooks, Wikipedia, arXiv categories)

### Deliverables
- [ ] `scripts/api_client.py` — OpenRouter client for Nemotron models
- [ ] `scripts/extract_features.py` — SAE feature extraction via API
- [ ] `src/ull/mapper.py` — SAE feature → ULL symbol mapper
- [ ] `src/ull/phylogenetic.py` — **Phylogenetic tree: build from dependency graphs, logical prerequisite resolution, gap detection**
- [ ] `src/skills/feature_detector.py` — Detects active ULL symbols (updated with tree_path)
- [ ] `src/skills/attention_analyzer.py` — Maps attention to ULL relations (updated)
- [ ] `data/ull_mappings.jsonl` — Feature-to-symbol mappings with metadata
- [ ] `data/phylogenetic_tree.json` — **NEW: Serialized phylogenetic tree with logical dependencies**
- [ ] `notebooks/02_symbol_extraction.ipynb` — Extraction and mapping notebook
- [ ] `notebooks/02b_phylogenetic_tree.ipynb` — **NEW: Tree construction and visualization**

### Success Criteria
- 500+ SAE features mapped to ULL symbols with metadata
- FeatureDetector identifies ULL symbols in synthetic neuralese with **tree_path**
- AttentionAnalyzer maps attention patterns to ULL relation types
- **Phylogenetic tree covers 500+ concepts with logical prerequisite edges**
- Gap detection identifies missing prerequisites in synthetic test cases

---

## Phase 3: Cross-Model Communication & Phylogenetic Protocol (Weeks 9-12)

### Goals
- Implement ULL symbol exchange protocol between models
- Test cross-model alignment on shared benchmarks
- Build disagreement detection and resolution protocol
- Create SteeringGuide skill: interventions to align neuralese with ULL
- **Test phylogenetic map as communication protocol** between Nemotron versions

### Deliverables
- [ ] `src/ull/protocol.py` — Symbol exchange protocol (request/response/ack with tree_path)
- [ ] `src/ull/alignment.py` — Cross-model symbol alignment engine (using phylogenetic tree)
- [ ] `src/ull/disagreement.py` — Disagreement detection and resolution (using tree for resolution)
- [ ] `src/skills/steering_guide.py` — ULL-guided steering interventions (updated with phylogenetic targeting)
- [ ] `scripts/cross_model_test.py` — Cross-model communication test
- [ ] `notebooks/03_cross_model_communication.ipynb` — Communication experiments
- [ ] `notebooks/03b_phylogenetic_communication.ipynb` — **NEW: Tree-based protocol tests**

### Success Criteria
- Two models exchange ULL symbols and detect version mismatches via **tree_path comparison**
- Disagreement protocol resolves differences using **phylogenetic tree as arbiter**
- SteeringGuide pushes neuralese toward ULL-aligned directions with **phylogenetic targeting**
- Models can request missing branches from phylogenetic map

---

## Phase 4: Human Translation, UI & Phylogenetic Visualization (Weeks 13-16)

### Goals
- Build NeuraleseTranslator: neuralese → ULL symbols → human explanation
- Create Streamlit/Gradio UI for interactive exploration
- Implement "where words are missing" compositional explanations
- Add audit logging for all ULL changes
- **Build phylogenetic tree visualization** in UI (interactive, zoomable, searchable)

### Deliverables
- [ ] `src/translator.py` — Neuralese → ULL symbols → human explanation (updated with tree context)
- [ ] `app/` — Streamlit/Gradio UI with:
  - Token-level ULL symbol highlights with **tree_path**
  - Attention graph with ULL relation labels
  - Layer scrubber with ULL evolution
  - Translation panel with metadata + **tree context**
  - Steering controls with ULL alignment preview
  - **Phylogenetic tree visualization** (interactive, zoomable, searchable, gap highlighting)
- [ ] `src/ull/compositional.py` — Compositional explanations for missing terms
- [ ] `src/ull/audit.py` — Audit logging for ULL changes
- [ ] `notebooks/04_human_translation.ipynb` — Translation examples
- [ ] `notebooks/04b_tree_visualization.ipynb` — **NEW: Tree visualization notebook**

### Success Criteria
- UI shows real-time neuralese → ULL → English translation with **phylogenetic context**
- Compositional explanations work for concepts without human terms
- Audit log captures all ULL symbol versions and changes
- **Tree visualization allows navigation, search, gap highlighting, version history**

---

## Phase 5: Directed Evolution Toward Phylogenetic Map (Weeks 17-24)

### Goals
- Fine-tune models with ULL auxiliary loss (on free GPU via Colab/Kaggle)
- Measure evolution metrics: monosemanticity, compositionality, alignment, **tree_coverage**
- Iterate steering interventions based on metrics
- **Train models to reshape vector layout to phylogenetic map**
- Publish ULL specification, phylogenetic map, and open-source tools

### Deliverables
- [ ] `scripts/train_ull_aux.py` — Fine-tuning with ULL auxiliary loss (includes phylogenetic loss)
- [ ] `src/ull/metrics.py` — Evolution metrics (monosemanticity, compositionality, alignment, **tree_coverage**, **logical_consistency**, **gap_detection_rate**)
- [ ] `scripts/evolution_experiment.py` — Directed evolution experiment runner
- [ ] `research/neuralese_evolution.md` — Findings and metrics
- [ ] `docs/ull_spec.md` — Complete ULL specification
- [ ] `docs/phylogenetic_map_spec.md` — **NEW: Phylogenetic map specification**
- [ ] `README.md` — Installation and usage guide

### Success Criteria
- Monosemanticity > 0.9, Compositionality > 0.85, Alignment > 0.95
- **Tree Coverage > 95%, Logical Consistency > 0.98, Gap Detection Rate > 0.9**
- Compression ratio > 100:1 (vector dims / ULL symbols)
- ULL specification, phylogenetic map spec, and tools open-sourced

---

## Phase 6: Ecosystem, Standards & Phylogenetic Map Publication (Weeks 25+)

### Goals
- Define ULL interchange format (JSON-LD / RDF)
- Build model-agnostic ULL library
- Create benchmark suite for neuralese interpretability
- Establish governance for ULL symbol versioning
- **Publish phylogenetic vector map as open standard**

### Deliverables
- [ ] `docs/ull_interchange_format.md` — JSON-LD/RDF schema
- [ ] `docs/phylogenetic_interchange_format.md` — **NEW: Tree serialization format**
- [ ] `src/ull/library.py` — Model-agnostic ULL Python library
- [ ] `tests/ull_benchmarks.py` — Benchmark suite
- [ ] `docs/governance.md` — ULL symbol versioning governance
- [ ] `CONTRIBUTING.md` — Contribution guidelines
- [ ] **Publish phylogenetic vector map as open standard** (GitHub, Zenodo, arXiv)

### Success Criteria
- ULL interchange format validated by external implementers
- Benchmark suite runs on 3+ model families
- Governance process documented and operational
- **Phylogenetic map published and citable**

---

## Repository Structure

```
D:\dev\neuralese\
├── AGENTS.md                    # Project rules
├── neuralese_explained.md       # ULL vision document (with reality check & phylogenetic map)
├── neuralese_plans.md           # This plan file
├── README.md                    # Project overview, install, usage
├── .gitignore                   # Excludes .env, scratch, artifacts
├── docs/
│   ├── ull_schema.md            # ULL data structure spec
│   ├── ull_interchange_format.md # JSON-LD/RDF schema
│   ├── ull_spec.md              # Complete ULL specification
│   ├── phylogenetic_map_spec.md  # NEW: Phylogenetic map specification
│   ├── phylogenetic_interchange_format.md # NEW: Tree serialization format
│   ├── governance.md            # Symbol versioning governance
│   ├── reality_check.md         # NEW: Documented reality check with sources
│   ├── evaluation.md            # Metrics and methodology
│   └── safety.md                # Risks and mitigations
├── research/                    # Research notes, evolution findings
├── src/
│   ├── extractor.py             # Reference activation extractor
│   ├── attention_graph.py       # Attention graph utilities
│   ├── sae.py                   # Sparse autoencoder reference
│   ├── translator.py            # Neuralese → ULL → human explanation
│   ├── ull/
│   │   ├── __init__.py
│   │   ├── symbol.py            # Symbol class with versioning, tree_path
│   │   ├── metadata.py          # Metadata schema with tree_path
│   │   ├── relations.py         # Relation types
│   │   ├── phylogenetic.py      # NEW: Phylogenetic tree, dependencies, gap detection
│   │   ├── mapper.py            # SAE feature → ULL symbol mapper
│   │   ├── protocol.py          # Cross-model symbol exchange
│   │   ├── alignment.py         # Cross-model alignment engine
│   │   ├── disagreement.py      # Disagreement resolution
│   │   ├── compositional.py     # Compositional explanations
│   │   ├── audit.py             # Audit logging
│   │   ├── metrics.py           # Evolution metrics (incl. tree metrics)
│   │   └── library.py           # Model-agnostic ULL library
│   └── skills/
│       ├── __init__.py
│       ├── feature_detector.py  # Detects active ULL symbols (with tree_path)
│       ├── attention_analyzer.py # Maps attention to ULL relations
│       └── steering_guide.py    # ULL-guided steering (with phylogenetic targeting)
├── scripts/
│   ├── setup_env.py             # Dependency check
│   ├── test_pipeline.py         # Synthetic pipeline test
│   ├── api_client.py            # OpenRouter API client
│   ├── extract_features.py      # SAE feature extraction via API
│   ├── cross_model_test.py      # Cross-model communication test
│   └── train_ull_aux.py         # Fine-tuning with ULL + phylogenetic loss
├── notebooks/
│   ├── 01_ull_schema_design.ipynb
│   ├── 02_symbol_extraction.ipynb
│   ├── 02b_phylogenetic_tree.ipynb
│   ├── 03_cross_model_communication.ipynb
│   ├── 03b_phylogenetic_communication.ipynb
│   ├── 04_human_translation.ipynb
│   └── 04b_tree_visualization.ipynb
├── app/                         # Streamlit/Gradio UI
├── data/
│   ├── ull_vocabulary.jsonl     # Initial symbol vocabulary
│   ├── ull_mappings.jsonl       # Feature-to-symbol mappings
│   ├── phylogenetic_tree.json   # NEW: Serialized phylogenetic tree
│   ├── api_prompts.jsonl        # API prompts
│   └── model_responses.jsonl    # Model responses
├── local-secrets/               # gitignored — API tokens
├── artifacts/                   # gitignored — caches, outputs
└── scratch/                     # gitignored — temp files
```

---

## Immediate Next Steps

1. **Review reality check** in `neuralese_explained.md` and `docs/reality_check.md` — neuralese is research-only
2. **Define ULL schemas with phylogenetic fields** — `docs/ull_schema.md`, `src/ull/symbol.py`, `metadata.py`, `relations.py`, `phylogenetic.py`
3. **Create initial vocabulary with tree_path** — `data/ull_vocabulary.jsonl` from physics/math/CS ontologies with prerequisite edges
4. **Set up OpenRouter API** — Add `OPENROUTER_API_KEY` to `local-secrets/.env`
5. **Build SAE→ULL mapper prototype** — on synthetic data first
6. **Begin phylogenetic tree construction** — from scientific dependency graphs (textbooks, Wikipedia, arXiv)

---

## Open Questions (To Resolve)

- **Symbol vocabulary source**: Use existing ontologies (Wikidata, DBpedia, scientific taxonomies) or build from scratch?
- **Symbol granularity**: One symbol per SAE feature, or cluster features into higher-level symbols?
- **Versioning strategy**: Semantic versioning (v1.2.3) or simple integers (v1, v2, v3)?
- **Cross-model alignment method**: Procrustes analysis, optimal transport, or learned linear maps?
- **Human-in-the-loop**: How much human review for ULL mappings vs. automated?
- **Benchmark tasks**: What tasks measure ULL alignment quality (physics QA, math reasoning, code generation)?
- **Phylogenetic tree source**: Build from textbook prerequisite chains, Wikipedia category graphs, or arXiv category hierarchy?
- **Tree serialization format**: JSON-LD, GraphML, or custom format?

---

## Success Metrics Summary

| Metric | Phase 2 Target | Phase 5 Target | Measurement |
|--------|----------------|----------------|-------------|
| Symbols mapped | 100 | 1000+ | `data/ull_mappings.jsonl` |
| Monosemanticity | 0.7 | > 0.9 | SAE feature purity |
| Compositionality | 0.6 | > 0.85 | Symbol combination accuracy |
| Cross-model alignment | 0.7 | > 0.95 | ULL symbol agreement |
| Human interpretability | 0.6 | > 0.9 | Annotator comprehension |
| Compression ratio | 10:1 | > 100:1 | Vector dims / ULL symbols |
| **Tree Coverage** | **50%** | **> 95%** | % of established concepts with mapped symbols |
| **Logical Consistency** | **0.8** | **> 0.98** | No circular deps, all prerequisites satisfied |
| **Gap Detection Rate** | **0.7** | **> 0.9** | Missing branches identified correctly |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| SAE features don't map cleanly to symbols | Use clustering + human review; allow many-to-one mappings |
| Models refuse to explain neuralese | Use indirect probing; build from published research |
| Cross-model alignment fails | Start with same-model different-checkpoints; expand gradually |
| ULL becomes too rigid | Design for extensibility; allow speculative/low-confidence symbols |
| Human review bottleneck | Prioritize high-impact symbols; use active learning |
| **Phylogenetic tree incomplete** | **Start with core physics/math; expand incrementally; allow "speculative" branch labels** |
| **Logical dependencies circular** | **Enforce DAG validation; use topological sort for tree construction** |
| **No commercial neuralese to study** | **Focus on research systems (LatentMAS, Interlat) and published SAE research** |
