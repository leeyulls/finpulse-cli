# finpulse-cli

Zero-dependency Python CLI that fetches Korean personal finance RSS/Atom feeds and HTML pages, extracts annual interest rates (`%`) and max benefit amounts (`만 원`), deduplicates titles, and exports UTF-8 BOM Excel `.csv` or `.json`.

## Features
- Pure Python standard library (`urllib`, `xml.etree`, `csv`, `json`) — zero pip installs required
- Automatic extraction of interest rate (`%`) and subsidy/cashback limit (`만 원`) facts
- Keyword filtering and case-insensitive title deduplication
- Clean Windows Excel-compatible UTF-8 BOM `.csv` or `.json` output

## Quick Start

```bash
# Fetch & filter live RSS/HTML sources to JSON
python finpulse_cli.py https://news.seoul.go.kr/welfare/feed -k "지원금,청년,환급" -o finance.json

# Export directly to Excel-ready UTF-8 BOM CSV
python finpulse_cli.py sample_feed.xml -k "적금,파킹통장,캐시백" -o rates.csv

# Run unit tests
python -m unittest discover -p "test_*.py" -v
```

## Want the Full Windows Desktop App?

**FinPulse Studio v2.0** (`Windows .exe · EN/KR`) expands this CLI with:
- **72 built-in official Korean finance sources** (`금리·적금`, `정부지원금·세금`, `카드·페이 혜택`, `투자·공모주·절세`)
- **4-Tier Adaptive Engine + Local N-gram Naive Bayes Filter** (blocks press fluff, hiring notices, and terms updates)
- **Auto Fact Extraction** (annual interest rate `%`, max cashback/subsidy `만 원`, D-Day, eligibility) & **100-Point Blog CTR Score**
- **1–100% Live Progress**, 1-click 3-second sample demo, Favorites & Notes, and 1-click Excel/JSON export
- **100% Local Execution** — no bank sync, no accounts, no paid API keys, pay once and keep forever

Get **FinPulse Studio ($6)** on Gumroad:
https://jjht77user.gumroad.com/l/mbgoam

## License
MIT License — see [LICENSE](LICENSE).
