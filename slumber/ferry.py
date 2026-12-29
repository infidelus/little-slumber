"""
The ferry. The bridge is being painted, and until it's dry there's only you, and a very small boat.

It's the old puzzle about the fox, the goose, and the bag of corn, with a few more passengers.
Some of them can't be left on the bank with some of the others unless you're there. Nothing's
left to luck, and the fewest trips that each of them could be done in is worked out by trying
every possible way, which for a boat this size doesn't take long.
"""
import random
from collections import deque
from functools import lru_cache
from itertools import combinations

# What they're called, and how many seats they take up.
FARES = {
    "goose": ("the goose", 1), "fox": ("the fox", 1), "hen": ("the hen", 1), "corn": ("the bag of corn", 1), "cat": ("the cat", 1), "kipper": ("the kipper", 1), "dog": ("the dog", 1), "pie": ("the pie", 1),
    "norris": ("Norris, who’s six", 1), "goat": ("the goat", 1), "washing": ("the washing", 1), "piano": ("the piano", 2), "cow": ("the cow", 2), "one": ("", 1), "other": ("", 1),
}
# Who can't be left with whom, why not, and what happens if they are.
TROUBLE = [
    ("fox", "goose", "The fox would eat the goose.", "There were feathers. You turned round just in time."), ("fox", "hen", "The fox would eat the hen.", "The hen went up a tree, and had to be talked down."),
    ("goose", "corn", "The goose would eat the corn.", "The goose had got as far as undoing the string."), ("hen", "corn", "The hen would eat the corn.", "The hen had started on it. She said that she was only counting."),
    ("goat", "corn", "The goat would eat the corn.", "The goat had eaten the label off, for a start."), ("goat", "washing", "The goat would eat the washing.", "The goat had got a vest on. You’ve taken it off again."),
    ("cow", "washing", "The cow would lie on the washing.", "The cow had her eye on the washing, and was bending her knees."), ("cow", "corn", "The cow would eat the corn.", "The cow had put her whole head in the bag."),
    ("cat", "kipper", "The cat would eat the kipper.", "The cat was sitting next to the kipper, and looking somewhere else. You know what that means."), ("dog", "cat", "The dog would chase the cat.", "They’d been round the tree four times when you got back."),
    ("dog", "pie", "The dog would eat the pie.", "The dog had only licked it. Nobody need know."), ("norris", "pie", "Norris would eat the pie.", "Norris says that the crust was like that already."),
    ("norris", "piano", "Norris would play the piano.", "Norris knows half of one tune. You went back."), ("goose", "norris", "The goose would chase Norris.", "The goose had got Norris by the sock."),
    ("one", "other", "{one} and {other} aren’t speaking, and won’t share a boat, either.", "{one} and {other} had started speaking. You could hear it from the middle of the river."),
]
# Who wants to go across, and how many seats there are besides yours. New ones go at the end.
JOBS = [
    ("goose corn", 1), ("fox goose corn", 1), ("dog cat kipper", 1), ("cat kipper norris piano", 2), ("goose fox corn cow", 2), ("goose fox corn goat washing", 2), ("goose hen corn goat one other", 2), ("goose fox corn norris piano", 2),
    ("goose corn goat washing cow", 2), ("cat dog pie norris washing piano cow", 3), ("goose hen corn goat washing cow", 2), ("goose fox corn cat kipper dog norris", 2), ("goose hen corn norris piano cow", 2), ("goose pie norris goat washing piano cow", 2),
    ("goose hen corn norris goat piano cow", 2),
]
ENOUGH = 8                                       # how many to do in the fewest trips, for a gold star


def quarrel(some):
    """The first bit of trouble that there'd be if these were left by themselves."""
    return next((one for one in TROUBLE if one[0] in some and one[1] in some), None)


def _loads(who, seats):
    """Everything that could go in the boat at once, from going empty upwards."""
    for many in range(len(who) + 1):
        for load in combinations(who, many):
            if sum(FARES[fare][1] for fare in load) <= seats and not {"one", "other"} <= set(load):
                yield frozenset(load)


@lru_cache(maxsize=None)
def fewest(number):
    """How many trips it takes, if nobody makes a mistake."""
    names, seats = JOBS[number]
    everybody = frozenset(names.split())
    loads = list(_loads(sorted(everybody), seats))
    trips, waiting = {(everybody, True): 0}, deque([(everybody, True)])
    while waiting:
        near, here = waiting.popleft()
        if not near and not here:
            return trips[near, here]
        bank = near if here else everybody - near
        for load in loads:
            if load <= bank and not quarrel(bank - load):
                then = (near - load if here else near | load), not here
                if then not in trips:
                    trips[then] = trips[near, here] + 1
                    waiting.append(then)
    return 0


def _book(village):
    return dict(dict(done={}, now=None), **(village.ferry or {}))


def _pair(village, number):
    """Two people who aren't speaking. If everybody's speaking, it's two people who live a long way apart."""
    people = {p.id: p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)}
    feuds = [key.split("|") for key, bond in sorted(village.bonds.items()) if bond["kind"] == "feud"]
    feuds = [pair for pair in feuds if all(one in people for one in pair)]
    dice = random.Random(f"ferry {village.seed} {number}")
    if not feuds and len(people) < 2:
        return ["Mrs Pym", "Mr Tull"]
    chosen = dice.choice(feuds) if feuds else dice.sample(sorted(people), 2)
    names = [people[one].first for one in chosen]
    return names if names[0] != names[1] else [people[one].name for one in chosen]


def start(village, number):
    if type(number) is not int or not 0 <= number < len(JOBS):
        raise ValueError("nobody’s waiting there")
    village.ferry = dict(_book(village), now=dict(number=number, near=JOBS[number][0].split(), here=True, trips=0, slips=0, pair=_pair(village, number), over=False))
    return ""


def row(village, trip, load):
    """Row across with these in the boat. The trip is how many times you've rowed already, so that pressing it twice only counts once."""
    book = _book(village)
    now = book["now"]
    if not now or now["over"]:
        raise ValueError("there’s nobody left to take")
    if type(trip) is not int or trip != now["trips"] + now["slips"]:
        raise ValueError("you’re halfway across already")
    everybody, seats = JOBS[now["number"]][0].split(), JOBS[now["number"]][1]
    bank = [fare for fare in everybody if (fare in now["near"]) == now["here"]]
    if type(load) is not list or any(type(fare) is not str or fare not in bank for fare in load) or len(set(load)) != len(load):
        raise ValueError("they aren’t on this side")
    one, other = now["pair"]
    if sum(FARES[fare][1] for fare in load) > seats:
        raise ValueError("the boat’s gone down at one end. There are too many in it")
    if "one" in load and "other" in load:
        raise ValueError(f"{one} won’t get in with {other}, and {other} won’t get in at all")
    trouble = quarrel([fare for fare in bank if fare not in load])
    if trouble:
        book["now"] = dict(now, slips=now["slips"] + 1)
        village.ferry = book
        return trouble[3].format(one=one, other=other)
    near = [fare for fare in everybody if (fare in now["near"]) != (fare in load)]
    now = dict(now, near=near, here=not now["here"], trips=now["trips"] + 1)
    now["over"] = not near and not now["here"]
    if now["over"]:
        key, before = str(now["number"]), _perfect(book)
        # Nobody's marked down for coming back a second time and doing it worse.
        score = now["trips"] + now["slips"]
        book["done"] = dict(book["done"], **{key: min(score, book["done"].get(key, score))})
        if before < ENOUGH <= _perfect(book):
            village.tell("Everybody who wanted to get across the river has got across the river, and so has the piano. The paint on the bridge is dry now. Nobody had liked to say.", "village", 3, [])
    book["now"] = now
    village.ferry = book
    return ""


def _perfect(book):
    return sum(score == fewest(int(key)) for key, score in book["done"].items())


def tally(village):
    book = _book(village)
    return len(book["done"]), _perfect(book) >= ENOUGH


def page(village):
    book = _book(village)
    now = book["now"]
    if now:
        names, seats = JOBS[now["number"]]
        everybody, (one, other) = names.split(), now["pair"]
        called = {fare: {"one": one, "other": other}.get(fare) or FARES[fare][0] for fare in everybody}
        now = dict(number=now["number"], trip=now["trips"] + now["slips"], trips=now["trips"], slips=now["slips"], here=now["here"], over=now["over"], seats=seats, fewest=fewest(now["number"]),
                   fares=[dict(key=fare, name=called[fare], seats=FARES[fare][1], near=fare in now["near"]) for fare in everybody], rules=[why.format(one=one, other=other) for a, b, why, _ in TROUBLE if a in everybody and b in everybody])
    return dict(now=now, enough=ENOUGH, perfect=_perfect(book), jobs=[dict(many=len(names.split()), fewest=fewest(n), best=book["done"].get(str(n))) for n, (names, _) in enumerate(JOBS)])
