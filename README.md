# scrynum-sdk

[![CI](https://github.com/scrynum/scrynum-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/scrynum/scrynum-sdk/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/scrynum-sdk.svg)](https://pypi.org/project/scrynum-sdk/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Official Python client for the [Scrynum](https://scrynum.com) domain intelligence API —
domain lookups, filtered search, aggregations, and bulk dataset exports over 670M+ domains.

```bash
pip install scrynum-sdk
```

Get a free API key at [scrynum.com/signup-free](https://scrynum.com/signup-free) (no card required).

```python
from scrynum import ScrynumClient

client = ScrynumClient(api_key="sk_live_...")

client.domain_lookup("example.com")
client.search(cms="WordPress", geo_country="US", limit=50)
client.agg("cms", top=10)

job = client.export_create(filter={"zone": "com"}, format="csv", max_rows=10000)
client.export_status(job["job_id"])
client.export_download(job["job_id"], dest_path="export.csv")
```

Full API reference: [scrynum.com/docs/api-reference](https://scrynum.com/docs/api-reference).

## Errors

All API errors raise a subclass of `scrynum.ScrynumError` (`.status_code`, `.body`):
`AuthenticationError` (401), `PaymentRequiredError` (402, carries `.balance_micros`/`.bonus_micros`),
`ForbiddenError` (403, plan limits), `NotFoundError` (404), `ValidationError` (400).

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
