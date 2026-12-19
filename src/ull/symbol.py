"""Symbol — The 'Kanji' layer of the Unified Logic Layer.

Each Symbol represents a logical concept group — a cluster of vectors that
consistently encode the same concept across contexts. Symbols are compositional,
versioned, and grounded in human scientific terminology.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class SymbolCategory(Enum):
    """High-level categories for symbols."""
    PHYSICS = "physics"
    MATHEMATICS = "mathematics"
    COMPUTER_SCIENCE = "computer_science"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    LOGIC = "logic"
    LINGUISTICS = "linguistics"
    PHILOSOPHY = "philosophy"
    ENGINEERING = "engineering"
    INTERDISCIPLINARY = "interdisciplinary"
    SPECULATIVE = "speculative"
    UNKNOWN = "unknown"


@dataclass
class SymbolVersion:
    """Version information for a symbol."""
    major: int
    minor: int = 0
    patch: int = 0
    label: Optional[str] = None  # e.g., "alpha", "beta", "rc1"

    def __str__(self) -> str:
        base = f"v{self.major}.{self.minor}.{self.patch}"
        if self.label:
            base += f"-{self.label}"
        return base

    def __lt__(self, other: "SymbolVersion") -> bool:
        if not isinstance(other, SymbolVersion):
            return NotImplemented
        self_key = (self.major, self.minor, self.patch)
        other_key = (other.major, other.minor, other.patch)
        if self_key != other_key:
            return self_key < other_key
        # Same major.minor.patch: pre-release < release (no label)
        if self.label is None and other.label is None:
            return False
        if self.label is None:
            return False  # release is greater than pre-release
        if other.label is None:
            return True   # pre-release is less than release
        return self.label < other.label

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SymbolVersion):
            return NotImplemented
        return (
            self.major, self.minor, self.patch, self.label
        ) == (
            other.major, other.minor, other.patch, other.label
        )

    @classmethod
    def parse(cls, version_str: str) -> "SymbolVersion":
        """Parse version string like 'v1.2.3' or 'v1.2.3-beta'.

        Raises ValueError with a clear message on non-numeric parts.
        """
        version_str = version_str.lstrip("vV")
        if "-" in version_str:
            version_part, label = version_str.split("-", 1)
        else:
            version_part, label = version_str, None
        parts_raw = version_part.split(".")
        if len(parts_raw) > 3:
            raise ValueError(f"Too many version components in '{version_str}'")
        try:
            parts = [int(p) for p in parts_raw]
        except ValueError as exc:
            raise ValueError(f"Non-numeric version part in '{version_str}': {exc}") from exc
        while len(parts) < 3:
            parts.append(0)
        return cls(parts[0], parts[1], parts[2], label)


@dataclass
class Symbol:
    """
    A Unified Logic Layer symbol — the 'kanji' of neuralese.

    Each symbol represents a logical concept group with:
    - A unique identifier and human-readable name
    - Version tracking as understanding evolves
    - Compositional structure (symbols can combine)
    - Category for organization
    - Confidence score for the mapping
    """
    id: str                    # Unique identifier, e.g., "GRAVITY", "QUANTUM_ENTANGLEMENT"
    name: str                  # Human-readable name, e.g., "Newtonian Gravity"
    version: SymbolVersion     # Current version
    category: SymbolCategory   # High-level category
    description: str           # Brief human-readable description
    composition: list[str] = field(default_factory=list)  # Component symbol IDs
    aliases: list[str] = field(default_factory=list)      # Alternative names
    confidence: float = 1.0    # Mapping confidence (0-1)
    provenance: str = ""       # Which model/data produced this mapping
    tags: list[str] = field(default_factory=list)         # Searchable tags
    tree_path: str = ""        # Phylogenetic tree path, e.g. "LOGIC/PHYSICS/GRAVITY"
    depth: int = 0             # Depth in phylogenetic tree

    def __post_init__(self):
        if isinstance(self.version, str):
            self.version = SymbolVersion.parse(self.version)
        if isinstance(self.category, str):
            self.category = SymbolCategory(self.category)

    def __str__(self) -> str:
        return f"{self.id}@{self.version}"

    def __repr__(self) -> str:
        return f"Symbol(id={self.id!r}, version={self.version}, confidence={self.confidence:.2f})"

    def compose_with(self, other: "Symbol", new_id: str, new_name: str) -> "Symbol":
        """Create a new symbol by composing this symbol with another."""
        return Symbol(
            id=new_id,
            name=new_name,
            version=SymbolVersion(1, 0, 0),
            category=self.category,
            description=f"Composition of {self.name} and {other.name}",
            composition=[self.id, other.id],
            confidence=min(self.confidence, other.confidence) * 0.9,  # Composition reduces confidence slightly
            provenance=f"Composed from {self.id} and {other.id}",
        )

    def to_dict(self) -> dict:
        """Serialize to dictionary for JSON storage."""
        return {
            "id": self.id,
            "name": self.name,
            "version": str(self.version),
            "category": self.category.value,
            "description": self.description,
            "composition": self.composition,
            "aliases": self.aliases,
            "confidence": self.confidence,
            "provenance": self.provenance,
            "tags": self.tags,
            "tree_path": self.tree_path,
            "depth": self.depth,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Symbol":
        """Deserialize from dictionary."""
        return cls(
            id=data["id"],
            name=data["name"],
            version=SymbolVersion.parse(data["version"]),
            category=SymbolCategory(data["category"]),
            description=data["description"],
            composition=data.get("composition", []),
            aliases=data.get("aliases", []),
            confidence=data.get("confidence", 1.0),
            provenance=data.get("provenance", ""),
            tags=data.get("tags", []),
            tree_path=data.get("tree_path", ""),
            depth=data.get("depth", 0),
        )


# Pre-defined core symbols for bootstrapping
CORE_SYMBOLS = {
    "GRAVITY": Symbol(
        id="GRAVITY",
        name="Newtonian Gravity",
        version=SymbolVersion(3, 2, 0),
        category=SymbolCategory.PHYSICS,
        description="Universal attractive force between masses",
        composition=["MASS", "DISTANCE", "G_CONSTANT"],
        aliases=["UNIVERSAL_GRAVITATION", "NEWTONIAN_GRAVITY"],
        confidence=0.95,
        provenance="Physics training corpus, Newton's Principia",
        tags=["force", "inverse-square", "classical-mechanics"],
    ),
    "MASS": Symbol(
        id="MASS",
        name="Mass",
        version=SymbolVersion(2, 1, 0),
        category=SymbolCategory.PHYSICS,
        description="Measure of matter content, source of gravitational field",
        confidence=0.98,
        provenance="Physics training corpus",
        tags=["property", "scalar", "kg"],
    ),
    "DISTANCE": Symbol(
        id="DISTANCE",
        name="Distance",
        version=SymbolVersion(2, 0, 0),
        category=SymbolCategory.PHYSICS,
        description="Spatial separation between objects",
        confidence=0.98,
        provenance="Physics training corpus",
        tags=["spatial", "metric", "meter"],
    ),
    "G_CONSTANT": Symbol(
        id="G_CONSTANT",
        name="Gravitational Constant",
        version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS,
        description="Proportionality constant in Newton's law of gravitation",
        confidence=0.99,
        provenance="CODATA 2018",
        tags=["constant", "fundamental", "6.674e-11"],
    ),
    "QUANTUM_ENTANGLEMENT": Symbol(
        id="QUANTUM_ENTANGLEMENT",
        name="Quantum Entanglement",
        version=SymbolVersion(3, 1, 0),
        category=SymbolCategory.PHYSICS,
        description="Non-local quantum correlations between particles",
        composition=["QUANTUM_STATE", "NON_LOCALITY", "MEASUREMENT"],
        aliases=["ENTANGLEMENT", "EPR_PAIR"],
        confidence=0.90,
        provenance="Quantum mechanics training corpus, Bell's theorem",
        tags=["quantum", "non-local", "correlation"],
    ),
    "SPACETIME_CURVATURE": Symbol(
        id="SPACETIME_CURVATURE",
        name="Spacetime Curvature",
        version=SymbolVersion(2, 7, 0),
        category=SymbolCategory.PHYSICS,
        description="Geometric manifestation of gravity in general relativity",
        composition=["METRIC_TENSOR", "STRESS_ENERGY", "EINSTEIN_EQUATIONS"],
        confidence=0.93,
        provenance="General relativity training corpus",
        tags=["relativity", "geometry", "gravity"],
    ),
    "NEURAL_NETWORK": Symbol(
        id="NEURAL_NETWORK",
        name="Neural Network",
        version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.COMPUTER_SCIENCE,
        description="Computational model inspired by biological neurons",
        composition=["LAYER", "WEIGHT", "ACTIVATION", "BACKPROPAGATION"],
        confidence=0.95,
        provenance="ML training corpus",
        tags=["ml", "deep-learning", "architecture"],
    ),
    "ATTENTION_MECHANISM": Symbol(
        id="ATTENTION_MECHANISM",
        name="Attention Mechanism",
        version=SymbolVersion(2, 0, 0),
        category=SymbolCategory.COMPUTER_SCIENCE,
        description="Dynamic weighting of input elements in transformers",
        composition=["QUERY", "KEY", "VALUE", "SOFTMAX"],
        confidence=0.96,
        provenance="Transformer architecture papers",
        tags=["transformer", "nlp", "mechanism"],
    ),
    "SPARSE_AUTOENCODER": Symbol(
        id="SPARSE_AUTOENCODER",
        name="Sparse Autoencoder",
        version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.COMPUTER_SCIENCE,
        description="Dictionary learning for monosemantic feature extraction",
        composition=["ENCODER", "DECODER", "SPARSITY_CONSTRAINT", "RELU"],
        confidence=0.94,
        provenance="Interpretability research (Anthropic, Cunningham et al.)",
        tags=["interpretability", "sae", "dictionary-learning"],
    ),
}


def get_core_symbol(symbol_id: str) -> Optional[Symbol]:
    """Get a core symbol by ID."""
    return CORE_SYMBOLS.get(symbol_id)


def list_core_symbols() -> list[Symbol]:
    """List all core symbols."""
    return list(CORE_SYMBOLS.values())
