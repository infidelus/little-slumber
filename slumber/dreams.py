"""
What you dream about when you have a nap.

The dreams are about people who really live here, doing something that they really wouldn't. Each nap
has one, and you won't get the same sort twice until you have had them all. When you wake up you can
go and tell whoever was in it, if you think that's wise.

Everything here uses dice of its own, so that nothing else depends on it.
"""
import random

from . import resident, sheep

DAY = 1440
MOST_KEPT = 16

# {a} was in it, and {b} sometimes. {their} belongs to {a}. {ewe} is one of the sheep, and {cat} is one of the cats.
SCENES = {
    "giant": "{a} was as tall as the church, and was stepping over people very carefully, looking for {their} glasses.",
    "teapot": "{a} was the size of an egg cup, and lived in your teapot, and wanted to know when you were going to buy better tea.",
    "flying": "You could fly, and so could {a}, but {a} kept stopping to talk to people on roofs.",
    "forty": "There were forty of {a}, and only one chair.",
    "shop": "The sheep were running the shop. {ewe} was on the till, and wouldn’t give you any change.",
    "moon": "{a} had bought the Moon, and it had come in a van, and it wouldn’t go up the stairs.",
    "sea": "The whole village was under the sea, and nobody had mentioned it. {a} was taking a fish for a walk.",
    "bigcat": "{cat} was bigger than the church, and had gone to sleep on it. The service went ahead.",
    "organ": "You had to play the organ in front of everybody, and all the pipes were sausages. {a} said that you were flat.",
    "school": "You were late for school, in your pyjamas. {a} was the teacher, and the test was on Belgium.",
    "ducks": "The ducks were having a meeting about you, and {a} was taking the minutes.",
    "bus": "The bus came exactly on time. {a} waved it down, and it flapped twice, and flew away.",
    "soup": "The pond was soup. {a} was out in the middle in a boat, with a spoon, and said that it needed salt.",
    "door": "There was a door in your kitchen that you had never noticed. Behind it was {a}, who asked you to knock next time.",
    "postbox": "You were marrying the postbox. It was a lovely service, and {a} cried all the way through it.",
    "snail": "{a} was winning the Derby on a snail. {b} was second, on a wardrobe.",
}
TOLD = {
    "chatty": "{a} liked it so much that the whole village has now had the same dream.", "nosy": "{a} wants to know what else was in it, and what you had for supper.", "kind": "{a} is sorry to have bothered you while you were asleep.",
    "grumpy": "{a} would like you to ask, another time.", "shy": "{a} has gone bright red, and has promised not to do it again.", "proud": "{a} isn’t surprised to have been in it, and asks whether it was a big part.",
    "dreamy": "{a} says that you were in one last week, and that you were a lighthouse.", "tidy": "{a} would like to know what the place looked like. Was it clean?", "daring": "{a} is going to try it.",
    "honest": "{a} says that other people’s dreams are very dull, but that this one was all right.", "early": "{a} was up by then, and thinks that it must have been somebody else.", "nightowl": "{a} was awake at the time, and says that it’s quite possible.",
}
AGAIN = "{a} listened very politely."


def begin(village):
    """The dream for the next nap. Nothing is remembered until you wake up."""
    book = village.dreams or dict(seen=[], past=[], had=0)
    dice, today = random.Random(f"dream {village.seed} {village.minute} {book['had']}"), village.today()
    people = sorted((p for p in village.living() if p.age(today) >= 5 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    if len(people) < 2:
        return None
    new = [key for key in SCENES if key not in book["seen"]]
    last = book["past"][0]["key"] if book["past"] else ""
    key = dice.choice(new or [key for key in SCENES if key != last])
    a, b = dice.sample(people, 2)
    ewe, cat = dice.randrange(sheep.FLOCK), dice.randrange(len(village.cats)) if village.cats else 0
    if key == "bigcat" and not village.cats:
        key = "giant"
    there = [_face(p, today) for p in (a, b)] if "{b}" in SCENES[key] else [_face(a, today)] if "{a}" in SCENES[key] else []
    return dict(key=key, who=there, ewe=ewe, cat=cat, seed=dice.randrange(1000), told="",
                text=SCENES[key].format(a=a.name, b=b.name, their=a.their, ewe=sheep.flock(village)[ewe], cat=village.cats[cat]["name"] if village.cats else ""))


def _face(p, today):
    """What they looked like, because a dream doesn't change afterwards."""
    return dict(id=p.id, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today))


def remember(village, dream):
    """You have woken up, and for once you can still remember it."""
    if not dream:
        return
    book = village.dreams or dict(seen=[], past=[], had=0)
    today = village.today()
    dream = dict(dream, n=book["had"] + 1, date=f"{today.day} {today:%B} {today.year}")
    village.dreams = dict(had=book["had"] + 1, seen=book["seen"] + ([dream["key"]] if dream["key"] not in book["seen"] else []), past=([dream] + book["past"])[:MOST_KEPT])


def _about(village, dream):
    """Whoever it was about, if they still live here."""
    p = village.people.get(dream["who"][0]["id"]) if dream["who"] else None
    return p if p and p.alive else None


def tell(village, n):
    """Go and tell somebody that they were in it."""
    book = village.dreams
    dream = next((d for d in book["past"] if type(n) is int and d["n"] == n), None) if book else None
    if not dream:
        raise ValueError("you have forgotten that one")
    p = _about(village, dream)
    if not p:
        raise ValueError("there is nobody to tell")
    if dream["told"]:
        raise ValueError(f"you have told {p.first} already")
    dream["told"] = next((TOLD[t] for t in p.traits if t in TOLD), AGAIN).format(a=p.first)
    resident.noticed(village, p, 4, "{me} had a funny dream and came round to describe it")
    return dict(ok=True, said=dream["told"])


def page(village):
    book = village.dreams or dict(seen=[], past=[], had=0)
    return dict(had=book["had"], seen=len(book["seen"]), kinds=len(SCENES), past=[dict(d, tell=bool(_about(village, d)) and not d["told"]) for d in book["past"]])
