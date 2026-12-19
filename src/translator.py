"""Neuralese → English Translator.

Takes active SAE features + attention graph from a target model and produces
a human-understandable English explanation of what the model is "thinking."

Can operate in two modes:
1. Rule-based/template mode (no LLM needed) — good for quick inspection
2. LLM-backed mode — uses a model (e.g., Nemotron itself) to generate explanations

Usage:
    from src.translator import NeuraleseTranslator
    translator = NeuraleseTranslator()
    explanation = translator.translate(features, attention_graph, tokens)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class FeatureActivation:
    """A single active SAE feature at a token position."""
    feature_id: int
    position: int
    strength: float
    label: Optional[str] = None  # Human-readable label, if known


@dataclass
class AttentionConnection:
    """A from-to attention connection."""
    from_pos: int
    to_pos: int
    weight: float
    from_token: str
    to_token: str


@dataclass
class TranslationContext:
    """Full context for translating neuralese at one position."""
    tokens: list[str]
    features: list[FeatureActivation] = field(default_factory=list)
    attention: list[AttentionConnection] = field(default_factory=list)
    layer_idx: int = 0
    predicted_next_token: Optional[str] = None


class NeuraleseTranslator:
    """Translates neuralese (activations + attention) into English explanations."""

    def __init__(self, use_llm: bool = False, llm_model: Optional[str] = None):
        self.use_llm = use_llm
        self.llm_model = llm_model
        self.feature_labels: dict[int, str] = {}  # feature_id -> human label

    def register_feature_label(self, feature_id: int, label: str) -> None:
        """Register a human-readable label for a SAE feature."""
        self.feature_labels[feature_id] = label

    def translate(self, context: TranslationContext) -> str:
        """Produce an English explanation of the neuralese at this position."""
        if self.use_llm and self.llm_model:
            return self._translate_with_llm(context)
        return self._translate_rule_based(context)

    def _safe_token(self, token: str) -> str:
        """Safely encode a token for printing (handles non-ASCII BPE tokens)."""
        return token.encode("ascii", errors="replace").decode("ascii")

    def _translate_rule_based(self, context: TranslationContext) -> str:
        """Rule-based translation using feature labels and attention patterns."""
        lines = []

        # Group features by position
        features_by_pos: dict[int, list] = {}
        for feat in context.features:
            features_by_pos.setdefault(feat.position, []).append(feat)

        # Position summary — use first position with features, or 0
        positions = sorted(features_by_pos.keys())
        if positions:
            pos = positions[0]
        else:
            pos = 0
        token = self._safe_token(context.tokens[pos]) if pos < len(context.tokens) else "?"
        lines.append(f"Position {pos}: token '{token}'")

        # Active features (grouped by position)
        if context.features:
            lines.append("  Active features:")
            for p in positions:
                feats = sorted(features_by_pos[p], key=lambda f: -f.strength)[:10]
                lines.append(f"    Position {p}:")
                for feat in feats:
                    label = self.feature_labels.get(feat.feature_id, f"feature_{feat.feature_id}")
                    lines.append(f"      - {label} (strength: {feat.strength:.3f})")
        else:
            lines.append("  Active features: (none significant)")

        # Attention connections
        if context.attention:
            lines.append("  Attention (from -> to):")
            for conn in sorted(context.attention, key=lambda c: -c.weight)[:5]:
                from_tok = self._safe_token(conn.from_token)
                to_tok = self._safe_token(conn.to_token)
                lines.append(
                    f"    - '{from_tok}' -> '{to_tok}' (weight: {conn.weight:.3f})"
                )

        # Predicted next token
        if context.predicted_next_token:
            lines.append(f"  Predicted next token: '{self._safe_token(context.predicted_next_token)}'")

        return "\n".join(lines)

    def _translate_with_llm(self, context: TranslationContext) -> str:
        """LLM-backed translation (placeholder — requires model API access).

        Falls back to rule-based translation with an explicit notice when
        LLM mode is requested but no model is configured or offline.
        """
        if self.use_llm and not self.llm_model:
            return (
                "[LLM translation requested but no model configured. "
                "Falling back to rule-based translation.]\n\n"
                + self._translate_rule_based(context)
            )
        # This would call the LLM model to generate an explanation
        # For now, fall back to rule-based
        return self._translate_rule_based(context)

    def translate_layer(
        self,
        layer_idx: int,
        tokens: list[str],
        features_by_position: dict[int, list[FeatureActivation]],
        attention_by_position: dict[int, list[AttentionConnection]],
    ) -> str:
        """Translate an entire layer's neuralese into English."""
        lines = [f"=== Layer {layer_idx} Neuralese Translation ===\n"]

        for pos in range(len(tokens)):
            feats = features_by_position.get(pos, [])
            attn = attention_by_position.get(pos, [])
            ctx = TranslationContext(
                tokens=tokens,
                features=feats,
                attention=attn,
                layer_idx=layer_idx,
            )
            lines.append(self.translate(ctx))
            lines.append("")

        return "\n".join(lines)


def quick_translate_demo() -> None:
    """Demo: translate a synthetic neuralese context."""
    tokens = ["The", "capital", "of", "France", "is"]

    # Simulate active features
    features = [
        FeatureActivation(feature_id=42, position=1, strength=0.87, label="capital_city"),
        FeatureActivation(feature_id=15, position=1, strength=0.62, label="geography"),
        FeatureActivation(feature_id=88, position=3, strength=0.91, label="country_europe"),
        FeatureActivation(feature_id=3, position=3, strength=0.74, label="proper_noun"),
    ]

    # Simulate attention connections
    attention = [
        AttentionConnection(from_pos=1, to_pos=3, weight=0.85, from_token="capital", to_token="France"),
        AttentionConnection(from_pos=2, to_pos=3, weight=0.62, from_token="of", to_token="France"),
        AttentionConnection(from_pos=0, to_pos=1, weight=0.41, from_token="The", to_token="capital"),
    ]

    translator = NeuraleseTranslator()
    translator.register_feature_label(42, "capital city concept")
    translator.register_feature_label(15, "geography domain")
    translator.register_feature_label(88, "European country")
    translator.register_feature_label(3, "proper noun")

    ctx = TranslationContext(
        tokens=tokens,
        features=features,
        attention=attention,
        layer_idx=12,
        predicted_next_token="Paris",
    )

    print(translator.translate(ctx))


if __name__ == "__main__":
    quick_translate_demo()
