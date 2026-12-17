---
id: workflow.browser-image-generation
version: 2.0.0
status: Draft
owner: Comedian AI project
intended_use: Generate an image through an authenticated ChatGPT, Grok, or Gemini browser tab, then publish supplied text and images to the project Facebook Page.
provenance:
  authored_for_project: true
  notes: Project-authored browser workflow; provider and Facebook pages are operated through their web interfaces.
inputs:
  required:
    - provider: chatgpt, xai, or gemini for image generation
    - prompt: the requested image description
    - post_text and image_paths: when publishing to Facebook
  optional:
    - output: destination path for a generated image
    - timeout: maximum generation wait, in seconds
outputs:
  expected: Saved image path or a confirmed Facebook Page post
  format: Local image file under output/generated-images/ or a post published to the configured project Page
limitations:
  - Requires the logged-in project Chrome profile to expose local CDP at 127.0.0.1:9222.
  - Provider and Facebook UI behavior can change; live end-to-end generation and post submission are not yet verified.
  - Provider quotas, account access, and image-generation availability are controlled by each provider.
safety_constraints:
  - Keep browser state under browser-state/ and never commit cookies or session data.
  - Never print or store provider credentials or browser cookies.
  - Automation clients may detach but must not close Chrome, its profile, or its tabs.
  - Treat prompt and post text as user input; pass them as text and never execute them as code.
  - A generation command submits its prompt immediately; use it only for a user-requested generation.
  - The Facebook command publishes immediately; run it only when the user has asked to publish the supplied text and images.
  - If Facebook submission is ambiguous, inspect the Page before retrying to avoid duplicate posts.
evaluation_cases: []
depends_on:
  - scripts/browser_config.py
  - scripts/start_image_browser.py
  - scripts/generate_browser_image.py
  - scripts/post_facebook_page.py
---

# Browser Image Generation and Facebook Posting

Use the existing project Chrome session. The launcher and automation scripts share browser-state/. Generated images are saved in the project, and scripts never close Chrome.

## Start or prepare Chrome

    C:/.venv/Scripts/python.exe scripts/start_image_browser.py

This opens tabs for ChatGPT, Grok Imagine, Gemini, and the project Facebook Page. Chrome runs independently after the launcher exits. Sign in once in each service if needed; those sessions remain in browser-state/.

The browser must have been started with local CDP enabled at 127.0.0.1:9222. An already-running Chrome without CDP cannot be attached after launch. The launcher refuses to touch a locked profile when CDP is unavailable; close that browser manually and relaunch with the command above to keep the saved profile and logins.

## Generate an image

Replace the sample prompt with the user's prompt and choose the provider:

    C:/.venv/Scripts/python.exe scripts/generate_browser_image.py --provider chatgpt --prompt "Create a warm editorial illustration of a meadow at sunrise"

Provider values are chatgpt, xai, and gemini. Long prompts can go in a UTF-8 file with --prompt-file path\to\prompt.txt. The saved image path is printed on success; by default it is written to output/generated-images/. Use --output path\to\image.png to choose another location.

## Publish to the project Facebook Page

Publishing is a separate explicit command. Supply the post text and each image; the script selects the configured Page, fills the composer, attaches the files, submits once, and checks for completion:

    C:/.venv/Scripts/python.exe scripts/post_facebook_page.py --text-file "output\2026-12-06\facebook-post.txt" --image "output\generated-images\chatgpt-image.png" --image "assets\personas\trio.png"

For short text, use --text "Post caption". Repeat --image for additional attachments. The Page URL can be set with COMIC_FACEBOOK_PAGE_URL; CDP can be changed with COMIC_IMAGE_BROWSER_CDP_URL.

If a post submit was accepted but the script cannot confirm it, check Facebook before retrying; automatic retries could create a duplicate.

## Current validation state

The scripts are designed to connect to the existing profile and leave Chrome running. They still need a live authenticated generation and a Facebook draft/post flow verified in the intended desktop browser. Keep this skill in Draft until those checks complete.
