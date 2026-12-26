"""Your own front room, if you live here: the wallpaper, the curtains, and whatever goes in the corner.

It can be seen through the window like everybody else's, and so people have an opinion of it. Somebody says what
theirs is once a day at the most, after something has changed, and whoever is staying in the same house as you gets
the first go. The colours and the drawing of it belong to web/cottage.js. This only knows what there is to choose from.
"""

import random

from . import resident

DAY = 1440
# What can be chosen, and what each is called on the tin. The names are never reordered, since they are only names.
CHOICES = {
    "paper": dict(tea="Weak tea", mint="Old mint", salmon="Salmon paste", tuesday="A wet Tuesday", heather="Heather", mustard="Mustard", cupboard="Inside of a cupboard", gravy="Gravy"),
    "pattern": dict(plain="Nothing on it", dots="Dots", stripes="Stripes", roses="Roses", ducks="Ducks", marrows="Marrows"),
    "curtains": dict(brick="Brick", bottle="Bottle green", plum="Plum", gold="Old gold", navy="Navy", net="Net, so as to see out"),
    "floor": dict(oak="Oak", dark="Dark boards", pine="Pine", tiles="Kitchen tiles", carpet="A carpet from a hotel"),
    "rug": dict(none="No rug", plum="Plum", navy="Navy", brick="Brick", moss="Moss", sheep="A sheepskin"),
    "picture": dict(pond="The pond", you="You", cow="A cow, looking left", ship="A ship, sinking", marrow="A marrow", duck="Three flying ducks"),
    "corner": dict(none="Nothing", armchair="An armchair", clock="A grandfather clock", piano="A piano", plant="A plant that is winning", pike="A stuffed pike", ladder="Somebody else’s ladder"),
}
BEFORE = dict(paper="cupboard", pattern="dots", curtains="brick", floor="oak", rug="none", picture="pond", corner="none")
LODGER = ["{a} has gone very quiet about it, and it is {a}’s house.", "{a} was not asked, and has said so to the kettle.", "{a} says that it’s only a front room, in the voice of somebody whose front room it is."]
THINKS = {
    "nosy": "{a} has seen it from the road, and from the path, and from the flower bed.", "kind": "{a} says that it must be very nice to have done it all by yourself.", "grumpy": "{a} preferred it when it was damp.",
    "proud": "{a} had that first, and had it in a better colour.", "honest": "{a} has said what everybody else was going to say behind the hedge.", "chatty": "{a} has described it to eleven people, and the shop has sold out of it.",
    "shy": "{a} likes it, and has told the gate.", "dreamy": "{a} looked in at it for quite some time, and then apologised to the curtains.", "tidy": "{a} says that the pattern doesn’t meet in the corner.",
    "daring": "{a} says that you could have gone further.", "early": "{a} has seen it with the light coming up behind it, and says that it doesn’t help.", "nightowl": "{a} says that it looks its best in the dark.",
}
DONE = {
    "paper": "{me} has put up some new wallpaper.", "pattern": "{me} has put up some new wallpaper.", "curtains": "{me} has got new curtains.", "floor": "{me} has had the floor up, and put a different one down.", "rug": "{me} has done something about the rug.",
    "picture": "{me} has hung a picture, and there is only one hole in the wall that you can see.", "corner": "{me} has done something about that corner.",
}


def _room(village):
    return dict(BEFORE, **village.you.get("room", {}))


def on_the_map(village):
    """For drawing it, whenever anybody looks in at the window."""
    if not village.you:
        return None
    me = resident.you(village)
    gifts = [one["gift"] for one in village.favours["shelf"]] if village.favours and village.favours["you"] == me.id else []
    return dict(place=me.home, room=_room(village), gifts=gifts[-6:], me=dict(id=me.id, coat=me.coat, hat=me.hat, height=me.height, age=me.age(village.today())))


def change(village, what, to):
    """Do something about it. Everything costs the same, which is nothing."""
    me = resident.at_home(village)
    if type(what) is not str or what not in CHOICES or type(to) is not str or to not in CHOICES[what]:
        raise ValueError("they don’t do that one any more")
    if _room(village)[what] == to:
        return "It is like that already."
    village.you["room"] = dict(_room(village), **{what: to})
    today = village.minute // DAY
    if village.you.get("seen") == today:
        return "There. You stood back, and trod on something."
    village.you["seen"] = today
    dice = random.Random(f"room {village.seed} {village.minute} {what} {to}")
    hosts = [p for p in village.living() if p.home == me.home and p is not me and village.is_adult(p)]
    near = hosts or [p for p in village.living() if p is not me and village.is_adult(p) and not (p.guest or p.visiting)]
    if not near:
        return "There. Nobody saw."
    p = dice.choice(near)
    text = f"{DONE[what].format(me=me.name)} {(dice.choice(LODGER) if hosts else THINKS[dice.choice(p.traits)]).format(a=p.first)}"
    village.tell(text, "resident", 4, [me, p])
    return text


def page(village):
    """What there is to choose from, and what you have got."""
    if not village.you or not resident.you(village).alive:
        return dict(here=False, away=bool(village.you))
    me = resident.you(village)
    return dict(here=True, away=False, place=me.home, name=village.place_name(me.home), room=_room(village), choices={what: [[key, name] for key, name in names.items()] for what, names in CHOICES.items()},
                host=next((p.name for p in village.living() if p.home == me.home and p is not me and village.is_adult(p)), ""))
