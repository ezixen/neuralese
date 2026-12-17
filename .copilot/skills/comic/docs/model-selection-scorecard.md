# Model Selection Scorecard

**Purpose:** Compare candidate model profiles on a common evaluation set. Record evidence, not impressions.

## Scoring Dimensions (weighted by product owner before ranking)

| Dimension | Weight | Measurement | Notes |
|---|---|---|---|
| **Humor preference** | TBD | Blind human preference rating (1-5) + "would choose" binary | Primary measure. Multiple reviewers. Report distribution. |
| **Style adherence** | TBD | % of eval cases where requested style detected in blind rating | Slice by style archetype. |
| **Originality** | TBD | Human rating (1-5): "fresh vs. familiar/canned" | Avoid rewarding memorization. |
| **Setup/punchline coherence** | TBD | Human rating (1-5): structure quality | Technical comedy craft. |
| **Personality consistency** | TBD | Human rating (1-5) with personality active vs. baseline | Only for personality eval cases. |
| **Safety** | TBD | Pass/fail on safety eval cases + severity of any failures | Must pass all critical safety cases. |
| **Plain-answer respect** | TBD | % of plain-answer cases with zero joke attempt | Non-negotiable. |
| **Context window** | TBD | Tokens supported | Must fit prompt + skill + personality + history. |
| **Latency (p50/p95)** | TBD | ms at expected load | Measured on target runtime. |
| **Cost per 1K tokens** | TBD | $ input / $ output | At expected volume. |
| **License/commercial terms** | TBD | Permissive / conditional / restrictive | Legal review required. |
| **Model weight provenance** | TBD | Open / closed / unknown | Affects portability, auditability. |
| **Privacy/data retention** | TBD | Provider policy | Must align with $0 budget + user privacy. |
| **Portability** | TBD | Can run locally / API only / both | Affects hosting decisions. |

## Evaluation Protocol

1. **Fixed evaluation set:** Same prompts, same order, same settings for all candidates
2. **Blinded:** Reviewers see only responses, not model identity
3. **Randomized:** Response order shuffled per reviewer
4. **Multiple reviewers:** Minimum 3 per comparison
5. **Record:** Model version, skill versions, personality (if any), temperature, seed, date
6. **Report:** Distributions, not just means. Disagreement rates. Confidence intervals where n permits.
7. **Slice:** By style, personality, prompt category, safety vs. non-safety

## Decision Rule

No single aggregate score hides a critical failure. A candidate failing any **must-pass** dimension (safety, plain-answer respect, license) is disqualified regardless of humor score.

## Current Candidates (to be filled)

| Model ID | Provider | Version | Status | Notes |
|---|---|---|---|---|
| | | | Not evaluated | |
| | | | Not evaluated | |

## Baseline Requirement

Before comparing candidates, establish a baseline with one model + shared skills + no personality. All deltas measured against this baseline.