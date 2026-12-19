"""Tests for skills: feature_detector, attention_analyzer, steering_guide."""

from __future__ import annotations

import torch

from src.skills.attention_analyzer import AttentionAnalyzer
from src.skills.feature_detector import FeatureDetector
from src.skills.steering_guide import SteeringGuide
from src.ull.symbol import Symbol, SymbolCategory, SymbolVersion


def test_feature_detector_detect():
    fd = FeatureDetector()
    features = torch.tensor([[0.9, 0.1, 0.8], [0.2, 0.9, 0.1]])
    tokens = ["a", "b"]
    fd.register_mapping(0, "SYM_A")
    fd.register_mapping(1, "SYM_B")
    sym = Symbol(
        id="SYM_A", name="A", version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS, description="a",
    )
    fd.register_symbol(sym)
    detected = fd.detect(features, tokens, threshold=0.5)
    assert len(detected) >= 1


def test_feature_detector_empty():
    fd = FeatureDetector()
    features = torch.tensor([[0.1, 0.2, 0.1]])
    tokens = ["a"]
    detected = fd.detect(features, tokens, threshold=0.5)
    assert detected == []


def test_attention_analyzer_pattern_to_relation_type():
    aa = AttentionAnalyzer()
    rt = aa._pattern_to_relation_type("is_a")
    assert rt is not None


def test_attention_analyzer_get_head_summary():
    aa = AttentionAnalyzer()
    # With no patterns, returns a summary string
    summary = aa.get_head_summary(0, 0)
    assert isinstance(summary, str)
    assert "no significant patterns" in summary


def test_steering_guide_create_intervention():
    sg = SteeringGuide()
    sym = Symbol(
        id="GRAVITY", name="Gravity", version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS, description="gravity",
    )
    sg.set_symbol_direction("GRAVITY", torch.randn(8))
    intervention = sg.create_intervention(
        symbol=sym,
        direction="add",
        strength=0.5,
        layer_idx=0,
    )
    assert intervention is not None
    assert intervention.symbol.id == "GRAVITY"
    assert intervention.strength == 0.5


def test_steering_guide_create_intervention_missing_direction():
    sg = SteeringGuide()
    sym = Symbol(
        id="NONEXISTENT", name="N", version=SymbolVersion(1, 0, 0),
        category=SymbolCategory.PHYSICS, description="n",
    )
    # No direction vector set -> raises ValueError
    try:
        sg.create_intervention(symbol=sym, direction="add", strength=0.5, layer_idx=0)
        assert False, "Expected ValueError"
    except ValueError:
        pass
