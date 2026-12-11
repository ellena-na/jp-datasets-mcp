import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import datasets_mcp as dm


class TestDatasets(unittest.TestCase):
    def test_catalog_shape(self):
        for entry in dm.as_dicts():
            self.assertTrue(entry["url"].startswith("https://"))
            self.assertTrue(entry["license_note"])

    def test_search(self):
        hits = dm.search("不動産")
        self.assertTrue(any("不動産情報ライブラリ" in h["name"] for h in hits))
        self.assertEqual(dm.search("存在しないキーワードxyz"), [])


if __name__ == "__main__":
    unittest.main()
