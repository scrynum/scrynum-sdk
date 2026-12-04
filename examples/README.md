# Examples

Each notebook corresponds 1:1 to an example on [scrynum.com/docs/examples](https://scrynum.com/docs/examples)
and was run end-to-end against the live API before being committed.

- [`01_domain_lookup.ipynb`](01_domain_lookup.ipynb) — full record for one domain
- [`02_filtered_search.ipynb`](02_filtered_search.ipynb) — search by CMS/country/etc., with the `match` gotcha explained
- [`03_batch_lookup.ipynb`](03_batch_lookup.ipynb) — look up several domains in one call
- [`04_bulk_export.ipynb`](04_bulk_export.ipynb) — create an export, poll it, download the CSV

All of them read your key from `SCRYNUM_API_KEY`:

```bash
export SCRYNUM_API_KEY=sk_live_...   # get one free at https://scrynum.com/signup-free
jupyter notebook
```
