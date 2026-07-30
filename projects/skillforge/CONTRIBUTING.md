# Contributing to skillforge

## Development Setup

```bash
git clone https://github.com/toxicwind/skillforge.git
cd skillforge
python3 -m venv venv
source venv/bin/activate
pip install -e .
pip install -r requirements-dev.txt
```

## Code Style

- Black formatter (line length 120)
- Type hints encouraged
- Docstrings for all public APIs

## Testing

```bash
pytest
```

## Pull Request Process

1. Fork and branch
2. Add tests for new features
3. Ensure CI passes
4. Request review
