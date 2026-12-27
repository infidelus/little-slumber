"""
How quickly time passes.

It depends on who is looking. While somebody is watching the village, it goes at
the speed that they have asked for. While they are in the middle of a game it
waits for them, and while nobody is looking at all it goes gently, whether that is
because the browser is closed or because the whole program is.

What you have chosen is kept next to the saved village, and it is the same for
every village that you have.
"""
import json
import os
import time
from pathlib import Path

DAY = 1440
STROLLS = {12: 2, 24: 1, 48: .5}                     # how many real minutes a day takes at a stroll: village minutes in a real second
AWAY = {"hour": 1, "quarter": 1 / 6, "day": 1 / 24, "never": 0}      # how many village days go by in a real hour, when nobody is looking
USUAL = dict(stroll=12, away="hour", waits=True)
GONE = 6                                             # real seconds without a word from the browser
MOST = 20                                            # browsers at once, which is more than there will ever be


def _sensible(choice):
    return (type(choice) is dict and set(choice) == set(USUAL) and type(choice["stroll"]) is int and choice["stroll"] in STROLLS
            and type(choice["away"]) is str and choice["away"] in AWAY and type(choice["waits"]) is bool)


class Hours:
    def __init__(self, save_file, now=time.monotonic):
        self.file, self.now = Path(save_file).parent / "how-time-passes.json", now
        self.lookers = {}                            # which browser: (when it was last heard of, whether the clock should wait for it)
        self.chosen = dict(USUAL)
        try:
            found = json.loads(self.file.read_text(encoding="utf-8"))
            if _sensible(found):
                self.chosen = found
        except (OSError, ValueError, RecursionError):
            pass                                     # there isn't one, or something has been at it, so it is the usual arrangement

    def choose(self, stroll, away, waits):
        choice = dict(stroll=stroll, away=away, waits=waits)
        if not _sensible(choice):
            raise ValueError("time doesn’t come in that size")
        temporary = self.file.with_suffix(".tmp")
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(json.dumps(choice), encoding="utf-8")
            os.replace(temporary, self.file)
        except OSError:
            raise ValueError("this computer wouldn’t let that be written down") from None
        self.chosen = choice

    def heard_from(self, who, looking=True, busy=False):
        """A browser has asked how things are. It says whether anybody can see it, and whether they are in the middle of something."""
        who = str(who)[:20]
        if not looking:
            self.lookers.pop(who, None)
        elif who in self.lookers or len(self.lookers) < MOST:
            self.lookers[who] = (self.now(), bool(busy))

    def _here(self):
        now = self.now()
        self.lookers = {who: (at, busy) for who, (at, busy) in self.lookers.items() if now - at < GONE}
        return self.lookers

    def anybody(self):
        return bool(self._here())

    def waiting(self):
        """Is the clock waiting for somebody to finish what they are doing?"""
        return self.chosen["waits"] and any(busy for _, busy in self._here().values())

    def days_away(self, hours):
        """How many village days there are in so many real hours, when nobody is looking."""
        return max(0, hours) * AWAY[self.chosen["away"]]

    def pace(self, speed):
        """Village minutes in a real second, when the button that is pressed says so many."""
        if not speed:
            return 0
        if not self.anybody():
            return self.days_away(1) * DAY / 3600
        if self.waiting():
            return 0
        return STROLLS[self.chosen["stroll"]] if speed == 2 else speed
