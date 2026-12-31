"""A crossed line.

You pick the telephone up, and somebody's already on it. You know the voice, but you can only hear one end. Whoever's on
the other end is one of six people, and everything that's said to them is true: what they do all day, what they like, who
they live with, and what they're like. So it's a matter of listening, and of knowing people.

What gets said is made up before you pick it up, and each new thing rules out at least one more of the six, until there's
only one of them that it could be. It uses dice of its own. What they rang up about is out of their own lives.
"""

import random

from . import council, words
from .people import JOBS
from .shoes import _could

FOLK = 6                       # people that it might be
CHANCES = 2                    # wrong ones, out loud, before they put it down
STAR = 5                       # calls worked out without making a noise
OLD, YOUNG = 65, 30
GOES = 60                      # ways of doing it that are looked at, to find a good one

# Everything here is (what you hear, what they said back). You aren't told the second until it's over.
HELLO = [("Hello? It’s only me.", "I thought it might be. You’re the only one who lets it ring that long."),
         ("There you are. I nearly gave up.", "I was up a stepladder. Don’t ask."),
         ("It’s me. No. Me.", "Oh, it’s you. You sound different. Are you standing up?"),
         ("Hello. Are you busy?", "Yes, but I’m not enjoying it.")]
LATE = [("I know what time it is.", "Then you know more than I do. Is something on fire?")]
CHAT = [("Yes. Yes. No. The other one.", "The one with the handle? Or the one that had a handle?"),
        ("What’s that noise?", "I’m eating a biscuit. I’m trying to do it quietly."),
        ("Well, I wouldn’t have said yellow.", "It said “primrose” on the tin."),
        ("It didn’t. In front of the vicar?", "All over the vicar."),
        ("How many ducks?", "I stopped counting. They hadn’t."),
        ("You’re not still wearing it?", "It’s very warm. And it won’t come off."),
        ("Did you try turning it upside down?", "That’s how it got on the ceiling."),
        ("Say that again. I had the wrong ear.", "It wasn’t worth saying the first time."),
        ("No, you’re thinking of my cousin.", "Then who did I send the ham to?"),
        ("Not the good tablecloth.", "It’s not the good one any more."),
        ("I can hear breathing. Is that you?", "I stopped, to listen. It isn’t me."),
        ("And it just walked in?", "It wiped its feet, which is more than some do.")]
JOB = {
    "vicar": ("You’d better not put that in on Sunday.", "It’s in already. I’ve found a verse that nearly goes with it."),
    "landlord": ("When you ring that bell, nobody takes any notice.", "I might get a bigger bell."),
    "shopkeeper": ("You’ve still got my name in the window, about the wheelbarrow.", "It’s 20p a week. You owe me £4.60."),
    "baker": ("I don’t know how you get up at that hour. I had two of them this morning, still warm.", "Somebody has to. The dough won’t wait."),
    "farmer": ("One of yours was in the road again. It wouldn’t move until I’d said sorry.", "That’ll be Doris. She’s got standards."),
    "teacher": ("I expect you’ve got the whole lot of them on Monday, and assembly.", "I’ve got them all in rows. It’s keeping them there."),
    "doctor": ("I won’t ask you about my knee. I’ll make an appointment. It’s the left one.", "Put a bag of peas on it. And then don’t eat the peas."),
    "postie": ("You’re the only person who’s been to every door this morning.", "And been bitten at two of them."),
    "constable": ("I’m not reporting it. I’m only telling you that it’s gone.", "I’d have to write it down. I’ve lent somebody the pencil."),
    "barstaff": ("You’ll have been on your feet until closing time, with all those glasses.", "I dropped one, and they all cheered. They always cheer."),
    "teacher2": ("Have you got much marking?", "Thirty drawings of the Romans. One of them’s got a bicycle."),
    "gardener": ("You’ve done those edges lovely, outside everybody’s but mine.", "I ran out of string at yours."),
    "farmhand": ("I could smell which field you’d been in.", "I’ve had two baths. The cat’s moved out."),
    "nurse": ("You had cold hands, but you were very quick with the needle.", "You said a word that I had to look up."),
    "caretaker": ("Somebody’s got to put all those chairs away, and I suppose that it’s you.", "A hundred and twelve. I say goodnight to them."),
    "baker2": ("I could see you through the shop window, doing the icing.", "That was meant to be a swan."),
    "novelist": ("Have you got to the end of chapter three yet?", "I’ve gone back to chapter one. There’s a horse in it now."),
    "computers": ("Mine’s gone blue again. I’ve tried shouting.", "Have you tried turning it off? No, that’s the toaster. Turn that back on."),
    "potter": ("The handle came off. The rest of it’s a lovely mug.", "It’s a bowl now. I charge more for those."),
    "shop2": ("You gave me too much change, when I bought the string.", "Don’t tell anybody. I did it to three of you."),
    "": ("It’s all right for you. You haven’t got to get up for work.", "I still get up. I just don’t know what for."),
}
HOBBY = {
    "vegetables": ("How are the leeks?", "They’re not speaking to me. I’m still speaking to them."),
    "fishing": ("Did you catch anything?", "A glove. It put up a good fight."),
    "birdwatching": ("I won’t shout. You’ve probably got the binoculars up.", "It’s a chaffinch. No. It’s a leaf. It’s a very good leaf."),
    "bell-ringing": ("I heard you all, on Sunday. One of you was late.", "That was me. I’d got the rope round my foot."),
    "darts": ("Have you still got that hole in the wall, next to double top?", "Which one? There’s a lot of wall next to double top."),
    "painting": ("Is that paint ever going to come out of your sleeve?", "It’s the pond. It got away from me."),
    "knitting": ("How long is it now?", "It goes round the room. I’m afraid to cast off."),
    "baking": ("Has it risen?", "One side has. I’ve put it under the short leg of the table."),
    "model trains": ("Is the 4.15 running on time?", "There’s a cat on the line at Reading."),
    "metal detecting": ("You could take it up the top field, and see if it beeps.", "It beeped all afternoon. It was my own boots."),
    "poetry": ("What about “muck bead”?", "That doesn’t rhyme with “duckweed”. Nothing does. I’ve looked."),
    "cribbage": ("Fifteen two, fifteen four, and I still say that you moved that peg.", "And one for his nob. The peg slipped."),
}
TRAIT = {
    "chatty": ("Yes. Yes. Mm. Can I say something? No? Go on, then.", "…and that’s only what happened before lunch."),
    "nosy": ("How do you know what was in my dustbin?", "The lid was off. I only had to lift it."),
    "kind": ("You don’t have to do that. No, really. Well, if you’re sure.", "I’ve got a ladder, and I’ve got a flask. I’ll be round at ten."),
    "grumpy": ("Well, I liked it. No, I like those as well. What’s wrong with bicycles?", "How long have you got?"),
    "shy": ("I know you hate the telephone. You can just knock on it, once for yes.", "(One knock.)"),
    "proud": ("Yes, you did tell me about the cup.", "I’ll hold it next to the telephone. Can you hear it shining?"),
    "dreamy": ("Are you still there? What sort of cloud?", "A sort of teapot. It’s pouring."),
    "tidy": ("You ironed what?", "Both sides. And then the bag that the pegs go in."),
    "daring": ("You’re not to go up there again. Not even for a bet.", "It was a very small bet."),
    "honest": ("You could have just said that it was nice.", "It isn’t nice. It’s orange."),
    "early": ("I know that you’ll have been up since five. You needn’t say it like that.", "Quarter to. I’ve done the step."),
    "nightowl": ("Was that your light on, at two in the morning?", "I was having my lunch."),
}
OTHER = {
    "alone": ("Is it quiet, with nobody else in the house?", "It is now. I’ve turned the wireless off to listen to you."),
    "children": ("I can hear somebody small. Shouldn’t they be doing something?", "They are doing something. That’s what worries me."),
    "dog": ("Who’s that barking?", "That’s the dog. It wants to know who you are. I’ve said."),
    "old": ("You’ll remember it. It was the year before they got rid of the old money.", "I’ve still got some of the old money. The shop won’t take it."),
    "young": ("No, you won’t remember it. You weren’t born.", "Is this going to be about the snow again?"),
}
HAT = {
    "a flat cap": ("I saw you go by. Well, I saw the flat cap go by.", "It’s my good one. It’s for the telephone."),
    "a bobble hat": ("I could see the bobble going along the top of the hedge.", "I was trying not to be noticed."),
    "a straw hat": ("Did that goat give you your straw hat back?", "Most of it."),
    "no hat at all": ("You’ll catch your death, going about with nothing on your head.", "I had a hat. It was the wind’s idea."),
}
COAT = ("I couldn’t miss you this morning, in that {coat} coat.", "It was in the sale. So was the vicar, nearly.")
# What they really rang up about, if there isn't anything better.
WHY = [("Nothing, really. I only wanted to hear somebody.", "I know. I only answer it for that."),
       ("Oh, I’ve forgotten what I rang for. It’ll come to me when I’ve put this down.", "Ring me back. I’ll be here."),
       ("I only rang to see if it was working.", "It is. It’s been very nice, seeing if it’s working.")]
BYE = ("You go first. No, you go.", "I’ll do it. I’m doing it now. Are you still there?")


def _book(village):
    return dict(dict(now=None, calls=0, right=0, clean=0, best=0), **(village.crossed or {}))


def _folk(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if _could(village, p)]


def _small(village, p):
    return 3 <= p.age(village.today()) < 14


def _dog(p, at_home):
    """It's everybody's dog, if it lives there."""
    return next((q.dog for q in [p, *at_home] if q.dog), "")


def _facts(village, p):
    """Everything about somebody that might come up, as a set of names for it."""
    at_home = [q for q in village.living() if q.home == p.home and q is not p]
    age, out = p.age(village.today()), {f"job {p.job}", f"hobby {p.hobby}", f"hat {p.hat}", f"coat {p.coat}"}
    out |= {f"trait {t}" for t in p.traits}
    for what, so in (("alone", not at_home), ("children", any(_small(village, q) for q in at_home)), ("dog", bool(_dog(p, at_home))), ("old", age >= OLD), ("young", age < YOUNG)):
        if so:
            out.add(what)
    return out


def _line(fact):
    """What gets said about it, and what they say back. None, if it isn't the sort of thing that anybody says."""
    sort, _, what = fact.partition(" ")
    if sort == "coat":
        return tuple(text.format(coat=what) for text in COAT)
    if sort in ("job", "hobby", "hat", "trait"):
        return {"job": JOB, "hobby": HOBBY, "hat": HAT, "trait": TRAIT}[sort].get(what)
    return OTHER.get(sort)


def _clues(facts, them, rest, dice):
    """Things to say about them, in order. Each one leaves fewer people that it could be, and the last leaves only them."""
    left, use, out = list(rest), sorted(f for f in facts[them] if _line(f)), []
    dice.shuffle(use)
    while left:
        cuts = [(sum(f not in facts[i] for i in left), n, f) for n, f in enumerate(use) if f not in out]
        cuts = [cut for cut in cuts if cut[0]]
        if not cuts:
            return None                              # somebody's exactly like them
        out.append(min(cuts)[2])
        left = [i for i in left if out[-1] in facts[i]]
    return out


def _plan(village, dice, last):
    """Who rings whom, who else it might have been, and what gets said. It has a few goes at it, and keeps the best."""
    folk = _folk(village)
    facts, best = {p.id: _facts(village, p) for p in folk}, None
    for _ in range(GOES):
        caller = dice.choice(folk)
        near = [p for p in folk if p.home != caller.home and not _feud(village, p, caller)]
        if len(near) < FOLK or caller.id in last:
            continue
        # They're more likely to ring somebody that they like.
        near.sort(key=lambda p: (-caller.relations.get(p.id, 0) - dice.random() * 60, p.id))
        them = near[dice.randrange(min(5, len(near)))]
        if them.id in last:
            continue
        # The rest are whoever's most like them, more or less, or it would be over in one go.
        rest = sorted((p for p in near if p is not them), key=lambda p: (-len(facts[p.id] & facts[them.id]) - dice.random() * 1.5, p.id))[:FOLK - 1]
        clues = _clues(facts, them.id, [p.id for p in rest], dice)
        if clues and (best is None or abs(len(clues) - 4) < abs(len(best[3]) - 4)):
            best = caller, them, rest, clues
        if best and len(best[3]) == 4:
            break
    if best is None:
        raise ValueError("there’s only the dialling tone. Try again tomorrow")
    return best


def _feud(village, a, b):
    bond = village.bonds.get("|".join(sorted((a.id, b.id))))
    return bool(bond and bond["kind"] == "feud")


def _about(village, caller, them, dice):
    """What the caller really wanted to talk about."""
    could = []
    for other in _folk(village):
        if other is not caller and other is not them and _feud(village, caller, other):
            cause = village.bonds["|".join(sorted((caller.id, other.id)))]["cause"]
            could.append([(f"It’s {other.first}. We’re still not speaking. All over {cause}.", "Somebody has to go first. It doesn’t have to be a speech."), ("I might just nod.", "Nod, then. It’s a start.")])
    for _, who, amount, what in reversed(caller.memories[-12:]):
        other = village.people.get(who)
        # Only the ones that sound right when it's them that's saying it.
        if other is None or other is them or not what.startswith(f"the time {other.first} ") or caller.first in what or other.first in what[9 + len(other.first):] or len(what) > 90:
            continue
        if amount >= 8:
            could.append([(f"I keep thinking about {what}.", f"You ought to tell {other.first}. People like to know."), ("I wouldn’t know how to put it.", "Like that. You just put it.")])
        elif amount <= -8:
            could.append([(f"I still haven’t forgotten {what}.", f"No. I don’t suppose that {other.first} has, either."), ("I hadn’t thought of that.", "Well, there you are.")])
    if caller.mood < 40 and not [q for q in village.living() if q.home == caller.home and q is not caller]:
        could.append([("It’s only that it’s a bit quiet here, in the evenings.", "Come round, then. Bring a chair. We’ve only got the one."), ("I might, at that.", "You will. I’m putting the kettle on now.")])
    return [list(pair) for pair in (dice.choice(could[:4]) if could else [dice.choice(WHY)])]


def _now(village, book):
    """The call that's going on. They won't still be talking tomorrow."""
    now = book["now"]
    if now and now["day"] == village.minute // 1440 and all(_could(village, village.people.get(i)) for i in [now["caller"], *now["folk"]]):
        return now
    return None


def listen(village):
    """Pick it up."""
    book = _book(village)
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("they’re still talking")
    dice, had = random.Random(f"crossed {village.seed} {book['calls']}"), book["now"]
    caller, them, rest, clues = _plan(village, dice, {had["caller"], had["them"]} if had else set())
    folk, chat, hour = [them, *rest], dice.sample(CHAT, len(clues)), village.minute % 1440 // 60
    dice.shuffle(folk)
    said = [[dice.choice(HELLO if 7 <= hour < 22 else LATE), _line(clues[0])]]
    said += [[chat[n], _line(clue)] for n, clue in enumerate(clues[1:])]
    village.crossed = dict(book, calls=book["calls"] + 1, now=dict(
        day=village.minute // 1440, call=book["calls"], caller=caller.id, them=them.id, folk=[p.id for p in folk], said=[[list(pair) for pair in part] for part in said],
        about=_about(village, caller, them, dice), heard=1, wrong=[], over=False, well=False,
        cards=[_card(village, p) for p in folk]))


def _card(village, p):
    """What everybody knows about somebody. It's written down at the start, so that a birthday can't spoil it."""
    at_home = [q for q in village.living() if q.home == p.home and q is not p]
    small, others = sum(_small(village, q) for q in at_home), [q.first for q in at_home if not _small(village, q)]
    if small:
        others.append("a child" if small == 1 else f"{words.NUMBERS[small] if small < len(words.NUMBERS) else small} children")
    being = [council.KINDS[t] for t in p.traits]
    return dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), job=JOBS[p.job][0].replace("'", "’") if p.job else p.title(village.today()), hobby=p.hobby, being=" and ".join(being),
                home=f"with {', '.join(others[:-1])}{' and ' if others[:-1] else ''}{others[-1]}" if others else "alone", dog=_dog(p, at_home), hat=p.hat, coat=p.coat)


def _going(village, call):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(call) is not int or call != now["call"]:
        raise ValueError("they’ve gone")
    return book, now


def more(village, call, heard):
    """Keep listening."""
    book, now = _going(village, call)
    if type(heard) is not int or heard != now["heard"] or heard >= len(now["said"]):
        raise ValueError("they’ve said everything that they’re going to")
    village.crossed = dict(book, now=dict(now, heard=heard + 1))


def guess(village, call, who):
    """Say whose voice it is that you can't hear. If you're wrong, then you've said it out loud."""
    book, now = _going(village, call)
    if type(who) is not str or who not in now["folk"] or who in now["wrong"]:
        raise ValueError("it can’t be them")
    if who != now["them"]:
        now = dict(now, wrong=[*now["wrong"], who])
        village.crossed = dict(book, now=dict(now, over=len(now["wrong"]) >= CHANCES))
        return
    clean = not now["wrong"]
    village.adjust(village.people[now["caller"]], village.people[who], 3)        # it does people good to ring each other up
    best = min(book["best"] or 99, now["heard"]) if clean else book["best"]
    village.crossed = dict(book, right=book["right"] + 1, clean=book["clean"] + clean, best=best, now=dict(now, over=True, well=True))


def stop(village):
    """Put it down again, very quietly."""
    village.crossed = dict(_book(village), now=None)


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        caller = village.people[now["caller"]]
        shown = dict(call=now["call"], caller=dict(id=caller.id, name=caller.name, first=caller.first), folk=now["cards"], heard=now["heard"], parts=len(now["said"]), wrong=now["wrong"], over=now["over"], well=now["well"],
                     said=[pair[0] for part in now["said"][:now["heard"]] for pair in part], them=now["them"] if now["well"] else "",
                     whole=[pair for part in now["said"] for pair in part] + now["about"] + [list(BYE)] if now["well"] else [])
    right, star = tally(village)
    return dict(now=shown, right=right, clean=book["clean"], star=star, need=STAR, best=book["best"], chances=CHANCES)


def tally(village):
    """How many you've worked out, and whether there's a star for it."""
    book = _book(village)
    return book["right"], book["clean"] >= STAR
