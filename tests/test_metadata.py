"""Tests for Metadata and related dataclasses."""

from __future__ import annotations

from src.ull.metadata import (
    EvidenceLevel,
    Metadata,
    ProvenanceType,
    ScientificBasis,
    VectorSignature,
)


def test_scientific_basis_roundtrip():
    sb = ScientificBasis(
        theory="General Relativity",
        formula="G = 8*pi*T",
        references=["ref1"],
        evidence_level=EvidenceLevel.ESTABLISHED,
        domain="physics",
    )
    d = sb.to_dict()
    assert d["theory"] == "General Relativity"
    sb2 = ScientificBasis.from_dict(d)
    assert sb2.theory == sb.theory
    assert sb2.formula == sb.formula


def test_vector_signature_roundtrip():
    vs = VectorSignature(
        mean_activation=0.5,
        std_activation=0.2,
        sparsity=0.3,
        top_dimensions=[0, 1, 2],
        layer_range=(0, 5),
        position_pattern="subject_position",
    )
    d = vs.to_dict()
    assert d["sparsity"] == 0.3
    vs2 = VectorSignature.from_dict(d)
    assert vs2.mean_activation == vs.mean_activation
    assert vs2.top_dimensions == vs.top_dimensions


def test_metadata_creation():
    meta = Metadata(
        symbol_id="GRAVITY",
        scientific_basis=ScientificBasis(theory="GR", formula="E=mc^2"),
        vector_signature=VectorSignature(
            mean_activation=1.0, std_activation=0.1, sparsity=0.1,
            top_dimensions=[0], layer_range=(0, 3), position_pattern="pos",
        ),
        provenance=ProvenanceType.HUMAN_ANNOTATED,
        provenance_details="physics corpus",
        dependencies=["MASS"],
    )
    assert meta.symbol_id == "GRAVITY"
    assert meta.dependencies == ["MASS"]
    assert meta.provenance == ProvenanceType.HUMAN_ANNOTATED


def test_metadata_to_dict_roundtrip():
    meta = Metadata(
        symbol_id="M",
        scientific_basis=ScientificBasis(theory="T"),
        vector_signature=VectorSignature(),
        dependencies=["A", "B"],
    )
    d = meta.to_dict()
    assert d["symbol_id"] == "M"
    assert d["dependencies"] == ["A", "B"]
    meta2 = Metadata.from_dict(d)
    assert meta2.symbol_id == meta.symbol_id
    assert meta2.dependencies == meta.dependencies
