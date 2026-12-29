"""
The bird table, outside the classroom window.

You say what goes where, and then you sit still. Who comes depends on what there is to eat, where it is, what
month it is and how cold it's been, and all of that is as true to life as we could make it: a goldfinch really
does like niger seed, a dunnock really does stay on the ground, and a fieldfare doesn't come at all until
there's a frost and somebody has put an apple out.

A bird that you haven't met has to be looked up. There are three pages of the bird book open, and it's on one of them.
"""
import random

VISITORS = 9
ALL_YEAR = tuple(range(1, 13))
WINTER = (11, 12, 1, 2, 3)
COLD = 5                                         # degrees, for the ones that only come in when they have to
FOODS = {"seeds": "Sunflower hearts", "peanuts": "Peanuts", "fat": "A fat ball", "niger": "Niger seed", "worms": "Dried mealworms", "cheese": "Grated cheese", "apple": "Half an apple"}
# Peanuts only ever go in the feeder. A whole one can choke a chick.
PLACES = {"feeder": ("In the feeder", ("seeds", "peanuts", "fat", "niger")), "tray": ("On the table", ("seeds", "worms", "cheese", "fat")), "ground": ("On the grass", ("seeds", "worms", "cheese", "apple"))}
USUAL = dict(feeder="seeds", tray="seeds", ground="apple")

# What it's called, when it's about, how often it comes, what it comes for, the two that it gets mixed up with, what to look for, and something that's true.
BIRDS = {
    "robin": ("Robin", ALL_YEAR, 5, ("tray worms", "tray cheese", "ground worms", "ground cheese"), ("chaffinch", "dunnock"), "An orange face and an orange front, and thin legs.", "It’s called redbreast because there wasn’t a word for orange yet."),
    "bluetit": ("Blue tit", ALL_YEAR, 7, ("feeder seeds", "feeder peanuts", "feeder fat", "tray fat"), ("greattit", "coaltit"), "A small blue cap, a yellow front, and a thin dark line through the eye.", "It weighs about the same as a pound coin and a bit of change."),
    "greattit": ("Great tit", ALL_YEAR, 6, ("feeder seeds", "feeder peanuts", "tray seeds"), ("bluetit", "coaltit"), "A black head, white cheeks, and a black stripe all the way down a yellow front.", "The wider the stripe, the more important it is. It thinks so, anyway."),
    "coaltit": ("Coal tit", ALL_YEAR, 4, ("feeder seeds", "feeder peanuts"), ("greattit", "bluetit"), "A black head with a white patch at the back of the neck. There’s no yellow on it.", "It takes seeds away and hides them, and doesn’t remember where."),
    "longtail": ("Long-tailed tit", (10, 11, 12, 1, 2, 3), 3, ("feeder fat", "tray fat"), ("coaltit", "nuthatch"), "Tiny, round, and pink and white, with a tail that’s longer than the rest of it.", "They go about in a family, and sleep in a row with the smallest in the middle."),
    "sparrow": ("House sparrow", ALL_YEAR, 6, ("feeder seeds", "tray seeds", "ground seeds"), ("dunnock", "chaffinch"), "A grey crown, a black bib, and streaky brown on the back.", "They have dust baths, and they queue for them."),
    "dunnock": ("Dunnock", ALL_YEAR, 4, ("ground seeds", "ground cheese"), ("sparrow", "wren"), "Grey face, grey front, streaky brown back. It’s trying not to be noticed.", "Nobody notices it, and it has a more complicated home life than anybody in the village."),
    "wren": ("Wren", ALL_YEAR, 3, ("ground cheese", "ground worms"), ("dunnock", "robin"), "Very small and very brown, with its tail stuck straight up.", "When it’s cold they’ll all get into one nest box. The record is sixty-one."),
    "blackbird": ("Blackbird", ALL_YEAR, 6, ("ground apple", "ground worms", "tray cheese"), ("starling", "thrush"), "Black all over, with a yellow beak and a yellow ring round its eye.", "This one’s a male. The female is brown, and tired of explaining."),
    "thrush": ("Song thrush", ALL_YEAR, 4, ("ground apple", "ground worms"), ("fieldfare", "dunnock"), "Brown on top, and pale underneath, with dark spots like little arrows.", "It has a favourite stone for breaking snails on."),
    "starling": ("Starling", ALL_YEAR, 5, ("feeder fat", "tray fat", "tray worms", "tray cheese", "ground worms"), ("blackbird", "woodpecker"), "Dark and shiny, green and purple, with pale spots all over.", "It can do an impression of a telephone."),
    "chaffinch": ("Chaffinch", ALL_YEAR, 5, ("ground seeds", "tray seeds"), ("robin", "brambling"), "A blue-grey cap, a pink face and front, and two white bars on the wing.", "In the winter the males and the females often go about separately."),
    "brambling": ("Brambling", WINTER, 4, ("ground seeds",), ("chaffinch", "robin"), "A dark head, an orange shoulder and front, and a white tummy.", "It’s come from Norway or thereabouts, for the weather."),
    "goldfinch": ("Goldfinch", ALL_YEAR, 5, ("feeder niger", "feeder seeds"), ("siskin", "greenfinch"), "A red face, a black and white head, and a bright gold bar on the wing.", "A lot of them together is called a charm."),
    "greenfinch": ("Greenfinch", ALL_YEAR, 3, ("feeder seeds", "feeder niger", "tray seeds"), ("siskin", "goldfinch"), "Solid and mossy green, with a thick pink beak and a yellow edge to its wing.", "It sits in the middle of the food, and looks cross about sharing."),
    "siskin": ("Siskin", (12, 1, 2, 3, 4), 4, ("feeder niger", "feeder peanuts"), ("greenfinch", "goldfinch"), "Small, yellow and streaky, with a black cap and black bars on the wing.", "It likes to eat upside down."),
    "bullfinch": ("Bullfinch", ALL_YEAR, 2, ("tray seeds",), ("chaffinch", "robin"), "A black cap, a very bright pink front, a grey back, and hardly any neck.", "People used to teach them to whistle tunes."),
    "nuthatch": ("Nuthatch", ALL_YEAR, 3, ("feeder peanuts", "feeder seeds"), ("coaltit", "woodpecker"), "Blue-grey on top and peach underneath, with a black stripe through the eye like a burglar.", "It’s the only bird in Britain that can walk down a tree head first."),
    "woodpecker": ("Great spotted woodpecker", ALL_YEAR, 3, ("feeder peanuts", "feeder fat"), ("starling", "nuthatch"), "Black and white, with a big white patch on its back and bright red under its tail.", "Its tongue goes all the way round the back of its skull."),
    "dove": ("Collared dove", ALL_YEAR, 4, ("ground seeds", "tray seeds"), ("woodpigeon", "thrush"), "Pale and pinky-grey, with a thin black half-collar.", "There weren’t any in Britain until the 1950s. Now they’re on the roof."),
    "woodpigeon": ("Wood pigeon", ALL_YEAR, 4, ("ground seeds",), ("dove", "blackbird"), "Large and grey, with a pink chest and a white patch on its neck.", "Its feathers weigh more than its bones."),
    "fieldfare": ("Fieldfare", WINTER, 6, ("ground apple",), ("thrush", "blackbird"), "A grey head, a chestnut back, and a spotty front the colour of weak tea.", "It’s come from Scandinavia. It’ll guard one apple all day."),
}
YES = ["Yes, that’s a {name}.", "A {name}. It’s gone in the book.", "Quite right: it’s a {name}.", "That’s it exactly. A {name}."]
NO = ["No, that was a {name}.", "It’s a {name}, really.", "Not this time. It was a {name}."]
AFTER = ["{who} has drawn all of them, and they’ve all got the same face.", "{who} wants to know whether they have names. {who} has given them names.", "{who} was very quiet for the whole of it, and is now being very loud.", "{who} saw an ostrich. It hasn’t been written down.",
         "{who} is going to be a bird when {who} grows up.", "{who} counted eleven, but some of them were {who}’s own reflection."]


def _book(village):
    return dict(food=dict(USUAL), sitting=[], named={}, came={}, known=[], times=0, star=False) if village.birdtable is None else dict(village.birdtable)


def about(village, food):
    """Who might come to what's been put out, at this time of year: which place, which bird, and how likely it is."""
    month, cold = village.today().month, village.weather["temp"] <= COLD
    return [(place, bird, often) for bird, (_, months, often, likes, *_) in BIRDS.items() for place in PLACES
            if month in months and f"{place} {food[place]}" in likes and (cold or bird != "fieldfare")]


def fill(village, food):
    """Put it out, and work out who's coming."""
    if type(food) is not dict or set(food) != set(PLACES) or any(type(food[p]) is not str or food[p] not in PLACES[p][1] for p in PLACES):
        raise ValueError("the birds wouldn’t know what to do with that")
    book = _book(village)
    dice = random.Random(f"birdtable {village.seed} {book['times']}")
    could, coming, last = about(village, food), [], ""
    while len(coming) < VISITORS:
        place = dice.choice([p for p in PLACES if any(q[0] == p for q in could)])
        some = [(bird, often * (1 if bird in book["known"] else 2)) for where, bird, often in could if where == place and (bird != last or sum(q[0] == place for q in could) == 1)]
        if not some:
            continue
        last = dice.choices([b for b, _ in some], [w for _, w in some])[0]
        coming.append(dict(kind="bird", bird=last, place=place, choices=sorted((last,) + BIRDS[last][4], key=lambda b: BIRDS[b][0])))
    if village.cats and dice.random() < .35:
        cat = dice.choice(village.cats)
        coming.insert(dice.randint(3, 7), dict(kind="cat", name=cat["name"], colour=cat["colour"]))
    elif food["feeder"] in ("seeds", "peanuts") and dice.random() < .4:
        coming.insert(dice.randint(3, 7), dict(kind="squirrel", place="feeder"))
    came = dict(book["came"])
    for q in coming:
        if q["kind"] == "bird":
            came[q["bird"]] = came.get(q["bird"], 0) + 1
    book.update(food=dict(food), sitting=coming, named={}, came=came, times=book["times"] + 1)
    village.birdtable = book


def name(village, n, guess):
    """You've looked it up, and you think that you know what it is."""
    book = _book(village)
    if type(n) is not int or not 0 <= n < len(book["sitting"]) or book["sitting"][n]["kind"] != "bird":
        raise ValueError("there’s nothing there. It might have been a leaf")
    one = book["sitting"][n]
    if type(guess) is not str or guess not in one["choices"]:
        raise ValueError("that isn’t one of the pages that’s open")
    if str(n) in book["named"] or one["bird"] in book["known"]:
        raise ValueError("you’ve already looked that one up")
    bird, dice = BIRDS[one["bird"]], random.Random(f"{village.seed} {book['times']} {n}")
    book["named"] = dict(book["named"], **{str(n): guess})
    right = guess == one["bird"]
    if right:
        book["known"] = book["known"] + [one["bird"]]
        said = f"{dice.choice(YES).format(name=bird[0].lower())} {bird[6]}"
        if len(book["known"]) == len(BIRDS) and not book["star"]:
            book["star"] = True
            village.tell(f"All {len(BIRDS)} of the birds in the school’s bird book have been seen from the classroom window. The school has asked for a bigger book.", "village", 5, [village.people[village.you["id"]]] if village.you else [])
    else:
        said = f"{dice.choice(NO).format(name=bird[0].lower())} {bird[5]} There’ll be another one along."
    village.birdtable = book
    return dict(right=right, bird=one["bird"], text=said)


def tally(village):
    book = _book(village)
    return len(book["known"]), book["star"]


def page(village):
    book, today = _book(village), village.today()
    children = [p for p in village.living() if 4 <= p.age(today) <= 11 and not p.guest]
    dice = random.Random(f"{village.seed} at the window {book['times']}")
    who = dice.choice(children).first if children else "The teacher"
    return dict(times=book["times"], food=book["food"], foods=FOODS, places={k: dict(name=v[0], foods=v[1]) for k, v in PLACES.items()}, snow=village.weather["snow"] > 1, star=book["star"], of=len(BIRDS),
                sitting=[dict(q, known=q["kind"] == "bird" and q["bird"] in book["known"], named=book["named"].get(str(n), "")) for n, q in enumerate(book["sitting"])], after=dice.choice(AFTER).format(who=who),
                birds={k: dict(name=v[0], marks=v[5]) for k, v in BIRDS.items()},
                book=[dict(key=k, name=v[0], fact=v[6], came=book["came"].get(k, 0)) if k in book["known"] else dict(key="", winter=len(v[1]) < 12) for k, v in BIRDS.items()])
