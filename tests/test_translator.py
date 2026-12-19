"""Tests for translator."""

from __future__ import annotations

from src.translator import (
    AttentionConnection,
    FeatureActivation,
    NeuraleseTranslator,
    TranslationContext,
)


def test_translator_rule_based():
    t = NeuraleseTranslator()
    context = TranslationContext(
        tokens=["hello", "world"],
        features=[FeatureActivation(feature_id=0, position=0, strength=0.9, label="greeting")],
        attention=[AttentionConnection(from_pos=0, to_pos=1, weight=0.8, from_token="hello", to_token="world")],
    )
    result = t.translate(context)
    assert isinstance(result, str)
    assert len(result) > 0


def test_translator_llm_disabled():
    t = NeuraleseTranslator(use_llm=False)
    context = TranslationContext(tokens=["x"], features=[], attention=[])
    result = t.translate(context)
    assert isinstance(result, str)
