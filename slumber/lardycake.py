"""
Secret recipes. Everybody's got a cake that they're known for, and nobody will say what's in it.

So you bake one, and they have a piece. They'll tell you how many layers you've got right, and how
many of the others are in there somewhere, but not which. It's the old game of guessing the row of
pegs. A recipe is thought of before you start and never changes, and it's never sent to the browser
until you've got it.

The lardy cake is the baker's. It's the same one every time in each village, until somebody gets it.
"""
import random
from itertools import permutations

# What there is on the shelf. The first few are all that you need for the small ones. New ones go at the end.
SHELF = {"raisins": "raisins", "treacle": "treacle", "walnuts": "walnuts", "lemon": "lemon peel", "cherries": "cherries", "custard": "custard", "ginger": "ginger", "jam": "jam", "cinnamon": "cinnamon"}
# How many layers, how many of those things it could be, and how many cakes is good going.
SORTS = [(4, 6, 5), (4, 8, 6), (5, 9, 7)]
CAKES = ["Wet Weekend", "Thursday Slice", "Never-Fail", "Third Prize", "Upside-Down", "Funeral Cake", "Boil-and-Hope", "Plain But Good", "Mystery Traybake", "Seven-Cup", "Second Helping", "Shut-the-Door Sponge", "Mother’s Mistake", "Church Fete Special", "Fell-Off-the-Bus", "Weather Cake"]
LARDY, ENOUGH = "The Lardy Cake", 6                 # how many to get in good time for a gold star
# What they say about it when none of it's right, and then when they've been found out.
NONE = ["“No,” said {who}, after some thought. “No, there’s none of that in it.”", "{who} asked if there was any tea.", "{who} said that it was a very nice cake, but that it was a different cake."]
CAUGHT = {
    "chatty": "“That’s it! Don’t tell anybody,” said {first}, and then told the whole shop.", "nosy": "{first} wants to know who told you.", "kind": "“You could have just asked, love,” said {first}.", "grumpy": "“My mother took that to her grave,” said {first}. “I’d got it from the back of a packet, mind.”",
    "shy": "{first} nodded, and had a second piece, facing the other way.", "proud": "“It’s close,” said {first}, for quite a long time, and then had to admit it.", "dreamy": "“Is that what’s in it?” said {first}. “I’ve always wondered.”", "tidy": "{first} said that yours had straighter edges, which hurt.",
    "daring": "“Now try it with mustard,” said {first}.", "honest": "“That’s it exactly,” said {first}. “Yours is better, and I’m not pleased.”", "early": "{first} has got up at five to make it for thirty years, and says that you must have been looking in at the window.", "nightowl": "{first} only ever makes it after midnight, and had thought that nobody could smell it.",
}


def _book(village):
    return dict(dict(number=0, now=None, got=[], good=0), **(village.lardycake or {}))


def _bakers(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if village.is_adult(p) and not (p.you or p.guest or p.visiting)]


def _lardy_is_out(book):
    return any(one["cake"] == LARDY for one in book["got"])


def _offers(village, book):
    """Three people, with a small one, a proper one, and the lardy cake if nobody's got that yet."""
    dice, people = random.Random(f"cakes {village.seed} {book['number']}"), _bakers(village)
    if len(people) < 3:
        return []
    had = {one["who"] for one in book["got"][-12:]}
    fresh = [p for p in people if p.id not in had]
    three = dice.sample(fresh if len(fresh) > 5 else people, 3)
    baker = next((p for p in people if p.job == "baker"), None)
    if not _lardy_is_out(book) and baker:
        three = [p for p in three if p is not baker][:2] + [baker]
    names = dice.sample(CAKES, 3)
    offers = []
    for sort, (p, name) in enumerate(zip(three, names)):
        lardy = sort == 2 and p is baker and not _lardy_is_out(book)
        own = random.Random(f"lardy {village.seed}") if lardy else dice
        layers, things, _ = SORTS[sort]
        offers.append(dict(who=p.id, first=p.first, name=p.name, cake=LARDY if lardy else name, sort=sort, secret=own.sample(list(SHELF)[:things], layers)))
    return offers


def marks(cake, secret):
    """How many are in the right layer, and how many are in the wrong one."""
    right = sum(a == b for a, b in zip(cake, secret))
    return [right, len(set(cake) & set(secret)) - right]


def left(sort, tries):
    """How many recipes would fit with everything that's been said."""
    layers, things, _ = SORTS[sort]
    return sum(all(marks(cake, one) == said for cake, said in tries) for one in permutations(list(SHELF)[:things], layers))


def start(village, sort):
    book = _book(village)
    offers = _offers(village, book)
    if type(sort) is not int or not 0 <= sort < len(offers):
        raise ValueError("nobody’s got one of those")
    village.lardycake = dict(book, number=book["number"] + 1, now=dict(offers[sort], tries=[], said="", over=False, left=None))


def bake(village, turn, cake):
    book = _book(village)
    now = book["now"]
    if not now or now["over"]:
        raise ValueError("there’s nothing in the oven")
    if type(turn) is not int or turn != len(now["tries"]):
        raise ValueError("that one’s been eaten")
    layers, things, good = SORTS[now["sort"]]
    if type(cake) is not list or len(cake) != layers or any(type(one) is not str or one not in list(SHELF)[:things] for one in cake):
        raise ValueError(f"it needs something in all {'four' if layers == 4 else 'five'} layers")
    if len(set(cake)) != layers:
        raise ValueError("nothing goes in twice")
    if any(cake == before for before, _ in now["tries"]):
        raise ValueError("you’ve baked that one already, and they only ate it to be polite")
    said = marks(cake, now["secret"])
    tries, over = now["tries"] + [[cake, said]], said[0] == layers
    owner, dice = village.people[now["who"]], random.Random(f"taste {village.seed} {book['number']} {turn}")
    if over:
        words = CAUGHT[owner.traits[0]].format(first=now["first"])
    elif said == [0, 0]:
        words = dice.choice(NONE).format(who=now["first"])
    else:
        words = f"{now['first']} had a piece."
    book["now"] = dict(now, tries=tries, over=over, said=words, left=None if over else left(now["sort"], tries))
    if over:
        was = book["good"]
        book["good"] += len(tries) <= good
        book["got"] = (book["got"] + [dict(who=now["who"], name=now["name"], cake=now["cake"], layers=cake, tries=len(tries))])[-60:]
        if now["cake"] == LARDY:
            village.tell(f"The secret of the lardy cake is out. {now['name']} has had to sit down. There’s a queue outside the bakery, and all of them have brought their own {SHELF[cake[0]]}.", "village", 6, [owner])
        elif was < ENOUGH <= book["good"]:
            village.tell("There’s somebody in the village who only needs one mouthful. People have started eating with their backs turned.", "village", 4, [])
    village.lardycake = book


def stop(village):
    """Put your apron away. They won't tell you what it was."""
    book = _book(village)
    if book["now"]:
        village.lardycake = dict(book, now=None)


def tally(village):
    book = _book(village)
    return len(book["got"]), book["good"] >= ENOUGH


def page(village):
    book = _book(village)
    now = book["now"]
    if now:
        layers, things, good = SORTS[now["sort"]]
        shown = {key: now[key] for key in ("who", "first", "name", "cake", "sort", "tries", "said", "over", "left")}
        now = dict(shown, layers=layers, good=good, shelf=[[key, SHELF[key]] for key in list(SHELF)[:things]])
    offers = [dict({key: one[key] for key in ("who", "first", "name", "cake", "sort")}, layers=SORTS[one["sort"]][0], things=SORTS[one["sort"]][1]) for one in _offers(village, book)]
    return dict(now=now, offers=offers, good=book["good"], enough=ENOUGH, names=SHELF, got=[dict(one, id=one["who"]) for one in book["got"][::-1]])
