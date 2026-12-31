"""
The league: football from October to April, cricket from May to September.

Every ordinary Saturday the village plays one of its five neighbours. The side
is picked from whoever has actually turned up on the green, so a wet week or a
bout of feuding really can cost you the match.
"""
import re

from . import teamsheet, words

SIDE = 11
STAND_INS = ["A. Labrador", "the scarecrow", "a passing cyclist", "somebody's uncle", "the roller", "a tall child",
             "the man who came about the boiler", "a deckchair", "the other vicar", "A. N. Other", "a small horse"]

# How a goal went in, and how somebody was out. Each of them has a picture in web/league.js.
WAYS = ["a header, possibly intentional", "from two yards", "from the halfway line, meaning to pass", "in off a duck",
        "a penalty", "while the goalkeeper was waving to his mother", "off the shin", "a rather good one, actually",
        "after everybody had stopped for a cat", "through a gap where the hedge used to be"]
OUTS = ["bowled", "caught at the bridge", "lbw", "caught behind", "run out, by a wide margin", "stumped",
        "caught, one-handed, by a man holding a sandwich", "hit wicket", "run out, stopped to greet a dog",
        "caught in the churchyard", "bowled round the legs", "lost interest"]


def skill(person, today):
    """How good somebody is at games, from about 0.1 to 1. It fades with age, though never in their own opinion."""
    number = int(person.id[1:])
    talent = ((number * 7351) % 97) / 97
    age = person.age(today)
    fitness = 1 - abs(age - 27) / 75
    keen = 0.12 * ("daring" in person.traits) + 0.06 * ("early" in person.traits) - 0.1 * ("dreamy" in person.traits)
    return max(0.1, min(1, 0.25 + 0.45 * talent * fitness + 0.25 * fitness + keen))


def season_on(day):
    return ("cricket", str(day.year)) if 5 <= day.month <= 9 else \
           ("football", f"{day.year}-{(day.year + 1) % 100:02d}" if day.month > 9 else f"{day.year - 1}-{day.year % 100:02d}")


def blank():
    return dict(played=0, won=0, drawn=0, lost=0, scored=0, conceded=0, points=0)


def current_league(village):
    """This season's league. When the season turns, the old one is settled and a new one drawn up."""
    sport, year = season_on(village.today())
    league = village.league
    if league and (league["sport"], league["year"]) == (sport, year):
        return league
    if league and league["round"]:
        _crown(village, league)
    rivals = league["rivals"] if league else village.rng.sample(words.RIVALS, 5)
    teams = {name: blank() for name in [village.names["village"]] + rivals}
    village.league = dict(sport=sport, year=year, rivals=rivals, round=0, teams=teams, tally={}, last=None,
                          strength={r: village.rng.uniform(0.38, 0.62) for r in rivals})
    return village.league


def table(league):
    return sorted(league["teams"].items(), key=lambda t: (-t[1]["points"], t[1]["conceded"] - t[1]["scored"], t[0]))


def _crown(village, league):
    home = village.names["village"]
    order = [name for name, _ in table(league)]
    place = order.index(home) + 1
    if place == 1:
        text = (f"{home} won the {league['sport']} league! The cup has been filled with something and passed round. "
                f"{order[1]} came second and have been told.")
        for p in village.living():
            p.mood += 15
    else:
        ending = "last" if place == len(order) else {2: "second", 3: "third", 4: "fourth", 5: "fifth"}[place]
        text = f"The {league['sport']} season is over. {order[0]} won the league. {home} came {ending}, and blame the pitch."
    if league["tally"]:
        best = max(league["tally"], key=league["tally"].get)
        unit = ("run" if league["sport"] == "cricket" else "goal") + "s" * (league["tally"][best] != 1)
        text += f" {village.people[best].name} was top scorer, with {league['tally'][best]} {unit}."
    village.tell(text, "sport", 9 if place == 1 else 8)


# What everybody else is like to play against. The names are words.RIVALS.
ABOUT = {"Nether Grumbling": "They appeal for everything, including the tea.", "Upper Muttering": "They’ve got a new pavilion, and will tell you what it cost.", "Great Huffing": "They have to sit down every so often, and so does the umpire.",
         "Long Sulking": "If they’re losing, they go very quiet. If they’re winning, they go very quiet.", "Much Fretting": "They bring eleven players, nine coats, and a man whose job is the sky.", "Little Bickering": "They’re all related, and it’s mostly about a will.",
         "Old Scowling": "Nobody in the team is under sixty, and nobody has ever got past them.", "Lower Tutting": "They don’t cheat. They only sigh, just as you’re about to do something.", "Moping-in-the-Marsh": "They’re used to playing up to the knee. A dry field puts them right off.",
         "Wrangle St Mary": "They’ve read the rules, and they’ve brought them."}


def next_opponent(village):
    league = current_league(village)
    return league["rivals"][league["round"] % len(league["rivals"])]


def score(home, match):
    """Ours and theirs, or None if it was called off."""
    found = re.match(re.escape(f"{home} ") + r"(\d+), " + re.escape(match["opponent"]) + r" (\d+)\.", match["result"])
    return [int(found[1]), int(found[2])] if found else None


def highlights(village, match):
    """The bits that are worth seeing again: every goal, or whoever made the most, and then everybody who was out."""
    known, reel = {p.name: p.id for p in village.living()}, []
    for row in match["card"]:
        if match["sport"] == "football" and row[2] in WAYS:
            reel.append(dict(id=known.get(row[1], ""), name=row[1], how=row[2], clock=row[0]))
        elif match["sport"] == "cricket" and row[1] in OUTS:
            reel.append(dict(id=known.get(row[0], ""), name=row[0], how=row[1], runs=row[2]))
    if match["sport"] == "cricket":
        bats = [row for row in match["card"] if type(row[2]) is int and row[0] not in ("Extras", "Total")]
        best = max(bats, key=lambda row: row[2], default=None)
        if best and best[2]:
            reel.insert(0, dict(id=known.get(best[0], ""), name=best[0], how=best[1], runs=best[2], six=True))
    return reel


def _record(teams, a, b, x, y):
    for name, mine, theirs in ((a, x, y), (b, y, x)):
        row = teams[name]
        row["played"] += 1
        row["scored"] += mine
        row["conceded"] += theirs
        key = "won" if mine > theirs else "lost" if mine < theirs else "drawn"
        row[key] += 1
        row["points"] += {"won": 3, "drawn": 1, "lost": 0}[key]


def play(village, event, there):
    """Play today's match with whoever is standing on the green."""
    league, rng, today = current_league(village), village.rng, village.today()
    opponent = event.get("opponent") or next_opponent(village)
    home = village.names["village"]
    pool = [p for p in there if 12 <= p.age(today) < 80]
    side = sorted(pool, key=lambda p: -skill(p, today) - rng.random() * 0.2)[:SIDE]
    spare = STAND_INS[:]
    rng.shuffle(spare)
    # Each player is (person or None, name, skill).
    team = [(p, p.name, skill(p, today)) for p in side] + [(None, n, 0.2) for n in spare[:SIDE - len(side)]]
    picked, before = bool(teamsheet.will_come(village)), dict(league["teams"][home])
    if picked:
        team = teamsheet.field(village, there, spare)

    match = dict(sport=league["sport"], opponent=opponent, date=f"{today:%A} {today.day} {today:%B}", card=[], notes="")
    if village.sky() == "storm":
        fate = rng.choice(["The ball was last seen going over the church.", "Both sides sheltered in the pub, and agreed on a draw at closing time.",
                           "The pitch has joined the pond.", "The tea was played for instead, and shared."])
        match["result"] = f"{home} v {opponent}: abandoned. {fate}"
        _record(league["teams"], home, opponent, 0, 0)
    elif league["sport"] == "cricket":
        _cricket(village, league, match, team, home, opponent)
    else:
        _football(village, league, match, team, home, opponent, teamsheet.eager(team) if picked else None)

    # The other four villages play each other on their own greens.
    others = [r for r in league["rivals"] if r != opponent]
    turn = league["round"] // 5 % 3
    others = [others[0]] + others[1 + turn:] + others[1:1 + turn]
    for a, b in ((others[0], others[1]), (others[2], others[3])):
        lean = league["strength"][a] - league["strength"][b]
        if league["sport"] == "cricket":
            x, y = (max(38, round(rng.gauss(112 + s * lean * 90, 26))) for s in (1, -1))
        else:
            x, y = _goals(rng, 1.4 + lean * 3), _goals(rng, 1.4 - lean * 3)
        _record(league["teams"], a, b, x, y)
    league["round"] += 1
    league["last"] = match
    league["log"] = [*league.get("log", []), dict(opponent=opponent, date=match["date"], score=score(home, match))][-30:]
    village.tell(match["result"], "sport", 5, [match_star] if (match_star := village.people.get(match.get("star"))) else [])
    if picked:
        teamsheet.write_up(village, league, match, team, opponent, before)


def _goals(rng, expected):
    """A plausible number of goals: a fair number of chances, each fairly unlikely."""
    return sum(rng.random() < max(0.02, expected / 12) for _ in range(12))


def _credit(league, person, amount):
    if person and amount:
        league["tally"][person.id] = league["tally"].get(person.id, 0) + amount


def _aftermath(village, team, star, culprit, won, opponent, blame):
    """What the match does to friendships. Winning helps. Losing needs somebody to blame."""
    players = [p for p, _, _ in team if p]
    for p in players:
        p.mood += 6 if won else -4
    if star and won:
        for p in players:
            if p is not star and village.rng.random() < 0.3:
                village.recall(p, star, 8, f"{star.first} beat {opponent} more or less single-handed")
    if culprit and not won:
        for p in players:
            if p is not culprit and ("grumpy" in p.traits or "proud" in p.traits) and village.rng.random() < 0.5:
                village.recall(p, culprit, -9, f"{culprit.first} {blame} against {opponent}")


def _football(village, league, match, team, home, opponent, eager=None):
    rng = village.rng
    strength = sum(s for _, _, s in team) / SIDE
    lean = strength - league["strength"][opponent] - 0.13
    ours, theirs = _goals(rng, 1.7 + lean * 3.5), _goals(rng, 1.4 - lean * 3.5)
    minutes = sorted(rng.sample(range(2, 91), ours))
    scorers = rng.choices(team[:10], eager or [0.2 + s * s for _, _, s in team[:10]], k=ours)
    ways = WAYS
    for minute, (person, name, _), how in zip(minutes, scorers, rng.sample(ways, len(minutes)) if ours <= len(ways) else ways * 2):
        match["card"].append([f"{minute} min", name, how])
        _credit(league, person, 1)
    best = max(scorers, key=lambda t: sum(s is t for s in scorers)) if scorers else rng.choice(team)
    match["star"] = best[0].id if best[0] else ""
    ending = rng.choice(
        ["The kettle was already on.", "Hats were thrown, and mostly found again.", "The visitors' bus left early.",
         "It was all in the shin pads.", "The ducks were seen to applaud."] if ours > theirs else
        ["Honour was satisfied, just about.", "Neither side could remember who had asked for the match.",
         "Everybody agreed that the other lot had been lucky."] if ours == theirs else
        ["The walk home was short, but felt longer.", "The slope was blamed. There is no slope.",
         "The referee has been taken off the Christmas card list.", "We were the better side at tea.",
         "The sun was in everybody's eyes, including the back of their heads."])
    match["result"] = f"{home} {ours}, {opponent} {theirs}. {ending}"
    keeper = team[10] if len(team) > 10 else team[-1]
    match["notes"] = f"{keeper[1][0].upper() + keeper[1][1:]} was in goal, and " + (
        "had nothing to do, and did it well." if theirs == 0 else "did not wish to discuss it." if theirs > 2 else "saw at least one of them clearly.")
    _record(league["teams"], home, opponent, ours, theirs)
    _aftermath(village, team, best[0], keeper[0], ours > theirs, opponent, f"let in {theirs}" if theirs > 1 else "stood in goal eating a pie")


def _cricket(village, league, match, team, home, opponent):
    """Twenty overs, one ball at a time."""
    rng = village.rng
    bowling = league["strength"][opponent]
    outs = OUTS[:]
    rng.shuffle(outs)
    card = [[name, "did not bat", 0, person] for person, name, _ in team]
    striker, other, following, wickets, balls, extras = 0, 1, 2, 0, 0, rng.randint(2, 14)
    card[0][1] = card[1][1] = "not out"
    while balls < 120 and wickets < 10:
        balls += 1
        ability = team[striker][2]
        if rng.random() < 0.035 + 0.075 * bowling * (1.25 - ability):
            card[striker][1] = outs[wickets % len(outs)]
            wickets += 1
            if following < SIDE:
                striker, following = following, following + 1
                card[striker][1] = "not out"
            continue
        runs = rng.choices([0, 1, 2, 3, 4, 6], [52 - 22 * ability, 28, 7, 1, 4 + 9 * ability, 0.5 + 3 * ability])[0]
        card[striker][2] += runs
        if (runs % 2) != (balls % 6 == 0):
            striker, other = other, striker
    total = extras + sum(row[2] for row in card)
    theirs = max(29, round(rng.gauss(119 + bowling * 60 - sum(s for _, _, s in team) * 2.2, 24)))
    for _, _, runs, person in card:
        _credit(league, person, runs)
    match["card"] = [[name, how, "" if how == "did not bat" else runs] for name, how, runs, _ in card]
    match["card"].append(["Extras", "mostly the dog", extras])
    match["card"].append(["Total", f"for {wickets}" if wickets < 10 else "all out", total])
    best = max(card, key=lambda r: r[2])
    ducks = [r for r in card if r[2] == 0 and r[1] not in ("did not bat", "not out")]
    match["star"] = best[3].id if best[3] else ""
    if total > theirs:
        verdict = f"{home} won by {total - theirs} run{'s' if total - theirs > 1 else ''}."
    elif total < theirs:
        verdict = f"{opponent} won, " + rng.choice(["and had two helpings of tea.", "and were insufferably nice about it.",
                                                     "with a bat that wants looking into.", "and took the good biscuits."])
    else:
        verdict = "A tie, which pleased nobody and offended nobody."
    top = best[0][0].upper() + best[0][1:]
    match["result"] = f"{home} {total}, {opponent} {theirs}. {verdict} {top} made {best[2]}."
    match["notes"] = f"Out for nought: {', '.join(r[0] for r in ducks)}." if ducks else "Nobody was out for nought, which is a club record."
    _record(league["teams"], home, opponent, total, theirs)
    _aftermath(village, team, best[3], ducks[0][3] if ducks else None, total > theirs, opponent, "was out for nought")
