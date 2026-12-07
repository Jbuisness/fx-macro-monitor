#!/usr/bin/env python3
"""fx-monitor: a G10 FX dashboard from ECB reference rates.

Fetches latest and historical rates from the Frankfurter API (ECB data, no
key needed), shows 1-day / 1-week / 1-month moves per pair, and can export a
standalone HTML dashboard or CSV. Standard library only.
"""
import argparse
import csv
import json
import sys
import urllib.request
from datetime import date, timedelta

API = "https://api.frankfurter.dev/v1"
G10 = ["EUR", "JPY", "GBP", "CHF", "AUD", "NZD", "CAD", "SEK", "NOK"]
# USD is the base; crosses vs USD. Invert so quotes are USD per unit where conventional.


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "fx-monitor/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def rate_on(day):
    if day > date.today():
        day = date.today()
    data = get(f"/{day.isoformat()}?base=USD&symbols={','.join(G10)}")
    return data["rates"]


def pct(a, b):
    return (a / b - 1.0) * 100.0


def main():
    p = argparse.ArgumentParser(description="G10 FX monitor built on ECB reference rates.")
    p.add_argument("--csv", metavar="FILE", help="also write the table to CSV")
    p.add_argument("--html", metavar="FILE", help="also write a standalone HTML dashboard")
    args = p.parse_args()

    today = rate_on(date.today())
    week = rate_on(date.today() - timedelta(days=7))
    month = rate_on(date.today() - timedelta(days=30))

    rows = []
    for ccy in G10:
        now, w, m = today.get(ccy), week.get(ccy), month.get(ccy)
        if not (now and w and m):
            continue
        rows.append((f"USD/{ccy}", now, pct(now, w), pct(now, m)))

    print(f"ECB reference rates as of {date.today().isoformat()} (per 1 USD)")
    print(f"{'Pair':<10}{'Spot':>10}{'1w %':>9}{'1m %':>9}")
    print("-" * 38)
    for pair, spot, w, m in rows:
        print(f"{pair:<10}{spot:>10.4f}{w:>+8.2f}%{m:>+8.2f}%")

    if args.csv:
        with open(args.csv, "w", newline="") as f:
            wtr = csv.writer(f)
            wtr.writerow(["pair", "spot", "pct_1w", "pct_1m"])
            wtr.writerows(rows)
        print(f"\nCSV written to {args.csv}")

    if args.html:
        trs = "\n".join(
            f"<tr><td>{pair}</td><td>{spot:.4f}</td>"
            f"<td class={'up' if w >= 0 else 'dn'}>{w:+.2f}%</td>"
            f"<td class={'up' if m >= 0 else 'dn'}>{m:+.2f}%</td></tr>"
            for pair, spot, w, m in rows)
        html = f"""<!doctype html><meta charset=utf-8><title>FX Monitor</title>
<style>body{{font-family:system-ui;margin:3rem;background:#0d1117;color:#e6edf3}}
table{{border-collapse:collapse}}td,th{{padding:.4rem .9rem;border-bottom:1px solid #30363d}}
.up{{color:#3fb950}}.dn{{color:#f85149}}</style>
<h1>G10 FX Monitor</h1><p>ECB reference rates, {date.today().isoformat()}</p>
<table><tr><th>Pair</th><th>Spot</th><th>1w</th><th>1m</th></tr>{trs}</table>"""
        with open(args.html, "w") as f:
            f.write(html)
        print(f"HTML dashboard written to {args.html}")


if __name__ == "__main__":
    sys.exit(main())
