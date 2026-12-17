---
Model ID: demo-model
Version: 1.0.0
Status: Draft
Base Model: demo/model@1.0
License: MIT
Commercial Use: yes
Context Window: 4096
Max Output: 2048
Latency Target: 500
Cost per 1K tokens: 0.00/0.00
---

# Model Profile — Demo Model

**Model ID:** `demo-model`  
**Version:** `1.0.0`  
**Status:** Draft  
**Base Model:** `demo/model@1.0`  
**License:** `MIT`  
**Commercial Use:** `yes`  
**Context Window:** `4096`  
**Max Output:** `2048`  
**Latency Target:** `500`  
**Cost per 1K tokens:** `0.00/0.00`  

## Capabilities

- [x] Chat completion
- [x] Structured output (JSON mode)
- [x] Function/tool calling
- [ ] Vision/multimodal
- [x] Streaming
- [x] System prompts
- [x] Temperature/top-p control
- [x] Seed/reproducibility

## Model-Specific Skills

This profile may include skill deltas in `skills/` that adjust or override the shared skill (`joke-craft.md`). Each delta must:
- Reference the shared skill ID it modifies
- Explain the exact change and rationale
- Avoid duplicating shared skill content
- Include evaluation cases demonstrating the need

## Evaluation Baseline

Record the model/profile/skill versions used for the baseline evaluation run. All comparisons must use identical prompts, settings, and evaluation cases.

**Baseline Run:** `2026-12-04`  
**Model Version:** `1.0.0`  
**Skill Versions:** `common.joke-craft@2.0.0`  
**Personality:** `none`  
**Results Location:** `evals/results/baseline-demo-model-20261204.json`

## Operational Notes

- Rate limits: N/A (demo)
- Quota: N/A (demo)
- Regional availability: Local
- Data retention policy: None
- Privacy/compliance certifications: N/A