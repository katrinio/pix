# Contributing

Keep changes to PIX small and focused.

## Setup

```bash
poetry install
```

## Before a PR

```bash
poetry run pytest
```

The tests run in CI on every pull request.

## Style

- Keep business logic in `src/`, not in scripts.
- Add type hints to new code.
- Add tests for new modules and non-trivial logic.

## PR

- Keep the change small and focused.
- Use conventional commit prefixes such as `fix:` and `feat:`.
