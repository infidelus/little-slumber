#!/usr/bin/env python3
"""
Little Slumber - a small English village that lives on your computer.

    python3 village.py              open the village (or carry on where it left off)
    python3 village.py --new        found a new village
    python3 village.py --seed 1066  found a particular village; the same number always
                                    makes the same place
    python3 village.py --mine       check your own additions, in my_village.py
    python3 village.py --update     get the newest version, and keep your village
    python3 village.py --menu       add the village to your Linux applications menu
    python3 village.py --days 30    no window: run for 30 days and print the news

Press Ctrl+C in the terminal to stop. The village is saved, and carries on in
your absence at one village day for every real hour, unless you have chosen
something else on the page called "How time passes".
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import threading
import urllib.request
import webbrowser
from datetime import date
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("Little Slumber needs Python 3.9 or newer.")

from slumber import VERSION
from slumber import mine, update
from slumber.server import Keeper, open_server
from slumber.sim import Village

MY_VILLAGE = Path(__file__).resolve().parent / "my_village.py"
SAVE_FILE = Path(__file__).resolve().parent / "saves" / "village.json"


def a_date(text):
    try:
        day = date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text} is not a date I understand. Write it like 2026-10-31") from None
    if not 1950 <= day.year <= 2150:
        raise argparse.ArgumentTypeError("the year needs to be between 1950 and 2150")
    return day


def main():
    parser = argparse.ArgumentParser(description="A small English village that lives on your computer.")
    parser.add_argument("--new", action="store_true", help="found a new village, replacing the saved one")
    parser.add_argument("--seed", type=int, help="found the village with this number")
    parser.add_argument("--date", type=a_date, help="found the village on this day, such as 2026-10-31")
    parser.add_argument("--days", type=int, help="run for this many days, print the news, and stop")
    parser.add_argument("--update", action="store_true", help="get the newest version from GitHub, and keep your village")
    parser.add_argument("--version", action="store_true", help="say which version this is")
    parser.add_argument("--menu", action="store_true", help="add the village to your Linux applications menu")
    parser.add_argument("--mine", action="store_true", help="check my_village.py, and show what it adds")
    parser.add_argument("--port", type=int, default=8642, help="where to listen (default 8642)")
    parser.add_argument("--save", type=Path, default=SAVE_FILE, help="where to keep the village")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    choices = parser.parse_args()
    if choices.version:
        return print(update.about(Path(__file__).resolve().parent))

    added, wrong = mine.load(MY_VILLAGE)
    for problem in wrong:
        print(f"In my_village.py - {problem}")
    if choices.mine:
        print("\n".join(added) or "There is nothing in my_village.py yet.")
        return

    if choices.days is not None:
        return print_news(choices.seed or 1, choices.days, choices.date)

    if choices.menu:
        return add_to_menu()

    if choices.update:
        return get_the_newest(f"http://127.0.0.1:{choices.port}/", choices.save)

    new = choices.new or choices.seed is not None or choices.date is not None
    address = f"http://127.0.0.1:{choices.port}/"
    if already_open(address, choices.save):
        # Two copies would overwrite each other's saves, so just show the one that is running.
        if new:
            sys.exit("Your village is open in another terminal. Stop that one first (Ctrl+C), then try again.")
        print(f"The village is already awake, at {address}")
        if not choices.no_browser:
            webbrowser.open(address)
        return
    if new and choices.save.exists():
        print("Your last village has been put away. You can go back to it from the bottom of the News page.")
    print(f"Little Slumber {VERSION}")
    print("Waking the village...")
    keeper = Keeper(choices.save, new=new, seed=choices.seed, day=choices.date)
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
    again = []

    def start_again():
        """The program has been changed over, so stop, and start the new one in the same place."""
        again.append(True)
        server.shutdown()
    keeper.updater.restart = start_again
    threading.Thread(target=keeper.updater.keep_looking, args=(threading.Event(),), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        keeper.running = False
        clock.join(2)
        try:
            keeper.save()
        except OSError as problem:
            sys.exit(f"\nThe village could not be saved ({problem}). It is as it was when it was last saved.")
        if not again:
            print("\nSaved. The village will " + ("wait for you." if keeper.hours.chosen["away"] == "never" else "carry on without you."))
    if again:
        server.server_close()
        print("\nThe program has been changed. Starting again...", flush=True)
        begin_again(["--no-browser", "--port", str(server.server_port), "--save", str(choices.save.resolve())])


def begin_again(words):
    """Turn into a new copy of this program. Whatever was asked for the first time, such as a new village, is not asked for again."""
    command = [sys.executable, str(Path(__file__).resolve()), *words]
    if os.name != "nt":
        os.execv(sys.executable, command)
    child = subprocess.Popen(command)                                            # Windows can't do that, so wait here until it has finished
    while True:
        try:
            sys.exit(child.wait())
        except KeyboardInterrupt:
            continue                                                             # it was meant for the other one


def already_open(address, save_file):
    """Is there already a village at this address, using this save file?"""
    try:
        with urllib.request.urlopen(address + "api/world", timeout=2) as reply:
            return json.load(reply).get("save") == str(save_file.resolve())
    except (OSError, ValueError):
        return False


def get_the_newest(address, save_file):
    """Fetch the newest version. Nothing is changed unless all of it has arrived, and it looks right."""
    if already_open(address, save_file):
        sys.exit("Your village is open in another terminal. Stop that one first (Ctrl+C), then try again.")
    here = Path(__file__).resolve().parent
    print("Asking GitHub for the newest version...")
    try:
        found = update.look(here)
        if not found["version"]:
            return print("You have the newest version already.")
        if found["number"]:
            print(f"There is a newer version: {found['number']}. You have {VERSION}.")
        print("What is new:" if found["known"] else "The latest things:")
        for title in found["news"]:
            print(f"  - {title}")
        if found["more"]:
            print(f"  and {found['more']} more")
        if not update.get(here, found["version"], lambda: save_file.exists() and update.trial(here, save_file)):
            return print("You have the newest version already.")
    except update.NoGood as problem:
        sys.exit(f"{problem}\nNothing has been changed.")
    print("Done. Your villages are just as you left them, and so is my_village.py.")
    if update.can_go_back(here):
        print(f"The version that you had is in the folder called {update.BEFORE}, in case you want it back.")
    print("Start the village in the usual way, and look for what is new on the noticeboard.")


def add_to_menu():
    """Write the small file that Linux desktops use to describe an application."""
    if not sys.platform.startswith("linux"):
        sys.exit("Only Linux has the sort of menu this knows about.")
    here = Path(__file__).resolve()
    folder = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "applications"
    folder.mkdir(parents=True, exist_ok=True)
    entry = folder / "little-slumber.desktop"
    entry.write_text(f"""[Desktop Entry]
Type=Application
Name=Little Slumber
Comment=A small English village that lives on your computer
Exec="{sys.executable}" "{here}"
Path={here.parent}
Icon={here.parent / 'slumber' / 'web' / 'icon.svg'}
Terminal=true
Categories=Game;Simulation;
""", encoding="utf-8")
    print(f"Added. Look for Little Slumber in your menu, under Games.\n(To remove it, delete {entry})")


def print_news(seed, days, day=None):
    village = Village(seed, day)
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
