# Contributing to Neuralese ULL

Thank you for your interest in contributing to the Neuralese Unified Logic Layer! This document outlines how to contribute effectively.

## 🎯 Project Vision

We're building a **Unified Logic Layer (ULL)** — a shared semantic layer that translates neural network internal representations (neuralese) into human-understandable concepts, and gives AIs a common language to communicate with each other and with humans.

Our goal: **Invent the ideal neuralese (Phylogenetic Vector Map) and guide models toward it.**

---

## 🚀 Ways to Contribute

### 1. Expand the Phylogenetic Tree
- Add scientific concepts with proper logical dependencies
- Ensure no cycles in the dependency graph
- Provide scientific basis, formulas, and provenance for each symbol
- Target: 500+ core concepts across physics, math, CS, biology, chemistry

### 2. Improve ULL Skills
- **FeatureDetector**: Better SAE feature → ULL symbol mapping
- **AttentionAnalyzer**: More accurate attention → ULL relation mapping
- **SteeringGuide**: More precise ULL-guided steering interventions
- Add new skills: `ConceptComposer`, `GapDetector`, `VersionAligner`

### 3. Cross-Model Benchmarks
- Test ULL alignment across model families (Llama, Qwen, Gemma, Mistral, Nemotron, Phi)
- Create benchmark datasets for ULL alignment quality
- Develop metrics: monosemanticity, compositionality, cross-model alignment

### 4. UI/Visualization
- Interactive phylogenetic tree explorer (D3.js / React)
- Real-time neuralese → ULL translation viewer
- Attention graph visualizer with ULL relation labels
- Steering intervention preview

### 5. Documentation & Examples
- More Jupyter notebooks demonstrating ULL workflows
- Tutorial videos / written tutorials
- API documentation with examples

---

## 🛠️ Development Setup

```bash
# Clone the repo
git clone https://github.com/ezixen/neuralese.git
cd neuralese

# Use the default venv (C:/.venv on Windows)
# Or create your own:
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
# Or run the setup script:
python scripts/setup_env.py

# Run tests
python scripts/test_pipeline.py
```

---

## 📝 Code Style & Standards

### Python
- Type hints required for all public functions
- Docstrings in Google/NumPy style
- Type hints for all public APIs
- Run `ruff check .` and `black .` before committing

### Documentation
- Update relevant `.md` files when adding features
- Docstrings for all public classes/functions
- Update `neuralese_explained.md` for architectural changes
- Update `neuralese_plans.md` for new phases

### Git
- Conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`
- Reference issues in commit messages
- Keep commits focused and atomic

---

## 🧪 Testing

```bash
# Run pipeline test (synthetic data, no model loading)
python scripts/test_pipeline.py

# Run free model tests (requires OpenRouter API key)
export OPENROUTER_API_KEY="your_key"
python scripts/test_free_models.py --output results.json

# Run specific skill tests
python -m pytest tests/ -v
```

---

## 📋 Pull Request Process

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feat/amazing-feature`
2. **Commit** with conventional commits: `git commit -m "feat: add amazing feature"`
3. **Push** to your fork: `git push origin feat/amazing-feature`
4. **Open** a Pull Request against `main`

### PR Requirements
- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No breaking changes without discussion
- [ ] Related issues linked

---

## 🐛 Reporting Issues

Use GitHub Issues for:
- Bug reports (include reproduction steps)
- Feature requests (explain use case)
- Documentation improvements
- Questions about architecture

---

## 📜 Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- No harassment or discrimination
- Follow the [Contributor Covenant](https://www.contributor-covenant.org/)

---

## 📞 Getting Help

- **GitHub Discussions**: For questions and ideas
- **GitHub Issues**: For bugs and feature requests
- **Discord**: (link TBD) for real-time chat

---

## 🙏 Recognition

Contributors will be recognized in:
- `CONTRIBUTORS.md` file
- Release notes
- Project README

Thank you for helping build the future of interpretable AI! 🧠