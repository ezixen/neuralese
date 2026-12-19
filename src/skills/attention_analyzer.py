"""Attention Analyzer Skill — ULL Enhanced.

Analyzes attention patterns (from-to connections) in neuralese and maps them
to ULL relation types. Simpler models can use this to understand information
routing in terms of logical relations (causal, compositional, analogical).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from pathlib import Path
import sys
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.ull.relations import Relation, RelationType, RelationGraph


@dataclass
class AttentionPattern:
    """A detected attention pattern with ULL relation interpretation."""
    pattern_type: str  # ULL relation type name
    relation_type: RelationType
    from_pos: int
    to_pos: int
    weight: float
    from_token: str
    to_token: str
    head_idx: int
    layer_idx: int
    confidence: float
    ull_relation: Optional[Relation] = None  # Full ULL relation if symbols known


class AttentionAnalyzer:
    """Analyzes attention weights to identify ULL relation patterns."""

    def __init__(self, relation_graph: Optional[RelationGraph] = None):
        self.patterns: list[AttentionPattern] = []
        self.relation_graph = relation_graph or RelationGraph()

    def analyze(
        self,
        attention_weights: torch.Tensor,
        tokens: list[str],
        layer_idx: int,
        head_idx: int,
        threshold: float = 0.3,
        token_symbols: Optional[dict[int, str]] = None,  # position -> ULL symbol ID
    ) -> list[AttentionPattern]:
        """
        Args:
            attention_weights: Tensor of shape (seq_len, seq_len) for one head
            tokens: Token strings
            layer_idx: Which layer
            head_idx: Which head
            threshold: Minimum attention weight to consider a connection
            token_symbols: Optional mapping of token position -> ULL symbol ID

        Returns:
            List of detected attention patterns with ULL relation types
        """
        patterns = []
        seq_len = attention_weights.shape[0]

        for from_pos in range(seq_len):
            for to_pos in range(seq_len):
                weight = attention_weights[from_pos, to_pos].item()
                if weight > threshold:
                    pattern_type = self._classify_pattern(
                        from_pos, to_pos, weight, tokens, token_symbols
                    )
                    relation_type = self._pattern_to_relation_type(pattern_type)

                    # Build ULL relation if we have symbol mappings
                    ull_relation = None
                    if token_symbols and from_pos in token_symbols and to_pos in token_symbols:
                        ull_relation = Relation(
                            source=token_symbols[from_pos],
                            target=token_symbols[to_pos],
                            relation_type=relation_type,
                            confidence=min(weight, 1.0),
                            evidence=f"Attention weight {weight:.3f} from '{tokens[from_pos]}' to '{tokens[to_pos]}'",
                            provenance="attention_analysis",
                        )

                    patterns.append(
                        AttentionPattern(
                            pattern_type=pattern_type,
                            relation_type=relation_type,
                            from_pos=from_pos,
                            to_pos=to_pos,
                            weight=weight,
                            from_token=tokens[from_pos] if from_pos < len(tokens) else "?",
                            to_token=tokens[to_pos] if to_pos < len(tokens) else "?",
                            head_idx=head_idx,
                            layer_idx=layer_idx,
                            confidence=min(weight, 1.0),
                            ull_relation=ull_relation,
                        )
                    )

        self.patterns.extend(patterns)
        return patterns

    def _classify_pattern(
        self, from_pos: int, to_pos: int, weight: float, tokens: list[str],
        token_symbols: Optional[dict[int, str]] = None
    ) -> str:
        """Classify an attention connection into a ULL pattern type."""
        from_tok = tokens[from_pos] if from_pos < len(tokens) else ""
        to_tok = tokens[to_pos] if to_pos < len(tokens) else ""

        # If we have symbol mappings, use them for classification
        if token_symbols and from_pos in token_symbols and to_pos in token_symbols:
            from_sym = token_symbols[from_pos]
            to_sym = token_symbols[to_pos]
            # Check relation graph for known relations
            relations = self.relation_graph.get_outgoing(from_sym)
            for rel in relations:
                if rel.target == to_sym:
                    return rel.relation_type.value

        # Fallback to heuristic classification
        # Induction: current token attends to previous occurrence of same token
        if from_tok == to_tok and from_pos != to_pos:
            return "induction"

        # Previous token: attending to immediately preceding token
        if to_pos == from_pos - 1:
            return "previous_token"

        # Copying: attending to same or similar token
        if from_tok.lower() == to_tok.lower():
            return "copying"

        # Subject-verb: noun attending to verb or vice versa
        # (simplified heuristic)
        if from_pos < to_pos and weight > 0.5:
            return "forward_dependency"

        # Default: general association
        return "association"

    def _pattern_to_relation_type(self, pattern_type: str) -> RelationType:
        """Map pattern type to ULL relation type."""
        # First, try to interpret the pattern type as a RelationType value directly
        try:
            return RelationType(pattern_type)
        except ValueError:
            pass
        # Fallback to heuristic mapping
        mapping = {
            "induction": RelationType.ANALOGOUS_TO,
            "previous_token": RelationType.COMPOSED_OF,
            "copying": RelationType.ISOMORPHIC_TO,
            "forward_dependency": RelationType.CAUSES,
            "association": RelationType.ANALOGOUS_TO,
        }
        return mapping.get(pattern_type, RelationType.UNKNOWN)

    def get_head_summary(self, layer_idx: int, head_idx: int) -> str:
        """Summarize what a specific attention head is doing in ULL terms."""
        head_patterns = [
            p for p in self.patterns
            if p.layer_idx == layer_idx and p.head_idx == head_idx
        ]
        if not head_patterns:
            return f"Layer {layer_idx}, Head {head_idx}: no significant patterns."

        # Count pattern types
        type_counts: dict[str, int] = {}
        for p in head_patterns:
            type_counts[p.pattern_type] = type_counts.get(p.pattern_type, 0) + 1

        top_type = max(type_counts, key=lambda k: type_counts[k])
        return (
            f"Layer {layer_idx}, Head {head_idx}: primarily {top_type} "
            f"({type_counts[top_type]} connections, {len(head_patterns)} total)"
        )

    def get_layer_summary(self, layer_idx: int) -> str:
        """Summarize all heads in a layer."""
        layer_patterns = [p for p in self.patterns if p.layer_idx == layer_idx]
        if not layer_patterns:
            return f"Layer {layer_idx}: no significant patterns."

        head_set = set(p.head_idx for p in layer_patterns)
        lines = [f"Layer {layer_idx}: {len(head_set)} active heads"]
        for head_idx in sorted(head_set):
            lines.append(f"  {self.get_head_summary(layer_idx, head_idx)}")
        return "\n".join(lines)

    def get_pattern_summary(self, patterns: list[AttentionPattern], tokens: Optional[list[str]] = None) -> str:
        """Produce a human-readable summary of attention patterns with ULL relations."""
        if not patterns:
            return "No attention patterns detected."
        lines = ["Detected attention patterns (ULL relations):"]
        for p in patterns[:15]:
            from_tok = p.from_token.encode("ascii", errors="replace").decode("ascii")
            to_tok = p.to_token.encode("ascii", errors="replace").decode("ascii")
            ull_str = ""
            if p.ull_relation:
                ull_str = f"  -> ULL: {p.ull_relation.source} --[{p.ull_relation.relation_type.value}]--> {p.ull_relation.target}"
            lines.append(
                f"  {from_tok} -> {to_tok} ({p.pattern_type}, weight={p.weight:.3f}, "
                f"head={p.head_idx}, layer={p.layer_idx}){ull_str}"
            )
        return "\n".join(lines)