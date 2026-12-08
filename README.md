# pyffdb

Official Python client for the **Flora and Fauna Database of Bangladesh (FFDB)** public API (`https://ffdb.bd/api/health`).

Designed for biodiversity researchers, students, and data scientists with **zero-waste server behavior**:
- **Local disk caching** (`~/.cache/pyffdb` or `FFDB_CACHE_DIR`) so re-running notebook cells hits your local disk instead of the server.
- **Offline-first bulk helper (`ffdb.load_dataset()`)** powered by `/api/public/data-dump?format=json` (cached for 24 hours by default).
- **Polite client-side throttling** (max ~2.8 requests/sec) and automatic `429 Retry-After` backoff.
- **Direct external image URLs** (never routes bulk traffic through `/api/image-proxy`).
- **Distinct User-Agent** (`pyffdb/0.1.0 (+https://ffdb.bd)`).

## Installation

```bash
# Install from GitHub
pip install git+https://github.com/ffdbproject/pyffdb.git

# With pandas DataFrame support
pip install "pyffdb[pandas] @ git+https://github.com/ffdbproject/pyffdb.git"
```

## Quick Start

```python
import pyffdb as ffdb

# 1. Recommended for analysis: download once, filter locally
df = ffdb.load_dataset(as_dataframe=True)
endangered_fauna = df[(df["category"] == "fauna") & (df["conservation_status"] == "EN")]
print(endangered_fauna[["public_id", "scientific_name", "english_name"]].head())

# 2. Search across scientific, English, and Bengali names
results = ffdb.search("Panthera")
for item in results["data"]:
    print(item["public_id"], item["scientific_name"], item["english_name"])

# 3. Fetch a single species record
tiger = ffdb.species(1)
print(tiger["taxonomy"])
```

## Example Notebooks

See [`examples/`](examples/):
- [`01_explore_biodiversity.ipynb`](examples/01_explore_biodiversity.ipynb) — IUCN conservation breakdown & family summaries with `pandas`.
- [`02_distribution_maps.ipynb`](examples/02_distribution_maps.ipynb) — Extracting `location_coordinates` into interactive maps.

## License

- **Software (`pyffdb`):** MIT License — see [LICENSE](LICENSE).
- **Species Data (FFDB):** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
