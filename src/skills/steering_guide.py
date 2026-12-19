"""Steering Guide Skill — ULL Enhanced.

Provides activation steering interventions guided by ULL symbols — adding or
subtracting ULL-aligned feature directions from neuralese to change model
behavior predictably toward logical, interpretable representations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from pathlib import Path
import sys
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.ull.symbol import Symbol


@dataclass
class SteeringIntervention:
    """A ULL-guided steering intervention applied to neuralese."""
    symbol: Symbol                    # ULL symbol to steer toward/away from
    direction: str                    # "add" (strengthen) or "subtract" (weaken)
    strength: float                   # Coefficient multiplier
    layer_idx: int                    # Which layer to intervene
    position: Optional[int] = None    # None = all positions
    description: str = ""             # Human-readable description
    target_confidence: float = 0.9    # Desired confidence after intervention


class SteeringGuide:
    """Guides ULL-aligned activation steering to modify neuralese behavior."""

    def __init__(
        self,
        symbol_directions: Optional[dict[str, torch.Tensor]] = None,
        # symbol_id -> feature direction vector (from SAE decoder)
    ):
        """
        Args:
            symbol_directions: Mapping of ULL symbol ID -> direction vector in activation space
        """
        self.symbol_directions = symbol_directions or {}
        self.interventions: list[SteeringIntervention] = []

    def set_symbol_direction(self, symbol_id: str, direction: torch.Tensor) -> None:
        """Set the activation direction vector for a ULL symbol."""
        self.symbol_directions[symbol_id] = direction

    def set_symbol_directions(self, directions: dict[str, torch.Tensor]) -> None:
        """Set multiple symbol directions at once."""
        self.symbol_directions.update(directions)

    def create_intervention(
        self,
        symbol: Symbol,
        direction: str,
        strength: float,
        layer_idx: int,
        position: Optional[int] = None,
        description: str = "",
        target_confidence: float = 0.9,
    ) -> SteeringIntervention:
        """Create a ULL-guided steering intervention."""
        if direction not in ("add", "subtract"):
            raise ValueError(f"direction must be 'add' or 'subtract', got {direction}")

        if symbol.id not in self.symbol_directions:
            raise ValueError(f"No direction vector set for symbol {symbol.id}. Call set_symbol_direction first.")

        intervention = SteeringIntervention(
            symbol=symbol,
            direction=direction,
            strength=strength,
            layer_idx=layer_idx,
            position=position,
            description=description,
            target_confidence=target_confidence,
        )
        self.interventions.append(intervention)
        return intervention

    def create_intervention_by_id(
        self,
        symbol_id: str,
        direction: str,
        strength: float,
        layer_idx: int,
        position: Optional[int] = None,
        description: str = "",
        target_confidence: float = 0.9,
    ) -> SteeringIntervention:
        """Create intervention using symbol ID (looks up symbol from registered symbols)."""
        # Look up symbol from symbol_directions keys or require Symbol object
        # For now, create a minimal Symbol from the ID if we have a direction
        if symbol_id not in self.symbol_directions:
            raise ValueError(
                f"No direction vector or symbol registered for {symbol_id}. "
                "Call set_symbol_direction first or use create_intervention with Symbol object."
            )
        from src.ull.symbol import Symbol, SymbolVersion, SymbolCategory
        symbol = Symbol(
            id=symbol_id,
            name=symbol_id,
            version=SymbolVersion(1, 0, 0),
            category=SymbolCategory.UNKNOWN,
            description=f"Symbol {symbol_id}",
        )
        return self.create_intervention(
            symbol=symbol,
            direction=direction,
            strength=strength,
            layer_idx=layer_idx,
            position=position,
            description=description,
            target_confidence=target_confidence,
        )

    def apply_to_activations(
        self,
        activations: torch.Tensor,
        intervention: SteeringIntervention,
    ) -> torch.Tensor:
        """
        Apply a ULL-guided steering intervention to activations.

        Args:
            activations: Tensor of shape (batch, seq_len, input_dim) or (seq_len, input_dim)
            intervention: The ULL-guided steering intervention to apply

        Returns:
            Modified activations with the ULL symbol direction added/subtracted
        """
        if intervention.symbol.id not in self.symbol_directions:
            raise ValueError(f"No direction vector for symbol {intervention.symbol.id}")

        symbol_dir = self.symbol_directions[intervention.symbol.id]  # (input_dim,)
        coeff = intervention.strength
        if intervention.direction == "subtract":
            coeff = -coeff

        modified = activations.clone()

        if intervention.position is not None:
            # Apply to specific position
            modified[..., intervention.position, :] += coeff * symbol_dir
        else:
            # Apply to all positions
            modified += coeff * symbol_dir

        return modified

    def apply_multiple(
        self,
        activations: torch.Tensor,
        interventions: Optional[list[SteeringIntervention]] = None,
    ) -> torch.Tensor:
        """Apply multiple interventions sequentially."""
        if interventions is None:
            interventions = self.interventions
        modified = activations.clone()
        for intervention in interventions:
            modified = self.apply_to_activations(modified, intervention)
        return modified

    def get_intervention_summary(self) -> str:
        """Produce a human-readable summary of all interventions."""
        if not self.interventions:
            return "No steering interventions defined."

        lines = ["ULL-Guided Steering Interventions:"]
        for i, iv in enumerate(self.interventions):
            pos_str = f"position {iv.position}" if iv.position is not None else "all positions"
            dir_str = "strengthen" if iv.direction == "add" else "weaken"
            lines.append(
                f"  {i+1}. Layer {iv.layer_idx}, {pos_str}: "
                f"{dir_str} {iv.symbol.id}@{iv.symbol.version} ({iv.symbol.name})"
                f" (strength={iv.strength:.3f}, target_conf={iv.target_confidence:.2f})"
                f" — {iv.description}"
            )
        return "\n".join(lines)

    def predict_effect(self, intervention: SteeringIntervention) -> str:
        """Predict the effect of an intervention in ULL terms."""
        dir_word = "increase" if intervention.direction == "add" else "decrease"
        return (
            f"Predicted effect: {dir_word} {intervention.symbol.name} "
            f"({intervention.symbol.id}) at layer {intervention.layer_idx}, "
            f"targeting confidence {intervention.target_confidence:.2f}. "
            f"This should {dir_word.lower()} the model's use of "
            f"{intervention.symbol.name.lower()} in its reasoning."
        )

    def clear(self) -> None:
        """Clear all interventions."""
        self.interventions.clear()


def create_steering_guide_from_sae(
    sae_decoder_weights: torch.Tensor,  # (hidden_dim, input_dim)
    feature_to_symbol: dict[int, str],  # SAE feature_id -> ULL symbol ID
    symbols: dict[str, Symbol],
) -> SteeringGuide:
    """
    Create a SteeringGuide from a trained SAE and feature-to-symbol mappings.

    The SAE decoder weights give the direction vector for each feature.
    We map features to ULL symbols and aggregate directions for each symbol.
    """
    guide = SteeringGuide()

    # Aggregate feature directions for each symbol
    symbol_features: dict[str, list[int]] = {}
    for feat_id, sym_id in feature_to_symbol.items():
        symbol_features.setdefault(sym_id, []).append(feat_id)

    for sym_id, feat_ids in symbol_features.items():
        if sym_id in symbols:
            # Average the decoder directions for all features mapping to this symbol
            directions = sae_decoder_weights[feat_ids]  # (n_features, input_dim)
            avg_direction = directions.mean(dim=0)  # (input_dim,)
            guide.set_symbol_direction(sym_id, avg_direction)

    return guide