#!/usr/bin/env python3
"""Fetch the Substack RSS feed and merge into _data/substack.json.

Run by .github/workflows/substack.yml on a schedule. Merges newly published posts
into existing _data/substack.json (keyed by URL) so archived posts beyond RSS's
20-item window are never dropped, and preserves section/featured/project metadata.
"""
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED_URL = "https://saanviss.substack.com/feed"
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "_data", "substack.json")

# Known non-technical Substack slugs (new posts default to nontechnical unless matched below)
TECHNICAL_SLUGS = {
    "braingamesbench",
    "bio-model-evals",
    "apical-dust-subspace",
    "word-game",
    "honeypot-durability",
    "qwen-by-my-rules",
    "botc-llms",
    "interpretable-neural-networks",
    "our-brains-dont-run-on-backprop-so",
    "connections",
    "salinity-detector",
    "interpretability",
    "reading-the-brain",
    "scientific-superintelligence",
    "evaluating-ai-for-biology",
    "most-of-my-results-were-null",
    "the-best-student-isnt-the-smartest",
    "teachable-students",
}

PROJECT_SLUGS = {
    "braingamesbench",
    "bio-model-evals",
    "apical-dust-subspace",
    "honeypot-durability",
    "qwen-by-my-rules",
    "botc-llms",
    "interpretable-neural-networks",
    "our-brains-dont-run-on-backprop-so",
    "connections",
    "salinity-detector",
    "the-best-student-isnt-the-smartest",
    "teachable-students",
}

FEATURED_SLUGS = {
    "braingamesbench",
    "our-brains-dont-run-on-backprop-so",
    "interpretability",
    "reading-the-brain",
    "evaluating-ai-for-biology",
    "hobby-maxxing-is-the-most-roi-thing",
    "the-brain-isnt-an-llm-introducing",
}

X_URLS = {
    "connections": "https://x.com/saanvisub/status/2113919721519387122",
    "our-brains-dont-run-on-backprop-so": "https://x.com/saanvisub/status/2114823062227132447",
    "qwen-by-my-rules": "https://x.com/saanvisub/status/2119706287999242681",
}


def fetch(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "application/rss+xml, application/xml, text/xml, */*",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def text(node):
    return (node.text or "").strip() if node is not None else ""


def slug_from_url(url):
    return url.rstrip("/").rsplit("/", 1)[-1]


def short_title(full):
    # Preserve technical titles with colons like "Apical Dust, part 2: ..."
    if any(k in full.lower() for k in ("apical dust", "part 2")):
        return full.strip()
    return re.split(r"\s*:\s", full, maxsplit=1)[0].strip()


def classify(url, existing=None):
    slug = slug_from_url(url)
    section = (existing or {}).get("section") or ("technical" if slug in TECHNICAL_SLUGS else "nontechnical")
    is_project = (existing or {}).get("project", slug in PROJECT_SLUGS)
    featured = (existing or {}).get("featured", slug in FEATURED_SLUGS)
    x_url = (existing or {}).get("x_url") or X_URLS.get(slug, "")
    return section, is_project, featured, x_url


def parse(xml_bytes, existing_by_url):
    root = ET.fromstring(xml_bytes)
    channel = root.find("channel")
    merged = dict(existing_by_url)
    for it in channel.findall("item"):
        title_full = text(it.find("title")).replace("\u2014", ", ")
        link = text(it.find("link"))
        if not title_full or not link:
            continue
        pub = text(it.find("pubDate"))
        try:
            iso = parsedate_to_datetime(pub).strftime("%Y-%m-%d")
        except Exception:
            iso = ""
        prev = merged.get(link)
        section, is_project, featured, x_url = classify(link, prev)
        rec = {
            "title": short_title(title_full),
            "title_full": title_full,
            "url": link,
            "date": iso,
            "description": text(it.find("description")).replace("\u2014", ", "),
            "section": section,
            "project": is_project,
            "featured": featured,
        }
        if x_url:
            rec["x_url"] = x_url
        merged[link] = rec

    items = list(merged.values())
    items.sort(key=lambda p: (p.get("date", ""), p.get("title", "")), reverse=True)
    return items


def main():
    existing_by_url = {}
    if os.path.exists(OUT_PATH):
        try:
            with open(OUT_PATH, "r", encoding="utf-8") as f:
                for p in json.load(f):
                    if p.get("url"):
                        existing_by_url[p["url"]] = p
        except Exception:
            pass
    try:
        items = parse(fetch(FEED_URL), existing_by_url)
    except Exception as e:
        sys.stderr.write(f"fetch/parse failed: {e}\n")
        return 1
    if not items:
        sys.stderr.write("no items parsed; leaving existing file untouched\n")
        return 1
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
        f.write("\n")
    sys.stderr.write(f"wrote {len(items)} posts to {OUT_PATH}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
