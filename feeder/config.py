#config.py - every setting for the feeder lives here.
#change values in this file, not in the other files

import os 

# where the server listens.127.0.0.1 = only this computer can see it.
# docker sets wizard_host to 0.0.0.0 so the container can be reached.
HOST = os.environ.get("WIZARD_HOST", "127.0.0.1")
PORT = int(os.environ.get("WIZARD_PORT", "8765"))

#folder where the feeder will put its output. This folder is watched by the wizard server.
OUTPUT_DIR = os.environ.get("WIZARD_OUTPUT", "output")

#How often to refresh everythin, in minutes.
REFRESH_MINUTES = int(os.environ.get("WIZARD_REFRESH", "30"))

# How many items each widget shows.
ITEMS_PER_LIST = 6

# Longest headline before it gets cut short.
MAX_TITLE_LENGTH = 60

# News feeds grouped by region. Add or remove links freely.
NEWS_FEEDS = {
    "kenya": [
        "https://capitalfm.africa/news/feed/",
        "https://www.standardmedia.co.ke/rss/headlines.php",
    ],
    "africa": [
        "https://feeds.bbci.co.uk/news/world/africa/rss.xml",
    ],
    "world": [
        "https://feeds.bbci.co.uk/news/world/rss.xml",
        "https://www.aljazeera.com/xml/rss/all.xml",
    ],
    "europe": [
        "https://feeds.bbci.co.uk/news/world/europe/rss.xml",
    ],
    "asia": [
        "https://feeds.bbci.co.uk/news/world/asia/rss.xml",
    ],
    "americas": [
        "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml",
        "https://feeds.bbci.co.uk/news/world/latin_america/rss.xml",
    ],
    "gaming": [
        "https://www.pcgamer.com/rss/",
        "https://www.rockpapershotgun.com/feed",
    ],
}

# Game deals from CheapShark (free, no key needed).
# Store numbers: 1 = Steam, 7 = GOG, 11 = Humble, 25 = Epic
DEAL_STORES = {"1": "Steam", "7": "GOG", "11": "Humble", "25": "Epic"}
DEALS_URL = (
    "https://www.cheapshark.com/api/1.0/deals"
    "?storeID=1,7,11,25&upperPrice=15&onSale=1&pageSize=20"
)

# Free game giveaways from GamerPower (free, no key needed).
GIVEAWAYS_URL = "https://www.gamerpower.com/api/giveaways?platform=pc&type=game"