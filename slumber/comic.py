"""Somebody's day, as a comic.

Where they went, when they went there and who else was about are all true, because everybody's comings and goings are written
down as they happen (see lostproperty.yesterday). What they said to each other isn't written down anywhere, so that's made up,
although it does depend on whether they like one another.
"""
import random

from . import gossip, lostproperty, people, words

DAY = 1440
MOST = 4                                 # how many places to show, between getting up and going to bed
SMALL = 4                                # anybody younger than this spends the day being carried about
HELLO = 6                                # how many minutes two people have to be in the same place to count as having met

WAKING = ["It can’t be morning. I’ve only just finished the last one.", "Five more minutes. I’ve said that twice.", "Right. Legs.", "What day is it? I’ll wait for the paper.", "I had a dream about a wheelbarrow. I don’t want to talk about it.", "Where did I put my feet?", "Somebody’s been singing, and it was a blackbird."]
WAKES = {"early": ["I’m up before the birds. I’ve told them so.", "Half the day’s gone, and it isn’t light yet."], "nightowl": ["Who put the morning there?", "There’s a seven in the morning as well, is there?"], "grumpy": ["Not another one.", "It’s started without me. Good."], "dreamy": ["I’ll get up when I’ve finished this cloud."]}
# What they're thinking, if there's nobody else there.
ALONE = {
    "green": ["If I sit here, somebody’s bound to come past.", "I’ve warmed this bench. It’s mine now.", "The grass wants cutting. I’ll tell somebody."],
    "pond": ["That duck knows something.", "They only want me for the bread.", "Eleven ducks. There were twelve."],
    "allotments": ["They’ve grown. I’m nearly sure of it.", "Nobody’s looking. I’ll talk to the beans.", "A weed’s only a plant that nobody’s been introduced to."],
    "bridge": ["My stick won. There was only one stick.", "The river’s going the same way as yesterday.", "If I lean on this, I look like a poet."],
    "church": ["It’s the only place where nobody asks me anything.", "That hassock’s looking at me.", "It echoes. Hello. It does."],
    "pub": ["Just the one.", "This is my chair. It knows me.", "Those crisps aren’t going to eat themselves."],
    "shop": ["What did I come in for?", "I’ve left the list at home. I can see it from here.", "There’s a new kind of soup. I’ll need a minute."],
    "bakery": ["I only came in for a loaf.", "One for now, and one for the walk home.", "I can smell buns. I’ll stand here until I can’t."],
    "school": ["Who’s drawn a moustache on the globe?", "It’s very quiet. Something’s happened."],
    "hall": ["Somebody’s got to put these chairs away.", "Who’s left the urn on?"],
    "surgery": ["It’s stopped hurting, now that I’m here.", "I’ll read that magazine. It’s about 1987."],
    "churchyard": ["Nobody here’s in any hurry.", "They’ve spelt that wrong, and it’s in stone.", "It’s the best view in the village, and they can’t see it."],
    "wood": ["I’ve been past this tree before.", "What was that? Oh. It was me.", "You can’t see the village from here. It can’t see me."],
    "field": ["That scarecrow’s got a better coat than me.", "There’s a gate. I’ll look over it.", "I’ll walk round the edge, like a sensible person."],
    "farm": ["That cow’s been told about me.", "It’s only mud. It’s only mud. It’s only mud."],
    "home": ["Nobody’s said how long I can stay.", "I’ll just have a look at their bookshelf.", "Their biscuits are better than ours. I’ll say nothing."],
    "road": ["Nearly there. I’ll be glad when I know where."],
}
WORKING = ["If I look busy, nobody’ll ask me anything.", "I’ve done that once already.", "Nobody warned me that it was every day.", "I could do this with my eyes shut. I’ve been told not to.", "I’ll have my lunch now, and call it eleven o’clock."]
LESSONS = ["If I sit very still, it’ll be somebody else.", "Is it playtime yet? Is it now?", "I know this one. It’s on the wall.", "Seven eights are something."]
# What two people say to one another. The first of them to speak is always on the left.
TOGETHER = {
    "fond": [("I was hoping you’d be here.", "I was hoping for a bus."), ("You’ve got jam on you.", "It’s yesterday’s."), ("Have you got time for a chat?", "I’ve got until Thursday."), ("I’ve saved you half a bun.", "Which half?"), ("Did you hear that?", "It was my knee."),
             ("Shall we sit down?", "I am sitting down."), ("You look well.", "It’s the light."), ("I’ve got something to tell you.", "Is it long?"), ("I was only just talking about you.", "Who to?")],
    "nodding": [("It’s a nice day for it.", "For what?"), ("Is that the time?", "It was a minute ago."), ("I know your face.", "I’ve had it for years."), ("Are you in the queue?", "What’s it for?"), ("How’s the family?", "Still there."), ("Did you get my note?", "Was that a note?"),
                ("I can’t stop.", "You have, though."), ("What do you know?", "Not a lot. You?")],
    "cool": [("Oh. It’s you.", "It usually is."), ("I was just leaving.", "You’ve only just got here."), ("After you.", "No, I’d sooner watch."), ("Is that new?", "You gave it to me."), ("I didn’t see you there.", "You waved."), ("Well, I mustn’t keep you.", "You aren’t.")],
    "feud": [("I’m not speaking to you.", "Is that all you’ve got to say?"), ("Pretend I’m not here.", "I have been."), ("…", "…"), ("I’ve got nothing to say.", "Then say it over there.")],
    "sweethearts": [("Did you lock the door?", "Did you?"), ("What’s for tea?", "I was going to ask you."), ("You said ten minutes.", "I said about ten."), ("Have you seen my glasses?", "You’re looking through them."), ("Are you listening?", "Start again from the beginning.")],
    "child": [("Can I have a biscuit?", "You’re holding one."), ("Are we nearly there?", "We live here."), ("I’m not tired.", "You were asleep."), ("Why?", "Because."), ("How old are you?", "Guess. No, don’t."), ("I found a worm.", "Put it back. Gently.")],
    "children": [("I can hold my breath for an hour.", "Go on, then."), ("I’m a dragon.", "I’m two dragons."), ("Swap you.", "What for?"), ("My dad can lift a cow.", "Which cow?"), ("You’re it.", "I’m always it.")],
}
PLEASED = ["I’d like that written down.", "Did anybody see that? Anybody?", "That’s me finished for the week.", "They’ll want a photograph.", "I knew I had it in me."]
MORTIFIED = ["Nobody saw. I’m nearly certain.", "It was like that when I got here.", "We’ll never speak of this.", "If I whistle, they’ll think I meant it.", "I’ll go home by the other road."]
SLEEPING = ["That’ll do.", "I never did find out what I went out for.", "I think that went quite well.", "Same again tomorrow.", "I’ve left the kettle on. No, I haven’t.", "I’ve thought of what I should have said."]
SLEPT = {"good": ["I’ll tell them all about it again tomorrow.", "I’d do it again, too."], "bad": ["They’ll have forgotten by tomorrow. They won’t.", "It could have been worse. I’ll think of how in a minute."], "far": "{n} places, in one day. I want a new pair of feet."}


def _reads(p, village):
    return p.alive and not p.dog and p.age(village.today()) >= SMALL


def _kind(village, place):
    return village.map.places[place]["kind"]


def _at_work(village, p, place):
    return bool(p.job) and people.JOBS[p.job][1] == place


def _company(village, days, pid, stop):
    """Who else was there, and for how long. It's whoever would make the best picture, and that's somebody they've got an opinion about."""
    place, since, until = stop
    p, best = village.people[pid], None
    for other, stops in days.items():
        q = village.people[other]
        if other == pid or not _reads(q, village):
            continue
        both = max((min(until, b) - max(since, a) for where, a, b in stops if where == place), default=0)
        if both >= HELLO:
            worth = abs(p.relations.get(other, 0)) + min(both, 60) / 3 + (15 if p.partner == other else 0)
            if best is None or worth > best[0]:
                best = worth, other, max(max(since, a) for where, a, b in stops if where == place and min(until, b) - max(since, a) == both)
    return best


def _manner(village, a, b):
    """How two people talk to each other."""
    old, young = village.is_adult(a), village.is_adult(b)
    bond = village.bonds.get("|".join(sorted((a.id, b.id))))
    if bond and bond["kind"] == "feud":
        return "feud"
    if a.partner == b.id or bond and bond["kind"] in ("courting", "engaged"):
        return "sweethearts"
    if old != young:
        return "child"
    if not old:
        return "children"
    warm = (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2
    return "fond" if warm >= 15 else "cool" if warm <= -5 else "nodding"


def _looks(village, p):
    return dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()))


def _where(village, p, place):
    if place == p.home:
        return "at home"
    if _at_work(village, p, place):
        return "at work, " + lostproperty._where(village, place)
    return lostproperty._where(village, place)


def everybody(village):
    """Whoever's day there is to draw. The one that something happened to comes first, and that's the one you see."""
    days, start = lostproperty.yesterday(village), (village.minute // DAY - 1) * DAY
    talked = {s["who"] for s in village.stories if start <= s["t"] < start + DAY}
    able = [village.people[one] for one, stops in days.items() if _reads(village.people[one], village) and any(place != village.people[one].home for place, _, _ in stops)]
    return days, sorted(able, key=lambda p: (p.id not in talked, -len(days[p.id]), int(p.id[1:])))


def strip(village, days, p):
    """The panels, in order."""
    dice, start = random.Random(f"comic {village.seed} {village.minute // DAY} {p.id}"), (village.minute // DAY - 1) * DAY
    stops, moods = days[p.id], {i["key"]: i["mood"] for i in words.INCIDENTS}
    stories, out, used = [s for s in village.stories if s["who"] == p.id and start <= s["t"] < start + DAY], [], set()

    def pick(some):
        """One that hasn't been said yet today, if there is one."""
        left = [one for one in some if one not in used] or some
        one = dice.choice(left)
        used.add(one)
        return one

    left_home = next((until for place, _, until in stops if place == p.home), None)
    if stops[0][0] == p.home and left_home and left_home < DAY:
        at = max(1, int(max(stops[0][1] + 1, min(p.wake * 60, left_home - 5))))
        own = [line for t in p.traits for line in WAKES.get(t, [])]
        out.append(dict(at=at, place="bed", caption="Getting up", think=pick(own if own and dice.random() < 0.6 else WAKING), shut=False))
    scored = []
    for n, stop in enumerate(stops):
        place, since, until = stop
        story = next((s for s in stories if s["place"] == place and since <= s["t"] - start <= until), None)
        if place == p.home and not story:
            continue
        met = _company(village, days, p.id, stop)
        scored.append([(20 if story else 0) + (3 + min(9, met[0] / 8) if met else 0) + (3 if _at_work(village, p, place) else 0) + dice.random(), n, stop, story, met])
    for story in stories:                                # it might have been just as they were coming in, or going out
        at = story["t"] - start
        if all(one[3] is not story for one in scored) and story["place"] in village.map.places:
            scored.append([20 + dice.random(), len(scored), [story["place"], at, at], story, None])
    chosen, kinds, faces = [], [], []
    while scored and len(chosen) < MOST:                 # the same place twice, or the same face, isn't as interesting as a new one, and neither is talking all day
        best = max(scored, key=lambda one: one[0] - 7 * kinds.count(one[2][0]) - (5 * faces.count(one[4][1]) + 9 * (len(faces) - faces.count("") >= 2) if one[4] and not one[3] else 0))
        scored.remove(best)
        chosen.append(best)
        kinds.append(best[2][0])
        faces.append(best[4][1] if best[4] else "")
    ending = None
    for _, n, (place, since, until), story, met in sorted(chosen, key=lambda one: (one[3]["t"] - start if one[3] else one[4][2] if one[4] else one[2][1], one[1])):
        panel = dict(at=since, place=_kind(village, place), caption=_where(village, p, place))
        if story:
            good = moods[story["versions"][0]["key"]] > 0
            ending = "good" if good else "bad"
            panel.update(at=story["t"] - start, caption=gossip.wording(village.people, story["versions"][0]), think=pick(PLEASED if good else MORTIFIED), glum=not good, truth=True)
        elif met:
            other = village.people[met[1]]
            manner = _manner(village, p, other)
            first, second = (p, other) if manner != "child" and dice.random() < 0.5 or manner == "child" and not village.is_adult(p) else (other, p)
            one, two = pick(TOGETHER[manner])
            panel.update(at=int(met[2]), caption=f"{panel['caption']}, with {other.first}", says=[dict(who=first.id, text=one), dict(who=second.id, text=two)], glum=manner in ("feud", "cool"))
        else:
            kind = panel["place"]
            lessons = kind == "school" and not village.is_adult(p)
            panel["think"] = pick(LESSONS if lessons else WORKING if _at_work(village, p, place) else ALONE.get(kind, ALONE["road"]))
        out.append(panel)
    if stops[-1][0] == p.home and len(stops) > 1:
        been = len({place for place, _, _ in stops if place != p.home})
        end = SLEPT[ending] if ending else [SLEPT["far"].format(n=words.NUMBERS[been].capitalize())] if 7 <= been < len(words.NUMBERS) and dice.random() < 0.6 else SLEEPING
        out.append(dict(at=int(min(DAY - 1, max(stops[-1][1] + 1, p.bed * 60))), place="bed", caption="And so to bed", think=pick(end), shut=True))
    for panel in out:
        panel["clock"] = village.clock(panel["at"])
        panel["caption"] = panel["caption"][0].upper() + panel["caption"][1:]
    return out


def page(village, pid=""):
    days, able = everybody(village)
    if not able:
        return dict(people=[], one=None)
    p = next((q for q in able if q.id == pid), None)
    none = pid and not p                         # they were in all day, or they weren't here
    p = p or able[0]
    panels = strip(village, days, p)
    there = {p.id} | {line["who"] for panel in panels for line in panel.get("says", [])}
    day = village.date_of((village.minute // DAY - 1) * DAY)
    sky = village.almanac_log[-1] if getattr(village, "almanac_log", None) else {}
    return dict(people=sorted((dict(id=q.id, name=q.name) for q in able), key=lambda q: q["name"]), missed=village.people[pid].first if none and pid in village.people else "",
                one=dict(id=p.id, name=p.name, first=p.first, day=f"{day:%A}", date=f"{day.day} {day:%B %Y}", panels=panels, looks={one: _looks(village, village.people[one]) for one in sorted(there)}, am=sky.get("am", "clear"), pm=sky.get("pm", "clear")))
