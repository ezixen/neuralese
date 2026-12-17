---
Model ID: `<model-id>`
Version: `0.1.0`
Status: Template
Base Model: `<provider/model-name@version>`
License: `<license-type>`
Commercial Use: `<yes/no/conditional>`
Context Window: `<tokens>`
Max Output: `<tokens>`
Latency Target: `<ms>`
Cost per 1K tokens: `<input/output>`
---

# Model Profile Template

**Model ID:** `<model-id>`  
**Version:** `0.1.0`  
**Status:** Template  
**Base Model:** `<provider/model-name@version>`  
**License:** `<license-type>`  
**Commercial Use:** `<yes/no/conditional>`  
**Context Window:** `<tokens>`  
**Max Output:** `<tokens>`  
**Latency Target:** `<ms>`  
**Cost per 1K tokens:** `<input/output>`  

## Capabilities

- [ ] Chat completion
- [ ] Structured output (JSON mode)
- [ ] Function/tool calling
- [ ] Vision/multimodal
- [ ] Streaming
- [ ] System prompts
- [ ] Temperature/top-p control
- [ ] Seed/reproducibility

## Model-Specific Skills

This profile may include skill deltas in `skills/` that adjust or override the shared skill (`joke-craft.md`). Each delta must:
- Reference the shared skill ID it modifies
- Explain the exact change and rationale
- Avoid duplicating shared skill content
- Include evaluation cases demonstrating the need

## Evaluation Baseline

Record the model/profile/skill versions used for the baseline evaluation run. All comparisons must use identical prompts, settings, and evaluation cases.

**Baseline Run:** `<date>`  
**Model Version:** `<exact-version>`  
**Skill Versions:** `<shared-skill-versions>`  
**Personality:** `none`  
**Results Location:** `evals/results/baseline-<model-id>-<date>.json`

## Operational Notes

- Rate limits:
- Quota:
- Regional availability:
- Data retention policy:
- Privacy/compliance certifications: