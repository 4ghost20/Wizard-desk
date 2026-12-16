# news.py - turn RSS/Atom feeds into simple lists of headlines.

import xml.etree.ElementTree as ET

import config
from web import download

ATOM = "{http://www.w3.org/2005/Atom}"


def read_feed(raw_bytes):
    """Return a list of {"title": ..., "link": ...} from one feed."""
    root = ET.fromstring(raw_bytes)
    items = []

    # Most feeds are RSS: <item><title>..</title><link>..</link></item>
    for item in root.iter("item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        items.append({"title": title.strip(), "link": link.strip()})

    # Some feeds are Atom: <entry><title>..</title><link href=".."/></entry>
    for entry in root.iter(ATOM + "entry"):
        title = entry.findtext(ATOM + "title") or ""
        link_tag = entry.find(ATOM + "link")
        link = ""
        if link_tag is not None:
            link = link_tag.get("href", "")
        items.append({"title": title.strip(), "link": link.strip()})

    return items


def get_region(region):
    """Collect headlines from every feed in one region."""
    all_items = []
    for url in config.NEWS_FEEDS[region]:
        try:
            items = read_feed(download(url))
            print(f"  {region}: {len(items)} items from {url}")
            all_items.extend(items[: config.ITEMS_PER_LIST])
        except Exception as error:
            print(f"  {region}: FAILED {url} ({error})")

    # Drop empty and repeated headlines.
    seen = set()
    result = []
    for item in all_items:
        if item["title"] and item["title"] not in seen:
            seen.add(item["title"])
            result.append(item)
    return result[: config.ITEMS_PER_LIST]


if __name__ == "__main__":
    # Quick test: python news.py
    for item in get_region("kenya"):
        print("-", item["title"])