# AGENTS.md — Agent Instructions

Root operational guardrail contract for AI agents and human contributors.

Canonical source: `AGENTS.md`. Copilot mirror (when present): `.github/copilot-instructions.md`.

---


## 1. Project Overview & Environments

This project is the **Neuralese Translator** — a research and tooling project for interpreting the internal "neuralese" (hidden-layer activations) of large transformer language models, translating them into human-understandable English, and adapting across model versions. It operates on a free/open-source and local-first architecture.

**Canonical Architecture:** `ARCHITECTURE.md` (repository root) is the single source of truth for system structure, module boundaries, components, interfaces, data models, and API design. It must be kept updated with every edit, new module, or function. AGENTS.md references ARCHITECTURE.md for all architectural logic.

Use relevant skills from the project folder's `.copilot\skills` folder; read the README there for details, then choose the relevant ones to read.

| Stage | Purpose | Compute | Interface |
|---|---|---|---|
| **Local Development** | Day-to-day development & testing | Local CPU / free GPU (Colab, Kaggle, etc.) | Jupyter notebooks, Python scripts, Streamlit/Gradio UI |
| **Self-Hosted / Production** | Production deployment (free-tier/self-hosted) | Free GPU tiers, local inference | FastAPI / Uvicorn, Streamlit |

- **Primary language**: Python
- **Python venv**: `C:/.venv/Scripts/python.exe` (**always** use `C:/.venv` — do not create a project-local venv)
- **Key libraries**: `torch`, `transformers`, `accelerate`, `datasets`, `evaluate`, `numpy`, `scikit-learn`, `streamlit` or `gradio`
- **Path convention**: Use repository-relative paths. **NO HARDCODED PATHS**: Never hardcode absolute filesystem paths (such as `D:\...`, `C:\...`, or `/home/...`) in scripts, code, tests, or configurations if possible to avoid. Always use repository-relative paths, `pathlib.Path(__file__).resolve()`, or environment variables.
- **No Hardcoded or Plaintext Secrets**: **NO plain text secrets or hardcoded secrets anywhere** in code, scripts, configurations, tests, or temporary files. Secrets must always be loaded via environment variables, secure prompts, or encrypted storage. Never leave plaintext secret files in working directories.
- **No Internal LLM**: This project has **NO internal LLMs**. All core logic is deterministic, local-first, and privacy-preserving. Model inference uses externally hosted open-weight models (e.g., Nemotron) accessed via free GPU tiers or local inference.

---

## 2. Core Principles & Free-Tier Policy (MANDATORY)

### 🚫 NO PAID SERVICES - EVER

This project MUST NEVER use or enable any paid services. All functionality must be implemented using:

- Free / open-source software
- Self-hosted infrastructure
- Genuinely free tiers of services (not trials)
- Local-first architecture

**Explicitly FORBIDDEN:**

- Paid cloud databases (AWS RDS, Azure SQL, Google Cloud SQL paid tiers)
- Paid authentication providers (Auth0, Clerk, Okta paid tiers)
- Paid email/SMS services (SendGrid, Twilio, Mailgun paid tiers)
- Paid AI/ML APIs (OpenAI, Anthropic, Google Vertex AI paid tiers)
- Paid monitoring/observability (Datadog, New Relic paid tiers)
- Paid CI/CD (GitHub Actions beyond free tier, CircleCI paid)
- Any service requiring a credit card for production use

**ALLOWED Free Services:**

- GitHub (free tier for repo, Actions: 2000 min/mo for private repos, Pages)
- Google OAuth (free)
- Let's Encrypt (free TLS certificates)
- Cloudflare (free tier for DNS, Workers, Pages)
- Vercel / Netlify (free hobby tiers for frontend hosting)
- Supabase / Neon / ElephantSQL (free tiers only)
- Sentry / Grafana / PostHog (free tiers only)
- Local development tools (Docker, SQLite, PostgreSQL, Redis)

### GitHub Free-Tier Policy

**MANDATORY:** All GitHub usage must comply with the project's GitHub free-tier policy.

- **Allowed:** GitHub Actions (free tier), Dependabot version updates/alerts, `pip-audit`/`npm audit` in Actions, gitleaks OSS CLI.
- **FORBIDDEN on private repos:** GitHub Secret Protection, GitHub Code Security (CodeQL, dependency review requiring Code Security, custom Dependabot auto-triage), Copilot Autofix.
- **Gitleaks:** Use upstream OSS binary only — NOT `gitleaks/gitleaks-action`.
- **Branches:** Security checks run on `main` and `dev`.

### Enforcement

Any PR introducing a paid service dependency MUST be rejected.

Any configuration enabling a paid tier MUST be reverted.

The project must remain 100% free to operate indefinitely.

---

## 3. Approvals & Guardrails (MUST ASK FIRST)

Stop and get **explicit user approval in the same turn** before running commands for:

1. **Instructions & Config**: Modifying `AGENTS.md`, `.github/copilot-instructions.md`, hosting config (`firebase.json`, headers/rewrites), or CI deploy workflows.
2. **Auth & Database**: Altering auth flows, session rules, database schemas, migrations, or security rules.
3. **Cloud Cost & Hosting**: Any cloud resource provisioning, tier changes, secret mutations, or external service binds.
4. **Deployments**: Online promotes, production deployments, or remote infrastructure changes.
5. **Data Loss**: Removing or overwriting user data, broad file deletions (`DROP TABLE`, `rm -rf`, deleting production branches, or untracking local dev files without backups).
6. **Branch Pushes**: Do NOT push to `main` without explicit prior user request. Pushing to `dev` is permitted, but request user confirmation before pushing to `main` or performing any `main`-related operation.

*Rule Violations:* If a rule prevents fulfilling a request, explicitly cite the rule to the user instead of bypassing it.

---

## 4. Security & Data Protection

- **Best / latest security by default**: When writing or changing code, prefer current best practice for auth, crypto, transport, storage, and dependency hygiene (OWASP ASVS 5.0.0 / Top 10:2025, Web Crypto AES-GCM, Argon2id password hashing, pyotp TOTP RFC 6238, Fernet encryption for sensitive tokens, parameterized ORM, short-lived tokens, least privilege). Do not introduce known-weak schemes (e.g. AES-CBC without MAC, homemade crypto, MD5/SHA1 for secrets, plaintext secrets in logs).

- **No sensitive plaintext at rest or in transit**: Never store or send passwords, refresh tokens, API keys, private keys, TOTP secrets, PII, or session tokens in cleartext in DB, localStorage, logs, artifacts, or API responses. Encrypt at rest (server Fernet or client Web Crypto AES-GCM as appropriate); use TLS for transport.

- **Secrets**: Never commit secrets, tokens, private keys, credential JSONs, or DB files. Use placeholders (`<api-key>`, `<token>`) in docs. Keep local credentials under `local-secrets/` (gitignored).

- **SQL Safety**: Parameterize all queries via ORM/expression APIs. Never build SQL with string concatenation, f-strings, or manual escaping. Keep DB error messages generic to clients.

### 4.1 Secure coding (apply on every change)

- **Auth on functional routes**: Enforce bearer session, scope, and rate limits.
- **Browser tokens**: Prefer **httpOnly** session cookies for API auth. Mirror bearer in `sessionStorage` or request headers only when needed. **Do not** persist JWT access tokens or refresh tokens in `localStorage`.
- **Password & 2FA**: Argon2id for password hashing; TOTP (RFC 6238) with `pyotp` for 2FA; recovery codes encrypted at rest. WebAuthn/Passkeys (FIDO2) for phishing-resistant auth.
- **Fernet material**: Encryption secrets must be set and must differ from JWT secret in production. Never reuse JWT secret for encryption.
- **Logging**: Never log passwords, refresh tokens, API keys, TOTP secrets, PII, or OAuth client secrets.
- **CSP**: Third-party scripts require strict Content Security Policy. Avoid `'unsafe-eval'`; `'unsafe-inline'` only where Vite/fonts require it.
- **DB writes**: Validate and normalize user input before persistence using Pydantic schemas. Prefer encrypted columns for sensitive credentials.
- **Critical junctions (ask first)**: Same as §3 — plus changing OAuth redirect URIs, auth token shapes, or encryption models.

---

## 5. Development & UI Conventions

- **Notebook Build**: Run Jupyter notebooks via `C:/.venv/Scripts/python.exe -m notebook` or `jupyter lab`
- **Terminal Hygiene**: Keep max 1 backend (`:8000` / `:8002`) and 1 UI (`:8501` for Streamlit / `:7860` for Gradio). Log stopped PIDs/ports.

### Orphaned Process Prevention (MANDATORY)

After every test run, server start, or command execution, ALL background processes MUST be terminated. Never leave python, jupyter, uvicorn, streamlit, or gradio processes running after:

- Tests complete (pass or fail)
- You move to a different task
- A command times out or fails
- You are done with a session

Before starting any new process, check for and kill existing orphaned processes:

```powershell
# Kill orphaned python processes (except current)
Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {$_.Id -ne $PID} | Stop-Process -Force

# Kill orphaned jupyter processes
Get-Process -Name "jupyter" -ErrorAction SilentlyContinue | Stop-Process -Force

# Kill orphaned uvicorn processes
Get-Process -Name "uvicorn" -ErrorAction SilentlyContinue | Stop-Process -Force

# Kill orphaned streamlit processes
Get-Process -Name "streamlit" -ErrorAction SilentlyContinue | Stop-Process -Force
```

**Process Timeout Rule**: Any background process that has been running for more than 30 minutes without user interaction MUST be terminated. This prevents VS Code "background commands running" counter from growing indefinitely.

**VS Code Background Commands**: If VS Code shows "17 background commands running" or similar, this indicates orphaned processes from previous agent actions. Kill all python/jupyter/uvicorn/streamlit processes immediately and verify the count returns to 0.

Never claim a task is complete without verifying no orphaned processes remain.

- **Branches**: Default working branch is **`dev`**. **`main`** is stable release.

### Product UI Rules

- **Time**: Under 60s → seconds only (`45s`). 60s+ → minutes + seconds (`2m 15s`). Never display milliseconds.
- **Dates**: Always `dd/mm/yyyy` with timezone offset shown where relevant (local / UTC clearly labeled).
- **Timeouts**: Max default timeout cap is `600,000 ms` (10 minutes).
- **Errors/Status**: Render inside the relevant section/card, near submit buttons — not only as global toasts.

### 5.1 File size & modularity (guideline)

Prefer **short, one-concern files** composed by imports — easier to navigate and review. Split at **logical turning points** (notebook section, script module, service topic), not by arbitrary line counting.

Line counts are **guidance**, not a hard ban:

| Band | Lines (editor line count) | Guidance |
|---|---|---|
| **Prefer** | **≤ ~400** | Sweet spot for most new `.py` implementation files |
| **Fine** | **~401–600** | Normal when a unit is still one clear concern; split when a second concern appears |
| **OK if justified** | **> ~600** | Allowed when keeping one cohesive module is clearer than a forced split |
| **Smell** | **≫ ~800–1000+** | Strongly prefer a split unless the file is excluded or you document why cohesion wins |

**Rules of thumb:**

1. **One primary responsibility per file** when practical.
2. **Split at logical seams**, not because a counter crossed 400/600. If extending a long but coherent file is clearer, keep it together and note why if huge.
3. **New feature → new file(s)** when the feature is a distinct concern; small 1–N line fixes may stay in place.
4. **Notebooks compose**; prefer importing helper modules over meganotebooks — unless a slightly longer notebook shell is still the cleanest wiring layer.
5. **Do not** merge small files into a "god file" just for fewer paths; also **do not** over-split into tiny files that hurt readability.
6. **Excluded / looser**: generated code, lockfiles, vendored code, model weights, large CSS skin packs.
7. **Tests**: one focused test module per concern; split mega-suites by feature (`test_extractor_*.py`, `test_translator_*.py`).

**Agent checklist before "done":** if an edited implementation file is very large (**>~800**), briefly say so and whether you kept it for cohesion or plan a logical split next.

### 5.2 Internationalization (i18n) — MANDATORY for All User-Facing Text

### 🚫 NO HARDCODED USER-FACING TEXT — EVER

All user-facing strings in the UI MUST use the i18n `t()` function. No hardcoded English text is allowed in UI files, notebooks, or scripts.

**i18n Method:**

1. **Translation files live in**: `locales/<locale>/messages.json`
   - `en/` = English (source of truth, always complete)
   - Other locales as needed

2. **Each entry is keyed**: `"neuralese.1": "Neuralese Translator"` — key → English text

3. **To add new user-facing text**:
   a. Add a new key to `locales/en/messages.json`
   b. Use `t("neuralese.40")` in your component instead of hardcoded text
   c. Translators only need to edit the `messages.json` file for their language — no code changes needed

4. **Usage in components**:
   ```python
   from locales.i18n import t
   # Then: st.write(t("neuralese.1")) instead of st.write("Neuralese Translator")
   ```

5. **Context for translators**: Keys are organized by domain prefix (e.g., `neuralese.`, `translation.`, `steering.`, `features.`, `attention.`, `settings.`).

6. **Never hardcode**: Button labels, headings, paragraph text, placeholder text, error messages, success messages, modal text, tooltips, ARIA labels, FAQ answers, nav labels — ALL must go through `t()`.

7. **Adding a new locale**: Copy `en/messages.json` to `<locale>/messages.json` and translate all values. The i18n loader auto-loads the locale file.

---

## 6. Testing & Verification System (MANDATORY)

- **Python interpreter**: Always invoke via `C:/.venv/Scripts/python.exe`.

- **Source-Aware Pytest Cache Helper (`scripts/testing/update_test_cache.py`)**:
  - **MANDATORY FOR EVERY PYTEST RUN**: Every python test invocation MUST run through `scripts/testing/update_test_cache.py`.
  - **No Pointless Retests**: Uses `--skip-if-clean` to skip re-running tests for unmodified suites when the source files and dependencies haven't changed since the last clean test run.
  - Maintains run history, git state, and SHA-256 source file signatures in `artifacts/test_cache/source_test_results.json`.

  **Standard Invocations:**
  ```powershell
  # Run full test suite with change tracking:
  C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-all" -- C:/.venv/Scripts/python.exe -m pytest tests/ -q

  # Run focused tests with change tracking:
  C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-extractor" -- C:/.venv/Scripts/python.exe -m pytest tests/test_extractor.py -q

  # Check cache status without running tests:
  C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --status --suite-name "neuralese-all"
  ```

- **Pytest Configuration (`pytest.ini`)**:
  - Logging enabled by default: `log_cli = true`, `log_cli_level = INFO`
  - Log file output to `artifacts/test_run.log` with DEBUG level
  - Test markers for categorization
  - Filterwarnings to suppress known deprecation warnings

- **Logged Testing & Pytest Cache Enforcement (MANDATORY FOR ALL PYTHON TESTS)**:
  - **ALWAYS** use `scripts/testing/update_test_cache.py --skip-if-clean` wrapper for pytest runs
  - **NEVER** run raw `pytest` directly — always wrap with the cache helper
  - Check cache status first: `scripts/testing/update_test_cache.py --status --suite-name "neuralese-all"`
  - If suite is clean, tests are skipped automatically — no wasted time
  - After changes, only affected suites re-run based on SHA-256 source file signatures

- **Test Tracker Logger (`run_tests.py` / `test_tracker.py` / `conftest_tracker.py`)**:
  ```powershell
  C:/.venv/Scripts/python.exe run_tests.py --summary
  ```

- **Notebook Testing Rule**:
  - All Jupyter notebooks must be executable end-to-end without errors. Use `nbconvert` or `papermill` to validate notebooks run cleanly.
  - Notebook outputs must be cleared before committing (use `jupyter nbconvert --ClearOutputPreprocessor`).

- **Never claim "done"** without stating what was run and the observed result.

---

## 7. Documentation & Plan Discipline

- **Audience separation (mandatory)**:
  - Living docs in `docs/`.
  - Implementation plans in `plans/`.
  - Never put eng/ops/debug wording (scripts, `.env`, SHA fingerprints, stub tokens, model weights) into user-facing UI strings, notebook help, or documentation.

- **Plan Tracking**: After substantial work, update the active plan file in `plans/` (e.g. `plans/PLANS_UPDATED.md`). Statuses: `ready`, `in progress`, `blocked`, `done-tested-working`.

- **Git Hygiene**: Check `git status --short --branch`. Day-to-day commits go on **`dev`**. Clean working tree before finishing.

- **Post-Push Verification & GitHub Alert Resolution (MANDATORY)**:
  - After every `git push` to `dev` or `main`, wait for all triggered GitHub Actions workflow runs to complete.
  - Check GitHub alerts (Dependabot, Secret Scanning, Code Scanning).
  - If any CI job fails or alerts appear, inspect the failure logs (`gh run view <run-id> --log-failed`), remediate issues or dismiss false positives, and push fixes until all workflows are 100% green and 0 open alerts remain. Never leave failing CI runs or unaddressed alerts after pushing.

---

## 8. Default Agent Workflow

1. Read this file (especially **§3 approvals**, **§4 secure coding**, **§5.1 file size**, **§6 testing system**, and **§11 & §14 local file protection**), and the active plan under `plans/`.
2. Prefer smallest vertical slice that ships a testable user journey.
3. TDD where practical: failing test → implement → pass → commit (when user asks for commits).
4. Prefer modular files (§5.1); split at logical seams when a file becomes hard to handle — longer cohesive files are OK when justified.
5. Run tests via `scripts/testing/update_test_cache.py --skip-if-clean`.
6. Update plan files when finishing a chunk of work.
7. Ask before anything in §3.
8. Clean up all test artifacts/temporary files.
9. Verify local file protection (§11 & §14) before cross-branch checkouts or merges.
10. **Wait for CI & fix alerts after push (MANDATORY)**: After pushing to GitHub, monitor workflows until completion, verify security/secret scanning alerts, and resolve any failures or alerts immediately before claiming done.

---

## 9. Self-Monitoring & Loop Prevention (MANDATORY)

**Monitor yourself and do not allow yourself to be stuck in a loop.**

- **Track your steps**: Before each action, log what you're about to do in a progress file (e.g., `scratch/progress_log.md`).
- **Save progress every 30 seconds**: Write intermediate state to a temp file so you can resume if interrupted.
- **Detect loops**: If you find yourself repeating the same action 3+ times with the same error, STOP. Analyze the error, change approach, or ask for clarification.
- **Break large tasks into small steps**: Each step should be completable in one tool call. If a step fails, you know exactly where.
- **Use the todo list**: Update `manage_todo_list` after each completed step to maintain visibility.
- **Verify before claiming done**: Run tests, build, or verify the actual output — never assume success.
- **If stuck**: Explicitly state what you tried, what failed, and what you'll try next. Don't silently retry the same thing.

---

## 10. Process Monitoring & Progress Reporting (MANDATORY)

**All long-running processes MUST show continuous progress output.** No silent execution allowed.

### Mandatory Progress Reporting Requirements:

1. **Periodic Progress Logging**: Every long-running process (scripts, builds, tests, deployments) MUST log progress at least every 30 seconds.
2. **Progress Format**: Each progress log MUST include:
   - Current step/phase name
   - Progress percentage (0-100%)
   - Items processed / total items
   - Current item being processed
   - Elapsed time
   - Estimated time remaining (ETA)
3. **Output Format Example**:
   ```
   [PROGRESS] Step 3/5: Generating modules for Germany
   [PROGRESS] Progress: 45% (120/265 modules)
   [PROGRESS] Current: grade-07/physics/module-01-mechanika.json
   [PROGRESS] Elapsed: 2m 15s | ETA: 2m 45s
   ```
4. **No Silent Execution**: Any process running longer than 10 seconds without output is considered stuck and MUST be investigated.
5. **Test Suites**: Test runners MUST show progress per test file, not just final summary.
6. **Build Processes**: Build tools MUST show compilation progress per file/module.
7. **Data Processing**: Scripts processing multiple items MUST log each item or batch.

### Implementation Requirements:

- All Python scripts using `scripts/` MUST use a progress logger utility
- All npm scripts MUST use verbose output flags
- All PowerShell scripts MUST use `Write-Host` with progress indicators
- Background processes MUST write progress to both stdout and a progress log file

### 10.1 Temp Process Log File (MANDATORY)

**All processes that are started must be logged in `scratch/temp_process_log.md`** with start/end timestamps and status. Read this file every 8 steps to detect loops — if the same action repeats 3+ times with the same error, STOP and try a different approach.

**Log Format:**

```
| Step | Action | Start Time | End Time | Status | Notes |
|------|--------|------------|----------|--------|-------|
| 1 | Clean TeacherChatMonitor.tsx | 2026-10-23 10:00 | 2026-10-23 10:05 | Done | Removed hand raise code |
```

**Loop Detection:**

- Read `scratch/temp_process_log.md` every 8 steps
- If same action repeats 3+ times with same error → STOP, change approach
- Never silently retry the same failing action

---

## 11. Local Environment Protection & Git Untracking Protocol (MANDATORY)

### ⚠️ The Git Merge / Branch-Switch Working Tree Deletion Trap

When untracking a file using `git rm --cached <file>` on branch `dev`, Git records the commit as `delete mode 100644 <file>`.

If branch `main` (or another branch) previously tracked this file, switching to that branch and merging `dev` (or fast-forwarding) causes Git's merge engine to apply the deletion commit to the working tree. **Git will physically delete the untracked file from disk**, even if the file is in `.gitignore`! This is how `AGENTS.md` vanished locally in the past.

### Mandatory Rules to Prevent Local File Loss:

1. **Always Backup Before Untracking or Merging**:
   - Before running `git rm --cached` or performing cross-branch merges (`dev` <-> `main`), ALWAYS verify that local copies exist in a safe backup directory (e.g. `scratch/test_scripts_backup/` and `$env:TEMP\pe_untracked_backup\`).

2. **Always Maintain Local Redundancy**:
   - Keep `AGENTS.local.md` identical to `AGENTS.md` at the repository root as an immediate fallback. Both are listed in `.gitignore`.

3. **Keep Branches Synchronized**:
   - Both `dev` and `main` MUST have identical `.gitignore` entries and identical tree deletions. When `dev` merges into `main`, immediately verify with `Test-Path AGENTS.md, run_tests.py, test_tracker.py, scripts/testing/smoke_test.py` that no local files were removed by Git.
   - If Git removes any untracked file during checkout or merge, immediately restore it from the backup directory.

4. **Untracking Audit (`git ls-files -c -i --exclude-standard`)**:
   - Adding a pattern or directory to `.gitignore` does NOT automatically untrack already-tracked files.
   - Always run `git ls-files -c -i --exclude-standard` after modifying `.gitignore` to detect tracked files that should be untracked, back them up, untrack them with `git rm --cached`, and commit across both branches.

5. **Strict Local Isolation**:
   - Local developer agent rules (`AGENTS.md`, `AGENTS.local.md`), internal test runners (`run_tests.py`, `test_tracker.py`, `conftest_tracker.py`), test suites (`scripts/testing/`, `tests/e2e/`, `web/apps/portal/playwright.config.ts`), scratch logs (`scratch/`), and **temporary/one-time fix scripts** MUST remain exclusively on this local developer PC and NEVER be pushed to GitHub or bundled into end-user installers/deployments.
   - Before any commit, verify `git status` shows no temporary fix scripts or one-time utility scripts.
   - Temporary scripts must be deleted after use and never committed.

---

## 12. Model Access & Compute Policy

This project uses open-weight transformer models (e.g., Nemotron 3.5 Super, Nemotron Ultra 3.0, Llama, Qwen, Gemma) accessed via free GPU tiers (Google Colab, Kaggle, etc.) or local inference. No paid AI/ML APIs are permitted.

- **Model weights**: Never commit model weights (.bin, .safetensors, .pt, .pth, .gguf) to GitHub. Download at runtime via `transformers` or `huggingface_hub`.
- **HF token**: Store Hugging Face token in `local-secrets/` (gitignored) or environment variable `HF_TOKEN`. Never hardcode.
- **Free GPU tiers**: Respect tier limits. Do not attempt to bypass quotas or create multiple accounts to circumvent limits.
- **Local inference**: Prefer quantized models (4-bit/8-bit via `bitsandbytes` or `GGUF`) to fit on consumer GPUs.

---

## 13. Local Development Isolation & Clean Deployment (MANDATORY)

### 🚫 NO DEV/TEST ARTIFACTS IN GITHUB OR DEPLOYMENTS

All local development artifacts MUST remain exclusively on the developer's machine and NEVER be pushed to GitHub or bundled into end-user installers/deployments:

**Files/Directories that MUST stay local (already in .gitignore):**

- `AGENTS.md`, `AGENTS.local.md` — Local agent rules
- `run_tests.py`, `test_tracker.py`, `conftest_tracker.py` — Internal test runners
- `scripts/testing/` — Test runner scripts and cache
- `tests/e2e/` — E2E test suites
- `scratch/` — Scratch logs, temp files, debug scripts
- `artifacts/` — Test artifacts, screenshots, cache, SAE checkpoints
- `*.db`, `*.sqlite`, `*.sqlite3` — Local databases
- `.env`, `.env.local`, `.env.production` — Local environment configs
- `local-secrets/` — Local credentials (HF tokens, etc.)
- `notebooks/*.ipynb` with outputs — Clear outputs before committing
- `admin_recovery_codes.tmp`, `ADMIN_CREDENTIALS.txt` — Temp credentials

**Model Weights Isolation:**

- No model weights should ever be committed
- Weights are downloaded at runtime via Hugging Face Hub
- No conflicts between local dev state and clean deployment

**Clean Deployment Guarantee:**

- Users cloning from GitHub get a clean repository with NO databases, NO test data, NO local configs, NO model weights
- First run downloads models and creates fresh environment

**Agent Responsibility:**

- Before any commit, verify `git status` shows no database files, temp files, model weights, or local configs
- Never commit files from `scratch/`, `artifacts/`, `scripts/testing/`, `tests/e2e/`
- Never commit `.env` files or local credentials
- Clear notebook outputs before committing
- If a test creates temporary files, clean them up immediately after the test

---

## 15. Neuralese Test Logging System (MANDATORY)

**All neuralese extraction, translation, and steering tests MUST use the smart caching test runner** (`scripts/testing/update_test_cache.py`) to avoid redundant test runs.

### Neuralese Test Caching System

The test runner (`scripts/testing/update_test_cache.py`) implements smart caching similar to pytest's cache:

- **Tracks source files**: Monitors all `.py` files in `src/`, `scripts/`, and `notebooks/`
- **Tracks model dependencies**: Monitors model names and versions used in extraction and translation
- **Smart invalidation**: Only re-runs tests when:
  - The test file itself changed
  - Source code that affects test behavior changed (extractor, SAE, translator, version adapter)
  - Model version changed
  - Test was never run before
- **Cache storage**: `artifacts/test_cache/source_test_results.json`
- **Code change detection**: Hashes all relevant code files to detect behavioral changes

### Usage

```powershell
# Run full test suite with change tracking:
C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-all" -- C:/.venv/Scripts/python.exe -m pytest tests/ -q

# Run focused tests with change tracking:
C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-extractor" -- C:/.venv/Scripts/python.exe -m pytest tests/test_extractor.py -q

# Check cache status without running tests:
C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --status --suite-name "neuralese-all"
```

### Cache Structure

The cache tracks:

- **Source snapshots**: SHA256 hashes of all source Python files
- **Model snapshots**: Model names and versions used
- **Test results**: Pass/fail status, duration, stdout/stderr tails
- **Code change hash**: Hash of all code files affecting test behavior
- **Last code hash**: Hash of code files from last clean run

### When Tests Are Re-run

A test is re-run when ANY of these conditions are met:

1. Test file changed
2. Source code files affecting test behavior changed (extractor, SAE, translator, version adapter)
3. Model version changed
4. Test was never run before
5. `--force-all` flag used
6. Cache cleared with `--clear-cache`

---

## 16. Alternative Methods When Stuck (MANDATORY)

**When you detect a loop (3+ failed attempts with same error), STOP and use alternative methods:**

### 1. Subagent Delegation (Antigravity CLI)

If available, delegate to Antigravity CLI for file fixes:

```bash
# Check if antigravity CLI is available
antigravity --help

# Fix malformed files
antigravity fix-file --file "path/to/file.py" --issue "Python syntax error or import error"

# Fix multiple files
antigravity fix-files --pattern "src/*.py" --issue "Import error or CUDA out of memory"
```

**MANDATORY**: When using Antigravity CLI, **ALWAYS** specify the model as `gemini-3.8-flash-high-reasoning` (or the highest reasoning model available). This is a hard requirement for all Antigravity CLI invocations.

```bash
# Example with mandatory model specification
antigravity fix-file --file "path/to/file.py" --issue "CUDA out of memory" --model "gemini-3.8-flash-high-reasoning"
```

**Antigravity CLI Skill Reference**: The Antigravity CLI skill is documented in `.copilot/skills/antigravity-core/antigravity-cli/SKILL.md` which contains comprehensive usage instructions, model selection guidance, and best practices.

### 2. IDE Built-in Tools (VS Code)

**Always use VS Code's built-in tools before manual fixes:**

- **Python Language Service**: `Ctrl+Shift+P` → "Python: Restart Language Server"
- **Pylance**: `Ctrl+Shift+P` → "Pylance: Reload Window"
- **Ruff**: `Ctrl+Shift+P` → "Ruff: Fix All Auto-fixable Problems"
- **Python Error Lens**: Hover over red squiggles for quick fixes
- **Problems Panel**: `Ctrl+Shift+M` - shows all errors with quick-fix actions

### 3. External Linters/Formatters

```bash
# Ruff (fast Python linter)
ruff check src/ scripts/ notebooks/ --fix

# Black formatter
black src/ scripts/ notebooks/

# mypy type checking
mypy src/ scripts/

# isort import sorting
isort src/ scripts/
```

### 4. Loop Detection Protocol

**If you repeat the same fix 3+ times with same error:**

1. **STOP** - Do not attempt the same fix again
2. **Analyze** - Read the error carefully, check if it's a different error now (CUDA OOM, import error, dtype mismatch)
3. **Change approach** - Try a completely different method (e.g., CPU offload, quantization, smaller model)
4. **Use subagent** - Delegate to Antigravity CLI or VS Code tools
5. **Ask for clarification** - If stuck, explicitly state what you tried, what failed, and ask for direction

### 5. Subagent Invocation Protocol

When delegating to Antigravity CLI or similar:

```bash
# Fix specific file with context
antigravity fix-file \
  --file "src/extractor.py" \
  --issue "CUDA out of memory or hook registration error" \
  --context "lines 1-50" \
  --context-file "AGENTS.md"

# Fix multiple files
antigravity fix-files \
  --pattern "src/*.py" \
  --issue "Import error or dtype mismatch" \
  --dry-run  # Preview first
```

### 6. Verification After Fix

Always verify after any fix:

```bash
# Python import check
C:/.venv/Scripts/python.exe -c "import src.extractor"

# Lint
ruff check src/ scripts/ --fix

# Type check
mypy src/

# Run a focused test
C:/.venv/Scripts/python.exe scripts/testing/update_test_cache.py --skip-if-clean --suite-name "neuralese-extractor" -- C:/.venv/Scripts/python.exe -m pytest tests/test_extractor.py -q
```

---

## 17. Tools Inventory

**File:** `.copilot/skills/TOOLS_INVENTORY.md` (**local-only, gitignored**)

The tools inventory lists development tools and apps installed on the local machine so any agent can find them. Paths use dynamic folder matching so they remain valid when version numbers change. This file is **not** committed to GitHub — it stays on the local developer PC.

**Key tools for this project:**

- **Python venv**: `C:/.venv/Scripts/python.exe` (default environment — always use this)
- **PyTorch**: CUDA-enabled for GPU acceleration
- **Transformers**: Hugging Face `transformers` library
- **Hugging Face Hub**: `huggingface_hub` for model downloads
- **bitsandbytes**: For 4-bit/8-bit quantization
- **Jupyter / JupyterLab**: For notebook development
- **Streamlit or Gradio**: For UI
- **Git**: On PATH
- **Docker**: `C:\Program Files\Docker\*` (optional, for containerized inference)

When adding a new tool, record it in `TOOLS_INVENTORY.md` with a dynamic path pattern and update this section.

---

## 18. Architecture Markdown (AMD) — Canonical Structural Specification

**File:** `ARCHITECTURE.md` (repository root)

The AMD is the single source of truth for the project's internal structural mechanics — how code is organized into files, module boundaries, components, interfaces, data models, and API design. It must be kept updated with every edit, new module, or function.

### AMD Maintenance Rules (MANDATORY)

1. **Update on every change:** Any modification to extractor, SAE, translator, version adapter, notebook, model config, or script MUST be reflected in `ARCHITECTURE.md`.
2. **Single source of truth:** `ARCHITECTURE.md` is the canonical architecture document. All other documentation that overlaps with it must reference it, not duplicate it.
3. **Agent-readable:** Written for both human developers and AI agents. Clear file paths, module maps, data flow diagrams, and API endpoint tables.
4. **Versioned:** AMD version matches the `VERSION` file.
5. **No data loss:** When merging overlapping documentation into AMD, preserve all details — archive the redundant files rather than deleting content.

### Documentation Consolidation

The following documentation areas are consolidated into `ARCHITECTURE.md`:

- Neuralese extraction pipeline & data flow
- SAE feature decomposition architecture
- Neuralese → English translation architecture
- Version adaptation & feature alignment
- Directory structure & file map
- Deployment architecture & modes (free GPU, local inference)
- Testing strategy summary
- Development conventions & file size guidelines

Redundant documentation files have been archived (see `docs/ARCHIVED/` or moved to `plans/` for historical reference).

---

## 19. Multi-Agent Coordination & Conversation Transcripts (MANDATORY)

For multi-agent coordination, debugging, audit trails, and context handoff between AI agents:

- **Antigravity App Data Directory**: `C:\Users\ezixen\.gemini\antigravity`
- **Active Conversation ID**: `<conversation-id>`
- **Full Chat History & Transcript Directory**:
  - Path: `C:\Users\ezixen\.gemini\antigravity\brain\<conversation-id>\.system_generated\logs\`
  - Compact transcript: `transcript.jsonl`
  - Full transcript (untruncated tool calls, thoughts, and outputs): `transcript_full.jsonl`
- **Conversation Storage Pattern**:
  - Generic template: `<appDataDir>\brain\<conversation-id>\.system_generated\logs\transcript.jsonl`
  - Global brain root: `C:\Users\ezixen\.gemini\antigravity\brain\`

### Usage for Incoming Agents:

- Start with `transcript.jsonl` (compact JSONL lines) to inspect prior agent actions, test runs, decisions, and system events.
- When a step contains `truncated_fields`, read the corresponding line in `transcript_full.jsonl` for full contents, thinking, and tool calls.
- Subagent interactions can be searched by grepping for `invoke_subagent` in `transcript.jsonl`.
- Link conversations using `[<label>](conversation://<conversation-id>)`.