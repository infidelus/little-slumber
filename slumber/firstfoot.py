"""First footing.

Whoever comes over your doorstep first in the New Year brings the luck with them, so it can't be left to chance. On
New Year's Eve six people are ready to go round, each with something in their pocket, and there are six doors. Everybody
behind a door is particular about who it ought to be, and what they ought to be carrying, and nobody agrees.

There is nearly always just one way of pleasing them all. It is found here, by trying things until there is, with dice
that nothing else uses.
"""

import random
from datetime import date

from . import missed, resident

DAY = 1440
OPENS, NOON = 18 * 60, 12 * 60       # it can be planned from six in the evening, and by noon somebody else will have called
DOORS = 6
TRIES = 250
MOST_PAST = 12
BRINGS = {"coal": "a lump of coal", "bread": "a loaf", "salt": "a twist of salt", "coin": "a silver sixpence", "bottle": "a small bottle", "holly": "a sprig of holly"}
WISHES = {
    "coat": ["Somebody in a {0} coat. It was a {0} coat in 1953, and that was a very good year.", "It has to be a {0} coat. I don’t make the rules.", "{0} is lucky. I mean the coat."],
    "bare": ["Nobody in a hat. They take it off, and the luck falls out.", "Somebody with nothing on their head."],
    "hat": ["Somebody with a hat on. I like to see it come off.", "With a hat, please. It shows respect."],
    "tall": ["Somebody tall. My mother always said tall.", "They ought to have to mind their head."],
    "nottall": ["Nobody tall. The last one broke the lamp.", "Not a tall one. We have only just had that ceiling done."],
    "short": ["Somebody short. Good things come up to about here.", "A short one. They don’t let so much cold in."],
    "old": ["Somebody over sixty, who has done it before.", "Nobody under sixty. They bounce."],
    "young": ["Somebody under forty. I want a year with some go in it.", "A young one. Under forty, anyway."],
    "dog": ["Somebody who has a dog. Then it counts twice.", "They should have a dog. The dog needn’t come in."],
    "nodog": ["Nobody with a dog. There is a cat here, and she votes.", "No dogs. No people who smell of dogs."],
    "brings": ["They must bring {0}. Or {1}, at a pinch.", "{0}, or {1}. Otherwise they can stay on the step."],
    "not": ["Anybody, so long as they aren’t carrying {0}. We had that last year.", "Not {0}, please. We’ve still got the last one."],
    "nobut": ["Anybody but {0}. I’m not saying why.", "Not {0}. It was {0} last time, and the boiler went."],
}
GOOD = ["{host} opened the door, and beamed. {who} has been given a mince pie, and then another.", "{host} said “Oh, perfect,” and pulled {who} in by the scarf.", "{who} stepped over with the right foot first. {host} was heard to cheer.", "{host} has kept {what}, and will be showing it to people."]
BAD = ["{host} looked at {who}, and shut the door, and could be heard thinking.", "{host} asked {who} to go away and come back as somebody else.", "{who} was let in through the window instead, so that it wouldn’t count.", "{host} said thank you, in a very small voice, and touched some wood."]
LUCK = ["Nobody is happy. Several people have gone back to bed until next year.", "One good door. It will have to go a long way.", "Two good doors. People are being brave about it.", "Three out of six. It will be a year with some weather in it.",
        "Four good doors, and two people looking for some wood to touch.", "Five good doors. The sixth has been told that it’s only a superstition.", "All six. Nobody can remember that happening before, and they are already taking the credit."]
NEWS = "The New Year was let in at six doors, and {n} of them had the right person on the step."
PERFECT = "Everybody had exactly the right person over the doorstep, at all six doors. It is going to be a very good year, or somebody will want to know why."
NUMBERS = ["none", "one", "two", "three", "four", "five", "six"]


def fits(wish, who):
    """Whether somebody is what was asked for. The wish is [what sort, and whatever it needs]."""
    kind, value = wish
    return {"coat": lambda: who["coat"] == value, "bare": lambda: who["hat"] == "no hat at all", "hat": lambda: who["hat"] != "no hat at all", "tall": lambda: who["height"] == "tall", "nottall": lambda: who["height"] != "tall",
            "short": lambda: who["height"] == "short", "old": lambda: who["age"] >= 60, "young": lambda: who["age"] < 40, "dog": lambda: bool(who["dog"]), "nodog": lambda: not who["dog"], "brings": lambda: who["brings"] in value,
            "not": lambda: who["brings"] != value, "nobut": lambda: who["id"] != value}[kind]()


def _pleases(door, who):
    return all(fits(wish, who) for wish in door["wishes"])


def _ways(doors, walkers):
    """How many ways there are of pleasing everybody. It stops counting at a few dozen."""
    suits = [[n for n, who in enumerate(walkers) if _pleases(door, who)] for door in doors]

    def count(at, used):
        return 1 if at == len(suits) else sum(count(at + 1, used | 1 << n) for n in suits[at] if not used >> n & 1)
    return count(0, 0)


def _any(dice, some):
    """One of these. Every sort of wish is as likely as any other, however many there are of it."""
    kind = dice.choice(sorted({wish[0] for wish in some}))
    return dice.choice([wish for wish in some if wish[0] == kind])


def _plan(village, year):
    dice, today = random.Random(f"first foot {village.seed} {year}"), village.today()
    grown = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    dice.shuffle(grown)
    hosts, homes, mine = [], set(), {village.people[village.you["id"]].home} if village.you else set()
    for p in grown:
        if len(hosts) < DOORS and p.home not in homes | mine:
            hosts.append(p)
            homes.add(p.home)
    out = [p for p in grown if p not in hosts][:DOORS]
    if len(hosts) < DOORS or len(out) < DOORS:
        return None
    things = list(BRINGS)
    dice.shuffle(things)
    walkers = [dict(id=p.id, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today), dog=p.dog, brings=thing) for p, thing in zip(out, things)]

    def wishes(right, host):
        """Everything that somebody might ask for that would bring this one, without it being too easy."""
        others = [w for w in walkers if w is not right and village.people[w["id"]].home != host.home]
        some = [["coat", right["coat"]]] + [[kind, None] for kind in ("bare", "hat", "tall", "nottall", "short", "old", "young", "dog", "nodog")] + [["brings", sorted([right["brings"], w["brings"]])] for w in others] + [["not", w["brings"]] for w in others] + [["nobut", w["id"]] for w in others]
        some = [wish for wish in some if fits(wish, right)]
        return [wish for wish in some if 2 <= sum(fits(wish, w) for w in walkers) < DOORS]
    best = None
    for _ in range(TRIES):
        order, doors = dice.sample(walkers, DOORS), []
        for host, right in zip(hosts, order):
            if village.people[right["id"]].home == host.home:                    # it has to be somebody from outside
                break
            some = wishes(right, host)
            first = _any(dice, some)
            second = [wish for wish in some if wish[0] != first[0] and {wish[0], first[0]} not in ({"tall", "nottall"}, {"short", "nottall"}, {"brings", "not"})]
            doors.append(dict(host=host.id, home=host.home, wishes=[first] + ([_any(dice, second)] if second else []), words=[dice.random(), dice.random()]))
        else:
            easy = sum(sum(_pleases(door, w) for w in walkers) == 1 for door in doors)
            score = (_ways(doors, walkers), max(0, easy - 2))
            if best is None or score < best[0]:
                best = (score, doors)
            if score == (1, 0):
                break
    if not best:
        return None
    dice.shuffle(best[1])
    return dict(year=year, walkers=walkers, doors=best[1], plan=None, over=False, right=None)


def _begins(year):
    """The first day of it."""
    return date(year, 1, 1)


def _is_new_year(village, now):
    return village.today() >= _begins(now["year"])


def watch(village):
    today, minute = village.today(), village.minute % DAY
    book = village.footing
    now = book["now"] if book else None
    if now and not now["over"] and _is_new_year(village, now):
        if now["plan"]:
            _go(village)
        elif today > _begins(now["year"]) or minute >= NOON:
            now["over"] = True
            _remember(village)
        return
    if (today.month, today.day) == (12, 31) and minute >= OPENS and (not now or now["year"] != today.year + 1):
        found = _plan(village, today.year + 1)
        if found:
            village.footing = dict(past=book["past"] if book else [], now=found)


def _now(village):
    book = village.footing
    return book["now"] if book and not book["now"]["over"] else None


def is_open(village):
    """Whether there is still something to decide."""
    now = _now(village)
    return bool(now) and not now["plan"] and not (_is_new_year(village, now) and (village.minute % DAY >= NOON or village.today() > _begins(now["year"])))


def on_the_map(village):
    now = _now(village)
    return dict(open=is_open(village), waiting=bool(now and now["plan"]))


def send(village, plan):
    """Who goes to which door: a list of ids, in the same order as the doors. If it isn't midnight yet, they will wait."""
    if not is_open(village):
        raise ValueError("somebody has been over all of the doorsteps already")
    now = _now(village)
    ids = [who["id"] for who in now["walkers"]]
    if type(plan) is not list or any(type(who) is not str for who in plan) or sorted(plan) != sorted(ids):
        raise ValueError("there has to be somebody for every door, and nobody can be at two of them")
    now["plan"] = plan[:]
    if _is_new_year(village, now):
        _go(village)
        return ""
    return "They have got their coats on, and are standing in a row in the pub, looking at the clock."


def wait(village):
    """Call them back in, if they haven't gone yet."""
    now = _now(village)
    if not now or not now["plan"]:
        raise ValueError("they have gone")
    now["plan"] = None
    return "They have taken their coats off again."


def _go(village):
    """Midnight, or a bit later."""
    now, right = _now(village), 0
    by = {who["id"]: who for who in now["walkers"]}
    for door, pid in zip(now["doors"], now["plan"]):
        host, who, pleased = village.people[door["host"]], village.people[pid], _pleases(door, by[pid])
        right += pleased
        if host.alive and who.alive:
            village.adjust(host, who, 5 if pleased else -2)
            host.mood = max(-100, min(100, host.mood + (8 if pleased else -5)))
    now["over"], now["right"] = True, right
    you = resident.you(village) if village.you else None
    if right == DOORS:
        village.tell(PERFECT, "village", 7, [you] if you else [])
    else:
        village.tell(NEWS.format(n=NUMBERS[right]), "village", 5, [you] if you else [])
    _remember(village)


def _remember(village):
    book = village.footing
    book["past"] = ([dict(year=book["now"]["year"], right=book["now"]["right"])] + book["past"])[:MOST_PAST]


def tally(village):
    """The most doors that you have ever got right, and whether it was all of them."""
    best = max((p["right"] or 0 for p in village.footing["past"]), default=0) if village.footing else 0
    return best, best == DOORS


def _said(village, door):
    out = []
    for (kind, value), part in zip(door["wishes"], door["words"]):
        lines = WISHES[kind]
        words = [BRINGS[one] for one in value] if kind == "brings" else [BRINGS[value]] if kind == "not" else [village.people[value].first] if kind == "nobut" else [value]
        text = lines[int(part * len(lines))].format(*words)
        out.append(text[0].upper() + text[1:])
    return " ".join(out)


def page(village):
    book, today = village.footing, village.today()
    now = book["now"] if book else None
    # It stays up until everybody has had their breakfast on the second.
    if now and (today - _begins(now["year"])).days > 1:
        now = None
    out = dict(up=bool(now), open=is_open(village), over=bool(now and now["over"]), waiting=bool(now and now["plan"] and not now["over"]), midnight=None, doors=[], walkers=[], plan=now["plan"] if now else None, right=now["right"] if now else None, luck="",
               past=missed.told(village, "firstfoot", book["past"], lambda p: p["right"] is None, "text") if book else [])
    if not now:
        return out
    if not _is_new_year(village, now):
        out["midnight"] = DAY - village.minute % DAY
    for who in now["walkers"]:
        p = village.people[who["id"]]
        out["walkers"].append(dict(who, name=p.name, first=p.first, carrying=BRINGS[who["brings"]]))
    by = {who["id"]: who for who in now["walkers"]}
    for n, door in enumerate(now["doors"]):
        host, came, pleased = village.people[door["host"]], "", None
        if now["over"] and now["plan"]:
            who = by[now["plan"][n]]
            pleased, lines = _pleases(door, who), GOOD if _pleases(door, who) else BAD
            came = lines[(n + now["year"] + village.seed) % len(lines)].format(host=host.first, who=village.people[who["id"]].first, what=BRINGS[who["brings"]])
        out["doors"].append(dict(id=host.id, name=host.name, first=host.first, home=door["home"], wish=_said(village, door), came=came, pleased=pleased))
    if now["over"]:
        out["luck"] = LUCK[now["right"]] if now["right"] is not None else out["past"][0]["text"]
    return out
