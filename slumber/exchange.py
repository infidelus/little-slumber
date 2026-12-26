"""The telephone exchange: twelve holes, six callers, and a great many wires.

Nobody asks for a number. They ask for “my husband”, or “whoever it was that fell off a bicycle”, and it is up
to you to know who they mean. Everything that they say is true, and could be looked up in the village. Each
caller has a second go if you get it wrong, and the wrong number is a real one: two people who would never have
rung each other up have a conversation, and that can go either way.

There is a new list of callers every morning. It uses dice of its own, so that nothing else depends on it.
"""

import random
import re

from . import mystery
from .people import JOBS

DAY = 1440
MORNING = 7 * 60
HOLES = 12
CALLS = 6
MOST = CALLS * 2               # two for getting it right, and one for getting it right in the end

HELLO = {
    "chatty": ["Is that you? You sound just like you. I won’t keep you.", "I’m only on for a minute. I said that to the last one, and we were there until Friday."], "nosy": ["Who was that on the line just now? Never mind, I heard.", "You’ve had five other calls this morning. I counted them from the window."],
    "kind": ["Hello, dear. Are they giving you any lunch?", "I hope that I’m not a bother. I’ve left a cake on your step."], "grumpy": ["At last.", "I didn’t want one of these put in. I want that written down."],
    "shy": ["Sorry. Hello. Sorry.", "Oh. I was hoping that nobody would answer."], "proud": ["You will know my voice, of course.", "I have never had a wrong number, and I don’t intend to begin."],
    "dreamy": ["Hello? Did I ring you, or did you ring me?", "What a lovely noise it makes. Oh, are you a person?"], "tidy": ["Good day. I shall be brief, and I have written it down.", "Your bell rings a little flat. I thought that you would want to know."],
    "daring": ["Put me through, and don’t spare the wires.", "I’m ringing from the roof. Never mind why."], "honest": ["You were a long time answering.", "You’re not very good at this yet, are you?"],
    "early": ["I’ve been up since five, waiting for you to open.", "Good afternoon. Well, it is for me."], "nightowl": ["Is this a bad time? It is for me.", "Don’t shout. I’ve only just got up."],
}
ASKING = {
    "partner": ["I want my {word}, please.", "Can you find my {word}? I had one this morning."],
    "parent": ["Get me my {word}, would you? I’ve only got good news.", "I’d like my {word}. It’s about something that I said I’d do."],
    "child": ["I want a word with my {word}. Say that it’s nothing serious, in a serious voice.", "Put me through to my {word}, and if there’s no answer, keep ringing."],
    "sibling": ["My {word}, please. Tell them it’s the clever one.", "I want my {word}. We’re not close, we just live near."],
    "job": ["I want the {word}. I never think of them as having a name.", "The {word}, please, and I don’t want to be told to come in."],
    "dog": ["Put me through to whoever belongs to {word}. It’s about {word}. It always is.", "Who has that dog, {word}? I want the person, not the dog. On second thoughts, whichever answers."],
    "hobby": ["I want the one who never stops talking about {word}.", "Who is it that’s so keen on {word}? I’ve found something of theirs, I think."],
    "feud": ["I want the person that I’m not speaking to. I’ve thought of something else not to say.", "You know who I’m not speaking to? Everybody does. Put me through."],
    "friend": ["My best friend, please. You ought to know who that is by now.", "Put me through to my friend. There’s only the one on your board, so take care of it."],
    "coat": ["It’s somebody with a {coat} coat, and {hat}. I’ve only ever seen them from the back.", "I don’t know the name. A {coat} coat, and {hat}. We’ve been nodding for years."],
    "oldest": ["I want the oldest person that you’ve got.", "Who’s the oldest on your board? I want to settle something about 1950."],
    "story": ["I want whoever it was that {word}. I’d like to hear it from them.", "Who was it that {word}? Yes. Them, please."],
}
AGAIN = ["That wasn’t them. It begins with {hint}, if that’s any help.", "Wrong one, but thank you, that was an education. It begins with {hint}.", "No. We did have a nice chat, though. It begins with {hint}."]
GIVEN_UP = ["{a} is going to walk round there instead, and will probably be quicker.", "{a} has decided to write a letter.", "{a} has opened the window and shouted, which has worked."]

# What they say. The caller goes first, and then they take it in turns.
FAMILY = [
    ["It’s me.", "Who’s me?", "How many people ring you up and say that it’s me?", "Four. What have you broken?"],
    ["Are you busy?", "Yes.", "Good. Could you look in the oven?", "What am I looking for?", "Flames."],
    ["Did you take the bin out?", "I took it as far as the gate.", "And then?", "And then I met somebody."],
    ["I’m only ringing to see if it works.", "We’ve had it since 1962.", "And does it?", "Not when you’re on it."],
    ["What do you want for your tea?", "What is there?", "An egg.", "Then I’ll have a think, and ring you back."],
]
FRIENDS = [
    ["I won’t keep you.", "You always say that.", "And have I ever?", "It’s gone dark twice."],
    ["Did you hear that {news}?", "I was there.", "What was it like?", "Shorter than you’d think."],
    ["They’re saying that {news}.", "No!", "That’s what I said.", "I only said it to be polite. I’ve known since breakfast."],
    ["Can you talk?", "Not really.", "Then just say yes or no. Is it about that {news}?", "Yes. No. Marmalade."],
    ["I’ve got nothing to tell you.", "Nor me.", "Shall we say an hour?", "I’ll get a chair."],
]
# What it is about goes with how they asked.
BUSINESS = {
    "dog": [["It’s about {word}.", "What’s happened now?", "Nothing. {word} is here, and we’re having a lovely time. I only wanted to know about pudding.", "One helping."],
            ["Is {word} there?", "Do you want me to put {word} on?", "If it’s no trouble.", "(There is some breathing, and then a sneeze.)"],
            ["{word} has got my shoe.", "Which one?", "The left one.", "Then we’ve got the pair. I’ll bring them round."]],
    "hobby": [["You know about {word}, don’t you?", "A little. How long have you got?", "About a minute.", "Then I’ll start with the early years."],
              ["I’ve been thinking of taking up {word}.", "Oh, you mustn’t. It’s taken over my life.", "I’ve seen your life. I thought that it might be an improvement.", "I’ll put you down for Tuesday."],
              ["Is there any money in {word}?", "There was. I put it in, and I’ve not seen it since.", "I’ll stick to cards.", "Very wise."]],
    "job": [["Is that the {word}?", "I’m having my tea.", "Is that the {word}, having some tea?", "That’s the one."],
            ["Are you open?", "I’m a person.", "But are you open?", "Until about half past five."],
            ["You’re the {word}, so you’ll know. Is it meant to make that noise?", "What noise?", "It’s stopped now. You must be very good."]],
    "coat": [["You don’t know me.", "Yes, I do. We’ve been nodding for eleven years.", "Is it eleven? I thought that we might try waving.", "Let’s not rush it."],
             ["Is that somebody in a coat?", "I’m indoors.", "Then it’s hopeless. I’d never know you.", "I could go and put it on."],
             ["Was that you, in the lane?", "It might have been.", "I just wanted to say that I liked the hat.", "Oh! Which way was I facing?"]],
    "oldest": [["You were here in 1950, weren’t you?", "I was here this morning, as well.", "Was there a tree on the green, or wasn’t there?", "There was, until people began to argue about it."],
               ["What’s your secret?", "If I told you, it wouldn’t be one.", "No, I mean, how have you lasted so long?", "By not answering the telephone."],
               ["Do you remember the old days?", "Which ones? I’ve had a lot of them.", "The good ones.", "Oh. No, I think that I was out."]],
    "story": [["Is it true that you {word}?", "Who’s been talking?", "Nobody. I saw it.", "Then I don’t know why you’re asking me."],
              ["I heard that you {word}.", "I did, and I’d do it again.", "Would you? When? I’d like to bring a chair.", "I’ll let you know."],
              ["About the day that you {word}.", "I’m saying nothing.", "Not even if I’ve got biscuits?", "What kind of biscuits?"]],
}
FEUD = [
    ["I’m not speaking to you.", "I’m not listening.", "Good. It was about {cause}.", "I know what it was about. How’s your knee?", "Better, thank you. Not that I’m telling you."],
    ["Don’t say anything.", "I wasn’t going to.", "You just did.", "So did you. It’s quite nice, isn’t it?"],
    ["I’ve rung up to say nothing at all.", "It’s costing you fourpence.", "It’s worth it.", "You could have said it over the hedge for nothing."],
]
LOOT = [
    ["It’s me. Don’t say my name.", "Why not?", "You never know who’s listening. It’s still in the shed.", "What is?", "Nothing. There isn’t a shed."],
    ["If anybody asks, I was at your house on the night in question.", "What question?", "They haven’t asked it yet. It’s all under a blanket.", "I think that I’d rather not have answered this."],
]
WRONG = {
    "well": [["Is that you?", "Yes.", "It doesn’t sound like you.", "Who did you want?", "Do you know, I’ve forgotten. How are you?"], ["You’re not who I wanted.", "Nobody ever says that to my face.", "Well, you’re here now. What did you have for lunch?", "Now you’re asking."],
             ["Hello, it’s only me.", "So it is. Who’s that?", "I think that I’ve got the wrong number.", "You sound as though you’ve got the right one. Go on.", "Well, it all began on Monday."],
             ["Can I speak to somebody else?", "There’s only me.", "You’ll do. Can you keep a secret?", "No.", "That’s all right. It isn’t a very good one."]],
    "badly": [["Oh. It’s you.", "You rang me.", "I did not. I was rung.", "Well, I’m putting it down now.", "I’m putting it down first."], ["Who’s that?", "Who’s THAT?", "I asked first.", "I pay for this telephone, and I’ll ask when I like."],
               ["I know that voice.", "I wish that I didn’t know yours.", "Is that because of what I said?", "It is now."],
               ["There’s been a mistake.", "There has. It was picking this up.", "I’ve never been so insulted.", "Hold on, then. I’ll fetch my list."]],
}
SAID = {
    "feud": ["It is very hard to go on not speaking to somebody who has answered. They were on for forty minutes."],
    "well": ["{a} and {b} talked for half an hour before either of them wondered why.", "{a} and {b} are going to do it again on Thursday, on purpose.", "{a} and {b} got on so well that neither of them liked to mention it."],
    "badly": ["{a} and {b} each think that the other one rang up on purpose.", "{a} and {b} both put it down at the same time, and both think that they won.", "{a} and {b} have had words, and there were only about nine of them."],
    "right": ["{a} got through, and you got a “thank you”, which hardly ever happens.", "{a} got through at once, and was so surprised as to forget what it was about.", "{a} got through. The pair of them are still at it."],
}
CAUGHT = ["There’s somebody on this line. I can hear them not breathing.", "Did you hear a click?", "Is that you eating a biscuit? Then who is it?"]


def _dice(village, *what):
    return random.Random(" ".join(str(one) for one in ("exchange", village.seed, *what)))


def _said_of(village, person):
    """Something that they did lately, as it would come after “whoever it was that”."""
    for line in village.chronicle[::-1]:
        if village.minute - line["t"] > 6 * DAY:
            break
        if line["kind"] == "incident" and line["who"] == [person.id] and line["text"].startswith(person.name + " "):
            did = re.split(r"(?<=[.])\s", line["text"][len(person.name) + 1:])[0].rstrip(".")
            if not re.search(rf"\b({re.escape(person.first)}|has|have|is|says)\b|[“”]", did):
                return did
    return ""


def _relation(village, a, b):
    """What b is to a: (the kind of clue, the word for it)."""
    if a.partner == b.id:
        return "partner", "wife" if b.she else "husband"
    if b.id in a.parents:
        return "parent", "mother" if b.she else "father"
    if a.id in b.parents:
        return "child", "daughter" if b.she else "son"
    if set(a.parents) & set(b.parents):
        return "sibling", "sister" if b.she else "brother"
    return "", ""


def _bond(village, a, b):
    return village.bonds.get("|".join(sorted((a.id, b.id)))) or dict(kind="")


def _ways(village, a, board):
    """Every way in which this caller could ask for somebody, and mean only one person on the board."""
    today, others, found = village.today(), [p for p in board if p is not a], []

    def only(kind, worth):
        """If a word fits one of them, and nobody else, then it will do."""
        fits = {}
        for p in others:
            word = worth(p)
            if word:
                fits.setdefault(word, []).append(p)
        found.extend((kind, word, people[0]) for word, people in fits.items() if len(people) == 1)

    for kind in ("partner", "parent", "child", "sibling"):
        only(kind, lambda p: _relation(village, a, p)[1] if _relation(village, a, p)[0] == kind else "")
    only("job", lambda p: JOBS[p.job][0] if p.job else "")
    only("dog", lambda p: p.dog)
    only("hobby", lambda p: p.hobby)
    only("feud", lambda p: "feud" if _bond(village, a, p)["kind"] == "feud" else "")
    only("friend", lambda p: "friends" if _bond(village, a, p)["kind"] == "friends" else "")
    only("coat", lambda p: f"{p.coat}|{p.hat}")
    only("story", lambda p: _said_of(village, p))
    eldest = max(others, key=lambda p: (p.age(today), p.id))
    if sum(p.age(today) == eldest.age(today) for p in others) == 1 and a.age(today) < eldest.age(today):
        found.append(("oldest", "", eldest))
    # Nobody has to describe the coat of somebody they live with, or of their best friend.
    return [(kind, word, p) for kind, word, p in found if kind not in BUSINESS or not village.related(a, p) and not _bond(village, a, p)["kind"]]


def _hint(person, board):
    """How it begins, which is as much as anybody can remember."""
    same = [p for p in board if (p.first[0], p.last[0]) == (person.first[0], person.last[0])]
    return f"{person.first[0]}, and then {person.last[0]}" if len(same) == 1 else f"“{person.first}”"


def _talk(village, a, b, kind, word, news, used, dice):
    """What the two of them say to each other, and nobody else is supposed to hear."""
    case, bond = mystery.open_case(village), _bond(village, a, b)
    if case and case["culprit"] == a.id:
        kinds = LOOT
    elif bond["kind"] == "feud":
        kinds = FEUD if bond.get("cause") else FEUD[1:]
    else:
        kinds = FAMILY if _relation(village, a, b)[0] else BUSINESS.get(kind, FRIENDS)
    kinds = [one for one in kinds if news or "{news}" not in " ".join(one)]
    lines = dice.choice([one for one in kinds if one not in used] or kinds)
    used.append(lines)
    lines = [line.format(news=news, cause=bond.get("cause", ""), word=word) for line in lines]
    return [line[0].upper() + line[1:] for line in lines]


def _news(village, a, b, dice):
    """Somebody else's business, for them to talk about."""
    found = []
    for p in village.living():
        did = _said_of(village, p) if p not in (a, b) and not p.you else ""
        if did:
            found.append(f"{p.name} {did}")
    return dice.choice(found) if found else ""


def watch(village):
    """The board is plugged in at seven every morning."""
    day, old = (village.minute - MORNING) // DAY, village.exchange
    if old and old["day"] == day:
        return
    dice = _dice(village, day)
    able = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    keep = {k: (old or {}).get(k, 0) for k in ("best", "shifts", "put", "star")}
    village.exchange = dict(keep, day=day, board=[], calls=[], score=0)
    if len(able) <= CALLS:
        return
    board = dice.sample(able, min(HOLES, len(able)))
    calls, kinds, wanted, used = [], [], [], []
    for a in dice.sample(board, len(board)):
        ways = [w for w in _ways(village, a, board) if w[2].id not in wanted and w[0] not in kinds]
        if not ways or len(calls) == CALLS:
            continue
        # Choose what sort of thing they say first, or it would nearly always be about somebody's job.
        kind = dice.choice(sorted({w[0] for w in ways}))
        _, word, b = dice.choice([w for w in ways if w[0] == kind])
        coat, _, hat = word.partition("|")
        asks = dice.choice(ASKING[kind]).format(word=word, coat=coat, hat=hat)
        hellos = [line for trait in a.traits for line in HELLO[trait]]
        hello = dice.choice([line for line in hellos if line not in used] or hellos)
        used.append(hello)
        kinds.append(kind)
        wanted.append(b.id)
        calls.append(dict(who=a.id, wants=b.id, hello=hello, asks=asks, hint=_hint(b, board), lines=_talk(village, a, b, kind, word, _news(village, a, b, dice), used, dice), tries=[], heard=[]))
    village.exchange.update(board=[p.id for p in sorted(board, key=lambda p: (p.last, p.first))], calls=calls)


def _done(call):
    return call["wants"] in call["tries"] or len(call["tries"]) == 2


def _at(book):
    return next((n for n, call in enumerate(book["calls"]) if not _done(call)), len(book["calls"]))


def is_open(village):
    return bool(village.exchange and _at(village.exchange) < len(village.exchange["calls"]))


def _wrong_number(village, a, b, dice):
    """Two people who hadn't meant to talk to each other. It does some good, unless it does the opposite."""
    ill = _bond(village, a, b)["kind"] == "feud" or a.relations.get(b.id, 0) + b.relations.get(a.id, 0) < -15
    if a.alive and b.alive:
        for one, other in ((a, b), (b, a)):
            village.adjust(one, other, -4 if ill else 6)
    kind = "badly" if ill else "well"
    return dice.choice(WRONG[kind]), dice.choice(SAID[kind]).format(a=a.first, b=b.first)


def connect(village, n, person):
    """Put the plug in somebody's hole."""
    book = village.exchange
    if not book or type(n) is not int or n != _at(book) or n >= len(book["calls"]):
        raise ValueError("there’s nobody on that line")
    call = book["calls"][n]
    if type(person) is not str or person not in book["board"] or person in call["tries"]:
        raise ValueError("there isn’t a hole for that")
    if person == call["who"]:
        raise ValueError("they’re the one who is ringing. It would only be engaged")
    a, b, dice = village.people[call["who"]], village.people[person], _dice(village, book["day"], n, len(call["tries"]))
    call["tries"].append(person)
    right = person == call["wants"]
    if right:
        call["heard"].append(dict(to=person, lines=call["lines"]))
        book["score"] += 3 - len(call["tries"])
        book["put"] += 1
        said = dice.choice(SAID["right"]).format(a=a.first)
        if a.alive and b.alive:
            if _bond(village, a, b)["kind"] == "feud":
                said = SAID["feud"][0]
                village.adjust(a, b, 12)
                village.adjust(b, a, 12)
            else:
                village.adjust(a, b, 2)
    else:
        lines, said = _wrong_number(village, a, b, dice)
        call["heard"].append(dict(to=person, lines=lines))
        said += " " + (dice.choice(AGAIN).format(hint=call["hint"]) if len(call["tries"]) == 1 else dice.choice(GIVEN_UP).format(a=a.first))
    # Somebody who is always listening to other people knows what it sounds like.
    if "nosy" in a.traits + b.traits:
        call["heard"][-1]["lines"] = [*call["heard"][-1]["lines"], dice.choice(CAUGHT)]
    call["said"] = said
    if not is_open(village):
        book["shifts"] += 1
        book["star"] = book["star"] or len(book["calls"]) > 3 and book["score"] == len(book["calls"]) * 2
        book["best"] = max(book["best"], book["score"])
        if book["score"] == len(book["calls"]) * 2 or book["shifts"] % 7 == 1:
            you = village.people[village.you["id"]] if village.you else None
            village.tell(f"{you.name if you else 'Somebody new'} has been minding the telephone exchange. {_verdict(book)}", "village", 3, [you] if you else [])
    return dict(ok=True, right=right, said=said, over=_done(call))


def _verdict(book):
    most, score = len(book["calls"]) * 2, book["score"]
    if score == most:
        return "Everybody got the person that they asked for, and there have been complaints about how dull it was."
    if score >= most * .6:
        return "Most people got through to somebody, and most of those were the right one."
    return "Several people have made new friends."


def page(village):
    """The board. Who is really wanted stays on this side of things until the call is over."""
    book = village.exchange or dict(board=[], calls=[], score=0, best=0, shifts=0, put=0)
    at, calls = _at(book), []
    for call in book["calls"][:at + 1]:
        shown = {k: call[k] for k in ("who", "hello", "asks", "tries", "heard")}
        calls.append(dict(shown, name=village.people[call["who"]].name, first=village.people[call["who"]].first, said=call.get("said", ""), over=_done(call), wanted=call["wants"] if _done(call) else ""))
    board = [dict(id=i, name=village.people[i].name, first=village.people[i].first) for i in book["board"]]
    return dict(board=board, calls=calls, at=at, many=len(book["calls"]), score=book["score"], most=len(book["calls"]) * 2, best=book["best"], shifts=book["shifts"], put=book["put"], verdict=_verdict(book) if book["calls"] and at == len(book["calls"]) else "")
