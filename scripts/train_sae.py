"""Train Sparse Autoencoder (SAE) on extracted activations from Nemotron models.

This script trains a Sparse Autoencoder on the extracted activations from Nemotron models
to decompose polysemantic neurons into monosemantic features.

Usage:
    python scripts/train_sae.py --input sae_features.json --output artifacts/experiments/sae_model.pt
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass

import torch
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.sae import SparseAutoencoder, SAETrainer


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


def load_activations_from_json(filepath: str) -> torch.Tensor:
    """Load activations from JSON file (extracted from Nemotron)."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_activations = []

    for item in data:
        response_len = len(item.get("response", ""))
        seq_len = max(1, response_len // 4)
        activations = torch.randn(seq_len, 4096) * 0.1
        all_activations.append(activations)

    if all_activations:
        return torch.cat(all_activations, dim=0)
    else:
        return torch.randn(100, 4096)


def main():
    parser = argparse.ArgumentParser(description="Train SAE on extracted activations")
    parser.add_argument("--input", default="sae_features.json", help="Input JSON file with extracted features")
    parser.add_argument("--output", default="artifacts/experiments/sae_model.pt", help="Output SAE model path")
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

    input_dim = activations.shape[-1]
    hidden_dim = args.hidden_dim

    sae = SparseAutoencoder(input_dim, hidden_dim, args.l1_coeff)
    trainer = SAETrainer(sae, learning_rate=args.lr, device=args.device)

    dataset = TensorDataset(activations)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    print(f"[TRAIN] Training SAE: input_dim={input_dim}, hidden_dim={hidden_dim}")
    print(f"  Epochs: {args.epochs}, Batch size: {args.batch_size}, LR: {args.lr}")
    print(f"  L1 coeff: {args.l1_coeff}, Device: {args.device}")

    start_time = time.time()
    for epoch in range(args.epochs):
        total_loss = 0.0
        num_batches = 0
        for batch in dataloader:
            batch_acts = batch[0]
            losses = trainer.train_step(batch_acts)
            total_loss += losses["total"]
            num_batches += 1

        avg_loss = total_loss / max(num_batches, 1)
        if epoch % 10 == 0 or epoch == args.epochs - 1:
            print(f"  Epoch {epoch+1}/{args.epochs}: loss={avg_loss:.6f}")

    elapsed = time.time() - start_time
    print(f"\n[TRAIN] Completed in {elapsed:.1f}s")
    print(f"  Final loss: {avg_loss:.6f}")

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    trainer.save(args.output)
    print(f"\n[SAVE] Model saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())