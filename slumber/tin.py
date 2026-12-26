"""The tin on the green.

You choose four things, and somebody fetches a spade. Then nobody may look for a year, or five, or ten.
What makes it worth waiting for is that nothing in it is made up: the photograph is of people who really
were there that day, and when the lid comes off, it says what has really become of them.

It uses dice of its own, so that nothing else in the village is any different for its being there.
"""

import random
from datetime import date

from . import words

DAY = 1440
MANY = 4                       # things that will go in, if somebody sits on the lid
YEARS = (1, 5, 10)
LONGEST_NOTE = 200
MOST_KEPT = 6                  # tins that you can go back and look at
MORNING, EVENING = 7 * 60, 20 * 60

THINGS = {
    "photo": "A photograph of whoever was passing",
    "guess": "A guess, in an envelope",
    "names": "A list of everybody who lives here",
    "paper": "The front of the Gazette",
    "conker": "A conker",
    "bun": "A currant bun",
    "clock": "An alarm clock",
    "lid": "The lid of the good teapot",
    "key": "The spare key to the hall",
}
# What has become of the things that can't speak for themselves, after one year, five years and ten.
SINCE = {
    "bun": ["It’s slightly firmer. {who} has had a bit, and says that it wants butter.", "It has been put down by the door of the hall, to keep it open, and it does.",
            "It’s exactly the same. The shop has asked for it back."],
    "clock": ["It had stopped at ten past four. It has been right twice a day, down there, with nobody to tell.", "It’s still going. That explains the ticking, and {who} is owed an apology.",
              "It went off as the lid was lifted. Nobody had been asleep, but several people were late for something."],
    "lid": ["So that’s where it was. Everybody has been managing with a saucer.", "The teapot was broken years ago. The lid is in perfect condition, and has been given a shelf.",
            "Nobody can remember the teapot. {who} thinks that it’s a hat."],
    "key": ["The hall had to have a new lock. It was {who} who told everybody that it must have been thieves.", "It doesn’t fit the hall. It does fit {who}’s shed, and {who} would like that explained.",
            "There have been three locks since then, and there are now four keys, and none of them is for any of them."],
}
# What people say when they see themselves in it, if nothing much has happened to them.
THE_SAME = ["Hasn’t changed at all.", "Has still got the coat.", "Says that it must be somebody else.", "Would like to know who said that they could take it.", "Remembers that day, and that it was colder than it looks.", "Has asked for a copy.",
            "Was blinking, and still is.", "Has looked at it for a long time, and gone to put the kettle on."]
STILL_SMALL = ["Says that it isn’t them.", "Says that they were never that small.", "Has asked everybody not to pass it round.", "Remembers nothing about it, except for the ice cream.", "Has been told to stand up straight, again."]
BURIED = ["{you} has buried a tin on the green. Nobody may look in it until {year}, and three people have already asked.", "There is a tin under the green, thanks to {you}. It’s to stay there until {year}. Somebody has put a stick in, so that nobody forgets.",
          "{you} buried a tin this {part}, and everybody came to watch. It’s for {year}, whoever that turns out to be."]
DUE = ["The stick on the green says that today is the day. There is a tin under it.", "Somebody has remembered about the tin on the green. It can come up today."]
OPENED = ["The tin came up out of the green after {years}. The lid took four people.", "They have dug up the tin, after {years}. It was a foot to the left of where everybody remembered.",
          "The tin is up, after {years}. There was a silence, and then everybody talked at once."]


def _dice(village, *what):
    return random.Random(" ".join(str(one) for one in ("tin", village.seed, *what)))


def _now(village):
    return village.tin["now"] if village.tin else None


def _is_light(village):
    return MORNING <= village.minute % DAY < EVENING


def _count(n, thing):
    many = words.NUMBERS[n] if 0 < n < len(words.NUMBERS) else str(n)
    return f"{many} {thing}{'' if n == 1 else 's'}"


def _later(day, years):
    """The same day, some years on. Anybody who does this on the 29th of February has to wait until March."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return date(day.year + years, 3, 1)


def _locals(village):
    """Everybody who lives here, whether or not they are away on a visit."""
    from . import visiting
    away = visiting.away(village)
    return [p for p in village.people.values() if (p.alive or p.id in away) and not p.guest and not p.visiting]


# -- guesses -----------------------------------------------------------------------------------
def _guesses(village):
    """What there is to guess about, today: {what it is: (what the envelope says, who it is about)}."""
    people = _locals(village)
    if not people:
        return {}
    dice, today = _dice(village, "guess", village.minute // DAY), village.today()
    eldest = min(people, key=lambda p: (p.born, p.id))
    found = {"more": ("There will be more people here than there are now", []), "fewer": ("There will be fewer people here than there are now", []),
             "oldest": (f"{eldest.name} will still be the oldest person here", [eldest.id])}
    pairs = {kind: sorted(key for key, bond in village.bonds.items() if bond["kind"] == kind and all(village.people[i] in people for i in key.split("|"))) for kind in ("courting", "feud")}
    if pairs["courting"]:
        one, other = dice.choice(pairs["courting"]).split("|")
        found["married"] = (f"{village.people[one].name} and {village.people[other].name} will be married", [one, other])
    if pairs["feud"]:
        one, other = dice.choice(pairs["feud"]).split("|")
        found["speaking"] = (f"{village.people[one].name} and {village.people[other].name} will still not be speaking", [one, other])
    grown = [p for p in people if p.age(today) >= 18 and not p.you]
    if grown:
        stays = dice.choice(grown)
        found["stays"] = (f"{stays.name} will still be at {village.place_name(stays.home)}", [stays.id, stays.home])
    return found


def _was_right(village, guess, before):
    """Whether it has come true, by looking."""
    people, kind, about = _locals(village), guess["kind"], guess["about"]
    here = {p.id for p in people}
    if kind == "more":
        return len(people) > before
    if kind == "fewer":
        return len(people) < before
    if kind == "oldest":
        return bool(people) and min(people, key=lambda p: (p.born, p.id)).id == about[0]
    if kind == "married":
        return village.people[about[0]].partner == about[1]
    if kind == "speaking":
        bond = village.bonds.get("|".join(about))
        return set(about) <= here and bool(bond and bond["kind"] == "feud")
    return about[0] in here and village.people[about[0]].home == about[1]


# -- putting it in, and taking it out ----------------------------------------------------------
def _photograph(village):
    """Eight people, including you, and up to three children."""
    people, today = _locals(village), village.today()
    _dice(village, "photo", village.minute).shuffle(people)
    first = [p for p in people if p.you] + [p for p in people if p.age(today) < 16][:3]
    chosen = (first + [p for p in people if p not in first])[:8]
    chosen.sort(key=lambda p: (p.age(today) >= 16, p.id))
    return [dict(id=p.id, name=p.name, age=p.age(today), coat=p.coat, hat=p.hat, height=p.height) for p in chosen]


def _headline(village):
    """The biggest news of the last three days, and only the beginning of it."""
    lately = [line for line in village.chronicle if village.minute - line["t"] < 3 * DAY and line["kind"] != "mystery" and " tin " not in line["text"]]
    text = max(lately, key=lambda line: (line["weight"], line["t"]))["text"] if lately else "Nothing has happened."
    return text.split(". ")[0].rstrip(".") + "."


def _spot(village):
    """Somewhere round the edge of the green, where nobody has planted anything."""
    rows, green = village.map.rows(), village.map.places["green"]
    edge = [(x, y) for y in range(1, len(rows) - 1) for x in range(1, len(rows[y]) - 1) if rows[y][x] == "g" and abs(x - green["x"]) + abs(y - green["y"]) < 16
            and "~" not in "".join(rows[b][a] for b in (y - 1, y, y + 1) for a in (x - 1, x, x + 1))
            and any(rows[b][a] != "g" for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))]
    trees = village.tin["trees"] if village.tin else []
    free = [(x, y) for x, y in edge if all(abs(x - a) + abs(y - b) > 3 for a, b, _ in trees)]
    return list(_dice(village, "spot", len(trees)).choice(free or edge))


def bury(village, things, years, guess="", note=""):
    if _now(village):
        raise ValueError("there is one down there already, and one is enough for anybody")
    if not _is_light(village):
        raise ValueError("it’s too dark to be seen with a spade. Somebody would ask questions")
    if type(things) is not list or not all(type(one) is str and one in THINGS for one in things) or len(set(things)) != len(things):
        raise ValueError("nobody can find one of those")
    if len(things) != MANY:
        raise ValueError(f"it takes {words.NUMBERS[MANY]} things, and then the lid goes on")
    if type(years) is not int or years not in YEARS:
        raise ValueError("it has to be a year, five years or ten")
    if type(note) is not str or len(note) > LONGEST_NOTE or not note.isprintable():
        raise ValueError("the note won’t fold up small enough")
    possible = _guesses(village)
    if "guess" in things and (type(guess) is not str or guess not in possible):
        raise ValueError("you haven’t written anything in the envelope")
    today, people = village.today(), _locals(village)
    due = _later(today, years)
    now = dict(buried=village.minute, due=village.minute // DAY + (due - today).days, years=years, things=[one for one in THINGS if one in things], note=note.strip(), spot=_spot(village), people=[p.id for p in people], told=False)
    if "photo" in things:
        now["photo"] = _photograph(village)
    if "paper" in things:
        now["paper"] = _headline(village)
    if "guess" in things:
        now["guess"] = dict(kind=guess, text=possible[guess][0], about=possible[guess][1])
    book = village.tin or dict(now=None, opened=[], trees=[], dug=0, longest=0)
    village.tin = dict(book, now=now)
    you = village.people[village.you["id"]] if village.you else None
    part = "morning" if village.minute % DAY < 720 else "afternoon" if village.minute % DAY < 1080 else "evening"
    text = _dice(village, "buried", now["buried"]).choice(BURIED).format(you=you.name if you else "a visitor", year=due.year, part=part)
    village.tell(text, "village", 5, [you] if you else [])
    return dict(ok=True, said="")


def is_ready(village):
    now = _now(village)
    return bool(now and village.minute // DAY >= now["due"])


def due(village):
    """The minute that it can come up, or None if there is nothing down there to wait for."""
    now = _now(village)
    return None if not now or is_ready(village) else now["due"] * DAY + 10 * 60


def _became(village, then, since):
    """What has happened to somebody in the photograph."""
    p, today = village.people[then["id"]], village.today()
    if p not in _locals(village):
        year = village.date_of(p.left).year
        return dict(here=False, text=f"In {year}, went {p.moved}." if p.moved else f"Died in {year}, and is much missed.")
    now, said = p.age(today), []
    if p.name != then["name"]:
        said.append(f"Now {p.name}.")
    children = [q.first for q in village.people.values() if p.id in q.parents and q.born > since]
    if children:
        said.append(f"Has had {children[0]} since then." if len(children) == 1 else f"Has had {', '.join(children[:-1])} and {children[-1]} since then.")
    if then["age"] < 18 <= now:
        said.append("Has grown up, and doesn’t want it mentioned.")
    elif then["height"] != p.height:
        said.append("Has grown.")
    return dict(here=True, text=" ".join([f"{now} now.", *(said or [_dice(village, "same", p.id, since).choice(STILL_SMALL if now < 18 else THE_SAME)])]))


def dig(village):
    """Up it comes. Whatever it says is written down, because things will go on changing."""
    now = _now(village)
    if not now:
        raise ValueError("there is nothing down there but worms")
    if not is_ready(village):
        raise ValueError("it isn’t time yet, and there are people watching")
    if not _is_light(village):
        raise ValueError("it can wait until there is enough light to see what’s in it")
    dice, people, today = _dice(village, "opened", now["buried"]), _locals(village), village.today()
    before, stage, found = set(now["people"]), YEARS.index(now["years"]), []
    passed = village.date_of(now["buried"])
    you = village.people[village.you["id"]] if village.you else None
    grown = [p for p in people if p.age(today) >= 18 and not p.you]
    dice.shuffle(grown)
    trees = village.tin["trees"]
    for thing in now["things"]:
        more = {}
        if thing == "photo":
            more["photo"] = [dict(then, **_became(village, then, passed.isoformat())) for then in now["photo"]]
            here = sum(one["here"] for one in more["photo"])
            text = "All of them came to look at it." if here == len(more["photo"]) else "There is nobody left here who is in it." if not here else f"{_count(here, 'person').replace('persons', 'people').capitalize()} out of {words.NUMBERS[len(more['photo'])]} came to look at {'it' if here > 1 else 'themselves'}."
        elif thing == "guess":
            right = _was_right(village, now["guess"], len(before))
            more["right"] = right
            text = f"It says: “{now['guess']['text']}.” " + ("And so it has turned out. Well done." if right else "It has not turned out like that at all.")
        elif thing == "names":
            stayed = sum(p.id in before for p in people)
            text = f"There were {len(before)} names on it. {len(before) - stayed or 'None'} of them {'has' if len(before) - stayed == 1 else 'have'} gone, and there {'is' if len(people) - stayed == 1 else 'are'} {len(people) - stayed or 'nobody'} here now who {'isn’t' if len(people) - stayed < 2 else 'aren’t'} on it."
            text = text.replace("there are nobody", "there is nobody")
        elif thing == "paper":
            text = f"The news was: “{now['paper']}” Today it’s: “{_headline(village)}”"
        elif thing == "conker":
            trees = trees + [[*now["spot"], now["buried"] // DAY]]
            text = "It didn’t wait. It has come up through the lid, and somebody has put a little fence round it."
        else:
            text = SINCE[thing][stage].format(who=grown[0].first if grown else "somebody")
        found.append(dict(thing=thing, name=THINGS[thing], text=text, **more))
    opened = dict(buried=f"{passed.day} {passed:%B %Y}", opened=f"{today.day} {today:%B %Y}", years=now["years"], found=found, note=now["note"])
    book = village.tin
    village.tin = dict(now=None, opened=([opened] + book["opened"])[:MOST_KEPT], trees=trees, dug=book["dug"] + 1, longest=max(book["longest"], now["years"]))
    came = [village.people[one["id"]] for one in now.get("photo", []) if village.people[one["id"]].alive]
    for p in came:
        p.mood += 5
    village.tell(dice.choice(OPENED).format(years="a year" if now["years"] == 1 else _count(now["years"], "year")), "village", 7, came or ([you] if you else []))
    return dict(ok=True, said="")


def watch(village):
    """Somebody remembers, on the morning that it's due."""
    now = _now(village)
    if now and not now["told"] and is_ready(village) and village.minute % DAY >= 8 * 60:
        village.tin = dict(village.tin, now=dict(now, told=True))
        village.tell(_dice(village, "due", now["buried"]).choice(DUE), "village", 6)


def page(village):
    book, now = village.tin or dict(opened=[], dug=0, longest=0), _now(village)
    down = None
    if now:
        when, then = village.date_of(now["due"] * DAY), village.date_of(now["buried"])
        down = dict(due=f"{when.day} {when:%B %Y}", buried=f"{then.day} {then:%B %Y}", days=max(0, now["due"] - village.minute // DAY), ready=is_ready(village), years=now["years"], note=bool(now["note"]))
    return dict(down=down, light=_is_light(village), things=[[key, name] for key, name in THINGS.items()], many=MANY, years=list(YEARS), longest=LONGEST_NOTE,
                guesses=[[key, text] for key, (text, _) in _guesses(village).items()] if not now else [], opened=book["opened"], dug=book["dug"], record=book["longest"])


# -- on the map ----------------------------------------------------------------------------------
def on_the_map(village):
    if not village.tin:
        return None
    now, today = _now(village), village.minute // DAY
    return dict(stick=now["spot"] if now else None, ready=is_ready(village), until=village.date_of(now["due"] * DAY).year if now else 0,
                trees=[[x, y, round((today - since) / 365, 1)] for x, y, since in village.tin["trees"]])


def taken(village):
    """Where nobody should put anything else, such as a molehill."""
    return [tuple(tree[:2]) for tree in village.tin["trees"]] + ([tuple(village.tin["now"]["spot"])] if village.tin["now"] else []) if village.tin else []
