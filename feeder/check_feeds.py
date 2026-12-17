# check_feeds.py - test every news feed in config.py and report which work.
#
#   python check_feeds.py

import config
from news import read_feed
from web import download

for region, urls in config.NEWS_FEEDS.items():
    for url in urls:
        try:
            items = read_feed(download(url))
            first = items[0]["title"][:50] if items else "(empty)"
            print(f"OK      {region:9} {len(items):3} items  {first}")
        except Exception as error:
            print(f"FAILED  {region:9} {url}\n        {error}")