#!/usr/bin/env python3
"""
Little Slumber - a small English village that lives on your computer.

    python3 village.py              open the village (or carry on where it left off)
    python3 village.py --new        found a new village
    python3 village.py --seed 1066  found a particular village; the same number always
                                    makes the same place
    python3 village.py --days 30    no window: run for 30 days and print the news

Press Ctrl+C in the terminal to stop. The village is saved, and carries on in
your absence at one village day for every real hour.
"""
import argparse
import signal
import sys
import threading
import webbrowser
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("Little Slumber needs Python 3.9 or newer.")

from slumber.server import Keeper, open_server
from slumber.sim import Village

SAVE_FILE = Path(__file__).resolve().parent / "saves" / "village.json"


def main():
    parser = argparse.ArgumentParser(description="A small English village that lives on your computer.")
    parser.add_argument("--new", action="store_true", help="found a new village, replacing the saved one")
    parser.add_argument("--seed", type=int, help="found the village with this number")
    parser.add_argument("--days", type=int, help="run for this many days, print the news, and stop")
    parser.add_argument("--port", type=int, default=8642, help="where to listen (default 8642)")
    parser.add_argument("--save", type=Path, default=SAVE_FILE, help="where to keep the village")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    choices = parser.parse_args()

    if choices.days is not None:
        return print_news(choices.seed or 1, choices.days)

    new = choices.new or choices.seed is not None
    if new and choices.save.exists():
        print("Your previous village has been kept as previous-village.json, next to the new one.")
    print("Waking the village...")
    keeper = Keeper(choices.save, new=new, seed=choices.seed)
    server = open_server(keeper, choices.port)
    address = f"http://127.0.0.1:{server.server_port}/"
    clock = threading.Thread(target=keeper.wind_the_clock, daemon=True)
    clock.start()
    print(f"{keeper.village.names['village']} is at {address}")
    print("Press Ctrl+C to stop.")
    if not choices.no_browser:
        webbrowser.open(address)
    # Save properly however we are stopped: Ctrl+C, closing the terminal, or shutting down.
    for name in ("SIGINT", "SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.default_int_handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        keeper.running = False
        clock.join(2)
        keeper.save()
        print("\nSaved. The village will carry on without you.")


def print_news(seed, days):
    village = Village(seed)
    last = village.counters.get("line", 0)
    print(f"{village.names['village']}, population {len(village.living())}\n")
    for _ in range(days):
        village.run(1440)
        for line in village.chronicle:
            if line["id"] > last:
                last = line["id"]
                print(f"{village.date_of(line['t']):%d %b} {village.clock(line['t']):>7}  {line['text']}")


if __name__ == "__main__":
    main()
