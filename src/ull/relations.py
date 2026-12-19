"""Relations — The 'Links' layer of the Unified Logic Layer.

Defines relation types between symbols and provides a graph structure
for navigating the ULL knowledge network.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
from collections import defaultdict


class RelationType(Enum):
    """Types of relations between ULL symbols."""
    # Hierarchical
    IS_A = "is_a"                    # GRAVITY is_a FORCE
    PART_OF = "part_of"              # MASS is_part_of PHYSICS
    SUBCLASS_OF = "subclass_of"      # NEWTONIAN_GRAVITY subclass_of GRAVITY

    # Causal / Mechanistic
    CAUSES = "causes"                # MASS causes GRAVITATIONAL_FIELD
    ENABLES = "enables"              # MASS enables GRAVITY
    REQUIRES = "requires"            # GRAVITY requires MASS
    PRODUCES = "produces"            # FUSION produces ENERGY

    # Compositional
    COMPOSED_OF = "composed_of"      # GRAVITATIONAL_FORCE composed_of MASS, DISTANCE
    HAS_COMPONENT = "has_component"  # GRAVITY has_component G_CONSTANT

    # Mathematical / Structural
    INVERSE_OF = "inverse_of"        # DISTANCE inverse_of PROXIMITY
    PROPORTIONAL_TO = "proportional_to"  # FORCE proportional_to MASS
    INVERSE_SQUARE = "inverse_square"    # GRAVITY inverse_square DISTANCE

    # Analogical
    ANALOGOUS_TO = "analogous_to"    # GRAVITY analogous_to ELECTROSTATIC_FORCE
    ISOMORPHIC_TO = "isomorphic_to"  # Same mathematical structure

    # Cross-model
    ALIGNMENT = "alignment"          # ModelA:GRAVITY alignment ModelB:GRAVITY
    VERSION_MISMATCH = "version_mismatch"  # v3.2 vs v3.1
    CONFLICT = "conflict"            # Contradictory understandings

    # Temporal / Evolutionary
    PRECEDES = "precedes"            # NEWTONIAN_GRAVITY precedes GENERAL_RELATIVITY
    EVOLVES_INTO = "evolves_into"    # NEWTONIAN_GRAVITY evolves_into GR_GRAVITY
    SUPERSEDES = "supersedes"        # GR_GRAVITY supersedes NEWTONIAN_GRAVITY

    # Uncertainty
    SPECULATIVE_LINK = "speculative_link"  # Low-confidence relation
    UNKNOWN = "unknown"              # Relation type not determined


@dataclass
class Relation:
    """A directed relation between two ULL symbols."""
    source: str           # Source symbol ID
    target: str           # Target symbol ID
    relation_type: RelationType
    confidence: float = 1.0      # Confidence in this relation (0-1)
    evidence: str = ""           # Human-readable evidence
    metadata: dict = field(default_factory=dict)  # Additional data
    provenance: str = ""         # Who/what established this relation
    bidirectional: bool = False  # Whether relation holds in reverse
    auto_reverse: bool = False   # True if this edge was auto-generated as a reverse

    def __str__(self) -> str:
        return f"{self.source} --[{self.relation_type.value}]--> {self.target} ({self.confidence:.2f})"

    def reverse(self) -> "Relation":
        """Return the reverse relation."""
        reverse_type_map = {
            RelationType.IS_A: RelationType.PART_OF,
            RelationType.PART_OF: RelationType.IS_A,
            RelationType.SUBCLASS_OF: RelationType.IS_A,
            RelationType.CAUSES: RelationType.REQUIRES,
            RelationType.ENABLES: RelationType.REQUIRES,
            RelationType.REQUIRES: RelationType.ENABLES,
            RelationType.PRODUCES: RelationType.REQUIRES,
            RelationType.COMPOSED_OF: RelationType.HAS_COMPONENT,
            RelationType.HAS_COMPONENT: RelationType.COMPOSED_OF,
            RelationType.INVERSE_OF: RelationType.INVERSE_OF,
            RelationType.PROPORTIONAL_TO: RelationType.PROPORTIONAL_TO,
            RelationType.INVERSE_SQUARE: RelationType.INVERSE_SQUARE,
            RelationType.ANALOGOUS_TO: RelationType.ANALOGOUS_TO,
            RelationType.ISOMORPHIC_TO: RelationType.ISOMORPHIC_TO,
            RelationType.ALIGNMENT: RelationType.ALIGNMENT,
            RelationType.VERSION_MISMATCH: RelationType.VERSION_MISMATCH,
            RelationType.CONFLICT: RelationType.CONFLICT,
            RelationType.PRECEDES: RelationType.EVOLVES_INTO,
            RelationType.EVOLVES_INTO: RelationType.PRECEDES,
            RelationType.SUPERSEDES: RelationType.PRECEDES,
        }
        rev_type = reverse_type_map.get(self.relation_type, RelationType.UNKNOWN)
        return Relation(
            source=self.target,
            target=self.source,
            relation_type=rev_type,
            confidence=self.confidence,
            evidence=self.evidence,
            metadata=self.metadata,
            provenance=self.provenance,
            bidirectional=True,
            auto_reverse=True,
        )

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "relation_type": self.relation_type.value,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "metadata": self.metadata,
            "provenance": self.provenance,
            "bidirectional": self.bidirectional,
            "auto_reverse": self.auto_reverse,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Relation":
        return cls(
            source=data["source"],
            target=data["target"],
            relation_type=RelationType(data["relation_type"]),
            confidence=data.get("confidence", 1.0),
            evidence=data.get("evidence", ""),
            metadata=data.get("metadata", {}),
            provenance=data.get("provenance", ""),
            bidirectional=data.get("bidirectional", False),
            auto_reverse=data.get("auto_reverse", False),
        )


class RelationGraph:
    """Graph of ULL symbols and their relations."""

    def __init__(self):
        self.nodes: set[str] = set()
        self.edges: list[Relation] = []
        self._adjacency: dict[str, list[Relation]] = defaultdict(list)
        self._reverse_adjacency: dict[str, list[Relation]] = defaultdict(list)

    def add_symbol(self, symbol_id: str) -> None:
        """Add a symbol node."""
        self.nodes.add(symbol_id)

    def add_relation(self, relation: Relation) -> None:
        """Add a relation edge."""
        self.nodes.add(relation.source)
        self.nodes.add(relation.target)
        self.edges.append(relation)
        self._adjacency[relation.source].append(relation)
        self._reverse_adjacency[relation.target].append(relation)

        if relation.bidirectional and not relation.auto_reverse:
            rev = relation.reverse()
            self.edges.append(rev)
            self._adjacency[rev.source].append(rev)
            self._reverse_adjacency[rev.target].append(rev)

    def get_outgoing(self, symbol_id: str, relation_type: Optional[RelationType] = None) -> list[Relation]:
        """Get outgoing relations from a symbol."""
        relations = self._adjacency.get(symbol_id, [])
        if relation_type:
            return [r for r in relations if r.relation_type == relation_type]
        return relations

    def get_incoming(self, symbol_id: str, relation_type: Optional[RelationType] = None) -> list[Relation]:
        """Get incoming relations to a symbol."""
        relations = self._reverse_adjacency.get(symbol_id, [])
        if relation_type:
            return [r for r in relations if r.relation_type == relation_type]
        return relations

    def get_neighbors(self, symbol_id: str, relation_type: Optional[RelationType] = None) -> list[str]:
        """Get neighboring symbol IDs."""
        outgoing = self.get_outgoing(symbol_id, relation_type)
        incoming = self.get_incoming(symbol_id, relation_type)
        neighbors = set()
        for r in outgoing:
            neighbors.add(r.target)
        for r in incoming:
            neighbors.add(r.source)
        return list(neighbors)

    def find_path(self, source: str, target: str, max_depth: int = 5) -> list[list[Relation]]:
        """Find all paths between two symbols up to max_depth."""
        paths = []

        def dfs(current: str, target: str, path: list[Relation], depth: int):
            if depth > max_depth:
                return
            if current == target:
                paths.append(path.copy())
                return
            for relation in self.get_outgoing(current):
                if relation not in path:  # Avoid cycles
                    path.append(relation)
                    dfs(relation.target, target, path, depth + 1)
                    path.pop()

        dfs(source, target, [], 0)
        return paths

    def get_subgraph(self, symbol_ids: list[str]) -> "RelationGraph":
        """Extract subgraph containing only specified symbols."""
        subgraph = RelationGraph()
        for symbol_id in symbol_ids:
            subgraph.add_symbol(symbol_id)
        for relation in self.edges:
            if relation.source in symbol_ids and relation.target in symbol_ids:
                subgraph.add_relation(relation)
        return subgraph

    def to_dict(self) -> dict:
        return {
            "nodes": list(self.nodes),
            "edges": [r.to_dict() for r in self.edges],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "RelationGraph":
        graph = cls()
        for node in data.get("nodes", []):
            graph.add_symbol(node)
        for edge_data in data.get("edges", []):
            relation = Relation.from_dict(edge_data)
            graph.nodes.add(relation.source)
            graph.nodes.add(relation.target)
            graph.edges.append(relation)
            graph._adjacency[relation.source].append(relation)
            graph._reverse_adjacency[relation.target].append(relation)
        return graph


# Core relations for bootstrapping
CORE_RELATIONS = [
    # Gravity hierarchy
    Relation("GRAVITY", "FORCE", RelationType.IS_A, confidence=0.99, evidence="Gravity is a fundamental force"),
    Relation("NEWTONIAN_GRAVITY", "GRAVITY", RelationType.SUBCLASS_OF, confidence=0.98),
    Relation("GR_GRAVITY", "GRAVITY", RelationType.SUBCLASS_OF, confidence=0.95),
    Relation("GR_GRAVITY", "NEWTONIAN_GRAVITY", RelationType.SUPERSEDES, confidence=0.93, evidence="GR reduces to Newtonian in weak-field limit"),

    # Gravity components
    Relation("GRAVITY", "MASS", RelationType.REQUIRES, confidence=0.99, evidence="F = G(m₁m₂/r²)"),
    Relation("GRAVITY", "DISTANCE", RelationType.REQUIRES, confidence=0.99),
    Relation("GRAVITY", "G_CONSTANT", RelationType.HAS_COMPONENT, confidence=0.99),
    Relation("GRAVITATIONAL_FORCE", "MASS", RelationType.PROPORTIONAL_TO, confidence=0.98),
    Relation("GRAVITATIONAL_FORCE", "DISTANCE", RelationType.INVERSE_SQUARE, confidence=0.98),

    # Cross-model alignment
    Relation("MODEL_A:GRAVITY", "MODEL_B:GRAVITY", RelationType.ALIGNMENT, confidence=0.95, provenance="cross_model_alignment"),

    # Analogies
    Relation("GRAVITY", "ELECTROSTATIC_FORCE", RelationType.ANALOGOUS_TO, confidence=0.90, evidence="Both inverse-square laws"),
    Relation("GRAVITY", "ELECTROSTATIC_FORCE", RelationType.ISOMORPHIC_TO, confidence=0.85, evidence="Same 1/r² mathematical structure"),

    # Evolution
    Relation("NEWTONIAN_GRAVITY", "GR_GRAVITY", RelationType.EVOLVES_INTO, confidence=0.93),
    Relation("NEWTONIAN_GRAVITY", "GENERAL_RELATIVITY", RelationType.PRECEDES, confidence=0.99),

    # Quantum entanglement
    Relation("QUANTUM_ENTANGLEMENT", "QUANTUM_STATE", RelationType.COMPOSED_OF, confidence=0.95),
    Relation("QUANTUM_ENTANGLEMENT", "NON_LOCALITY", RelationType.HAS_COMPONENT, confidence=0.93),
    Relation("QUANTUM_ENTANGLEMENT", "BELL_INEQUALITY", RelationType.REQUIRES, confidence=0.90),

    # Neural network
    Relation("ATTENTION_MECHANISM", "QUERY", RelationType.HAS_COMPONENT, confidence=0.98),
    Relation("ATTENTION_MECHANISM", "KEY", RelationType.HAS_COMPONENT, confidence=0.98),
    Relation("ATTENTION_MECHANISM", "VALUE", RelationType.HAS_COMPONENT, confidence=0.98),
    Relation("ATTENTION_MECHANISM", "SOFTMAX", RelationType.HAS_COMPONENT, confidence=0.95),
    Relation("SPARSE_AUTOENCODER", "ENCODER", RelationType.HAS_COMPONENT, confidence=0.99),
    Relation("SPARSE_AUTOENCODER", "DECODER", RelationType.HAS_COMPONENT, confidence=0.99),
    Relation("SPARSE_AUTOENCODER", "SPARSITY_CONSTRAINT", RelationType.HAS_COMPONENT, confidence=0.97),
    Relation("SPARSE_AUTOENCODER", "RELU", RelationType.HAS_COMPONENT, confidence=0.90),
]


def build_core_graph() -> RelationGraph:
    """Build the core relation graph with all bootstrap symbols and relations."""
    graph = RelationGraph()

    # Add all symbols from core relations
    for rel in CORE_RELATIONS:
        graph.add_symbol(rel.source)
        graph.add_symbol(rel.target)
        graph.add_relation(rel)

    return graph
