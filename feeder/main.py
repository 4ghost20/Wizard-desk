# main.py - the feeder: refresh everything on a timer and serve the files.
#
#   python main.py          run forever (refresh + web server)
#   python main.py once     refresh one time, then stop

import functools
import sys
import threading
import time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

import config
import deals
import news
import writer


def refresh():
    print(time.strftime("%H:%M"), "refreshing...")
    everything = {
        "deals": deals.get_deals(),
        "free": deals.get_giveaways(),
    }
    for region in config.NEWS_FEEDS:
        everything[region] = news.get_region(region)
    writer.save_everything(everything)
    print(time.strftime("%H:%M"), "done.")


def refresh_forever():
    while True:
        try:
            refresh()
        except Exception as error:
            print("Refresh failed:", error)
        time.sleep(config.REFRESH_MINUTES * 60)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass  # don't print a line for every widget request
    
    def end_headers(self):
        # Tell every reader (Rainmeter, browsers) never to keep an old copy.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

def serve():
    handler = functools.partial(QuietHandler, directory=config.OUTPUT_DIR)
    server = ThreadingHTTPServer((config.HOST, config.PORT), handler)
    print(f"Serving on http://{config.HOST}:{config.PORT}/  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        refresh()
    else:
        import os
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        threading.Thread(target=refresh_forever, daemon=True).start()
        serve()
        