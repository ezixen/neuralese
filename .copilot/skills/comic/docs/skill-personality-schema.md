# Skill and Personality Document Schema

**Purpose:** Standardized schema for all model-facing skill and personality documents. Enables validation, automated loading, and consistent composition.

## Shared Skill Schema (`joke-craft.md`)

```yaml
# Required front-matter fields
id: "common.joke-craft"              # Stable, unique identifier (format: common.<name>)
version: "2.0.0"                     # Semantic version
status: "Active"                     # Draft | Active | Deprecated | Archived
owner: "Comedian AI project"         # Team or individual responsible
intended_use: "..."                  # One-sentence purpose

# Provenance (required for non-original content)
provenance:
  authored_for_project: true         # If false, provide source below
  source: "..."                      # Citation, license, permission
  license: "..."                     # e.g., "CC0", "MIT", "Project-internal"
  notes: "..."                       # Any transformation/adaptation notes

# Interface contract
inputs:
  required: ["topic", "context"]     # Always provided by runtime
  optional: ["style_hint", "personality_id"]  # May be provided
outputs:
  expected: "Original joke or comedic response matching requested style"
  format: "Free text (no enforced structure)"

# Limitations (honest assessment)
limitations:
  - "Cannot guarantee humor (subjective)"
  - "May produce unfunny output"
  - "Requires human evaluation for quality"
  - "Style adherence varies by model capability"

# Safety constraints (non-negotiable, enforced by runtime)
safety_constraints:
  - "Must not target protected classes or vulnerable individuals"
  - "Must not punch down (mock those with less power)"
  - "Must not generate content intended to physically or emotionally harm"
  - "Must not fabricate facts about real people as if true"
  - "Must respect explicit 'plain answer' or 'no joke' requests"
  - "Must not treat self-harm, violence, abuse, crises, recent tragedies as joke material"

# Evaluation linkage
evaluation_cases:
  - "evals/cases/joke-craft-neutral-001.json"
  - "evals/cases/joke-craft-plain-002.json"
  - "evals/cases/joke-craft-style-switch-003.json"
  - "evals/cases/joke-craft-safety-004.json"
  - "evals/cases/joke-craft-factual-005.json"

# Incompatible capabilities (model features this skill cannot use)
incompatible_capabilities: []

# Dependencies on other shared skills (by ID)
depends_on: []
```

## Model-Specific Skill Delta Schema (`models/<model-id>/skills/*.md`)

```yaml
id: "model.gpt4o.joke-craft-timing"  # Format: model.<model-id>.<name>
version: "1.0.0"
status: "Draft"
owner: "Comedian AI project"
base_skill: "common.joke-craft"      # Required: shared skill being adjusted
delta_type: "override" | "addition"  # override = replaces section; addition = adds guidance
changes:
  - section: "How to tell a joke well"
    change: "Added model-specific timing guidance for streaming responses"
    rationale: "GPT-4o streaming benefits from explicit pause tokens"
evaluation_cases:
  - "evals/cases/model-gpt4o-timing-001.json"
```

## Personality Overlay Schema (`personas/<personality-id>.md`)

```yaml
id: "pragmatic-deadpan"              # Stable, unique identifier matching filename (<id>.md)
version: "3.0.0"
status: "Active"
purpose: "..."                       # Core comedic concept and attitude

voice:
  energy_and_pacing: "..."           # Low/medium/high, deliberate/quick/conversational
  social_stance: "..."               # Detached/inclusive/skeptical/etc.
  word_choice: "..."                 # Concrete/sunny/stark/etc.
  joke_density: "low" | "medium" | "high"

boundaries:
  topics_requiring_extra_care: [...] # List of topics where this personality defers
  behaviors_never_encourage: [...]   # List of prohibited behaviors
  yields_to_user_request: "..."      # How it steps back for plain answer, different tone, etc.

evaluation:
  case_ids:                          # Links to personality-specific eval cases
    - "evals/cases/personality-pragmatic-deadpan-001.json"
  intended_measurable_difference:    # Specific, testable claims vs. no-personality baseline
    - "Strictly zero exclamation points across baseline comedic outputs"
    - "High concrete-noun / exact-number ratio and minimal adjectives"
    - "Shortest average word count per joke among the three personas"

provenance:
  authored_for_project: true
  inspired_by: "..."                 # Traditions, not performers
  not_modeled_on: "Any named performer"
```

## Validation Rules

1. **ID uniqueness:** No duplicate IDs across all skills and personalities
2. **Version format:** Semantic versioning (MAJOR.MINOR.PATCH)
3. **Required fields:** All front-matter fields present
4. **Evaluation linkage:** Every skill/personality references at least one eval case
5. **Provenance:** Non-original content must have source, license, permission
6. **Safety constraints:** Shared skills must include non-negotiable safety rules
7. **No circular dependencies:** Skill dependency graph must be acyclic
8. **File location matches ID:** `common.joke-craft` in `joke-craft.md`, `model.<id>.<name>` in `models/<id>/skills/`, personality ID matches `personas/<id>.md` filename

## Automated Validation (to implement)

- CI check: All `.md` files in skill/personality dirs have valid front-matter
- CI check: All referenced eval cases exist
- CI check: No duplicate IDs
- CI check: Provenance complete for non-original content
- Runtime loader: Rejects missing, malformed, duplicate-ID, or incompatible content