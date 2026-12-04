# scrynum-sdk

Official Python client for the [Scrynum](https://scrynum.com) domain intelligence API.

```bash
pip install scrynum-sdk
```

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
