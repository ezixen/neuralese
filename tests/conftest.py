"""Shared pytest fixtures for ULL tests."""

from __future__ import annotations

import tempfile

import pytest

from src.ull.phylogenetic import build_core_phylogenetic_tree
from src.ull.relations import build_core_graph
from src.ull.symbol import CORE_SYMBOLS


@pytest.fixture
def tree():
    """Return a built PhylogeneticTree."""
    return build_core_phylogenetic_tree()


@pytest.fixture
def symbols():
    """Return CORE_SYMBOLS dict."""
    return CORE_SYMBOLS


@pytest.fixture
def graph():
    """Return a built RelationGraph."""
    return build_core_graph()


@pytest.fixture
def temp_db_path():
    """Return a temporary file path for loop_detector DB tests."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = f.name
    yield path
    import os

    try:
        os.remove(path)
    except OSError:
        pass
