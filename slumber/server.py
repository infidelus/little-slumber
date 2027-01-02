"""
A very small web server, so that you can watch the village in your browser.

It only listens to your own computer (127.0.0.1), and it uses nothing beyond
what comes with Python. One thread keeps the village clock ticking; the others
answer the browser's questions.
"""
import copy
import json
import os
import random
import shutil
import threading
import sys
import time
import traceback
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import VERSION
from . import album, shortcut, keepsafe, lives, hearsay, winking, captions, passiton, dollshouse, imaginary, wrongcoats, doorframe, onetorch, chairs, tooth, threelegged, lunchbox, givingback, parcel, tealeaves, jokes, sillydays, sweets, sleepover, busqueue, oddone, goodbye, welly, charades, hopscotch, footprints, tugofwar, babysitting, waitingroom, haircut, nextdoor, bedtime, catwatch, strolling, crossed, shoes, napkins, resting, pinball, birthdays, teamsheet, fromabove, comic, feelings, snakes, introduce, alike, theircard, beetle, neighbour, thoughts, labels, topiary, limericks, draughts, surprise, snowglobe, gobetween, lostproperty, lardycake, nicknames, ferry, tangram, auction, kaleidoscope, ghostwalk, bingo, aeroplane, foldedpaper, wordsearch, flickbook, modelvillage, clocks, schoolphoto, owls, birdtable, benches, marbles, library, ancestors, roast, poster, barndance, locks, sampler, problems, handbells, quilt, bowls, balloon, bicycle, carpark, detector, snowballs, camera, hideseek, allotments, almanac, annual, families, bakeoff, busride, chorus, nap, dreams, batting, pulpit, dresser, patience, training, villagesign, golf, pottery, swaps, maze, robot, paperround, conjuror, fences, foxgeese, adventure, basic, papercraft, onfoot, hours, unfinished, passage, skittles, flags, window, firstfoot, milk, morris, conkers, garden, guessing, spy, snails, forecast, resolutions, bees, company, cottage, exchange, settling, marking, hapenny, mole, tin, lambs, valentines, treasure, flood, sportsday, jumble, bounds, straw, asking, walling, desk, sheep, darts, beast, raft, tune, seaside, favours, kite, leaks, fog, knitting, railway, rainbow, scrapbook, sticks, sweeping, traffic, washing, yearahead, band, bells, bestkept, bonfire, breakfast, callers, cats, chatter, christmas, concert, council, counter, crib, crossword, diaries, dinner, dominoes, drawing, eggs, fete, horoscope, fishing, football, ghosts, gossip, hopes, jigsaw, letters, marsh, maypole, meddling, museum, mystery, pancakes, pig, powercut, quiz, resident, skating, snowman, sport, stranger, stars, supper, theatre, today as today_list, update, visiting, wildlife, wireless, words, wassail
from .sim import DAY, Village

WEB = Path(__file__).parent / "web"
# Spelt out, because some computers have odd ideas about what a .js file is.
KINDS = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".svg": "image/svg+xml", ".woff2": "font/woff2"}
SPEEDS = [0, 2, 12, 90]              # village minutes per real second
MOST_DAYS_AWAY = 45
SPARES = 3                      # copies of the village, a day or so apart, in case the file is ever damaged
SPARE_AFTER = 20 * 3600         # real seconds


# What can come of reading a file that something else has been at.
UNREADABLE = (ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError, RecursionError)


class Keeper:
    """Looks after one village: winds the clock, saves it, and lets it catch up after a break."""

    def __init__(self, save_file, new=False, seed=None, day=None):
        self.save_file = Path(save_file)
        self.lock = threading.RLock()
        self.speed = 2
        self.hours = hours.Hours(self.save_file)     # what that means, and what happens while nobody is looking
        self.left = None                             # where things were when the last person stopped looking
        self.away = None
        self.nap = None                              # while you are asleep (see nap.py)
        self.running = True
        self.owed = 0.0
        self.problems = 0
        self.unsaved = ""                            # why the village can't be saved, while it can't
        self.updater = update.Updater(Path(__file__).resolve().parent.parent, self.save_file, self.save)
        self.close = None                            # what to call when somebody wants the program to stop. village.py sets this
        self.village = None
        if not new and self.save_file.exists():
            self._load()
        if self.village is None:
            self.found_village(seed, day)

    def stop(self):
        """Somebody has asked for the whole program to stop. village.py sets what that does, because it's the one that started it."""
        if not self.close:
            raise ValueError("this one has to be stopped from wherever it was started")
        if self.updater.doing:
            raise ValueError("it’s in the middle of changing over to another version. Wait a minute")
        self.close()

    def put_away(self):
        """Every village you have left, newest first: [(file, what is in it)]."""
        # Earlier versions of the program kept only one, under a fixed name.
        files = [*self.save_file.parent.glob("put-away-*.json"), *self.save_file.parent.glob("previous-village.json")]
        found = []
        for file in sorted(files, key=lambda f: -f.stat().st_mtime):
            try:
                inside = json.loads(file.read_text(encoding="utf-8"))["village"]
                day = date.fromisoformat(inside["start"]) + timedelta(days=inside["minute"] // DAY)
                found.append((file, dict(file=file.name, name=inside["names"]["village"], left=f"{day.day} {day:%B %Y}")))
            except (OSError, ValueError, KeyError, TypeError):
                continue                             # not one of ours, or spoilt
        return found

    def _put_away(self, file):
        """Move a saved village aside, without ever landing on top of another."""
        number = 1
        while (home := self.save_file.with_name(f"put-away-{number}.json")).exists():
            number += 1
        file.replace(home)

    def found_village(self, seed=None, day=None, hour=8 + 1 / 3, wedding=False, when=None):
        """Start afresh: today, or on any other day you would like to see."""
        with self.lock:
            self.nap = self.left = None
            if self.village:
                self.save()                          # so that the old one is put away up to date
            if self.save_file.exists():
                # The old village is put away rather than thrown away.
                self._put_away(self.save_file)
            if when:                                 # some things happen on a different day in every valley
                seed = seed if seed is not None else random.randrange(1, 100000)
                day = when(seed, (day or date.today()).year)
            self.village = Village(seed if seed is not None else random.randrange(1, 100000), day)
            for _ in range(20 if wedding else 0):
                if breakfast.promise(self.village) or seed is not None:
                    break
                self.village = Village(random.randrange(1, 100000), day)      # nobody here to marry anybody, so try another valley
            # Begin at a civilised hour rather than midnight.
            self.village.run(int(hour * 60))
            self.away = introduction(self.village)
            self._drop_spares()                      # they were of the last one, which has been put away whole
            self.save()

    def go_back(self, name):
        """Change places with a village that was put away. It will have carried on in the meantime."""
        with self.lock:
            chosen = next((file for file, about in self.put_away() if about["file"] == name), None)
            if not chosen:
                raise ValueError("there is no such village")
            self.save()
            self._drop_spares()
            self._put_away(self.save_file)
            chosen.replace(self.save_file)
            self.away = self.nap = self.left = None
            self._load()
            self.save()

    def try_out(self, text):
        """A village from somebody else, or a ValueError. A second one is made from the same file, and has a day in it, so that anything
        that's wrong with it goes wrong there. Nothing that happens to that one matters."""
        village, spare = keepsafe.unwrap(text), copy.copy(self)
        spare.village, spare.away, spare.nap, spare.left, spare.heard_from = keepsafe.unwrap(text), None, None, None, lambda *_: None
        try:
            for minutes in (0, DAY):
                spare.village.run(minutes)
                for page in (world, state, roll, rumours, paper, case):
                    json.dumps(page(spare, {}), allow_nan=False)
            json.dumps(spare.village.to_dict(), allow_nan=False)
        except Exception:                            # it could be wrong in any way that there is
            raise ValueError("that isn’t a village, or something has happened to it on the way") from None
        return village

    def take_in(self, village):
        """Go and live in one that's come from somewhere else. The one that you were in is put away."""
        with self.lock:
            self.save()
            self._drop_spares()
            self._put_away(self.save_file)
            self.away = self.nap = self.left = None
            self.village = village
            self.save()

    def _load(self):
        mended = False
        try:
            data, village = self._read(self.save_file)
        except UNREADABLE as problem:
            # Never throw a village away: put the file to one side, and use the newest copy that is any good.
            aside = self._set_aside(self.save_file)
            print(f"I could not read the saved village ({problem}). I have kept it as {aside.name}.")
            for spare in self._spares():
                try:
                    data, village = self._read(spare)
                except (OSError, *UNREADABLE):
                    continue
                print(f"There was a spare copy from {time.ctime(data['saved_at'])}, so I have used that.")
                mended = True
                break
            else:
                for spare in self._spares():         # none of them is any use today, but that isn't a reason to lose them
                    if spare.exists():
                        self._set_aside(spare)
                return
        # One real hour away is one village day, unless somebody has chosen something else.
        minutes = int(min(self.hours.days_away((time.time() - data["saved_at"]) / 3600), MOST_DAYS_AWAY) * DAY)
        before, line = village.minute, village.counters.get("line", 0)
        village.run(minutes)
        if minutes >= DAY / 4 or mended:
            self.away = dict(summary(village, before, line), mended=mended)
        self.village = village

    @staticmethod
    def _set_aside(file):
        """Keep something that can't be read, under a name that nothing else has."""
        number = int(time.time())
        while (home := file.with_suffix(f".{number}.old.json")).exists():
            number += 1
        file.rename(home)
        return home

    @staticmethod
    def _read(file):
        data = json.loads(file.read_text(encoding="utf-8"))
        return dict(saved_at=float(data["saved_at"])), Village.from_dict(data["village"])

    def _spares(self):
        """The copies, whether they are there or not, with the newest first."""
        return [self.save_file.with_name(f"{self.save_file.stem}-spare-{n + 1}.json") for n in range(SPARES)]

    def _drop_spares(self):
        for spare in self._spares():
            if spare.exists():
                spare.unlink()

    def _keep_a_spare(self):
        """Every day or so, copy what has just been saved. The oldest copy makes room for it."""
        spares = self._spares()
        if spares[0].exists() and 0 <= time.time() - spares[0].stat().st_mtime < SPARE_AFTER:
            return
        for newer, older in reversed(list(zip(spares, spares[1:]))):
            if newer.exists():
                update.patiently(os.replace, newer, older)
        temporary = self.save_file.with_suffix(".tmp")
        shutil.copyfile(self.save_file, temporary)
        update.patiently(os.replace, temporary, spares[0])

    def save(self):
        """Write to a temporary file first, so that a power cut cannot spoil the real one. It keeps the lock until the end, because
        two people saving at once would share the temporary file, and an old village could be written on top of a new one."""
        with self.lock:
            text = json.dumps(dict(saved_at=time.time(), village=self.village.to_dict()))
            self.save_file.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.save_file.with_suffix(".tmp")
            with temporary.open("w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())              # really on the disk, and not only on its way there
            update.patiently(os.replace, temporary, self.save_file)
            self.unsaved = ""
            self._keep_a_spare()

    def _try_to_save(self):
        """For the clock, which has to carry on whatever happens. It tries again a minute later."""
        try:
            self.save()
        except OSError as problem:
            if not self.unsaved:
                print(f"I can't save the village ({problem}). Is the disk full? I'll keep trying.")
            self.unsaved = "This can’t be saved. Is the disk full?"

    def _make_a_note(self, problem):
        """Keep the details of anything that goes wrong, next to the saved village."""
        self.problems += 1
        if self.problems > 20:
            return                                   # the point has been made
        file = self.save_file.with_name("problems.txt")
        if self.problems == 1:
            print(f"Something odd happened in the village. It is carrying on, and the details are in {file}")
        try:
            with file.open("a", encoding="utf-8") as notes:
                notes.write(f"{time.ctime()}, village minute {self.village.minute}\n{problem}\n")
        except OSError:
            pass

    def lie_down(self, key):
        """Go to sleep until something happens. The clock runs as fast as it can, and nobody has to watch."""
        with self.lock:
            self.nap = nap.begin(self.village, key)
            self.away = None

    def get_up(self, early=False):
        with self.lock:
            if not self.nap:
                return
            asleep, self.nap = self.nap, None
            self.away = dict(summary(self.village, asleep["began"], asleep["line"]), nap=nap.woken(self.village, asleep, early))
            self.speed, self.owed = 2, 0.0           # so that you don't sleep through it after all
        self._try_to_save()

    def heard_from(self, who, looking, busy, opening):
        """A browser has asked how things are. If the page has only just been opened, there may be something to tell them."""
        self.hours.heard_from(who, looking, busy)
        if not looking:
            return
        if opening and self.left and not self.away and not self.nap and self.village.minute - self.left[0] >= DAY / 4:
            self.away = summary(self.village, *self.left)
        self.left = None

    def _sleep_on(self):
        """A little more of the nap. It gives way often, so that the page can still ask how it is going."""
        with self.lock:
            asleep, began = self.nap, time.monotonic()
            if not asleep:
                return
            # Even a short one takes a couple of seconds, because it is meant to be restful.
            pace = max(1, min(DAY, (asleep["until"] - asleep["began"]) // 100))
            if asleep["key"] in nap.WAITS:           # this one could be over at any moment, so go gently to begin with
                pace = min(DAY, 2 + (self.village.minute - asleep["began"]) // 150)
            for _ in range(pace):
                if nap.over(self.village, asleep):
                    return self.get_up()
                try:
                    self.village.run(1)
                except Exception:
                    self._make_a_note(traceback.format_exc())
                if time.monotonic() - began > 0.03:
                    return

    def wind_the_clock(self):
        last = saved = time.monotonic()
        while self.running:
            time.sleep(0.005 if self.nap and self.nap["until"] - self.nap["began"] > 3 * DAY else 0.02 if self.nap else 0.05)
            if self.nap:
                self._sleep_on()
                last = time.monotonic()
                continue
            now = time.monotonic()
            # If the computer has been asleep, do not try to do it all at once.
            with self.lock:
                self.owed += min(now - last, 0.5) * self.hours.pace(self.speed)
                last = now
                if self.left is None and not self.hours.anybody():
                    self.left = (self.village.minute, self.village.counters.get("line", 0))
                whole = int(self.owed)
                self.owed -= whole
                try:
                    self.village.run(whole)
                except Exception:
                    # One bad minute should not stop the clock for good. Say so, and carry on.
                    self._make_a_note(traceback.format_exc())
            if now - saved > 60:
                self._try_to_save()
                saved = now


def summary(village, before, line):
    """What went on while nobody was looking, for somebody who has just come back."""
    news = [l for l in village.chronicle if l["id"] > line and l["kind"] != "paper"]
    news.sort(key=lambda l: (-l["weight"], l["id"] * 7919 % 101))      # and not only the earliest of them
    # After a long time away it would be nothing but burglaries, so there are only a few of each sort of thing.
    few = [l for n, l in enumerate(news) if sum(other["kind"] == l["kind"] for other in news[:n]) < 3][:9]
    best = sorted((few + [l for l in news if l not in few])[:9], key=lambda l: l["t"])
    return dict(days=round((village.minute - before) / DAY, 1), since=f"{(left := village.date_of(before)):%A} {left.day} {left:%B}",
                lines=[dict(l, when=when(village, l["t"])) for l in best], more=max(0, len(news) - 9))


def introduction(village):
    """What a newcomer ought to know: who is here, and what they are in the middle of."""
    going_on = []
    case, visit = mystery.open_case(village), stranger.current(village)
    if case:
        going_on.append(dict(text=f"Somebody has taken {case['item']}.", see="Look into it", tab="case"))
    if visit:
        going_on.append(dict(text="A stranger is staying at the pub, and won't say why.", see="What has been seen", tab="stranger"))
    spreading = [s for s in village.stories if gossip.how_wrong(s["versions"][gossip.wildest(s)]) >= 2 and not s.get("invented")]
    if spreading:
        story = max(spreading, key=lambda s: gossip.how_wrong(s["versions"][gossip.wildest(s)]))
        told = gossip.wording(village.people, story["versions"][gossip.wildest(story)])
        going_on.append(dict(text=f"Some people believe that {told}.", see="What really happened", tab="gossip"))
    swap = christmas.this_year(village)
    if swap and not swap["opened"]:
        going_on.append(dict(text="Names have been drawn for Secret Santa.", see="Feel the parcels", tab="presents"))
    for event in village.events[:1]:
        going_on.append(dict(text=f"Today there is {event['name']}, at {village.clock(event['start'])}."
                             .replace("there is carols", "there are carols"), see="", tab=""))
    if (village.today().month, village.today().day) == (10, 31):
        going_on.insert(0, dict(text="It is Hallowe'en. They say the churchyard is best avoided after eight.", see="Read the headstones", tab="churchyard"))
    return dict(fresh=True, name=village.names["village"], people=len(village.living()), going_on=going_on)


def when(village, minute):
    day = village.date_of(minute)
    gone = (village.today() - day).days
    name = {0: "today", 1: "yesterday"}.get(gone, f"{day:%a} {day.day} {day:%b}")
    return f"{name}, {village.clock(minute)}"


# ---------------------------------------------------------------------------
# The answers to the browser's questions. Each returns something JSON can hold.
# ---------------------------------------------------------------------------
def world(keeper, query):
    v = keeper.village
    return dict(version=VERSION, names=v.names, seed=v.seed, flock=sheep.flock(v), ewes=lambs.ewes(v), map=v.map.rows(), places=v.map.places, coats=words.COATS,
                speeds=SPEEDS, others=len(keeper.put_away()), save=str(keeper.save_file.resolve()))


def state(keeper, query):
    v = keeper.village
    since = int(query.get("since", ["0"])[0])
    keeper.heard_from(query.get("who", [""])[0], "away" not in query, "busy" in query, not since)
    waits = bool(keeper.speed) and keeper.hours.waiting()
    today, now = v.today(), v.minute % DAY
    rise, down = almanac.sun_times(today)
    dark = v.is_dark()
    people, lit = [], set()
    for p in v.living():
        people.append([p.id, p.first, p.x, p.y, p.place, p.activity, p.coat, p.hat, p.height,
                       p.age(today), p.dog if p.activity.startswith("walking ") else ""])
        if dark and p.place and p.activity != "asleep":
            lit.add(p.place)
    lines = [dict(l, at=v.clock(l["t"]), on=f"{(day := v.date_of(l['t'])):%a} {day.day} {day:%b}") for l in v.chronicle if l["id"] > since][-60:]
    case = mystery.open_case(v)
    events = [dict(key=e["key"], name=e["name"], at=v.clock(e["start"]), place=v.place_name(e["place"]),
                   on=e["start"] <= now < e["end"], left=e["end"] - now, pair=e.get("pair", [])) for e in v.events if now < e["end"]]
    return dict(unsaved=keeper.unsaved, seed=v.seed, t=v.minute, date=f"{today:%A} {today.day} {today:%B} {today.year}", clock=v.clock(v.minute),
                now=now, rise=rise, down=down, season=v.season(), month=today.month, day=today.day, sky=v.sky(),
                temp=v.weather["temp"], snow=v.weather["snow"], frozen=v.weather["frozen"], speed=0 if waits else keeper.speed, pressed=keeper.speed, waits=waits, rate=keeper.hours.pace(keeper.speed), nap=nap.on_the_page(v, keeper.nap) if keeper.nap else None,
                people=people, looks=(v.brought or {}).get("looks", {}), nicks=nicknames.on_the_map(v), sign=villagesign.on_the_map(v), poster=poster.on_the_map(v), hedge=topiary.on_the_map(v), benches=benches.on_the_map(v), pots=pottery.on_show(v), quilts=quilt.on_show(v), snowman=snowman.on_the_map(v), guy=bonfire.on_the_map(v), mayday=maypole.is_today(v), callers=callers.here(v), favour=favours.waiting(v), kites=kite.on_the_map(v), drying=washing.on_the_map(v), traffic=traffic.on_the_road(v), bins=traffic.bins(v), puddles=rainbow.puddles(v), leaves=sweeping.on_the_map(v), molehills=mole.on_the_map(v), cottage=cottage.on_the_map(v), garden=garden.on_the_map(v), vow=resolutions.waiting_for(v), vowing=resolutions.is_open(v), footing=firstfoot.on_the_map(v), newer=bool(keeper.updater.found and keeper.updater.found["version"]), tin=tin.on_the_map(v), lambs=lambs.on_the_map(v), loose=lambs.is_open(v), valentines=valentines.is_open(v), rainbow=rainbow.on_the_map(v), town=sorted(traffic.in_town(v)), leaking=leaks.is_open(v), jumpers=knitting.worn(v), lost=fog.is_open(v), concert=concert.on_the_map(v), drawing=drawing.in_the_hall(v), wedding=breakfast.in_brief(v), tidy=bestkept.on_the_map(v), dark=powercut.on_the_map(v), pig=pig.on_the_map(v), baking=bool(bakeoff.current(v)), treasure=treasure.on_the_map(v), flood=flood.on_the_map(v), sportsday=bool(sportsday.current(v)), jumble=bool(jumble.current(v)), bounds=bool(bounds.current(v)), straw=straw.on_the_map(v), beast=beast.on_the_map(v), rafts=raft.on_the_map(v), humming=tune.on_the_map(v), wearing=sillydays.on_the_map(v), seaside=seaside.on_the_map(v), asking=asking.on_the_map(v), wall=walling.on_the_map(v), fete=bool(fete.current(v)), pancakes=pancakes.is_today(v), football=football.is_today(v), wassail=wassail.is_today(v), eggs=eggs.on_the_map(v), easter=almanac.easter(today.year).isoformat(), rink=skating.on_the_map(v), post=letters.unread(v), dinner={home: dinner.crackers_left(v, home) for home in dinner.serving(v)}, vicar=next((p.id for p in v.living() if p.job == "vicar"), ""), cats=[[c["name"], c["x"], c["y"], c["colour"]] for c in v.cats], lit=sorted(lit),
                wild=[[w["id"], w["kind"], w["x"], w["y"]] for w in v.wild],
                chats=[c for c in v.chats if v.minute - c[0] < 6], lines=lines, events=events,
                match=next((e["opponent"] for e in v.events if e["key"] == "sport" and "opponent" in e
                            and e["start"] - 10 <= now < e["end"]), ""),
                decor=[e["key"] for e in v.events], papers=v.papers[-1]["number"] if v.papers else 0, case=case["id"] if case else 0,
                you=v.you["id"] if v.you else "", ghosts=ghosts.about(v), haunted=bool(ghosts.tonight(v)),
                presents=bool(christmas.this_year(v)), twins=v.trips["twins"], veg=allotments.on_the_map(v), built=council.on_the_map(v),
                panto=("on" if v.show["script"] and not v.show["done"] else "over" if v.show["done"] else "soon") if v.show else "",
                stranger=[visit["who"], visit["id"] * 100 + len(visit["clues"])] if (visit := stranger.current(v)) else None)


def last_day(v, p):
    """Where somebody's been since this time yesterday: when they got there, and how long it was before they got to the next place."""
    start, found = v.minute - DAY, []
    if not p.alive or p.visiting or not p.log or p.log[0][0] > start and len(p.log) >= 60:
        return []
    for i, (t, place) in enumerate(p.log):
        end = p.log[i + 1][0] if i + 1 < len(p.log) else v.minute
        if end <= start or place not in v.map.places:
            continue
        t = max(t, start)
        if found and found[-1]["place"] == place:                          # out of the door, and back in again
            found[-1]["long"] += end - t
        else:
            found.append(dict(place=place, kind="own" if place == p.home else v.map.places[place]["kind"], name="home" if place == p.home else v.place_name(place, p), at=v.clock(t), since=t - start, long=end - t))
    return found if sum(f["long"] for f in found) > DAY // 2 else []


def whereabouts(v, p):
    if p.id in seaside.away(v):
        return "at the seaside"
    if p.activity == traffic.IN_TOWN:
        return "somewhere in town"
    return "at " + v.place_name(p.place, p) if p.place else f"on the way to {v.place_name(p.going, p)}"


SPIRITS = [(16, "delighted"), (6, "cheerful"), (-3, "all right"), (-12, "out of sorts"), (-1000, "in a proper sulk")]


def spirits(p):
    return next(word for least, word in SPIRITS if p.mood > least)


def roll(keeper, query):
    """Everybody, for the People tab."""
    v = keeper.village
    return [dict(id=p.id, name=p.name, title=p.title(v.today()), age=p.age(v.today()), coat=p.coat,
                 height=p.height, hobby=p.hobby, adult=v.is_adult(p), guest=p.guest, home=p.home, first=p.first, last=p.last,
                 traits=p.traits, house=v.place_name(p.home), doing=p.activity, where=whereabouts(v, p), spirits=spirits(p), level=next(n for n, (least, _) in enumerate(SPIRITS) if p.mood > least))
            for p in sorted(v.living(), key=lambda p: (p.last, -p.age(v.today())))]


def person(keeper, query):
    v = keeper.village
    p = v.people[query["id"][0]]
    today = v.today()

    def named(q):
        return dict(id=q.id, name=q.name)

    family = [dict(named(q), how="housemate") for q in v.living() if q.home == p.home and q is not p]
    for f in family:
        q = v.people[f["id"]]
        if p.partner == q.id:
            f["how"] = "partner" if p.partner else ""
        elif q.id in p.parents:
            f["how"] = "mother" if q.she else "father"
        elif p.id in q.parents:
            f["how"] = "daughter" if q.she else "son"
        elif set(p.parents) & set(q.parents):
            f["how"] = "sister" if q.she else "brother"
    others = [(p.relations.get(q.id, 0), q) for q in v.living() if q.home != p.home]
    others.sort(key=lambda x: -x[0])
    bonds = []
    for key, bond in v.bonds.items():
        pair = key.split("|")
        if p.id in pair:
            q = v.people[pair[0] if pair[1] == p.id else pair[1]]
            if q.alive:
                bonds.append(dict(named(q), kind=bond["kind"], cause=bond.get("cause", "")))
    return dict(tree=families.has_one(p, v), dress=neighbour.may_dress(v, p), diarist=diaries.is_open_to(v, p), meddle=meddling.may_meddle(v), visiting=p.visiting, you=p.you, talk=[[k, o["label"]] for k, o in words.OPENINGS.items()] if v.you and p.alive and p.age(today) >= 5 and resident.may_talk(v, p) else [], adult=v.is_adult(p), id=p.id, name=p.name, first=p.first, age=p.age(today), title=p.title(today), alive=p.alive, moved=p.moved, coat=p.coat, hat=p.hat,
                nick=nicknames.called(v, p), imagined=imaginary.known(v, p), height=p.height, hobby=p.hobby, dog=p.dog, thinking=thoughts.thinking(v, p), spot=v.map.places[p.place]["kind"] if p.place in v.map.places and p.id not in seaside.away(v) and p.activity != traffic.IN_TOWN else "", home=v.place_name(p.home),
                traits=[[t, words.TRAITS[t]] for t in p.traits], activity=p.activity,
                place=whereabouts(v, p), mood=spirits(p),
                family=family, likes=[named(q) for s, q in others[:3] if s > 10],
                dislikes=[named(q) for s, q in others[::-1][:3] if s < -10], bonds=bonds,
                house=p.home if p.home in v.map.places and p.home.startswith("home") else "", ribbon=last_day(v, p), now=v.minute % DAY,
                memories=[dict(named(v.people[who]), good=amount > 0, text=what, when=when(v, t))
                          for t, who, amount, what in p.memories[::-1] if v.people[who].alive][:6],
                diary=[dict(when=when(v, t), text=text) for t, text in p.diary[::-1][:12]])


def why(keeper, query):
    """What was going through somebody's head when they last made up their mind."""
    v = keeper.village
    p = v.people[query["id"][0]]
    reason = v.whys.get(p.id)
    if not p.alive or not reason:
        return dict(first=p.first, rule="", options=[])
    # Two ways of staying at home are still two choices, but the same choice twice is only one.
    odds, total = {}, sum(o[0] for o in reason["options"]) or 1
    for weight, place, doing in reason["options"]:
        label = f"{doing or 'pottering about'}, at {v.place_name(place, p)}"
        odds[label] = odds.get(label, 0) + weight / total
    chosen = next((label for label in odds if p.activity == label.rsplit(", at ", 1)[0]), "")
    if not chosen and reason["options"] and (p.place or p.going) == p.home:
        chosen = next((label for label in odds if label.startswith("pottering about")), "")
    return dict(first=p.first, rule=reason["rule"], activity=p.activity, decided=v.clock(reason["t"]), until=v.clock(p.until) if p.until > v.minute else "",
                chosen=chosen, options=sorted(([label, round(n * 100, 1)] for label, n in odds.items()), key=lambda o: -o[1]),
                weather=round((1 - reason["fine"]) * 100))


def visits(keeper, query):
    return visiting.board(keeper.village)


def travel(keeper, body):
    """Send somebody off, take somebody in, or call somebody home."""
    v = keeper.village
    try:
        if "code" in body:
            said = visiting.receive(v, body["code"])
        elif "home" in body:
            visiting.call_home(v, body["home"])
            said = "They will be on the next bus."
        else:
            visiting.send(v, v.people[body["id"]])
            said = "They are on the bus. Now send the code to your friend."
        keeper.save()                                # a code cannot be un-sent, so do not risk forgetting it
        return dict(ok=True, said=said)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def panto(keeper, query):
    return theatre.programme(keeper.village)


def listen(keeper, query):
    """Put an ear to the hedge."""
    return chatter.listen(keeper.village, query.get("a", [""])[0], query.get("b", [""])[0], int(query.get("t", ["0"])[0]), query.get("place", [""])[0])


def all_cats(keeper, query):
    return cats.board(keeper.village)


def family_tree(keeper, query):
    number = query.get("id", [""])[0]
    try:
        return hearsay.tree(keeper.village, int(number) if number.isdecimal() and len(number) < 9 else None)
    except ValueError:
        return dict(versions=None)


def putting_right(keeper, body):
    try:
        return dict(ok=True, **hearsay.put_right(keeper.village, body["id"], body["who"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_your_mark(keeper, query):
    return welly.page(keeper.village)


def let_it_go(keeper, body):
    v = keeper.village
    try:
        {"begin": lambda: welly.begin(v), "throw": lambda: welly.throw(v, body.get("number"), body.get("turn"), body.get("hard"), body.get("late"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_sofa(keeper, query):
    return goodbye.page(keeper.village)


def must_be_going(keeper, body):
    v = keeper.village
    try:
        {"visit": lambda: goodbye.visit(v), "reply": lambda: goodbye.reply(v, body.get("number"), body.get("minutes"), body.get("move"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def four_in_a_row(keeper, query):
    return oddone.page(keeper.village)


def which_one_is_it(keeper, body):
    v = keeper.village
    try:
        {"deal": lambda: oddone.deal(v), "say": lambda: oddone.say(v, body.get("day"), body.get("number"), body.get("who"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_stop(keeper, query):
    return busqueue.page(keeper.village)


def let_them_on(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"begin": lambda: busqueue.begin(v), "board": lambda: busqueue.board(v, number, body.get("order")), "give_up": lambda: busqueue.give_up(v, number)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def round_the_door(keeper, query):
    return sleepover.page(keeper.village)


def i_can_see_you(keeper, body):
    v = keeper.village
    try:
        {"begin": lambda: sleepover.begin(v), "point": lambda: sleepover.point(v, body.get("number"), body.get("looks"), body.get("who"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_jars(keeper, query):
    return sweets.page(keeper.village)


def fill_the_bag(keeper, body):
    v, number, bag = keeper.village, body.get("number"), body.get("bag")
    try:
        return dict({"invite": lambda: sweets.invite(v), "look": lambda: sweets.look(v, number, bag), "give": lambda: sweets.give(v, number, bag), "ask": lambda: sweets.ask(v, number)}[body["do"]]() or {}, ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_box(keeper, query):
    return sillydays.page(keeper.village)


def out_of_the_box(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, new={"choose": lambda: sillydays.choose(v, body.get("kind")), "persuade": lambda: sillydays.persuade(v, body.get("who"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def have_you_heard(keeper, query):
    return jokes.page(keeper.village)


def tell_a_joke(keeper, body):
    try:
        return dict(jokes.tell(keeper.village, body.get("number"), body.get("joke"), body.get("who")), ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_cup(keeper, query):
    return tealeaves.page(keeper.village)


def turn_the_cup(keeper, body):
    v = keeper.village
    try:
        {"pour": lambda: tealeaves.pour(v), "read": lambda: tealeaves.read(v, body.get("number"), body.get("sign"), body.get("way"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_a_ring(keeper, query):
    return parcel.page(keeper.village)


def stop_the_music(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: parcel.start(v), "finish": lambda: parcel.finish(v, body.get("number"), body.get("order"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def who_has_got_what(keeper, query):
    return givingback.page(keeper.village)


def push_the_barrow(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: givingback.start(v), "finish": lambda: givingback.finish(v, body.get("number"), body.get("steps"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_coach(keeper, query):
    return lunchbox.page(keeper.village)


def find_the_lid(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: lunchbox.start(v), "shut": lambda: lunchbox.shut(v, body.get("number"), body.get("packed"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def four_scarves(keeper, query):
    return threelegged.page(keeper.village)


def tie_them_together(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: threelegged.start(v), "practise": lambda: threelegged.practise(v, number, body.get("pair")), "race": lambda: threelegged.race(v, number, body.get("pairs")), "again": lambda: threelegged.again(v, number)}[body["do"]]()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    shown = threelegged.page(v)["now"]
    if body["do"] == "practise":
        run = shown["tried"][-1]
        return dict(ok=True, run=run, feet=[shown["who"][n]["foot"] for n in run["pair"]])
    return dict(ok=True, result=shown["result"])


def under_the_pillow(keeper, query):
    return tooth.page(keeper.village)


def in_your_socks(keeper, body):
    v, number = keeper.village, body.get("number")
    before = ((v.tooth or {}).get("now") or {}).get("noise", 0)
    try:
        {"start": lambda: tooth.start(v), "tread": lambda: tooth.tread(v, number, body.get("board")), "leave": lambda: tooth.leave(v, number, body.get("what")), "again": lambda: tooth.again(v, number)}[body["do"]]()
        return dict(ok=True, creak=v.tooth["now"]["noise"] > before)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def round_the_chairs(keeper, query):
    return chairs.page(keeper.village)


def lift_the_needle(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        got = {"start": lambda: chairs.start(v), "stop": lambda: chairs.stop(v, number, body.get("turn"), body.get("played")), "again": lambda: chairs.again(v, number), "leave": lambda: chairs.leave(v)}[body["do"]]()
        return dict(ok=True, **(got or {}))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def out_with_the_bats(keeper, query):
    return onetorch.page(keeper.village)


def over_the_plank(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: onetorch.start(v), "go": lambda: onetorch.go(v, number, body.get("who")), "undo": lambda: onetorch.undo(v, number), "again": lambda: onetorch.again(v, number), "help": lambda: onetorch.help_them(v, number),
         "leave": lambda: onetorch.leave(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def pencil_marks(keeper, query):
    return doorframe.page(keeper.village)


def hold_the_pencil(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: doorframe.start(v, body.get("who")), "look": lambda: doorframe.look(v, number, body.get("where")), "mark": lambda: doorframe.mark(v, number, body.get("cm")), "leave": lambda: doorframe.leave(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def whose_coat(keeper, query):
    return wrongcoats.page(keeper.village)


def swap_coats(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: wrongcoats.start(v), "swap": lambda: wrongcoats.swap(v, number, body.get("a"), body.get("b")), "back": lambda: wrongcoats.back(v, number)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_party(keeper, query):
    return imaginary.page(keeper.village)


def sit_down(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: imaginary.start(v), "sit": lambda: imaginary.sit(v, body.get("number"), body.get("chair"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_front_off(keeper, query):
    try:
        return dollshouse.cottage(keeper.village, query.get("id", [""])[0])
    except ValueError as problem:
        raise KeyError(str(problem))


def on_the_kitchen_table(keeper, query):
    return dollshouse.page(keeper.village)


def whose_is_it(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: dollshouse.start(v), "guess": lambda: dollshouse.guess(v, body.get("number"), body.get("home"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def along_the_row(keeper, query):
    return passiton.page(keeper.village)


def one_whisper(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: passiton.start(v), "whisper": lambda: passiton.whisper(v, number, body.get("row")), "tell": lambda: passiton.give_up(v, number)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_window(keeper, query):
    return captions.page(keeper.village)


def one_caption(keeper, body):
    try:
        captions.send(keeper.village, body.get("day"), body.get("text"))
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def round_the_table(keeper, query):
    return winking.page(keeper.village)


def one_wink(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: winking.start(v), "gone": lambda: winking.one_goes(v, number, body.get("out")), "accuse": lambda: winking.accuse(v, number, body.get("who"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_rug(keeper, query):
    return charades.page(keeper.village)


def one_mime(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        {"start": lambda: charades.start(v), "another": lambda: charades.another(v, number), "guess": lambda: charades.guess(v, number, body.get("who")), "act": lambda: charades.act(v, number, body.get("key"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_chalk(keeper, query):
    return hopscotch.page(keeper.village)


def one_hop(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: hopscotch.start(v), "hop": lambda: hopscotch.hop(v, body.get("number"), body.get("to")), "back": lambda: hopscotch.back(v, body.get("number")), "again": lambda: hopscotch.back(v, body.get("number"), True)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_mud(keeper, query):
    return footprints.page(keeper.village)


def whose_feet(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: footprints.start(v), "say": lambda: footprints.say(v, body.get("number"), body.get("order"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_rope(keeper, query):
    return tugofwar.page(keeper.village)


def heave_ho(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: tugofwar.start(v), "choose": lambda: tugofwar.choose(v, body.get("number"), body.get("team")), "shout": lambda: tugofwar.shout(v, body.get("number"), body.get("beat"), body.get("call"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def by_the_cot(keeper, query):
    return babysitting.page(keeper.village)


def there_there(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: babysitting.start(v), "give": lambda: babysitting.give(v, body.get("number"), body.get("want"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_surgery(keeper, query):
    return waitingroom.page(keeper.village)


def who_is_next(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: waitingroom.start(v), "send": lambda: waitingroom.send(v, body.get("number"), body.get("who"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_your_kitchen(keeper, query):
    return haircut.page(keeper.village)


def with_the_scissors(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: haircut.start(v), "finish": lambda: haircut.finish(v, body.get("number"), body.get("cut"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_hall_table(keeper, query):
    return nextdoor.page(keeper.village)


def a_little_shake(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: nextdoor.start(v), "poke": lambda: nextdoor.poke(v, body.get("number"), body.get("way")), "say": lambda: nextdoor.say(v, body.get("number"), body.get("key"))}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def up_the_stairs(keeper, query):
    return bedtime.page(keeper.village)


def and_then(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: bedtime.start(v, body.get("who"), body.get("hero")), "tell": lambda: bedtime.tell(v, body.get("page"), body.get("key")), "stop": lambda: bedtime.stop(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def cat_watching(keeper, query):
    got, star = catwatch.tally(keeper.village)
    return dict(seen=catwatch.seen(keeper.village), got=got, star=star, need=catwatch.STAR)


def round_its_neck(keeper, body):
    v, number = keeper.village, body.get("cat")
    do = {"tie": lambda: labels.tie(v, number, body.get("asks")), "off": lambda: labels.take_off(v, number), "look": lambda: catwatch.look(v, number), "read": lambda: labels.read(v, number), "show": lambda: labels.show(v, number)}[body["do"]]
    try:
        return dict(ok=True, said=do() or "")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def chamber(keeper, query):
    return council.board(keeper.village)


def address(keeper, body):
    """Put down a motion, or have a word with somebody about one."""
    v = keeper.village
    try:
        if body["do"] == "propose":
            return dict(ok=True, said=council.propose(v, body["key"], body.get("subject", "")))
        return dict(ok=True, said=council.speak(v, body["id"], body["argument"], body["side"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def river(keeper, query):
    return fishing.board(keeper.village)


def angle(keeper, body):
    """Cast, or pull."""
    try:
        return dict(ok=True, **(fishing.cast(keeper.village, body["bait"]) if body["do"] == "cast" else fishing.pull(keeper.village)))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def cracker(keeper, body):
    """Two people, one bang."""
    try:
        return dict(ok=True, **dinner.pull(keeper.village, str(body["place"])))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def letter_box(keeper, query):
    return letters.pile(keeper.village)


def correspond(keeper, body):
    """Post a letter, or open one."""
    v = keeper.village
    try:
        if body["do"] == "read":
            letters.opened(v, int(body["id"]))
            return dict(ok=True, said="")
        if body["do"] == "reply":
            letters.reply(v, int(body["id"]), body["what"])
            return dict(ok=True, said="It’s in the box. They’ll have it by tomorrow.")
        letters.write(v, v.people[body["to"]], body["topic"], v.people.get(body.get("about")))
        return dict(ok=True, said="It has gone in the box. You heard it land.")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def snow_page(keeper, query):
    return snowman.page(keeper.village)


def dress_up(keeper, body):
    """Give the snowman a hat, or take it away again."""
    try:
        snowman.dress(keeper.village, body["part"], body["choice"])
        return dict(ok=True, said="")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def rink_page(keeper, query):
    return skating.page(keeper.village)


def take_to_the_ice(keeper, body):
    """Skate whatever has been drawn, and hold up the marks."""
    try:
        return dict(ok=True, **skating.skate(keeper.village, body["points"], body["who"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def fete_page(keeper, query):
    return fete.page(keeper.village)


def have_a_go(keeper, body):
    """One of the stalls at the fete."""
    v = keeper.village
    try:
        said = (fete.guess(v, body["pounds"], body["ounces"]) if body["do"] == "guess" else
                fete.award(v, body["prize"], body["who"]) if body["do"] == "award" else fete.shy(v, body["hits"]))
        return dict(ok=True, said=said)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def egg_page(keeper, query):
    return eggs.page(keeper.village)


def pick_up_egg(keeper, body):
    try:
        return dict(ok=True, **eggs.find(keeper.village, body["n"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def race_page(keeper, query):
    return pancakes.page(keeper.village)


def run_with_pan(keeper, body):
    try:
        return dict(ok=True, **pancakes.run(keeper.village, body["seconds"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def diary_shelf(keeper, query):
    return diaries.shelf(keeper.village)


def read_diary(keeper, body):
    """This is a POST because it leaves a mark: they will know that somebody has been at it."""
    try:
        return dict(ok=True, **diaries.read(keeper.village, body["id"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def jigsaw_table(keeper, query):
    return jigsaw.page(keeper.village)


def jigsaw_move(keeper, body):
    try:
        return dict(ok=True, said=jigsaw.play(keeper.village, body["do"], body.get("n"), body.get("who")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def museum_cabinet(keeper, query):
    return museum.page(keeper.village)


def museum_visitor(keeper, body):
    try:
        return dict(ok=True, said=museum.speak_up(keeper.village, body["do"], body["id"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def tower(keeper, query):
    return bells.page(keeper.village)


def ring(keeper, body):
    try:
        return dict(ok=True, **bells.rung(keeper.village, body["piece"], body["off"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def match_page(keeper, query):
    return football.page(keeper.village)


def penalties(keeper, body):
    try:
        return dict(ok=True, **football.played(keeper.village, body["end"], body["scored"], body["saved"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def orchard_page(keeper, query):
    return wassail.page(keeper.village)


def sing_to_tree(keeper, body):
    try:
        return dict(ok=True, **wassail.sing(keeper.village, body["tree"], body["first"], body["second"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def shop_counter(keeper, query):
    return dated(keeper, counter.page(keeper.village))


def dated(keeper, page):
    """A page that is different every day says which day it was, and the browser says so again when you do anything on it."""
    return dict(page, day=keeper.village.minute // DAY)


def too_late(keeper, body):
    """Whether midnight has come and gone since the browser was given the page. At a gallop that is every sixteen seconds."""
    return "day" in body and body["day"] != keeper.village.minute // DAY


def hand_over(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. The shop has shut and opened again since then.")
    try:
        return dict(ok=True, **counter.serve(keeper.village, body["item"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def dartboard(keeper, query):
    return darts.page(keeper.village)


def throw_a_dart(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        if do == "throw":
            return dict(ok=True, **darts.throw(v, body.get("n"), body.get("x"), body.get("y")))
        if do == "start":
            return dict(ok=True, **darts.start(v, body.get("with")))
        return dict(ok=True, **{"half": darts.half, "stop": darts.stop}[do](v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def windowsill(keeper, query):
    return chorus.page(keeper.village)


def name_that_bird(keeper, body):
    try:
        return chorus.guess(keeper.village, body["day"], body["call"], body["bird"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def broom_cupboard(keeper, query):
    return sweeping.page(keeper.village)


def sweep_up(keeper, body):
    try:
        if body["do"] == "finish":
            return dict(ok=True, **sweeping.finish(keeper.village, body["swept"]))
        return dict(ok=True, **sweeping.heap(keeper.village, {"look": "look", "jump": "jump"}[body["do"]]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def number_twelve(keeper, query):
    return busride.page(keeper.village)


def tickets_please(keeper, body):
    try:
        what, day, go = body["do"], body["day"], body["go"]
        if what in ("board", "arrive"):
            return dict(ok=True, **{"board": busride.board, "arrive": busride.arrive}[what](keeper.village, day, go))
        return dict(ok=True, **{"answer": busride.answer}[what](keeper.village, day, go, body["answers"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def after_the_rain(keeper, query):
    return rainbow.page(keeper.village)


def to_the_end(keeper, body):
    try:
        return dict(ok=True, **rainbow.look(keeper.village, body["day"], body["goes"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bus_shelter(keeper, query):
    return traffic.page(keeper.village)


def on_the_line(keeper, query):
    return washing.page(keeper.village)


def take_it_home(keeper, body):
    try:
        return dict(ok=True, **{"take": washing.take, "ask": washing.ask}[body["do"]](keeper.village, body["day"], body["homes"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_bridge(keeper, query):
    return sticks.page(keeper.village)


def let_go(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"drop": lambda: sticks.drop(v, body["number"], body["turn"], body["lane"]), "again": lambda: sticks.again(v, body["number"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def stuck_in(keeper, query):
    return scrapbook.page(keeper.village)


def dining_table(keeper, query):
    return railway.page(keeper.village)


def shunt(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"move": lambda: railway.move(v, body["number"], body["siding"], body["many"], body["fetch"]), "ask": lambda: railway.ask(v, body["number"]),
                                   "again": lambda: railway.again(v, body["number"]), "send": lambda: railway.send(v, body["number"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def pattern_book(keeper, query):
    return knitting.page(keeper.village)


def knit_one(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"knit": lambda: knitting.knit(v, body["number"], body["grid"]), "ask": lambda: knitting.ask(v), "give": lambda: knitting.give(v, body["who"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def drip_drip(keeper, query):
    return dated(keeper, leaks.page(keeper.village))


def under_the_drips(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. Somebody has emptied everything, and put it away.")
    v = keeper.village
    try:
        return dict(ok=True, said={"put": lambda: leaks.put(v, body["pot"], body["at"]), "ask": lambda: leaks.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def lost_in_it(keeper, query):
    return dated(keeper, fog.page(keeper.village))


def found_a_door(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday, and it has all blown away.")
    try:
        return dict(ok=True, **fog.knock(keeper.village, body["place"], body["steps"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_wind(keeper, query):
    return dated(keeper, kite.page(keeper.village))


def hold_the_string(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday, and the wind has changed.")
    v = keeper.village
    try:
        if body["do"] == "paint":
            return dict(ok=True, said=kite.paint(v, body["look"]))
        return dict(ok=True, **{"finish": kite.finish}[body["do"]](v, body["clouds"], body["snapped"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def far_field(keeper, query):
    return dated(keeper, sheep.page(keeper.village))


def lie_down(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. They have all got out again.")
    try:
        return dict(ok=True, **sheep.finish(keeper.village, body["penned"], body["seconds"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def editors_desk(keeper, query):
    return desk.page(keeper.village)


def to_the_printer(keeper, body):
    try:
        return dict(ok=True, **desk.send(keeper.village, body["picks"], body["photo"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_gap(keeper, query):
    return dated(keeper, walling.page(keeper.village))


def mend_the_gap(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. There is a different heap this morning.")
    try:
        return dict(ok=True, **walling.build(keeper.village, body["layers"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def by_the_road(keeper, query):
    return dated(keeper, asking.page(keeper.village))


def give_directions(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. They have been asleep in the van.")
    try:
        return dict(ok=True, **asking.tell(keeper.village, body["program"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def marsh_page(keeper, query):
    return dated(keeper, marsh.page(keeper.village))


def walk_the_marsh(keeper, body):
    if too_late(keeper, body):
        return dict(ok=False, said="That was yesterday. The marsh has moved about in the night.")
    try:
        if body.get("do") == "sniff":
            return dict(ok=True, **marsh.sniff(keeper.village))
        return dict(ok=True, **marsh.step(keeper.village, body["cell"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def porch(keeper, query):
    return hopes.page(keeper.village)


def see_to_it(keeper, body):
    try:
        if body.get("do") == "grant":
            return dict(ok=True, **hopes.grant(keeper.village, body["n"]))
        return dict(ok=True, **hopes.guess(keeper.village, body["n"], body["who"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def photographs(keeper, query):
    return album.page(keeper.village)


def say_cheese(keeper, body):
    try:
        if body.get("do") == "remove":
            return dict(ok=True, **album.remove(keeper.village, body["n"]))
        return dict(ok=True, **album.take(keeper.village, body["place"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bonfire_page(keeper, query):
    return bonfire.page(keeper.village)


def bonfire_move(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        if do == "dress":
            return dict(ok=True, **bonfire.dress(v, body["part"], body["thing"]))
        if do == "fate":
            return dict(ok=True, **bonfire.decide(v, body["fate"]))
        if do == "plan":
            return dict(ok=True, **bonfire.plan(v, body["kinds"]))
        return dict(ok=True, **bonfire.light(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def maypole_page(keeper, query):
    return maypole.page(keeper.village)


def strike_up(keeper, body):
    try:
        return dict(ok=True, **maypole.dance(keeper.village, body["ribbons"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def domino_table(keeper, query):
    return dominoes.page(keeper.village)


def domino_move(keeper, body):
    v, do, turn = keeper.village, body.get("do"), body.get("turn")
    try:
        if do == "start":
            return dict(ok=True, **dominoes.start(v, body.get("with")))
        if do == "play":
            return dict(ok=True, **dominoes.play(v, turn, body.get("tile"), body.get("end")))
        if do == "count":
            return dict(ok=True, **dominoes.count(v, body.get("on")))
        if do == "stop":
            return dict(ok=True, **dominoes.stop(v))
        return dict(ok=True, **{"knock": dominoes.knock, "check": dominoes.check, "next": dominoes.carry_on}[do](v, turn))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bestkept_page(keeper, query):
    return bestkept.page(keeper.village)


def tidy_up(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "tidy":
            return dict(ok=True, **bestkept.tidy(v, body["n"]))
        {"ask": lambda: bestkept.ask(v, body["job"], body["who"])}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def year_ahead(keeper, query):
    pages = scrapbook.page(keeper.village)["pages"]
    return dict(coming=yearahead.coming(keeper.village), shut=yearahead.shut(keeper.village), begun=dict(unfinished.everything(keeper.village)),
                stars=[p["page"] for p in pages if p["star"]], wants={p["page"]: p["wants"] for p in pages if not p["star"]})


def at_the_door(keeper, query):
    return favours.page(keeper.village)


def oblige(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"answer": lambda: favours.answer(v, body["yes"]), "take": lambda: favours.take(v, body["who"]), "peek": lambda: favours.peek(v), "feed": lambda: favours.feed(v),
                                   "reply": lambda: favours.reply(v, body["how"]), "owed": lambda: favours.call_in(v, body["who"], body["what"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_beach(keeper, query):
    return seaside.page(keeper.village)


def who_is_that(keeper, body):
    try:
        return dict(ok=True, said=seaside.find(keeper.village, body["at"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def stuck_in_the_head(keeper, query):
    return tune.page(keeper.village)


def where_from(keeper, body):
    try:
        return dict(ok=True, said=tune.ask(keeper.village, body["who"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def boatyard(keeper, query):
    return raft.page(keeper.village)


def launch(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "try":
            return dict(ok=True, **raft.try_out(v, body["layout"], body["crew"]))
        return dict(ok=True, said={"enter": lambda: raft.enter(v, body["layout"], body["crew"], body["name"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_beast(keeper, query):
    return beast.page(keeper.village)


def name_the_beast(keeper, body):
    v = keeper.village
    try:
        said = {"accuse": lambda: beast.accuse(v, body["cat"]), "decide": lambda: beast.decide(v, body["tell"])}[body["do"]]()
        return dict(ok=True, said=said)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def scarecrows(keeper, query):
    return straw.page(keeper.village)


def good_morning(keeper, body):
    v = keeper.village
    try:
        {"guess": lambda: straw.guess(v, body["n"], body["who"]), "speak": lambda: straw.speak(v, body["n"]),
         "build": lambda: straw.build(v, body["head"], body["coat"], body["hat"], body["holds"], body["title"])}[body["do"]]()
        return dict(ok=True, said=straw.current(v)["said"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def parish(keeper, query):
    return bounds.page(keeper.village)


def with_sticks(keeper, body):
    v = keeper.village
    try:
        {"ask": lambda: bounds.ask(v, body["ours"]), "walk": lambda: bounds.walk(v, body["ours"]), "ditch": lambda: bounds.ditch(v, body["answer"])}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def stall(keeper, query):
    return jumble.page(keeper.village)


def mind_the_stall(keeper, body):
    v = keeper.village
    try:
        {"serve": lambda: jumble.serve(v, body["under"]), "price": lambda: jumble.price(v, body["pence"]), "vase": lambda: jumble.vase(v, body["sell"])}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def sports_page(keeper, query):
    return sportsday.page(keeper.village)


def hold_the_tape(keeper, body):
    v = keeper.village
    try:
        {"call": lambda: sportsday.call(v, body["race"], body["first"], body["cheat"])}[body["do"]]()
        race = sportsday.page(v)["races"][body["race"]]
        return dict(ok=True, said=["No marks. ", "One mark. ", "Two marks. "][race["called"]["marks"]] + race["truth"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def lanes(keeper, query):
    return flood.page(keeper.village)


def sandbags(keeper, body):
    v = keeper.village
    try:
        got = {"lay": lambda: flood.lay(v, body["lane"], body["bags"]), "ask": lambda: dict(where=flood.ask(v, body["lane"], body["bags"]))}[body["do"]]()
        return dict(ok=True, **got)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def chart(keeper, query):
    return treasure.page(keeper.village)


def with_the_map(keeper, body):
    v = keeper.village
    try:
        got = {"mend": lambda: treasure.mend(v, body["strips"]), "dig": lambda: treasure.dig(v, body["x"], body["y"])}[body["do"]]()
        return dict(ok=True, found=bool(got and got[0]), said=got[1] if got else "")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def kitchen(keeper, query):
    return bakeoff.page(keeper.village)


def in_the_oven(keeper, body):
    v = keeper.village
    try:
        {"bake": lambda: bakeoff.bake(v, body["mix"], body["tasters"]), "enter": lambda: bakeoff.enter(v, body["mix"])}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def pig_page(keeper, query):
    return pig.page(keeper.village)


def after_the_pig(keeper, body):
    v = keeper.village
    try:
        got = {"look": lambda: pig.look(v, body["spot"]), "shoo": lambda: pig.shoo(v, body["way"]), "again": lambda: pig.again(v), "ask": lambda: pig.ask(v),
               "scratch": lambda: pig.scratch(v, body["x"], body["y"]), "feed": lambda: pig.feed(v, body["food"])}[body["do"]]()
        return dict(ok=True, **(got or {}))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_dark(keeper, query):
    return powercut.page(keeper.village)


def by_candlelight(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "turn":
            return dict(ok=True, **powercut.turn(v, body["n"]))
        {"choose": lambda: powercut.choose(v, body["part"], body["n"])}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def breakfast_page(keeper, query):
    return breakfast.page(keeper.village)


def arrange_the_breakfast(keeper, body):
    v = keeper.village
    try:
        {"sit": lambda: breakfast.sit(v, body["who"], body["seat"]), "clear": lambda: breakfast.clear(v), "bake": lambda: breakfast.bake(v, body["cake"]), "write": lambda: breakfast.write(v, body["lines"])}[body.get("do")]()
        return dict(ok=True, **breakfast.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def crib_table(keeper, query):
    return crib.page(keeper.village)


def crib_move(keeper, body):
    v, do, turn = keeper.village, body.get("do"), body.get("turn")
    try:
        return dict(ok=True, **{"start": lambda: crib.start(v, body["with"]), "throw": lambda: crib.throw(v, turn, body["cards"]), "play": lambda: crib.play(v, turn, body["card"]), "next": lambda: crib.deal_again(v, turn),
                                "advise": lambda: crib.advise(v, turn), "stop": lambda: crib.stop(v)}[do]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def drawing_class(keeper, query):
    return drawing.page(keeper.village)


def with_a_crayon(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        {"names": lambda: drawing.name_them(v, body["names"]), "pin": lambda: drawing.pin_up(v, body["lines"]), "take": lambda: drawing.take_down(v, body["day"])}[do]()
        return dict(ok=True, **drawing.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bandstand(keeper, query):
    return concert.page(keeper.village)


def baton(keeper, body):
    try:
        return dict(ok=True, **concert.conduct(keeper.village, body["n"], body["gaps"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def doorstep(keeper, query):
    return callers.page(keeper.village)


def open_the_door(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        {"ask": lambda: callers.ask(v, body["n"]), "guess": lambda: callers.guess(v, body["n"], body["who"])}[do]()
        return dict(ok=True, **callers.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def band_page(keeper, query):
    return band.page(keeper.village)


def strike_up_the_band(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        {"keep": lambda: band.keep(v, body["tune"], body["pace"]), "choose": lambda: band.choose(v, body["tune"], body["pace"], body["name"])}[do]()
        return dict(ok=True, **band.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def horoscope_page(keeper, query):
    return horoscope.page(keeper.village)


def have_them_done(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        {"cast": lambda: horoscope.cast(v)}[do]()
        return dict(ok=True, **horoscope.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def supper_page(keeper, query):
    return supper.page(keeper.village)


def seat_somebody(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        {"sit": lambda: supper.sit(v, body["who"], body["seat"]), "clear": lambda: supper.clear(v)}[do]()
        return dict(ok=True, **supper.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def sky_page(keeper, query):
    turn = query.get("turn", ["0"])[0]
    return stars.page(keeper.village, int(turn) if turn.isascii() and turn.isdigit() and len(turn) < 4 else 0)


def star_chart(keeper, query):
    return stars.chart(keeper.village)


def point_at(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        got = {"look": lambda: stars.look(v), "found": lambda: stars.found(v, body["key"], body["stars"]), "name": lambda: stars.make_up(v, body["lines"], body["name"], body["turn"]),
               "rub out": lambda: stars.rub_out(v, body["id"]), "wish": lambda: stars.make_a_wish(v, body["key"]),
               "point": lambda: stars.point(v, body["key"]), "draw": lambda: stars.draw(v)}[do]()
        return dict(ok=True, **got, **stars.page(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def wireless_page(keeper, query):
    """What is on. With ?tape=, something that was on earlier."""
    if "tape" not in query:
        return wireless.page(keeper.village)
    try:
        begins = query["tape"][0]
        return dict(ok=True, **wireless.tape(keeper.village, int(begins) if begins.isascii() and begins.isdigit() and len(begins) < 5 else -1))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def turn_the_dial(keeper, body):
    v, do = keeper.village, body.get("do")
    try:
        if do == "found":
            return dict(ok=True, **wireless.found(v, body["key"]))
        if do == "fill":
            wireless.fill(v, body["letters"])
            return dict(ok=True)
        if do == "check":
            return dict(ok=True, **wireless.check(v, body["letters"]))
        if do == "ask":
            return dict(ok=True, **wireless.ask(v, body["who"], body["say"], body["tune"]))
        return dict(ok=True, **{"write": wireless.write_down, "hint": wireless.ask_for_a_hint, "bench": wireless.sit_down}[do](v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def crossword_page(keeper, query):
    return crossword.page(keeper.village)


def crossword_move(keeper, body):
    v, do = keeper.village, body.get("do")
    if "week" in body and body["week"] != crossword.current(v)["week"]:
        return dict(ok=False, turned=True, said="The Gazette has come, and there is a new crossword.")
    try:
        if do == "check":
            return dict(ok=True, **crossword.check(v))
        if do == "ask":
            return dict(ok=True, **crossword.ask(v, body["n"], body["down"]))
        return dict(ok=True, **crossword.fill(v, body["letters"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def worth_doing(keeper, query):
    return today_list.suggestions(keeper.village)


def yearbook(keeper, query):
    return annual.shelf(keeper.village)


def plots(keeper, query):
    return allotments.board(keeper.village)


def dig(keeper, body):
    """One job a day on the allotments."""
    try:
        return dict(ok=True, said=allotments.act(keeper.village, body["job"], body))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def direct(keeper, body):
    v = keeper.village
    if "play" in body:
        theatre.choose_play(v, body["play"])
    else:
        theatre.recast(v, body["slot"], v.people[body["id"]])
    return theatre.programme(v)


def rumours(keeper, query):
    v = keeper.village
    answer = []
    for story in v.stories[::-1][:25]:
        told, wild = gossip.most_told(story), gossip.wildest(story)
        believers = sum(1 for i in story["heard"].values() if i == wild)
        # Follow the wildest version back to the truth, one slip at a time.
        chain, index = [], wild
        while index >= 0:
            version = story["versions"][index]
            chain.append(dict(text=gossip.wording(v.people, version), when=when(v, version["t"]),
                              by=v.people[version["by"]].name if version["by"] else "",
                              to=v.people[version["to"]].name if version["to"] else "", teller=version["by"], told=version["to"]))
            index = version["parent"]
        answer.append(dict(id=story["id"], who=[story["who"]], truth=chain[-1]["text"], wildest=chain[0]["text"], believers=believers, told=gossip.wording(v.people, story["versions"][told]),
                           chain=chain[::-1], heard=len(story["heard"]), of=len(v.living()),
                           invented=story.get("invented", False), when=when(v, story["t"]), versions=len(story["versions"]), straight=told == 0))
    return answer


def paper(keeper, query):
    v = keeper.village
    if not v.papers:
        return None
    wanted = int(query.get("n", ["0"])[0])
    issue = next((p for p in v.papers if p["number"] == wanted), v.papers[-1])
    return dict(issue, first=v.papers[0]["number"], last=v.papers[-1]["number"])


def case(keeper, query):
    v = keeper.village
    answer = dict(solved=v.solved, total=len([c for c in v.cases if c["status"] != "open"]), case=None, past=mystery.casebook(v))
    if v.cases:
        c = v.cases[-1]
        # The culprit's name stays on the server until the case is closed.
        answer["case"] = dict(id=c["id"], item=c["item"], place=v.place_name(c["place"]), kind=v.map.places[c["place"]]["kind"], finder_id=c["finder"], taken=v.clock(c["taken"]),
                              found=when(v, c["found"]), finder=v.people[c["finder"]].name, clues=c["clues"],
                              status=c["status"], guesses=c["guesses"], asked=c["asked"], accused=c["accused"],
                              days_left=max(0, 7 - (v.minute - c["found"]) // DAY), heard=favours.heard(v, "case", c["id"]), owed=[p.first for p in favours.owing(v)], told=mystery.told(v, c))
        if c["status"] != "open":
            answer["case"].update(culprit_id=c["culprit"], culprit=v.people[c["culprit"]].name, motive=c["motive"], how=mystery.explained(v, c))
    return answer


def register(keeper, query):
    """The parish register, newest first."""
    v = keeper.village
    return [dict(year=v.date_of(l["t"]).year, date=f"{v.date_of(l['t']).day} {v.date_of(l['t']):%B}", kind=l["kind"],
                 text=l["text"]) for l in v.annals[::-1]]


def households(keeper, query):
    """Every cottage: who lives there, and who used to."""
    v, found = keeper.village, []
    today = v.today()
    for home, place in v.map.places.items():
        if not home.startswith("home"):
            continue
        people = sorted((p for p in v.living() if p.home == home and not p.guest), key=lambda p: p.born)
        before = {}
        for p in v.people.values():
            if not p.alive and p.home == home and not p.guest and not p.visiting:
                group = before.setdefault((p.left, p.moved), dict(moved=p.moved, year=v.date_of(p.left).year, people=[]))
                group["people"].append(dict(id=p.id, name=p.name))
        found.append(dict(id=home, name=v.place_name(home), before=[before[key] for key in sorted(before, reverse=True)],
                          people=[dict(id=p.id, name=p.name, age=p.age(today), title=p.title(today), coat=p.coat, hat=p.hat, height=p.height)
                                  for p in people]))
    return sorted(found, key=lambda h: h["name"])


def family_trees(keeper, query):
    return families.page(keeper.village)


def league(keeper, query):
    v = keeper.village
    now = sport.current_league(v)
    top = sorted(now["tally"].items(), key=lambda t: -t[1])[:5]
    return dict(sport=now["sport"], year=now["year"], home=v.names["village"], log=now.get("log", [])[::-1],
                last=dict(now["last"], score=sport.score(v.names["village"], now["last"]), highlights=sport.highlights(v, now["last"])) if now["last"] else None,
                next=sport.next_opponent(v), top=[dict(id=i, name=v.people[i].name, score=n) for i, n in top],
                about=[[name, sport.ABOUT[name]] for name in sorted(now["rivals"]) if name in sport.ABOUT],
                table=[[name, r["played"], r["won"], r["drawn"], r["lost"], r["points"]] for name, r in sport.table(now)])


def notebook(keeper, query):
    v = keeper.village
    pages, month = [], v.today().month
    for key, (name, months, hours, _, _, _, text, hint) in wildlife.CREATURES.items():
        found = key in v.notebook
        page = dict(kind=key, found=found, name=name if found or key != "stag" else "", text=text if found else hint, when=when(v, v.notebook[key]) if found else "")
        if found or key != "stag":                                               # nobody will tell you when to look for that
            last = wildlife.last_seen(v, key)
            page.update(months=sorted(months), when_to_look=hours, due="now" if wildlife.about_now(v, key) else "month" if month in months else "later",
                        next=next(m for m in ((month + n) % 12 + 1 for n in range(12)) if m in months),
                        last=dict(id=last[1].id, name=last[1].name, when=when(v, last[0]).split(",")[0]) if last else None)
        pages.append(page)
    keenest = wildlife.keenest(v, v.minute - 7 * 1440)
    return dict(pages=pages, month=month, prints={wild: print_ for print_, wild in footprints.FOUND.items()}, keenest=dict(id=keenest.id, name=keenest.name) if keenest else None)


def spot(keeper, body):
    v = keeper.village
    return wildlife.spot(v, body["id"]) or dict(gone=True)


def churchyard(keeper, query):
    return resting.page(keeper.village)


def by_the_stone(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"flowers": lambda: resting.leave(v, body.get("who"), body.get("kind")), "words": lambda: resting.inscribe(v, body.get("who"), body.get("words"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bring(keeper, body):
    v = keeper.village
    return ghosts.bring(v, body["stone"], v.people[body["id"]])


def you(keeper, query):
    """How you are getting on, or if you have not moved in, what there is to choose from."""
    here = resident.standing(keeper.village)
    if here:
        doormat = settling.page(keeper.village)
        return dict(here, local=here["local"] - doormat["sooner"], doormat=doormat, about=settling.about(keeper.village))
    return dict(id="", traits=[[t, d] for t, d in words.TRAITS.items()], hobbies=list(words.HOBBIES), coats=list(words.COATS),
                        hats=words.HATS, heights=words.HEIGHTS)


def move_in(keeper, body):
    try:
        picked = neighbour.looks(body)
        me = resident.move_in(keeper.village, body)
        neighbour.looking_like(keeper.village, me, picked)
        return dict(id=me.id)
    except ValueError as problem:
        return dict(problem=str(problem))


def move_out(keeper, body):
    resident.move_out(keeper.village)
    return dict(id="")


def outing(keeper, body):
    try:
        return dict(said=resident.go(keeper.village, body["place"]))
    except ValueError:
        return dict(said="You are away. They will expect you when they see you.")


def dog(keeper, body):
    """Get one if there is a name for it, and otherwise take it out."""
    try:
        if body.get("name"):
            return dict(said=resident.get_a_dog(keeper.village, body["name"]) or "It is under the table, eating something. Best not to ask.")
        return dict(said=resident.walk_the_dog(keeper.village))
    except ValueError as problem:
        said = str(problem)
        return dict(said=said[0].upper() + said[1:] + ".")


def talk(keeper, body):
    v = keeper.village
    return dict(said=resident.talk(v, v.people[body["id"]], body["how"]))


def quiz_paper(keeper, query):
    return dated(keeper, quiz.paper(keeper.village))


def quiz_answer(keeper, body):
    if too_late(keeper, body):
        return dict(quiz_paper(keeper, body), note="Midnight struck while you were thinking, so this is another day's quiz.")
    if "look" in body:
        return dated(keeper, quiz.look(keeper.village, int(body["number"]), int(body["look"])))
    return dated(keeper, quiz.answer(keeper.village, int(body["number"]), int(body["choice"])))


def presents(keeper, query):
    return christmas.under_the_tree(keeper.village)


def choose_present(keeper, body):
    christmas.choose(keeper.village, int(body["number"]))
    return christmas.under_the_tree(keeper.village)


def visitor(keeper, query):
    """The stranger at the pub, or the last one there was."""
    v = keeper.village
    if not v.visits:
        return None
    visit = v.visits[-1]
    here, guest = visit["status"] == "here", v.people[visit["who"]]
    known = [x for x in v.visits if x["status"] == "known"]
    past = [x for x in known if x["guess"]]
    believers, left, clues = {}, set(words.SECRETS), []
    for who, key in visit["beliefs"].items():
        if v.people[who].alive:
            believers.setdefault(stranger.theory_name(key), []).append(dict(id=who, name=v.people[who].name))
    for c in visit["clues"]:
        # What each clue ruled out would be giving it away, so that's only for afterwards.
        after = left & stranger.fitting([c["number"]])
        clues.append(dict(dict(number=c["number"], text=c["text"], who=c["by"], by=v.people[c["by"]].name, when=when(v, c["t"])), **({} if here else dict({"not": sorted(left - after)}))))
        left = after
    looks = lambda p: dict(coat=p.coat, hat=p.hat)
    # The secret stays on the server until the stranger owns up.
    return dict(here=here, visit=visit["id"], id=guest.id, name=guest.name, looks=looks(guest), since=when(v, visit["t"]).split(",")[0], leaving=visit["due"] is not None, clues=clues,
                theories=[[t, n, believers.get(t, [])] for t, n in stranger.theories(v, visit)], guess=visit["guess"], heard=favours.heard(v, "stranger", visit["id"]), owed=[p.first for p in favours.owing(v)] if here else [],
                choices=[[k, s["guess"]] for k, s in sorted(words.SECRETS.items(), key=lambda s: s[1]["guess"])],
                answer=visit.get("answer", ""), truth="" if here else visit["secret"],
                right=sum(x["guess"] == x["secret"] for x in past), guessed=len(past),
                past=[dict(visit=x["id"], id=x["who"], name=v.people[x["who"]].name, looks=looks(v.people[x["who"]]), truth=x["secret"], guess=x["guess"], answer=x.get("answer", ""),
                           date=f"{v.date_of(x['t']):%B %Y}") for x in known[::-1] if x is not visit and x["who"] in v.people])


def theorise(keeper, body):
    return dict(ok=stranger.guess(keeper.village, body["key"]))


def bonds(keeper, query):
    """Everybody and their attachments, for the 'who likes whom' picture."""
    v = keeper.village
    people = sorted(v.living(), key=lambda p: (int(p.home[4:]) if p.home[4:].isdigit() else 99, p.born))
    ties = [dict(a=key.split("|")[0], b=key.split("|")[1], kind=b["kind"], cause=b.get("cause", ""))
            for key, b in v.bonds.items()]
    ties += [dict(a=p.id, b=p.partner, kind="married", cause="") for p in people if p.partner and p.id < p.partner]
    alive = {p.id for p in people}
    return dict(people=[dict(id=p.id, name=p.name, home=p.home, coat=p.coat) for p in people],
                ties=[t for t in ties if t["a"] in alive and t["b"] in alive], watch=feelings.worth_watching(v), ask=sorted((dict(id=p.id, name=p.name) for p in people if feelings._talks(v, p)), key=lambda p: p["name"]))


def about_two_people(keeper, query):
    try:
        return feelings.between(keeper.village, query.get("a", [""])[0], query.get("b", [""])[0])
    except ValueError as problem:
        said = str(problem)
        return dict(trouble=said[0].upper() + said[1:] + ".")


def sayable(keeper, query):
    v = keeper.village
    return meddling.rumours_today(v, v.people[query["id"][0]])


def meddle(keeper, body):
    v = keeper.village
    person, how = v.people[body["id"]], body["how"]
    if not person.alive:
        raise ValueError("Too late.")
    if how == "pie":
        said = meddling.leave_a_pie(v, person)
    elif how == "tea":
        said = meddling.invite_to_tea(v, person, v.people[body["other"]])
    else:
        said = meddling.whisper(v, person, v.people[body["other"]], body["key"])
    return dict(said=said or "You have meddled enough for one day.")


def welcome(keeper, query):
    away, keeper.away = keeper.away, None
    return away


def down_there(keeper, query):
    village = keeper.village
    you = village.people.get(village.you["id"]) if village.you else None
    return dict(mine=you.home if you else "", dog=you.dog if you else "", seek=hideseek.page(village), balloon=balloon.page(village), snaps=camera.had(village), bicycle=bicycle.page(village), snowballs=snowballs.page(village), digs=detector.on_foot(village), **onfoot.page(village))


def in_the_field(keeper, query):
    """All three fields, and the one that you're in the middle of, if you are, and if it's one that you've got to yet."""
    v, n = keeper.village, query.get("n", [""])[0]
    try:
        return dict(carpark.page(v), muddle=carpark.muddle(v, int(n)) if n.isascii() and n.isdigit() and len(n) < 4 else None)
    except ValueError:
        return dict(carpark.page(v), muddle=None)


def at_the_gate(keeper, body):
    v = keeper.village
    do = {"hint": lambda: carpark.hint(v, body["n"], body["moves"]), "leave": lambda: carpark.leave(v, body["n"], body["moves"], body["helped"])}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_tray(keeper, query):
    return detector.page(keeper.village)


def the_camera_club(keeper, query):
    return camera.page(keeper.village)


def stick_it_in(keeper, body):
    try:
        if body.get("do") == "hang":
            return dict(ok=True, **camera.hang(keeper.village, body["key"]))
        return dict(ok=True, **camera.take(keeper.village, body["key"], body["picture"], body.get("who"), body.get("again", False)))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def meet_a_gnome(keeper, body):
    try:
        if "dig" in body:
            return dict(ok=True, **detector.dig(keeper.village, body.get("day"), body["dig"]))
        if "snowball" in body:
            return dict(ok=True, **snowballs.hit(keeper.village, body["snowball"]))
        if "ride" in body:
            return dict(ok=True, **bicycle.finish(keeper.village, body["ride"], body.get("took"), body.get("trail")))
        if "balloon" in body:
            return dict(ok=True, **(balloon.up(keeper.village) if body["balloon"] == "up" else balloon.down(keeper.village, body.get("x"), body.get("y"))))
        if "seek" in body:
            return dict(ok=True, **(hideseek.start(keeper.village) if body["seek"] == "start" else hideseek.find(keeper.village, body["seek"], body.get("took"))))
        if "inside" in body:
            return dict(ok=True, **onfoot.indoors(keeper.village, body["inside"]))
        if "hello" in body:
            return dict(ok=True, **onfoot.hello(keeper.village, body["hello"]))
        return dict(ok=True, **onfoot.find(keeper.village, body["gnome"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_paper_village(keeper, query):
    return papercraft.page(keeper.village)


def with_glue(keeper, body):
    try:
        papercraft.mark(keeper.village, body["place"], body["made"])
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def side_two(keeper, query):
    return basic.page(keeper.village)


def press_play(keeper, body):
    v = keeper.village
    do = {"run": lambda: basic.go(v, body["tape"], body["text"], body["luck"], body["answers"]), "keep": lambda: basic.keep(v, body["tape"], body["text"])}[body["do"]]
    try:
        return dict(dict(do() or {}), ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_cassette(keeper, query):
    return adventure.page(keeper.village)


def at_the_keyboard(keeper, body):
    v = keeper.village
    do = {"load": lambda: adventure.load(v), "type": lambda: adventure.enter(v, body["number"], body["words"])}[body["do"]]
    try:
        do()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_farmyard(keeper, query):
    return foxgeese.page(keeper.village)


def in_the_farmyard(keeper, body):
    v = keeper.village
    do = {"start": lambda: foxgeese.start(v, body["who"], body["side"]), "play": lambda: foxgeese.play(v, body["turn"], body["path"]), "back": lambda: foxgeese.take_back(v, body["turn"]), "stop": lambda: foxgeese.stop(v)}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_spare_plots(keeper, query):
    return fences.page(keeper.village)


def at_the_spare_plots(keeper, body):
    v = keeper.village
    do = {"start": lambda: fences.start(v, body["who"], body["crop"]), "play": lambda: fences.play(v, body["moves"], body["fence"]), "back": lambda: fences.take_back(v, body["moves"]), "stop": lambda: fences.stop(v)}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def five_tricks(keeper, query):
    return conjuror.page(keeper.village)


def on_the_stage(keeper, body):
    v = keeper.village
    do = {"show": lambda: conjuror.show(v, body["trick"], body["told"]), "begin": lambda: conjuror.begin(v, body["trick"]), "gather": lambda: conjuror.gather(v, body["middle"]), "answer": lambda: conjuror.answer(v, body["trick"], body["answer"])}[body["do"]]
    try:
        return dict(do() or {}, ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_bag(keeper, query):
    return paperround.page(keeper.village)


def on_your_bike(keeper, body):
    try:
        return dict(ok=True, **paperround.go(keeper.village, body["order"], body["day"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_school(keeper, query):
    return robot.page(keeper.village)


def set_it_off(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "go":
            return dict(ok=True, **robot.go(v, body["picture"], body["code"], body["throw"]))
        return dict(ok=True, said={"hang": lambda: robot.hang(v, body["code"], body["throw"], body["name"]), "down": lambda: robot.take_down(v, body["n"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_hedges(keeper, query):
    return maze.page(keeper.village)


def in_the_maze(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"find": lambda: maze.find(v, body["number"], body["which"]), "middle": lambda: maze.middle(v, body["number"], body["steps"]), "another": lambda: maze.another(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def going_round(keeper, query):
    return swaps.page(keeper.village)


def swap_it(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: swaps.start(v), "offer": lambda: swaps.offer(v, body["to"]), "back": lambda: swaps.back(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_back_room(keeper, query):
    return pottery.page(keeper.village)


def throw_a_pot(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"fire": lambda: pottery.fire(v, body["pot"]), "give": lambda: pottery.give(v, body["n"], body["to"])}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_course(keeper, query):
    return golf.page(keeper.village)


def the_marrow(keeper, query):
    return balloon.page(keeper.village)


def notes_in_code(keeper, query):
    return owls.page(keeper.village)


def a_note_in_code(keeper, body):
    v, n = keeper.village, body.get("n")
    try:
        return dict(ok=True, said={"keep": lambda: owls.keep(v, n, body.get("letters")), "read": lambda: owls.read(v, n, body.get("text")), "ask": lambda: owls.ask(v, n)}[body["do"]]() or "")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def school_photograph(keeper, query):
    return schoolphoto.page(keeper.village)


def name_the_children(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: schoolphoto.start(v), "keep": lambda: schoolphoto.keep(v, body.get("names")), "check": lambda: schoolphoto.check(v, body.get("names")), "ask": lambda: schoolphoto.ask(v)}[body["do"]]() or "")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def hiding_above(keeper, query):
    return hideseek.above(keeper.village)


def looking_from_above(keeper, body):
    v = keeper.village
    try:
        got = {"start": lambda: hideseek.begin_above(v), "look": lambda: hideseek.look(v, body.get("place")), "stop": lambda: hideseek.call_in(v)}[body["do"]]()
        return dict(ok=True, **(got if type(got) is dict else dict(said=got or "")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def clockmenders_bench(keeper, query):
    return clocks.page(keeper.village)


def mend_a_clock(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "wind":
            return dict(ok=True, **clocks.wind(v))
        return dict(ok=True, said={"choose": lambda: clocks.choose(v, body.get("n")), "put": lambda: clocks.put(v, body.get("board")), "ask": lambda: clocks.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def model_village(keeper, query):
    return modelvillage.page(keeper.village)


def leaning_over_the_model(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: modelvillage.start(v), "look": lambda: modelvillage.look(v, body.get("level"), body.get("x"), body.get("y")), "ask": lambda: modelvillage.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def flick_books(keeper, query):
    return flickbook.page(keeper.village)


def with_a_flick_book(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: flickbook.start(v, body.get("name"), body.get("pages")), "keep": lambda: flickbook.keep(v, body.get("book"), body.get("name"), body.get("speed"), body.get("pages")),
                                   "lose": lambda: flickbook.lose(v, body.get("book")), "show": lambda: flickbook.show(v, body.get("book"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def word_search(keeper, query):
    return wordsearch.page(keeper.village)


def with_a_pencil(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: wordsearch.start(v, body.get("theme"), body.get("size")), "mark": lambda: wordsearch.mark(v, body.get("line")), "ask": lambda: wordsearch.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def folded_paper(keeper, query):
    return foldedpaper.page(keeper.village)


def passing_it_on(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: foldedpaper.start(v, body.get("players")), "write": lambda: foldedpaper.write(v, body.get("text")),
                                   "pin": lambda: foldedpaper.pin(v, body.get("which")), "unpin": lambda: foldedpaper.unpin(v, body.get("n"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def paper_aeroplanes(keeper, query):
    return aeroplane.page(keeper.village)


def throwing_one(keeper, body):
    try:
        return dict(ok=True, **aeroplane.throw(keeper.village, body.get("nose"), body.get("wings"), body.get("tail"), body.get("way"), body.get("power"), body.get("note", "")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_bingo(keeper, query):
    return bingo.page(keeper.village)


def eyes_down(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "shout":
            won, said = bingo.shout(v)
            return dict(ok=True, won=won, said=said)
        return dict(ok=True, won=False, said={"start": lambda: bingo.start(v), "call": lambda: bingo.call(v, body.get("seen")), "mark": lambda: bingo.mark(v, body.get("number"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def round_the_village_in_the_dark(keeper, query):
    return ghostwalk.page(keeper.village)


def with_a_lantern(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: ghostwalk.start(v), "tell": lambda: ghostwalk.tell(v, body.get("stop"), body.get("kind"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def down_the_tube(keeper, query):
    return kaleidoscope.page(keeper.village)


def one_eye_shut(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"fill": lambda: kaleidoscope.fill(v, body.get("things")), "show": lambda: kaleidoscope.show(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def going_once(keeper, query):
    return auction.page(keeper.village)


def going_twice(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: auction.start(v), "bid": lambda: auction.bid(v, body.get("turn"), body.get("how"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def seven_pieces(keeper, query):
    return tangram.page(keeper.village)


def piece_by_piece(keeper, body):
    v, number = keeper.village, body.get("number")
    try:
        return dict(ok=True, said={"start": lambda: tangram.start(v, number), "put": lambda: tangram.put(v, number, body.get("pieces")), "show": lambda: tangram.show(v, number)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_bank(keeper, query):
    return ferry.page(keeper.village)


def in_the_boat(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: ferry.start(v, body.get("number")), "row": lambda: ferry.row(v, body.get("trip"), body.get("load"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def called_names(keeper, query):
    return nicknames.page(keeper.village)


def call_out(keeper, body):
    try:
        return dict(ok=True, **{"guess": lambda: nicknames.guess(keeper.village, body.get("number"), body.get("who")), "spread": lambda: nicknames.spread(keeper.village, body.get("who"), body.get("key"), body.get("told"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, right=False, said=said[0].upper() + said[1:] + ".")


def on_the_cooling_rack(keeper, query):
    return lardycake.page(keeper.village)


def bake_a_cake(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: lardycake.start(v, body.get("sort")), "bake": lambda: lardycake.bake(v, body.get("turn"), body.get("cake")), "stop": lambda: lardycake.stop(v)}[body["do"]]()
        return dict(ok=True, said="")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def under_the_counter(keeper, query):
    return lostproperty.page(keeper.village)


def handed_back(keeper, body):
    v = keeper.village
    try:
        ok, said = {"look": lambda: (True, lostproperty.look(v) or ""), "give": lambda: lostproperty.give(v, body.get("day"), body.get("which"), body.get("who"))}[body["do"]]()
        return dict(ok=ok, said=said)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def over_the_hedge(keeper, query):
    return gobetween.page(keeper.village)


def passed_on(keeper, body):
    v = keeper.village
    try:
        made_sense = {"start": lambda: gobetween.start(v, body.get("which")), "say": lambda: gobetween.pass_on(v, body.get("turn"), body.get("keep")), "stop": lambda: gobetween.stop(v)}[body["do"]]()
        if made_sense is False:
            return dict(ok=False, said="Nobody would say that. It doesn’t make sense, or not enough. Put something back, or take something else out.")
        return dict(ok=True, said="")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_hedge(keeper, query):
    return topiary.page(keeper.village)


def with_the_shears(keeper, body):
    v = keeper.village
    do = {"cut": lambda: topiary.cut(v, body.get("rows")), "back": lambda: topiary.undo(v), "water": lambda: topiary.water(v), "again": lambda: topiary.start_again(v), "ask": lambda: topiary.ask(v)}[body["do"]]
    try:
        return dict(ok=True, **do(), hedge=topiary.on_the_map(v))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def life_stories(keeper, query):
    return lives.page(keeper.village, query.get("id", [""])[0])


def out_for_a_walk(keeper, query):
    return strolling.page(keeper.village)


def this_way(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: strolling.start(v, body.get("who")), "go": lambda: strolling.go(v, body.get("stop"), body.get("place")), "stop": lambda: strolling.stop(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def a_crossed_line(keeper, query):
    return crossed.page(keeper.village)


def listening_in(keeper, body):
    v, call = keeper.village, body.get("call")
    try:
        {"listen": lambda: crossed.listen(v), "more": lambda: crossed.more(v, call, body.get("heard")), "guess": lambda: crossed.guess(v, call, body.get("who")), "stop": lambda: crossed.stop(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_their_shoes(keeper, query):
    return shoes.page(keeper.village)


def did_what_they_would(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: shoes.start(v, body.get("who")), "choose": lambda: shoes.choose(v, body.get("turn"), body.get("which")), "stop": lambda: shoes.stop(v)}[body["do"]]()
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_napkins(keeper, query):
    return napkins.page(keeper.village)


def folded_a_napkin(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"finish": lambda: napkins.finish(v, body.get("which"), body.get("folds")), "show": lambda: napkins.show(body.get("which"), body.get("n")), "look": lambda: napkins.look(v, body.get("folds"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def quiet_please(keeper, query):
    return pinball.page(keeper.village)


def woke_everybody_up(keeper, body):
    try:
        return dict(ok=True, said={"score": lambda: pinball.play(keeper.village, body.get("points"), body.get("lanes"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_birthday_book(keeper, query):
    return birthdays.page(keeper.village)


def about_a_birthday(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"send": lambda: birthdays.send(v, body.get("who"), body.get("card")), "mine": lambda: birthdays.my_day(v, body.get("month"), body.get("day"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_team_sheet(keeper, query):
    return teamsheet.page(keeper.village)


def picked_a_side(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"in": lambda: teamsheet.hand_in(v, body.get("side")), "back": lambda: teamsheet.tear_up(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def yesterday_from_above(keeper, query):
    return fromabove.page(keeper.village)


def yesterday_as_a_comic(keeper, query):
    return comic.page(keeper.village, query.get("id", [""])[0])


def up_the_ladders(keeper, query):
    return snakes.page(keeper.village)


def could_do_with_a_friend(keeper, query):
    return introduce.page(keeper.village)


def sat_between_them(keeper, body):
    v = keeper.village
    try:
        {"start": lambda: introduce.start(v, body.get("who"), body.get("other")), "say": lambda: introduce.bring_up(v, body.get("turn"), body.get("which")), "stop": lambda: introduce.stop(v)}[body["do"]]()
        return dict(ok=True, said="")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def which_of_us(keeper, query):
    if "answers" not in query:
        return alike.questions(keeper.village)
    try:
        return alike.result(keeper.village, query["answers"][0])
    except ValueError as problem:
        return dict(trouble=str(problem))


def wish_you_were_here(keeper, query):
    try:
        return theircard.page(keeper.village, query.get("id", [""])[0], max(0, min(999, int(query.get("go", ["0"])[0]))))
    except ValueError as problem:
        return dict(text="", trouble=str(problem))


def the_beetle_drive(keeper, query):
    return beetle.page(keeper.village)


def shout_beetle(keeper, body):
    try:
        return dict(ok=True, said={"finish": beetle.finish}[body["do"]](keeper.village, body.get("people"), body.get("who"), body.get("scores")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def who_you_know(keeper, query):
    return neighbour.page(keeper.village)


def somebody_you_know(keeper, body):
    v = keeper.village
    do = {"bring": lambda: neighbour.bring(v, body), "home": lambda: neighbour.send_home(v, body.get("who")), "big": lambda: neighbour.let_it_happen(v, body.get("big")), "looks": lambda: neighbour.new_clothes(v, body.get("who"), body)}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_wall(keeper, query):
    return thoughts.page(keeper.village)


def going_through_their_head(keeper, query):
    return thoughts.of(keeper.village, query.get("id", [""])[0])


def a_penny_each(keeper, body):
    v = keeper.village
    do = {"start": lambda: thoughts.start(v), "guess": lambda: thoughts.guess(v, body.get("whose")), "act": lambda: thoughts.act(v, body.get("number"))}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_blanket(keeper, query):
    return annual.blankets(keeper.village)


def who_is_in_tonight(keeper, query):
    return limericks.page(keeper.village)


def on_your_feet(keeper, body):
    v = keeper.village
    do = {"recite": lambda: limericks.recite(v, body.get("who"), body.get("trait"), body.get("two"), body.get("pair"), body.get("last"), body.get("own"))}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def behind_the_bar(keeper, query):
    return draughts.page(keeper.village)


def your_go(keeper, body):
    v = keeper.village
    do = {"start": lambda: draughts.start(v, body.get("who"), body.get("first")), "play": lambda: draughts.play(v, body.get("turn"), body.get("path")), "back": lambda: draughts.take_back(v, body.get("turn")), "stop": lambda: draughts.stop(v)}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def party_plans(keeper, query):
    return surprise.page(keeper.village)


def round_the_houses(keeper, body):
    v = keeper.village
    try:
        got = {"start": lambda: surprise.start(v), "tell": lambda: surprise.tell(v, body.get("told"), body.get("promised")), "ask": lambda: surprise.ask(v), "stop": lambda: surprise.stop(v)}[body["do"]]()
        return dict(ok=True, **(got if type(got) is dict else dict(said=got or "")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_mantelpiece(keeper, query):
    return snowglobe.page(keeper.village)


def shaken(keeper, body):
    v = keeper.village
    try:
        said = {"choose": lambda: snowglobe.choose(v, body.get("place"), body.get("stand"), body.get("fall")), "shake": lambda: snowglobe.shake(v), "keep": lambda: snowglobe.keep(v), "away": lambda: snowglobe.take_down(v, body.get("which"))}[body["do"]]()
        return dict(ok=True, said=said or "")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def at_the_classroom_window(keeper, query):
    return birdtable.page(keeper.village)


def the_bird_table(keeper, body):
    v = keeper.village
    try:
        found = {"fill": lambda: birdtable.fill(v, body.get("food")), "name": lambda: birdtable.name(v, body.get("n"), body.get("guess"))}[body["do"]]() or dict(right=False, text="")
        return dict(ok=True, right=found["right"], said=found["text"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_new_benches(keeper, query):
    return benches.page(keeper.village)


def two_men_and_a_bench(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"put": lambda: benches.put(v, body.get("design")), "away": lambda: benches.take_away(v, body.get("spot"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def behind_the_hall_door(keeper, query):
    return marbles.page(keeper.village)


def let_the_marbles_go(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "go":
            return dict(ok=True, **marbles.let_go(v))
        return dict(ok=True, said={"choose": lambda: marbles.choose(v, body.get("n")), "put": lambda: marbles.put(v, body.get("board")), "ask": lambda: marbles.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_library_van(keeper, query):
    return library.page(keeper.village, query.get("key", [None])[0])


def a_borrowed_book(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"read": lambda: library.read(v, body.get("key")), "turn": lambda: library.turn(v, body.get("key"), body.get("page")), "lend": lambda: library.lend(v, body.get("key"), body.get("who"))}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_vestry(keeper, query):
    return ancestors.page(keeper.village)


def a_box_of_papers(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "finish":
            return dict(ok=True, **ancestors.finish(v))
        return dict(ok=True, said={"choose": lambda: ancestors.choose(v, body.get("n"), body.get("again")), "put": lambda: ancestors.put(v, body.get("box"), body.get("name")),
                                   "cross": lambda: ancestors.cross(v, body.get("n")), "ask": lambda: ancestors.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_kitchen(keeper, query):
    return roast.page(keeper.village)


def with_an_apron(keeper, body):
    v = keeper.village
    try:
        if body["do"] == "serve":
            return dict(ok=True, **roast.serve(v))
        return dict(ok=True, said={"choose": lambda: roast.choose(v, body.get("n")), "put": lambda: roast.put(v, body.get("dish"), body.get("at")), "ask": lambda: roast.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_easel(keeper, query):
    return poster.page(keeper.village)


def a_bucket_of_paste(keeper, body):
    try:
        return dict(ok=True, said=poster.put_up(keeper.village, body["design"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_barn(keeper, query):
    return barndance.page(keeper.village)


def take_your_partners(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"choose": lambda: barndance.choose(v, body.get("n")), "call": lambda: barndance.call(v, body.get("figure")), "stand": lambda: barndance.stand(v, body.get("place"), body.get("who")), "anybody": lambda: barndance.anybody(v), "undo": lambda: barndance.undo(v), "ask": lambda: barndance.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_old_canal(keeper, query):
    return locks.page(keeper.village)


def with_a_windlass(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"choose": lambda: locks.choose(v, body.get("n")), "move": lambda: locks.move(v, body.get("way")), "undo": lambda: locks.undo(v), "ask": lambda: locks.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_long_cloth(keeper, query):
    return sampler.page(keeper.village)


def with_a_needle(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"choose": lambda: sampler.choose(v, body.get("n")), "sew": lambda: sampler.sew(v, body.get("n"), body.get("now")), "ask": lambda: sampler.ask(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_problem_page(keeper, query):
    return problems.page(keeper.village)


def dear_dorothea(keeper, body):
    try:
        return dict(ok=True, **problems.answer(keeper.village, body.get("n"), body.get("way")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_big_table(keeper, query):
    return handbells.page(keeper.village)


def teach_the_ringers(keeper, body):
    try:
        return dict(ok=True, **handbells.learn(keeper.village, body.get("tune"), body.get("way"), body.get("slips")))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_quilting_frame(keeper, query):
    return quilt.page(keeper.village)


def at_the_quilting_frame(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"start": lambda: quilt.start(v, body.get("sort")), "sew": lambda: quilt.sew(v, body.get("number"), body.get("now"), body.get("pins")), "ask": lambda: quilt.ask(v),
                                "give": lambda: quilt.give(v, body.get("who")), "stop": lambda: quilt.put_away(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_bowling_green(keeper, query):
    return bowls.page(keeper.village)


def on_the_bowling_green(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"start": lambda: bowls.start(v), "bowl": lambda: bowls.bowl(v, body.get("n"), body.get("aim"), body.get("hard"), body.get("side")), "on": lambda: bowls.onwards(v, body.get("n")), "stop": lambda: bowls.stop(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def play_golf(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, said={"start": lambda: golf.start(v), "hole": lambda: golf.hole(v, body["n"], body["took"]), "stop": lambda: golf.stop(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def sign_shed(keeper, query):
    return villagesign.page(keeper.village)


def up_the_ladder(keeper, body):
    try:
        return dict(ok=True, said=villagesign.put_up(keeper.village, body["design"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_dog(keeper, query):
    return training.page(keeper.village)


def good_dog(keeper, body):
    v, do = keeper.village, body["do"]
    try:
        if do == "say":
            said = training.say(v, body["word"])
            return dict(ok=True, said=said, did=training.page(v)["last"]["did"])
        return dict(ok=True, said={"answer": lambda: training.answer(v, body["how"]), "show": lambda: training.show(v)}[do]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def by_the_window(keeper, query):
    return patience.page(keeper.village)


def at_the_cards(keeper, body):
    v, do = keeper.village, body["do"]
    try:
        if do == "ask":
            return dict(ok=True, **patience.ask(v))
        if do == "finish":
            said, seen = patience.finish(v)
            return dict(ok=True, said=said, seen=seen)
        return dict(ok=True, said={"start": lambda: patience.start(v), "turn": lambda: patience.turn(v), "back": lambda: patience.back(v, body.get("all") is True),
                                   "move": lambda: patience.move(v, body["card"], body["to"])}[do]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def before_and_after(keeper, query):
    return dresser.page(keeper.village)


def spotted(keeper, body):
    v = keeper.village
    do = {"start": lambda: dresser.start(v), "point": lambda: dresser.point(v, body["slot"]), "stop": lambda: dresser.stop(v)}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def outside_the_church(keeper, query):
    return pulpit.page(keeper.village)


def one_word(keeper, body):
    try:
        return dict(ok=True, said=pulpit.guess(keeper.village, body["n"], body["word"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def how_time_passes(keeper, query):
    return dict(keeper.hours.chosen)


def set_the_clock(keeper, body):
    try:
        keeper.hours.choose(body["stroll"], body["away"], body["waits"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    return dict(ok=True, said="That’s how it will be from now on.")


def at_the_wicket(keeper, query):
    return batting.page(keeper.village)


def howzat(keeper, body):
    v = keeper.village
    do = {"start": lambda: batting.start(v), "play": lambda: batting.play(v, body["n"], body["stroke"], body["late"]), "stop": lambda: batting.stop(v)}[body["do"]]
    try:
        got = do()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    return dict(ok=True, **(got if type(got) is dict else dict(said=got)))


def behind_the_barrels(keeper, query):
    return passage.page(keeper.village)


def feel_your_way(keeper, body):
    v = keeper.village
    do = {"begin": lambda: passage.begin(v), "go": lambda: passage.go(v, body["to"]), "use": lambda: passage.use(v, body["thing"], body.get("with", "")), "open": lambda: passage.unlock(v, body["numbers"]), "think": lambda: passage.think(v)}[body["do"]]
    try:
        said = do()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    return dict(ok=True, said=said, opened=body["do"] == "open" and passage.current(v)["done"])


def down_the_alley(keeper, query):
    return skittles.page(keeper.village)


def cheeses(keeper, body):
    v = keeper.village
    do = {"start": lambda: skittles.start(v, body["with"]), "throw": lambda: skittles.throw(v, body["n"], body["stance"], body["aim"], body["hard"]), "stop": lambda: skittles.stop(v)}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def up_the_tower(keeper, query):
    return flags.page(keeper.village)


def waving_back(keeper, body):
    v = keeper.village
    do = {"begin": lambda: flags.begin(v), "read": lambda: flags.read(v, body["number"], body["letters"]), "send": lambda: flags.send(v, body["text"])}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def mind_the_glass(keeper, query):
    return window.page(keeper.village)


def glazing(keeper, body):
    v = keeper.village
    do = {"begin": lambda: window.begin(v), "put": lambda: window.put(v, body["window"], body["pane"], body["glass"]), "help": lambda: window.help_me(v), "clear": lambda: window.clear(v)}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def newer(keeper, query):
    """How it is getting on. This doesn't ask anybody anything: only the button does that."""
    return keeper.updater.page()


def bring_up_to_date(keeper, body):
    try:
        if body["do"] == "by itself":
            keeper.updater.let_it(body["yes"])
        else:
            keeper.updater.begin(body["do"], body.get("version", ""))
        return dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def starting_and_stopping(keeper, query):
    return shortcut.page(keeper.updater.here, keeper.save_file, bool(keeper.close))


def start_or_stop(keeper, body):
    here, where = keeper.updater.here, body.get("where")
    try:
        if body["do"] == "put":
            shortcut.put(where, here, keeper.save_file)
            return dict(ok=True, said=f"Little Slumber is {'in' if where == 'menu' else 'on'} {shortcut.PLACES[where]} now.")
        if body["do"] == "take":
            shortcut.take_away(where)
            return dict(ok=True, said=f"It’s gone from {shortcut.PLACES[where]}. Your village is just as it was.")
        if body["do"] == "stop":
            keeper.stop()
            return dict(ok=True, said="")
        raise KeyError("do")
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def copies(keeper, query):
    return dict(biggest=keepsafe.BIGGEST)


def coming_and_going(keeper, body):
    try:
        if body["do"] == "copy":
            return dict(ok=True, **keepsafe.wrap(keeper.village))
        if body["do"] not in ("look", "open"):
            raise KeyError("do")
        village = keeper.try_out(body.get("text"))
        if body["do"] == "open":
            keeper.take_in(village)
        return dict(ok=True, about=keepsafe.about(village))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    except OSError:
        return dict(ok=False, said="There isn’t any room to put it. Is the disk full?")


def over_the_doorstep(keeper, query):
    return firstfoot.page(keeper.village)


def coats_on(keeper, body):
    v = keeper.village
    do = {"send": lambda: firstfoot.send(v, body["plan"]), "wait": lambda: firstfoot.wait(v)}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_porch(keeper, query):
    return morris.page(keeper.village)


def pebbles(keeper, body):
    v = keeper.village
    do = {"start": lambda: morris.start(v, body["who"]), "play": lambda: morris.play(v, body["turn"], body["from"], body["to"], body["take"]), "back": lambda: morris.take_back(v, body["turn"]),
          "ask": lambda: morris.ask(v, body["turn"]), "stop": lambda: morris.stop(v)}[body["do"]]
    try:
        return dict(ok=True, **do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_dairy(keeper, query):
    return milk.page(keeper.village)


def off_it_goes(keeper, body):
    try:
        return dict(ok=True, **milk.go(keeper.village, body["round"], body["code"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def under_the_tree(keeper, query):
    return conkers.page(keeper.village)


def on_a_string(keeper, body):
    v = keeper.village
    do = {"dip": lambda: conkers.dip(v, body["which"]), "take": lambda: conkers.take(v, body["which"]), "soak": lambda: conkers.soak(v), "challenge": lambda: conkers.challenge(v, body["who"]), "hit": lambda: conkers.hit(v, body["how"])}[body["do"]]
    try:
        got = do()
        return dict(ok=True, **(got if isinstance(got, dict) else dict(said=got)))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def over_the_gate(keeper, query):
    return garden.page(keeper.village)


def green_fingers(keeper, body):
    v = keeper.village
    do = {"plant": lambda: garden.plant(v, body["bed"], body["what"]), "cut": lambda: garden.cut(v, body["bed"], body["who"])}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def twenty_cards(keeper, query):
    return guessing.page(keeper.village)


def have_they_got_a_hat(keeper, body):
    v = keeper.village
    do = {"start": lambda: guessing.start(v, body["with"]), "choose": lambda: guessing.choose(v, body["card"]), "ask": lambda: guessing.ask(v, body["key"]),
          "guess": lambda: guessing.guess(v, body["card"]), "stop": lambda: guessing.stop(v)}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def with_my_little_eye(keeper, query):
    return spy.page(keeper.village)


def something_beginning_with(keeper, body):
    try:
        return dict(ok=True, said=spy.look(keeper.village, body["what"], body["which"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_your_marks(keeper, query):
    return snails.page(keeper.village)


def and_theyre_off(keeper, body):
    try:
        return dict(ok=True, **snails.back(keeper.village, body["mine"], body["leaf"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def red_sky_at_night(keeper, query):
    return forecast.page(keeper.village)


def shepherds_warning(keeper, body):
    try:
        return dict(ok=True, said=forecast.say(keeper.village, body["wet"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def on_the_hall_door(keeper, query):
    return resolutions.page(keeper.village)


def turning_over_a_leaf(keeper, body):
    v = keeper.village
    do = {"guess": lambda: resolutions.guess(v, body["first"], body["last"]), "promise": lambda: resolutions.promise(v, body["key"]), "broke": lambda: resolutions.broke(v, body["page"])}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_hive(keeper, query):
    return bees.page(keeper.village)


def a_word_with_the_bees(keeper, body):
    try:
        return dict(ok=True, said=bees.tell(keeper.village, body["n"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def tea_for_two(keeper, query):
    return company.page(keeper.village)


def manners(keeper, body):
    do = {"ask": lambda: company.invite(keeper.village, body["who"]), "it": lambda: company.do(keeper.village, body["what"])}[body["do"]]
    try:
        return dict(ok=True, said=do())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def front_room(keeper, query):
    return cottage.page(keeper.village)


def paste_and_brush(keeper, body):
    try:
        return dict(ok=True, said=cottage.change(keeper.village, body["what"], body["to"]))
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def number_please(keeper, query):
    return exchange.page(keeper.village)


def putting_you_through(keeper, body):
    try:
        return exchange.connect(keeper.village, body["call"], body["person"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def in_the_staff_room(keeper, query):
    return marking.page(keeper.village)


def red_pen(keeper, body):
    try:
        return marking.mark(keeper.village, body["book"], body["rings"], body["sticker"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def the_slate(keeper, query):
    return hapenny.page(keeper.village)


def give_it_a_shove(keeper, body):
    v = keeper.village
    try:
        return dict(ok=True, **{"start": lambda: hapenny.start(v, body.get("with")), "shove": lambda: hapenny.shove(v, body.get("n"), body.get("x"), body.get("hard")), "stop": lambda: hapenny.stop(v)}[body["do"]]())
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def under_the_green(keeper, query):
    return tin.page(keeper.village)


def with_a_spade(keeper, body):
    v = keeper.village
    try:
        return {"bury": lambda: tin.bury(v, body["things"], body["years"], body.get("guess", ""), body.get("note", "")), "dig": lambda: tin.dig(v)}[body["do"]]()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def ear_to_the_ground(keeper, query):
    return mole.page(keeper.village)


def with_a_stick(keeper, body):
    v = keeper.village
    try:
        return {"listen": lambda: mole.listen(v, body["x"], body["y"]), "ask": lambda: mole.ask(v)}[body["do"]]()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bedside(keeper, query):
    return dreams.page(keeper.village)


def and_then_i_woke_up(keeper, body):
    try:
        v = keeper.village
        return {"tell": lambda: dreams.tell(v, body["n"]), "ask": lambda: dreams.ask(v), "whose": lambda: dreams.whose(v, body.get("picks")), "pass": lambda: dreams.pass_on(v, body.get("n"))}[body["do"]]() or dict(ok=True)
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def postbag(keeper, query):
    return valentines.page(keeper.village)


def through_the_door(keeper, body):
    v = keeper.village
    try:
        return {"deliver": lambda: valentines.deliver(v, body["where"]), "send": lambda: valentines.send(v, body["who"], body["verse"], body["signed"])}[body["do"]]()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def lambing(keeper, query):
    return lambs.page(keeper.village)


def shepherd(keeper, body):
    v = keeper.village
    try:
        return {"guess": lambda: lambs.guess(v, body["n"], body["ewe"]), "name": lambda: lambs.christen(v, body["n"], body["name"]), "ask": lambda: lambs.ask(v)}[body["do"]]()
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")


def bedroom(keeper, query):
    return nap.page(keeper.village)


def forty_winks(keeper, body):
    if body["do"] == "wake":
        keeper.get_up(early=True)
        return dict(ok=True)
    if body["do"] != "sleep":
        raise KeyError(body["do"])
    try:
        keeper.lie_down(body["until"])
    except ValueError as problem:
        said = str(problem)
        return dict(ok=False, said=said[0].upper() + said[1:] + ".")
    return dict(ok=True)


def set_speed(keeper, body):
    if body["speed"] in SPEEDS:
        keeper.speed = body["speed"]
    return dict(speed=keeper.speed)


def ask(keeper, body):
    v = keeper.village
    return dict(name=v.people[body["id"]].name, said=mystery.interview(v, v.people[body["id"]]))


def accuse(keeper, body):
    v = keeper.village
    return dict(right=mystery.accuse(v, v.people[body["id"]]))


def new_village(keeper, body):
    seed = body.get("seed")
    day = date.fromisoformat(body["date"]) if body.get("date") else None
    if day and not 1950 <= day.year <= 2150:
        raise ValueError("too far away")
    hour = min(23, max(0, float(body.get("hour", 8 + 1 / 3))))
    keeper.found_village(int(seed) if seed is not None else None, day, hour, body.get("wedding") is True,
                         powercut.night if body.get("dark") is True else pig.first if body.get("pig") is True else flood.day_for if body.get("flood") is True else None)
    return dict(seed=keeper.village.seed)


def others(keeper, query):
    return [about for _, about in keeper.put_away()]


def go_back(keeper, body):
    keeper.go_back(str(body["file"]))
    return dict(seed=keeper.village.seed)


# Nothing in the village comes from anywhere else, so the browser is told not to fetch anything that does.
ONLY_HERE = "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"

GET = {"/api/program": starting_and_stopping, "/api/rumour": family_tree, "/api/keepsafe": copies, "/api/lives": life_stories, "/api/welly": on_your_mark, "/api/goodbye": on_the_sofa, "/api/oddone": four_in_a_row, "/api/busqueue": at_the_stop, "/api/sleepover": round_the_door, "/api/sweets": at_the_jars, "/api/sillydays": in_the_box, "/api/jokes": have_you_heard, "/api/tealeaves": in_the_cup, "/api/parcel": in_a_ring, "/api/givingback": who_has_got_what, "/api/lunchbox": on_the_coach, "/api/threelegged": four_scarves, "/api/tooth": under_the_pillow, "/api/chairs": round_the_chairs, "/api/onetorch": out_with_the_bats, "/api/doorframe": pencil_marks, "/api/wrongcoats": whose_coat, "/api/imaginary": at_the_party, "/api/house": the_front_off, "/api/dollshouse": on_the_kitchen_table, "/api/passiton": along_the_row, "/api/captions": in_the_window, "/api/winking": round_the_table, "/api/charades": on_the_rug, "/api/hopscotch": on_the_chalk, "/api/footprints": in_the_mud, "/api/tug": on_the_rope, "/api/babysitting": by_the_cot, "/api/waitingroom": at_the_surgery, "/api/haircut": in_your_kitchen, "/api/nextdoor": on_the_hall_table, "/api/bedtime": up_the_stairs, "/api/catwatch": cat_watching, "/api/stroll": out_for_a_walk, "/api/crossed": a_crossed_line, "/api/shoes": in_their_shoes, "/api/napkins": the_napkins, "/api/pinball": quiet_please, "/api/birthdays": the_birthday_book, "/api/teamsheet": the_team_sheet, "/api/above": yesterday_from_above, "/api/comic": yesterday_as_a_comic, "/api/between": about_two_people, "/api/snakes": up_the_ladders, "/api/introduce": could_do_with_a_friend, "/api/alike": which_of_us, "/api/theircard": wish_you_were_here, "/api/beetle": the_beetle_drive, "/api/neighbour": who_you_know, "/api/thoughts": on_the_wall, "/api/thought": going_through_their_head, "/api/topiary": the_hedge, "/api/blanket": the_blanket, "/api/limericks": who_is_in_tonight, "/api/draughts": behind_the_bar, "/api/surprise": party_plans, "/api/snowglobe": on_the_mantelpiece, "/api/gobetween": over_the_hedge, "/api/lostproperty": under_the_counter, "/api/lardycake": on_the_cooling_rack, "/api/nicknames": called_names, "/api/ferry": on_the_bank, "/api/tangram": seven_pieces, "/api/auction": going_once, "/api/kaleidoscope": down_the_tube, "/api/ghostwalk": round_the_village_in_the_dark, "/api/bingo": at_the_bingo, "/api/aeroplane": paper_aeroplanes, "/api/foldedpaper": folded_paper, "/api/wordsearch": word_search, "/api/flickbook": flick_books, "/api/modelvillage": model_village, "/api/clocks": clockmenders_bench, "/api/hideseek": hiding_above, "/api/schoolphoto": school_photograph, "/api/owls": notes_in_code, "/api/birdtable": at_the_classroom_window, "/api/benches": the_new_benches, "/api/marbles": behind_the_hall_door, "/api/library": the_library_van, "/api/ancestors": in_the_vestry, "/api/roast": in_the_kitchen, "/api/poster": on_the_easel, "/api/barndance": in_the_barn, "/api/locks": the_old_canal, "/api/sampler": the_long_cloth, "/api/problems": the_problem_page, "/api/handbells": on_the_big_table, "/api/quilt": the_quilting_frame, "/api/balloon": the_marrow, "/api/bowls": the_bowling_green, "/api/carpark": in_the_field, "/api/detector": the_tray, "/api/camera": the_camera_club, "/api/onfoot": down_there, "/api/papercraft": the_paper_village, "/api/basic": side_two, "/api/adventure": the_cassette, "/api/fences": the_spare_plots, "/api/foxgeese": the_farmyard, "/api/conjuror": five_tricks, "/api/paperround": the_bag, "/api/robot": at_the_school, "/api/maze": the_hedges, "/api/swaps": going_round, "/api/pottery": the_back_room, "/api/golf": the_course, "/api/villagesign": sign_shed, "/api/training": the_dog, "/api/patience": by_the_window, "/api/dresser": before_and_after, "/api/pulpit": outside_the_church, "/api/hours": how_time_passes, "/api/batting": at_the_wicket, "/api/passage": behind_the_barrels, "/api/skittles": down_the_alley, "/api/flags": up_the_tower, "/api/window": mind_the_glass, "/api/update": newer, "/api/firstfoot": over_the_doorstep, "/api/morris": in_the_porch, "/api/milk": the_dairy, "/api/conkers": under_the_tree, "/api/garden": over_the_gate, "/api/guessing": twenty_cards, "/api/spy": with_my_little_eye, "/api/snails": on_your_marks, "/api/forecast": red_sky_at_night, "/api/resolutions": on_the_hall_door, "/api/bees": the_hive, "/api/company": tea_for_two, "/api/cottage": front_room, "/api/exchange": number_please, "/api/marking": in_the_staff_room, "/api/hapenny": the_slate, "/api/tin": under_the_green, "/api/families": family_trees, "/api/mole": ear_to_the_ground, "/api/dreams": bedside, "/api/valentines": postbag, "/api/lambs": lambing, "/api/nap": bedroom, "/api/chorus": windowsill, "/api/sweeping": broom_cupboard, "/api/ride": number_twelve, "/api/rainbow": after_the_rain, "/api/traffic": bus_shelter, "/api/washing": on_the_line, "/api/sticks": on_the_bridge, "/api/scrapbook": stuck_in, "/api/railway": dining_table, "/api/knitting": pattern_book, "/api/fog": lost_in_it, "/api/leaks": drip_drip, "/api/kite": in_the_wind, "/api/favours": at_the_door, "/api/seaside": on_the_beach, "/api/tune": stuck_in_the_head, "/api/raft": boatyard, "/api/beast": the_beast, "/api/darts": dartboard, "/api/sheep": far_field, "/api/desk": editors_desk, "/api/walling": the_gap, "/api/asking": by_the_road, "/api/yearahead": year_ahead, "/api/straw": scarecrows, "/api/bounds": parish, "/api/jumble": stall, "/api/sportsday": sports_page, "/api/flood": lanes, "/api/treasure": chart, "/api/bakeoff": kitchen, "/api/pig": pig_page, "/api/powercut": in_the_dark, "/api/bestkept": bestkept_page, "/api/breakfast": breakfast_page, "/api/crib": crib_table, "/api/drawing": drawing_class, "/api/concert": bandstand, "/api/callers": doorstep, "/api/band": band_page, "/api/horoscope": horoscope_page, "/api/supper": supper_page, "/api/stars": sky_page, "/api/chart": star_chart, "/api/wireless": wireless_page, "/api/dominoes": domino_table, "/api/crossword": crossword_page, "/api/maypole": maypole_page, "/api/bonfire": bonfire_page, "/api/album": photographs, "/api/hopes": porch, "/api/marsh": marsh_page, "/api/counter": shop_counter, "/api/wassail": orchard_page, "/api/football": match_page, "/api/bells": tower, "/api/museum": museum_cabinet, "/api/jigsaw": jigsaw_table, "/api/diaries": diary_shelf, "/api/pancakes": race_page, "/api/eggs": egg_page, "/api/fete": fete_page, "/api/skating": rink_page, "/api/snowman": snow_page, "/api/letters": letter_box, "/api/today": worth_doing, "/api/fishing": river, "/api/council": chamber, "/api/cats": all_cats, "/api/annual": yearbook, "/api/listen": listen, "/api/allotments": plots, "/api/why": why, "/api/visits": visits, "/api/panto": panto, "/api/world": world, "/api/state": state, "/api/people": roll, "/api/person": person,
       "/api/gossip": rumours, "/api/paper": paper, "/api/case": case, "/api/stranger": visitor, "/api/presents": presents, "/api/churchyard": churchyard, "/api/others": others, "/api/you": you, "/api/quiz": quiz_paper, "/api/register": register, "/api/households": households, "/api/bonds": bonds, "/api/league": league, "/api/notebook": notebook,
       "/api/sayable": sayable, "/api/welcome": welcome}
POST = {"/api/program": start_or_stop, "/api/rumour": putting_right, "/api/keepsafe": coming_and_going, "/api/cats": round_its_neck, "/api/resting": by_the_stone, "/api/welly": let_it_go, "/api/goodbye": must_be_going, "/api/oddone": which_one_is_it, "/api/busqueue": let_them_on, "/api/sleepover": i_can_see_you, "/api/sweets": fill_the_bag, "/api/sillydays": out_of_the_box, "/api/jokes": tell_a_joke, "/api/tealeaves": turn_the_cup, "/api/parcel": stop_the_music, "/api/givingback": push_the_barrow, "/api/lunchbox": find_the_lid, "/api/threelegged": tie_them_together, "/api/tooth": in_your_socks, "/api/chairs": lift_the_needle, "/api/onetorch": over_the_plank, "/api/doorframe": hold_the_pencil, "/api/wrongcoats": swap_coats, "/api/imaginary": sit_down, "/api/dollshouse": whose_is_it, "/api/passiton": one_whisper, "/api/captions": one_caption, "/api/winking": one_wink, "/api/charades": one_mime, "/api/hopscotch": one_hop, "/api/footprints": whose_feet, "/api/tug": heave_ho, "/api/babysitting": there_there, "/api/waitingroom": who_is_next, "/api/haircut": with_the_scissors, "/api/nextdoor": a_little_shake, "/api/bedtime": and_then, "/api/stroll": this_way, "/api/crossed": listening_in, "/api/shoes": did_what_they_would, "/api/napkins": folded_a_napkin, "/api/pinball": woke_everybody_up, "/api/birthdays": about_a_birthday, "/api/teamsheet": picked_a_side, "/api/introduce": sat_between_them, "/api/beetle": shout_beetle, "/api/neighbour": somebody_you_know, "/api/thoughts": a_penny_each, "/api/topiary": with_the_shears, "/api/limericks": on_your_feet, "/api/draughts": your_go, "/api/surprise": round_the_houses, "/api/snowglobe": shaken, "/api/gobetween": passed_on, "/api/lostproperty": handed_back, "/api/lardycake": bake_a_cake, "/api/nicknames": call_out, "/api/ferry": in_the_boat, "/api/tangram": piece_by_piece, "/api/auction": going_twice, "/api/kaleidoscope": one_eye_shut, "/api/ghostwalk": with_a_lantern, "/api/bingo": eyes_down, "/api/aeroplane": throwing_one, "/api/foldedpaper": passing_it_on, "/api/wordsearch": with_a_pencil, "/api/flickbook": with_a_flick_book, "/api/modelvillage": leaning_over_the_model, "/api/clocks": mend_a_clock, "/api/hideseek": looking_from_above, "/api/schoolphoto": name_the_children, "/api/owls": a_note_in_code, "/api/birdtable": the_bird_table, "/api/benches": two_men_and_a_bench, "/api/marbles": let_the_marbles_go, "/api/library": a_borrowed_book, "/api/ancestors": a_box_of_papers, "/api/roast": with_an_apron, "/api/poster": a_bucket_of_paste, "/api/barndance": take_your_partners, "/api/locks": with_a_windlass, "/api/sampler": with_a_needle, "/api/problems": dear_dorothea, "/api/handbells": teach_the_ringers, "/api/quilt": at_the_quilting_frame, "/api/bowls": on_the_bowling_green, "/api/carpark": at_the_gate, "/api/camera": stick_it_in, "/api/onfoot": meet_a_gnome, "/api/papercraft": with_glue, "/api/basic": press_play, "/api/adventure": at_the_keyboard, "/api/fences": at_the_spare_plots, "/api/foxgeese": in_the_farmyard, "/api/conjuror": on_the_stage, "/api/paperround": on_your_bike, "/api/robot": set_it_off, "/api/maze": in_the_maze, "/api/swaps": swap_it, "/api/pottery": throw_a_pot, "/api/golf": play_golf, "/api/villagesign": up_the_ladder, "/api/training": good_dog, "/api/patience": at_the_cards, "/api/dresser": spotted, "/api/pulpit": one_word, "/api/hours": set_the_clock, "/api/batting": howzat, "/api/passage": feel_your_way, "/api/skittles": cheeses, "/api/flags": waving_back, "/api/window": glazing, "/api/update": bring_up_to_date, "/api/firstfoot": coats_on, "/api/morris": pebbles, "/api/milk": off_it_goes, "/api/conkers": on_a_string, "/api/garden": green_fingers, "/api/guessing": have_they_got_a_hat, "/api/spy": something_beginning_with, "/api/snails": and_theyre_off, "/api/forecast": shepherds_warning, "/api/resolutions": turning_over_a_leaf, "/api/bees": a_word_with_the_bees, "/api/company": manners, "/api/cottage": paste_and_brush, "/api/exchange": putting_you_through, "/api/marking": red_pen, "/api/hapenny": give_it_a_shove, "/api/tin": with_a_spade, "/api/mole": with_a_stick, "/api/dreams": and_then_i_woke_up, "/api/valentines": through_the_door, "/api/lambs": shepherd, "/api/nap": forty_winks, "/api/chorus": name_that_bird, "/api/sweeping": sweep_up, "/api/ride": tickets_please, "/api/rainbow": to_the_end, "/api/washing": take_it_home, "/api/sticks": let_go, "/api/railway": shunt, "/api/knitting": knit_one, "/api/fog": found_a_door, "/api/leaks": under_the_drips, "/api/kite": hold_the_string, "/api/favours": oblige, "/api/seaside": who_is_that, "/api/tune": where_from, "/api/raft": launch, "/api/beast": name_the_beast, "/api/darts": throw_a_dart, "/api/sheep": lie_down, "/api/desk": to_the_printer, "/api/walling": mend_the_gap, "/api/asking": give_directions, "/api/straw": good_morning, "/api/bounds": with_sticks, "/api/jumble": mind_the_stall, "/api/sportsday": hold_the_tape, "/api/flood": sandbags, "/api/treasure": with_the_map, "/api/bakeoff": in_the_oven, "/api/pig": after_the_pig, "/api/powercut": by_candlelight, "/api/bestkept": tidy_up, "/api/breakfast": arrange_the_breakfast, "/api/crib": crib_move, "/api/drawing": with_a_crayon, "/api/concert": baton, "/api/callers": open_the_door, "/api/band": strike_up_the_band, "/api/horoscope": have_them_done, "/api/supper": seat_somebody, "/api/stars": point_at, "/api/wireless": turn_the_dial, "/api/dominoes": domino_move, "/api/crossword": crossword_move, "/api/maypole": strike_up, "/api/bonfire": bonfire_move, "/api/album": say_cheese, "/api/hopes": see_to_it, "/api/marsh": walk_the_marsh, "/api/counter": hand_over, "/api/wassail": sing_to_tree, "/api/football": penalties, "/api/bells": ring, "/api/museum": museum_visitor, "/api/jigsaw": jigsaw_move, "/api/diaries": read_diary, "/api/pancakes": run_with_pan, "/api/eggs": pick_up_egg, "/api/fete": have_a_go, "/api/skating": take_to_the_ice, "/api/snowman": dress_up, "/api/letters": correspond, "/api/cracker": cracker, "/api/fishing": angle, "/api/council": address, "/api/allotments": dig, "/api/travel": travel, "/api/panto": direct, "/api/speed": set_speed, "/api/ask": ask, "/api/accuse": accuse, "/api/new": new_village, "/api/back": go_back, "/api/bring": bring, "/api/movein": move_in, "/api/moveout": move_out, "/api/go": outing, "/api/talk": talk, "/api/dog": dog, "/api/presents": choose_present, "/api/quiz": quiz_answer, "/api/meddle": meddle, "/api/spot": spot, "/api/theory": theorise}


class Handler(BaseHTTPRequestHandler):
    keeper = None

    def log_message(self, *args):
        pass                                     # keep the terminal peaceful

    def _reply(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", ONLY_HERE)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, value, status=200):
        self._reply(status, json.dumps(value).encode(), "application/json")

    def _is_local(self):
        """Only answer pages served from this computer, not other websites poking about."""
        host = self.headers.get("Host", "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def _answer(self, table, path, argument):
        if path not in table:
            return self._json(dict(error="There is nothing at that address."), 404)
        try:
            with self.keeper.lock:
                value = table[path](self.keeper, argument)
        except (KeyError, ValueError, IndexError, TypeError):
            return self._json(dict(error="That did not make sense."), 400)
        self._json(value)

    def do_GET(self):
        if not self._is_local():
            return self._json(dict(error="Local visitors only."), 403)
        url = urlparse(self.path)
        if url.path.startswith("/api/"):
            return self._answer(GET, url.path, parse_qs(url.query))
        file = (WEB / (url.path.lstrip("/") or "index.html")).resolve()
        if not file.is_relative_to(WEB.resolve()) or not file.is_file():
            return self._json(dict(error="Not found."), 404)
        kind = KINDS.get(file.suffix, "text/plain")
        self._reply(200, file.read_bytes(), kind)

    def do_POST(self):
        if not self._is_local() or self.headers.get("Content-Type") != "application/json":
            return self._json(dict(error="Local visitors only."), 403)
        try:
            most = {"/api/camera": 40000, "/api/flickbook": 120000, "/api/keepsafe": keepsafe.BIGGEST * 2}.get(urlparse(self.path).path, 10000)          # pictures take up a lot of room, and a whole village takes up more
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), most)) or "{}")
        except ValueError:
            return self._json(dict(error="That did not make sense."), 400)
        self._answer(POST, urlparse(self.path).path, body)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"        # on Windows this would let two programs share a port

    def handle_error(self, request, client_address):
        """A browser tab closed half way through an answer is nothing to worry anybody about."""
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def open_server(keeper, port):
    """Start listening, trying the next few ports along if the first is busy."""
    handler = type("VillageHandler", (Handler,), dict(keeper=keeper))
    for candidate in range(port, port + 20):
        try:
            return Server(("127.0.0.1", candidate), handler)
        except OSError:
            continue
    raise SystemExit(f"Ports {port} to {port + 19} are all busy. Try: python3 village.py --port 9000")
