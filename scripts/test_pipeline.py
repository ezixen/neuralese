"""ULL Neuralese Translation Pipeline Test.

Tests the full ULL pipeline: Feature Detection → Attention Analysis → Translation → Steering
All using the Unified Logic Layer framework. No model loading required — uses synthetic data.

Run with: C:/.venv/Scripts/python.exe scripts/test_pipeline.py
"""

from __future__ import annotations

import sys
import torch

sys.path.insert(0, r"D:\dev\neuralese")

from src.ull.symbol import Symbol, SymbolVersion, SymbolCategory, CORE_SYMBOLS
from src.ull.metadata import Metadata, ScientificBasis, VectorSignature, EvidenceLevel, ProvenanceType
from src.ull.relations import Relation, RelationType, RelationGraph, build_core_graph
from src.skills.feature_detector import FeatureDetector, DetectedSymbol
from src.skills.attention_analyzer import AttentionAnalyzer, AttentionPattern
from src.skills.steering_guide import SteeringGuide, SteeringIntervention


def run_ull_pipeline() -> None:
    """Run the full ULL neuralese translation pipeline on synthetic data."""
    print("=" * 70)
    print("ULL NEURALESE TRANSLATION PIPELINE TEST")
    print("=" * 70)
    print()

    tokens = ["The", "capital", "of", "France", "is"]

    # ── Step 1: Simulate SAE features with ULL symbol mappings ──
    print("[1/5] Simulating SAE features with ULL symbol mappings...")
    n_features = 2048
    features = torch.zeros(len(tokens), n_features)

    # Inject ULL symbol activations at specific positions
    # Feature 42 -> GRAVITY, Feature 88 -> SPACETIME_CURVATURE, etc.
    concept_map = {
        1: [(42, 0.87, "GRAVITY"), (15, 0.62, "MASS")],
        3: [(88, 0.91, "SPACETIME_CURVATURE"), (3, 0.74, "METRIC_TENSOR")],
        4: [(99, 0.85, "FORCE")],
    }
    for pos, feats in concept_map.items():
        for fid, strength, sym_id in feats:
            features[pos, fid] = strength

    print(f"  Feature matrix shape: {features.shape}")
    print(f"  Active positions: {list(concept_map.keys())}")
    print()

    # ── Step 2: Feature Detection with ULL ──
    print("[2/5] Detecting active ULL symbols...")
    detector = FeatureDetector()

    # Register core ULL symbols
    for sym in CORE_SYMBOLS.values():
        detector.register_symbol(sym)

    # Register feature -> symbol mappings
    detector.register_mapping(42, "GRAVITY")
    detector.register_mapping(15, "MASS")
    detector.register_mapping(88, "SPACETIME_CURVATURE")
    detector.register_mapping(3, "METRIC_TENSOR")
    detector.register_mapping(99, "FORCE")

    detected = detector.detect(features, tokens, threshold=0.05)
    print(detector.get_summary(detected, tokens))
    print()

    # ── Step 3: Attention Analysis with ULL Relations ──
    print("[3/5] Analyzing attention patterns as ULL relations...")
    graph = build_core_graph()
    analyzer = AttentionAnalyzer(relation_graph=graph)

    # Simulate attention weights
    attn = torch.zeros(len(tokens), len(tokens))
    attn[1, 3] = 0.85  # capital -> France
    attn[2, 3] = 0.62  # of -> France
    attn[0, 1] = 0.41  # The -> capital
    attn[3, 4] = 0.78  # France -> is

    # Map token positions to ULL symbols for relation lookup
    token_symbols = {
        1: "GRAVITY",           # 'capital' -> gravity concept
        3: "SPACETIME_CURVATURE",  # 'France' -> spacetime concept
    }

    patterns = analyzer.analyze(attn, tokens, layer_idx=12, head_idx=0, threshold=0.2, token_symbols=token_symbols)
    print(analyzer.get_pattern_summary(patterns, tokens))
    print()

    # ── Step 4: ULL Translation ──
    print("[4/5] Translating neuralese to ULL symbols + human explanation...")
    print("=== Layer 12 ULL Translation ===")
    print()

    for pos in range(len(tokens)):
        pos_detected = [d for d in detected if d.position == pos]
        pos_patterns = [p for p in patterns if p.from_pos == pos or p.to_pos == pos]

        if not pos_detected and not pos_patterns:
            continue

        tok = tokens[pos].encode("ascii", errors="replace").decode("ascii")
        print(f"Position {pos}: token '{tok}'")

        if pos_detected:
            print("  Active ULL Symbols:")
            for d in sorted(pos_detected, key=lambda x: -x.strength):
                meta_str = ""
                if d.metadata and d.metadata.scientific_basis.formula:
                    meta_str = f" [{d.metadata.scientific_basis.formula}]"
                print(f"    - {d.symbol.id}@{d.symbol.version} ({d.symbol.name}){meta_str}")
                print(f"      strength={d.strength:.3f}, confidence={d.confidence:.2f}")

        if pos_patterns:
            print("  Attention Relations (ULL):")
            for p in sorted(pos_patterns, key=lambda x: -x.weight):
                from_tok = p.from_token.encode("ascii", errors="replace").decode("ascii")
                to_tok = p.to_token.encode("ascii", errors="replace").decode("ascii")
                ull_str = ""
                if p.ull_relation:
                    ull_str = f"  -> ULL: {p.ull_relation.source} --[{p.ull_relation.relation_type.value}]--> {p.ull_relation.target}"
                print(f"    - {from_tok} -> {to_tok} ({p.pattern_type}, weight={p.weight:.3f}){ull_str}")

        print()

    # ── Step 5: ULL-Guided Steering ──
    print("[5/5] Setting up ULL-guided steering interventions...")
    guide = SteeringGuide()

    # Set symbol directions (in practice from SAE decoder weights)
    for sym_id in ["GRAVITY", "SPACETIME_CURVATURE", "MASS", "FORCE"]:
        guide.set_symbol_direction(sym_id, torch.randn(896))

    # Create interventions based on detected symbols
    if detected:
        top_symbol = detected[0].symbol
        guide.create_intervention(
            symbol=top_symbol,
            direction="add",
            strength=0.3,
            layer_idx=12,
            position=top_symbol.id == "GRAVITY" and 1 or 3,
            description=f"Boost {top_symbol.name} at detected position",
        )

    # Add a second intervention
    spacetime = CORE_SYMBOLS["SPACETIME_CURVATURE"]
    guide.create_intervention(
        symbol=spacetime,
        direction="subtract",
        strength=0.2,
        layer_idx=12,
        position=3,
        description="Reduce spacetime curvature at France position",
    )

    print(guide.get_intervention_summary())
    print()

    # Predict effects
    for iv in guide.interventions:
        print(guide.predict_effect(iv))
    print()

    print("=" * 70)
    print("ULL PIPELINE TEST COMPLETE — no model loading required")
    print("=" * 70)


if __name__ == "__main__":
    run_ull_pipeline()
