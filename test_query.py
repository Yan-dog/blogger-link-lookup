import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("blogger_query", ROOT / "query.py")
query = importlib.util.module_from_spec(spec)
spec.loader.exec_module(query)
RECORDS = json.loads((ROOT / "bloggers.json").read_text(encoding="utf-8"))["records"]


class LookupTests(unittest.TestCase):
    def test_every_record_id_roundtrips(self):
        self.assertEqual(len(RECORDS), 830)
        self.assertEqual(len({r["id"] for r in RECORDS}), len(RECORDS))
        for record in RECORDS:
            result = query.lookup(record["id"], RECORDS)
            self.assertEqual(result["status"], "found")
            self.assertEqual(result["matches"], [record])
            parsed = urlparse(record["url"])
            self.assertEqual(parsed.hostname, "pan.baidu.com")
            self.assertEqual(parse_qs(parsed.query)["pwd"], [record["password"]])

    def test_every_name_returns_the_correct_record_or_candidates(self):
        for record in RECORDS:
            result = query.lookup(record["name"], RECORDS)
            self.assertIn(record["id"], [r["id"] for r in result["matches"]])
            if result["status"] == "found":
                self.assertEqual(result["matches"][0], record)

    def test_normalization_and_missing(self):
        for value in ("001", "1", "v001", "V001", "Ｖ００１"):
            self.assertEqual(query.lookup(value, RECORDS)["matches"][0]["id"], "001")
        for value in ("", "   ", "182", "582", "688", "not-a-real-name-xyz"):
            self.assertEqual(query.lookup(value, RECORDS)["status"], "not_found")

    def test_alias_partial_and_ambiguity(self):
        records = [
            {"id": "001", "name": "Alpha One", "aliases": ["一号"], "url": "one", "password": "1111"},
            {"id": "002", "name": "Alpha Two", "aliases": [], "url": "two", "password": "2222"},
        ]
        self.assertEqual(query.lookup("一号", records)["matches"][0]["id"], "001")
        self.assertEqual(query.lookup("  ALPHA　ONE  ", records)["matches"][0]["id"], "001")
        self.assertEqual(query.lookup("Two", records)["status"], "candidates")
        result = query.lookup("Alpha", records)
        self.assertEqual(result["status"], "candidates")
        self.assertTrue(all("url" not in r for r in result["matches"]))

    def test_single_character_returns_all_candidates_without_credentials(self):
        expected = {r["id"] for r in RECORDS if any("范" in query.normalized(n) for n in [r["name"], *r.get("aliases", [])])}
        result = query.lookup("范", RECORDS)
        self.assertEqual(result["status"], "candidates")
        self.assertEqual({r["id"] for r in result["matches"]}, expected)
        self.assertTrue(all(set(r) == {"id", "name"} for r in result["matches"]))
        self.assertTrue(any("小范范" in r["name"] for r in result["matches"]))

    def test_real_duplicate_name_does_not_choose_arbitrarily(self):
        self.assertEqual(query.lookup("麻辣奶兔", RECORDS)["status"], "ambiguous")
        self.assertEqual(query.lookup("小清子", RECORDS)["matches"][0]["id"], "084")

    def test_script_works_outside_skill_directory(self):
        proc = subprocess.run([sys.executable, str(ROOT / "query.py"), "001", "--json"], cwd=ROOT.parent, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(proc.stdout)["matches"][0]["id"], "001")


if __name__ == "__main__":
    unittest.main()
