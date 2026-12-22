"""Unit tests for finpulse-cli (zero-dependency MIT finance fetcher)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import finpulse_cli as cli


class TestFinPulseCli(unittest.TestCase):
    def test_parse_rss_and_extract_facts(self):
        xml = """<?xml version="1.0" encoding="utf-8"?><rss><channel>
        <item><title>특판 적금 최고 연 8.5% 비대면 가입</title><link>https://example.com/1</link><pubDate>2026-12-22</pubDate></item>
        <item><title>청년 월세 지원금 월 20만원 신청</title><link>https://example.com/2</link><pubDate>2026-12-22</pubDate></item>
        <item><title>청년 월세 지원금 월 20만원 신청</title><link>https://example.com/2-dup</link></item>
        </channel></rss>"""
        items = cli.parse_feed(xml, "sample.xml")
        self.assertEqual(len(items), 3)
        self.assertIn("8.5%", items[0]["rate"])
        self.assertIn("20만원", items[1]["amount"])

        deduped = cli.filter_dedup(items, ["적금", "지원금"])
        self.assertEqual(len(deduped), 2)

    def test_cli_csv_and_json_output(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            src = p / "feed.html"
            src.write_text('<a href="https://bank.example/a">파킹통장 최고 연 7.0% 최대 10만원 캐시백</a>', encoding="utf-8")
            out_csv = p / "out.csv"
            out_json = p / "out.json"
            self.assertEqual(cli.main([str(src), "-k", "파킹통장", "-o", str(out_csv)]), 0)
            self.assertTrue(out_csv.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(cli.main([str(src), "-o", str(out_json)]), 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(len(data), 1)
            self.assertIn("7.0%", data[0]["rate"])


if __name__ == "__main__":
    unittest.main()
