"""Metadata — The 'Why/What' layer of the Unified Logic Layer.

Rich metadata for each symbol/vector group, describing what knowledge it encodes,
why it exists, and how it connects to human scientific understanding.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import json


class EvidenceLevel(Enum):
    """Level of evidence supporting the symbol mapping."""
    ESTABLISHED = "established"      # Well-established science (e.g., F=ma)
    CONSENSUS = "consensus"          # Scientific consensus (e.g., standard model)
    THEORETICAL = "theoretical"      # Strong theory, limited direct evidence
    SPECULATIVE = "speculative"      # Hypothesis, not yet confirmed
    EMPIRICAL = "empirical"          # Based on experimental data
    MATHEMATICAL = "mathematical"    # Pure mathematical derivation


class ProvenanceType(Enum):
    """Source of the symbol mapping."""
    TRAINING_CORPUS = "training_corpus"      # Learned from training data
    FINE_TUNING = "fine_tuning"              # Learned during fine-tuning
    HUMAN_ANNOTATED = "human_annotated"      # Manually created by humans
    CROSS_MODEL = "cross_model"              # Derived from cross-model alignment
    SAE_DISCOVERY = "sae_discovery"          # Discovered via SAE analysis
    COMPOSITIONAL = "compositional"          # Composed from other symbols


@dataclass
class ScientificBasis:
    """The scientific foundation for a symbol."""
    theory: str                    # Name of theory/law (e.g., "Newton's law of universal gravitation")
    formula: Optional[str] = None  # Mathematical formula (e.g., "F = G(m1*m2/r^2)")
    references: list[str] = field(default_factory=list)  # Citations, DOIs, URLs
    evidence_level: EvidenceLevel = EvidenceLevel.ESTABLISHED
    domain: str = ""               # Scientific domain (e.g., "classical_mechanics")
    assumptions: list[str] = field(default_factory=list)  # Key assumptions
    limitations: list[str] = field(default_factory=list)  # Known limitations

    def to_dict(self) -> dict:
        return {
            "theory": self.theory,
            "formula": self.formula,
            "references": self.references,
            "evidence_level": self.evidence_level.value,
            "domain": self.domain,
            "assumptions": self.assumptions,
            "limitations": self.limitations,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ScientificBasis":
        return cls(
            theory=data["theory"],
            formula=data.get("formula"),
            references=data.get("references", []),
            evidence_level=EvidenceLevel(data.get("evidence_level", "established")),
            domain=data.get("domain", ""),
            assumptions=data.get("assumptions", []),
            limitations=data.get("limitations", []),
        )


@dataclass
class VectorSignature:
    """Statistical fingerprint of the activation pattern for a symbol."""
    mean_activation: float = 0.0
    std_activation: float = 0.0
    sparsity: float = 0.0          # Fraction of near-zero dimensions
    top_dimensions: list[int] = field(default_factory=list)  # Most active dimension indices
    cosine_similarity_ref: Optional[list[float]] = None  # Similarity to reference vector
    layer_range: tuple[int, int] = (0, 0)  # Layers where this symbol is most active
    position_pattern: str = ""     # Where in sequence (e.g., "subject_position")

    def to_dict(self) -> dict:
        return {
            "mean_activation": self.mean_activation,
            "std_activation": self.std_activation,
            "sparsity": self.sparsity,
            "top_dimensions": self.top_dimensions,
            "cosine_similarity_ref": self.cosine_similarity_ref,
            "layer_range": self.layer_range,
            "position_pattern": self.position_pattern,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "VectorSignature":
        return cls(
            mean_activation=data.get("mean_activation", 0.0),
            std_activation=data.get("std_activation", 0.0),
            sparsity=data.get("sparsity", 0.0),
            top_dimensions=data.get("top_dimensions", []),
            cosine_similarity_ref=data.get("cosine_similarity_ref"),
            layer_range=tuple(data.get("layer_range", (0, 0))),
            position_pattern=data.get("position_pattern", ""),
        )


@dataclass
class Metadata:
    """
    Complete metadata for a ULL symbol — the 'why/what' layer.

    Contains everything needed to understand, verify, and use a symbol.
    """
    symbol_id: str
    scientific_basis: ScientificBasis
    vector_signature: VectorSignature
    provenance: ProvenanceType = ProvenanceType.TRAINING_CORPUS
    provenance_details: str = ""           # Specific model, dataset, training run
    confidence: float = 1.0                # Overall confidence in this mapping
    dependencies: list[str] = field(default_factory=list)  # Required prerequisite symbols
    related_symbols: list[str] = field(default_factory=list)  # Related but not required
    version_history: list[dict] = field(default_factory=list)  # Change log
    created_at: str = ""                   # ISO timestamp
    updated_at: str = ""                   # ISO timestamp
    annotated_by: str = ""                 # Human or system that created/verified
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "symbol_id": self.symbol_id,
            "scientific_basis": self.scientific_basis.to_dict(),
            "vector_signature": self.vector_signature.to_dict(),
            "provenance": self.provenance.value,
            "provenance_details": self.provenance_details,
            "confidence": self.confidence,
            "dependencies": self.dependencies,
            "related_symbols": self.related_symbols,
            "version_history": self.version_history,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "annotated_by": self.annotated_by,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Metadata":
        return cls(
            symbol_id=data["symbol_id"],
            scientific_basis=ScientificBasis.from_dict(data["scientific_basis"]),
            vector_signature=VectorSignature.from_dict(data["vector_signature"]),
            provenance=ProvenanceType(data.get("provenance", "training_corpus")),
            provenance_details=data.get("provenance_details", ""),
            confidence=data.get("confidence", 1.0),
            dependencies=data.get("dependencies", []),
            related_symbols=data.get("related_symbols", []),
            version_history=data.get("version_history", []),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            annotated_by=data.get("annotated_by", ""),
            tags=data.get("tags", []),
        )

    def add_version_entry(self, version: str, changes: str, author: str) -> None:
        """Add an entry to version history."""
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        self.version_history.append({
            "version": version,
            "changes": changes,
            "author": author,
            "timestamp": now,
        })
        self.updated_at = now


# Example metadata for GRAVITY symbol
GRAVITY_METADATA = Metadata(
    symbol_id="GRAVITY",
    scientific_basis=ScientificBasis(
        theory="Newton's law of universal gravitation",
        formula="F = G(m1*m2/r^2)",
        references=[
            "Newton, I. (1687). Philosophiæ Naturalis Principia Mathematica",
            "CODATA 2018 recommended values for G",
        ],
        evidence_level=EvidenceLevel.ESTABLISHED,
        domain="classical_mechanics",
        assumptions=[
            "Point masses or spherical symmetry",
            "Non-relativistic velocities",
            "Weak gravitational fields",
        ],
        limitations=[
            "Fails at relativistic speeds",
            "Fails in strong gravitational fields (need GR)",
            "Doesn't explain quantum gravity",
        ],
    ),
    vector_signature=VectorSignature(
        mean_activation=0.72,
        std_activation=0.15,
        sparsity=0.87,
        top_dimensions=[1847, 3201, 4112, 987, 2341],
        layer_range=(8, 24),
        position_pattern="physics_concept_token",
    ),
    provenance=ProvenanceType.SAE_DISCOVERY,
    provenance_details="Nemotron 3.5 Super, SAE feature 1847/3201/4112 cluster",
    confidence=0.94,
    dependencies=["MASS", "DISTANCE", "G_CONSTANT"],
    related_symbols=["SPACETIME_CURVATURE", "ORBITAL_MECHANICS", "TIDAL_FORCE"],
    version_history=[
        {"version": "v1.0", "changes": "Initial mapping from SAE features", "author": "auto", "timestamp": "2024-01-15T00:00:00Z"},
        {"version": "v2.0", "changes": "Added relativistic correction metadata", "author": "human", "timestamp": "2024-06-20T00:00:00Z"},
        {"version": "v3.2", "changes": "Refined vector signature from Nemotron Ultra", "author": "cross_model", "timestamp": "2024-12-01T00:00:00Z"},
    ],
    created_at="2024-01-15T00:00:00Z",
    updated_at="2024-12-01T00:00:00Z",
    annotated_by="cross_model_alignment",
    tags=["force", "inverse-square", "classical-mechanics", "fundamental"],
)


def save_metadata(metadata: Metadata, filepath: str) -> None:
    """Save metadata to JSON file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(metadata.to_dict(), f, indent=2, ensure_ascii=False)


def load_metadata(filepath: str) -> Metadata:
    """Load metadata from JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return Metadata.from_dict(json.load(f))
