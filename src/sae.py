"""Sparse Autoencoder (SAE) for decomposing neuralese into monosemantic features.

An SAE learns to reconstruct high-dimensional activations using a sparse set of
latent features, ideally one feature per interpretable concept. This breaks
superposition — where one neuron fires for many unrelated concepts — into
monosemantic features that humans can understand.

Usage:
    from src.sae import SparseAutoencoder, SAETrainer
    sae = SparseAutoencoder(input_dim=896, hidden_dim=4096)
    features, reconstruction = sae(activations)
"""

from __future__ import annotations

import torch
import torch.nn as nn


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
        # encoder weight: (hidden_dim, input_dim) -> decoder weight: (input_dim, hidden_dim)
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
        """Return the decoder weight columns — each is a feature direction in activation space.

        Returns:
            Tensor of shape (hidden_dim, input_dim) where each row is a feature direction.
        """
        return self.decoder.weight.data.T.contiguous()  # (hidden_dim, input_dim)


class SAETrainer:
    """Trains a Sparse Autoencoder on collected activations."""

    def __init__(
        self,
        sae: SparseAutoencoder,
        learning_rate: float = 1e-3,
        device: str = "cpu",
    ):
        self.sae = sae.to(device)
        self.device = device
        self.optimizer = torch.optim.Adam(self.sae.parameters(), lr=learning_rate)
        self.step = 0

    def train_step(self, activations: torch.Tensor) -> dict[str, float]:
        """Single training step on a batch of activations.

        Args:
            activations: Tensor of shape (batch, seq_len, input_dim) or (batch, input_dim)

        Returns:
            Dict of loss values
        """
        activations = activations.to(self.device)
        self.optimizer.zero_grad()

        features, reconstruction = self.sae(activations)
        losses = self.sae.loss(activations, features, reconstruction)

        losses["total"].backward()
        self.optimizer.step()
        self.step += 1

        return {k: v.item() for k, v in losses.items()}

    def encode(self, activations: torch.Tensor) -> torch.Tensor:
        """Encode activations into sparse features (no gradient)."""
        self.sae.eval()
        with torch.no_grad():
            features, _ = self.sae(activations.to(self.device))
        return features

    def save(self, path: str) -> None:
        """Save SAE checkpoint."""
        torch.save(
            {
                "state_dict": self.sae.state_dict(),
                "input_dim": self.sae.input_dim,
                "hidden_dim": self.sae.hidden_dim,
                "l1_coeff": self.sae.l1_coeff,
                "step": self.step,
            },
            path,
        )

    def load(self, path: str) -> None:
        """Load SAE checkpoint."""
        checkpoint = torch.load(path, map_location=self.device, weights_only=True)
        self.sae.load_state_dict(checkpoint["state_dict"])
        self.step = checkpoint.get("step", 0)
        # Support both flat and nested "config" checkpoint schemas
        config = checkpoint.get("config", checkpoint)
        # No-op: config values already on the SAE instance; kept for backward compat
        _ = config


def quick_sae_demo(input_dim: int = 896, hidden_dim: int = 4096, device: str = "cpu") -> None:
    """Quick demo: train SAE on random activations and inspect features."""
    import numpy as np

    print(f"[SAE] Input dim: {input_dim}, Hidden dim: {hidden_dim}, Device: {device}")
    sae = SparseAutoencoder(input_dim, hidden_dim)
    trainer = SAETrainer(sae, device=device)

    # Generate synthetic activations with a few "concepts"
    np.random.seed(42)
    n_samples = 1000
    activations = np.random.randn(n_samples, input_dim).astype(np.float32)

    # Inject concept directions
    concept_dir = np.random.randn(input_dim).astype(np.float32)
    concept_dir /= np.linalg.norm(concept_dir)
    for i in range(0, n_samples, 100):
        activations[i : i + 50] += 3.0 * concept_dir  # concept active every 100 samples

    activations_t = torch.from_numpy(activations)

    print("[SAE] Training...")
    for step in range(100):
        losses = trainer.train_step(activations_t)
        if step % 20 == 0:
            print(f"  Step {step}: total={losses['total']:.4f}, mse={losses['mse']:.4f}, l1={losses['l1']:.4f}")

    # Inspect top features
    print("\n[SAE] Top 5 feature directions (by decoder weight norm):")
    feature_dirs = sae.get_feature_directions()  # (hidden_dim, input_dim)
    norms = feature_dirs.norm(dim=1)
    top_indices = norms.topk(5).indices
    for idx in top_indices:
        print(f"  Feature {idx.item()}: weight norm = {norms[idx].item():.4f}")

    print("\n[SAE] Demo complete.")


if __name__ == "__main__":
    quick_sae_demo()
