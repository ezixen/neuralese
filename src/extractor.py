"""Neuralese activation extractor for transformer language models.

Captures hidden states and attention weights from a target model
using PyTorch forward hooks. Works on CPU or CUDA.

Usage:
    from src.extractor import NeuraleseExtractor
    extractor = NeuraleseExtractor("nvidia/nemotron-3.5-super-49b", device="cuda")
    activations, inputs = extractor.extract("The capital of France is")
"""

from __future__ import annotations

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.modeling_utils import PreTrainedModel
from transformers.tokenization_utils_base import PreTrainedTokenizerBase
from typing import Optional, List


class NeuraleseExtractor:
    """Extracts hidden-layer activations (neuralese) from a transformer model."""

    # Hook patterns for different model architectures
    # Each pattern is (name_substring, module_type_check) — hook on modules whose name contains the substring
    HOOK_PATTERNS: List[str] = [
        "layers",           # Llama, Qwen, Gemma, Mistral: model.layers.X
        "h",                # GPT-2, GPT-NeoX: transformer.h.X
        "encoder.layer",    # BERT: encoder.layer.X
    ]

    def __init__(
        self,
        model_name: str,
        device: str = "cpu",
        torch_dtype: Optional[torch.dtype] = None,
        trust_remote_code: bool = False,
    ):
        self.model_name = model_name
        self.device = device
        self.torch_dtype = torch_dtype or (torch.float16 if device == "cuda" else torch.float32)
        self.trust_remote_code = trust_remote_code

        self.tokenizer: Optional[PreTrainedTokenizerBase] = None
        self.model: Optional[PreTrainedModel] = None
        self.activations: dict[str, torch.Tensor] = {}
        self.attention_weights: dict[str, torch.Tensor] = {}
        self._hooks: list = []

        self._load_model()
        self._register_hooks()

    def _load_model(self) -> None:
        print(f"[EXTRACTOR] Loading model: {self.model_name} on {self.device}")
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name, trust_remote_code=self.trust_remote_code
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=self.torch_dtype,
            device_map="auto" if self.device == "cuda" else None,
            trust_remote_code=self.trust_remote_code,
            attn_implementation="eager",  # ensures attention weights are returned
        )
        if self.device == "cpu":
            self.model = self.model.to(self.device)  # type: ignore[arg-type]
        self.model.eval()
        print("[EXTRACTOR] Model loaded successfully.")

    def _register_hooks(self) -> None:
        """Register forward hooks on transformer layers to capture activations."""
        assert self.model is not None

        hook_count = 0
        for name, module in self.model.named_modules():
            # Capture post-attention layernorm output (after attention + residual)
            # Support multiple architectures: Llama/Qwen/Gemma, GPT-2/GPT-NeoX, BERT/OPT
            if any(pattern in name for pattern in self.HOOK_PATTERNS) and "layernorm" in name.lower():
                hook = module.register_forward_hook(self._make_hook(name))
                self._hooks.append(hook)
                hook_count += 1

        if hook_count == 0:
            print(
                f"[EXTRACTOR] WARNING: No hooks matched for model {self.model_name}. "
                f"Tried patterns: {self.HOOK_PATTERNS}. "
                f"Consider adding a custom hook pattern for this architecture."
            )
        else:
            print(f"[EXTRACTOR] Registered {hook_count} hooks.")

    def _make_hook(self, name: str):
        def hook(module, input, output):
            # output may be a tuple; take the first element (hidden states)
            if isinstance(output, tuple):
                self.activations[name] = output[0].detach().cpu()
            else:
                self.activations[name] = output.detach().cpu()
        return hook

    def extract(self, text: str) -> tuple[dict[str, torch.Tensor], dict]:
        """Run the model on text and return activations + inputs.

        Returns:
            activations: dict mapping layer name -> activation tensor (cpu)
            inputs: tokenizer inputs dict
        """
        assert self.model is not None
        assert self.tokenizer is not None

        self.activations.clear()
        self.attention_weights.clear()
        inputs = self.tokenizer(text, return_tensors="pt").to(self.model.device)

        with torch.no_grad():
            outputs = self.model(**inputs, output_attentions=True)

        # Capture attention weights from model output
        if hasattr(outputs, "attentions") and outputs.attentions is not None:
            for i, attn in enumerate(outputs.attentions):
                self.attention_weights[f"layer_{i}"] = attn.detach().cpu()

        return self.activations, inputs

    def get_tokens(self, inputs: dict) -> list[str]:
        """Decode input IDs to token strings."""
        assert self.tokenizer is not None
        input_ids = inputs["input_ids"][0]
        return self.tokenizer.convert_ids_to_tokens(input_ids.tolist())  # type: ignore[return-value]

    def get_layer_names(self) -> list[str]:
        """Return sorted list of captured layer names."""
        return sorted(self.activations.keys())

    def close(self) -> None:
        """Remove all forward hooks."""
        for hook in self._hooks:
            hook.remove()
        self._hooks.clear()


def quick_extract(model_name: str, text: str, device: str = "cpu") -> None:
    """Convenience function: extract and print activation summary."""
    extractor = NeuraleseExtractor(model_name, device=device)
    activations, inputs = extractor.extract(text)
    tokens = extractor.get_tokens(inputs)

    # Safely print tokens (handle non-ASCII byte-level BPE tokens)
    safe_tokens = [t.encode("ascii", errors="replace").decode("ascii") for t in tokens]
    print(f"\nText: {text}")
    print(f"Tokens ({len(tokens)}): {safe_tokens}")
    print(f"Layers captured: {len(activations)}")
    for name in extractor.get_layer_names()[:5]:
        print(f"  {name}: {activations[name].shape}")
    if len(activations) > 5:
        print(f"  ... and {len(activations) - 5} more layers")

    extractor.close()


if __name__ == "__main__":
    import sys

    model_name = sys.argv[1] if len(sys.argv) > 1 else "nvidia/nemotron-3.5-super-49b"
    text = sys.argv[2] if len(sys.argv) > 2 else "The capital of France is"
    device = sys.argv[3] if len(sys.argv) > 3 else "cpu"

    print(f"[EXTRACTOR] Reference implementation for {model_name}")
    print("[EXTRACTOR] Run on free GPU (Colab/Kaggle) or via OpenRouter API — not local CPU.")
    quick_extract(model_name, text, device)
