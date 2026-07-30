# 🔮 skillforge

> **The universal skill packaging system for AI agents.**  
> Compress, ship, and activate Python environments as self-contained SKILL.md bundles.

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![SKILL.md](https://img.shields.io/badge/SKILL.md-v3.0-purple)](https://github.com/402md/skillmd)
[![MCP](https://img.shields.io/badge/MCP-compatible-orange)](https://modelcontextprotocol.io)
[![Exa](https://img.shields.io/badge/Exa-powered-black)](https://exa.ai)

---

## ✨ What is skillforge?

**skillforge** converts any Python virtual environment into a portable, compressed SKILL.md bundle that any AI agent can discover, understand, and activate — no manual setup required.

```bash
# One command to package your entire environment
python3 -m skillforge package ./my-project
# → my-project.skill.zip (contains venv + SKILL.md + metadata)

# One command to activate in any agent
python3 -m skillforge activate my-project.skill.zip
# → venv restored, dependencies installed, SKILL.md parsed
```

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| **zipfs Compression** | Environments compressed to ~15% original size |
| **Auto-Dependency Resolution** | Detects and installs missing packages on activation |
| **SKILL.md Generation** | Auto-generates compliant SKILL.md v3.0 specs |
| **Multi-Source Search** | Routes searches across Exa, GitHub, Alibaba CDN, DDG |
| **Syntax Auto-Fix** | Built-in linting for agent-generated code |
| **Module Auto-Install** | Catches `ModuleNotFoundError` and fixes it |
| **Permission Bruteforce** | Auto-fixes KasmVNC/s6 permission issues |
| **Benchmark Suite** | Compares search sources, finds fastest route |

---

## 📦 Installation

```bash
pip install skillforge
```

Or clone and install:

```bash
git clone https://github.com/toxicwind/skillforge.git
cd skillforge
pip install -e .
```

---

## 🛠️ Quick Start

### Package an environment

```bash
# From any project with a venv
python3 -m skillforge package ./my-project --output my-project.skill.zip

# The output contains:
# ├── SKILL.md          # Agent-readable spec
# ├── venv/             # Compressed virtual environment
# ├── meta.json         # Package metadata
# └── manifest.txt      # Dependency lock file
```

### Activate in an agent

```python
import skillforge

# Auto-detects, extracts, and activates
env = skillforge.activate("my-project.skill.zip")
env.run("python -c 'import my_package; my_package.run()'")
```

---

## 🔍 Universal Search Fuzzer

skillforge includes a multi-source search router that always picks the fastest source:

```python
from skillforge.search import UniversalFuzzer

fuzz = UniversalFuzzer()
results = fuzz.route_search(
    "Wii homebrew obscure forks",
    prefer="fastest"  # Auto-routes: GitHub API → Alibaba → DDG → Exa
)
```

| Source | Avg Latency | Cost | Best For |
|--------|-------------|------|----------|
| GitHub API | ~200ms | Free | Code repos |
| Alibaba CDN | ~400ms | Free | General web |
| DDG/kimi | ~600ms | Free | Privacy search |
| Exa | ~800ms | $0.007/query | Deep semantic |

---

## 🧪 IPython Auto-Hook

Drop this into any IPython session for auto-fix magic:

```python
import skillforge.ipython_hook
# Now every cell gets:
# - SyntaxError auto-fix
# - ModuleNotFoundError auto-install
# - Per-line benchmark tracking
```

---

## 🔐 Permission Bruteforcer

For KasmVNC/s6 environments:

```bash
python3 -m skillforge.perms --fix-all
# Auto-detects environment and applies correct permission patterns
```

---

## 📊 Benchmarks

Run the full benchmark suite:

```bash
python3 -m skillforge.bench --query "Wii homebrew" --iter 5
```

Sample results:
```
Source          Avg ms    Status
------          ------    ------
github_api       187.3    OK (5/5)
alibaba_cdn      412.1    OK (5/5)
kimi_ddg         598.4    OK (5/5)
exa              823.7    OK (5/5)
```

---

## 🏗️ Architecture

```
skillforge/
├── core/
│   ├── packager.py      # zipfs compression
│   ├── activator.py     # Environment restoration
│   └── manifest.py      # Dependency locking
├── search/
│   ├── fuzzer.py        # Universal search router
│   ├── github.py        # GitHub API client
│   └── exa.py           # Exa MCP integration
├── hooks/
│   ├── ipython.py       # Auto-fix hooks
│   └── syntax.py        # Syntax error corrector
├── perms/
│   └── kasm.py          # Permission bruteforcer
└── bench/
    └── master.py        # Benchmark suite
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/amazing-thing`
3. Commit: `git commit -m "Add amazing thing"`
4. Push: `git push origin feature/amazing-thing`
5. Open a PR

---

## 📜 License

MIT License — see [LICENSE](LICENSE)

---

## 🙏 Acknowledgments

- [Exa](https://exa.ai) for semantic search
- [402md/skillmd](https://github.com/402md/skillmd) for SKILL.md spec
- [Anthropics](https://github.com/anthropics/skills) for skill-creator

---

> *"Skills are the new packages."* — skillforge
