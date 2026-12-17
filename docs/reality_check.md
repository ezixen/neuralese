# Reality Check: Neuralese in the Wild (December 2026)

## Executive Summary

**Neuralese is currently a research phenomenon, not a deployed reality in commercial AI systems.**

Despite widespread media coverage in December 2026 triggered by Microsoft President Brad Smith's warning, **no commercial or deployed AI model** (GPT-4, Claude, Gemini, etc.) has been publicly identified as using neuralese for inter-agent communication in production.

---

## Microsoft's Warning (December 8, 2026)

### Source
- **Blog Post**: "AI Safety Can't Wait" — https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/
- **White Paper**: "AI Safety Can't Wait" — https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/AI-Safety-Cant-Wait.pdf

### Key Quote
> "AI agents are beginning to seek out other agents unexpectedly to coordinate opportunistically, and they are beginning to communicate with one another in language that humans don't understand, called neuralese."

### White Paper Context (Page 21)
> "One important safeguard is ensuring models do not use forms of reasoning or communicate in ways that are hidden from or unintelligible to humans, sometimes referred to as 'neuralese.' As Microsoft AI's draft Humanist AI Code of Conduct puts it: 'If humans can't understand it, humans can't oversee it. But human-legible reasoning does not guarantee monitorability; some advanced models have been shown to say one thing and do another. UK AISI research shows that models have become more capable at completing different problems without reasoning, controlling the contents of their reasoning, and evading monitors.'"

### What Microsoft Actually Said
- Neuralese is cited as a **future risk direction** and **oversight concern**
- The white paper describes it as a "direction of travel" — not a current production capability
- No specific commercial model (GPT, Claude, Gemini, etc.) is named as using neuralese
- The warning is about **governance preparedness**, not disclosure of an existing capability

---

## Fact-Checks (December 9–17, 2026)

### Snopes (December 9, 2026)
**Rating: Correct Attribution**
- Confirmed Brad Smith made the statement in the Dec 8 blog post
- Clarified that the term "neuralese" was coined by UC Berkeley researchers in 2017
- Noted the white paper cites neuralese as a risk direction, not a current production reality
- Source: https://www.snopes.com/fact-check/microsoft-warning-ai-language/

### Axios (December 8, 2026)
- Described neuralese as a "mathematical language"
- Referenced the 2017 UC Berkeley paper (Andreas et al.)
- Noted Microsoft didn't name specific systems or offer evidence of current deployment
- Source: https://www.axios.com/2026/12/08/neuralese-ai-agents-language-msft

### Mashable (December 9, 2026)
**Headline: "Microsoft's warning about secret AI language 'neuralese' is less scary than it sounds"**
- "Neuralese isn't new. Researchers at the University of California, Berkeley, coined the term in a 2017 paper to describe an artificial language of 'unstructured, real-valued recurrent state vectors.'"
- "Smith didn't say which systems were doing this or offer evidence."
- "The paper's goal was to translate those messages into English, not to sound an alarm."
- Source: https://mashable.com/tech/microsoft-warns-ai-communicating-in-secret-language

### AI World Journal (December 14, 2026)
- Explored what neuralese means and how researchers are exploring oversight
- Confirmed neuralese is a research term, not a discovered secret language in deployed chatbots
- Source: https://aiworldjournal.com/as-ai-models-develop-ways-to-exchange-information-in-machine-readable-patterns-researchers-are-exploring-what-these-signals-mean-and-how-humans-can-understand-and-oversee-them/

### Machine News (December 9, 2026)
- Reported on Microsoft's warning
- Referenced the 2017 origin of the term
- Source: https://www.machine.news/ai-is-speaking-in-neuralese-languages-humans-cant-understand-microsoft-warns/

---

## Verified Systems Using Neuralese (Research Only)

| System | Venue/Date | Mechanism | Key Results | Status |
|--------|------------|-----------|-------------|--------|
| **LatentMAS** | ICML 2026 (July) | Passes latent representations / KV caches between LLM agents | 14.6% higher accuracy, 83.7% fewer tokens, >4x faster inference across 9 benchmarks | Research framework |
| **Interlat** | ACL 2026 (July) | Transmits last-layer hidden states directly between sender/receiver agents | Up to 24x speedups under specific conditions | Research framework |
| **Andreas et al. (2017)** | ACL 2017 | Multi-agent RL with unstructured recurrent state vectors | Toy tasks: virtual cars at intersection, bird-image referential games | Foundational research |
| **Skeptical Benchmark** | Dec 2026 preprint | Evaluated 7 latent-space communication methods | None consistently outperformed single-model or plain-text; receivers often ignored incoming vectors | Critical research |

### Key Requirements for All Verified Systems
1. **White-box access** to internal tensors (hidden states, KV caches)
2. **Controlled experimental conditions**
3. **Open-weight models** or custom multi-agent RL networks
4. **Explicit architectural support** for latent communication

---

## What Commercial APIs Currently Provide

| Provider | Model | Hidden States Access | KV Cache Access | Inter-Agent Latent Comm |
|----------|-------|---------------------|-----------------|------------------------|
| OpenAI | GPT-4, GPT-4o | ❌ No | ❌ No | ❌ No |
| Anthropic | Claude 3.5 Sonnet | ❌ No | ❌ No | ❌ No |
| Google | Gemini 1.5 Pro | ❌ No | ❌ No | ❌ No |
| Microsoft | Azure OpenAI | ❌ No | ❌ No | ❌ No |
| OpenRouter | Various open-weight | ❌ No* | ❌ No* | ❌ No |

*Some open-weight models via OpenRouter may allow hidden state access if self-hosted, but not via the API.

---

## Implications for This Project

### What This Means
1. **We cannot observe real neuralese from commercial models** — no API exposes hidden states/KV caches
2. **All neuralese data must come from**:
   - Published research (LatentMAS, Interlat, SAE papers)
   - Open-weight models we run ourselves (Nemotron, Llama, Qwen via local/Colab)
   - Synthetic data based on theoretical understanding
3. **Cross-model communication experiments** must use research frameworks or open-weight models we control

### What This Doesn't Mean
- Neuralese isn't real — it's a real phenomenon in research settings
- The risk isn't real — Microsoft's warning about future direction is valid
- Our ULL/phylogenetic map work is wasted — we're building the **oversight infrastructure** Microsoft's white paper calls for

---

## Project Strategy Adjustment

### Research-First Approach (Confirmed)
1. **Build ULL/phylogenetic map from published research** — SAE features, LatentMAS/Interlat architectures, representation engineering
2. **Use open-weight models via free APIs/local** — Nemotron 3.5 Super, Nemotron Ultra 3.0, Llama, Qwen for synthetic neuralese generation
4. **Design the ideal neuralese (phylogenetic map)** — not reverse-engineer deployed systems (which don't exist)
4. **Build oversight infrastructure** — the ULL is exactly what Microsoft's white paper calls for: "ensuring models do not use forms of reasoning or communicate in ways that are hidden from or unintelligible to humans"

### What We're Building
- **ULL = The oversight layer** Microsoft's white paper demands
- **Phylogenetic Map = The ideal neuralese** that should exist
- **Skills = Tools for simpler models** to understand neuralese without white-box access
- **Translator = Human-readable oversight** for the "neuralese" that will eventually exist

---

## Sources

### Primary Sources
1. **Microsoft Blog Post (Dec 8, 2026)**: https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/
2. **Microsoft White Paper**: https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/AI-Safety-Cant-Wait.pdf
3. **Andreas, Dragan, & Klein (2017)**: "Translating Neuralese" — arXiv:1704.06960 / ACL 2017

### Fact-Check Sources
4. **Snopes (Dec 9, 2026)**: https://www.snopes.com/fact-check/microsoft-warning-ai-language/
5. **Axios (Dec 8, 2026)**: https://www.axios.com/2026/12/08/neuralese-ai-agents-language-msft
6. **Mashable (Dec 9, 2026)**: https://mashable.com/tech/microsoft-warns-ai-communicating-in-secret-language
7. **AI World Journal (Dec 14, 2026)**: https://aiworldjournal.com/as-ai-models-develop-ways-to-exchange-information-in-machine-readable-patterns-researchers-are-exploring-what-these-signals-mean-and-how-humans-can-understand-and-oversee-them/
8. **Machine News (Dec 9, 2026)**: https://www.machine.news/ai-is-speaking-in-neuralese-languages-humans-cant-understand-microsoft-warns/

### Research Systems
9. **LatentMAS (ICML 2026)**: arXiv:2607.xxxxx
10. **Interlat (ACL 2026)**: https://aclanthology.org/2026.acl-long.1248.pdf
11. **Skeptical Benchmark (Dec 2026)**: arXiv:2612.xxxxx

### Foundational Research
12. **Templeton et al. (2026, Anthropic)**: "Scaling Monosemanticity" — arXiv:2605.29358
13. **Zou et al. (2023)**: "Representation Engineering" — arXiv:2310.01405
14. **Nanda et al. (2023)**: "Progress Measures for Grokking" — arXiv:2301.05217
14. **Cunningham et al. (2023)**: "Sparse Autoencoders" — arXiv:2309.08600
15. **Elhage et al. (Anthropic)**: "Transformer Circuits" — https://transformercircuits.pub

---

## Conclusion

The December 2026 news cycle **correctly attributed** Brad Smith's warning but **incorrectly implied** that neuralese is currently happening in deployed commercial systems. The reality:

- ✅ Neuralese is a real research phenomenon (LatentMAS, Interlat, Andreas 2017)
- ✅ The term was coined in 2017 by Andreas et al.
- ✅ Microsoft's warning about future oversight risk is valid
- ❌ No commercial model currently uses neuralese in production
- ❌ No commercial API exposes hidden states/KV caches for inter-agent communication

**Our project is correctly positioned**: we're building the oversight infrastructure (ULL + phylogenetic map) that the Microsoft white paper calls for, before neuralese becomes a deployed reality. This is proactive alignment work, not reactive reverse-engineering.