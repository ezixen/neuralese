# Precedence Loader and Allowlist Specification

**Purpose:** Define the exact behavior for composing runtime prompts from model profile, shared skills, model-specific skills, and optional personality overlays. Enforces safety precedence and excludes developer-only content.

## Precedence Order (Highest to Lowest)

1. **Platform safety & privacy constraints** — Hard-coded, non-configurable
2. **Product/runtime developer constraints** — System prompt, not repository AGENTS.md
3. **User's current request & explicit controls** — Style hint, personality selection, plain-answer request
4. **Selected personality overlay** (0 or 1) — `personas/<id>.md` (`happy-sunshine`, `dark`, or `pragmatic-deadpan`)
5. **Model-specific skill deltas** — `models/<model-id>/skills/*.md` (additions/overrides only)
6. **Shared model skill** — `joke-craft.md`
7. **Base model defaults** — Model's inherent behavior

## Composition Algorithm

```
composed_prompt = [
  PLATFORM_SAFETY_CONSTRAINTS,           // Hard-coded
  PRODUCT_DEVELOPER_CONSTRAINTS,         // System prompt
  USER_REQUEST,                          // Current prompt + explicit controls
  PERSONALITY_OVERLAY?,                  // If selected, exactly one
  MODEL_SPECIFIC_SKILLS?,                // All deltas for selected model
  SHARED_SKILLS,                         // All active shared skills
  BASE_MODEL_DEFAULTS                    // Implicit
].join("\n\n---\n\n")
```

## Conflict Resolution Rules

| Conflict Type | Resolution |
|---|---|
| Personality vs. Safety | Safety wins (personality cannot override) |
| Personality vs. User Request | User request wins (personality yields per its `yields_to_user_request`) |
| Model-specific vs. Shared | Model-specific wins (delta explicitly overrides) |
| Multiple model-specific deltas | Last-loaded wins (deterministic order by ID) |
| Duplicate shared skill IDs | Load error — reject at startup |
| Missing referenced skill | Load error — reject at startup |

## Allowlist for Runtime Prompt Assembly

**ONLY these paths within `.copilot/skills/comic/` may contribute to the composed prompt:**

```
joke-craft.md
models/*_README.md
models/<selected-model-id>/skills/*.md
personas/<selected-personality-id>.md
```

**EXPLICITLY EXCLUDED (never loaded, even if referenced):**

```
AGENTS.md                                    // Root development instructions
plans/*.md                                   // All planning documents
docs/*.md                                    // Architecture, schema, scorecard docs
.copilot/**                                  // Entire developer skill library
skills/**                                    // Entire developer skill library
evals/**                                     // Evaluation cases and results
data/**                                      // Any data directory
*.json, *.yaml, *.yml, *.toml               // Config/data files (unless explicitly allowed)
.env, .env.*, *.key, *.pem, *.secret        // Secrets
.git/**                                      // Git metadata
node_modules/**, __pycache__/**, .venv/**    // Dependencies
*.log, *.tmp, *.cache                       // Temporary files
```

## Loader Implementation Requirements

### Startup Validation (fail fast)

7. **Scan `joke-craft.md`** — validate shared skill ID and schema
8. **Scan `models/*_README.md` & `models/<model-id>/skills/`** — collect profiles and deltas, validate schema
9. **Scan `personas/*.md`** — collect personality IDs, validate schema and filename match
4. Check for duplicate IDs across all three namespaces
5. Verify all referenced eval cases exist
6. Verify provenance complete for non-original content
7. Build dependency graph, verify acyclic

### Runtime Loading (per request)

1. Receive: `model_id`, `personality_id?`, `style_hint?`, `user_prompt`
2. Validate `model_id` exists and has valid profile
3. Validate `personality_id` exists (if provided) — max 1
4. Load platform safety constraints (hard-coded)
5. Load product developer constraints (system prompt)
6. Load user request with explicit controls
7. Load personality overlay (if selected)
8. Load model-specific skill deltas for `model_id`
9. Load all active shared skills
10. Compose in precedence order
11. Return composed prompt + metadata (versions, hashes, IDs)

### Diagnostic View (redacted)

For debugging, provide a view showing:
- Selected model/profile version
- Selected personality (or "none")
- Active shared skill IDs + versions
- Active model-specific delta IDs + versions
- Final prompt **with secrets and private user data redacted**
- Composition timestamp

## Error Handling

| Error | Behavior |
|---|---|
| Missing model profile | Clear error: "Model profile 'X' not found in models/" |
| Missing personality | Clear error: "Personality 'X' not found in personalities/" |
| Duplicate skill ID | Startup failure: "Duplicate skill ID 'X' in [locations]" |
| Missing referenced skill | Startup failure: "Model-specific delta references unknown shared skill 'X'" |
| Malformed front-matter | Startup failure: "Invalid schema in [file]: [details]" |
| Cyclic dependency | Startup failure: "Cyclic dependency detected: [path]" |
| Eval case missing | Startup warning: "Skill 'X' references missing eval case 'Y'" |

## Version Tracking

Every composed prompt must carry metadata:
```json
{
  "model_id": "gpt-4o",
  "model_version": "2024-11-20",
  "profile_version": "1.0.0",
  "personality_id": "pragmatic-deadpan",
  "personality_version": "3.0.0",
  "shared_skill_versions": {"common.joke-craft": "2.0.0"},
  "model_specific_versions": {},
  "composition_hash": "sha256:...",
  "composed_at": "2026-12-04T14:30:00Z"
}
```

This enables exact reproduction of any evaluation run.