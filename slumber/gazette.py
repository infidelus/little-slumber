"""
The Gazette: a weekly newspaper, written by the village about itself.
"""
from . import almanac, captions, desk, gossip, problems, sport, stranger, wildlife, words

DAY = 1440

HEADLINES = {
    "romance": ["WEDDING BELLS", "LOVE IN THE LANES", "HATS TO BE WORN"],
    "farewell": ["A SAD FAREWELL", "THE VILLAGE REMEMBERS"],
    "birth": ["IT'S A BABY", "POPULATION RISES BY ONE"],
    "mystery": ["THIEF AT LARGE", "SHOCK THEFT ROCKS VILLAGE", "WHERE HAS IT GONE?"],
    "event": ["A GOOD TIME HAD BY MOST", "CROWDS FLOCK", "RECORD TURNOUT, SAY ORGANISERS"],
    "feud": ["HARSH WORDS EXCHANGED", "PEACE TALKS COLLAPSE", "THEY ARE NOT SPEAKING"],
    "friendship": ["HANDS SHAKEN", "CORDIALITY BREAKS OUT"],
    "departure": ["GONE AWAY", "ONE FEWER FOR BRIDGE", "A HOUSE STANDS EMPTY"],
    "arrival": ["NEW FACES", "REMOVAL VAN SEEN"],
    "gossip": ["RUMOUR DENIED", "'I NEVER DID,' SAYS LOCAL"],
    "incident": ["INCIDENT IN VILLAGE", "'IT COULD HAVE BEEN WORSE'", "WITNESSES SPEAK"],
    "birthday": ["MANY HAPPY RETURNS"],
    "village": ["ALL CHANGE"],
    "christmas": ["GOODWILL TO MOST", "IT'S THE THOUGHT THAT COUNTS", "PEACE ON EARTH, MOSTLY"],
    "ghost": ["A DISTURBED NIGHT", "CHURCHYARD STIRS", "SPIRITS LOW, THEN HIGH", "WHO WAS THAT?"],
    "resident": ["NEWCOMER SPEAKS", "WORDS EXCHANGED", "A CONVERSATION TOOK PLACE"],
    "quiz": ["QUIZ SHOCK", "PENCILS DOWN", "THE ANSWER WAS HADDOCK"],
    "postcard": ["NEWS FROM ABROAD", "WISH YOU WERE HERE", "POSTIE READS CARD"],
    "visitor": ["VISITOR LANDS", "RELATIONS WITH ABROAD", "THE BUS WAS ON TIME", "THEY CAME, THEY SAW, THEY HAD A BUN"],
    "panto": ["OH YES IT WAS", "CURTAIN UP", "IT'S BEHIND YOU", "NOISES HEARD FROM HALL"],
    "cat": ["CAT AMONG THE PIGEONS", "THE FUR FLIES", "ONE CAT, MANY DINNERS"],
    "council": ["COUNCIL IN UPROAR, POLITELY", "HANDS WERE RAISED", "ANY OTHER BUSINESS", "THE AYES, THE NOES AND THE BISCUITS"],
    "fishing": ["THE ONE THAT DID NOT GET AWAY", "RIVER GIVES SOMETHING UP", "OUR ANGLING CORRESPONDENT WRITES"],
    "annual": ["THE YEAR IN FULL", "WE LOOK BACK, WITH SOME REGRET"],
    "veg": ["GROWING CONCERN", "WEIGHT OF EXPECTATION", "TROUBLE AT THE ALLOTMENTS", "SCALES BROUGHT OUT"],
    "stranger": ["WHO IS IT?", "THE ROOM ABOVE THE PUB", "A STRANGER AMONG US", "QUESTIONS ARE ASKED"],
    "nature": ["NATURE STIRS", "SEEN IN THE HEDGEROW"],
    "sport": ["FROM THE GREEN", "FULL TIME", "OUR SPORTS CORRESPONDENT WRITES"],
    "tea": ["TEA IS TAKEN", "TABLE FOR TWO"],
    "tune": ["STOP THAT HUMMING", "WHO STARTED IT?", "DUM DUM DE DUM", "A TUNE TOO FAR"],
    "beast": ["WHAT IS IT?", "THE BEAST: HOW BIG NOW?", "LOCK UP YOUR SARDINES", "'IT LOOKED AT ME'"],
    "pie": ["MYSTERY PIE", "WHO BAKED IT?"],
}
SKY_WORDS = dict(clear="bright", cloud="grey", drizzle="drizzle", rain="rain", storm="storms", fog="fog",
                 snow="snow", wind="a stiff wind")


def make_issue(village):
    """Gather up the last seven days and turn them into a front page and some small print."""
    rng = village.rng
    since = village.minute - 7 * DAY
    week = [line for line in village.chronicle if line["t"] >= since and line["kind"] != "paper"]
    people = village.people
    # Best stories first, newest first among equals.
    news = sorted((l for l in week if l["weight"] >= 4), key=lambda l: (-l["weight"], -l["t"]))
    lead = news[0] if news else dict(text="Nothing happened this week. Residents are advised to remain calm.",
                                     kind="village", t=village.minute)
    used_heads, articles, kinds = set(), [], {}
    chosen, photo = desk.front_page(village)                    # somebody else may have been at the desk
    for line, head in chosen:
        kinds[line["kind"]] = kinds.get(line["kind"], 0) + 1
        used_heads.add(head)
        articles.append(dict(head=head, text=line["text"], when=f"{village.date_of(line['t']):%A}", quote=_quote(village, line)))
    for line in [l for l in [lead] + news[1:] if l not in [c for c, _ in chosen]]:
        if kinds.get(line["kind"], 0) >= 2 or len(articles) >= 7:
            continue
        kinds[line["kind"]] = kinds.get(line["kind"], 0) + 1
        options = [h for h in HEADLINES.get(line["kind"], ["NEWS"]) if h not in used_heads]
        head = rng.choice(options or ["ALSO THIS WEEK"])
        used_heads.add(head)
        articles.append(dict(head=head, text=line["text"], when=f"{village.date_of(line['t']):%A}",
                             quote=_quote(village, line)))

    rumours, corrections = [], []
    for story in village.stories:
        if story["t"] < since:
            continue
        version = story["versions"][gossip.wildest(story)]      # accuracy has never sold a newspaper
        if gossip.how_wrong(version) >= 2 or version["who"] != story["who"]:
            rumours.append((gossip.how_wrong(version), gossip.wording(people, version), story))
    rumours.sort(key=lambda r: -r[0])
    overheard = [f"They are saying that {text}." for _, text, _ in rumours[:3]]
    for _, text, story in rumours[3:5]:
        if story.get("invented"):
            corrections.append(f"We may have suggested that {text}. We now understand that nothing of the kind took place.")
            continue
        truth = gossip.wording(people, story["versions"][0])
        corrections.append(f"We may have suggested that {text}. In fact {truth}. We are happy to make this clear.")

    adults = [p for p in village.living() if village.is_adult(p)]
    grumblers = [p for p in adults if "grumpy" in p.traits or "proud" in p.traits] or adults
    letters = []
    stories = [s for s in village.stories if s["t"] >= since and not s.get("invented")]
    writers = rng.sample(grumblers, min(2, len(grumblers)))
    openings = rng.sample(words.LETTERS, len(writers))
    for writer, opening in zip(writers, openings):
        about = [s for s in stories if s["who"] != writer.id]
        if about:
            fact = gossip.wording(people, rng.choice(about)["versions"][0])
            letters.append(opening.format(fact=fact, name=writer.name))
        elif not letters:
            letters.append(words.FALLBACK_LETTER.format(name=writer.name))
    ads = [ad.format(name=rng.choice(adults).name, pub=village.names["pub"])
           for ad in rng.sample(words.SMALL_ADS, 4)]

    today = village.today()
    ahead = []
    for i in range(7):
        day = today + almanac.timedelta(days=i)
        for event in almanac.events_on(day):
            if event["grand"] or event["key"] in ("sport", "quiz", "service", "supper"):
                place = village.place_name(event["place"])
                where = "" if place in event["name"] else f", {place}"
                ahead.append(f"{day:%A} {village.clock(event['start'])}: {event['name']}{where}")
    for wedding in village.weddings:
        a, b = (people[i] for i in wedding["pair"])
        day = almanac.date.fromisoformat(wedding["date"])
        ahead.append(f"{day.day} {day:%B}: the wedding of {a.name} and {b.name}")
    temps = [d["temp"] for d in village.almanac_log[-7:]] or [village.weather["temp"]]
    skies = [SKY_WORDS[d["pm"]] for d in village.almanac_log[-7:]] or ["weather"]
    common = max(skies, key=skies.count)           # if two are equal, whichever came first
    vicar = next((p.name for p in adults if p.job == "vicar"), "the churchwarden")
    return dict(
        number=village.new_id("issue"), date=f"{today:%A} {today.day} {today:%B %Y}", t=village.minute,
        title=f"The {village.names['village']} Gazette", articles=articles, overheard=overheard,
        corrections=corrections, letters=letters, ads=ads, ahead=ahead[:7],
        match=village.league["last"] if village.league else None,
        league=[[name, r["played"], r["won"], r["drawn"], r["lost"], r["points"]]
                for name, r in sport.table(village.league)] if village.league and village.league["round"] else [],
        sport=[text for t, text in village.scores.values() if t >= since],
        weather=f"The week was mostly {common}, between {min(temps)}\u00b0 and {max(temps)}\u00b0. "
                f"Tomorrow: {SKY_WORDS[village.tomorrow['am']]}, {village.tomorrow['temp']}\u00b0. "
                f"The Gazette accepts no responsibility.",
        stranger=_opinion_poll(village),
        nature=wildlife.notes(village, since), problems=problems.in_the_paper(village, since), captions=captions.in_the_paper(village, since),
        photo=photo, sales=desk.on_sale(village, chosen) if chosen else None,
        thought=[rng.choice(words.THOUGHTS), vicar])


def _opinion_poll(village):
    visit = stranger.current(village)
    if not visit:
        return []
    poll = stranger.theories(village, visit)[:5]
    if not poll:
        return ["Nobody has a theory about the stranger yet. This will not last."]
    lines = [f"We asked who the stranger is. {n} {'of you say' if n > 1 else 'reader says'} {name}." if i == 0 else
             f"{name[0].upper()}{name[1:]}: {n}." for i, (name, n) in enumerate(poll)]
    return lines + ["The stranger was asked to comment, and ordered the soup."]


def _quote(village, line):
    """A bystander's opinion, coloured by whether they like the person concerned."""
    rng = village.rng
    subject = next((village.people[i] for i in line["who"]), None) if line.get("who") else None
    others = [p for p in village.living() if village.is_adult(p) and p.id not in line.get("who", [])]
    if not subject or not others or rng.random() < 0.25:
        return None
    speaker = rng.choice(others)
    if line["kind"] == "stranger":
        return [rng.choice(["I make a point of not asking. So I asked", "Lovely manners. That's how you can tell",
                            "They tipped. I didn't like it", "I don't hold with luggage"]), speaker.name]
    fondness = speaker.relations.get(subject.id, 0)
    if line["kind"] == "farewell":
        text = f"We shall miss {subject.them}. The bench looks very long"
    elif line["kind"] == "mystery":
        text = rng.choice(["I have started locking my shed", "I was in bed, before you ask",
                           "It's always the quiet ones, and we have a lot of quiet ones"])
    elif fondness > 15:
        text = rng.choice([f"I've always said {subject.first} was a marvel", f"Good for {subject.first}, I say",
                           f"It couldn't happen to a nicer person", f"I only wish I had been there to help"])
    elif fondness < -10:
        text = rng.choice([f"Typical {subject.first}", "I am saying nothing. But I am saying it loudly",
                           "I'm not surprised, and you may print that", f"I'd like to hear {subject.first} explain it"])
    else:
        text = rng.choice(["I had my back to it at the time", "You don't expect it here, do you",
                           "I thought it was a Tuesday", "Is this going to be in the paper?"])
    return [text, speaker.name]
