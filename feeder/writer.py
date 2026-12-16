# writer.py - save lists as files the widgets can read.
#
# Each list becomes a small text file like this:
#   <i><t>Headline</t><p>Extra info</p><u>https://link</u></i>
# Rainmeter finds the pieces with a pattern, so every file always
# has exactly ITEMS_PER_LIST items (blank ones fill any gaps).

import html
import json
import os
import time

import config


def clean(text, limit):
    """Make text safe and short enough for a widget."""
    text = html.unescape(str(text))             # turn &#039; into '
    text = " ".join(text.split())               # remove newlines and extra spaces
    text = text.replace("<", "(").replace(">", ")")
    if len(text) > limit:
        text = text[: limit - 3] + "..."
    return text


def save_text(path, content):
    """Write to a temp file first, then swap it in, so a widget
    never reads a half-written file."""
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        f.write(content)
    os.replace(temp, path)


def save_list(name, items):
    lines = []
    for i in range(config.ITEMS_PER_LIST):
        if i < len(items):
            item = items[i]
            title = clean(item.get("title", ""), config.MAX_TITLE_LENGTH)
            extra = clean(item.get("extra", ""), 40)
            link = item.get("link", "")
        else:
            title, extra, link = "-", " ", ""
        lines.append(f"<i><t>{title}</t><p>{extra}</p><u>{link}</u></i>")

    stamp = time.strftime("%H:%M")
    lines.append(f"<updated>{stamp}</updated>")

    path = os.path.join(config.OUTPUT_DIR, name + ".txt")
    save_text(path, "\n".join(lines) + "\n")


def save_everything(everything):
    """everything = {"deals": [...], "kenya": [...], ...}"""
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    for name, items in everything.items():
        save_list(name, items)
    # One JSON file with it all, handy for other projects.
    path = os.path.join(config.OUTPUT_DIR, "all.json")
    save_text(path, json.dumps(everything, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    # Quick test: python writer.py  -> creates output/test.txt
    save_everything({"test": [{"title": "Hello <wizard>", "extra": "it works", "link": "https://example.com"}]})
    print(open(os.path.join(config.OUTPUT_DIR, "test.txt"), encoding="utf-8").read())
    