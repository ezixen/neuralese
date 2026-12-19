"""Tests for Relation, RelationType, RelationGraph."""

from __future__ import annotations


from src.ull.relations import Relation, RelationGraph, RelationType, build_core_graph


def test_relation_creation():
    r = Relation(
        source="A",
        target="B",
        relation_type=RelationType.CAUSES,
        confidence=0.8,
        evidence="test evidence",
    )
    assert r.source == "A"
    assert r.target == "B"
    assert r.relation_type == RelationType.CAUSES
    assert r.confidence == 0.8


def test_relation_reverse():
    r = Relation(
        source="A",
        target="B",
        relation_type=RelationType.CAUSES,
    )
    rev = r.reverse()
    assert rev.source == "B"
    assert rev.target == "A"
    assert rev.relation_type == RelationType.REQUIRES


def test_relation_to_dict_roundtrip():
    r = Relation(
        source="A",
        target="B",
        relation_type=RelationType.PART_OF,
        confidence=0.7,
        metadata={"key": "val"},
    )
    d = r.to_dict()
    assert d["source"] == "A"
    assert d["metadata"] == {"key": "val"}
    r2 = Relation.from_dict(d)
    assert r2.source == r.source
    assert r2.metadata == r.metadata


def test_relation_graph_add_and_get():
    g = RelationGraph()
    r = Relation(source="A", target="B", relation_type=RelationType.IS_A)
    g.add_relation(r)
    assert "A" in g.nodes
    assert "B" in g.nodes
    assert len(g.edges) == 1
    assert g.edges[0].source == "A"


def test_relation_graph_from_dict_no_duplicate_bidirectional():
    # from_dict should not re-expand bidirectional edges (BUG fix)
    g = RelationGraph()
    r = Relation(
        source="A",
        target="B",
        relation_type=RelationType.IS_A,
        bidirectional=True,
        auto_reverse=False,
    )
    g.add_relation(r)
    initial_count = len(g.edges)
    g2 = RelationGraph.from_dict(g.to_dict())
    # Should not have doubled edges
    assert len(g2.edges) == initial_count


def test_build_core_graph_nonempty():
    g = build_core_graph()
    assert len(g.nodes) > 0
    assert len(g.edges) > 0
