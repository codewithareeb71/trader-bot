import threading
import time


class MarketStream:

    def __init__(self):
        self.running = False

    def start(self):
        self.running = True
        threading.Thread(target=self.run, daemon=True).start()

    def stop(self):
        self.running = False

    def run(self):
        while self.running:
            time.sleep(1)


market_stream = MarketStream()