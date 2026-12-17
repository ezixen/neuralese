# Unified Logic Layer (ULL) — Data Structure Specification

## Overview

The ULL defines a standardized, versioned, and extensible data model for representing
logical concepts extracted from neural network activations. It consists of three
core components: **Symbols**, **Metadata**, and **Relations**.

All structures are designed to be serializable to JSON-LD/RDF for interoperability.

---

## 1. Symbol Schema

### JSON Representation

```json
{
  "id": "GRAVITY",
  "name": "Newtonian Gravity",
  "version": "v3.2.0",
  "category": "physics",
  "description": "Universal attractive force between masses",
  "composition": ["MASS", "DISTANCE", "G_CONSTANT"],
  "aliases": ["UNIVERSAL_GRAVITATION", "NEWTONIAN_GRAVITY"],
  "confidence": 0.95,
  "provenance": "Physics training corpus, Newton's Principia",
  "tags": ["force", "inverse-square", "classical-mechanics"]
}
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier (UPPER_SNAKE_CASE) |
| `name` | string | Yes | Human-readable name |
| `version` | string | Yes | Semantic version (vMAJOR.MINOR.PATCH[-label]) |
| `category` | string | Yes | One of: physics, mathematics, computer_science, chemistry, biology, logic, linguistics, philosophy, engineering, interdisciplinary, speculative, unknown |
| `description` | string | Yes | Brief human-readable description |
| `composition` | string[] | No | Component symbol IDs (for compositional symbols) |
| `aliases` | string[] | No | Alternative names |
| `confidence` | number | No | Mapping confidence 0-1 (default: 1.0) |
| `provenance` | string | No | Source of mapping |
| `tags` | string[] | No | Searchable tags |

### Version Format

```
vMAJOR.MINOR.PATCH[-label]
```

- **MAJOR**: Breaking changes (concept redefinition)
- **MINOR**: New components, expanded scope
- **PATCH**: Metadata refinements, confidence updates
- **label**: Optional pre-release (alpha, beta, rc1)

---

## 2. Metadata Schema

### JSON Representation

```json
{
  "symbol_id": "GRAVITY",
  "scientific_basis": {
    "theory": "Newton's law of universal gravitation",
    "formula": "F = G(m₁m₂/r²)",
    "references": [
      "Newton, I. (1687). Philosophiæ Naturalis Principia Mathematica",
      "CODATA 2018 recommended values for G"
    ],
    "evidence_level": "established",
    "domain": "classical_mechanics",
    "assumptions": [
      "Point masses or spherical symmetry",
      "Non-relativistic velocities",
      "Weak gravitational fields"
    ],
    "limitations": [
      "Fails at relativistic speeds",
      "Fails in strong gravitational fields (need GR)",
      "Doesn't explain quantum gravity"
    ]
  },
  "vector_signature": {
    "mean_activation": 0.72,
    "std_activation": 0.15,
    "sparsity": 0.87,
    "top_dimensions": [1847, 3201, 4112, 987, 2341],
    "cosine_similarity_ref": [0.94, 0.91, 0.89],
    "layer_range": [8, 24],
    "position_pattern": "physics_concept_token"
  },
  "provenance": "sae_discovery",
  "provenance_details": "Nemotron 3.5 Super, SAE feature 1847/3201/4112 cluster",
  "confidence": 0.94,
  "dependencies": ["MASS", "DISTANCE", "G_CONSTANT"],
  "related_symbols": ["SPACETIME_CURVATURE", "ORBITAL_MECHANICS", "TIDAL_FORCE"],
  "version_history": [
    {
      "version": "v1.0",
      "changes": "Initial mapping from SAE features",
      "author": "auto",
      "timestamp": "2024-01-15T00:00:00Z"
    },
    {
      "version": "v3.2",
      "changes": "Refined vector signature from Nemotron Ultra",
      "author": "cross_model",
      "timestamp": "2024-12-01T00:00:00Z"
    }
  ],
  "created_at": "2024-01-15T00:00:00Z",
  "updated_at": "2024-12-01T00:00:00Z",
  "annotated_by": "cross_model_alignment",
  "tags": ["force", "inverse-square", "classical-mechanics", "fundamental"]
}
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol_id` | string | Yes | References Symbol.id |
| `scientific_basis` | object | Yes | See ScientificBasis schema |
| `vector_signature` | object | Yes | See VectorSignature schema |
| `provenance` | string | Yes | One of: training_corpus, fine_tuning, human_annotated, cross_model, sae_discovery, compositional |
| `provenance_details` | string | No | Specific model, dataset, training run |
| `confidence` | number | No | Overall confidence 0-1 (default: 1.0) |
| `dependencies` | string[] | No | Required prerequisite symbol IDs |
| `related_symbols` | string[] | No | Related but not required symbol IDs |
| `version_history` | object[] | No | Change log entries |
| `created_at` | string | No | ISO 8601 timestamp |
| `updated_at` | string | No | ISO 8601 timestamp |
| `annotated_by` | string | No | Human or system identifier |
| `tags` | string[] | No | Searchable tags |

### ScientificBasis Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `theory` | string | Yes | Theory/law name |
| `formula` | string | No | Mathematical formula |
| `references` | string[] | No | Citations, DOIs, URLs |
| `evidence_level` | string | No | One of: established, consensus, theoretical, speculative, empirical, mathematical |
| `domain` | string | No | Scientific domain |
| `assumptions` | string[] | No | Key assumptions |
| `limitations` | string[] | No | Known limitations |

### VectorSignature Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `mean_activation` | number | No | Mean activation strength |
| `std_activation` | number | No | Standard deviation |
| `sparsity` | number | No | Fraction of near-zero dimensions (0-1) |
| `top_dimensions` | integer[] | No | Most active dimension indices |
| `cosine_similarity_ref` | number[] | No | Similarity to reference vectors |
| `layer_range` | integer[2] | No | [min_layer, max_layer] where active |
| `position_pattern` | string | No | Where in sequence (e.g., "subject_position") |

---

## 3. Relation Schema

### JSON Representation

```json
{
  "source": "GRAVITY",
  "target": "MASS",
  "relation_type": "requires",
  "confidence": 0.99,
  "evidence": "F = G(m₁m₂/r²) requires mass",
  "metadata": {},
  "provenance": "physics_knowledge",
  "bidirectional": false
}
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source symbol ID |
| `target` | string | Yes | Target symbol ID |
| `relation_type` | string | Yes | See RelationType enum |
| `confidence` | number | No | Confidence 0-1 (default: 1.0) |
| `evidence` | string | No | Human-readable evidence |
| `metadata` | object | No | Additional data |
| `provenance` | string | No | Who/what established this |
| `bidirectional` | boolean | No | Whether reverse also holds (default: false) |

### RelationType Enum

| Category | Types |
|---------|-------|
| **Hierarchical** | `is_a`, `part_of`, `subclass_of` |
| **Causal/Mechanistic** | `causes`, `enables`, `requires`, `produces` |
| **Compositional** | `composed_of`, `has_component` |
| **Mathematical** | `inverse_of`, `proportional_to`, `inverse_square` |
| **Analogical** | `analogous_to`, `isomorphic_to` |
| **Cross-model** | `alignment`, `version_mismatch`, `conflict` |
| **Temporal/Evolutionary** | `precedes`, `evolves_into`, `supersedes` |
| **Uncertainty** | `speculative_link`, `unknown` |

---

## 4. JSON-LD Context

```json
{
  "@context": {
    "ull": "https://neuralese.org/ull#",
    "schema": "http://schema.org/",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "owl": "http://www.w3.org/2002/07/owl#",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    
    "Symbol": "ull:Symbol",
    "Metadata": "ull:Metadata",
    "Relation": "ull:Relation",
    
    "id": "@id",
    "name": "rdfs:label",
    "version": "ull:version",
    "category": "ull:category",
    "description": "rdfs:comment",
    "composition": "ull:composedOf",
    "aliases": "ull:alias",
    "confidence": "ull:confidence",
    "provenance": "ull:provenance",
    "tags": "ull:tag",
    
    "scientific_basis": "ull:scientificBasis",
    "vector_signature": "ull:vectorSignature",
    "dependencies": "ull:dependsOn",
    "related_symbols": "ull:relatedTo",
    "version_history": "ull:versionHistory",
    
    "source": "ull:source",
    "target": "ull:target",
    "relation_type": "ull:relationType",
    "evidence": "ull:evidence"
  }
}
```

---

## 5. File Organization

```
data/
├── ull_vocabulary.jsonl      # One Symbol per line
├── ull_mappings.jsonl        # Feature → Symbol mappings
├── ull_metadata/             # One JSON file per symbol
│   ├── GRAVITY.json
│   ├── QUANTUM_ENTANGLEMENT.json
│   └── ...
├── ull_relations.jsonl       # One Relation per line
└── ull_graph.json            # Full RelationGraph export
```

### JSONL Format

Each line is a complete, valid JSON object. This enables streaming processing.

```jsonl
{"id": "GRAVITY", "name": "Newtonian Gravity", "version": "v3.2.0", ...}
{"id": "MASS", "name": "Mass", "version": "v2.1.0", ...}
```

---

## 6. Validation Rules

### Symbol Validation
- `id` must be UPPER_SNAKE_CASE
- `version` must match `^v\d+\.\d+\.\d+(-\w+)?$`
- `category` must be from allowed enum
- `confidence` must be in [0, 1]
- `composition` symbols must exist in vocabulary

### Metadata Validation
- `symbol_id` must reference existing Symbol
- `evidence_level` must be from allowed enum
- `provenance` must be from allowed enum
- `layer_range[0] <= layer_range[1]`
- `version_history` timestamps must be ISO 8601

### Relation Validation
- `source` and `target` must exist in vocabulary
- `relation_type` must be from allowed enum
- `confidence` must be in [0, 1]
- No self-loops (source != target) unless explicitly allowed

---

## 6. Migration & Versioning

### Symbol Version Migration

When a symbol's MAJOR version changes:
1. Old symbol ID is deprecated but retained
2. New symbol gets new ID or same ID with new MAJOR version
3. `SUPERSEDES` relation added from old to new
4. All mappings updated to reference new version
5. Migration logged in `version_history`

### Schema Evolution

- Additive changes only (new optional fields)
- Breaking changes require new schema version
- Schema version tracked in file header: `# ULL Schema v1.2.0`

---

## 7. Example: Complete GRAVITY Export

```json
{
  "symbol": {
    "id": "GRAVITY",
    "name": "Newtonian Gravity",
    "version": "v3.2.0",
    "category": "physics",
    "description": "Universal attractive force between masses",
    "composition": ["MASS", "DISTANCE", "G_CONSTANT"],
    "aliases": ["UNIVERSAL_GRAVITATION", "NEWTONIAN_GRAVITY"],
    "confidence": 0.95,
    "provenance": "Physics training corpus, Newton's Principia",
    "tags": ["force", "inverse-square", "classical-mechanics"]
  },
  "metadata": {
    "symbol_id": "GRAVITY",
    "scientific_basis": {
      "theory": "Newton's law of universal gravitation",
      "formula": "F = G(m₁m₂/r²)",
      "references": [
        "Newton, I. (1687). Philosophiæ Naturalis Principia Mathematica",
        "CODATA 2018 recommended values for G"
      ],
      "evidence_level": "established",
      "domain": "classical_mechanics",
      "assumptions": [
        "Point masses or spherical symmetry",
        "Non-relativistic velocities",
        "Weak gravitational fields"
      ],
      "limitations": [
        "Fails at relativistic speeds",
        "Fails in strong gravitational fields (need GR)",
        "Doesn't explain quantum gravity"
      ]
    },
    "vector_signature": {
      "mean_activation": 0.72,
      "std_activation": 0.15,
      "sparsity": 0.87,
      "top_dimensions": [1847, 3201, 4112, 987, 2341],
      "cosine_similarity_ref": [0.94, 0.91, 0.89],
      "layer_range": [8, 24],
      "position_pattern": "physics_concept_token"
    },
    "provenance": "sae_discovery",
    "provenance_details": "Nemotron 3.5 Super, SAE feature 1847/3201/4112 cluster",
    "confidence": 0.94,
    "dependencies": ["MASS", "DISTANCE", "G_CONSTANT"],
    "related_symbols": ["SPACETIME_CURVATURE", "ORBITAL_MECHANICS", "TIDAL_FORCE"],
    "version_history": [
      {"version": "v1.0", "changes": "Initial mapping from SAE features", "author": "auto", "timestamp": "2024-01-15T00:00:00Z"},
      {"version": "v3.2", "changes": "Refined vector signature from Nemotron Ultra", "author": "cross_model", "timestamp": "2024-12-01T00:00:00Z"}
    ],
    "created_at": "2024-01-15T00:00:00Z",
    "updated_at": "2024-12-01T00:00:00Z",
    "annotated_by": "cross_model_alignment",
    "tags": ["force", "inverse-square", "classical-mechanics", "fundamental"]
  },
  "relations": [
    {"source": "GRAVITY", "target": "FORCE", "relation_type": "is_a", "confidence": 0.99, "evidence": "Gravity is a fundamental force"},
    {"source": "GRAVITY", "target": "MASS", "relation_type": "requires", "confidence": 0.99, "evidence": "F = G(m₁m₂/r²) requires mass"},
    {"source": "GRAVITY", "target": "DISTANCE", "relation_type": "requires", "confidence": 0.99},
    {"source": "GRAVITY", "target": "G_CONSTANT", "relation_type": "has_component", "confidence": 0.99},
    {"source": "GRAVITY", "target": "SPACETIME_CURVATURE", "relation_type": "analogous_to", "confidence": 0.85, "evidence": "GR describes gravity as spacetime curvature"},
    {"source": "NEWTONIAN_GRAVITY", "target": "GRAVITY", "relation_type": "subclass_of", "confidence": 0.98},
    {"source": "GR_GRAVITY", "target": "NEWTONIAN_GRAVITY", "relation_type": "supersedes", "confidence": 0.93, "evidence": "GR reduces to Newtonian in weak-field limit"}
  ]
}
```
