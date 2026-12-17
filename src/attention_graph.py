"""Attention graph extraction and visualization utilities.

Represents attention as a "from-to" graph between token positions,
which is a core component of neuralese structure.
"""

from __future__ import annotations

import torch
from typing import Optional


class AttentionGraph:
    """Represents attention weights as a graph between token positions."""

    def __init__(
        self,
        attention_weights: torch.Tensor,
        tokens: list[str],
        layer_idx: int,
        head_idx: Optional[int] = None,
    ):
        """
        Args:
            attention_weights: Tensor of shape (batch, heads, seq_len, seq_len)
            tokens: List of token strings
            layer_idx: Which layer this attention is from
            head_idx: Which head (None = average across heads)
        """
        self.attention_weights = attention_weights
        self.tokens = tokens
        self.layer_idx = layer_idx
        self.head_idx = head_idx
        self.seq_len = len(tokens)

    def get_attention_matrix(self, head_idx: Optional[int] = None) -> torch.Tensor:
        """Return attention matrix of shape (seq_len, seq_len).

        If head_idx is specified, returns that head's matrix.
        Otherwise averages across all heads.
        """
        attn = self.attention_weights
        # attn shape: (batch, heads, seq_len, seq_len)
        if attn.dim() == 4:
            attn = attn[0]  # remove batch -> (heads, seq_len, seq_len)
        if head_idx is not None:
            return attn[head_idx]
        return attn.mean(dim=0)  # average across heads

    def get_top_connections(
        self, head_idx: Optional[int] = None, top_k: int = 10
    ) -> list[tuple[int, int, float, str, str]]:
        """Return top-k attention connections as (from_pos, to_pos, weight, from_token, to_token)."""
        matrix = self.get_attention_matrix(head_idx)
        # Flatten and get top-k
        flat = matrix.flatten()
        top_values, top_indices = torch.topk(flat, min(top_k, flat.numel()))

        connections = []
        for val, idx in zip(top_values.tolist(), top_indices.tolist()):
            from_pos = idx // self.seq_len
            to_pos = idx % self.seq_len
            connections.append(
                (from_pos, to_pos, val, self.tokens[from_pos], self.tokens[to_pos])
            )
        return connections

    def to_dict(self, head_idx: Optional[int] = None) -> dict:
        """Export as a JSON-serializable dict."""
        return {
            "layer": self.layer_idx,
            "head": head_idx,
            "tokens": self.tokens,
            "seq_len": self.seq_len,
            "top_connections": self.get_top_connections(head_idx),
        }


def extract_attention_graphs(
    attention_weights: dict[str, torch.Tensor],
    tokens: list[str],
) -> dict[int, AttentionGraph]:
    """Convert raw attention weights dict into AttentionGraph objects per layer."""
    graphs = {}
    for key, weights in attention_weights.items():
        # key format: "layer_0", "layer_1", ...
        layer_idx = int(key.split("_")[1])
        graphs[layer_idx] = AttentionGraph(weights, tokens, layer_idx)
    return graphs
