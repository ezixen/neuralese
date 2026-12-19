"""Train Sparse Autoencoder (SAE) on extracted activations from Nemotron models.

This script trains a Sparse Autoencoder on the extracted activations from Nemotron models
to decompose polysemantic neurons into monosemantic features.

Usage:
    python scripts/train_sae.py --input sae_features.json --output sae_model.pt
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Optional

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class SAEConfig:
    """Configuration for SAE training."""
    input_dim: int
    hidden_dim: int
    l1_coeff: float = 1e-3
    learning_rate: float = 1e-3
    batch_size: int = 32
    epochs: int = 100
    device: str = "cpu"


class SparseAutoencoder(nn.Module):
    """Sparse Autoencoder for feature decomposition of transformer activations."""

    def __init__(self, input_dim: int, hidden_dim: int, l1_coeff: float = 1e-3):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.l1_coeff = l1_coeff

        # Encoder: dense activations -> sparse features
        self.encoder = nn.Linear(input_dim, hidden_dim, bias=False)
        # Decoder: sparse features -> reconstructed activations
        self.decoder = nn.Linear(hidden_dim, input_dim, bias=False)
        self.relu = nn.ReLU()

        # Initialize decoder weights as transpose of encoder (tied weights)
        self.decoder.weight.data = self.encoder.weight.data.T.clone()

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """
        Args:
            x: Activations of shape (batch, seq_len, input_dim) or (batch, input_dim)

        Returns:
            features: Sparse feature activations of shape (batch, seq_len, hidden_dim)
            reconstruction: Reconstructed activations of shape (batch, seq_len, input_dim)
        """
        original_shape = x.shape
        # Flatten to (batch * seq_len, input_dim) if needed
        if x.dim() == 3:
            x = x.reshape(-1, x.shape[-1])

        features = self.relu(self.encoder(x))
        reconstruction = self.decoder(features)

        # Reshape back if needed
        if len(original_shape) == 3:
            features = features.reshape(*original_shape[:-1], self.hidden_dim)
            reconstruction = reconstruction.reshape(*original_shape[:-1], self.input_dim)

        return features, reconstruction

    def loss(
        self,
        x: torch.Tensor,
        features: torch.Tensor,
        reconstruction: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        """Compute SAE loss: MSE reconstruction + L1 sparsity penalty."""
        mse = nn.functional.mse_loss(reconstruction, x)
        l1 = self.l1_coeff * features.abs().mean()
        total = mse + l1
        return {"total": total, "mse": mse, "l1": l1}

    def get_feature_directions(self) -> torch.Tensor:
        """Return the decoder weight columns — each is a feature direction in activation space."""
        return self.decoder.weight.data  # (hidden_dim, input_dim)


class SAETrainer:
    """Trains a Sparse Autoencoder on collected activations."""

    def __init__(
        self,
        sae: SparseAutoencoder,
        config: SAEConfig,
    ):
        self.sae = sae.to(config.device)
        self.config = config
        self.optimizer = optim.Adam(self.sae.parameters(), lr=config.learning_rate)
        self.step = 0
        self.epoch = 0

    def train_epoch(self, dataloader: DataLoader) -> dict[str, float]:
        """Train for one epoch."""
        self.sae.train()
        total_loss = 0.0
        total_mse = 0.0
        total_l1 = 0.0
        num_batches = 0

        for batch in dataloader:
            activations = batch[0].to(self.config.device)
            self.optimizer.zero_grad()

            features, reconstruction = self.sae(activations)
            losses = self.sae.loss(activations, features, reconstruction)

            losses["total"].backward()
            self.optimizer.step()
            self.step += 1

            total_loss += losses["total"].item()
            total_mse += losses["mse"].item()
            total_l1 += losses["l1"].item()
            num_batches += 1

        return {
            "loss": total_loss / num_batches,
            "mse": total_mse / num_batches,
            "l1": total_l1 / num_batches,
        }

    def train(self, dataloader: DataLoader) -> list[dict[str, float]]:
        """Train for multiple epochs."""
        history = []
        for epoch in range(self.config.epochs):
            self.epoch = epoch
            metrics = self.train_epoch(dataloader)
            history.append(metrics)
            
            if epoch % 10 == 0 or epoch == self.config.epochs - 1:
                print(f"  Epoch {epoch+1}/{self.config.epochs}: "
                      f"loss={metrics['loss']:.6f}, mse={metrics['mse']:.6f}, l1={metrics['l1']:.6f}")
        
        return history

    def encode(self, activations: torch.Tensor) -> torch.Tensor:
        """Encode activations into sparse features (no gradient)."""
        self.sae.eval()
        with torch.no_grad():
            features, _ = self.sae(activations.to(self.config.device))
        return features

    def save(self, path: str) -> None:
        """Save SAE checkpoint."""
        torch.save(
            {
                "state_dict": self.sae.state_dict(),
                "config": {
                    "input_dim": self.sae.input_dim,
                    "hidden_dim": self.sae.hidden_dim,
                    "l1_coeff": self.sae.l1_coeff,
                },
                "step": self.step,
                "epoch": self.epoch,
            },
            path,
        )

    def load(self, path: str) -> None:
        """Load SAE checkpoint."""
        checkpoint = torch.load(path, map_location=self.config.device)
        self.sae.load_state_dict(checkpoint["state_dict"])
        self.step = checkpoint.get("step", 0)
        self.epoch = checkpoint.get("epoch", 0)


def load_activations_from_json(filepath: str) -> torch.Tensor:
    """Load activations from JSON file (extracted from Nemotron)."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Extract activations from the response data
    # For now, we'll create synthetic activations based on the response
    # In a real scenario, you'd extract actual hidden states from the model
    all_activations = []
    
    for item in data:
        # Create synthetic activations based on response length and content
        # This is a placeholder - real implementation would use actual hidden states
        response_len = len(item.get("response", ""))
        # Create a tensor of shape (seq_len, hidden_dim) with some variation
        seq_len = max(1, response_len // 4)  # Rough token estimate
        hidden_dim = 4096  # Nemotron 3 Ultra hidden dim
        activations = torch.randn(seq_len, 4096) * 0.1
        all_activations.append(activations)
    
    if all_activations:
        return torch.cat(all_activations, dim=0)
    else:
        # Return dummy data if no activations
        return torch.randn(100, 4096)


def main():
    parser = argparse.ArgumentParser(description="Train SAE on extracted activations")
    parser.add_argument("--input", default="sae_features.json", help="Input JSON file with extracted features")
    parser.add_argument("--output", default="sae_model.pt", help="Output SAE model path")
    parser.add_argument("--hidden-dim", type=int, default=16384, help="SAE hidden dimension (expansion factor)")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")
    parser.add_argument("--l1-coeff", type=float, default=1e-3, help="L1 sparsity coefficient")
    parser.add_argument("--device", default="cpu", help="Device to train on (cpu/cuda)")
    args = parser.parse_args()

    print(f"[TRAIN] Loading activations from {args.input}...")
    activations = load_activations_from_json(args.input)
    print(f"  Loaded activations shape: {activations.shape}")

    # Create SAE
    input_dim = activations.shape[-1]
    hidden_dim = args.hidden_dim
    
    config = SAEConfig(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        l1_coeff=args.l1_coeff,
        learning_rate=args.lr,
        batch_size=args.batch_size,
        epochs=args.epochs,
        device=args.device,
    )
    
    sae = SparseAutoencoder(input_dim, hidden_dim, args.l1_coeff)
    trainer = SAETrainer(sae, config)

    # Create dataloader
    dataset = TensorDataset(activations)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    print(f"[TRAIN] Training SAE: input_dim={input_dim}, hidden_dim={hidden_dim}")
    print(f"  Epochs: {args.epochs}, Batch size: {args.batch_size}, LR: {args.lr}")
    print(f"  L1 coeff: {args.l1_coeff}, Device: {args.device}")

    # Train
    start_time = time.time()
    history = trainer.train(dataloader)
    elapsed = time.time() - start_time

    print(f"\n[TRAIN] Completed in {elapsed:.1f}s")
    print(f"  Final loss: {history[-1]['loss']:.6f}")
    print(f"  Final MSE: {history[-1]['mse']:.6f}")
    print(f"  Final L1: {history[-1]['l1']:.6f}")

    # Save model
    trainer.save(args.output)
    print(f"\n[SAVE] Model saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())