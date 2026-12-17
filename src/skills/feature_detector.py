"""Feature Detector Skill — ULL Enhanced.

Identifies which ULL symbols are active at each token position by mapping
SAE features to ULL symbols. Simpler models can use this to understand
what concepts are active in neuralese without needing full interpretability.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import torch
import sys
import json

sys.path.insert(0, r"D:\dev\neuralese")

from src.ull.symbol import Symbol, SymbolCategory
from src.ull.metadata import Metadata


@dataclass
class DetectedSymbol:
    """A detected ULL symbol with its metadata and confidence."""
    symbol: Symbol
    position: int
    strength: float
    confidence: float  # 0-1, combined mapping + activation confidence
    metadata: Optional[Metadata] = None


class FeatureDetector:
    """Detects active ULL symbols in neuralese activations via SAE feature mapping."""

    def __init__(
        self,
        feature_to_symbol: Optional[dict[int, str]] = None,
        symbols: Optional[dict[str, Symbol]] = None,
        metadata: Optional[dict[str, Metadata]] = None,
    ):
        """
        Args:
            feature_to_symbol: Mapping of SAE feature_id -> ULL symbol ID
            symbols: Dictionary of ULL symbols by ID
            metadata: Dictionary of ULL metadata by symbol ID
        """
        self.feature_to_symbol = feature_to_symbol or {}
        self.symbols = symbols or {}
        self.metadata = metadata or {}

    def detect(
        self,
        features: torch.Tensor,
        tokens: list[str],
        threshold: float = 0.1,
    ) -> list[DetectedSymbol]:
        """
        Args:
            features: SAE feature activations of shape (seq_len, hidden_dim)
            tokens: Token strings for each position
            threshold: Minimum activation strength to consider a feature active

        Returns:
            List of DetectedSymbol objects for active symbols above threshold
        """
        detected = []
        seq_len, hidden_dim = features.shape

        for pos in range(seq_len):
            for feat_id in range(hidden_dim):
                strength = features[pos, feat_id].item()
                if strength > threshold:
                    symbol_id = self.feature_to_symbol.get(feat_id)
                    if symbol_id and symbol_id in self.symbols:
                        symbol = self.symbols[symbol_id]
                        meta = self.metadata.get(symbol_id)
                        # Confidence = mapping confidence * activation strength (sigmoid-scaled)
                        activation_confidence = min(strength / 2.0, 1.0)
                        combined_confidence = symbol.confidence * activation_confidence
                        detected.append(
                            DetectedSymbol(
                                symbol=symbol,
                                position=pos,
                                strength=strength,
                                confidence=combined_confidence,
                                metadata=meta,
                            )
                        )

        # Sort by strength descending
        detected.sort(key=lambda d: -d.strength)
        return detected

    def register_mapping(self, feature_id: int, symbol_id: str) -> None:
        """Register a SAE feature to ULL symbol mapping."""
        self.feature_to_symbol[feature_id] = symbol_id

    def register_symbol(self, symbol: Symbol, metadata: Optional[Metadata] = None) -> None:
        """Register a ULL symbol and its metadata."""
        self.symbols[symbol.id] = symbol
        if metadata:
            self.metadata[symbol.id] = metadata

    def get_summary(
        self,
        detected: list[DetectedSymbol],
        tokens: Optional[list[str]] = None,
    ) -> str:
        """Produce a human-readable summary of detected ULL symbols."""
        if not detected:
            return "No significant ULL symbols detected."

        lines = ["Detected ULL symbols:"]
        for d in detected[:15]:  # Top 15
            if tokens and d.position < len(tokens):
                tok = tokens[d.position].encode("ascii", errors="replace").decode("ascii")
            else:
                tok = "?"
            meta_str = ""
            if d.metadata and d.metadata.scientific_basis.formula:
                meta_str = f" [{d.metadata.scientific_basis.formula}]"
            lines.append(
                f"  Position {d.position} ('{tok}'): {d.symbol.id}@{d.symbol.version}"
                f" ({d.symbol.name}){meta_str}"
                f" (strength={d.strength:.3f}, confidence={d.confidence:.2f})"
            )
        return "\n".join(lines)


def create_detector_from_ull_vocabulary(
    vocabulary_path: str = "data/ull_vocabulary.jsonl",
) -> FeatureDetector:
    """Create a FeatureDetector from the ULL vocabulary file."""
    detector = FeatureDetector()
    with open(vocabulary_path, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line.strip())
            symbol = Symbol.from_dict(data)
            detector.register_symbol(symbol)
    return detector