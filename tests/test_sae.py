"""Tests for SparseAutoencoder (SAE)."""

from __future__ import annotations

import tempfile
from pathlib import Path

import torch

from src.sae import SAETrainer, SparseAutoencoder


def test_sae_creation():
    sae = SparseAutoencoder(input_dim=16, hidden_dim=32)
    assert sae.input_dim == 16
    assert sae.hidden_dim == 32


def test_sae_forward():
    sae = SparseAutoencoder(input_dim=8, hidden_dim=16)
    x = torch.randn(4, 8)
    z, x_hat = sae(x)
    assert z.shape == (4, 16)
    assert x_hat.shape == (4, 8)


def test_sae_get_feature_directions_shape():
    # Returns (hidden_dim, input_dim) per docstring
    sae = SparseAutoencoder(input_dim=8, hidden_dim=16)
    directions = sae.get_feature_directions()
    assert directions.shape == (16, 8)  # (hidden_dim, input_dim)


def test_sae_save_load_roundtrip():
    sae = SparseAutoencoder(input_dim=8, hidden_dim=16)
    trainer = SAETrainer(sae)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "sae.pt"
        trainer.save(str(path))
        sae2 = SparseAutoencoder(input_dim=8, hidden_dim=16)
        trainer2 = SAETrainer(sae2)
        trainer2.load(str(path))
        assert sae2.input_dim == 8
        assert sae2.hidden_dim == 16
        # Forward pass should match
        x = torch.randn(2, 8)
        _, out1 = sae(x)
        _, out2 = sae2(x)
        assert torch.allclose(out1, out2, atol=1e-5)
