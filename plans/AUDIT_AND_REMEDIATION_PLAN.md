# Neuralese ULL — Full Codebase Audit, Remediation Plan & 3D Engine Roadmap

**Status:** `ready`  
**Audit Date:** 18/12/2026 (+01:00)  
**Target Branch:** `dev` (current working branch is `master`)  
**Scope:** Full inspection of `src/`, `scripts/`, `app/`, `data/`, `docs/`, tests/tooling, repository hygiene, and the next-step **Unity / Unreal Engine 3D ULL Model**.

---

## 1. Executive Summary: What This Project Is Today

The **Neuralese Translator / Unified Logic Layer (ULL)** project aims to:
1. Build a canonical, versioned, compositional **Unified Logic Layer (ULL)** (`Symbol`, `Metadata`, `Relation`, `RelationGraph`) sitting above raw transformer hidden-layer activations ("neuralese").
2. Define a **Phylogenetic Vector Map** (`PhylogeneticTree`) — a directed acyclic graph (DAG) of concepts ordered by logical/epistemic dependency (`LOGIC` → `MATHEMATICS` → `PHYSICS` → `COMPUTER_SCIENCE` → `NEURALESE`).
3. Provide **ULL-enhanced skills** (`FeatureDetector`, `AttentionAnalyzer`, `SteeringGuide`) plus activation extraction (`NeuraleseExtractor`), Sparse Autoencoder (`SparseAutoencoder`), and rule-based translation (`NeuraleseTranslator`).
4. Probe open-weight models via OpenRouter (`scripts/api_client.py`, `scripts/cross_model_test.py`, `scripts/test_free_models.py`) and visualize the ULL in Streamlit (`app/streamlit_app.py`).

### Current Reality vs. Claims
- **Core pipeline works only as a synthetic demo:** `scripts/test_pipeline.py` runs end-to-end on synthetic tensors, but several core modules, scripts, and the Streamlit UI contain breaking bugs, duplicated/incompatible classes, hardcoded local paths, and unimplemented placeholders.
- **No automated test suite exists:** `tests/`, `notebooks/`, `api/`, and `research/` are empty directories; `pytest.ini`, `requirements.txt`, `pyproject.toml`, `ARCHITECTURE.md`, and `locales/en/messages.json` referenced by `AGENTS.md` and `README.md` do not exist yet.
- **Generated root artifacts are synthetic/broken:**
  - `sae_model.pt` (536.8 MB) was trained in `scripts/train_sae.py` on random Gaussian noise (`torch.randn`), not real activations.
  - `feature_mapping.json` (4.56 MB, 180,226 lines) mapped all 16,384 features to `"UNKNOWN"` because `scripts/map_features.py` passes empty `{}` symbol/metadata dicts and has a `NameError` in `_compute_symbol_match()`.
  - `results.json` shows 100% HTTP 400/404 failures on deprecated free OpenRouter slugs.
- **Lint & Type Check Baseline (measured 18/12/2026):**
  - `ruff check src/ scripts/ app/` → **66 errors** (unused imports/vars, `F601` duplicate dict keys, `F821` undefined `feature_idx`, `F811` duplicate function definitions).
  - `mypy src/` → **1 blocking error** (missing `src/__init__.py` causes duplicate module path detection); `mypy --explicit-package-bases src/` → **15 errors across 3 files**.
  - `build_core_phylogenetic_tree().validate()` → **4 missing prerequisite errors**; `topological_order()` returns only **48 of 68** nodes.

---

## 2. Detailed Issue Catalog & Exact Fix Specifications

### 2.1 `src/sae.py`, `scripts/train_sae.py`, `scripts/map_features.py`, and `src/skills/steering_guide.py` (Critical Tensor Shape & Checkpoint Bugs)

| ID | File & Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-01** | `src/sae.py:32, 75-77, 171-175`<br>`scripts/train_sae.py:52, 94-96`<br>`src/skills/steering_guide.py:178, 198` | `self.decoder = nn.Linear(hidden_dim, input_dim, bias=False)` has `weight.shape == (input_dim, hidden_dim)`, **not** `(hidden_dim, input_dim)` as documented.<br>• `quick_sae_demo()` (`src/sae.py:172`) runs `norms = feature_dirs.norm(dim=1)`, taking norms over the wrong axis (`input_dim` rows instead of `hidden_dim` columns).<br>• `create_steering_guide_from_sae()` (`src/skills/steering_guide.py:198`) runs `sae_decoder_weights[feat_ids]`, indexing axis `0` (`input_dim`), which throws `IndexError` when `feat_id >= input_dim` (e.g. `hidden_dim=4096, input_dim=896`) or returns shape `(n_features, hidden_dim)` instead of `(n_features, input_dim)`. | 1. Standardize `SparseAutoencoder.get_feature_directions()` to return `self.decoder.weight.data.T` with verified shape `(hidden_dim, input_dim)` (or document `(hidden_dim, input_dim)` explicitly and transpose on return).<br>2. Add shape assertions/unit tests verifying `get_feature_directions().shape == (hidden_dim, input_dim)` and `create_steering_guide_from_sae()` produces `(input_dim,)` direction vectors matching `activations.shape[-1]`.<br>3. Add optional unit-norm decoder constraint / normalization helper so steering vectors have predictable scale. |
| **BUG-02** | `scripts/train_sae.py:40-185` vs `src/sae.py:20-140` | `SparseAutoencoder` and `SAETrainer` are copy-pasted into `scripts/train_sae.py` with **incompatible checkpoint schemas**: `src/sae.py:124-133` saves flat keys (`input_dim`, `hidden_dim`, `l1_coeff`), while `scripts/train_sae.py:166-178` nests them under `"config"`. `scripts/map_features.py:167` crashes on `src/sae.py` checkpoints. Both `load()` methods omit `weights_only=True`. | 1. Remove duplicate `SparseAutoencoder` / `SAETrainer` from `scripts/train_sae.py` and import from `src/sae.py`.<br>2. Standardize one checkpoint schema (support reading both flat and `"config"` formats for backward compatibility) and pass `weights_only=True` in `torch.load()`. |
| **BUG-03** | `scripts/train_sae.py:188-212` | `load_activations_from_json()` ignores actual hidden states and returns `torch.randn(seq_len, 4096) * 0.1` noise. | Support loading real activation tensors (`.pt` / `.safetensors` / HDF5 / memmap exported by `NeuraleseExtractor` on open-weight models) and explicitly label `--synthetic` mode when generating test activations so noise-trained weights are never mistaken for real SAE checkpoints. |
| **BUG-04** | `scripts/map_features.py:113-132, 208-220` | 1. Line 219 passes empty dicts `FeatureMapper(sae, {}, {})`, discarding `symbols, metadata` loaded on line 205.<br>2. Line 131 `_compute_symbol_match()` references undefined `feature_idx` (`NameError`) and tries to index `dict[str, Symbol]` by `int`.<br>3. Lines 211-220 load `sae_features.json` into unused `sae_data`, ignore it, pass `torch.randn(100, 4096)` (fails if `sae.input_dim != 4096`), and hardcode `16384` in print.<br>4. Line 70 computes `self.sae.encoder.weight[feature_idx] @ activations.T` without ReLU or device alignment. | 1. Pass `symbols` and `metadata` to `FeatureMapper` (and load `data/ull_vocabulary.jsonl` + `data/phylogenetic_tree.json`).<br>2. Fix `_compute_symbol_match()` signature and logic: use actual similarity between SAE feature activations/directions and labeled concept probe activations (or cosine similarity to symbol reference signatures) instead of a broken category lookup.<br>3. Use `sae.input_dim` and `sae.hidden_dim` dynamically and pass real extracted activation tensors. |

---

### 2.2 `src/ull/phylogenetic.py` & `data/phylogenetic_tree.json` (DAG & Validation Bugs)

| ID | File & Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-05** | `src/ull/phylogenetic.py:334-335, 384-385, 391, 403` | 1. Duplicate dict keys `"COMPLEXITY_THEORY"` and `"COMPUTABILITY"` in `core_nodes_dict` (`F601`).<br>2. Three referenced prerequisites are never defined in `core_nodes_dict`: `STATISTICS` (for `MACHINE_LEARNING`), `OPTIMIZATION` (for `MACHINE_LEARNING`, `NEURAL_NETWORKS`), `SAFETY` (for `ALIGNMENT`).<br>3. `tree.validate()` returns 4 missing-prerequisite errors. | 1. Remove duplicate key definitions at lines 384–385.<br>2. Add `STATISTICS` (prereqs: `["PROBABILITY_THEORY", "MATHEMATICS"]`), `OPTIMIZATION` (prereqs: `["CALCULUS", "LINEAR_ALGEBRA"]`), and `SAFETY` (prereqs: `["LOGIC", "COMPUTER_SCIENCE"]` or appropriate ethics/control nodes) to `core_nodes_dict`.<br>3. Re-generate `data/phylogenetic_tree.json` from the validated tree and assert `tree.validate() == []` in tests. |
| **BUG-06** | `src/ull/phylogenetic.py:130-184, 212-218, 273-291` | 1. `topological_order()` (`:277`) counts missing prerequisites in `in_degree`, dropping 20 of 68 nodes (`topo_len == 48`).<br>2. `_recompute_depths_and_paths()` (`:147-184`) uses `list.pop(0)`, prints to stdout instead of `logging.warning`, and uses `prerequisites[0]` arbitrarily for `tree_path`/`depth` (e.g. `TYPE_THEORY` gets `LOGIC/TYPE_THEORY` depth 1 even though it also depends on `SET_THEORY` depth 1, and `ALGORITHMS` depth depends on key order).<br>3. `_collect_connected()` (`:217`) does not check `if child_id in self.nodes:` before recursing. | 1. Use `collections.deque` in both `_recompute_depths_and_paths()` and `topological_order()`.<br>2. Only count `prereq in self.nodes` in `topological_order()` (matching `_recompute_depths_and_paths()`), and validate missing prerequisites explicitly.<br>3. For DAG nodes with multiple parents, compute `depth = max(parent.depth) + 1` (longest path from root) and select canonical primary parent deterministically (e.g., deepest parent or explicit `primary_parent`).<br>4. Guard `if child_id in self.nodes:` in `_collect_connected()`.<br>5. Replace `print(...)` debug statements with Python `logging`. |

---

### 2.3 `src/ull/symbol.py`, `src/ull/metadata.py`, `src/ull/relations.py` & `data/`

| ID | File & Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-07** | `src/ull/symbol.py:32-65, 68-145` | 1. `Symbol` lacks `tree_path` and `depth` attributes even though `README.md`, `neuralese_plans.md`, and `app/streamlit_app.py:162-163` expect them.<br>2. `SymbolVersion.__eq__` ignores `label` while `v1.0.0-alpha == v1.0.0` returns `True`, and `SymbolVersion.parse()` fails on non-numeric parts without clear error.<br>3. `CORE_SYMBOLS` has 9 symbols while `data/ull_vocabulary.jsonl` has 44 (and docs claim 50+ or 100+). | 1. Add optional `tree_path: str = ""` and `depth: int = 0` fields to `Symbol` (with backward-compatible `to_dict`/`from_dict` defaults).<br>2. Handle pre-release `label` consistently in `SymbolVersion.__lt__`/`__eq__` (or separate `core_version` vs full version equality).<br>3. Create a unified loader (`load_vocabulary(path)`) used by both `src/ull` and `app/streamlit_app.py`, and expand `data/ull_vocabulary.jsonl` to match all `PhylogeneticTree` nodes (68+ symbols). |
| **BUG-08** | `src/ull/metadata.py:161-170` | `Metadata.add_version_entry()` uses deprecated `datetime.utcnow()` (Python 3.12+ deprecation warning). | Replace with `datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")`. |
| **BUG-09** | `src/ull/relations.py:71-106, 146-159, 221-227` | 1. `RelationGraph.add_relation()` appends both the forward edge and `relation.reverse()` (which has `bidirectional=True`) into `self.edges`. On `to_dict()` → `from_dict()`, calling `add_relation()` on each serialized edge duplicates the reverse edges endlessly!<br>2. `CORE_RELATIONS` references symbols absent from `CORE_SYMBOLS` (`FORCE`, `GR_GRAVITY`, `BELL_INEQUALITY`, `QUERY`, `KEY`, `VALUE`, `SOFTMAX`, `ENCODER`, `DECODER`, `RELU`, `MODEL_A:GRAVITY`, `MODEL_B:GRAVITY`). | 1. In `RelationGraph.from_dict()`, either store raw edges without re-expanding `bidirectional`, or track canonical/deduplicated `(source, target, relation_type)` pairs and mark synthetic reverse edges as `auto_reverse=True` (or only expand when `bidirectional=True` if reverse is not already present).<br>2. Ensure every symbol in `CORE_RELATIONS` exists in `data/ull_vocabulary.jsonl` (and distinguish cross-model namespace edges like `MODEL_A:GRAVITY`). |

---

### 2.4 `src/extractor.py`, `src/translator.py`, `src/attention_graph.py`, and `src/skills/`

| ID | File & Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-10** | `src/extractor.py:48-100` | 1. `_register_hooks()` checks `"layers" in name and "input_layernorm" in name` — works only for Llama/Qwen/Mistral-style naming, silently capturing 0 activations for GPT-2 (`h.X.ln_1`), BERT (`encoder.layer`), OPT, etc.<br>2. `extract()` never clears `self.attention_weights`, and calls `self.model(**inputs)` without `output_attentions=True`.<br>3. `from_pretrained(..., dtype=...)` fails on `transformers` versions expecting `torch_dtype=` (and mypy reports 10 attribute errors because `self.model`/`self.tokenizer` are typed as `AutoModelForCausalLM`/`AutoTokenizer` classes instead of `PreTrainedModel`/`PreTrainedTokenizerBase`). | 1. Clear both `self.activations` and `self.attention_weights` at the start of `extract()`.<br>2. Pass `output_attentions=True` in `self.model(**inputs, output_attentions=True)`.<br>3. Support configurable or multi-architecture layer hook patterns (transformer blocks / layernorms for Llama, Qwen, Gemma, GPT-2, GPT-NeoX, OPT) and raise/warn if 0 hooks match.<br>4. Fix `transformers` type annotations (`PreTrainedModel`, `PreTrainedTokenizerBase`) and `torch_dtype` compatibility. |
| **BUG-11** | `src/translator.py:73-112` | 1. `_translate_rule_based()` uses `pos = context.features[0].position` and prints only one position header while dumping features from all positions (`quick_translate_demo()` mixes pos 1 and pos 3 under `"Position 1"`).<br>2. `_translate_with_llm()` is a stub falling back silently to rule-based.<br>3. `NeuraleseTranslator` is disconnected from `FeatureDetector`, `AttentionAnalyzer`, `PhylogeneticTree`, and `scripts/test_pipeline.py`. | 1. Group features and attention by position inside `_translate_rule_based()` (or enforce single-position `TranslationContext` with a `translate_sequence()` method).<br>2. Integrate `PhylogeneticTree` context (tree path, prerequisites, gaps) into explanations.<br>3. Wire `_translate_with_llm()` to `OpenRouterClient` (with explicit fallback notice when disabled/offline) and use `NeuraleseTranslator` inside `scripts/test_pipeline.py`. |
| **BUG-12** | `src/skills/feature_detector.py:16, 69-88`<br>`src/skills/attention_analyzer.py:15, 116-156, 171`<br>`src/skills/steering_guide.py:15, 84-96, 138` | 1. **Hardcoded paths**: All three skills (and `scripts/test_pipeline.py:14`) execute `sys.path.insert(0, r"D:\dev\neuralese")`, violating `AGENTS.md` §1.<br>2. **`FeatureDetector.detect()`** iterates every `(pos, feat_id)` pair in Python (`seq_len * hidden_dim` `.item()` calls), which is very slow for `hidden_dim=16384+`.<br>3. **`AttentionAnalyzer._pattern_to_relation_type()`**: When `_classify_pattern()` finds an existing graph relation (`:123`, returning e.g. `"is_a"`, `"causes"`, `"requires"`), `_pattern_to_relation_type()` only recognizes 5 heuristic strings (`"induction"`, `"previous_token"`, `"copying"`, `"forward_dependency"`, `"association"`) and returns `RelationType.UNKNOWN` for real `RelationType` values!<br>4. **`AttentionAnalyzer.get_head_summary()`** (`:171`): `max(type_counts, key=type_counts.get)` fails `mypy` (`arg-type`).<br>5. **`SteeringGuide.create_intervention_by_id()`** raises `NotImplementedError`; `apply_multiple()` (`:138`) treats an explicit empty list `[]` as `None`. | 1. Remove all `sys.path.insert(0, r"D:\dev\neuralese")` calls; add `src/__init__.py` and `pyproject.toml` (editable install / `PYTHONPATH=.`).<br>2. Vectorize `FeatureDetector.detect()` by filtering mapped feature IDs or `torch.nonzero(features > threshold, as_tuple=False)`.<br>3. In `AttentionAnalyzer._pattern_to_relation_type()`, first try `RelationType(pattern_type)` before falling back to the heuristic mapping.<br>4. Fix `max(type_counts, key=lambda k: type_counts[k])` for mypy.<br>5. Implement `SteeringGuide` symbol registry lookup for `create_intervention_by_id()`, fix `if interventions is None:`, and fix `create_steering_guide_from_sae()` tensor indexing (`sae_decoder_weights[:, feat_ids].T` or standardized `(hidden_dim, input_dim)`). |

---

### 2.5 `app/streamlit_app.py` (Broken Pages, Missing Data Wiring, No i18n)

| ID | Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-13** | `app/streamlit_app.py:302-309` | **Overview page crashes (`AttributeError`):** Reads `st.session_state.get('symbols', {})`, `st.session_state.get('tree', {}).nodes`, `st.session_state.get('graph', {}).edges`, none of which are ever initialized in `st.session_state`. | Use the already-loaded `symbols`, `tree`, and `graph` objects directly (lines 273–275) instead of `st.session_state`. |
| **BUG-14** | `app/streamlit_app.py:162-163, 353, 382` | 1. **Symbol Explorer crashes (`AttributeError`):** Accesses `symbol.tree_path` and `symbol.depth`, which don't exist on `Symbol`.<br>2. Passes `{}` instead of `symbols` to `render_relation_graph(graph, {})` (`:353`).<br>3. Passes `{}` instead of metadata dict to `render_symbol_detail(selected, ..., {})` (`:382`).<br>4. Displays raw `ProvenanceType` enum instead of `.value`.<br>5. Only loads 9 `CORE_SYMBOLS` instead of `data/ull_vocabulary.jsonl` (44+ symbols). | 1. Look up `tree_path` and `depth` from `tree.nodes.get(symbol.id)` (and/or add them to `Symbol`).<br>2. Pass `symbols` to `render_relation_graph(graph, symbols)`.<br>3. Load all symbols from `data/ull_vocabulary.jsonl` and available metadata (e.g. `GRAVITY_METADATA` + `data/ull_metadata/`).<br>4. Remove unused imports (`json`, `torch`, etc.) and unused `highlight_node` (`11` Ruff findings). |
| **GAP-01** | `app/streamlit_app.py` (entire file) | 1. **No i18n (`t()`):** All UI strings are hardcoded English, violating `AGENTS.md` §5.2.<br>2. **Missing planned UI features** from `neuralese_plans.md`: token-level translation viewer, attention ULL overlay, layer scrubber, steering preview, tree search/gap highlighting, and model-comparison / 3D export controls. | 1. Create `locales/i18n.py` and `locales/en/messages.json` and route all UI strings through `t(...)`.<br>2. Add tree search + missing-prerequisite gap highlighter, translation pipeline runner tab, and 3D scene export / model-diff comparison view. |

---

### 2.6 `scripts/` & `scripts/testing/` (OpenRouter Drift, Broken Tests/Loop Detector)

| ID | File & Location | What Is Wrong | How to Fix in Detail |
|---|---|---|---|
| **BUG-15** | `scripts/api_client.py`<br>`scripts/test_free_models.py`<br>`scripts/cross_model_test.py`<br>`scripts/extract_sae_features.py` | 1. `cross_model_test.py:172-173` defaults to `"nvidia/nemotron-3-ultra-550b-a55b"` (missing `:free` — violates free-tier policy!) and `"meta-llama/llama-3.2-3b-instruct:free"` (404 in `results.json`).<br>2. `extract_sae_features.py:169` ignores `args.symbol` and hardcodes `"GRAVITY"`, and implies SAE extraction via chat API (impossible; it's ULL text probing).<br>3. `test_free_models.py:34, 85-89, 139` creates a dummy client repeatedly inside a loop and scores responses via naive substring checks (`"version" in content` counts `"I have no version"` as `True`).<br>4. `api_client.py` has no retry/backoff on HTTP 429/5xx, no `.env` auto-loader (`local-secrets/.env`), and no live `/models` free-tier discovery. | 1. Update `cross_model_test.py` defaults to verified `:free` models from `OpenRouterClient.FREE_MODELS` and reject/warn on non-`:free` slugs unless explicitly opted in.<br>2. Add an OpenRouter `/api/v1/models` free-model discovery helper in `api_client.py` + exponential backoff.<br>3. Parse JSON/YAML blocks in `test_free_models.py` and detect honesty disclaimers (`"cannot observe"`) separately from ULL schema compliance.<br>4. Rename or clarify `extract_sae_features.py` as text ULL probing (vs local/GPU `NeuraleseExtractor` for real tensor extraction), and wire `args.symbol` properly. |
| **BUG-16** | `scripts/testing/loop_detector.py:24-86, 174-280` | 1. `SCHEMA` and `DB_SCHEMA` are identical duplicates.<br>2. `log_loop_check` and `check_for_loops` are defined **twice** (`F811`).<br>3. The active `log_loop_check` (`:233-244`) ignores its arguments (`steps_since_last_check`, `loop_detected`, `loop_details`, `action_taken`) and always inserts `(check_number, 1, 0, "", "")`.<br>4. SQLite connections from `get_db()` are never closed (`with get_db() as conn:`). | Deduplicate `SCHEMA`, remove duplicate functions, bind actual parameters in `log_loop_check`, close SQLite connections cleanly, and remove unused imports (`hashlib`, `json`, `sys`, `time`, `datetime`, `Any`). |

---

### 2.7 Missing Infrastructure, Packaging, Tests, Docs & Git Hygiene

| ID | Area | What Is Missing / Inconsistent | How to Fix in Detail |
|---|---|---|---|
| **INFRA-01** | Packaging & Dependencies | Missing `pyproject.toml`, `requirements.txt`, `pytest.ini`, and `src/__init__.py`. Referenced in `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, and `scripts/testing/update_test_cache.py`. | 1. Add `src/__init__.py`.<br>2. Add `pyproject.toml` (PEP 621 metadata, `ruff`, `mypy`, `pytest` config) and `requirements.txt` (including `torch`, `transformers`, `accelerate`, `datasets`, `numpy`, `scikit-learn`, `streamlit`, `plotly`, `networkx`, `tqdm`, `huggingface_hub`, `python-dotenv`, `pytest`, `ruff`, `mypy`).<br>3. Add `pytest.ini` matching `AGENTS.md` §6 (`log_cli = true`, `artifacts/test_run.log`). |
| **INFRA-02** | Test Suite (`tests/`) | `tests/` is completely empty. No unit or integration tests exist for `src/ull/`, `src/skills/`, `src/sae.py`, `src/translator.py`, `src/attention_graph.py`, `src/extractor.py`, or `app/streamlit_app.py`. | Create focused unit test files (`tests/test_symbol.py`, `tests/test_metadata.py`, `tests/test_relations.py`, `tests/test_phylogenetic.py`, `tests/test_sae.py`, `tests/test_skills.py`, `tests/test_translator.py`, `tests/test_streamlit_smoke.py`) and run via `scripts/testing/update_test_cache.py --skip-if-clean`. |
| **INFRA-03** | Architecture & Docs Drift | 1. `ARCHITECTURE.md` and `VERSION` required by `AGENTS.md` §1 & §18 do not exist.<br>2. `README.md:266-295` duplicates `docs/ull_schema.md`, omits `app/`, `src/sae.py`, `src/extractor.py`, `src/translator.py`, `src/attention_graph.py`, and other scripts.<br>3. `neuralese_plans.md` lives in repo root while `AGENTS.md` specifies `plans/`.<br>4. Unimplemented Phase 2–6 modules listed in `neuralese_plans.md`: `src/ull/mapper.py`, `protocol.py`, `alignment.py`, `disagreement.py`, `compositional.py`, `audit.py`, `metrics.py`, `library.py`. | 1. Create `VERSION` (`0.1.0`) and `ARCHITECTURE.md` documenting actual modules, data flows, schemas, and 3D export boundary.<br>2. Keep `plans/` as the canonical plan directory (archive/reference `neuralese_plans.md`).<br>3. Fix `README.md` directory tree and symbol count accuracy.<br>4. Implement missing `src/ull/` Phase 2–4 modules (`protocol.py`, `alignment.py`, `disagreement.py`, `compositional.py`, `audit.py`, `metrics.py`) as modular files under `<= 400` lines each. |
| **INFRA-04** | Git & Workspace Hygiene | 1. Working on `master` instead of `dev` (per `AGENTS.md` §5/§7).<br>2. Root directory cluttered with untracked generated outputs (`feature_mapping.json` 4.56 MB, `results.json`, `cross_model_results.json`, `sae_features.json`, `sae_model.pt` 536 MB) and locally-deleted-in-git `CONTRIBUTING.md`, `BRANCH_PROTECTION_SETUP.md`, `branch-protection.json`. | 1. Create/sync `dev` branch for day-to-day work.<br>2. Move generated experiment outputs (`sae_model.pt`, `feature_mapping.json`, `results.json`, `cross_model_results.json`, `sae_features.json`) under `artifacts/` or `data/experiments/` and add appropriate `.gitignore` entries so `git status` stays clean. |

---

## 3. Remediation Execution Order (Phased Checklist)

### Step A — Repo Hygiene, Packaging & Tooling Foundation (`ready`)
1. Add `src/__init__.py`, `pyproject.toml`, `requirements.txt`, `pytest.ini`, `VERSION`, `ARCHITECTURE.md`, `locales/i18n.py`, `locales/en/messages.json`.
2. Clean up root generated outputs into `artifacts/` and update `.gitignore`.
3. Remove all hardcoded `sys.path.insert(0, r"D:\dev\neuralese")` across `src/skills/*` and `scripts/test_pipeline.py`.

### Step B — Core ULL & Phylogenetic Tree Fixes (`ready`)
1. Fix `src/ull/phylogenetic.py` (remove duplicate dict keys, add `STATISTICS`/`OPTIMIZATION`/`SAFETY`, fix `topological_order()`, `deque`, `_collect_connected()` guard, longest-path depth, logging) and regenerate `data/phylogenetic_tree.json`.
2. Fix `src/ull/symbol.py` (`tree_path`, `depth`, `SymbolVersion` comparison), `src/ull/metadata.py` (`datetime.now(timezone.utc)`), and `src/ull/relations.py` (`from_dict()` bidirectional edge duplication).
3. Sync `data/ull_vocabulary.jsonl` with all nodes in `PhylogeneticTree` (68+ concepts).

### Step C — SAE, Extractor, Translator & Skills Fixes (`ready`)
1. Fix `SparseAutoencoder.get_feature_directions()` shape `(hidden_dim, input_dim)` in `src/sae.py`, remove duplicate SAE in `scripts/train_sae.py`, unify checkpoint schema + `weights_only=True`, and fix `create_steering_guide_from_sae()` in `src/skills/steering_guide.py`.
2. Fix `scripts/map_features.py` (`FeatureMapper` arguments, undefined `feature_idx`, `sae.input_dim`, real activation input support).
3. Fix `src/skills/attention_analyzer.py` (`_pattern_to_relation_type` supporting `RelationType` strings, `mypy` `max()` key fix) and vectorize `src/skills/feature_detector.py`.
4. Fix `src/extractor.py` (generic layer hooks, clear `attention_weights`, `output_attentions=True`, typing) and `src/translator.py` (per-position translation, integrate with `test_pipeline.py`).
5. Fix `scripts/testing/loop_detector.py` (deduplicate functions/schemas, bind SQL parameters, close connections).

### Step D — Streamlit App & Automated Tests (`ready`)
1. Fix `app/streamlit_app.py` (`st.session_state` crashes, `Symbol.tree_path`/`depth`, `render_relation_graph` symbols, metadata loading, `t()` i18n, gap highlighting).
2. Add full `tests/` suite and verify passing via `C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-all" -- C:/.venv/Scripts/python.exe -m pytest tests/ -q`.
3. Verify `ruff check src/ scripts/ app/ tests/` = 0 errors and `mypy src/` = 0 errors.

### Step E — OpenRouter Client & Cross-Model Protocol Upgrade (`ready`)
1. Fix `scripts/cross_model_test.py` default free model slugs, `scripts/extract_sae_features.py` CLI args/naming, and `scripts/test_free_models.py` structured parsing + honesty detection.
2. Implement `src/ull/protocol.py`, `src/ull/alignment.py`, `src/ull/disagreement.py`, and `src/ull/metrics.py` so cross-model consensus resolution (like `QUANTUM_GRAVITY_v2.0.ull`) is reproducible in code.

---

## 4. Next Major Step: 3D ULL Model in Unity (or Unreal Engine) (`ready`)

### Why Move Beyond Static `.md` / `.json` Files
Today, the Universal Logic Layer (ULL) and Phylogenetic Vector Map live primarily as static Markdown (`NEURALESE_METADATA_TREE.md`, `NEURALESE_METADATA_TREE_PROMPT.md`) and JSON (`data/phylogenetic_tree.json`), plus a 2D Plotly prototype in Streamlit. High-dimensional conceptual hierarchies, cross-domain prerequisite bridges, and multi-model topological differences are much easier to inspect, validate, and collaborate on in an interactive **3D spatial network**.

### Vision & Goals for the 3D ULL Model (Unity / Unreal Engine)
1. **Interactive 3D Representation of the Optimal ULL Network:**
   - Render the full ULL / Phylogenetic Vector Map in **Unity** (primary target; **Unreal Engine** also viable) as a navigable 3D graph of nodes (symbols) and typed, directional connections (prerequisites, causal, compositional, analogical, conflict, speculative).
   - Expose node metadata cards in-engine (symbol ID, version, tree path, formula, scientific basis, confidence, vector signature, gaps).
   - Make the **most optimal connections** visually clear (hierarchical layout by epistemic depth, domain clustering, shortest/cleanest dependency paths, highlighting redundancies or broken prerequisites).
2. **Per-Model ULL Overlays ("Show Their Version of It"):**
   - Provide a standard ULL 3D interchange format so any AI model (e.g., Nemotron, Llama, Qwen, Gemma, Claude, GPT) can export/project **its own version** of the ULL onto the shared 3D skeleton.
   - Visually distinguish how each model connects concepts, where its version differs (`v3.1` vs `v3.5`), where it has missing branches/gaps, circular dependencies, or speculative links.
3. **Save, Inspect & Compare How Models Think:**
   - Support **saving model ULL snapshots** and loading **two or more models side-by-side or overlaid** in the 3D scene.
   - Highlight diffs directly in 3D space (shared consensus edges, divergent pathways, model-specific clusters, confidence heatmaps) so humans and researchers can literally *see* and compare how different models organize knowledge and reason.
4. **Collaborative Optimal Baseline & Shared Learning Basis:**
   - Let multiple models (plus human reviewers) collaborate on resolving disagreements and pruning suboptimal links to converge on a **most optimal canonical 3D ULL version**.
   - Use this collaboratively refined, visually verified 3D ULL as a **common basis** that models can both **align to** and **learn from** (via ULL symbol exchange, gap filling, curriculum ordering along the phylogenetic DAG, and representation-shaping/auxiliary loss targets).

### Technical Architecture for the Python ↔ Unity / Unreal Bridge
1. **Export Pipeline (`src/ull/export_3d.py`):**
   - Build deterministic 3D layout + semantic bundle exporter producing `ull_3d_scene.json` (and GraphML):
     - `nodes[]`: `id`, `name`, `version`, `category`, `tree_path`, `depth`, `status`, `confidence`, `position {x, y, z}`, `color_domain`, `formula`, `prerequisites[]`, `gaps[]`.
     - `edges[]`: `source`, `target`, `relation_type`, `confidence`, `is_optimal_backbone`, `evidence`.
     - `model_overlays[]`: per-model snapshots (`model_id`, `timestamp`, `node_overrides`, `edge_overrides`, `missing_nodes`, `anomalies`, `confidence_deltas`).
     - `consensus_baseline`: merged optimal network version + provenance log.
2. **3D Engine Client (`unity_ull_viewer/` or Unreal project):**
   - **Unity (C# / URP):** Instanced node/edge rendering (GPU instancing for 500–5,000+ nodes at 60 FPS), camera orbit/fly-through, domain/depth filters, model-overlay toggle & diff slider, snapshot save/load, and REST/WebSocket bridge to Python (`api/` FastAPI endpoint) for live probing & steering feedback.
   - **Unreal Engine (optional alternative/mirror):** Same `ull_3d_scene.json` contract imported via DataTable/JSON parser + Niagara/Instanced Static Meshes.
3. **3D Phase Deliverables:**
   - [ ] `src/ull/export_3d.py` — Canonical 3D scene & model-overlay JSON exporter (with layout determinism & diff computation)
   - [ ] `docs/ull_3d_spec.md` — Scene schema for Unity / Unreal Engine interoperability
   - [ ] `api/server.py` — Local FastAPI endpoint serving live ULL tree, model overlays, and comparison diffs to the 3D client
   - [ ] `unity/ULLVisualizer/` — Initial Unity project loading `ull_3d_scene.json`, rendering optimal connections, toggling/saving/comparing model overlays, and displaying node metadata
