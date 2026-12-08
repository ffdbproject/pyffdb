import io
import json
import tempfile
import unittest
from unittest.mock import patch

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pyffdb.client import FFDBClient, _unwrap_proxy_url  # noqa: E402


class _FakeResponse:
    def __init__(self, payload: dict):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class PyFFDBClientTests(unittest.TestCase):
    def test_unwrap_proxy_url_extracts_direct_target(self):
        proxied = "https://ffdb.bd/api/image-proxy/panthera.jpg?url=https%3A%2F%2Fupload.wikimedia.org%2Ftest.jpg"
        self.assertEqual(_unwrap_proxy_url(proxied), "https://upload.wikimedia.org/test.jpg")
        self.assertEqual(_unwrap_proxy_url("https://upload.wikimedia.org/test.jpg"), "https://upload.wikimedia.org/test.jpg")

    def test_disk_cache_prevents_duplicate_http_calls(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            client = FFDBClient(cache_dir=tmpdir, min_interval=0)
            sample_dump = {
                "success": True,
                "data": [
                    {
                        "public_id": 1,
                        "scientific_name": "Panthera tigris",
                        "english_name": "Bengal Tiger",
                        "category": "fauna",
                        "conservation_status": "EN",
                        "images": [
                            {"image_url": "https://upload.wikimedia.org/tiger.jpg", "is_primary": True}
                        ],
                    },
                    {
                        "public_id": 2,
                        "scientific_name": "Ficus benghalensis",
                        "english_name": "Banyan",
                        "category": "flora",
                        "conservation_status": "LC",
                        "images": [],
                    },
                ],
            }

            with patch("urllib.request.urlopen", return_value=_FakeResponse(sample_dump)) as mock_open:
                first = client.load_dataset()
                second = client.load_dataset(category="fauna", conservation_status="EN")
                self.assertEqual(mock_open.call_count, 1)
                self.assertEqual(len(first), 2)
                self.assertEqual(len(second), 1)
                self.assertEqual(second[0]["scientific_name"], "Panthera tigris")

                # Verify custom User-Agent
                req = mock_open.call_args[0][0]
                self.assertTrue(req.get_header("User-agent").startswith("pyffdb/"))

    def test_search_and_species_normalize_media(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            client = FFDBClient(cache_dir=tmpdir, min_interval=0)
            payload = {
                "success": True,
                "data": {
                    "public_id": 5,
                    "scientific_name": "Testus example",
                    "images": [
                        {
                            "image_url": "https://ffdb.bd/api/image-proxy/a.jpg?url=https%3A%2F%2Fexample.org%2Fa.jpg",
                            "is_primary": True,
                        }
                    ],
                },
            }
            with patch("urllib.request.urlopen", return_value=_FakeResponse(payload)):
                sp = client.species(5)
                self.assertEqual(sp["images"][0]["image_url"], "https://example.org/a.jpg")


if __name__ == "__main__":
    unittest.main()
