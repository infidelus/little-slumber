"""Charades, in somebody's front room.

One of the villagers gets up and acts out one of the others, without saying anything. Everybody else shouts out what they think it
is. They're all sure, and only one of them's right. You've got to work out who it's meant to be. Then it's your turn, and the room
has to guess.

Everything that's acted out is true: what they do at weekends, what they're like, and what they've got on their head. Nobody acts
out a job, because that's too easy.
"""
import random

from . import resident
from .council import KINDS

DAY = 1440
A_DAY, STAR, MOST, YOURS, YOUNGEST = 4, 8, 5, 3, 5          # goes in a day, how many for the star, how many things they'll act, how many you can, and who's old enough
YOUNG, OLD = 13, 65
# What can be acted out: (what it looks like, what it means, what somebody shouts when they've got it, and what it might be mistaken for). Each needs its movements in web/charades.js.
MIMES = {
    "vegetables": ("They’ve got hold of something with both hands. Down it goes, and they stand on it, and over the shoulder.", "grows vegetables", "Digging!", ["metal detecting", "old", "bell-ringing", "grumpy"]),
    "fishing": ("Both hands go back over one shoulder, and then forward. After that, nothing happens for a long time.", "goes fishing", "Fishing!", ["darts", "dreamy", "vegetables", "painting"]),
    "birdwatching": ("Both hands are up in front of their eyes, and they’re looking from one side to the other.", "watches birds", "Looking at birds!", ["shy", "nosy", "nightowl", "tall"]),
    "bell-ringing": ("Both hands are above their head, one on top of the other. Down they come, and up they go again.", "rings the bells", "Bell-ringing!", ["early", "tall", "fishing", "daring"]),
    "darts": ("One hand’s up by their ear, and one eye’s shut. The hand goes forward, very quickly.", "plays darts", "Darts!", ["fishing", "nosy", "painting", "cribbage"]),
    "painting": ("One hand’s holding something flat. The other one’s going up and down in the air, and now and then they lean back to look.", "paints pictures", "Painting!", ["tidy", "baking", "darts", "poetry"]),
    "knitting": ("Both hands are close together in front of them, and they’re going very fast, but not far.", "knits", "Knitting!", ["cribbage", "baking", "tidy", "shy"]),
    "baking": ("One arm’s round something, and the other hand’s going round and round inside it.", "bakes", "Stirring!", ["knitting", "model trains", "painting", "kind"]),
    "model trains": ("Both elbows are going round and round, and then one hand goes up and pulls something, twice.", "has got a model railway", "It’s a train!", ["bell-ringing", "baking", "daring", "dog"]),
    "metal detecting": ("One hand’s swinging slowly from side to side, just above the carpet. The other one’s at their ear.", "looks for buried treasure", "Hoovering! No, treasure!", ["nosy", "tidy", "vegetables", "short"]),
    "poetry": ("The back of one hand’s on their forehead. The other one goes slowly out to the side, and trembles.", "writes poetry", "Poetry!", ["dreamy", "honest", "proud", "nightowl"]),
    "cribbage": ("They’re holding something small, close to their chest. They look at you, and then they move something very small along a bit.", "plays cribbage", "Cards!", ["knitting", "nosy", "painting", "honest"]),
    "chatty": ("Both hands are opening and shutting, like ducks. So’s their mouth, but nothing’s coming out.", "never stops talking", "Somebody who talks!", ["baking", "kind", "daring", "dog"]),
    "nosy": ("They’re leaning right over, with one hand behind their ear.", "is nosy", "Somebody nosy!", ["metal detecting", "old", "darts", "shy"]),
    "kind": ("Both hands come away from their chest, with something in them, and it’s for you.", "is kind", "Somebody kind!", ["baking", "poetry", "proud", "honest"]),
    "grumpy": ("Their arms are folded. One foot’s stamping, and you can feel it through the floor.", "is grumpy", "In a bad mood!", ["proud", "short", "knitting", "old"]),
    "shy": ("Both hands are over their face. They come apart a little, and there’s an eye, and they shut again.", "is shy", "Somebody shy!", ["birdwatching", "nightowl", "young", "early"]),
    "proud": ("They’ve got hold of a lapel in each hand. Their chin’s in the air, and they’re going up and down on their toes.", "is proud", "Very pleased with themselves!", ["tall", "grumpy", "honest", "cribbage"]),
    "dreamy": ("Their chin’s on one hand. They’re looking at the corner of the ceiling, and swaying a bit.", "is a dreamer", "Miles away!", ["poetry", "young", "nightowl", "fishing"]),
    "tidy": ("One hand’s on their hip. The other one goes along something, and back, and then flicks at the end of it.", "is tidy", "Dusting!", ["painting", "metal detecting", "straw", "knitting"]),
    "daring": ("Both arms are straight out at the sides, and they’re wobbling. One foot goes in front of the other.", "is daring", "On a tightrope!", ["straw", "early", "dog", "chatty"]),
    "honest": ("One hand’s on their heart, and the other one’s up, as though somebody’s going to ask them something.", "is honest", "Somebody honest!", ["proud", "bare", "tall", "kind"]),
    "early": ("Both arms go up, and stretch. Then one hand comes down flat on something beside them, to stop it.", "gets up early", "Getting up!", ["bell-ringing", "tall", "straw", "short"]),
    "nightowl": ("There’s a finger on their lips. The other hand’s holding something up in front, and they’re going along on tiptoe.", "stays up all night", "Creeping about at night!", ["young", "nosy", "daring", "shy"]),
    "cap": ("They take hold of something above their eyes, and tug it down, twice.", "has got a flat cap", "A flat cap!", ["honest", "bare", "poetry", "darts"]),
    "bobble": ("One hand’s holding something down over their ear. The other one’s bouncing, right on the top of their head.", "has got a bobble hat", "A bobble hat!", ["bare", "tall", "metal detecting", "bell-ringing"]),
    "straw": ("Both hands start at the front of their forehead, and go a very long way out to each side.", "has got a straw hat", "A great big hat!", ["daring", "early", "cap", "chatty"]),
    "bare": ("They pat the top of their head, and hold out the other hand. It’s empty.", "has got no hat", "No hat!", ["bobble", "short", "kind", "honest"]),
    "tall": ("They’re on tiptoe, with one hand as high up as it’ll go, and they’re looking at it.", "is tall", "Somebody tall!", ["bell-ringing", "bare", "early", "bobble"]),
    "short": ("One hand’s held out flat, not very far off the floor, and they’re looking down at it.", "is short", "Somebody small!", ["dog", "young", "metal detecting", "grumpy"]),
    "young": ("There’s a thumb in their mouth. They’re swinging from side to side.", "is a child", "A little one!", ["short", "shy", "dreamy", "nightowl"]),
    "old": ("One hand’s on the small of their back. The other one’s leaning on something, and it’s tapping.", "is getting on a bit", "Somebody old!", ["vegetables", "grumpy", "nosy", "short"]),
    "dog": ("One arm’s being pulled straight out in front of them, in jerks, and the rest of them has to go too.", "has got a dog", "A dog! On a lead!", ["fishing", "short", "model trains", "daring"]),
}
LOOKS = ("cap", "bobble", "straw", "bare", "tall", "short", "young", "old", "dog")
HATS = {"a flat cap": "cap", "a bobble hat": "bobble", "a straw hat": "straw", "no hat at all": "bare"}
# How somebody goes about it, which is down to what they're like.
MANNER = {
    "chatty": "{a} isn’t allowed to say anything, and it’s hurting.", "nosy": "{a} has already looked at everybody else’s bits of paper.", "kind": "{a} has asked if everybody’s got a cushion.", "grumpy": "{a} didn’t want to play, and has pushed back the sofa.",
    "shy": "{a} would like you all to look the other way, and has been told that it doesn’t work like that.", "proud": "{a} has done this before, and was very good.", "dreamy": "{a} has stood up, and is trying to remember why.", "tidy": "{a} has straightened the rug first.",
    "daring": "{a} wanted to do it on the table.", "honest": "{a} says that it’s only fair to tell you that this won’t be any good.", "early": "{a} would like to get on with it, because it’s nearly bedtime.", "nightowl": "{a} is only just getting started.",
}
GOT = ["{a} sits down, and is given a biscuit.", "“I thought I’d made that much too easy,” says {a}.", "Everybody claps. {a} would like to do it again, but better.", "{a} says that you could tell from the feet."]
MISSED = ["It was {b}. {a} says that it couldn’t have been clearer.", "“{b}!” says {a}. “It was obviously {b}!”", "It was {b}. Nobody else got it either, and {a} has gone to put the kettle on."]
SAT = ["{b} was sitting there the whole time, and has never been so insulted.", "{b} was in the room, and says that it’s nothing like.", "{b} was on the sofa, and had thought that it was somebody else.", "{b} was watching, and wants to know who does that. “You do,” says everybody."]
ASKS = ["“Is it {b}?” says {a}.", "“{b}!” shouts {a}.", "“That’s {b},” says {a}. “That’s {b} to the life.”", "“I know! {b}!” says {a}."]
NOT = ["You shake your head.", "You hold up one finger, and have another go.", "You’re not allowed to groan, but you do."]
STUCK = ["Nobody says anything. Somebody coughs."]
WELL = ["{b} has asked how you knew about that.", "Everybody wants to know how long you’ve been practising.", "Somebody’s laughing so much that they have to go and stand in the hall.", "You get the last mince pie."]
NEVER = ["“Oh, {b},” says everybody. “Why didn’t you say?”", "You tell them that it was {b}, and there’s an argument.", "It was {b}. They say that they’d never have got that."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0), **(village.charades or {}))


def _everybody(village):
    """Whoever it might be, in the order that they're shown in."""
    return sorted((p for p in village.living() if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= YOUNGEST), key=lambda p: (p.first, int(p.id[1:])))


def true_of(village, p):
    """Everything about somebody that could be acted out."""
    age = p.age(village.today())
    found = [p.hobby, *p.traits, HATS[p.hat]] + [p.height] * (p.height in ("tall", "short") and age >= YOUNG)
    return [key for key in found + ["young"] * (age < YOUNG) + ["old"] * (age >= OLD) + ["dog"] * bool(p.dog) if key in MIMES]


def _fits(village, acts):
    """Everybody who does all of these."""
    return [p.id for p in _everybody(village) if set(acts) <= set(true_of(village, p))]


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in [now["target"], *now["room"], *([now["who"]] if now["who"] else [])]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def _theirs(village, dice):
    """Somebody gets up, and somebody else is what they're doing."""
    folk = _everybody(village)
    able = [p for p in folk if p.age(village.today()) >= 7]
    who = dice.choice(able)
    others = [p for p in folk if p is not who]
    dice.shuffle(others)
    # There can't be anybody else that all of it would do for, except whoever's doing it, and it wouldn't be them.
    found = [(p, true_of(village, p)) for p in others]
    target, acts = next(((p, acts) for p, acts in found if len(acts) >= 4 and set(_fits(village, acts)) <= {p.id, who.id}), (None, None))
    if not target:
        raise ValueError("nobody can think of anybody")
    dice.shuffle(acts)
    acts = acts[:MOST] if set(_fits(village, acts[:MOST])) <= {target.id, who.id} else acts
    # The ones that would do for nearly anybody come first.
    acts.sort(key=lambda key: -len(_fits(village, [key])))
    room = [p for p in others if p is not target and p.age(village.today()) >= 7][:3]
    if dice.random() < .4 and target.age(village.today()) >= 7:
        room[dice.randrange(3)] = target
    shouts = []
    for key in acts:
        wrong = [k for k in MIMES[key][3] if k not in acts and k not in true_of(village, target)]
        said = [key, *dice.sample(wrong, min(2, len(wrong)))]
        dice.shuffle(said)
        shouts.append([[room[i].id, one] for i, one in enumerate(said)])
    return dict(kind="theirs", who=who.id, target=target.id, room=[p.id for p in room], acts=acts, shouts=shouts, seen=1, wrong=[])


def _yours(village, dice):
    """You get up. Three things have to be enough to tell them from everybody else, if you choose the right three."""
    folk = _everybody(village)
    dice.shuffle(folk)

    def could(p):
        keys = true_of(village, p)
        return any(len(_fits(village, (a, b, c))) == 1 for a in keys for b in keys for c in keys)

    target = next((p for p in folk if could(p)), None)
    room = [p for p in folk if p is not target and p.age(village.today()) >= 7][:3]
    if not target or len(room) < 3:
        raise ValueError("nobody can think of anybody")
    return dict(kind="yours", who=None, target=target.id, room=[p.id for p in room], acts=[], said=[], left=[])


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("somebody’s still in the middle of one")
    if _more(village, book) <= 0:
        raise ValueError("everybody’s gone home")
    dice = random.Random(f"charades {village.seed} {book['number']}")
    made = _yours(village, dice) if book["number"] % 2 else _theirs(village, dice)
    village.charades = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1, now=dict(made, day=day, number=book["number"], over=False, right=False))


def _going(village, number, kind):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or now["kind"] != kind or type(number) is not int or number != now["number"]:
        raise ValueError("that one’s finished")
    return book, dict(now)


def _got(village, book, now):
    """Somebody's got it, and so that's one more."""
    now.update(over=True, right=True)
    book["good"] += 1
    if book["good"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} is getting good at charades. Several people have been asked to stop doing impressions of each other in the shop.", "village", 3, [me] if me else [])


def another(village, number):
    """They do something else that's true."""
    book, now = _going(village, number, "theirs")
    if now["seen"] >= len(now["acts"]):
        raise ValueError("that’s everything. You’ll have to say somebody")
    now["seen"] += 1
    village.charades = dict(book, now=now)


def guess(village, number, who):
    """Say who you think it is. If you're wrong, they do something else, until there isn't anything else."""
    book, now = _going(village, number, "theirs")
    if type(who) is not str or who not in [p.id for p in _everybody(village)] or who == now["who"]:
        raise ValueError("it isn’t them")
    if who in now["wrong"]:
        raise ValueError("you’ve already said that")
    if who == now["target"]:
        _got(village, book, now)
        resident.noticed(village, village.people[now["who"]], 2, "{me} guessed who I was doing at charades")
    else:
        now["wrong"] = [*now["wrong"], who]
        if now["seen"] < len(now["acts"]):
            now["seen"] += 1
        else:
            now["over"] = True
    village.charades = dict(book, now=now)


def act(village, number, key):
    """You act something out, and one of them says a name."""
    book, now = _going(village, number, "yours")
    if type(key) is not str or key not in MIMES:
        raise ValueError("nobody knows how to do that")
    if key in now["acts"]:
        raise ValueError("you’ve done that one")
    now["acts"] = [*now["acts"], key]
    fit = [i for i in _fits(village, now["acts"]) if i not in now["said"]]
    dice = random.Random(f"charades guess {village.seed} {number} {len(now['acts'])} {key}")
    said = dice.choice(fit) if fit else None
    now["said"], now["left"] = [*now["said"], said], [*now["left"], len(fit)]
    if said == now["target"]:
        _got(village, book, now)
        resident.noticed(village, village.people[said], 2, "{me} acted me out at charades, and everybody got it")
    elif len(now["acts"]) >= YOURS:
        now["over"] = True
    village.charades = dict(book, now=now)


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def _known(village, p):
    return dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), hobby=p.hobby, traits=[KINDS[t] for t in p.traits], hat=p.hat, height=p.height if p.age(village.today()) >= YOUNG else "", dog=p.dog or "")


def page(village):
    book, shown, people = _book(village), None, village.people
    now = _now(village, book)
    if now:
        dice, target, over = random.Random(f"what they said {village.seed} {now['number']}"), people[now["target"]], now["over"]
        shown = dict(number=now["number"], kind=now["kind"], over=over, right=now["right"])
        if now["kind"] == "theirs":
            who = people[now["who"]]
            acts = [dict(key=key, does=MIMES[key][0], shouts=[dict(id=i, first=people[i].first, says=MIMES[k][2], right=over and k == key) for i, k in now["shouts"][n]], **(dict(means=MIMES[key][1]) if over else {})) for n, key in enumerate(now["acts"]) if over or n < now["seen"]]
            shown.update(who=dict(id=who.id, name=who.name, first=who.first), manner=MANNER[dice.choice(who.traits)].format(a=who.first), acts=acts, seen=now["seen"], last=now["seen"] >= len(now["acts"]), wrong=now["wrong"],
                         folk=[_known(village, p) for p in _everybody(village) if p is not who])
            if over:
                end = dice.choice(GOT if now["right"] else MISSED).format(a=who.first, b=target.first)
                shown.update(target=dict(id=target.id, name=target.name, first=target.first), end=end, sat=dice.choice(SAT).format(b=target.first) if now["target"] in now["room"] else "")
        else:
            said = []
            for n, (one, left) in enumerate(zip(now["said"], now["left"])):
                asks = dice.choice(now["room"])
                said.append(dict(key=now["acts"][n], id=asks, says=dice.choice(ASKS).format(a=people[asks].first, b=people[one].first) if one else STUCK[0], no="" if one == now["target"] else dice.choice(NOT) if one else "", left=left))
            shown.update(target=_known(village, target), acts=said, most=YOURS, room=[dict(id=i, first=people[i].first) for i in now["room"]], end=dice.choice(WELL if now["right"] else NEVER).format(b=target.first) if over else "")
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, star=star, need=STAR, yours=bool(book["number"] % 2), you=village.you["id"] if village.you else None, mimes=[dict(key=key, means=m[1], sort="look" if key in LOOKS else "like" if key in KINDS else "do") for key, m in MIMES.items()])
