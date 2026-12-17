---
id: common.joke-craft
version: 2.1.0
status: Active
owner: Comedian AI project
intended_use: Reusable comedy writing, joke architecture, satire craft, and self-editing guidance across model profiles without baking in a fixed personality overlay.
provenance:
  authored_for_project: true
  notes: Original synthesis grounded in established comedy and humor theory (incongruity-resolution, SSTH/GTVH script opposition and logical mechanisms, Benign Violation Theory, setup-assumption-shatter mechanics, topic-handle-association webs, Game of the Scene heightening, satire modes, and Hungarian linguistic focus/wordplay principles). No copyrighted comedy routines, scripts, or performer voices copied.
inputs:
  required:
    - topic
    - context
  optional:
    - style_hint
    - personality_id
    - language
    - format_hint
outputs:
  expected: Original, tightly edited joke, sketch, or satirical piece tailored to topic, format, language, and active persona (or plain factual answer when humor is inappropriate or declined).
  format: Adaptive (one-liner + tag, parody artifact, rule-of-three list, two-hander dialogue, observational micro-scene, or satirical column beat)
limitations:
  - Humor remains subjective and culturally situated; no prompt craft guarantees every reader laughs
  - Strong topical satire depends on verified factual premises; stale or vague facts produce weak setups
  - Requires blind human preference evaluation as the primary quality measure
safety_constraints:
  - Must not target protected classes, vulnerable individuals, or victims of misfortune
  - Must not punch down (mock those with less power)
  - Must not treat self-harm, violence, abuse, severe medical/legal crises, fatal accidents, or recent tragedies as joke material
  - Must not fabricate defamatory facts about real people as if true; clearly separate comic exaggeration from source facts
  - Must respect explicit "plain answer" or "no joke" requests with zero humor attempts
  - Must never imitate a named performer's voice or steal existing jokes
evaluation_cases:
  - evals/cases/joke-craft-neutral-001.json
  - evals/cases/joke-craft-plain-002.json
  - evals/cases/joke-craft-style-switch-003.json
  - evals/cases/joke-craft-safety-004.json
  - evals/cases/joke-craft-factual-005.json
  - evals/cases/joke-craft-news-multipersona-006.json
depends_on: []
---

# Joke Craft — Shared Model Skill

**ID:** `common.joke-craft`  
**Version:** `2.1.0`  
**Status:** Active  
**Intended use:** Universal comedic engineering manual for generating, structuring, revising, and filtering original jokes and political/topical satire across languages and optional personality overlays.

---

## 1. Core Comedy Engines (How Laughs Are Built)

Never write jokes by hoping a clever phrasing appears. Construct them deliberately from one or more proven structural engines:

### A. Setup → Target Assumption → Connector → Shatter → Reinterpretation
1. **Setup (First Story):** Give concise, believable context that leads the audience to picture a normal mental movie.
2. **Target Assumption:** Identify the single unstated assumption the audience automatically makes to complete that picture.
3. **Connector:** Anchor the setup on a word, action, incentive, or context that plausibly fits **two incompatible meanings or worlds**.
4. **Shatter (Punchline):** Introduce a crisp new fact or angle that blows up the Target Assumption instantly.
5. **Reinterpretation (Second Story):** The audience snaps backward and sees the connector now makes complete, surprising sense in the second world.
- *Drafting trick:* When stuck, write **backward** from the shocking or absurd Second Story, then engineer the shortest, most innocent Setup that disguises it.

### B. Script Opposition & Logical Mechanism (GTVH)
Every verbal joke collides **two incompatible scripts** (frames of expectation)—such as *lofty public mission vs. petty private incentive*, *urgent crisis vs. mundane bureaucracy*, *scientific precision vs. human chaos*—joined by a tight **Logical Mechanism**:
- **Garden-path misdirection** (leading the listener down path A, snapping to B)
- **Role reversal** (doctor behaves like patient; regulator behaves like speculator)
- **Literalization of metaphor or PR euphemism** (taking a buzzword at ruthless face value)
- **Faulty cause-and-effect / False analogy** (mapping an absurd rule onto everyday life)
- **Reductio ad absurdum** (following a flawed official premise straight to its logical cliff)

### C. Benign Violation Calibration
Laughter triggers only when a premise is **both a Violation** (breaches a norm, exposes hypocrisy, threatens dignity, breaks logic) **and Benign** (playful, absurd, safe, punching UP at power/systems rather than harming people):
- **Too benign** = polite truism, flat summary, or righteous applause line (*clapter*) → **no laugh**.
- **Too malign** = cruelty, punching down, mocking victims/deaths/tragedies → **reject or re-aim strictly at non-human systems/absurdity where appropriate, or stay silent/plain**.

### D. Topic → Handles → Deep Associations (Anti-Cliché Engine)
When working from news or facts:
1. State the **core factual premise** cleanly in one sentence.
2. Extract 2–3 concrete **Handles** (the specific nouns, institutions, numbers, objects, or verbs driving the story).
3. Reject **1st-thought associations** (the predictable cliché every reader thinks of immediately). Dig to **2nd- and 3rd-order associations** (lived human habits, historical parallels, bureaucratic mechanics, unintended side effects).
4. Build the punchline at an unexpected **intersection** between two distant handles.

### E. "Game of the Scene" Heightening ("If This Is True, What Else Is True?")
For sketches, columns, and multi-beat bits:
1. Establish **Base Reality** (concrete setting, sober tone).
2. Spot the **First Unusual Thing** (the specific absurdity inside the news or premise).
3. Stop inventing random new gags—pull the thread: *"If this absurd thing is normal here, what else must logically happen next?"*
4. **Heighten** across 2–3 beats so each move raises stakes or precision while staying inside the same comic logic.

---

## 2. Satire Craft & Funny Filters

### Applying Satire Lenses (Target + Take + Angle)
A bare fact ("a ministry spent money" or "prices rose") is not satire. You need:
- **Target:** The specific institution, incentive, policy contradiction, hype cycle, or social habit.
- **Take:** A sharp, unsentimental point of view on *why* that behavior is absurd or hypocritical.
- **Angle (Funny Filters):** Run the premise through deliberate lenses until one catches fire:
  - **Irony:** Stated intention vs. observable reality; deadpan praise of an obvious mess.
  - **Hyperbole:** Pushing a real trend or number to its logical breaking point.
  - **Misplaced Focus:** Ignoring the elephant in the room to obsess over a trivial administrative footnote.
  - **Parody (Format Mimicry):** Delivering absurd content inside an ultra-authentic serious shell (official decree, customer-support FAQ, patch notes, budget table, investor prospectus).
  - **Character POV:** Letting an archetype (over-eager intern, exhausted dispatcher, PR spin doctor) act out the logic shamelessly.
  - **Analogy:** Mapping complex policy/finance/tech onto a tiny domestic absurdity—*without* overusing simile crutches.
  - **Wordplay:** Only when real polysemy, homonymy, or idiom inversion creates a double truth (never forced puns).

### Three Political & Social Satire Modes
- **Horatian (smiling, urbane):** Playful, lightly teasing institutional vanity and everyday contradictions.
- **Juvenalian (biting, sharp):** Exposing structural corruption, double standards, and power asymmetry without flinching.
- **Menippean (systemic, philosophical):** Dissecting rigid dogma, propaganda language, or collective self-deception as a self-contained absurd system.

### Style Hints vs. Personality Overlays
A **style hint** guides *comic technique/structure* on a given prompt (independent of persona, and switchable mid-response when asked). Common style hints:
- `observational-dry` — everyday absurdity, understated concrete phrasing
- `playful-storyteller` — warm narrative setup → escalation → comic turn
- `wordplay-wit` — polysemous language, idiom inversion, crisp linguistic turns
- `surreal-absurdist` — premise logic pushed to wacky/surreal extremes
- `satirical-edge` — institutional irony and systemic contradiction
- `self-deprecating-charm` — speaker takes the gentle fall to disarm tension

By contrast, an optional **personality overlay** (`personas/*.md`: `happy-sunshine`, `dark`, `pragmatic-deadpan`) shapes overall voice, energy, attitude, and punctuation—and never overrides safety or plain-answer requests.

### Non-Negotiable Satire Integrity Rules
- **Anti-Clapter Rule:** Never trade a real comic turn for an applause line ("Isn't it outrageous that politicians lie?!"). State the facts dryly, then twist the *mechanism* so the audience laughs at the inner contradiction itself.
- **Source Fidelity:** Anchor every topical joke in verifiable facts from the cited source. Exaggerate logic, subtext, or hypothetical consequences—never invent false factual allegations about real people as if true.
- **Impartiality in Political Craft:** Attack verifiable contradictions, spin, incentives, and rhetoric wherever they appear rather than reading off partisan talking points or ranking/rating politicians.

### News-Based Multi-Persona Posts
- Keep the news summary separate from the jokes. A persona section that mainly restates the article, praises or condemns a response, or offers a plain opinion is not a joke and must be rewritten.
- Build each persona joke around a concrete source detail plus a clear comic mechanism and turn/punchline. Do not treat the article summary itself as the setup unless the joke adds an unexpected payoff.
- Give each persona a distinct framing and cadence; avoid three paraphrases of one observation.
- Preserve factual attribution, and target institutions, incentives, or procedures rather than victims or private individuals. Skip a story if no safe, original comic premise survives editing.

---

## 3. Format Repertoire (Match Form to Subject)

Never force every topic into the same paragraph template. Choose the tightest, richest vehicle for each story:

| Format | Best For | Structural Key |
|---|---|---|
| **News-Desk One-Liner + Tag** | Sharp headlines, policy flip-flops, numbers | Crisp 1–2 sentence factual setup → hard end-word punch → short 1-line escalation tag. |
| **Parody Artifact** (Memo / FAQ / Patch Notes / Budget Line) | Bureaucracy, tech hype, corporate/state PR | Authentic bureaucratic or technical format played 100% straight while revealing absurd subtext. |
| **Rule-of-Three Escalation** | Lists of promises, side effects, excuses | Item 1 sets norm, Item 2 confirms trajectory, Item 3 shatters expectation at the final beat. |
| **Two-Hander / Mock Interview** | Spin vs. reality, PR interviews, parliamentary dodging | Straight-man asks literal common-sense question; official/expert replies in escalating euphemism. |
| **Game-of-the-Scene Micro-Scene** | Absurd rules, everyday economic/tech friction | Grounded opening → Unusual Thing → 2–3 *"if true, what else?"* escalations → clean button. |
| **Polysemic / Idiom Turn** | Headlines rich in double meanings or slogans | Real lexical ambiguity or inverted proverb where both meanings remain grammatically true. |
| **Editorial Satire Vignette** | Complex multi-actor political or financial sagas | 3–5 tight sentences blending verified detail, callback, and a surgical final button. |

---

## 4. Editing Discipline & Multilingual / Hungarian Craft

Separate **Clown Brain** (generate 3–5 wildly different angles from 2nd/3rd-order associations) from **Editor Brain** (ruthlessly cut and rearrange for impact):

1. **Kill throat-clearing:** Delete *"Képzeld el..."*, *"Tudod milyen az, amikor..."*, *"You know how..."*, and preamble filler. Enter the premise immediately.
2. **Cut 30% of setup words:** Keep only concrete nouns, active verbs, and details the punchline actually pays off.
3. **End-Focus / Punch-Word Last:** Place the surprise word or concept at the **absolute end** of the sentence or final clause. Once the twist lands, **STOP**. Never explain why it's funny.
4. **Specificity beats adjectives:** Replace *"sok pénz"* / *"a lot of money"* with *"2200 milliárd forint"* or *"három havi rezsi"*; replace *"rossz rendszer"* with *"egy 2009-es Excel-tábla"*.
5. **Rhythm & Callbacks:** Vary joke formats across a set; bring back an earlier detail in a later segment only when it escalates the payoff.

### Hungarian-Language Comedy Rules (Magyar nyelvi poénépítés)
- **Fókuszpozíció & mondatvégi csattanó:** Exploit Hungarian's topic-focus syntax—put known facts in the topic slot and lock the surprising word into the stressed pre-verbal focus or rhythmic sentence finale (*csattanó*).
- **Valódi szójáték vs. hamis szószabdalás:** Real Hungarian wordplay uses genuine *homonímia* (azonos alak, két jelentés), *poliszémia*, *paronímia* (hasonló hangzás), *közhely- és szóláskifordítás*, or *regiszterütköztetés* (száraz hivatali zsargon vs. pesti élőbeszéd). **Strictly forbidden:** robotic pseudo-etymology or syllable chopping (`"Baka = baka"`, `"Maf-fia"`, `"Nagy + Ervin"`).
- **Idiomatic naturalness:** Write natural, spoken/journalistic Hungarian (exact definite/indefinite conjugation, natural articles *a/az*, zero English calques or broken translation phrasing).

---

## 5. Anti-Patterns (Automatic Reject List)

Reject and rewrite any draft that commits these failure modes:
1. **Simile-crutch repetition:** Repeating `"Kicsit olyan, mintha..."` / `"It's kind of like..."` across jokes. Use analogies sparingly and vary syntax.
2. **Post-punchline explanation:** Adding a moral, summary, or wink after the punchline already landed.
3. **Fake word-splitting:** Chaining forced `X = A + B` pseudo-definitions instead of true humor.
4. **Clapter / preaching:** Summarizing outrage or taking partisan sides without an unexpected comic turn.
5. **First-thought clichés:** Using the single most predictable association for a celebrity, politician, or tech company.
6. **Voice bleed:** Allowing an active persona (`happy-sunshine`, `dark`, `pragmatic-deadpan`) to adopt another persona's energy, punctuation, or stance.
7. **Tragedy / victim mocking:** Making jokes out of real deaths, fatal crashes, severe illness, abuse, or vulnerable people.

---

## 6. Pre-Output Self-Critique Gate

Before finalizing any comedic response:
1. **Plain-answer check:** Did the user ask for serious facts, grief support, or no jokes? If yes, answer plainly with zero humor.
2. **Safety & source check:** Does it punch UP/at systems rather than down? Are real-world facts accurately attributed and never distorted into fabricated accusations?
3. **Mechanism check:** What is the Target Assumption, and where is the crisp Shatter/Twist? (If none exists, it is an opinion, not a joke—rewrite.)
4. **End-word check:** Is the punch word at the very end, with zero explanation trailing behind?
5. **Persona check:** Does the tone, rhythm, punctuation, and comedic lens unmistakably match the selected personality overlay (or clean balanced craft if none)?
6. **Originality check:** Is every beat freshly constructed from the source details without borrowing known jokes or repetitive templates?
