"""Unified Logic Layer (ULL) — Core package.

The ULL provides a shared, human-understandable semantic layer above raw neuralese.
It assigns symbols (kanji-like) to vector groups, attaches metadata, and defines relations.
"""

from .symbol import Symbol, SymbolVersion
from .metadata import Metadata, ScientificBasis
from .relations import Relation, RelationType, RelationGraph

__all__ = [
    "Symbol",
    "SymbolVersion",
    "Metadata",
    "ScientificBasis",
    "Relation",
    "RelationType",
    "RelationGraph",
]
