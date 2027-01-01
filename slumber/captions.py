"""The caption competition.

There's a cartoon in the window of the Gazette office every morning, and somebody's forgotten to write anything underneath it. You
can send in one caption a day. So can everybody else. The judge is a different neighbour each time, and there isn't any pleasing
all of them: what somebody finds funny depends on what they're like. They'll give you a hint, if you can call it that.

Nobody here can tell whether a joke's any good, and that goes for the judge as well. What they can tell is whether it's long or
short, and what's in it, and that's what it's marked on.
"""
import random
import re

from . import resident
from .council import KINDS

DAY = 1440
LONGEST, STAR, KEEP, RIVALS = 90, 3, 12, 4           # letters, wins for the star, how many are kept, and who you're up against
NIGHT = {"night", "dark", "moon", "sleep", "asleep", "bed", "bedtime", "dream", "dreamt", "dreaming", "tired", "midnight", "late", "stars", "pyjamas", "snore", "snoring", "evening", "tonight", "nightie", "owl", "owls"}
CLOCK = {"time", "morning", "early", "breakfast", "today", "tomorrow", "yesterday", "clock", "minute", "minutes", "hour", "hours", "late", "o’clock", "oclock", "day", "week", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "noon", "now", "lunch"}
MANNERS = {"please", "thank", "thanks", "sorry", "dear", "love", "lovely", "kind", "welcome", "pardon", "excuse", "help", "friend", "friends"}
NO = {"no", "not", "never", "nobody", "nothing", "none", "without"}
# For each trait: the hint, what they say if they've got what they like, and what they say if they haven't.
JUDGES = {
    "chatty": ("“I like one with plenty in it. You want something to get your teeth into.”", "{a} liked there being such a lot of it.", "{a} had only just got started on it, and it was over."),
    "nosy": ("“I always think that it’s funnier when you know who it’s about.”", "{a} was pleased to see a name, and has been round to ask about it.", "{a} wanted to know who it was meant to be."),
    "kind": ("“It doesn’t cost anything to be polite, does it?”", "{a} thought that it had very nice manners.", "{a} thought that it could have been a little bit nicer about it."),
    "grumpy": ("“I don’t want anything cheerful. I like it when somebody puts their foot down.”", "{a} liked there being something that somebody wouldn’t have.", "{a} said that it was much too agreeable."),
    "shy": ("“Oh. Not very much, please. Just a word or two.”", "{a} liked its not going on.", "{a} thought that it went on a bit, and had to go and stand outside."),
    "proud": ("“Mine always start with the most important person. I’m sure you can think who I mean.”", "{a} said that “I” is always a very good word to start with.", "{a} said that it didn’t start with anybody important."),
    "dreamy": ("“I like the ones that make you wonder.”", "{a} is still thinking about the answer.", "{a} said that it left nothing to wonder about."),
    "tidy": ("“Somebody should tell people about capital letters. And it’s got to have something at the end.”", "{a} couldn’t find anything wrong with it, and looked twice.", "{a} has sent it back, with a red pencil mark at each end of it."),
    "daring": ("“LOUDER!”", "{a} read it out, and it could be heard at the farm.", "{a} said that nobody was shouting."),
    "honest": ("“I don’t see why it can’t just say what’s in the picture.”", "{a} said that it was true, and that you can’t say fairer than that.", "{a} looked at the picture, and then at the caption, and couldn’t see what the one had to do with the other."),
    "early": ("“I haven’t got all day. I like to know what time it is.”", "{a} was glad that somebody was keeping an eye on the time.", "{a} said that there was no telling when it was meant to be."),
    "nightowl": ("“Nothing’s funny until it’s dark.”", "{a} laughed at it at two o’clock in the morning, and woke everybody up.", "{a} said that it might be all right for the daytime."),
}
# The pictures: (what's in it, the words that count as saying so, and what other people send in). {b} is somebody who lives here. Each needs a drawing in web/captions.js.
PICTURES = {
    "cow": ("There’s a cow at the bar, with its front feet up. The person behind it is holding a very small glass.", {"cow", "cows", "pub", "bar", "glass", "milk", "pint", "udder", "moo"},
            ["I only came in for the grass.", "We don’t serve milk.", "Is this seat taken?", "The usual, please, and a straw.", "Same time tomorrow, {b}?", "Moo!", "It said “free range” on the door, and so I ranged, and now everybody’s looking."]),
    "duck": ("There’s a duck at the bus stop, in a hat, with a suitcase. Somebody’s standing next to it, trying not to look.", {"duck", "bus", "hat", "suitcase", "case", "stop", "quack", "pond", "feathers"},
             ["I usually fly.", "Is this the one for the pond?", "It’s late again, dear.", "Don’t look now, {b}.", "No bread. Not today.", "That duck’s got my hat on!", "He told me that he was going south for the winter, but I never thought that he’d go by bus."]),
    "hedge": ("There are two legs sticking out of the top of a hedge. Somebody’s standing beside it with a cup of tea.", {"hedge", "legs", "tea", "feet", "shoes", "boots", "stuck", "leaves", "cup"},
              ["I’ve found the ball.", "Sugar?", "Is that you, {b}?", "I’m not stuck. I’m resting.", "He’ll be out by breakfast.", "Pull!", "Sorry to bother you, but when you’ve finished in there, could you do ours as well?"]),
    "marrow": ("Somebody’s pushing a pram, with an enormous marrow in it. The marrow’s wearing a bonnet.", {"marrow", "pram", "bonnet", "baby", "vegetable", "green", "wheels"},
               ["I think she’s got my nose.", "Hasn’t she grown?", "Don’t wake it up!", "It’s teething, dear.", "Takes after {b}.", "Up all night, and not a word of thanks.", "We were only going to have a small one, but then the weather turned, and we couldn’t stop it."]),
    "ladder": ("Somebody’s stuck up a tree, and looks cross. There’s a cat at the bottom, holding the ladder.", {"cat", "tree", "ladder", "up", "down", "branch", "stuck", "paw", "paws", "climb"},
               ["I’ve rung the fire brigade.", "Now you know.", "Jump!", "Come down, {b}, please.", "Is it nice up there?", "No hurry. I’ve got nine lives.", "You always said that they come down by themselves when they’re hungry, and so I’m going in for my tea."]),
    "sheep": ("There’s a sheep in an armchair, knitting. Somebody’s standing beside it in a vest, shivering.", {"sheep", "knitting", "wool", "jumper", "vest", "chair", "needles", "cold", "baa", "lamb"},
              ["I want it back.", "Fair’s fair.", "Is it cold in here?", "It’ll be done by Saturday.", "Arms up, {b}!", "Nobody ever says thank you.", "I did tell you in the spring that I’d be needing it again, and you said that you’d got plenty of jumpers."]),
    "bath": ("Somebody’s rowing across the pond in a bath. They’ve kept their coat on. There’s a frog on the taps.", {"bath", "pond", "frog", "row", "rowing", "oar", "oars", "water", "taps", "tap", "coat", "plug", "boat", "soap"},
             ["Has anybody seen the soap?", "I said no bubbles.", "Women and ducks first!", "I do this every morning.", "Mind the plug, {b}.", "It’s not a boat.", "Excuse me, is this the way to the bathroom?"]),
    "fish": ("There’s a fish on the river bank, with a fishing rod. It’s caught somebody by the collar of their coat.", {"fish", "rod", "river", "hook", "line", "caught", "catch", "coat", "bait", "fishing"},
             ["I throw the small ones back.", "You should have seen the other one!", "It’s {b} again.", "Not much on him.", "What do they eat?", "Sorry. No hard feelings.", "All night I’ve been sitting here, and it turns out that all you’ve got to use is a biscuit."]),
    "hen": ("There’s a hen driving the tractor, very fast. The farmer’s behind it, holding on with both hands.", {"hen", "tractor", "farmer", "chicken", "driving", "wheel", "fast", "egg", "eggs", "road", "cluck"},
            ["To get to the other side!", "I don’t stop for eggs.", "Is that a red light?", "Mirror, signal, {b}.", "No brakes. No regrets.", "Slow down, dear.", "I said that she could have a go in the morning, if it was quiet, and that was a week last Tuesday."]),
    "dog": ("There’s a dog on its back legs, walking along. It’s got a lead, and there’s somebody on the other end of it, on all fours.", {"dog", "lead", "walk", "walkies", "walking", "paws", "collar", "legs", "sit", "stay"},
            ["I’ve nearly got him trained.", "Heel!", "Who’s a good boy?", "He’s no trouble, really.", "Leave it, {b}.", "Home by bedtime.", "He’s not allowed on the sofa, whatever he may have told you, and he’s already had his breakfast."]),
}
PLACES = ["won", "came second", "came third", "came fourth", "came last"]


def _book(village):
    return dict(dict(log=[], wins=0), **(village.captions or {}))


def _tidy(text):
    if type(text) is not str or len(text) > LONGEST or not text.isprintable() or not re.search(r"[^\W\d_]", text):
        raise ValueError("it’s got to have a word in it, and not be too long to go under a picture")
    return " ".join(text.split())


def _likes(trait, text, picture, names):
    """Whether somebody with that trait likes it. This is all that a sense of humour is."""
    plain = text.lower().replace("'", "’")
    found = re.findall(r"[^\W\d_]+(?:’[^\W\d_]+)*", plain)
    bits = set(found) | {bit for word in found for bit in word.split("’")}
    if trait == "chatty":
        return len(found) >= 12
    if trait == "shy":
        return len(found) <= 4
    if trait == "nosy":
        return bool(bits & names)
    if trait == "grumpy":
        return bool(bits & NO) or any(word.endswith("n’t") for word in found)
    if trait == "proud":
        return found[0].split("’")[0] in ("i", "my", "mine", "me")
    if trait == "dreamy":
        return "?" in text
    if trait == "daring":
        return "!" in text or len(text) > 3 and text.isupper()
    if trait == "tidy":
        first = next(letter for letter in text if letter.isalnum())
        return (first.isupper() or first.isdigit()) and text.rstrip("’”\"')")[-1:] in (".", "!", "?")
    return bool(bits & dict(kind=MANNERS, early=CLOCK, nightowl=NIGHT, honest=PICTURES[picture][1])[trait])


def _today(village):
    """This morning's picture, who's in it, the judge, and what everybody else has sent in."""
    day = village.minute // DAY
    dice = random.Random(f"captions {village.seed} {day}")
    keys = list(PICTURES)
    random.Random(f"captions {village.seed} {day // len(keys)} order").shuffle(keys)
    able = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= 16]
    if len(able) < RIVALS + 3:
        return None
    judge = dice.choice([p for p in able if set(p.traits) != {"chatty", "shy"}])
    others = [p for p in able if p is not judge]
    dice.shuffle(others)
    picture = keys[day % len(keys)]
    lines = dice.sample(PICTURES[picture][2], RIVALS)
    return dict(day=day, picture=picture, judge=judge, who=others[RIVALS:RIVALS + 1][0], sent=[(p, line.format(b=others[RIVALS + 1].first)) for p, line in zip(others, lines)])


def _names(village):
    return {word.lower() for p in village.living() for name in (p.first, p.last) for word in re.split(r"[\s'’-]+", name) if len(word) > 1}


def _marks(village, now, text, whose):
    """Six for pleasing both halves of somebody, and up to two for luck. It's the same luck every time for the same words."""
    names = _names(village)
    return 3 * sum(_likes(t, text, now["picture"], names) for t in now["judge"].traits) + random.Random(f"luck {village.seed} {now['day']} {whose} {text}").random() * 2


def send(village, day, text):
    """One a day. It's judged at once, because the judge has nothing else on."""
    book, now = _book(village), _today(village)
    if not now or type(day) is not int or day != now["day"]:
        raise ValueError("that was yesterday’s. There’s a new one in the window")
    if book["log"] and book["log"][-1]["day"] == day:
        raise ValueError("you’ve sent one in today")
    text = _tidy(text)
    lines = [(p.id, line) for p, line in now["sent"]]
    if text.lower() in [line.lower() for _, line in lines]:
        raise ValueError("somebody’s already sent that in")
    judge, names = now["judge"], _names(village)
    marked = sorted([(_marks(village, now, line, who), who, line) for who, line in lines] + [(_marks(village, now, text, "you") + .5, "", text)], key=lambda one: -one[0])
    place = next(n for n, one in enumerate(marked) if not one[1])
    entry = dict(day=day, picture=now["picture"], judge=judge.id, by=judge.first, who=now["who"].id, text=text, place=place, liked=[[t, _likes(t, text, now["picture"], names)] for t in judge.traits],
                 order=[[who, village.people[who].first if who else "", line] for _, who, line in marked])
    book["log"] = [*book["log"], entry][-KEEP:]
    book["wins"] += not place
    village.captions = book
    if not place:
        resident.noticed(village, judge, 2, "{me} won the caption competition, and I was the judge")
        me = resident.you(village) if village.you else None
        if book["wins"] == STAR:
            village.tell(f"{me.name if me else 'Somebody'} has won the caption competition three times. The Gazette has run out of pencils to give away.", "village", 3, [me] if me else [])


def in_the_paper(village, since):
    """The one that's printed in the Gazette, if you've sent any in this week: whichever you did best in."""
    log = [e for e in _book(village)["log"] if e["day"] * DAY >= since]
    if not log:
        return None
    best = min(log, key=lambda e: (e["place"], -e["day"]))
    _, first, line = best["order"][0]
    me = resident.you(village).name if village.you and resident.you(village) else "a reader"
    says = [f"Sent in by {first or me}. The judge was {best['by']}."] + ([f"{best['by']} would also like to mention {me}, who sent in “{best['text']}”"] if first else [])
    return dict(picture=best["picture"], who=best["who"], does=PICTURES[best["picture"]][0], text=line, says=says)


def tally(village):
    wins = _book(village)["wins"]
    return wins, wins >= STAR


def _shown(entry):
    return dict(day=entry["day"], picture=entry["picture"], does=PICTURES[entry["picture"]][0], who=entry["who"], judge=dict(id=entry["judge"], first=entry["by"]), text=entry["text"], place=entry["place"], came=PLACES[entry["place"]],
                said=[JUDGES[t][1 if liked else 2].format(a=entry["by"]) for t, liked in entry["liked"]], order=[dict(id=who, first=first, text=line) for who, first, line in entry["order"]])


def page(village):
    book, now = _book(village), _today(village)
    log = book["log"]
    done = bool(now and log and log[-1]["day"] == now["day"])
    shown = None
    if now:
        judge = now["judge"]
        shown = dict(day=now["day"], picture=now["picture"], does=PICTURES[now["picture"]][0], who=now["who"].id, judge=dict(id=judge.id, name=judge.name, first=judge.first, traits=[KINDS[t] for t in judge.traits], says=[JUDGES[t][0] for t in judge.traits]))
    wins, star = tally(village)
    return dict(now=shown, today=_shown(log[-1]) if done else None, log=[_shown(e) for e in log[:-1 if done else None][::-1]], wins=wins, star=star, need=STAR, longest=LONGEST, rivals=RIVALS)
