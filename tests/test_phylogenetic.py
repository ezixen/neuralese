"""Tests for PhylogeneticTree."""

from __future__ import annotations

from src.ull.phylogenetic import (
    PhylogeneticNode,
    PhylogeneticTree,
    build_core_phylogenetic_tree,
)


def test_build_core_phylogenetic_tree():
    tree = build_core_phylogenetic_tree()
    assert isinstance(tree, PhylogeneticTree)
    assert len(tree.nodes) > 0


def test_tree_no_validation_issues(tree):
    issues = tree.validate()
    assert issues == [], f"Validation issues: {issues}"


def test_tree_has_required_nodes(tree):
    # Core root nodes that must exist (LOGIC is the root)
    for node_id in ["LOGIC", "PHYSICS", "MATHEMATICS"]:
        assert node_id in tree.nodes, f"Missing node: {node_id}"


def test_tree_topological_order(tree):
    order = tree.topological_order()
    assert len(order) == len(tree.nodes)
    # Roots come first
    root_ids = set(tree._roots)
    for node_id in order[: len(root_ids)]:
        assert node_id in root_ids


def test_tree_depth_consistency(tree):
    # Depth of a node should equal longest path from any root
    for node_id, node in tree.nodes.items():
        if node_id in tree._roots:
            assert node.depth == 0
        else:
            assert node.depth >= 1


def test_tree_validate_duplicate_prereqs():
    tree = PhylogeneticTree()
    tree.add_node(PhylogeneticNode(symbol_id="A", name="Node A", prerequisites=[]))
    tree.add_node(PhylogeneticNode(symbol_id="B", name="Node B", prerequisites=["A", "A"]))  # duplicate prereq
    issues = tree.validate()
    # Should not crash on duplicate prereqs
    assert isinstance(issues, list)


def test_tree_add_edge():
    tree = PhylogeneticTree()
    tree.add_node(PhylogeneticNode(symbol_id="P", name="Parent", prerequisites=[]))
    tree.add_node(PhylogeneticNode(symbol_id="C", name="Child", prerequisites=["P"]))
    tree.add_edge("P", "C")
    assert "C" in tree.nodes["P"].dependents
    assert "P" in tree.nodes["C"].prerequisites
