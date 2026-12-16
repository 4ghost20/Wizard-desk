# deals.py - game discounts and free giveaways.

import json

import config
from web import download


def get_deals():
    """Discounted PC games from Steam, GOG, Humble and Epic."""
    try:
        data = json.loads(download(config.DEALS_URL))
    except Exception as error:
        print("  deals: FAILED", error)
        return []

    deals = []
    for deal in data:
        store = config.DEAL_STORES.get(deal["storeID"], "Store")
        price = deal["salePrice"]
        percent = round(float(deal["savings"]))
        deals.append({
            "title": deal["title"],
            "extra": f"${price}  -{percent}%  {store}",
            "link": "https://www.cheapshark.com/redirect?dealID=" + deal["dealID"],
        })
    print(f"  deals: {len(deals)} items")
    return deals[: config.ITEMS_PER_LIST]


def get_giveaways():
    """Games that are free to keep right now."""
    try:
        data = json.loads(download(config.GIVEAWAYS_URL))
    except Exception as error:
        print("  giveaways: FAILED", error)
        return []

    # When there are no giveaways the site sends a message, not a list.
    if not isinstance(data, list):
        return []

    free = []
    for game in data:
        free.append({
            "title": game["title"],
            "extra": f"was {game['worth']}  {game['platforms']}",
            "link": game["open_giveaway_url"],
        })
    print(f"  giveaways: {len(free)} items")
    return free[: config.ITEMS_PER_LIST]


if __name__ == "__main__":
    # Quick test: python deals.py
    for item in get_deals():
        print("-", item["title"], "|", item["extra"])