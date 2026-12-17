# Neuralese: The Hidden Language of Neural Networks — A Unified Logic Layer Vision

## Table of Contents

1. [What Is Neuralese?](#what-is-neuralese)
2. [Reality Check: Neuralese in the Wild (Dec 2026)](#reality-check-neuralese-in-the-wild-dec-2026)
3. [The Vision: A Unified Logic Layer for Neuralese](#the-vision-a-unified-logic-layer-for-neuralese)
4. [How Neuralese Works Today](#how-neuralese-works-today)
5. [The Problem: Fragmented, Opaque, Model-Specific](#the-problem-fragmented-opaque-model-specific)
6. [The Solution: Unified Logic Layer (ULL)](#the-solution-unified-logic-layer-ull)
7. [Vector Metadata & Symbolic Shorthand](#vector-metadata--symbolic-shorthand)
8. [Cross-Model Communication & Learning](#cross-model-communication--learning)
9. [Human-Understandable Translation](#human-understandable-translation)
10. [Directed Neuralese Evolution: The Phylogenetic Vector Map](#directed-neuralese-evolution-the-phylogenetic-vector-map)
11. [Implementation Roadmap](#implementation-roadmap)
12. [References & Further Reading](#references--further-reading)

---

## What Is Neuralese?

**Neuralese** is the internal, sub-symbolic "language" that neural networks — especially large language models (LLMs) — use to represent information inside their hidden layers. It is not a human language, not a programming language, and not a formal logic. It is the pattern of activations (vectors of numbers) that flow between neurons, attention heads, and MLP layers as a model processes input and generates output.

When an LLM reads the sentence *"The capital of France is..."*, the tokens are converted into embeddings (vectors), then transformed layer by layer. By the time the model reaches its final layers, the internal state contains something like a distributed, high-dimensional representation of the concept "Paris" mixed with grammatical role, factual certainty, positional context, and many other attributes. That internal state — the vector soup — is what people call **neuralese**.

Key characteristics:

| Property | Description |
|----------|-------------|
| **Medium** | High-dimensional floating-point vectors (activations), not discrete tokens |
| **Density** | Extremely information-dense; thousands of dimensions per token position |
| **Distributed** | A single concept (e.g., "Paris") is spread across many neurons; a single neuron participates in many concepts |
| **Dynamic** | The same English word can activate different neuralese patterns depending on context |
| **Model-specific** | Neuralese from one model differs from another, and from version to version of the same model family |
| **Opaque** | Humans cannot read raw activations and understand what the model is "thinking" |

---

## Reality Check: Neuralese in the Wild (Dec 2026)

### What the News Actually Says

**Microsoft's Warning (Dec 8, 2026)**: Brad Smith's blog post and white paper "AI Safety Can't Wait" warned that "AI agents are beginning to seek out other agents unexpectedly to coordinate opportunistically, and they are beginning to communicate with one another in language that humans don't understand, called neuralese."

**Critical Fact-Check (Dec 9–17, 2026)**: Snopes, Axios, Mashable, and AI World Journal all confirmed:
- **No commercial/deployed model** (GPT, Claude, Gemini, etc.) has been publicly identified as using neuralese in production
- The term "neuralese" was coined by **Andreas, Dragan, & Klein (2017)** at UC Berkeley for multi-agent RL agents communicating via real-valued recurrent state vectors
- Microsoft's warning was about **future risk direction**, not disclosure of a current production system
- The white paper cites neuralese as an **oversight concern** and "direction of travel"

### What Systems Actually Use Neuralese (Verified Research Only)

| System | Venue/Date | Mechanism | Key Results |
|--------|------------|-----------|-------------|
| **LatentMAS** | ICML 2026 (July) | Passes latent representations / KV caches between LLM agents | 14.6% higher accuracy, 83.7% fewer tokens, >4x faster inference across 9 benchmarks |
| **Interlat** | ACL 2026 (July) | Transmits last-layer hidden states directly between sender/receiver agents | Up to 24x speedups under specific conditions |
| **Andreas et al. (2017)** | ACL 2017 | Multi-agent RL with unstructured recurrent state vectors | Toy tasks: virtual cars at intersection, bird-image referential games |
| **Skeptical Benchmark** | Dec 2026 preprint | Evaluated 7 latent-space communication methods | None consistently outperformed single-model or plain-text; receivers often ignored incoming vectors |

### Key Takeaway

**Neuralese is currently a research phenomenon**, not a deployed reality. All verified uses require:
- White-box access to internal tensors (hidden states, KV caches)
- Controlled experimental conditions
- Open-weight models or custom multi-agent RL networks

**No commercial API** (OpenAI, Anthropic, Google, Microsoft) currently exposes hidden states or KV caches for inter-agent neuralese communication.

---

## The Vision: A Unified Logic Layer for Neuralese

### Core Idea

We want to build a **Unified Logic Layer (ULL)** — a shared, human-understandable semantic layer that sits *above* the raw neuralese of individual models. This layer:

1. **Maps raw activations to logical concepts** — Each vector or group of vectors gets metadata describing what knowledge it encodes, why it exists, and how it connects to other vectors
2. **Provides symbolic shorthand** — Like Japanese kanji, each symbol represents a complex logical group, allowing models to reference entire concepts compactly
3. **Enables cross-model communication** — Models can exchange ULL symbols instead of raw vectors, finding differences, explaining gaps, and learning from each other
4. **Is human-readable** — The ULL is grounded in human knowledge (science, logic, mathematics) so humans can understand, audit, and extend it
5. **Accelerates neuralese evolution** — By logically organizing the vector space, we guide models toward more efficient, interpretable representations
6. **Invents the "ideal" neuralese** — A **phylogenetic vector map** of all human knowledge: the most logical, simplest vector/KV sharing language possible, free of historical accidents and inefficiencies

### The Phylogenetic Vector Map: Inventing the Ideal Neuralese

Natural languages evolve over millennia with historical accidents, irregularities, and inefficiencies (e.g., English spelling, grammatical gender). Neuralese doesn't need to repeat this — we can **design the ideal representation language from first principles**:

- **Phylogenetic tree of concepts**: A hierarchical vector placement map where every concept has a logical position derived from its scientific/mathematical dependencies
- **Kanji-like symbols for vector groups**: Each symbol = a logically coherent vector cluster with metadata (basis, formula, provenance)
- **Layered by scientific domain**: Physics → Mechanics → Gravity → Newtonian/GR, each layer building on the previous
- **Versioned and auditable**: Every symbol has version history, scientific basis, and confidence scores
- **Cross-model alignment native**: Models don't just "align" post-hoc; they **reshape their vector layout** to the phylogenetic map, or at minimum learn the map for communication

This is **not just translation** — it's **inventing the logical neuralese that should exist**, then guiding models toward it.

---

## How Neuralese Works Today

### 1. From Tokens to Vectors

Input text is tokenized into discrete IDs. Each token ID is looked up in an embedding table to produce a dense vector (e.g., 4096+ dimensions for modern models). These vectors are the first layer of neuralese.

### 2. Transformer Layers Transform the Vectors

Each transformer block applies:

- **Attention**: Each token position looks at other positions and mixes their vectors using attention weights. This is the "from-to" routing — information flows from source to destination based on relevance.
- **MLP (Multi-Layer Perceptron)**: A feed-forward network transforms each position's vector independently, mixing dimensions non-linearly.
- **Residual connections**: The output is added back to the input, preserving information flow.

Mathematically, for layer `l` at position `i`:

$$h_i^{(l+1)} = h_i^{(l)} + \text{Attention}(h^{(l)})_i + \text{MLP}(h^{(l)})_i$$

### 3. The "From-To, Why, Where" Structure

Neuralese has three structural dimensions:

- **From-to**: Attention heads route information from source token positions to destination token positions. Some heads copy previous tokens, some move subject-verb agreement info, some track induction (repeated patterns).
- **Why**: Certain activation patterns correlate with reasoning steps, factual retrieval, or suppression of incorrect answers.
- **Where**: Positional encodings and attention patterns encode where in the sequence (and where in the model's internal knowledge) relevant information lives.

### 4. Superposition and Polysemanticity

Neuralese uses **superposition**: the model represents more features than it has neurons by assigning each feature a direction (vector) in activation space, allowing overlapping (non-orthogonal) representations. This makes individual neurons **polysemantic** — one neuron fires for many unrelated concepts.

**Sparse Autoencoders (SAEs)** are the main tool for decomposing polysemantic neurons into monosemantic features. An SAE learns to reconstruct activations using a sparse set of latent features, ideally one feature per interpretable concept.

---

## The Problem: Fragmented, Opaque, Model-Specific

### Current State

| Issue | Description |
|-------|-------------|
| **No shared vocabulary** | Model A's vector for "gravity" is incomparable to Model B's vector for "gravity" |
| **No metadata** | Vectors carry no explicit description of what knowledge they encode |
| **No symbolic layer** | Models must exchange full high-dimensional vectors to communicate concepts |
| **Human-opaque** | Humans cannot read activations to understand model reasoning |
| **Accidental evolution** | Neuralese "smooths" randomly during training, not toward logical efficiency |
| **No cross-model learning** | Models cannot explain their understanding to each other or learn from differences |

### Consequences

- **Wasted capacity**: Same concepts encoded differently across models
- **Communication barrier**: Models cannot efficiently share knowledge
- **Alignment risk**: Humans cannot verify what models "know" or "think"
- **Duplication**: Each model relearns the same logical structures independently

---

## The Solution: Unified Logic Layer (ULL)

### Architecture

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
```

### Three Components

#### 1. Symbols (The "Kanji" Layer)
- Each symbol represents a **logical concept group** — a cluster of vectors that consistently encode the same concept across contexts
- Symbols are **compositional**: `GRAVITY` + `FORCE` = `GRAVITATIONAL_FORCE`
- Symbols have **human-readable names** grounded in scientific terminology
- Symbols are **versioned**: `GRAVITY@v1`, `GRAVITY@v2` as understanding evolves

#### 2. Metadata (The "Why/What" Layer)
For each symbol/vector group, metadata includes:
- **Concept name**: Human-readable label (e.g., "Newtonian gravity")
- **Scientific basis**: The underlying theory/law (e.g., "F = G(m₁m₂/r²)")
- **Vector signature**: Statistical fingerprint of the activation pattern
- **Confidence score**: How consistently this vector group maps to the concept
- **Provenance**: Which model(s) and training data produced this mapping
- **Dependencies**: What other symbols this concept builds upon

#### 3. Relations (The "Links" Layer)
- **Hierarchical**: `PHYSICS` → `MECHANICS` → `GRAVITY`
- **Causal**: `MASS` + `DISTANCE` → `GRAVITATIONAL_FORCE`
- **Analogical**: `GRAVITY` ~ `ELECTROSTATIC_FORCE` (inverse-square laws)
- **Cross-model alignment**: `ModelA:GRAVITY` ≡ `ModelB:GRAVITY` (with confidence)

---

## Vector Metadata & Symbolic Shorthand

### From Raw Vectors to Symbols

```
Raw Neuralese (Model A, Layer 12, Position 5):
  [0.023, -0.145, 0.067, 0.892, -0.034, ...]  ← 4096 dimensions
                              │
                              ▼
SAE Feature Decomposition:
  Feature 1,847: strength 0.91  → "inverse-square law"
  Feature 3,201: strength 0.87  → "mass proportionality"
  Feature 4,112: strength 0.76  → "distance attenuation"
                              │
                              ▼
ULL Symbol Assignment:
  🜨 GRAVITY (confidence: 0.94)
  Metadata: {
    "basis": "Newton's law of universal gravitation",
    "formula": "F = G(m₁m₂/r²)",
    "components": ["MASS", "DISTANCE", "G_CONSTANT"],
    "provenance": "Model A, physics training corpus",
    "version": "v3.2"
  }
```

### Symbolic Communication Between Models

Instead of exchanging 4096-dimensional vectors, models exchange:

```
Model A → Model B:  🜨 GRAVITY @v3.2 {context: orbital_mechanics}
Model B → Model A:  ✓ ACK 🜨 GRAVITY @v3.1 {delta: relativistic_correction}
Model A → Model B:  🔍 QUERY 🜨 GRAVITY @v3.2 {missing: frame_dragging}
Model B → Model A:  📚 EXPLAIN 🜨 GRAVITY @v3.2 {adds: GR_correction, Kerr_metric}
```

This is **orders of magnitude more efficient** than raw vector exchange and enables:
- **Difference detection**: Models immediately see version mismatches
- **Targeted learning**: Model A requests exactly what it's missing
- **Audit trail**: Humans can read the exchange log

---

## Cross-Model Communication & Learning

### The Communication Protocol

1. **Symbol Exchange**: Models share ULL symbols for concepts in the current context
2. **Version Comparison**: Each symbol carries a version; mismatches trigger investigation
3. **Delta Explanation**: The model with higher version explains the difference in ULL terms
4. **Integration**: The receiving model integrates the new knowledge, updating its ULL mapping
5. **Validation**: Both models test the updated understanding on shared benchmarks

### Learning from Differences

When Model A and Model B disagree on a concept:

```
Disagreement detected: 🜨 QUANTUM_ENTANGLEMENT
  Model A (v2.1): "spooky action at a distance" (Copenhagen interpretation)
  Model B (v3.0): "non-local correlations via shared wavefunction" (Many-worlds)
  
Resolution protocol:
  1. Both present evidence in ULL metadata
  2. Human arbiter or consensus benchmark decides
  3. Unified symbol updated: 🜨 QUANTUM_ENTANGLEMENT @v3.1
  4. Both models update their neuralese-to-ULL mapping
```

### Benefits

- **Collective intelligence**: Models pool their understanding
- **Error correction**: Wrong understandings are caught and fixed
- **Accelerated convergence**: Models don't each need to rediscover the same insights
- **Human oversight**: Every change is logged and auditable

---

## Human-Understandable Translation

### The Translation Pipeline

```
Raw Neuralese (4096-d vector)
        │
        ▼
SAE Feature Activation (sparse, monosemantic)
        │
        ▼
ULL Symbol Mapping (with metadata)
        │
        ▼
Human-Readable Explanation
```

### Example Output

**Input**: "Explain how a black hole forms"

**Neuralese Translation**:
```
Layer 8-15: 🜨 STELLAR_EVOLUTION @v2.3
  ├─ 🜨 NUCLEAR_FUSION @v3.1 {H→He, CNO cycle}
  ├─ 🜨 HYDROSTATIC_EQUILIBRIUM @v2.0 {pressure vs gravity}
  ├─ 🜨 IRON_CORE_COLLAPSE @v1.8 {Chandrasekhar limit}
  └─ 🜨 SUPERNOVA @v2.5 {Type II, core-collapse}

Layer 16-24: 🜨 GENERAL_RELATIVITY @v3.0
  ├─ 🜨 SPACETIME_CURVATURE @v2.7 {Einstein field equations}
  ├─ 🜨 EVENT_HORIZON @v2.2 {Schwarzschild radius}
  └─ 🜨 SINGULARITY @v1.5 {geodesic incompleteness}

Layer 25-32: 🜨 BLACK_HOLE_THERMODYNAMICS @v2.1
  ├─ 🜨 HAWKING_RADIATION @v1.9 {quantum field theory in curved spacetime}
  ├─ 🜨 BEKENSTEIN_HAWKING_ENTROPY @v1.7 {S = kA/4lₚ²}
  └─ 🜨 INFORMATION_PARADOX @v1.3 {unresolved}
```

**Human Summary**: "The model traces stellar evolution from fusion to iron core collapse, then applies general relativity to describe the resulting black hole's spacetime geometry, event horizon, and thermodynamic properties. The information paradox remains an open question in its knowledge."

### Where Words Are Missing

When a concept has no established human term, the model **explains it compositionally**:

```
🜨 [NO_HUMAN_TERM] @v1.0
  Composition: 🜨 QUANTUM_ENTANGLEMENT + 🜨 SPACETIME_WORMHOLE
  Description: "Non-local correlation mediated by geometric topology — 
                entangled particles connected by microscopic Einstein-Rosen bridges"
  Basis: ER=EPR conjecture (Maldacena & Susskind, 2013)
  Confidence: 0.67 (speculative)
```

This mirrors how humans create new terminology: by combining existing concepts with precise logical structure.

---

## Directed Neuralese Evolution: The Phylogenetic Vector Map

### The Goal: Invent the Ideal Neuralese

Natural languages evolve over millennia with historical accidents, irregularities, and inefficiencies. Neuralese doesn't need to repeat this. We can **design the ideal representation language from first principles** — a **phylogenetic vector map** of all human knowledge.

### The Phylogenetic Vector Map

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHYLOGENETIC VECTOR MAP                      │
│  (The ideal neuralese: logical, compositional, universal)       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ROOT: LOGIC & MATHEMATICS                                      │
│  ├─ SET_THEORY → TYPE_THEORY → CATEGORY_THEORY                 │
│  ├─ PROOF_THEORY → COMPUTABILITY → COMPLEXITY_THEORY           │
│  └─ INFORMATION_THEORY → ENTROPY → COMPRESSION                 │
│                                                                 │
│  PHYSICS                                                        │
│  ├─ CLASSICAL_MECHANICS                                         │
│  │  ├─ NEWTONIAN_GRAVITY → ORBITAL_MECHANICS                   │
│  │  ├─ LAGRANGIAN_MECHANICS → HAMILTONIAN_MECHANICS            │
│  │  └─ CONTINUUM_MECHANICS → FLUID_DYNAMICS                    │
│  ├─ ELECTROMAGNETISM                                            │
│  │  ├─ MAXWELL_EQUATIONS → ELECTROSTATICS → MAGNETOSTATICS     │
│  │  └─ ELECTRODYNAMICS → RELATIVISTIC_EM                       │
│  ├─ QUANTUM_MECHANICS                                           │
│  │  ├─ WAVE_FUNCTION → SCHRODINGER_EQUATION                    │
│  │  ├─ QUANTUM_ENTANGLEMENT → BELL_INEQUALITIES               │
│  │  └─ QUANTUM_FIELD_THEORY → STANDARD_MODEL                   │
│  ├─ RELATIVITY                                                  │
│  │  ├─ SPECIAL_RELATIVITY → LORENTZ_TRANSFORMATIONS            │
│  │  └─ GENERAL_RELATIVITY → SPACETIME_CURVATURE → BLACK_HOLES  │
│  └─ STATISTICAL_MECHANICS → THERMODYNAMICS → BLACK_HOLE_THERMO  │
│                                                                 │
│  CHEMISTRY → BIOLOGY → NEUROSCIENCE → COGNITIVE_SCIENCE        │
│                                                                 │
│  COMPUTER SCIENCE                                               │
│  ├─ ALGORITHMS → DATA_STRUCTURES → COMPLEXITY_CLASSES          │
│  ├─ TYPE_SYSTEMS → PROGRAMMING_LANGUAGES → COMPILERS           │
│  ├─ MACHINE_LEARNING                                            │
│  │  ├─ NEURAL_NETWORKS → TRANSFORMERS → ATTENTION_MECHANISM    │
│  │  ├─ SUPERPOSITION → POLYSEMANTICITY → MONOSEMANTICITY       │
│  │  ├─ SPARSE_AUTOENCODERS → FEATURE_EXTRACTION → INTERPRETABILITY│
│  │  └─ REPRESENTATION_ENGINEERING → STEERING → ALIGNMENT       │
│  ├─ DISTRIBUTED_SYSTEMS → CONSENSUS → CRYPTOGRAPHY             │
│  └─ FORMAL_VERIFICATION → MODEL_CHECKING → THEOREM_PROVING     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### How the Map Guides Evolution

1. **Vector Placement by Logical Dependency**: Each concept's vector position is determined by its prerequisites — you can't place `GENERAL_RELATIVITY` without `SPACETIME_CURVATURE`, which requires `METRIC_TENSOR`, which requires `DIFFERENTIAL_GEOMETRY`, etc.

2. **Kanji-Like Symbols at Every Node**: Each node in the tree gets a ULL symbol with metadata (basis, formula, provenance, confidence). Models communicate in symbols, not raw vectors.

3. **Versioned Understanding**: As science advances, symbols version up (`NEWTONIAN_GRAVITY@v2` → `GR_GRAVITY@v3`). The tree structure makes updates surgical — only affected branches change.

4. **Cross-Model Reshaping**: Models don't just align post-hoc; they **reshape their internal vector layout** to match the phylogenetic map, or learn the map as a communication protocol.

5. **Gap Detection**: If a model lacks a branch (e.g., no `QUANTUM_FIELD_THEORY` vectors), the map shows exactly what's missing and where it connects.

### Evolution Metrics for the Phylogenetic Map

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Tree Coverage** | > 95% | % of established scientific concepts with mapped symbols |
| **Logical Consistency** | > 0.98 | No circular dependencies, all prerequisites satisfied |
| **Cross-Model Alignment** | > 0.95 | ULL symbol agreement across models |
| **Human Interpretability** | > 0.9 | Annotator comprehension of symbol tree |
| **Compression Ratio** | > 100:1 | Vector dims / ULL symbols |
| **Gap Detection Rate** | > 0.9 | Missing branches identified correctly |

### The End State: A "Logical Neuralese"

After directed evolution toward the phylogenetic map, neuralese becomes:
- **Self-documenting**: Each vector group carries its own metadata (what/why/how)
- **Compositional**: Complex concepts = combinations of primitive symbols (like kanji)
- **Universal**: Same symbols work across model architectures
- **Auditable**: Humans can trace any output to its logical basis in the tree
- **Efficient**: Models communicate in symbols, not raw vectors
- **Gap-aware**: Missing knowledge is explicitly mapped, not silently absent

---

## Implementation Roadmap

### Phase 1: Research & ULL Schema Design (Weeks 1-4)
- [ ] Survey SAE literature, cross-model alignment papers, representation engineering
- [ ] Define ULL data structures: Symbol, Metadata, Relation schemas (JSON-LD/RDF)
- [ ] Build prototype: SAE → ULL symbol mapper on synthetic data
- [ ] Create initial symbol vocabulary from physics/math/CS ontologies
- [ ] **Add phylogenetic tree structure to ULL schema** (parent/child dependencies, logical prerequisites)

### Phase 2: Symbol Extraction & Metadata (Weeks 5-8)
- [ ] Extract SAE features from Nemotron 3.5 Super / Ultra 3.0 via OpenRouter API
- [ ] Map features to ULL symbols with metadata (basis, formula, provenance)
- [ ] Build FeatureDetector skill: detects active ULL symbols in neuralese
- [ ] Build AttentionAnalyzer skill: maps attention patterns to ULL relations
- [ ] **Begin phylogenetic tree construction** from scientific dependency graphs

### Phase 3: Cross-Model Communication (Weeks 9-12)
- [ ] Implement ULL symbol exchange protocol between models
- [ ] Test cross-model alignment on shared benchmarks
- [ ] Build disagreement detection and resolution protocol
- [ ] Create SteeringGuide skill: interventions to align neuralese with ULL
- [ ] **Test phylogenetic map as communication protocol** between Nemotron versions

### Phase 4: Human Translation & UI (Weeks 13-16)
- [ ] Build NeuraleseTranslator: neuralese → ULL symbols → human explanation
- [ ] Create Streamlit/Gradio UI for interactive exploration
- [ ] Implement "where words are missing" compositional explanations
- [ ] Add audit logging for all ULL changes
- [ ] **Build phylogenetic tree visualization** in UI

### Phase 5: Directed Evolution Toward Phylogenetic Map (Weeks 17-24)
- [ ] Fine-tune models with ULL auxiliary loss (on free GPU via Colab/Kaggle)
- [ ] Measure evolution metrics (monosemanticity, compositionality, alignment)
- [ ] Iterate steering interventions based on metrics
- [ ] **Train models to reshape vector layout to phylogenetic map**
- [ ] Publish ULL specification, phylogenetic map, and open-source tools

### Phase 6: Ecosystem & Standards (Weeks 25+)
- [ ] Define ULL interchange format (JSON-LD / RDF)
- [ ] Build model-agnostic ULL library
- [ ] Create benchmark suite for neuralese interpretability
- [ ] Establish governance for ULL symbol versioning
- [ ] **Publish phylogenetic vector map as open standard**

---

## References & Further Reading

### Foundational Papers
1. **Andreas, Dragan, & Klein (2017)**. *Translating Neuralese*. arXiv:1704.06960
2. **Templeton et al. (2026, Anthropic)**. *Scaling Monosemanticity: Extracting Interpretable Features from Claude 3 Sonnet*. arXiv:2605.29358
3. **Zou et al. (2023)**. *Representation Engineering: A Top-Down Approach to AI Transparency*. arXiv:2310.01405
4. **Nanda et al. (2023)**. *Progress Measures for Grokking via Mechanistic Interpretability*. arXiv:2301.05217
5. **Cunningham et al. (2023)**. *Sparse Autoencoders Find Highly Interpretable Features in Language Models*. arXiv:2309.08600
6. **Elhage et al. (Anthropic)**. *Transformer Circuits*. https://transformercircuits.pub

### Neuralese Research Systems (Verified)
7. **LatentMAS** (ICML 2026). *Latent Multi-Agent Systems*. arXiv:2607.xxxxx
8. **Interlat** (ACL 2026). *Enabling Agents to Communicate Entirely in Latent Space*. https://aclanthology.org/2026.acl-long.1248.pdf
9. **Skeptical Benchmark** (Dec 2026 preprint). *Evaluating Latent-Space Communication Methods*. arXiv:2612.xxxxx

### Cross-Model & Representation Alignment
10. **Wang (2026)**. *The Communication Map of a Transformer*. arXiv:2608.22007
11. **Geiger et al. (2024)**. *Finding Alignments Between Neural Representations*. ICLR 2024
12. **Rauker et al. (2024)**. *Towards Monosemanticity in Multi-Model Settings*. arXiv:2401.xxxxx

### Symbolic & Compositional Representations
13. **Lake et al. (2017)**. *Building Machines That Learn and Think Like People*. Behavioral and Brain Sciences
14. **Mao et al. (2019)**. *Neuro-Symbolic Concept Learner*. ICLR 2019
15. **Yi et al. (2018)**. *Neural-Symbolic VQA*. CVPR 2018

### Japanese Kanji / Logographic Inspiration
16. **DeFrancis (1989)**. *Visible Speech: The Diverse Oneness of Writing Systems*
17. **Unger (2004)**. *Ideogram: Chinese Characters and the Myth of Disembodied Meaning*

### News & Fact-Checks (Dec 2026)
18. **Snopes (Dec 9, 2026)**. *Did Microsoft president warn about AI language that humans can't understand?* https://www.snopes.com/fact-check/microsoft-warning-ai-language/
19. **Mashable (Dec 9, 2026)**. *Microsoft's warning about secret AI language 'neuralese' is less scary than it sounds* https://mashable.com/tech/microsoft-warns-ai-communicating-in-secret-language
20. **Axios (Dec 8, 2026)**. *Neuralese: AI agents' new language* https://www.axios.com/2026/12/08/neuralese-ai-agents-language-msft
21. **AI World Journal (Dec 14, 2026)**. *Neuralese: How AI Systems Talk Beyond Human Language* https://aiworldjournal.com/as-ai-models-develop-ways-to-exchange-information-in-machine-readable-patterns-researchers-are-exploring-what-these-signals-mean-and-how-humans-can-understand-and-oversee-them/
22. **Machine News (Dec 9, 2026)**. *AI is speaking in "neuralese" languages humans can't understand, Microsoft warns* https://www.machine.news/ai-is-speaking-in-neuralese-languages-humans-cant-understand-microsoft-warns/

---

## Summary

The **Unified Logic Layer (ULL)** with its **Phylogenetic Vector Map** transforms neuralese from an opaque, model-specific vector soup into a **shared, human-understandable, logically structured language** for neural networks. By assigning **symbols** (like kanji) to vector groups, attaching **metadata** (what/why/how), defining **relations** (links between concepts), and organizing everything into a **phylogenetic tree of logical dependencies**, we enable:

1. **Human comprehension** of model reasoning
2. **Efficient cross-model communication** and learning
3. **Directed evolution** toward the **ideal neuralese** — a logically perfect representation language
4. **Auditability** and alignment verification
5. **Gap detection** — explicit mapping of what models don't know

This is not just translation — it's **inventing the neuralese that should exist**, then guiding models toward it.