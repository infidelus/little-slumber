"""In their shoes. You wake up as somebody else, and have to get to bedtime without anybody noticing.

There are six things to get through, and everybody here is two things out of twelve (grumpy, say, and tidy). One of the answers is what they'd really do,
and the others are what somebody else would. Get it wrong and somebody notices. When three people have noticed, that's the end of it.

Three times in the day you can do something kind instead. They'd hardly ever do it, so it usually gets noticed too, but it's really happened: the
village remembers it in the morning, and nobody's more surprised than the person whose shoes they were.
"""
import random

from . import words

NOTICED, STAR, KEEPS = 3, 5, 40                     # people before you're found out, days before there's a star, and days that are remembered

# Six parts of the day, with a few things that might happen in each. What everybody would do is under what they're like. Only add to the end of a list.
# "where" is which picture goes with it. If there's a "deed", that's the kind thing, and what they'd have to be like for it not to look odd.
DAY = [
    [dict(where="mirror", text="It’s morning at {house}. There’s a face in the bathroom mirror, and it’s {first}’s. It seems to be waiting for you to go first.", do=dict(
        grumpy="“Oh,” you say. “You again.”", proud="Turn it to its better side, and nod.", shy="Say excuse me, and come back when it’s gone.", tidy="Straighten the mirror, then the towel, and then the face.",
        dreamy="Look past it, at the steam. There’s a bit that looks like Portugal.", chatty="Tell it all about the night that you’ve had.", daring="See how far the tongue goes.", honest="Tell it that it looks tired, because it does.",
        early="Wish it good afternoon. You’ve been up since five.", nightowl="Go back to bed. It’s nine in the morning, which is the middle of the night.")),
     dict(where="kitchen", text="It’s breakfast at {house}. There’s one egg left, and a note on the table that says “Help yourself”. It doesn’t say to what.", do=dict(
        kind="Leave the egg for whoever wrote the note, and have toast.", nosy="Turn the note over, to see what’s on the back. Then try the drawer that it came out of.", tidy="Boil it for exactly four minutes, and file the note.",
        dreamy="Put the egg on. Remember it at about eleven.", grumpy="Eat it, and say that there used to be two.", daring="Have it raw, in one go, standing up.", honest="Eat it, and write underneath: “I’ve had the egg. It was a bit hard.”",
        early="You had yours hours ago. Have this one for lunch.", nightowl="You had yours at midnight. The note’s from you.")),
     dict(where="kitchen", text="There’s a knock at {house}. It’s a van, with a parcel for next door, and would {first} mind?", do=dict(
        nosy="Shake it. Hold it up to the light. Smell the corner.", kind="Take it round straight away, in your slippers.", shy="Stand behind the door until the van and the parcel have both gone.", chatty="Ask the driver in for a minute. It’s twenty to eleven before the van goes.",
        grumpy="“It’s always for next door,” you say, to the parcel.", proud="Sign for it with the good signature, the one with the loop.", tidy="Put it on the hall table, and line it up with the edge.", honest="Say that you do mind, a bit, but you’ll take it.",
        early="Say that you’ve been standing here since six, and where was it?"))],
    [dict(where="shop", text="You’re in the queue at the shop, behind {other}, who has forgotten something and gone back for it. Everybody’s waiting.", do=dict(
        grumpy="Breathe out through your nose, so that they can hear it at the back.", kind="Say that there’s no hurry, and let the next two go in front of you as well.", nosy="Have a look at what’s in {other}’s basket.", chatty="Turn round, and start on whoever’s behind you.",
        dreamy="Read a tin of peaches. Wonder who’s looking at the orchard now.", tidy="Turn all the chocolate round, so that it faces the front.", daring="Go first. Somebody’s got to.", shy="Put everything back on the shelves, and go home and have what there is.",
        honest="When {other} comes back, say how long it was. It was four minutes.", early="Say that there’s never a queue at seven. You’ve mentioned it before.", nightowl="Shut your eyes. It counts, even if you’re standing up.")),
     dict(where="shop", text="{other} has got a new hat, and stops you outside the shop to ask what you think. It isn’t a small hat.", do=dict(
        honest="“It’s too big,” you say, “but so’s your head, so it balances.”", kind="Say that it’s very cheerful, and think of something else nice before you’re asked for it.", proud="Say that it’s nearly as good as yours.", nosy="Ask how much it was, and where from, and who else was there.",
        grumpy="“What do you want that for?”", shy="Say “Yes”, to the hat, and go.", daring="Ask to have a go, and wear it round the shop.", chatty="Tell {other} about every hat that you’ve ever had, in order.",
        tidy="Take a bit of fluff off it, and turn it a quarter of an inch to the left.", dreamy="Say that there could be anything living under there.")),
     dict(where="shop", text="There’s a plate on the counter in the shop, with bits of a new cheese on it, and a card that says “Please try”. {other} is next to it, trying to look like an advertisement.", do=dict(
        daring="Have the bit that nobody else will. It’s the blue one.", honest="Try it, and say what it’s like. The shop would rather you hadn’t.", shy="Wait until nobody’s looking. By then they’ve taken the plate in.", kind="Say that it’s lovely, and buy half a pound, because nobody else has.",
        proud="Say that you had a better one at a wedding.", grumpy="“What was wrong with the old one?”", nosy="Ask who makes it, and out of what, and whether anybody’s been to look.", tidy="Have it over a clean hanky, and take the crumbs home."))],
    [dict(where="ball", text="You’re crossing the green when a football stops at your feet. Eight children are looking at you.", do=dict(
        daring="Kick it as hard as you can. It goes over the church.", proud="Keep it up for three. Stop at three, while it’s going well.", grumpy="Look at the ball. Look at them. Pick it up very slowly.", kind="Take it back to them, and leave your coat, for the other goalpost.",
        shy="Be a tree, until somebody comes to fetch it.", chatty="Tell them about the time when you nearly scored.", tidy="Wipe it, and then throw it back.", dreamy="Look at it for a while. It’s very like the moon.", honest="Tell them that it was a terrible pass.")),
     dict(where="green", text="Somebody in a car would like to know the way to the castle. There isn’t a castle.", do=dict(
        honest="Say that there isn’t one, and that the tea room isn’t up to much either.", chatty="Tell them the way to everything else.", nosy="Ask where they’ve come from, and who told them that, and what’s on the back seat.", kind="Get in, and help them to look for it.",
        daring="Send them up the track by the wood. There might be one by now.", dreamy="Say that it was here this morning.", shy="Point both ways at once, and hurry off.", grumpy="“No,” you say, and that covers it.", proud="Say that this is it, and show them your gate.",
        early="Say that it’s at its best at dawn, and they’ve missed it.", nightowl="Say that you can only see it at night.")),
     dict(where="rain", text="It starts to rain when you’re halfway across the green. {other} is halfway across as well. You’ve got the only umbrella.", do=dict(
        kind="Give it to {other}, and walk along next to it.", daring="Shut it. It’s only water.", dreamy="Stand and listen to the rain on it, until you’ve forgotten which way you were going.", tidy="Share it, as long as {other} doesn’t drip.", grumpy="Tell {other} that you said it would.",
        nosy="Offer {other} half of it, for whatever there is to know about next door.", proud="Hold it so that people can see the handle.", shy="Pull it right down, and go past like a mushroom.", chatty="Share it, and go round the green twice, to get to the end of the story."))],
    [dict(where="bench", text="It’s the afternoon, and you’re {doing}, which is what {first} does. {other} is standing a little way off, not doing anything.", do=dict(
        grumpy="Say that you do this on your own, and that’s the whole point of it.", proud="Do it a bit better, now that somebody’s watching.", shy="Turn round, so that {other} is behind you, and might not be there.", nosy="Ask {other} what the matter is, and who did it, and when.",
        chatty="Explain it to {other}, from the beginning. It takes until four.", honest="Tell {other} that you’re not very good at this, but then nobody is.", dreamy="Wave. Then forget what you were waving about.", tidy="Lay everything out in order of size, until it looks like a shop.",
        daring="Do it with your eyes shut.", early="Say that you’ve nearly finished. You started before breakfast.", nightowl="Say that it goes better after midnight. Everything does."),
        deed=dict(key="along", text="Move up, and ask {other} to have a go.", suits=["kind"])),
     dict(where="bench", text="You’re on the bench, having a rest from {doing}. {other} comes past, and slows down, and nearly stops.", do=dict(
        chatty="Start talking before {other} gets there, so that there’s no way round it.", shy="Look at your shoes. They’re {first}’s shoes, so there’s plenty to look at.", nosy="Ask where {other} is going, and where {other} was on Tuesday.", grumpy="Put your bag on the other half of the bench.",
        proud="Show {other} where the brass plate will go, with your name on it.", tidy="Wipe the bench. Then wipe it again, the other way.", dreamy="“That one’s a boat,” you say, about a cloud, and leave it at that.", honest="Say “You look terrible”, because it’s true.",
        daring="Walk along the back of the bench, with your arms out.", early="Say “Good evening”. It’s ten past four.", nightowl="Go to sleep. You were up until three."),
        deed=dict(key="along", text="“Sit down,” you say. “I was hoping you’d come past.”", suits=["kind"]))],
    [dict(where="path", text="{other} is coming the other way, on the only path. You don’t know what it’s about, but {first}’s ears have gone hot.", do=dict(
        grumpy="“Huh,” you say. It’s a whole conversation, if you do it properly.", shy="Get into the hedge.", proud="Go down the very middle, with your chin up, and into the puddle.", chatty="Talk all the way past, to somebody who isn’t there.", honest="Tell {other} exactly what’s wrong, with numbers.",
        nosy="Say good afternoon, and have a good look at what {other} is carrying.", dreamy="Walk straight past. You honestly hadn’t seen.", tidy="Pick up the bit of paper that {other} has just dropped, and give it back, by the corner.", daring="Don’t move over. See who does.",
        early="Say “You’re up, then.” It’s nearly five in the afternoon."),
        deed=dict(key="sorry", text="Say that you’re sorry, for all of it, whatever it was.", suits=["kind"])),
     dict(where="hall", text="There’s a talk in the hall, and one chair left. It’s next to {other}. You’ve gone cold all down that side.", do=dict(
        daring="Sit down, and have the armrest.", shy="Stand at the back, behind the coats.", grumpy="Pick the chair up, and carry it to the other side of the room.", honest="Say “I’d rather not”, and not very quietly.", nosy="Sit down, and read {other}’s shopping list out of the corner of your eye.",
        proud="Say that you prefer to stand, and do it where everybody can see.", tidy="Get the chair straight, and sit on the very edge of it.", chatty="Sit down, and talk to whoever’s on the other side.", dreamy="Sit down. Don’t notice who it is until the interval.",
        early="Say that there were plenty of chairs at half past two, and people know that you’re always here by then.", nightowl="Sit down, and go to sleep on {other}’s shoulder."),
        deed=dict(key="sorry", text="Sit down, and say that you’ve been wrong about {other}, for years.", suits=["kind"]))],
    [dict(where="pub", text="The pub, at last. {other} has kept you a seat, and pushes a glass across. “Go on, then,” says {other}. “How was your day?”", do=dict(
        chatty="Start at the beginning. Somebody sends out for sandwiches.", shy="“It was all right,” you say, which for {first} is a speech.", honest="Say that it was very odd, and you haven’t been yourself.", nosy="Say never mind that, and ask about {other}’s.",
        grumpy="Go through it, in order of how annoying it was.", dreamy="Say that you think it was a nice one. There was a cloud.", proud="Say that people will be talking about it. Say which people.", tidy="Put a mat under your glass. Put one under {other}’s as well.",
        daring="Say that it’s easier to show people, and get up on the table.", kind="Ask {other} whether there was any supper, and go and find some.", early="Look at the clock. It’s gone eight. Say good night.", nightowl="Say that you’ll know when it’s started."),
        deed=dict(key="fond", text="Tell {other} that this is the best bit. It always is.", suits=["kind", "honest"])),
     dict(where="gate", text="It’s nearly closing time. {other} walks home with you, and stops at the gate of {house}. “You’ve been funny today, {first},” says {other}.", do=dict(
        honest="“Yes,” you say. “I know.”", grumpy="“I’m never funny,” you say.", proud="“I’m often funny,” you say. “People remark on it.”", shy="Nod at the gate, until it’s over.", chatty="Say why. It takes until the bats have gone in.", dreamy="“Look at that moon,” you say.",
        nosy="“Who’s been saying that?”", daring="Go in over the gate, instead of through it.", tidy="Do the latch, and then the bolt, and then the latch again, in case.", kind="“You must be frozen,” you say, and hand over your scarf.", early="Say that it’s hours past your bedtime. It’s twenty to nine.",
        nightowl="Say that it’s early yet, and does {other} want to go and look at the owls?"),
        deed=dict(key="fond", text="“I’m glad that you’re my friend,” you say. Out loud, and out of doors.", suits=["kind", "honest"]))],
]
RIGHT = ["Nobody looks round. That’s {first} all over.", "“Typical,” says somebody, quite fondly.", "It’s so like {first} that you’re a bit worried about yourself.", "Somebody rolls their eyes, in exactly the right way.", "It came out by itself. These shoes know what they’re doing.",
         "“Some things never change,” says somebody. It’s the nicest thing that anybody’s said all day.", "You could get used to this.", "Two people nod. One of them says “Every time.”"]
WRONG = ["{who} looks at you for slightly too long.", "“Are you feeling all right, {first}?” says {who}.", "{who} stops, and goes back over it, and frowns.", "“That’s not like you,” says {who}.", "{who} feels your forehead.", "“Have you had your hair done?” says {who}. “Something’s different.”"]
ODD = {"along": "{other} does, and turns out to be better at it than {first} is. ", "sorry": "{other} opens and shuts like a fish, and then says “Well”, and then says “Me too.” ", "fond": "{other} goes pink, and looks at something else, and smiles at it. "}
FINE = "And nobody thinks that it’s odd, because it’s just what {first} would do."
CAUGHT = ["“You’re not {first},” says {who}. “I don’t know who you are, but {first} would never have done that.” And that’s that. You’re at home, in your own feet.", "{who} sends for somebody who knows about these things, and they send for a book, and by the time that they’ve found the page you’re at home again, in your own feet."]
# What {first} makes of it in the morning.
MORNING = {"along": "{first} can’t think why {other} waved from right across the green this morning, but waved back.", "sorry": "{first} has no idea what there was to be sorry about, but {other} seems to think that it’s all settled, and {first} is much too embarrassed to ask.",
           "fond": "{first} doesn’t remember saying anything at all, but {other} has been whistling."}
SLEPT = "You get {first} into bed, with the right pyjamas on, and the shoes side by side. In the morning there’ll be nothing to show for it but a slight feeling of having been out."


def _book(village):
    return dict(dict(now=None, days=[], good=0), **(village.shoes or {}))


def _today(village):
    return village.minute // 1440


def _could(village, p):
    return bool(p and p.alive and p.home and not (p.you or p.guest or p.visiting or p.left)) and village.is_adult(p) and len(p.traits) > 0


def _folk(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if _could(village, p)]


def _rested(village, book):
    """Everybody whose shoes you've already been in today."""
    return {one["who"] for one in book["days"] if one["day"] == _today(village)}


def _now(village, book):
    """The day that you're in the middle of, unless somebody in it has gone."""
    now = book["now"]
    if now and all(_could(village, village.people.get(i)) for i in [now["who"], *now["others"]]):
        return now
    return None


def start(village, who):
    book = _book(village)
    if _now(village, book) and not book["now"]["over"]:
        raise ValueError("you’re already somebody else")
    if type(who) is not str or not _could(village, village.people.get(who)):
        raise ValueError("their shoes won’t fit you")
    if who in _rested(village, book):
        raise ValueError("they need a day to get over it. Try them tomorrow")
    me, folk = village.people[who], [p for p in _folk(village) if p.id != who]
    if len(folk) < 4:
        raise ValueError("there aren’t enough people here to notice")
    dice = random.Random(f"shoes {village.seed} {who} {_today(village)} {len(book['days'])}")
    away = [p for p in folk if p.home != me.home]
    away = away if len(away) >= 4 else folk

    def feud(p):
        bond = village.bonds.get("|".join(sorted((p.id, who))))
        return bool(bond and bond["kind"] == "feud")
    enemy = min(away, key=lambda p: (not feud(p), me.relations.get(p.id, 0) + p.relations.get(me.id, 0), p.id))
    friend = max([p for p in away if p is not enemy], key=lambda p: (me.relations.get(p.id, 0) + p.relations.get(me.id, 0), p.id))
    rest = [p for p in away if p not in (enemy, friend)]
    # Whoever's got the fewest friends, out of anybody that they don't know very well.
    alone = min(rest, key=lambda p: (sum(n > 25 for n in p.relations.values()), me.relations.get(p.id, 0), p.id))
    passing = dice.sample([p for p in folk if p not in (enemy, friend, alone)] or rest, 1)[0]
    others = [passing, passing, passing, alone, enemy, friend]
    recent = [one.get("scenes", [])[n:n + 1] for n in range(6) for one in book["days"][:1]]
    scenes, answers = [], []
    for n, part in enumerate(DAY):
        fits = [i for i, scene in enumerate(part) if set(scene["do"]) & set(me.traits)]
        scenes.append(dice.choice([i for i in fits if not recent or recent[n] != [i]] or fits))
        do = part[scenes[-1]]["do"]
        right = dice.choice([t for t in me.traits if t in do])
        three = [right, *dice.sample([t for t in do if t not in me.traits], 2)]
        dice.shuffle(three)
        answers.append(three)
    village.shoes = dict(book, now=dict(who=who, others=[p.id for p in others], scenes=scenes, answers=answers, day=_today(village), known=me.traits[0], said=[], over=False))


def _fill(village, now, n, text):
    me = village.people[now["who"]]
    return text.format(first=me.first, other=village.people[now["others"][n]].first, house=village.place_name(me.home), doing=words.HOBBIES[me.hobby][1] if me.hobby in words.HOBBIES else "having a walk", who="{who}")


def _witness(village, now, n):
    """Whoever's there to notice, and hasn't already."""
    seen = {one["noticed"] for one in now["said"]}
    if n and now["others"][n] not in seen and "{other}" in DAY[n][now["scenes"][n]]["text"]:
        return village.people[now["others"][n]]
    me = village.people[now["who"]]
    folk = [p for p in _folk(village) if p.id != now["who"] and p.id not in seen]
    near = [p for p in folk if p.home == me.home] if n == 0 else []
    return random.Random(f"noticed {village.seed} {now['who']} {now['day']} {n}").choice(near or folk or _folk(village))


def choose(village, turn, which):
    """0, 1 or 2 is something that somebody would do, and 3 is the kind thing."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"]:
        raise ValueError("you’re yourself at the moment")
    n = len(now["said"])
    if type(turn) is not int or turn != n:
        raise ValueError("that’s already happened")
    scene, me = DAY[n][now["scenes"][n]], village.people[now["who"]]
    if type(which) is not int or not 0 <= which < (4 if "deed" in scene else 3):
        raise ValueError("nobody would do that")
    dice, other, deed = random.Random(f"said {village.seed} {now['who']} {now['day']} {n}"), village.people[now["others"][n]], ""
    if which == 3:
        deed = scene["deed"]["key"]
        did, well = scene["deed"]["text"], bool(set(scene["deed"]["suits"]) & set(me.traits))
        _really(village, me, other, deed)
        book["good"] += 1
    else:
        trait = now["answers"][n][which]
        did, well = scene["do"][trait], trait in me.traits
    told = [one["line"] for one in now["said"]]
    line = dice.choice([i for i in range(len(RIGHT if well else WRONG)) if i not in told] or [0])
    who = "" if well else _witness(village, now, n).id
    now = dict(now, said=now["said"] + [dict(which=which, well=well, noticed=who, line=line, deed=deed)])
    if sum(not one["well"] for one in now["said"]) >= NOTICED or len(now["said"]) == len(DAY):
        now["over"] = True
        book["days"] = [dict(who=now["who"], day=_today(village), well=_well(now), scenes=now["scenes"]), *book["days"]][:KEEPS]
        if _well(now):
            book["got"] = sorted({*book.get("got", []), now["who"]}, key=lambda i: int(i[1:]))
    village.shoes = dict(book, now=now)


def _well(now):
    return sum(not one["well"] for one in now["said"]) < NOTICED


def _really(village, me, other, deed):
    """It was your idea, but it was them that did it, and people will remember."""
    what = {"along": f"{me.first} asked {other.first} to join in", "sorry": f"{me.first} said sorry, out of nowhere", "fond": f"{me.first} said something nice, out loud"}[deed]
    village.recall(other, me, {"along": 16, "sorry": 26, "fond": 14}[deed], what)
    village.adjust(me, other, {"along": 14, "sorry": 26, "fond": 8}[deed])
    if deed == "sorry":
        village.tell(f"{me.name} has said sorry to {other.name}, and nobody knows what came over {me.first}. {me.first} doesn’t either.", "friendship", 5, [me, other])


def stop(village):
    """Kick them off. If it had begun then that's their day gone, but it doesn't count as anything."""
    book = _book(village)
    now = _now(village, book)
    if now and now["said"] and not now["over"]:
        book["days"] = [dict(who=now["who"], day=_today(village), well=False, scenes=now["scenes"]), *book["days"]][:KEEPS]
    village.shoes = dict(book, now=None)


def _who(p):
    return dict(id=p.id, name=p.name, first=p.first)


def _told(village, now, n):
    """How one part of the day went."""
    one, scene, me = now["said"][n], DAY[n][now["scenes"][n]], village.people[now["who"]]
    did = scene["deed"]["text"] if one["which"] == 3 else scene["do"][now["answers"][n][one["which"]]]
    noticed = village.people.get(one["noticed"])
    after = _fill(village, now, n, ODD[one["deed"]]) if one["deed"] else ""
    if one["well"]:
        after += (FINE if one["deed"] else RIGHT[one["line"]]).format(first=me.first)
    else:
        last = sum(not o["well"] for o in now["said"][:n + 1]) >= NOTICED
        text = CAUGHT[one["line"] % len(CAUGHT)] if last else WRONG[one["line"]]
        after += text.format(first=me.first, who=noticed.first if noticed else "somebody")
    return dict(text=_fill(village, now, n, scene["text"]), did=_fill(village, now, n, did), after=after, well=one["well"], deed=bool(one["deed"]))


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        me, n = village.people[now["who"]], len(now["said"])
        clues = [now["known"]] + [now["answers"][i][one["which"]] for i, one in enumerate(now["said"]) if one["well"] and one["which"] < 3]
        shown = dict(who=dict(_who(me), age=me.age(village.today()), job=me.title(village.today()), hobby=me.hobby, house=village.place_name(me.home)), turn=n, parts=len(DAY), over=now["over"], well=_well(now),
                     clues=[words.TRAITS[t] for t in dict.fromkeys(clues)], said=[_told(village, now, i) for i in range(n)], most=NOTICED,
                     noticed=[_who(village.people[one["noticed"]]) for one in now["said"] if one["noticed"] in village.people])
        if now["over"]:
            shown["end"] = [SLEPT.format(first=me.first)] if _well(now) else []
            shown["morning"] = [_fill(village, now, i, MORNING[one["deed"]]) for i, one in enumerate(now["said"]) if one["deed"]]
            shown["traits"] = [words.TRAITS[t] for t in me.traits]
        else:
            scene = DAY[n][now["scenes"][n]]
            there = "{other}" in scene["text"]
            shown.update(part=n, text=_fill(village, now, n, scene["text"]), other=_who(village.people[now["others"][n]]) if there else None, where=scene["where"],
                         choices=[_fill(village, now, n, scene["do"][t]) for t in now["answers"][n]], deed=_fill(village, now, n, scene["deed"]["text"]) if "deed" in scene else "")
    tired = _rested(village, book)
    got, star = tally(village)
    return dict(now=shown, folk=[dict(id=p.id, name=p.name, tired=p.id in tired) for p in sorted(_folk(village), key=lambda p: p.name)], got=got, star=star, need=STAR, good=book["good"])


def tally(village):
    """How many different people you've been, without being found out."""
    got = len(_book(village).get("got", []))
    return got, got >= STAR
