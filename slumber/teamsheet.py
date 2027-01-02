"""The team sheet: you choose who plays on Saturday, and where.

Without one, the side is whoever turns up on the green (see sport.py), and it's put together by somebody with a clipboard.
If you've handed one in, the people on it will come, and they'll play where you put them.

Where somebody ought to play depends on what they're like. Nobody tells you: they'll all say that they can play anywhere.
What everybody did is written down after the match, with a mark out of ten, and that's how you find out.
"""
import random

from . import council, resident, seaside, visiting, words

DAY = 1440
YOUNG, OLD = 12, 79
FIT = 0.1                      # what it's worth to be in the right place, for every reason
WORDS = 0.06                   # what it costs the side for every two people in it who aren't speaking
STAR = 5                       # how many matches your sides have to win for a gold star

# Where people stand, in the order that they're written on the sheet, and where that is on the pitch: across and down, in hundredths.
FOOTBALL = [("front", 22, 20), ("front", 50, 14), ("front", 78, 20), ("middle", 20, 43), ("middle", 50, 40), ("middle", 80, 43), ("back", 13, 67), ("back", 38, 70), ("back", 62, 70), ("back", 87, 67), ("goal", 50, 90)]
CRICKET = [("open", 36, 14), ("open", 64, 14), ("bat", 14, 36), ("bat", 38, 38), ("bat", 62, 38), ("bat", 86, 36), ("keep", 50, 62), ("bowl", 14, 82), ("bowl", 38, 86), ("bowl", 62, 86), ("bowl", 86, 82)]
SHEETS = {"football": FOOTBALL, "cricket": CRICKET}
ROLES = {"front": ("up front", "Puts it in the net, or near it."), "middle": ("in the middle", "Gives it to somebody else."), "back": ("at the back", "Stands in the way."), "goal": ("in goal", "Reaches things, and pays attention."),
         "open": ("opening the batting", "Goes in first, and doesn’t rush."), "bat": ("batting", "Hits it a long way."), "keep": ("keeping wicket", "Stands behind, and misses nothing."), "bowl": ("bowling", "Isn’t sorry.")}

# Who's good at it, and who isn't, and what they did.
SUITS = {
    "front": {"daring": "Shot from everywhere, including the car park.", "proud": "Was always going to shoot. This time it was a good idea.", "early": "Was there before the ball was.", "chatty": "Told the goalkeeper which side it was going, and then put it in the other."},
    "middle": {"kind": "Gave the ball to anybody who looked as if they’d like it.", "chatty": "Never stopped shouting, and everybody knew where to be.", "nosy": "Knew what everybody was up to, on both sides.", "honest": "Passed it whenever somebody else was better placed, and said so."},
    "back": {"grumpy": "Nobody came past, and nobody liked to ask.", "tidy": "Cleared it. Cleared everything.", "honest": "Said “I’m going to tackle you now,” and did.", "tall": "Headed everything away, and a pigeon."},
    "goal": {"tall": "Could reach both posts, and lean on one.", "tidy": "Kept it very tidy in there, with nothing in the net.", "early": "Had always dived already.", "nosy": "Didn’t take their eyes off anybody."},
    "open": {"tidy": "Played every ball back exactly where it had come from.", "early": "Had been padded up since six.", "honest": "Left the ones that wanted leaving.", "shy": "Didn’t like to make a fuss, and was still in at tea."},
    "bat": {"daring": "Hit one over the pub.", "proud": "Held the pose, and so there were photographs.", "chatty": "Talked to the bowler until he bowled it badly.", "nightowl": "Had only just woken up, and was very fresh."},
    "keep": {"nosy": "Missed nothing, and knows what the batsman had for lunch.", "chatty": "Talked all afternoon from just behind the batsman, who gave up.", "tidy": "Not one got through. Swept up afterwards.", "short": "Was already down there."},
    "bowl": {"grumpy": "Glared, and then bowled, and the first one was enough.", "tall": "It came down from a very long way up.", "daring": "Bowled one from behind the umpire.", "early": "Bowled it before they were ready."},
}
SPOILS = {
    "front": {"shy": "Had the ball once, and gave it back.", "tidy": "Stopped to wipe the ball.", "kind": "Let the goalkeeper have it.", "dreamy": "Was offside. Was on the bridge."},
    "middle": {"proud": "Has never passed to anybody, and didn’t start today.", "grumpy": "Passed it, but wouldn’t say to who.", "shy": "Couldn’t bring themselves to shout for it."},
    "back": {"daring": "Went up front, and wasn’t seen at the back again.", "kind": "Held the gate open for them.", "dreamy": "Was looking at a cloud, and they went round."},
    "goal": {"dreamy": "Watched it go in. Said that it was lovely.", "chatty": "Was talking to somebody behind the goal.", "short": "It went over. They all went over.", "nightowl": "Had a hammock up."},
    "open": {"daring": "Tried to hit the first ball over the church. Missed.", "nightowl": "It was too early, at two in the afternoon.", "proud": "Was out first ball, and wouldn’t go."},
    "bat": {"shy": "Hit it, but not so that anybody would look.", "tidy": "Wouldn’t hit it into the long grass.", "honest": "Told the umpire that it was out. The umpire hadn’t asked."},
    "keep": {"dreamy": "Was facing the other way.", "proud": "Won’t bend down.", "tall": "It went underneath."},
    "bowl": {"kind": "Asked them where they’d like it.", "shy": "Said sorry before every ball.", "dreamy": "Set off to bowl, and kept going."},
}
# What people say if you ask whether they can play.
SAYS = dict(chatty="I can play anywhere. I’ll tell you all about it.", nosy="Who else is playing? Who isn’t? Why not?", kind="Put me wherever it helps. I’ll bring oranges.", grumpy="I suppose I’ll have to.", shy="Only if you’re short of somebody.",
            proud="I was very nearly picked for the county.", dreamy="Is it this Saturday? Which way up is it?", tidy="I’ve ironed my shorts, whatever you decide.", daring="Anywhere. Now?", honest="I’m not as good as I was, and I wasn’t.",
            early="I’m already on the green.", nightowl="As long as it’s after lunch.")
PLAIN = {9: ["Nobody could believe it.", "They carried them off, for once in the right direction."], 7: ["Had a very good game, and will be mentioning it.", "Did everything that was asked, and a cartwheel."],
         5: ["Ran about.", "Was there throughout.", "Did nothing wrong, as far as anybody saw."], 3: ["Had an afternoon to forget, and has started.", "Blamed the boots."], 0: ["We’ll say no more about it.", "The scarecrow would’ve got nearer."]}
LEFT_OUT = "{me} left {p} out of the side to play {them}"


def _book(village):
    kept = village.teamsheet or {}
    return dict(dict(side=None, sport="", last=[], report=None, won=0, drawn=0, lost=0), **{k: x for k, x in kept.items()})


def _league(village):
    """What's being played now, without drawing up a new league if there isn't one yet."""
    from . import sport
    return sport.season_on(village.today())[0]


def able(village):
    """Everybody who could be asked."""
    today, gone = village.today(), set(seaside.away(village)) | set(visiting.away(village))
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if YOUNG <= p.age(today) <= OLD and not (p.guest or p.visiting) and p.id not in gone]


def reasons(person, role):
    """Why somebody would be good at it, and why they wouldn't: two lists of keys."""
    ways = set(person.traits) | {person.height}
    return [way for way in SUITS[role] if way in ways], [way for way in SPOILS[role] if way in ways]


def worth(village, person, role):
    """How well somebody would play there: how good they are at games, and whether they're in the right place."""
    from . import sport
    good, bad = reasons(person, role)
    return max(0.05, min(1.15, sport.skill(person, village.today()) + FIT * (len(good) - 1.4 * len(bad))))


def not_speaking(village, ids):
    """The pairs of them who've fallen out."""
    return [key.split("|") for key, bond in sorted(village.bonds.items()) if bond["kind"] == "feud" and all(one in ids for one in key.split("|"))]


def _match(village):
    """Today's match, if there's one that hasn't finished."""
    now = village.minute % DAY
    return next((e for e in village.events if e["key"] == "sport" and now < e["end"]), None)


def hand_in(village, ids):
    """Give the sheet to whoever has the clipboard."""
    names = {p.id: p for p in able(village)}
    if not isinstance(ids, list) or len(ids) != 11 or not all(isinstance(one, str) and one in names for one in ids) or len(set(ids)) != 11:
        raise ValueError("you’ll need eleven different people")
    match = _match(village)
    if match and village.minute % DAY >= match["start"]:
        raise ValueError("they’ve already started")
    book = _book(village)
    book.update(side=list(ids), sport=_league(village), last=list(ids))
    village.teamsheet = book
    if match:                                            # it's today, so somebody had better go round and knock
        match["going"] += [one for one in ids if one not in match["going"]]
    return "It’s in. They’ve all been told, and they’ll all be there."


def tear_up(village):
    if not _book(village)["side"]:
        raise ValueError("you haven’t handed one in")
    match = _match(village)
    if match and village.minute % DAY >= match["start"]:
        raise ValueError("they’ve already started")
    village.teamsheet = dict(_book(village), side=None)
    return "You’ve had it back. It’ll be whoever turns up."


def will_come(village):
    """Whoever's on the sheet, for the morning of a match."""
    book = _book(village)
    return book["side"] if book["side"] and book["sport"] == _league(village) else []


def field(village, there, spare):
    """The side that you picked, as sport.py likes it, and who's really in it. If somebody hasn't come, it's whoever is standing nearest."""
    book, today, line = _book(village), {p.id: p for p in there}, SHEETS[_league(village)]
    others = [p for p in there if p.id not in book["side"] and YOUNG <= p.age(village.today()) <= OLD]
    team, spare = [], list(spare)
    for one, (role, _, _) in zip(book["side"], line):
        person = today.get(one) or (others.pop(0) if others else None)
        team.append((person, person.name, worth(village, person, role)) if person else (None, spare.pop(0), 0.2))
    rows = not_speaking(village, {p.id for p, _, _ in team if p})
    return [(p, name, max(0.05, s - WORDS * 11 / 2 * sum(p is not None and p.id in row for row in rows) / 2)) for p, name, s in team]


def eager(team):
    """How likely each of them is to be the one who scores, for football."""
    return [(0.2 + s * s) * {"front": 2.4, "middle": 1, "back": 0.35}[role] for (_, _, s), (role, _, _) in zip(team[:10], FOOTBALL)]


def write_up(village, league, match, team, opponent, before):
    """Marks out of ten, once it's over."""
    book, line, dice = _book(village), SHEETS[league["sport"]], random.Random(f"marks {village.seed} {village.minute // DAY}")
    rows, used, abandoned = [], {}, "abandoned" in match["result"]
    home = league["teams"][village.names["village"]]
    how = "off" if abandoned else next(k for k in ("won", "drawn", "lost") if home[k] > before[k])
    for (person, name, strength), (role, _, _) in zip(team, line):
        good, bad = reasons(person, role) if person else ([], [])
        mark = 5 if abandoned else max(1, min(10, round(1.2 + strength * 6.6 + {"won": .8, "lost": -.6}.get(how, 0) + dice.uniform(-.8, .8))))
        lines = [SPOILS[role][way] for way in bad] or [SUITS[role][way] for way in good]
        lines = lines or next(PLAIN[n] for n in sorted(PLAIN, reverse=True) if mark >= n)
        said = dice.choice([one for one in lines if one not in used] or lines)
        if said in used:                                 # two people in the same place, for the same reason
            said = f"The same as {used[said]}, only later."
        used.setdefault(said, name)
        rows.append(dict(id=person.id if person else "", name=name, role=role, mark=mark, said="Went to the pub with the others." if abandoned else said, right=bool(good) and not bad, wrong=bool(bad)))
    names = village.people
    cross = [f"{names[a].name} and {names[b].name} aren’t speaking, so neither of them would pass to the other." if league["sport"] == "football" else f"{names[a].name} and {names[b].name} aren’t speaking, so nobody called for a run."
             for a, b in not_speaking(village, {p.id for p, _, _ in team if p})]
    missing = [names[one].name for one in book["side"] if one in names and one not in {p.id for p, _, _ in team if p}]
    if how in book:
        book[how] += 1
    book.update(side=None, last=book["side"], report=dict(sport=league["sport"], opponent=opponent, date=match["date"], result=match["result"], how=how, rows=rows, cross=cross, missing=missing))
    village.teamsheet = book
    me = resident.you(village) if village.you else None
    if me and me.alive:
        # Somebody who'd been scoring, and who minds about it, has been left out.
        minds = [p for p in able(village) if not p.you and p.id not in {q.id for q, _, _ in team if q} and league["tally"].get(p.id) and {"proud", "grumpy"} & set(p.traits)]
        if minds:
            p = max(minds, key=lambda p: (league["tally"][p.id], p.id))
            village.recall(p, me, -5, LEFT_OUT.format(me=me.first, p=p.first, them=opponent))
        for person, _, _ in team:
            if person and not person.you:
                village.adjust(person, me, 3 if how == "won" else 1)
    if how == "won":
        village.tell(f"{me.name if me else 'Somebody'} picked the side that beat {opponent}, and has been bought {words.NUMBERS[min(3, book['won']) + 1]} drinks.", "sport", 4, [me] if me else [])


def page(village):
    from . import sport
    kind, book, league = _league(village), _book(village), village.league or {}
    tally = league.get("tally", {}) if league.get("sport") == kind else {}
    folk, match = able(village), _match(village)
    ids = {p.id for p in folk}
    here = lambda some: [one if one in ids else "" for one in some]
    start = bool(match and village.minute % DAY >= match["start"])
    return dict(sport=kind, sheet=[dict(role=role, x=x, y=y) for role, x, y in SHEETS[kind]], roles={k: dict(name=ROLES[k][0], about=ROLES[k][1]) for k in {role for role, _, _ in SHEETS[kind]}},
                opponent=sport.next_opponent(village) if village.league and league.get("sport") == kind else "", today=bool(match), started=start, about=sport.ABOUT.get(sport.next_opponent(village), "") if village.league and league.get("sport") == kind else "",
                side=here(book["side"]) if book["side"] and book["sport"] == kind else None, last=here(book["last"]), report=book["report"], won=book["won"], drawn=book["drawn"], lost=book["lost"],
                cross=not_speaking(village, ids), out=[i for i in match.get("going", []) if start and i in ids and village.people[i].place == "green"][:11] if match else [],
                people=[dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), like=[council.KINDS[t] for t in p.traits], height=p.height, says="I’ll play if I pick me." if p.you else SAYS[p.traits[0]] if p.traits else "", score=tally.get(p.id, 0), you=bool(p.you)) for p in folk])


def tally(village):
    book = _book(village)
    return book["won"], book["won"] >= STAR
