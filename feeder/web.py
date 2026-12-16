# web.py - one small job: download a web page and return its bytes.

import urllib.request

# Some sites refuse requests that do not say who they are.
HEADERS = {"User-Agent": "WizardDesk/1.0 (personal desktop widget)"}


def download(url, timeout=15):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


if __name__ == "__main__":
    # Quick test: python web.py
    data = download("https://feeds.bbci.co.uk/news/world/rss.xml")
    print("Downloaded", len(data), "bytes")
    print(data[:200])