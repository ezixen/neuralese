"""Map trained SAE features to ULL symbols with metadata.

This script loads a trained SAE model and maps its features to ULL symbols
with metadata, creating a feature-to-symbol mapping for ULL translation.

Usage:
    python scripts/map_features.py --sae-model sae_model.pt --output feature_mapping.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field

import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ull.symbol import Symbol, SymbolVersion, SymbolCategory
from src.sae import SparseAutoencoder


@dataclass
class FeatureMapping:
    """Mapping from SAE feature to ULL symbol."""
    feature_index: int
    symbol_id: str
    symbol_name: str
    confidence: float
    activation_strength: float
    metadata: dict = field(default_factory=dict)


class FeatureMapper:
    """Maps SAE features to ULL symbols."""

    def __init__(self, sae: SparseAutoencoder, symbols: dict[str, Symbol], metadata: dict[str, dict]):
        self.sae = sae
        self.symbols = symbols
        self.metadata = metadata
        self.mappings: list[FeatureMapping] = []

    def analyze_feature(self, feature_idx: int, activations: torch.Tensor) -> FeatureMapping:
        """Analyze a single SAE feature and map to best ULL symbol."""
        # Get feature directions: shape (hidden_dim, input_dim)
        decoder_weight = self.sae.get_feature_directions()
        device = self.sae.encoder.weight.device

        if feature_idx >= self.sae.hidden_dim:
            return FeatureMapping(
                feature_index=feature_idx,
                symbol_id="OUT_OF_BOUNDS",
                symbol_name="Out of Bounds",
                confidence=0.0,
                activation_strength=0.0,
                metadata={"error": f"feature_idx {feature_idx} >= hidden_dim {self.sae.hidden_dim}"}
            )

        # Get feature direction (row of decoder directions matrix)
        feature_direction = decoder_weight[feature_idx].to(device)  # Shape: (input_dim,)

        # Compute activation statistics with ReLU and device alignment
        activations = activations.to(device)
        feature_activations = torch.relu(self.sae.encoder(activations.T))[feature_idx]
        mean_activation = feature_activations.mean().item()
        max_activation = feature_activations.max().item()
        sparsity = (feature_activations.abs() < 0.01).float().mean().item()
        
        # Find best matching symbol based on activation patterns
        # This is a simplified heuristic - in practice, you'd use more sophisticated matching
        best_symbol = None
        best_score = 0.0
        
        for symbol_id, symbol in self.symbols.items():
            # Simple heuristic: match based on symbol category and activation strength
            score = self._compute_symbol_match(symbol, feature_direction)
            if score > best_score:
                best_score = score
                best_symbol = symbol
        
        if best_symbol:
            return FeatureMapping(
                feature_index=feature_idx,
                symbol_id=best_symbol.id,
                symbol_name=best_symbol.name,
                confidence=best_score,
                activation_strength=mean_activation,
                metadata={
                    "max_activation": max_activation,
                    "sparsity": sparsity,
                    "symbol_category": best_symbol.category.value,
                }
            )
        else:
            return FeatureMapping(
                feature_index=feature_idx,
                symbol_id="UNKNOWN",
                symbol_name="Unknown",
                confidence=0.0,
                activation_strength=mean_activation,
                metadata={
                    "max_activation": max_activation,
                    "sparsity": sparsity,
                }
            )

    def _compute_symbol_match(self, symbol: 'Symbol', feature_direction: torch.Tensor) -> float:
        """Compute match score between feature direction and symbol."""
        # Simplified heuristic - in practice, use more sophisticated matching
        # For now, return a score based on symbol category relevance
        category_scores = {
            SymbolCategory.PHYSICS: 0.8,
            SymbolCategory.MATHEMATICS: 0.7,
            SymbolCategory.COMPUTER_SCIENCE: 0.6,
            SymbolCategory.CHEMISTRY: 0.5,
            SymbolCategory.BIOLOGY: 0.4,
            SymbolCategory.LOGIC: 0.6,
            SymbolCategory.LINGUISTICS: 0.3,
            SymbolCategory.PHILOSOPHY: 0.3,
            SymbolCategory.ENGINEERING: 0.5,
            SymbolCategory.INTERDISCIPLINARY: 0.4,
            SymbolCategory.SPECULATIVE: 0.2,
            SymbolCategory.UNKNOWN: 0.1,
        }
        return category_scores.get(symbol.category, 0.1)

    def map_all_features(self, activations: torch.Tensor) -> list:
        """Map all SAE features to ULL symbols."""
        self.mappings = []
        hidden_dim = self.sae.hidden_dim
        
        for i in range(hidden_dim):
            mapping = self.analyze_feature(i, activations)
            self.mappings.append(mapping)
            
            if i % 1000 == 0:
                print(f"  Mapped {i}/{hidden_dim} features...")
        
        return self.mappings

    def save_mapping(self, filepath: str) -> None:
        """Save feature mappings to JSON file."""
        data = []
        for m in self.mappings:
            data.append({
                "feature_index": m.feature_index,
                "symbol_id": m.symbol_id,
                "symbol_name": m.symbol_name,
                "confidence": m.confidence,
                "activation_strength": m.activation_strength,
                "metadata": m.metadata,
            })
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def load_sae_model(model_path: str, device: str = "cpu") -> tuple:
    """Load trained SAE model."""
    checkpoint = torch.load(model_path, map_location=device, weights_only=True)
    # Support both flat and nested "config" checkpoint schemas
    if "config" in checkpoint:
        config = checkpoint["config"]
        input_dim = config["input_dim"]
        hidden_dim = config["hidden_dim"]
        l1_coeff = config["l1_coeff"]
    else:
        input_dim = checkpoint["input_dim"]
        hidden_dim = checkpoint["hidden_dim"]
        l1_coeff = checkpoint["l1_coeff"]
        config = checkpoint

    sae = SparseAutoencoder(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        l1_coeff=l1_coeff,
    )
    sae.load_state_dict(checkpoint["state_dict"])
    sae.to(device)
    sae.eval()

    return sae, config


def load_symbols_and_metadata() -> tuple:
    """Load ULL symbols and metadata from data/ull_vocabulary.jsonl."""
    import json
    from src.ull.symbol import Symbol, SymbolCategory

    symbols = {}
    vocab_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "ull_vocabulary.jsonl")
    with open(vocab_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            entry = json.loads(line)
            symbol = Symbol(
                id=entry["id"],
                name=entry["name"],
                version=SymbolVersion.parse(entry["version"]),
                category=SymbolCategory(entry["category"]),
                description=entry["description"],
                composition=entry.get("composition", []),
                aliases=entry.get("aliases", []),
                confidence=entry.get("confidence", 1.0),
                provenance=entry.get("provenance", ""),
                tags=entry.get("tags", []),
                tree_path=entry.get("tree_path", ""),
                depth=entry.get("depth", 0),
            )
            symbols[symbol.id] = symbol

    metadata = {}
    for sid in symbols:
        metadata[sid] = {"description": symbols[sid].description}

    return symbols, metadata


def main():
    parser = argparse.ArgumentParser(description="Map SAE features to ULL symbols")
    parser.add_argument("--sae-model", default="artifacts/experiments/sae_model.pt", help="Trained SAE model path")
    parser.add_argument("--output", default="artifacts/experiments/feature_mapping.json", help="Output mapping file")
    parser.add_argument("--device", default="cpu", help="Device to use (cpu/cuda)")
    args = parser.parse_args()

    print(f"[MAP] Loading SAE model from {args.sae_model}...")
    sae, config = load_sae_model(args.sae_model, args.device)
    print(f"  Loaded SAE: input_dim={sae.input_dim}, hidden_dim={sae.hidden_dim}")

    print("[MAP] Loading ULL symbols and metadata...")
    symbols, metadata = load_symbols_and_metadata()
    print(f"  Loaded {len(symbols)} ULL symbols")

    print("[MAP] Creating dummy activations for feature analysis...")
    # Create dummy activations matching SAE input_dim
    # In practice, you'd use actual hidden states from the model
    activations = torch.randn(100, sae.input_dim)

    print(f"[MAP] Mapping {sae.hidden_dim} features to ULL symbols...")
    mapper = FeatureMapper(sae, symbols, metadata)
    mapper.map_all_features(activations)

    print(f"[MAP] Saving feature mappings to {args.output}...")
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    mapper.save_mapping(args.output)
    print(f"[OK] Feature mapping saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())