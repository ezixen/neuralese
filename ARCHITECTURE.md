# Neuralese ULL — Architecture Document

**Version:** 0.1.0
**Last Updated:** 2026-12-19
**Status:** Living document — update with every module, schema, or data-flow change.

---

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Neuralese Translator / ULL                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                 │
│  │  OpenRouter  │    │   Local HF   │    │   Streamlit  │                 │
│  │  (free tier) │    │   Models     │    │   UI         │                 │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                 │
│         │                   │                   │                          │
│         └───────────────────┼───────────────────┘                          │
│                             ▼                                              │
│                    ┌──────────────────┐                                    │
│                    │   Python Core    │                                    │
│                    │   (src/)         │                                    │
│                    └────────┬─────────┘                                    │
│                             │                                              │
│         ┌───────────────────┼───────────────────┐                         │
│         ▼                   ▼                   ▼                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                   │
│  │  Extractor  │    │    SAE      │    │ Translator  │                   │
│  │  (hooks)    │    │  (SparseAE) │    │ (rule-based)│                   │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘                   │
│         │                  │                  │                           │
│         ▼                  ▼                  ▼                           │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                   │
│  │   ULL Core  │    │   Skills    │    │   Phylogen  │                   │
│  │ Symbol/     │    │  Feature/   │    │   eticTree  │                   │
│  │ Metadata/   │    │  Attention/ │    │   (DAG)     │                   │
│  │ Relations   │    │  Steering   │    │             │                   │
│  └─────────────┘    └─────────────┘    └─────────────┘                   │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Core Principles:**
- **Self-hosted, free/OSS only** — No paid AI/ML APIs, free GPU tiers only
- **Local-first** — All core logic deterministic, runs on CPU/free GPU
- **Modular** — Clear boundaries: extraction → SAE → translation → ULL
- **Versioned** — All symbols, metadata, and relations are versioned
- **Compositional** — Symbols compose into larger concepts

---

## 2. Repository Structure

```
neuralese/
├── src/                          # Python core library
│   ├── __init__.py
│   ├── extractor.py              # NeuraleseExtractor — activation hooks
│   ├── sae.py                    # SparseAutoencoder — feature decomposition
│   ├── attention_graph.py        # Attention pattern analysis
│   ├── translator.py             # NeuraleseTranslator — rule-based + LLM
│   ├── ull/                      # Unified Logic Layer core
│   │   ├── __init__.py
│   │   ├── symbol.py             # Symbol, SymbolVersion, CORE_SYMBOLS
│   │   ├── metadata.py           # Metadata, ScientificBasis, VectorSignature
│   │   ├── relations.py          # Relation, RelationType, RelationGraph
│   │   └── phylogenetic.py       # PhylogeneticTree, PhylogeneticNode
│   ├── skills/                   # ULL-enhanced skills
│   │   ├── __init__.py
│   │   ├── feature_detector.py   # FeatureDetector
│   │   ├── attention_analyzer.py # AttentionAnalyzer
│   │   └── steering_guide.py     # SteeringGuide
│   └── export_3d.py              # (planned) 3D scene exporter
├── scripts/                      # Automation and pipeline scripts
│   ├── test_pipeline.py          # End-to-end synthetic pipeline test
│   ├── api_client.py             # OpenRouter client
│   ├── cross_model_test.py       # Cross-model ULL comparison
│   ├── test_free_models.py       # Free model evaluation
│   ├── map_features.py           # SAE feature → ULL symbol mapping
│   ├── extract_sae_features.py   # SAE feature extraction (text probing)
│   ├── train_sae.py              # SAE training (duplicate of src/sae.py — BUG-02)
│   └── testing/                  # Test infrastructure
│       ├── update_test_cache.py  # Source-aware pytest cache
│       └── loop_detector.py      # Loop detection (BUG-16)
├── app/                          # User interfaces
│   └── streamlit_app.py          # Streamlit UI (BUG-13, BUG-14, GAP-01)
├── data/                         # Data files (gitignored: *.jsonl)
│   ├── phylogenetic_tree.json    # 71-node phylogenetic DAG
│   ├── ull_vocabulary.jsonl      # 100 ULL symbols
│   └── ull_metadata/             # (planned) per-symbol metadata
├── locales/                      # i18n translation files
│   ├── __init__.py
│   ├── i18n.py                   # t() translation helper
│   └── en/messages.json          # English translations (MISSING — GAP-01)
├── tests/                        # Test suite (EMPTY — INFRA-02)
├── notebooks/                    # Jupyter notebooks (EMPTY)
├── api/                          # FastAPI server (EMPTY — planned)
├── research/                     # Research notes (EMPTY)
├── artifacts/                    # Generated outputs (gitignored)
├── scratch/                      # Scratch/debug (gitignored)
├── local-secrets/                # HF tokens, etc. (gitignored)
├── pyproject.toml                # Packaging + dev config
├── pytest.ini                    # Pytest configuration
├── requirements.txt              # Dependency list
├── VERSION                       # Version 0.1.0
├── AGENTS.md                     # Agent instructions (local, gitignored)
├── AGENTS.local.md               # Local fallback (local, gitignored)
├── neuralese_plans.md            # Project roadmap (should be archived to plans/)
├── plans/AUDIT_AND_REMEDIATION_PLAN.md  # Bug/infra audit (16 bugs + 4 infra)
└── unity_ull_visualization/      # Unity 3D ULL viewer project
```

---

## 3. Module Boundaries & Interfaces

### 3.1 Extractor (`src/extractor.py`)
- `NeuraleseExtractor` — registers forward hooks on transformer layers
- `extract(model, tokenizer, texts)` → dict of activations per layer
- Supports Llama/Qwen/Gemma-style naming; needs generic patterns for GPT-2, BERT, OPT (BUG-10)

### 3.2 SAE (`src/sae.py`)
- `SparseAutoencoder(nn.Module)` — encoder + decoder linear layers
- `get_feature_directions()` → shape `(hidden_dim, input_dim)` (BUG-01)
- `SAETrainer` — training loop (duplicated in `scripts/train_sae.py` — BUG-02)

### 3.3 Translator (`src/translator.py`)
- `NeuraleseTranslator` — rule-based + LLM fallback
- `_translate_rule_based()` — per-position translation (BUG-11)
- `_translate_with_llm()` — stub, needs OpenRouter integration (BUG-11)

### 3.4 ULL Core (`src/ull/`)
- `Symbol` — kanji-like concept with `tree_path`, `depth` (BUG-07)
- `SymbolVersion` — semver with pre-release label support (BUG-07)
- `Metadata` — scientific basis, vector signature, provenance (BUG-08)
- `Relation` / `RelationType` — typed, directional links (BUG-09)
- `RelationGraph` — adjacency graph, no bidirectional duplication (BUG-09)
- `PhylogeneticTree` / `PhylogeneticNode` — DAG with depth/path (BUG-05, BUG-06)

### 3.5 Skills (`src/skills/`)
- `FeatureDetector` — threshold-based feature detection (hardcoded path — BUG-12)
- `AttentionAnalyzer` — attention pattern → relation type (BUG-12)
- `SteeringGuide` — activation steering interventions (BUG-12)

---

## 4. Data Flow

1. **Extraction**: `NeuraleseExtractor` hooks into transformer layers, captures hidden states
2. **SAE Decomposition**: `SparseAutoencoder` decomposes activations into sparse features
3. **Feature Mapping**: `FeatureMapper` maps SAE features to ULL symbols via similarity
4. **Translation**: `NeuraleseTranslator` converts neuralese activations to English explanations
5. **ULL Organization**: `PhylogeneticTree` organizes symbols by logical dependency
6. **Steering**: `SteeringGuide` applies interventions to steer model behavior

---

## 5. Data Models

### 5.1 Symbol
| Field | Type | Description |
|-------|------|-------------|
| id | str | Unique symbol ID |
| name | str | Human-readable name |
| version | SymbolVersion | Semantic version |
| category | SymbolCategory | Domain category |
| description | str | Human description |
| composition | list[str] | Component symbol IDs |
| aliases | list[str] | Alternative names |
| confidence | float | Mapping confidence (0-1) |
| provenance | str | Source of mapping |
| tags | list[str] | Searchable tags |
| tree_path | str | Phylogenetic tree path |
| depth | int | Tree depth |

### 5.2 PhylogeneticNode
| Field | Type | Description |
|-------|------|-------------|
| symbol_id | str | Symbol ID |
| name | str | Node name |
| prerequisites | list[str] | Parent symbol IDs |
| dependents | list[str] | Child symbol IDs |
| status | NodeStatus | Node status |
| confidence | float | Confidence score |
| tree_path | str | Full tree path |
| depth | int | Depth from root |
| metadata | dict | Additional data |

### 5.3 Relation
| Field | Type | Description |
|-------|------|-------------|
| source | str | Source symbol ID |
| target | str | Target symbol ID |
| relation_type | RelationType | Typed relation |
| confidence | float | Confidence (0-1) |
| evidence | str | Human-readable evidence |
| bidirectional | bool | Reverse relation exists |
| auto_reverse | bool | Auto-generated reverse edge |

---

## 6. API Endpoints (planned)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/extract` | POST | Extract activations from text |
| `/api/v1/translate` | POST | Translate neuralese to English |
| `/api/v1/tree` | GET | Get phylogenetic tree |
| `/api/v1/symbols` | GET | List ULL symbols |
| `/api/v1/steer` | POST | Apply steering intervention |
| `/api/v1/models` | GET | List free OpenRouter models |

---

## 7. Deployment

- **Local**: Python scripts, Streamlit UI on `:8501`
- **Self-hosted**: FastAPI + Uvicorn on `:8000`, free GPU tiers
- **No Docker required** for local development
- Model weights downloaded at runtime via Hugging Face Hub

---

## 8. 3D Visualization Boundary

The Python layer exports `ull_3d_scene.json` for Unity/Unreal Engine consumption:
- `nodes[]`: id, name, version, category, tree_path, depth, position, color_domain
- `edges[]`: source, target, relation_type, confidence, is_optimal_backbone
- `model_overlays[]`: per-model ULL snapshots for diff comparison

Unity project lives in `unity_ull_visualization/` (separate engine project).
