# Contributing

Issues and PRs welcome. A few notes:

- This is a thin client — new methods should map directly to a real endpoint in
  [`/docs/api-reference`](https://scrynum.com/docs/api-reference). If you're adding
  one, please link the relevant docs section in your PR description.
- Keep `requests` as the only runtime dependency.
- Run `pytest` and `ruff check src tests` before opening a PR — CI runs both.
- Tests use the [`responses`](https://github.com/getsentry/responses) library to
  mock HTTP; don't add tests that call the live API.

```bash
pip install -e ".[dev]"
pytest
ruff check src tests
```
