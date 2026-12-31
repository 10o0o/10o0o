#!/usr/bin/env python3
"""Update the latest blog posts section in README.md from 10o0o.inktrim.com/rss.xml."""

from __future__ import annotations

import email.utils
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RSS_URL = "https://10o0o.inktrim.com/rss.xml"
MAX_POSTS = 5
START_MARKER = "<!-- BLOG-POST-LIST:START -->"
END_MARKER = "<!-- BLOG-POST-LIST:END -->"
README_PATH = Path(__file__).resolve().parent.parent / "README.md"


def fetch_latest_posts() -> list[str]:
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "10o0o-profile-readme-bot/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_bytes = resp.read()

    root = ET.fromstring(xml_bytes)
    items = root.findall("./channel/item")[:MAX_POSTS]
    lines: list[str] = []
    for item in items:
        title = (item.findtext("title") or "").strip().replace("[", "\\[").replace("]", "\\]")
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        date_prefix = ""
        if pub_raw:
            try:
                dt = email.utils.parsedate_to_datetime(pub_raw)
                date_prefix = f"`{dt.strftime('%Y-%m-%d')}` "
            except Exception:
                pass
        if title and link:
            lines.append(f"- {date_prefix}[{title}]({link})")
    return lines


def main() -> None:
    posts = fetch_latest_posts()
    if not posts:
        raise RuntimeError("No RSS items found; skipping README update")

    text = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n" + "\n".join(posts) + f"\n{END_MARKER}"
    updated, count = pattern.subn(replacement, text, count=1)
    if count != 1:
        raise RuntimeError("Blog post list markers not found in README.md")

    if updated != text:
        README_PATH.write_text(updated, encoding="utf-8")
        print(f"Updated README.md with {len(posts)} posts.")
    else:
        print("README.md already up to date.")


if __name__ == "__main__":
    main()
