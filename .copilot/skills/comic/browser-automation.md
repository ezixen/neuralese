---
id: comic.browser-automation
version: 1.0.0
status: Active
owner: Comedian AI project
intended_use: Reference guide for persistent browser automation via CDP — starting the browser, generating images, and posting to Facebook Page.
provenance:
  authored_for_project: true
inputs:
  required: []
  optional: []
outputs:
  expected: Documented workflow for browser automation
  format: Markdown
limitations:
  - Requires Chrome with remote debugging on port 9222
  - Requires logged-in sessions in browser-state/
  - Only one process can use the browser-state profile at a time
safety_constraints:
  - Never close the persistent browser unless login state can be sacrificed
  - Never run two automation scripts simultaneously against the same profile
  - Delete one-time posting scripts after use
evaluation_cases: []
depends_on: []
---

# Browser Automation Skill

This skill documents how to use the persistent Chromium browser for CDP-based automation (Facebook posting, image generation, etc.).

## Setup

### 1. Start the persistent browser

```powershell
C:/.venv/Scripts/python.exe scripts/start_image_browser.py
```

This launches standard Chrome when available, falling back to Canary, with:
- User data in `browser-state/` (login cookies persist across restarts)
- Remote debugging on `http://127.0.0.1:9222`
- Tabs for ChatGPT, Gemini, and Facebook

Leave this running in a separate terminal. Do not close it.

Set `COMIC_BROWSER_EXECUTABLE` if you need to choose a different Chrome executable. The launcher tries to keep the browser independent of short-lived Windows process jobs; if a managed terminal still closes the browser, start it from an interactive PowerShell terminal and leave the terminal open during automation.

### 2. Verify CDP is reachable

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 5
```

### 3. Check login status

```powershell
C:/.venv/Scripts/python.exe scripts/cdp_client.py
```

## Generate an Image

```powershell
C:/.venv/Scripts/python.exe scripts/generate_browser_image.py --provider chatgpt --prompt "Your image prompt here"
```

Supported providers: `chatgpt`, `openai`, `xai`, `grok`, `gemini`, `google`

## Post to Facebook Page

```powershell
C:/.venv/Scripts/python.exe scripts/post_facebook_page.py --text-file output\post.txt
```

Images are optional; repeat `--image path\to\image.png` when attachments are wanted. The publisher checks Page content outside the composer for the post's opening text or source URL and refuses to alter an existing draft. It supports Facebook's intermediate **Next** step before clicking **Post** once. If confirmation is ambiguous after the click, inspect Facebook before any retry.

## Prepare and Publish News Jokes

The news-joke command reads `news\<date>\jokes.md` and extracts one selected story and its three persona drafts. It does not choose an AI provider or autonomously discover/write news; those remain separate product decisions.

```powershell
C:/.venv/Scripts/python.exe scripts/post_todays_jokes_template.py --date 2026-12-06 --list
C:/.venv/Scripts/python.exe scripts/post_todays_jokes_template.py --date 2026-12-06 --item I
```

The second command is a local preview only. Review the rendered content and joke quality against `docs/facebook-post-format.md`, then explicitly publish once:

```powershell
C:/.venv/Scripts/python.exe scripts/post_todays_jokes_template.py --date 2026-12-06 --item I --publish
```

Never rerun after an ambiguous submit result until the Page has been inspected.

## Important Notes

- **Never close the persistent browser** unless you want to lose login state.
- The `browser-state/` directory is gitignored — it contains cookies and session data.
- Only one process can use the `browser-state/` profile at a time.
- Each script disconnects its CDP client when done but does NOT close the browser.
- Do not retry an ambiguous publish result until the Page has been inspected; the publisher may have submitted successfully even when confirmation failed.
