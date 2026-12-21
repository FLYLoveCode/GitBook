#!/usr/bin/env python3
"""Fetch GitHub Trending (daily/weekly/monthly) + all-time top starred, write data.json.

Standard library only. Run from repo root: python3 scripts/fetch_trending.py
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from html import unescape

UA = {"User-Agent": "Mozilla/5.0 (compatible; gitbook-pages/1.0)"}
PERIODS = {"daily": "daily", "weekly": "weekly", "monthly": "monthly"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def num(s):
    return int(s.replace(",", "").strip()) if s else 0


def parse_trending(html):
    repos = []
    articles = re.findall(r'<article class="Box-row">(.*?)</article>', html, re.S)
    for art in articles:
        m = re.search(r'href="/([^"/]+/[^"/]+)"[^>]*>\s*(?:<svg.*?</svg>)?\s*([^<]*?)\s*<span[^>]*>/</span>\s*([^<]*?)\s*</a>', art, re.S)
        if not m:
            m2 = re.search(r'<h2[^>]*>\s*<a[^>]*href="/([^"/]+/[^"/]+)"', art, re.S)
            if not m2:
                continue
            full = m2.group(1)
        else:
            full = m.group(1)
        owner, name = full.split("/", 1)
        desc = ""
        dm = re.search(r'<p class="col-9[^"]*">(.*?)</p>', art, re.S)
        if dm:
            desc = unescape(re.sub(r"<[^>]+>", "", dm.group(1))).strip()
        lang = ""
        lm = re.search(r'itemprop="programmingLanguage">([^<]+)<', art)
        if lm:
            lang = lm.group(1).strip()
        stars = forks = gain = 0
        sm = re.search(r'href="/' + re.escape(full) + r'/stargazers"[^>]*>.*?</svg>\s*([\d,]+)', art, re.S)
        if sm:
            stars = num(sm.group(1))
        fm = re.search(r'href="/' + re.escape(full) + r'/forks"[^>]*>.*?</svg>\s*([\d,]+)', art, re.S)
        if fm:
            forks = num(fm.group(1))
        gm = re.search(r'([\d,]+) stars (?:today|this week|this month)', art)
        if gm:
            gain = num(gm.group(1))
        repos.append({
            "fullName": full, "owner": owner, "name": name,
            "description": desc, "language": lang,
            "stars": stars, "forks": forks, "gain": gain,
            "url": f"https://github.com/{full}",
            "avatar": f"https://github.com/{owner}.png?size=96",
        })
    return repos


def fetch_alltime():
    url = "https://api.github.com/search/repositories?q=stars:%3E50000&sort=stars&order=desc&per_page=60"
    req = urllib.request.Request(url, headers={**UA, "Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    repos = []
    for it in data.get("items", []):
        repos.append({
            "fullName": it["full_name"], "owner": it["owner"]["login"], "name": it["name"],
            "description": it.get("description") or "",
            "language": it.get("language") or "",
            "stars": it["stargazers_count"], "forks": it["forks_count"], "gain": 0,
            "url": it["html_url"],
            "avatar": f"https://github.com/{it['owner']['login']}.png?size=96",
        })
    return repos


def main():
    out = {}
    for key, since in PERIODS.items():
        html = fetch(f"https://github.com/trending?since={since}")
        repos = parse_trending(html)
        print(f"{key}: {len(repos)} repos")
        if not repos:
            print(f"ERROR: no repos parsed for {key}", file=sys.stderr)
            sys.exit(1)
        out[key] = repos
    out["all"] = fetch_alltime()
    print(f"all: {len(out['all'])} repos")
    cst = timezone(timedelta(hours=8))
    payload = {
        "updatedAt": datetime.now(cst).strftime("%Y-%m-%d %H:%M"),
        "periods": out,
    }
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "data.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("data.json written")


if __name__ == "__main__":
    main()
