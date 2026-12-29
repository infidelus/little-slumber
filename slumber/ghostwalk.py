"""
The ghost walk. Six people have paid three pounds each to be shown round the village in the dark.

There are six stops, and at every one of them there are three things that you could say: something
that's true, something creepy, something that can't possibly have happened, or a joke. Each of the
visitors has one sort that they came for and one that they can't abide, and what they look like, and
what they're holding, is a good clue to which. Everybody starts with some patience. It goes down when they
get the sort that they can't abide, and comes back when they get the sort that they came for. When it
has all gone, so have they.

Every walk is made so that it can be done without losing any of them. There are only 729 ways of doing
one, so they're all tried, and that's also how it knows what the best would have been.
"""
import functools
import itertools
import random

STOPS, PARTY, CHOICES = 6, 6, 3
PATIENCE, MOST = 2, 3                            # what they start with, and the most that anybody has
EASY = 45                                        # if there are more ways than this of keeping them all, it isn't any trouble
KINDS = {"fact": "Something true", "creepy": "Something creepy", "tall": "A tall story", "joke": "A joke"}
FACE = {"love": 2, "fine": 1, "hate": 0}
# (who they are, what they came for, what they can't abide, and what you can see of them from here)
VISITORS = [
    ("Gordon", "fact", "tall", "has brought a clipboard, and has corrected the poster"), ("Pauline", "fact", "joke", "has read the book about this, and wants it taken seriously"), ("Desmond", "fact", "creepy", "likes old doorways, and has asked twice whether it’ll be frightening"),
    ("Tiger, who’s seven", "creepy", "fact", "is wearing a cape, and says that school was quite long enough"), ("Morwenna", "creepy", "joke", "is all in black, and has never been seen to smile"), ("Clive", "creepy", "tall", "wants to be frightened, but says that it has to be believable"),
    ("Aunt Bridie", "tall", "creepy", "loves a good yarn, and is already holding somebody’s sleeve"), ("Big Ron", "tall", "fact", "once caught a fish as long as a bus, and nods off if anybody mentions a date"), ("Fenella", "tall", "joke", "believes every word of everything, and gets upset if people laugh"),
    ("Barry", "joke", "creepy", "keeps saying “Woooo”, rather too loudly, and won’t stand at the back"), ("Sheila", "joke", "fact", "has come straight from the pub, and has a museum at work"), ("Mr Pym", "joke", "tall", "chuckles a good deal, but was an accountant, and likes things to add up"),
]
GHOSTS = ["Silas Grebe", "Old Mother Tansy", "Captain Ruddle", "Hepzibah Crake", "Jonah Pellow", "the Reverend Mould", "Barnaby Stoop", "Lady Agatha Threnody"]
STORIES = {
    "church": dict(
        fact="The tower’s three hundred years older than the rest. They ran out of money, and had to wait for somebody rich to feel guilty.", creepy="{ghost} was the last to be buried on the north side. The bell rang that night. The rope had been taken away to be mended.",
        tall="{ghost} climbed the tower in a gale, for a bet, held on to the weathercock, and came down in Belgium.", joke="People are dying to get in here. The vicar’s asked me to stop saying that."),
    "pub": dict(
        fact="It’s been a pub since 1604. The beam over the door came out of a ship, and you can still see where the pegs went.", creepy="There’s a chair in there that nobody sits in. {a} moved it once, to sweep. In the morning it was back, and it was warm.",
        tall="{ghost} drank forty pints in there in one sitting, stood up, sang all of Handel’s Messiah, and walked home along the washing lines.", joke="There’s a ghost in the cellar. They’ve asked it to leave, but it says that it only came in for the spirits."),
    "bridge": dict(
        fact="The bridge is from 1741. There was a toll of a halfpenny, and it was free on Sundays if you had a hat on.", creepy="If you stand in the middle, at midnight, and count the footsteps behind you, there’s always one more than there ought to be. Don’t turn round. {ghost} did.",
        tall="There was a troll under here until 1962. The council found it a flat.", joke="{ghost} fell off here in 1820, and was never seen again. It’s only four feet deep, so we think it was embarrassment."),
    "pond": dict(
        fact="It isn’t natural. It was dug for the carthorses, so that they could cool their feet, and it’s lined with clay that was trodden in by sheep.", creepy="On still nights there’s a face in it, looking up. It’s {ghost}. You’ll know, because yours moves when you do.",
        tall="It’s got no bottom. {a} dropped a saucepan in it, and had a letter about it from New Zealand.", joke="Somebody saw a white shape rise out of the water here, and hiss. It was a swan. They still wrote to the bishop."),
    "wood": dict(
        fact="The oaks are about four hundred years old. They were planted to be made into ships, and by the time they were ready, ships were iron.", creepy="Nobody whistles in {place}. It isn’t that you’ll be heard. It’s that something will finish the tune.",
        tall="The trees change places on the longest night. {ghost} went in to cut some holly, and came out in the reign of a different king.", joke="There’s a headless horseman in there. He’s very friendly, but he never sees you coming."),
    "hall": dict(
        fact="It came in pieces, on a train, in 1921. The village put it up in nine days, and the door’s on the wrong side because the plan was upside down.", creepy="The piano plays, some nights, with the lid locked. It’s always the same waltz, and it always stops at the same place. {ghost} never learnt the rest.",
        tall="In 1953 there were so many people dancing in there that the whole hall moved eleven feet to the left. You can see the marks.", joke="They held a séance here, and asked whether anybody was there. A voice said that the hall was booked until ten."),
    "school": dict(
        fact="There were seventy children in one room, and one stove. If you brought a lump of coal, you were allowed to sit near it.", creepy="Every September there’s one more name on the register than there are children. {a} calls it out, just in case. Last year, somebody answered.",
        tall="{ghost} was so clever that the school caught fire. They put it out with subtraction.", joke="It’s haunted by an old headmaster. You can tell that it’s him, because the ghost’s been told to see itself."),
    "shop": dict(
        fact="It was a forge first. That’s why the door’s so wide: it had to be, to get a horse in. The ring that they tied them to is still there.", creepy="{a} shuts at six. At ten past, the bell over the door goes. There’s never anybody there, but in the morning there’s a penny on the counter, and it’s always the same year.",
        tall="{ghost} kept a cheese in there that was so strong it once saw off two burglars, and was given a medal.", joke="There’s a ghost by the freezer. It’s always there. It says that it’s the only place where it feels at home."),
    "farm": dict(
        fact="The barn’s older than the house. People looked after their animals first in those days, and there’s a date over the door to prove it.", creepy="The dogs won’t cross the yard after dark. They sit at the edge, all in a row, and watch something go from one side to the other.",
        tall="They had a hen here that laid square eggs, and she could say one word, which was “Ow”.", joke="{ghost} walks through the milking shed every night. The cows don’t mind, but it’s murder on the yoghurt."),
}
REACTS = {
    "fact": dict(love=["{v} has written that down, and underlined it.", "{v} said “I didn’t know that”, and sounded very happy about it.", "{v} has asked how to spell it."], hate=["{v} has yawned, and not behind a hand.", "{v} asked whether there’ll be a test.", "{v} has started counting the bricks."]),
    "creepy": dict(love=["{v} is looking over both shoulders, and grinning.", "{v} whispered “Do another one.”", "{v} has gone up on tiptoe, to see whether it’s true."], hate=["{v} would like it to be known that they aren’t frightened, and is holding on to a gatepost.", "{v} has gone very pale, and wants to know where the bus stops.", "{v} is humming, so as not to hear."]),
    "tall": dict(love=["{v} said “Well I never”, and meant it.", "{v} is telling it to somebody else already, and it’s got bigger.", "{v} would like to shake whoever it was by the hand."], hate=["{v} said “That can’t be right”, and is doing a sum.", "{v} has folded both arms.", "{v} would like to see that in writing."]),
    "joke": dict(love=["{v} had to be patted on the back.", "{v} laughed so much that a light went on across the road.", "{v} has said it again, to make sure of remembering it."], hate=["{v} looked at you as though you’d dropped something.", "{v} said “Is that supposed to be funny?”", "{v} has sighed, and an owl answered."]),
}
GOES = ["{v} has remembered something about the oven, and has gone home.", "{v} has had enough, and has gone to wait for the number 12.", "{v} isn’t there any more. Nobody saw them go, which is the best trick of the night."]


def _book(village):
    return dict(dict(walks=0, done=0, all=0, best=0, now=None), **(village.ghostwalk or {}))


@functools.lru_cache(maxsize=64)
def _plan(seed, go):
    """(who has come, the places, and which three sorts of thing there are to say at each)."""
    for tries in itertools.count():
        dice = random.Random(f"ghost walk {seed} {go} {tries}")
        party = tuple(sorted(dice.sample(range(len(VISITORS)), PARTY)))
        if len({VISITORS[v][1] for v in party}) < 3 or max(sum(VISITORS[v][2] == k for v in party) for k in KINDS) > 3:
            continue                                              # they'd all want the same, and that's no trouble at all
        # The church is always last, because that's where you'd want to finish.
        stops = tuple(dice.sample([s for s in STORIES if s != "church"], STOPS - 1)) + ("church",)
        offers = tuple(tuple(dice.sample(list(KINDS), CHOICES)) for _ in range(STOPS))
        best, ways = 0, 0
        for told in itertools.product(*offers):
            tips, left, _ = walk(party, told)
            if not left:
                ways, best = ways + 1, max(best, tips)
                if ways > EASY:
                    break
        if 3 <= ways <= EASY:
            return party, stops, offers, best


FEELS = [{kind: "love" if kind == loves else "hate" if kind == hates else "fine" for kind in KINDS} for _, loves, hates, _ in VISITORS]
WORTH = dict(love=1, fine=0, hate=-1)


def _feels(visitor, kind):
    return FEELS[visitor][kind]


def walk(party, told):
    """(how many pounds you'd get, who has gone home, and after which stop, and how patient they all are) if you said all that."""
    tips, patience, left = 0, dict.fromkeys(party, PATIENCE), {}
    for v in party:
        for stop, kind in enumerate(told):
            worth = WORTH[FEELS[v][kind]]
            tips += worth > 0
            patience[v] = min(MOST, patience[v] + worth)
            if not patience[v]:
                left[v] = stop
                break
    return tips, left, patience


def start(village):
    book = _book(village)
    dice = random.Random(f"ghost walk names {village.seed} {book['walks']}")
    around = [p.first for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 18] or ["Somebody"]
    village.ghostwalk = dict(book, walks=book["walks"] + 1, now=dict(go=book["walks"], told=[], who=[dice.choice(around) for _ in range(STOPS)], ghosts=dice.sample(GHOSTS, STOPS)))
    return ""


def tell(village, stop, kind):
    """Say something. "stop" is where you thought you were, so that pressing it twice doesn't say two things."""
    book = _book(village)
    now = book["now"]
    if not now or len(now["told"]) >= STOPS:
        raise ValueError("nobody’s waiting")
    party, _, offers, _ = _plan(village.seed, now["go"])
    if type(stop) is not int or stop != len(now["told"]):
        raise ValueError("you’ve said that already")
    if type(kind) is not str or kind not in offers[stop]:
        raise ValueError("you can’t remember how that one goes")
    now = dict(now, told=now["told"] + [kind])
    tips, left, _ = walk(party, now["told"])
    if len(left) == PARTY:                                        # there isn't any point in carrying on
        now = dict(now, told=now["told"] + [offers[n][0] for n in range(len(now["told"]), STOPS)], alone=stop)
    book = dict(book, now=now)
    if len(now["told"]) == STOPS:
        kept = PARTY - len(left)
        if not book["done"]:
            village.tell("There’s been a ghost walk round the village, at three pounds a head. The ghosts haven’t been asked about it.", "village", 3, [])
        if not left and not book["all"]:
            village.tell("Everybody who set off on the ghost walk came back from it, and the vicar gave them all cocoa.", "village", 3, [])
        book.update(done=book["done"] + 1, all=book["all"] + (kept == PARTY), best=max(book["best"], tips))
    village.ghostwalk = book
    return ""


def tally(village):
    book = _book(village)
    return book["done"], book["all"] > 0


def page(village):
    book = _book(village)
    now, out = book["now"], dict(done=book["done"], all=book["all"], best=book["best"], kinds=KINDS, now=None)
    if not now:
        return out
    party, stops, offers, most = _plan(village.seed, now["go"])
    told, over = now["told"], len(now["told"]) >= STOPS
    seen = now.get("alone", len(told) - 1)
    names = {p["kind"]: p["name"] for p in village.map.places.values() if p["kind"] in STORIES}
    dice = random.Random(f"ghost walk faces {village.seed} {now['go']}")
    lines = {(sort, how): dice.sample(REACTS[sort][how], 3) for sort in KINDS for how in ("love", "hate")}

    def says(stop, kind):
        return STORIES[stops[stop]][kind].format(a=now["who"][stop], ghost=now["ghosts"][stop], place=names[stops[stop]])
    tips, left, patience = walk(party, told[:seen + 1])
    people = []
    for v in party:
        name, _, _, looks = VISITORS[v]
        had = [_feels(v, kind) for kind in told[:left.get(v, seen) + 1]]
        people.append(dict(face=v, name=name.split(",")[0], full=name, looks=looks, had=[FACE[h] for h in had], gone=left.get(v), patience=patience[v]))
    after = []
    if told:
        n = 0
        for person in people:
            v, kind = person["face"], told[seen]
            if person["gone"] == seen:
                after.append(GOES[n % len(GOES)].format(v=person["name"]))
                n += 1
            elif person["gone"] is None and _feels(v, kind) != "fine":
                after.append(lines[kind, _feels(v, kind)].pop().format(v=person["name"]))
    stop = seen if over else len(told)
    out["now"] = dict(go=now["go"], stop=stop, stops=STOPS, over=over, place=names[stops[stop]], kind=stops[stop], where=[names[s] for s in stops], people=people, tips=tips, most=most, kinds=told[:seen + 1], after=after, told=[says(n, k) for n, k in enumerate(told[:seen + 1])],
                      offers=[] if over else [[kind, says(stop, kind)] for kind in offers[stop]])
    return out
