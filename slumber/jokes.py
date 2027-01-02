"""The joke that's going round.

You tell somebody a joke. If they laugh, they'll tell it to other people, and if those people laugh, then so will they. Nobody is given
it by dice alone: it only goes from one person to another when those two really are having a conversation. It goes on until everybody
who'd like it has heard it, or until the last person who thought that it was funny has got tired of it.

There are four sorts of joke, and everybody laughs at one or two of them. Which they are can be told from what people are like.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, YOUNGEST = 3, 20, 5            # how many jokes in a day, how many people for the star, and who's old enough
FRESH = 1 * DAY                             # how long somebody goes on telling it
KEPT = 6
PEOPLE, OFFERED = 6, 3
TELLS, TALKER, QUIET, FORGETS = .3, 2, .4, .3        # how likely one conversation is to do it, how much more or less for some people, and how often somebody dreamy can't remember the end

SORTS = {"knock": "Knock-knock jokes", "doctor": "Doctor, doctor jokes", "beast": "Jokes about animals", "pun": "Plays on words"}
LIKES = dict(chatty="knock", nosy="knock", daring="knock", grumpy="doctor", honest="doctor", nightowl="doctor", kind="beast", shy="beast", dreamy="beast", tidy="pun", proud="pun", early="pun")
JOKES = [
    ("knock", "the one about the cows", "Knock, knock. Who’s there? Cows go. Cows go who?", "No, they don’t. Cows go moo."),
    ("doctor", "the one about the curtains", "Doctor, doctor, I feel like a pair of curtains.", "Pull yourself together."),
    ("beast", "the one about the kangaroo", "What do you get if you cross a sheep with a kangaroo?", "A woolly jumper."),
    ("pun", "the one about the cake", "What’s the fastest cake in the world?", "Scone."),
    ("knock", "the one about the lettuce", "Knock, knock. Who’s there? Lettuce. Lettuce who?", "Let us in. It’s freezing out here."),
    ("doctor", "the one about the bridge", "Doctor, doctor, I think I’m a bridge. What’s come over you?", "Two cars and a bus."),
    ("beast", "the one about the deer", "What do you call a deer with no eyes?", "No idea."),
    ("pun", "the one about the cheese", "Which cheese would you use to hide a horse?", "Mascarpone."),
    ("knock", "the one about the tank", "Knock, knock. Who’s there? Tank. Tank who?", "You’re welcome."),
    ("doctor", "the one about being ignored", "Doctor, doctor, everybody keeps ignoring me.", "Next, please."),
    ("beast", "the one about the bees", "Why do bees hum?", "Because they’ve forgotten the words."),
    ("pun", "the one about the tomato", "Why did the tomato blush?", "Because it saw the salad dressing."),
    ("knock", "the one that goes “Boo”", "Knock, knock. Who’s there? Boo. Boo who?", "There’s no need to cry about it."),
    ("doctor", "the one about the fifty-nine seconds", "Doctor, doctor, I’ve only got fifty-nine seconds to live.", "Wait a minute, please."),
    ("beast", "the one about the donkey", "What do you call a donkey with three legs?", "A wonky."),
    ("pun", "the one about the maths book", "Why was the maths book so sad?", "It had too many problems."),
]
LAUGHED = ["{a} laughs so much that a passing dog joins in.", "There’s a silence, and then {a} gets it, and has to hold on to something.", "“Oh, that’s dreadful,” says {a}, who’s already looking round for somebody to tell.", "{a} makes a noise like a kettle, and has to sit down."]
POLITE = ["{a} says “Very good,” and looks at the sky.", "“Is that the end?” says {a}.", "{a} smiles, the way that people do in photographs.", "{a} asks you to explain it. That doesn’t help."]
NEWS = ["There’s a joke going round. It’s {name}, and {many} people have heard it. Some of them have heard it twice.", "{many} people have now been told {name}. {last} was the last, and hadn’t done anything to deserve it."]
STARRED = "{many} people have been told the same joke, and it was {you} who started it. The vicar has asked whether it could be left out of Sunday."


def laughs(traits, sort):
    return any(LIKES[t] == sort for t in traits)


def _book(village):
    return {**dict(number=0, day=-1, told=0, now=None, past=[], best=0, seen=[]), **(village.jokes or {})}


def _able(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and p.age(today) >= YOUNGEST]


def _left(village, book):
    return A_DAY - (book["told"] if book["day"] == village.minute // DAY else 0)


def _offer(village, book):
    """Three jokes of different sorts, and half a dozen people. At least two of them would laugh at one of the jokes, and two wouldn't laugh at any one of them."""
    dice, people, jokes, some = random.Random(f"joke {village.seed} {book['number']}"), _able(village), [], []
    first = book["number"] * OFFERED
    for n in range(len(JOKES)):
        k = (first + n) % len(JOKES)
        if len(jokes) < OFFERED and JOKES[k][0] not in [JOKES[j][0] for j in jokes]:
            jokes.append(k)
    for go in range(60):
        some = dice.sample(people, min(PEOPLE, len(people)))
        if all(2 <= sum(laughs(p.traits, JOKES[j][0]) for p in some) <= len(some) - 2 for j in jokes):
            break
    return jokes, [p.id for p in some]


def _hear(village, now, b, source):
    funny = laughs(b.traits, JOKES[now["joke"]][0])
    now["heard"].append(dict(id=b.id, first=b.first, name=b.name, traits=list(b.traits), source=source, at=village.minute, laughed=funny))
    if funny:
        b.mood = min(100, b.mood + 2)
    return funny


def tell(village, number, joke, who):
    """You, telling one of them to one person. After that it's out of your hands."""
    book = _book(village)
    if book["now"]:
        raise ValueError("your last one is still going round")
    if _left(village, book) < 1:
        raise ValueError("that’s enough jokes for one day. People have started crossing the road")
    jokes, people = _offer(village, book)
    if type(number) is not int or number != book["number"] or type(joke) is not int or joke not in jokes or type(who) is not str or who not in people:
        raise ValueError("they’ve gone in, and they’ve taken the joke with them")
    p, today = village.people[who], village.minute // DAY
    now = dict(number=number, joke=joke, heard=[], again=0, forgot=[])
    funny = _hear(village, now, p, "")
    said = random.Random(f"told {village.seed} {number}").choice(LAUGHED if funny else POLITE).format(a=p.first)
    resident.noticed(village, p, 2 if funny else 1, "{me} told me a joke")
    village.jokes = dict(book, number=number + 1, day=today, told=A_DAY - _left(village, book) + 1, now=dict(now, said=said), seen=_noted(book["seen"], now["heard"], joke))
    if not funny:
        _finish(village)
    return dict(said=said, laughed=funny)


def _noted(seen, heard, joke):
    """Who's been seen to laugh at what, as far as it goes to show anything: their traits, the sort, and whether they did."""
    new = [[sorted(h["traits"]), JOKES[joke][0], h["laughed"]] for h in heard]
    return seen + [one for n, one in enumerate(new) if one not in seen and one not in new[:n]]


def overheard(village, a, b):
    """Called whenever two people have had a conversation."""
    if not (village.jokes or {}).get("now"):
        return
    now = village.jokes["now"]
    heard = {h["id"]: h for h in now["heard"]}
    for one, other in ((a, b), (b, a)):
        had = heard.get(one.id)
        if not had or not had["laughed"] or village.minute - had["at"] >= FRESH or had["at"] == village.minute or other.you or other.guest or other.visiting or other.home == "pub" or other.age(village.today()) < YOUNGEST:
            continue
        dice = random.Random(f"heard {village.seed} {village.minute} {one.id} {other.id}")
        if dice.random() >= TELLS * (TALKER if "chatty" in one.traits else 1) * (QUIET if "shy" in one.traits else 1):
            continue
        if other.id in heard:
            now["again"] += 1
        elif "dreamy" in one.traits and dice.random() < FORGETS:
            if one.id not in now["forgot"]:
                now["forgot"].append(one.id)
        else:
            if _hear(village, now, other, one.id):
                village.adjust(other, one, 1)
            village.jokes["seen"] = _noted(village.jokes["seen"], now["heard"][-1:], now["joke"])
        return


def watch(village):
    """Called every ten minutes, to see whether anybody's still telling it."""
    now = (village.jokes or {}).get("now")
    if now and not any(h["laughed"] and village.minute - h["at"] < FRESH for h in now["heard"]):
        _finish(village)


def _finish(village):
    book = _book(village)
    now, many = book["now"], len(book["now"]["heard"])
    last = now["heard"][-1]
    p, you = village.people.get(last["id"]), resident.you(village)
    if many >= STAR > book["best"]:
        village.tell(STARRED.format(many=many, you=you.name if you else "nobody that anybody will name, and"), "village", 3, [you] if you else [])
    elif many >= 8:
        village.tell(random.Random(f"joke news {village.seed} {now['number']}").choice(NEWS).format(name=JOKES[now["joke"]][1], many=many, last=last["first"]), "village", 2, [p] if p else [])
    village.jokes = dict(book, now=None, best=max(book["best"], many), past=[*book["past"], dict(now, day=village.minute // DAY)][-KEPT:])


def known(seen):
    """What can be worked out from who has laughed so far: for each sort, who does like it, and who doesn't."""
    found = {}
    for sort in SORTS:
        no = {t for traits, s, funny in seen if s == sort and not funny for t in traits}
        yes = {t for traits, s, funny in seen if s == sort and funny for t in traits if all(other in no for other in traits if other != t)}
        found[sort] = dict(yes=sorted(yes), no=sorted(no))
    return found


def tally(village):
    best = _book(village)["best"]
    return best, best >= STAR


def page(village):
    book, people = _book(village), village.people

    def shown(now):
        sort, name, asks, answer = JOKES[now["joke"]]
        return dict(number=now["number"], name=name, asks=asks, answer=answer, sort=sort, said=now["said"], again=now["again"], forgot=[people[i].first for i in now["forgot"] if i in people],
                    heard=[{k: h[k] for k in ("id", "first", "name", "source", "laughed", "traits")} for h in now["heard"]],
                    telling=sum(h["laughed"] and village.minute - h["at"] < FRESH for h in now["heard"]))
    left, best = _left(village, book), book["best"]
    offer = None
    if not book["now"] and left > 0:
        jokes, some = _offer(village, book)
        offer = dict(number=book["number"], jokes=[dict(key=j, sort=JOKES[j][0], asks=JOKES[j][2], answer=JOKES[j][3]) for j in jokes],
                     people=[dict(id=i, first=people[i].first, name=people[i].name, traits=list(people[i].traits)) for i in some])
    return dict(offer=offer, now=shown(book["now"]) if book["now"] else None, past=[shown(one) for one in reversed(book["past"])], left=left, best=best, star=best >= STAR, need=STAR, sorts=SORTS, known=known(book["seen"]) if book["seen"] else None)
