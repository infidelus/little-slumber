"""
The village photograph album.

Somebody always has a camera. Whenever there is an occasion they line everybody up
outside, and what is kept is not a picture but everything needed to draw one again:
who was there, what they had on that day, what the weather was doing, and what went
wrong. So the people in an old photograph stay the age that they were.

You may take one photograph a day yourself. It uses dice of its own.
"""
import random

from . import words

DAY = 1440
PAGES = 48                     # photographs kept; after that the oldest falls out of the back
MOST = 14                      # people that can be got to stand still at once


def _photographer(village, busy=()):
    """Whoever has the camera, who is therefore never in the picture."""
    adults = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting) and p.id not in busy]
    keen = [p for p in adults if p.hobby == "painting"] or adults
    return min(keen, key=lambda p: int(p.id[1:])) if keen else None


def _keep(village, title, place, people, key="", first=(), mine=False):
    """Line them up, and press the button."""
    book = village.album if village.album is not None else _new(village)
    today = village.today()
    by = None if mine else _photographer(village, [p.id for p in first])
    people = [p for p in people if p is not by and not p.visiting]
    if not people:
        return None
    book["number"] += 1
    dice = random.Random(f"photograph {village.seed} {book['number']}")
    front = [p for p in people if p in first]
    others = [p for p in people if p not in first]
    chosen = front + dice.sample(others, min(MOST - len(front), len(others)))
    flaw = dice.choice(words.ALBUM_WRONG if dice.random() < 0.6 else [""])
    victim = dice.choice(chosen)
    book["photos"].append(dict(
        n=book["number"], t=village.minute, title=title, place=place, key=key, mine=mine, by=by.id if by else "", flaw=flaw, victim=victim.id, first=[p.id for p in front],
        look=dict(season=village.season(), month=today.month, snow=village.weather["snow"], frozen=village.weather["frozen"], sky=village.sky(), dark=village.is_dark()),
        who=[dict(id=p.id, name=p.name, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today), dog=p.dog if dice.random() < 0.5 else "") for p in chosen]))
    del book["photos"][:-PAGES]
    return book["photos"][-1]


def _new(village):
    village.album = dict(number=0, photos=[], seen=village.chronicle[-1]["id"] if village.chronicle else 0, taken=-1)
    return village.album


def occasion(village, event):
    """Something is just finishing. Everybody outside, please, before it gets any colder."""
    if event["key"] not in words.ALBUM_TITLES:
        return
    pair = [village.people[i] for i in event.get("pair", []) if i in village.people]
    there = [p for p in village.living() if p.place == event["place"] and p.activity != "asleep"]
    if len(there) >= 3:
        title = words.ALBUM_TITLES[event["key"]].format(a=pair[0].first, b=pair[1].first) if len(pair) == 2 else words.ALBUM_TITLES[event["key"]].format(a="Two", b="friends")
        _keep(village, title, event["place"], there, event["key"], first=pair)


def watch(village):
    """New babies, and new neighbours, are photographed outside their own front doors."""
    book = village.album if village.album is not None else _new(village)
    if village.is_dark() or not 10 <= village.minute % DAY // 60 < 16 or not village.chronicle or village.chronicle[-1]["id"] == book["seen"]:
        return                                 # it can wait until there is some light
    for line in village.chronicle[-150:]:
        if line["id"] <= book["seen"] or line["kind"] not in ("birth", "arrival") or not line["who"]:
            continue
        who = [village.people[i] for i in line["who"] if i in village.people and village.people[i].alive]
        if who and who[-1].home and not who[-1].guest and not who[-1].visiting and who[-1].home in village.map.places:
            family = [p for p in village.living() if p.home == who[-1].home]
            title = f"{who[-1].first}, one day old" if line["kind"] == "birth" else f"New at {village.place_name(who[-1].home)}"
            _keep(village, title, who[-1].home, family, line["kind"], first=[who[-1]])
    book["seen"] = village.chronicle[-1]["id"]


def take(village, place):
    """You have borrowed the camera."""
    book, day = village.album if village.album is not None else _new(village), village.minute // DAY
    if type(place) is not str or place not in village.map.places:
        raise ValueError("there is nowhere of that name to point it at")
    if book["taken"] == day:
        raise ValueError("there is only one more on the film, and somebody is saving it. Try again tomorrow")
    there = [p for p in village.living() if p.place == place and p.activity != "asleep"]
    if not there:
        raise ValueError("there is nobody there who would be in it")
    today = village.today()
    photo = _keep(village, f"{village.place_name(place)}, one {today:%A}", place, there, "", mine=True)
    if not photo:
        raise ValueError("they would all rather not")
    photo["title"] = photo["title"][0].upper() + photo["title"][1:]
    book["taken"] = day
    return dict(n=photo["n"], said=random.Random(f"cheese {village.seed} {photo['n']}").choice(words.ALBUM_CHEESE))


def remove(village, n):
    book = village.album or _new(village)
    photo = next((p for p in book["photos"] if type(n) is int and p["n"] == n), None)
    if not photo:
        raise ValueError("that one has already come unstuck")
    book["photos"].remove(photo)
    return dict(said="It has been taken out, and put in the drawer with the string.")


def page(village):
    book = village.album if village.album is not None else _new(village)
    photos = []
    for photo in book["photos"]:
        day, by = village.date_of(photo["t"]), village.people.get(photo["by"])
        victim = next(p["name"] for p in photo["who"] if p["id"] == photo["victim"])
        photos.append(dict(photo, date=f"{day.day} {day:%B} {day.year}", by=dict(id=by.id, name=by.name) if by else None,
                           note=words.ALBUM_NOTES[photo["flaw"]].format(a=victim.split()[0]) if photo["flaw"] else ""))
    places, awake = [], [p.place for p in village.living() if p.place and p.activity != "asleep"]
    for key, place in village.map.places.items():
        if key in awake:
            places.append([key, village.place_name(key), awake.count(key)])
    return dict(photos=photos, places=sorted(places, key=lambda p: (-p[2], p[1])), may=book["taken"] != village.minute // DAY)
