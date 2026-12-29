"""
The word search, in the back of the parish magazine.

Everything in the list is hidden in the square, and when you've found it all there are some
letters left over. They aren't left over by accident. Whoever sets it knows a good deal about
everybody, and has never said who they are. That comes out in the end, too.

The square is filled until there's exactly enough room left for something to say, so nothing in
it is only there to take up space. It uses dice of its own, so that nothing else depends on it.
"""
import random
import unicodedata

from . import words

SIZES = {"small": (9, 7, 3, 34), "proper": (12, 12, 8, 44)}       # how many squares each way, how many words there have to be, how many directions they can go in, and the most letters that can be left over
WAYS = [(1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1), (-1, -1), (-1, 1)]
KEPT, OWNS_UP = 12, 5                                             # how many secrets are remembered, and which one is whose
SHORTEST, LONGEST = 4, 11
THINGS = {
    "sheds": ("What’s in the shed", "trowel twine flowerpot deckchair hosepipe creosote ladder wheelbarrow padlock spider bicycle secateurs dibber paintbrush cobwebs hammer sandpaper rake bucket dustsheet croquet stepladder jam_jar seed_tray mousetrap"),
    "teas": ("Things with tea", "crumpet tea_cake scone shortbread flapjack parkin gingernut custard Battenberg lardy_cake treacle marmalade gingerbread malt_loaf Eccles_cake Bakewell simnel buttercup eclair madeira garibaldi teabag saucer strainer teapot"),
    "weather": ("Weather", "drizzle downpour mizzle sleet hailstone thunder gale blustery breeze icicle puddle umbrella galoshes sunshine rainbow overcast frost fog snowdrift scorcher barometer lightning draughty windsock raincoat"),
    "birds": ("Birds", "blackbird robin wren goldfinch chaffinch blue_tit nuthatch sparrow starling jackdaw magpie heron kingfisher swallow cuckoo barn_owl woodpecker dunnock moorhen lapwing skylark treecreeper pheasant rook thrush"),
    "church": ("In church", "hassock pulpit steeple bell_rope organist hymn_book belfry vestry candle pew lectern crypt chorister cassock flowers sexton sermon weathercock verger raffle harvest bats draught lychgate churchmouse"),
    "vegetables": ("On the allotments", "marrow parsnip beetroot runner_bean cabbage turnip leek rhubarb radish cauliflower sprouts broad_bean swede artichoke lettuce cucumber carrot spinach celery potato onion pumpkin compost slugs scarecrow"),
}
PEOPLE, HOUSES, PETS = "neighbours", "houses", "pets"
NAMED = {PEOPLE: "People who live here", HOUSES: "Front gates", PETS: "Cats and dogs"}
# What the letters that are left over might say. There are a lot of them, of all lengths, because one of them has to fit.
SAYS = [
    "{a} cheats at whist.", "{a} dyes it.", "{a} snores in church.", "{a} sings in the bath.", "{a} feeds the fox.", "{a} talks to the marrows.", "{a} has never liked tea.", "{a} buys the jam, and puts new labels on.",
    "{a} has a second shed.", "{a} can’t swim.", "{a} ate the raffle prize.", "{a} reads the last page first.", "{a} waves to the bus.", "{a} wears two vests.", "{a} is scared of the geese.", "{a} broke the teapot.", "{a} keeps a list.",
    "{a} dances when nobody’s looking.", "{a} has forgotten {b}’s name.", "{a} still has {b}’s ladder.", "{a} thinks {b} is marvellous.", "{a} let {b} win.", "{a} told {b} it was homemade.", "{a} knows what {b} did with the trifle.",
    "{a} hid from {b} behind a hedge.", "{a} owes {b} a pound.", "{a} has read {b}’s postcard.", "{a} knitted that for {b}, and {b} has hidden it.", "Don’t lend {a} a book.", "Don’t let {a} near the piano.", "Ask {a} about the canoe.",
    "Ask {a} why the gnome has no hat.", "Never play cards with {a}.", "It was {a} who rang the bell.", "It was {a} who let the pig out.", "It was {a} in the photograph all along.", "Nobody has told {a} yet.", "Look in {a}’s shed.", "That’s not the first hat {a} has sat on.",
    "{a} didn’t catch that fish.", "The fish {a} caught was from the shop.", "{a} has eleven clocks, and is always late.", "{a} once met the Queen, and asked her to mind the dog.", "{a} has a tattoo of a teapot.", "{a} is the one who hums.",
    "{a} is allergic to {b}.", "{a} said it was the cat.", "{a} has the other glove.", "{a} winked at {b} during the hymn.", "{a} eats the middle out of the cheese.", "There’s nothing in {a}’s violin case but sandwiches.",
]
OWNS = ["It was me. {a}", "It’s {a} who does these.", "Well done, from {a}.", "You’ve found me out. Signed, {a}", "Yes, it was me all the time. Love, {a}", "Don’t tell anyone that it’s {a}.", "I set these in the bath. Yours, {a}", "Nobody ever suspects {a}.", "Guess who. Yes, it’s {a}.",
        "Please don’t tell the vicar that it was {a}.", "There, now. It was {a} all along.", "It was {a}, with a pencil, in the kitchen.", "I’m {a}, and I know everything.", "Now you know that it’s {a}.", "You didn’t think that it was {a}, did you?", "Hello. I’m {a}. I do these on a Tuesday.", "It was {a}. You may have a biscuit."]


def letters_of(text):
    """Only the letters, in capitals, and without anything on top of them."""
    return "".join(c for c in unicodedata.normalize("NFD", text).upper() if "A" <= c <= "Z")


def _book(village):
    return dict(dict(now=None, go=0, done=0, secrets=[], setter="", sort={}), **(village.hidden or {}))


def _residents(village):
    return [p for p in village.living() if not p.you and not p.guest and not p.visiting]


def _about(village, theme):
    """What there is to hide, as [how it's written, only the letters]."""
    if theme == PEOPLE:
        names = [n for p in _residents(village) for n in (p.first, p.last)]
    elif theme == HOUSES:
        names = [p["name"].replace(" Cottage", "") for p in village.map.places.values() if p["kind"] in ("home", "farm", "pub", "church")] + [p.last for p in _residents(village)]
    elif theme == PETS:
        names = [cat["name"] for cat in village.cats] + [p.dog for p in _residents(village) if p.dog] + words.DOGS + words.CATS
    else:
        names = [n.replace("_", " ") for n in THINGS[theme][1].split()]
    found = {}
    for name in names:
        plain = letters_of(name)
        if SHORTEST <= len(plain) <= LONGEST:
            found.setdefault(plain, name)
    return [[name, plain] for plain, name in found.items()]


def themes(village):
    """What it can be about, and the ones that there's enough of to fill a square."""
    every = {**{key: text for key, (text, _) in THINGS.items()}, **NAMED}
    return {key: text for key, text in every.items() if key in THINGS or len(_about(village, key)) >= 16}


def _count(rows, word):
    """How many times something is in there, whichever way you look at it."""
    size, times = len(rows), 0
    for y in range(size):
        for x in range(size):
            for a, b in WAYS:
                ex, ey = x + a * (len(word) - 1), y + b * (len(word) - 1)
                times += 0 <= ex < size and 0 <= ey < size and all(rows[y + b * i][x + a * i] == word[i] for i in range(len(word)))
    return times // (2 if word == word[::-1] else 1)


def _fill(dice, stock, size, least, ways, most, lines):
    """One go at it. The square is filled up with words until what's left is just the right size for something to say."""
    grid, placed, order = {}, [], dice.sample(stock, len(stock))
    most = dice.choice([n for n in sorted(lines) if 14 <= n <= most] or [most])
    for name, word in order:
        if any(word in other or other in word or word in other[::-1] or other[::-1] in word for _, other, *_ in placed):
            continue
        spots = []
        for y in range(size):
            for x in range(size):
                for a, b in WAYS[:4] if ways == 3 else WAYS:
                    if ways == 3 and (a, b) == (1, -1):
                        continue
                    ex, ey = x + a * (len(word) - 1), y + b * (len(word) - 1)
                    if 0 <= ex < size and 0 <= ey < size:
                        cells = [(x + a * i, y + b * i) for i in range(len(word))]
                        same = [grid.get(c) == letter for c, letter in zip(cells, word)]
                        if all(s or c not in grid for s, c in zip(same, cells)) and not all(same):
                            spots.append((sum(same) + dice.random() * 1.6 + (.5 if a and b else 0), cells))
        if not spots:
            continue
        cells = max(spots)[1]
        grid.update(zip(cells, word))
        placed.append((name, word, cells[0], cells[-1]))
        left = size * size - len(grid)
        if len(placed) >= least and left <= most and left in lines:
            text = dice.choice(lines[left])
            spare = iter(letters_of(text))
            rows = ["".join(grid.get((x, y)) or next(spare) for x in range(size)) for y in range(size)]
            if all(_count(rows, word) == 1 for _, word, *_ in placed):
                return rows, placed, text
    return None


def start(village, theme, size):
    if type(size) is not str or size not in SIZES:
        raise ValueError("it doesn’t come in that size")
    if type(theme) is not str or theme not in themes(village):
        raise ValueError("there isn’t one about that")
    book, people = _book(village), _residents(village)
    if len(people) < 2:
        raise ValueError("there’s nobody left to say anything about")
    dice = random.Random(f"word search {village.seed} {book['go']}")
    setter = village.people.get(book["setter"])
    if not setter or not setter.alive:                                   # whoever it was, somebody else has taken it on
        setter = dice.choice([p for p in people if village.is_adult(p)] or people)
    told = [s["text"] for s in book["secrets"]]
    owns = book["done"] % 20 == OWNS_UP - 1
    lines = {}
    for text in [t.format(a=setter.first) for t in OWNS] if owns else [t.format(a=a.first, b=b.first) for t in SAYS for a, b in [dice.sample(people, 2) for _ in range(4)] if a.first != b.first]:
        if text not in told:
            lines.setdefault(len(letters_of(text)), []).append(text)
    across, least, ways, most = SIZES[size]
    stock = _about(village, theme)
    made = next(filter(None, (_fill(dice, stock, across, least, ways, most, lines) for _ in range(900))), None)
    if not made:
        raise ValueError("whoever sets it has run out of pencil. Try a different one")
    rows, placed, text = made
    village.hidden = dict(book, go=book["go"] + 1, setter=setter.id, now=dict(theme=theme, size=size, rows=rows, words=[[name, *a, *b] for name, _, a, b in placed], found=[], ring=None, text=text, owns=owns))
    return ""


def _now(village):
    book = _book(village)
    if not book["now"]:
        raise ValueError("there isn’t one on the go")
    return book, book["now"]


def mark(village, line):
    """You've put a ring round something. Is it one of them?"""
    book, now = _now(village)
    size = len(now["rows"])
    if type(line) is not list or len(line) != 4 or not all(type(n) is int and 0 <= n < size for n in line):
        raise ValueError("that’s off the edge of the page")
    if len(now["found"]) == len(now["words"]):
        raise ValueError("you’ve found them all")
    x, y, a, b = line
    which = next((i for i, (_, *at) in enumerate(now["words"]) if at in ([x, y, a, b], [a, b, x, y])), None)
    if which is None:
        across, down = a - x, b - y
        if across and down and abs(across) != abs(down):
            return dict(hit=False, text="They only go in straight lines.")
        steps = max(abs(across), abs(down))
        read = "".join(now["rows"][y + down * i // max(1, steps)][x + across * i // max(1, steps)] for i in range(steps + 1))
        return dict(hit=False, text=f"{read} isn’t in the list." if steps else "")
    if which in now["found"]:
        return dict(hit=False, text="You’ve had that one.")
    found = now["found"] + [which]
    name = now["words"][which][0]
    now = dict(now, found=found, ring=None if now["ring"] == which else now["ring"])
    if len(found) < len(now["words"]):
        village.hidden = dict(book, now=now)
        left = len(now["words"]) - len(found)
        return dict(hit=True, text=f"{name[0].upper() + name[1:]}. {'There’s one more' if left == 1 else f'There are {words.NUMBERS[left] if left < 13 else left} more'}.")
    secret = dict(text=now["text"], owns=now["owns"], day=village.minute // 1440)
    village.hidden = dict(book, now=now, done=book["done"] + 1, secrets=([secret] + book["secrets"])[:KEPT], sort=dict(book["sort"], **{now["theme"]: book["sort"].get(now["theme"], 0) + 1}))
    if now["owns"]:
        setter = village.people.get(book["setter"])
        if setter and setter.alive:
            setter.mood += 6
            village.tell(f"It’s {setter.name} who does the word search in the parish magazine. It’s been going for years, and nobody had thought to read the letters that were left over.", "village", 5, [setter])
    return dict(hit=True, text=f"{name[0].upper() + name[1:]}. That’s all of them.")


def ask(village):
    """A ring round where one of them begins."""
    book, now = _now(village)
    left = [i for i in range(len(now["words"])) if i not in now["found"]]
    if not left:
        raise ValueError("you’ve found them all")
    which = now["ring"] if now["ring"] in left else max(left, key=lambda i: (len(now["words"][i][0]), -i))
    village.hidden = dict(book, now=dict(now, ring=which))
    name = now["words"][which][0]
    return f"{name[0].upper() + name[1:]} starts in the ring."


def tally(village):
    done = _book(village)["done"]
    return done, done >= OWNS_UP


def page(village):
    book = _book(village)
    now, setter = book["now"], village.people.get(book["setter"])
    known = book["done"] >= OWNS_UP and any(s["owns"] for s in book["secrets"])
    out = dict(themes=[dict(key=key, name=name, done=book["sort"].get(key, 0)) for key, name in themes(village).items()], done=book["done"], star=OWNS_UP, secrets=[s["text"] for s in book["secrets"]],
               setter=dict(id=setter.id, name=setter.name) if setter and known else None, now=None)
    if now:
        found = set(now["found"])
        out["now"] = dict(go=book["go"], theme=themes(village).get(now["theme"]) or {**NAMED, **{k: t for k, (t, _) in THINGS.items()}}[now["theme"]], size=now["size"], rows=now["rows"],
                          words=[dict(name=name[0].upper() + name[1:], at=at if i in found else None) for i, (name, *at) in enumerate(now["words"])], order=now["found"],
                          owns=now["owns"] and len(found) == len(now["words"]), ring=now["words"][now["ring"]][1:3] if now["ring"] is not None else None, text=now["text"] if len(found) == len(now["words"]) else "")
    return out
