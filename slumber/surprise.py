"""
A surprise party, in a village where nobody can keep anything to themselves.

Somebody has a birthday coming. Everybody has to hear about the party, apart from the person it's for.
You choose whom to tell, and they tell whoever they always tell, and those people tell somebody else. If
you make somebody promise to keep it to themselves, then they do, and it stops there. Anybody you haven't
spoken to yourself hasn't promised anything.

It goes one step further every evening, and the party's only a few days off. So somebody who hears on the
last evening of all hasn't got time to let it out, and somebody at the end of a long line never hears.

Who tells whom comes from who gets on with whom, and from what they're like. There's always a way to do
it, and the fewest conversations that it can be done in is worked out before you're asked.
"""
import itertools
import random
from datetime import date

from . import resident, words

SIZES = [5, 6, 6, 7, 7, 8, 8, 9]         # how many guests, for the first party, the second and so on. After that it's nine
FEWEST = {5: (2, 2), 6: (2, 3), 7: (2, 3), 8: (3, 4), 9: (3, 4)}
EVENINGS = [2, 2, 3, 2, 3, 3, 2, 3]      # how many evenings there are before the party
ENOUGH = 5                               # parties done in as few conversations as they could be, for a gold star
HABITS = dict(chatty="can’t help it", nosy="swaps it for something better", kind="thinks that everybody would like to know", grumpy="only mentions it in passing", shy="says it very quietly", proud="likes to be the one who knew first",
              dreamy="forgets that it’s a secret", tidy="has a list", daring="shouts it over a wall", honest="can’t tell a lie, or not tell the truth", early="has told people by breakfast", nightowl="rings people up at midnight")
GUESSED = ["{x} opened the door in a paper hat, and said “Come in, I’ve done sandwiches.” {who} had told them.", "{x} has been practising looking surprised in the mirror. It was {who} who let it out.", "“I don’t want any fuss,” said {x}, to somebody who hadn’t said anything. {who} had.",
           "{x} asked {who} what was new, and {who} told them all of it, including the cake."]
MISSED = ["{names} never heard a word about it, and went to bed at nine.", "Nobody told {names}. There were hats left over, and that’s how it came out.", "{names} walked past, saw the balloons, and wasn’t happy."]
PARTY = ["{x} opened the door, put the light on, and found {n} people behind one settee.", "{x} came home with the shopping, and {n} people jumped out. The eggs didn’t make it.", "{n} people were so quiet in the dark that {x} had a cup of tea and half a crossword before anybody could say it.",
         "{x} said “Oh!” and then “Oh, you shouldn’t have,” and then counted them, and there were {n}.", "{n} people shouted “Surprise!” and so did the parrot from next door, a bit late. {x} had to sit down."]


def _book(village):
    return dict(dict(now=None, parties=0, neat=0, last=[]), **(village.surprise or {}))


def _about(village, p):
    return p and p.alive and not (p.dog or p.you or p.guest or p.visiting or p.left) and p.age(village.today()) >= 6


def _days_off(village, p):
    """How many days until their birthday."""
    today, (month, day) = village.today(), (int(n) for n in p.born[5:].split("-"))
    for year in (today.year, today.year + 1):
        when = date(year, month, min(day, 28) if month == 2 else day)
        if when >= today:
            return (when - today).days
    return 366


def whose(village):
    """Whoever's birthday is next, and hasn't had a party lately."""
    lately = [who for who in _book(village)["last"]]
    people = [p for p in village.living() if _about(village, p)]
    fresh = [p for p in people if p.id not in lately] or people
    return min(fresh, key=lambda p: (_days_off(village, p), int(p.id[1:])), default=None)


def spread(tells, told, promised, evenings):
    """How it goes round. There's a go for every evening, and each is a list of who told whom. Person 0 is the one who mustn't hear."""
    know, goes, now = set(told), [], [n for n in told if n not in promised]
    while now and len(goes) < evenings:
        go, after = [], []
        for n in now:
            for other in tells[n]:
                if other not in know:
                    know.add(other)
                    go.append([n, other])
                    if other and other not in promised:
                        after.append(other)
        if go:
            goes.append(go)
        if 0 in know:
            break
        now = after
    return know, goes


def fewest(tells, evenings, most=5):
    """Every way of doing it in as few conversations as possible, as (told, promised)."""
    many = len(tells)
    everybody, masks = (1 << many) - 2, [sum(1 << other for other in row) for row in tells]
    for size in range(1, most + 1):
        ways = []
        for told in itertools.combinations(range(1, many), size):
            start = sum(1 << n for n in told)
            for sworn in range(1 << size):
                quiet = {told[i] for i in range(size) if sworn >> i & 1}
                know, now = start, [n for n in told if n not in quiet]
                for _ in range(evenings):
                    new = 0
                    for n in now:
                        new |= masks[n]
                    new &= ~know
                    know |= new
                    if not new or know & 1:
                        break
                    now = [other for other in range(1, many) if new >> other & 1]
                if know == everybody:
                    ways.append((list(told), sorted(quiet)))
        if ways:
            return ways
    return []


def _arrange(village, x, number):
    """Choose the guests, and whom each of them tells."""
    dice, size = random.Random(f"party {village.seed} {number} {x.id}"), SIZES[min(number, len(SIZES) - 1)]
    others = sorted((p for p in village.living() if _about(village, p) and p is not x), key=lambda p: (-x.relations.get(p.id, 0), int(p.id[1:])))
    size = min(size, len(others))
    low, high = FEWEST.get(size, (1, 5))
    evenings = EVENINGS[min(number, len(EVENINGS) - 1)]
    best = None
    for go in range(80):
        near = others[:max(size, min(len(others), size + 8))]
        guests = dice.sample(near, size)
        people, tells = [x] + guests, [[]]
        for n, p in enumerate(guests, 1):
            many = dice.choice([2, 3] if "chatty" in p.traits else [1, 2, 2] if "nosy" in p.traits or "kind" in p.traits else [0, 1] if "shy" in p.traits else [1, 1, 2])
            liked = sorted((other for other in range(len(people)) if other != n), key=lambda other: -(p.relations.get(people[other].id, 0) / 25 + dice.random() * 4 - (1.2 if other == 0 else 0)))
            tells.append(sorted(liked[:many]))
        ways = fewest(tells, evenings)
        if not ways:
            continue
        # The good ones are where somebody has to promise, and somebody else has to hear just too late.
        leaks = {n for n, row in enumerate(tells) if 0 in row}
        fit = (low <= len(ways[0][0]) <= high, all(quiet for _, quiet in ways) + all(leaks - set(told) for told, _ in ways), -len(ways))
        if best is None or fit > best[0]:
            best = (fit, guests, tells, ways, evenings)
        if fit[0] and fit[1] == 2 and len(ways) <= 2:
            break
    return best[1:] if best else None


def start(village):
    book = _book(village)
    if _now(village):
        return
    x = whose(village)
    if not x:
        raise ValueError("there’s nobody to have a party for")
    found = _arrange(village, x, book["parties"])
    if not found:
        raise ValueError("there’s nobody to ask")
    guests, tells, ways, evenings = found
    village.surprise = dict(book, now=dict(x=x.id, guests=[p.id for p in guests], tells=tells, evenings=evenings, best=len(ways[0][0]), way=ways[0], tries=0, helped=False, over=False, end="", used=0))


def _now(village):
    """The party that's being arranged, unless somebody's gone in the meantime."""
    now = _book(village)["now"]
    if now and (now["over"] or all(_about(village, village.people.get(who)) for who in [now["x"], *now["guests"]])):
        return now
    return None


def _names(village, people):
    names = [village.people[who].first for who in people]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def tell(village, told, promised):
    """Put it about, and see where it gets to."""
    now, book = _now(village), _book(village)
    if not now or now["over"]:
        raise ValueError("there isn’t a party to tell anybody about")
    for some in (told, promised):
        if type(some) is not list or any(type(n) is not int or not 1 <= n <= len(now["guests"]) for n in some) or len(set(some)) != len(some):
            raise ValueError("they aren’t on the list")
    if set(promised) - set(told):
        raise ValueError("nobody can promise to keep a secret that they haven’t been told")
    if not told:
        raise ValueError("you’ll have to tell somebody")
    know, goes = spread(now["tells"], sorted(told), set(promised), now["evenings"])
    x, dice = village.people[now["x"]], random.Random(f"party told {village.seed} {book['parties']} {now['tries']}")
    now = dict(now, tries=now["tries"] + 1)
    if 0 in know:
        who = next(a for a, b in goes[-1] if b == 0)
        said = dice.choice(GUESSED).format(x=x.first, who=village.people[now["guests"][who - 1]].first)
        village.surprise = dict(book, now=now)
        return dict(goes=goes, well=False, said=said, missed=[], by=who)
    missed = [n for n in range(1, len(now["guests"]) + 1) if n not in know]
    if missed:
        village.surprise = dict(book, now=now)
        text = MISSED[len(missed) > 1 and 1 or dice.randrange(len(MISSED))]
        return dict(goes=goes, well=False, said=text.format(names=_names(village, [now["guests"][n - 1] for n in missed])), missed=missed, by=0)
    now.update(over=True, used=len(told))
    many = len(now["guests"]) + bool(village.you)
    number = words.NUMBERS[many] if many < len(words.NUMBERS) else str(many)
    now["end"] = dice.choice(PARTY).format(x=x.first, n=number)
    now["end"] = now["end"][0].upper() + now["end"][1:]
    neat = len(told) == now["best"] and not now["helped"]
    before = book["neat"]
    book.update(now=now, parties=book["parties"] + 1, neat=before + neat, last=(book["last"] + [x.id])[-12:])
    village.surprise = book
    x.mood += 12
    resident.noticed(village, x, 14, "{me} arranged a surprise party")
    for who in now["guests"]:
        p = village.people[who]
        p.relations[x.id] = p.relations.get(x.id, 0) + 4
        x.relations[who] = x.relations.get(who, 0) + 6
    village.tell(f"There was a surprise party for {x.name}. {now['end']}", "village", 6, [x])
    if before < ENOUGH <= book["neat"]:
        village.tell("Five surprise parties have been a surprise. Nobody has ever kept that many secrets here, or even one.", "village", 4, [])
    return dict(goes=goes, well=True, said=now["end"], missed=[], by=0)


def ask(village):
    """Somebody who has done this before will tell you where to begin."""
    now, book = _now(village), _book(village)
    if not now or now["over"]:
        raise ValueError("there isn’t a party to ask about")
    told, quiet = now["way"]
    village.surprise = dict(book, now=dict(now, helped=True))
    names = [village.people[now["guests"][n - 1]].first for n in told]
    first = next((n for n in told if n in quiet), told[0])
    name = village.people[now["guests"][first - 1]].first
    return f"It can be done with {words.NUMBERS[len(told)]} conversation{'s' if len(names) > 1 else ''}. One of them’s with {name}" + (", who has to promise." if first in quiet else ", who doesn’t have to promise anything.")


def stop(village):
    book = _book(village)
    if book["now"]:
        village.surprise = dict(book, now=None)


def tally(village):
    book = _book(village)
    return book["parties"], book["neat"] >= ENOUGH


def page(village):
    book, now, x = _book(village), _now(village), whose(village)

    def who(key):
        p = village.people[key]
        return dict(id=p.id, name=p.name, first=p.first)
    shown = None
    if now:
        habit = lambda p: next((HABITS[trait] for trait in p.traits if trait in HABITS), "means well")
        shown = dict(x=who(now["x"]), days=_days_off(village, village.people[now["x"]]), over=now["over"], evenings=now["evenings"], end=now["end"], best=now["best"], used=now["used"], tries=now["tries"], helped=now["helped"],
                     guests=[dict(who(key), tells=now["tells"][n], habit=habit(village.people[key])) for n, key in enumerate(now["guests"], 1)])
    return dict(now=shown, next=dict(who(x.id), days=_days_off(village, x)) if x else None, parties=book["parties"], neat=book["neat"], enough=ENOUGH)
