#!/usr/bin/env python3
"""FinPulse CLI — Zero-dependency Korean personal finance RSS/HTML rate & subsidy fetcher (MIT)."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FinPulseCLI/2.0"
TAG_RE = re.compile(r"<[^>]+>")
ANCHOR_RE = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
RATE_RE = re.compile(r"(?:최고|연|기본)?\s*\d{1,2}(?:\.\d{1,2})?\s*%")
AMT_RE = re.compile(r"(?:최대\s*|월\s*)?\d{1,4}(?:,\d{3})?\s*만\s*원")


def clean_text(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(TAG_RE.sub(" ", raw or ""))).strip()


def extract_facts(title: str) -> tuple[str, str]:
    m_rate = RATE_RE.search(title)
    m_amt = AMT_RE.search(title)
    return (m_rate.group(0).strip() if m_rate else "", m_amt.group(0).strip() if m_amt else "")


def parse_feed(text: str, source: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    try:
        root = ET.fromstring(text.strip())
    except ET.ParseError:
        return items
    for node in root.iter():
        if node.tag.split("}")[-1].lower() not in {"item", "entry"}:
            continue
        title, link, date = "", "", ""
        for ch in node:
            ctag = ch.tag.split("}")[-1].lower()
            if ctag == "title" and ch.text:
                title = clean_text(ch.text)
            elif ctag == "link":
                link = (ch.attrib.get("href") or ch.text or "").strip()
            elif ctag in {"pubdate", "updated", "published"} and ch.text:
                date = ch.text.strip()
        if title and link:
            rate, amt = extract_facts(title)
            items.append({"source": source, "title": title, "rate": rate, "amount": amt, "url": link, "date": date})
    return items


def parse_html_links(text: str, source: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for href, inner in ANCHOR_RE.findall(text):
        title = clean_text(inner)
        if len(title) >= 8 and href.startswith(("http://", "https://")):
            rate, amt = extract_facts(title)
            items.append({"source": source, "title": title, "rate": rate, "amount": amt, "url": href, "date": ""})
    return items


def filter_dedup(items: list[dict[str, str]], keywords: list[str]) -> list[dict[str, str]]:
    kws = [k.lower().strip() for k in keywords if k.strip()]
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    for it in items:
        key = re.sub(r"\W+", "", it["title"].lower())
        if not key or key in seen:
            continue
        if kws and not any(k in it["title"].lower() for k in kws):
            continue
        seen.add(key)
        out.append(it)
    return out


def load_source(src: str, timeout: int = 10) -> str:
    p = Path(src)
    if p.is_file():
        return p.read_text(encoding="utf-8", errors="ignore")
    req = urllib.request.Request(src, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fetch & filter finance rates, subsidies, and perks from RSS/HTML.")
    ap.add_argument("sources", nargs="+", help="Feed/page URLs or local XML/HTML files")
    ap.add_argument("-k", "--keywords", default="", help="Comma-separated filter keywords")
    ap.add_argument("-o", "--output", help="Optional output file (.json or .csv)")
    args = ap.parse_args(argv)
    collected: list[dict[str, str]] = []
    for src in args.sources:
        raw = load_source(src)
        collected.extend(parse_feed(raw, src) or parse_html_links(raw, src))
    results = filter_dedup(collected, args.keywords.split(","))
    if args.output and args.output.lower().endswith(".csv"):
        with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["source", "title", "rate", "amount", "url", "date"])
            w.writeheader()
            w.writerows(results)
    elif args.output:
        Path(args.output).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
