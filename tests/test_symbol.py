"""Tests for Symbol and SymbolVersion."""

from __future__ import annotations

import pytest

from src.ull.symbol import (
    CORE_SYMBOLS,
    Symbol,
    SymbolCategory,
    SymbolVersion,
)


def test_symbol_version_parse_basic():
    v = SymbolVersion.parse("v1.2.3")
    assert v.major == 1
    assert v.minor == 2
    assert v.patch == 3
    assert v.label is None


def test_symbol_version_parse_prerelease():
    v = SymbolVersion.parse("v1.2.3-beta")
    assert v.label == "beta"


def test_symbol_version_parse_no_v_prefix():
    v = SymbolVersion.parse("2.0.0")
    assert v.major == 2


def test_symbol_version_str():
    assert str(SymbolVersion(1, 2, 3)) == "v1.2.3"
    assert str(SymbolVersion(1, 2, 3, "rc1")) == "v1.2.3-rc1"


def test_symbol_version_lt_prerelease_less_than_release():
    # Same numbers: pre-release < release
    pre = SymbolVersion(1, 0, 0, "alpha")
    rel = SymbolVersion(1, 0, 0)
    assert pre < rel
    assert not (rel < pre)


def test_symbol_version_eq():
    assert SymbolVersion(1, 2, 3) == SymbolVersion(1, 2, 3)
    assert SymbolVersion(1, 2, 3) != SymbolVersion(1, 2, 4)


def test_symbol_version_parse_invalid():
    with pytest.raises(ValueError):
        SymbolVersion.parse("v1.2.x")
    with pytest.raises(ValueError):
        SymbolVersion.parse("v1.2.3.4")


def test_symbol_creation():
    s = Symbol(
        id="TEST",
        name="Test Concept",
        version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS,
        description="A test symbol",
        confidence=0.9,
    )
    assert s.id == "TEST"
    assert s.name == "Test Concept"
    assert s.category == SymbolCategory.PHYSICS
    assert s.confidence == 0.9
    assert s.tree_path == ""
    assert s.depth == 0


def test_symbol_tree_path_and_depth():
    s = Symbol(
        id="T",
        name="T",
        version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS,
        description="t",
        tree_path="LOGIC/PHYSICS/GRAVITY",
        depth=3,
    )
    assert s.tree_path == "LOGIC/PHYSICS/GRAVITY"
    assert s.depth == 3


def test_symbol_to_dict_roundtrip():
    s = Symbol(
        id="R",
        name="Round",
        version=SymbolVersion(2, 1, 0),
        category=SymbolCategory.MATHEMATICS,
        description="d",
        composition=["A", "B"],
        aliases=["alias1"],
        confidence=0.5,
        provenance="prov",
        tags=["tag1"],
        tree_path="X/Y",
        depth=2,
    )
    d = s.to_dict()
    assert d["id"] == "R"
    assert d["tree_path"] == "X/Y"
    assert d["depth"] == 2
    s2 = Symbol.from_dict(d)
    assert s2.id == s.id
    assert s2.tree_path == s.tree_path
    assert s2.depth == s.depth


def test_core_symbols_nonempty():
    assert len(CORE_SYMBOLS) > 0
    assert "GRAVITY" in CORE_SYMBOLS
    assert "MASS" in CORE_SYMBOLS
