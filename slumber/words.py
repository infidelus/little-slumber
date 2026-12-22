"""
All the words the village is made from.

This is the easiest file to play with. Add a surname, a hobby or a new piece
of gossip here, start a new village (python3 village.py --new), and it will
turn up in the game sooner or later.
"""

VILLAGE_FIRST = ["Little", "Nether", "Upper", "Great", "Much", "Lower", "Old", "Long"]
VILLAGE_SECOND = ["Slumber", "Dozing", "Nodding", "Snoring", "Yawning", "Napping",
                  "Drowse", "Pillow", "Kipping", "Bolster", "Eiderdown", "Dawdle"]
RIVERS = ["Doze", "Trickle", "Dribble", "Mumble", "Amble", "Lull", "Wend", "Murmur"]
PUBS = ["The Drowsy Badger", "The Dog & Bucket", "The Lost Marrow", "The Quiet Woman's Brother",
        "The Reluctant Swan", "The Three-Legged Mare", "The Bishop's Elbow", "The Sleeping Fox"]
SAINTS = ["St Swithin's", "St Mildred's", "St Cuthbert's", "St Werburgh's", "St Osyth's", "St Botolph's"]

FEMALE = ["Agnes", "Beryl", "Cynthia", "Doreen", "Edith", "Florence", "Gwen", "Hilda", "Iris",
          "Joan", "Kathleen", "Lavinia", "Maureen", "Nora", "Olive", "Pamela", "Queenie", "Rosemary",
          "Sheila", "Thelma", "Una", "Vera", "Winifred", "Yvonne", "Bridget", "Clementine", "Dot",
          "Enid", "Freda", "Harriet", "Ivy", "Marjorie", "Priya", "Amina", "Mei", "Zofia", "Grace",
          "Tamsin", "Bronwen", "Morag", "Philippa", "Sandra"]
MALE = ["Albert", "Bernard", "Cyril", "Desmond", "Ernest", "Frank", "Geoffrey", "Harold", "Ivor",
        "Jack", "Kenneth", "Leonard", "Maurice", "Norman", "Oswald", "Percy", "Quentin", "Reginald",
        "Stanley", "Trevor", "Victor", "Wilfred", "Arthur", "Barnaby", "Clive", "Douglas", "Eric",
        "Fergus", "Gareth", "Humphrey", "Raj", "Samir", "Tomasz", "Kwame", "Nigel", "Roger", "Hamish",
        "Dafydd", "Rupert", "Sidney", "Walter", "Colin"]
YOUNG_FEMALE = ["Poppy", "Daisy", "Elsie", "Molly", "Tilly", "Matilda", "Robyn", "Nell", "Anya",
                "Leila", "Bea", "Wren", "Martha", "Orla", "Peggy", "Hattie"]
YOUNG_MALE = ["Alfie", "Archie", "Billy", "Charlie", "Dexter", "Finn", "George", "Rohan", "Jasper",
              "Kit", "Monty", "Ned", "Oscar", "Rafi", "Stanley", "Wilf"]
SURNAMES = ["Applegarth", "Bickerstaff", "Crumb", "Dimmock", "Entwistle", "Fothergill", "Grubb",
            "Higginbottom", "Inchbald", "Jellicoe", "Kettlewell", "Larkin", "Mudge", "Nettleship",
            "Oakapple", "Pettigrew", "Quill", "Ramsbottom", "Sidebottom", "Thistlewood", "Underhill",
            "Vickery", "Wigglesworth", "Yelland", "Bramble", "Clutterbuck", "Pocock", "Snodgrass",
            "Tiptree", "Winterbottom", "Gathercole", "Patel", "Okafor", "Kowalski", "Chaudhry",
            "Penhaligon", "MacAskill", "Bevan", "Rushworth", "Trubshaw"]
COTTAGES = ["Rose", "Ivy", "Honeysuckle", "Wisteria", "Pear Tree", "Duck", "Thimble", "Bramble",
            "Candle", "Magpie", "Owl", "Lavender", "Kettle", "Crooked", "Toad", "Damson", "Bluebell",
            "Hedgehog", "Teapot", "Larkspur", "Foxglove", "Wren", "Button", "Marrow", "Mole End"]
DOGS = ["Biscuit", "Major", "Gladys", "Pickles", "Brigadier", "Crumpet", "Sir Barksalot", "Nelson",
        "Mr Tibbs", "Bramble", "Gravy", "Monica"]
CATS = ["Marmalade", "Tiddles", "Chairman Miaow", "Ptolemy", "Mrs Whiskers", "Sooty", "Trouble",
        "Clawdia", "Dishcloth", "The Admiral", "Mildew", "Pudding"]

TRAITS = {
    "chatty":  "never knowingly under-spoken",
    "nosy":    "takes a keen interest in other people's bins",
    "kind":    "would lend you a ladder without being asked",
    "grumpy":  "disapproves of most things and all bicycles",
    "shy":     "crosses the green to avoid small talk",
    "proud":   "has won things and will tell you which",
    "dreamy":  "often found looking at clouds",
    "tidy":    "irons tea towels",
    "daring":  "once swam to the far bank for a bet",
    "honest":  "will tell you about your new haircut",
    "early":   "up before the birds, and smug about it",
    "nightowl": "sees a good deal more of the moon than the sun",
}
# Pairs of traits that get on, and pairs that very much do not.
GOOD_PAIRS = {("chatty", "nosy"), ("kind", "shy"), ("dreamy", "dreamy"), ("tidy", "proud"),
              ("daring", "dreamy"), ("early", "early"), ("nightowl", "nightowl"), ("honest", "kind"),
              ("grumpy", "grumpy"), ("chatty", "daring"), ("kind", "chatty"), ("tidy", "early")}
BAD_PAIRS = {("chatty", "shy"), ("grumpy", "chatty"), ("proud", "honest"), ("nosy", "shy"),
             ("early", "nightowl"), ("tidy", "dreamy"), ("proud", "proud"), ("grumpy", "daring"),
             ("nosy", "grumpy")}

# hobby: (where they do it, what they are seen doing, the clue it leaves behind)
HOBBIES = {
    "vegetables":   ("allotments", "talking to the leeks", "a crumb of allotment soil"),
    "fishing":      ("bridge", "not catching anything", "a fishing float"),
    "birdwatching": ("wood", "watching a chaffinch", "a page of bird sketches"),
    "bell-ringing": ("church", "practising the bells", "a tuft of bell-rope wool"),
    "darts":        ("pub", "aiming for double top", "a dart flight"),
    "painting":     ("green", "painting the pond again", "a smear of cobalt blue paint"),
    "knitting":     ("home", "knitting something long", "a strand of mustard wool"),
    "baking":       ("home", "attempting a sponge", "a dusting of icing sugar"),
    "model trains": ("home", "running the 4.15 to Paddington", "a very small signal box"),
    "metal detecting": ("field", "finding another ring-pull", "a polished ring-pull"),
    "poetry":       ("pond", "looking for a rhyme for 'duckweed'", "a crumpled half-rhyme"),
    "cribbage":     ("pub", "arguing about cribbage", "a cribbage peg"),
}

COATS = {"red": "#b8412f", "green": "#4d7a45", "blue": "#3d6690", "mustard": "#c99a2e",
         "plum": "#79446b", "grey": "#77797d"}
HEIGHTS = ["short", "middling", "tall"]
HATS = ["a flat cap", "a bobble hat", "no hat at all", "a straw hat"]

# ---------------------------------------------------------------------------
# Incidents: the small true things that gossip grows from.
#
# "did" and "thing" are ladders. The truth is the FIRST rung. Every so often
# somebody retelling the story climbs one rung higher.
#
#   needs: optional conditions - season, weather, place, trait, adult
#   mood:  how the person it happened to feels about it
# ---------------------------------------------------------------------------
INCIDENTS = [
    dict(key="pond", where="pond", did=["stepped in", "fell in", "had to be pulled out of", "was very nearly lost for ever in"],
         thing=["the edge of the pond", "the pond", "the deep end of the pond", "the pond, which turns out to be bottomless"], mood=-12),
    dict(key="marrow", where="allotments", needs=dict(season=["summer", "autumn"]),
         did=["grew", "grew", "was seen wheeling", "is being investigated over"],
         thing=["a fairly large marrow", "an enormous marrow", "a marrow the size of a pig", "a marrow with its own postcode"], mood=15),
    dict(key="sprouts", where="allotments", needs=dict(season=["winter"]),
         did=["picked", "hoarded", "cornered the market in", "is holding the village to ransom over"],
         thing=["a good many sprouts", "a barrowful of sprouts", "every sprout in the parish", "the county's entire sprout supply"], mood=8),
    dict(key="swan", where="bridge", did=["was hissed at by", "was chased by", "wrestled", "has sworn a blood oath against"],
         thing=["a swan", "a large swan", "three swans", "the swans, all of them, collectively"], mood=-9),
    dict(key="scone", where="home", did=["burnt", "set fire to", "evacuated the cottage because of", "was visited by two fire engines over"],
         thing=["a tray of scones", "four trays of scones", "the oven", "most of the kitchen"], mood=-8),
    dict(key="hat", where="green", needs=dict(weather=["wind", "storm"]),
         did=["lost", "chased", "pursued for a mile", "was dragged across a field by"],
         thing=["a hat in the wind", "a hat across the green", "a hat as far as the main road", "a hat, which has since been seen in Wales"], mood=-5),
    dict(key="ghost", where="church", did=["saw", "saw", "spoke to", "has agreed to sell a lawnmower to"],
         thing=["an owl in the churchyard", "something pale in the churchyard", "a ghost in the churchyard", "the headless rector of 1642"], mood=-4),
    dict(key="letter", where="shop", did=["received", "received", "wept over", "has been summoned to London by"],
         thing=["a letter with a foreign stamp", "a letter from abroad", "a letter from a duke", "a letter bearing the royal seal"], mood=10),
    dict(key="darts", where="pub", needs=dict(adult=True), did=["won", "won", "cleaned up at", "has turned professional after"],
         thing=["a game of darts", "nine games of darts in a row", "the darts while blindfolded", "the darts from the car park"], mood=14),
    dict(key="singing", where="pub", needs=dict(adult=True), did=["hummed", "sang", "sang all eleven verses of", "had to be carried out still singing"],
         thing=["a bit of a sea shanty", "a sea shanty", "an extremely rude sea shanty", "a sea shanty that made the landlord cry"], mood=6),
    dict(key="ladder", where="home", needs=dict(adult=True), did=["wobbled on", "got stuck up", "spent the night up", "is now officially resident up"],
         thing=["a ladder", "a ladder", "the roof", "the church steeple"], mood=-7),
    dict(key="parcel", where="shop", did=["collected", "collected", "smuggled out", "needed four people to lift"],
         thing=["a brown paper parcel", "a parcel that rattled", "a parcel that was ticking", "a parcel that was definitely breathing"], mood=5),
    dict(key="goose", where="field", did=["was looked at by", "was followed home by", "has been adopted by", "takes orders from"],
         thing=["a goose", "a goose", "a goose called Kevin", "a goose with political ambitions"], mood=3),
    dict(key="coin", where="field", did=["dug up", "dug up", "unearthed", "is being very cagey about"],
         thing=["an old penny", "a Roman coin", "a pot of Roman gold", "the lost crown of King John"], mood=16),
    dict(key="bicycle", where="green", did=["fell off", "crashed", "was thrown clear of", "is wanted in connection with"],
         thing=["a bicycle", "a bicycle into the hedge", "a speeding bicycle", "a six-bicycle pile-up"], mood=-10),
    dict(key="snowman", where="green", needs=dict(weather=["snow"]), did=["built", "built", "is feuding with", "has been left everything in the will of"],
         thing=["a snowman", "a snowman that looks like the vicar", "a snowman twelve feet high", "a snowman people say moves at night"], mood=14),
    dict(key="ice", where="pond", needs=dict(cold=True), did=["slipped on", "skated across", "performed a triple jump on", "has been scouted by the Olympics for"],
         thing=["a patch of ice", "the frozen pond", "the frozen pond in slippers", "the frozen pond, with ribbons"], mood=-3),
    dict(key="biscuit", where="hall", did=["took", "took", "was caught pocketing", "runs an organised ring dealing in"],
         thing=["two biscuits at once", "the last custard cream", "the hall's whole biscuit tin", "stolen biscuits across three counties"], mood=4),
    dict(key="hedge", where="home", needs=dict(adult=True, season=["spring", "summer", "autumn"]),
         did=["trimmed", "went rather too far with", "massacred", "faces prosecution over"],
         thing=["the front hedge", "next door's hedge", "a hedge planted by Queen Anne", "a hedge of outstanding natural beauty"], mood=2),
    dict(key="sermon", where="church", did=["nodded off during", "snored through", "talked in their sleep during", "confessed to everything during"],
         thing=["the notices", "the sermon", "the whole service", "a christening"], mood=-3),
    dict(key="bees", where="allotments", needs=dict(season=["spring", "summer"]), did=["was stung by", "ran from", "was carried off by", "now lives among"],
         thing=["a bee", "several bees", "a swarm of bees", "the bees, as one of their own"], mood=-9),
    dict(key="kettle", where="hall", did=["dropped", "broke", "threw", "is no longer insured to be near"],
         thing=["the hall teapot", "the hall's best teapot", "the hall teapot at the wall", "crockery of any kind"], mood=-8),
    dict(key="fox", where="wood", did=["met", "was outstared by", "lost a sandwich to", "has gone into business with"],
         thing=["a fox", "a fox", "a pack of foxes", "a fox in a waistcoat"], mood=6),
    dict(key="crossword", where="home", needs=dict(adult=True), did=["finished", "finished", "cracked", "has been approached by MI5 about"],
         thing=["the crossword", "the crossword in ink", "the crossword in four minutes", "the crossword, which was in code"], mood=11),
    dict(key="loaf", where="bakery", did=["bought", "bought", "fought a pensioner for", "remortgaged the cottage for"],
         thing=["the last loaf", "the last three loaves", "the last loaf", "an artisan sourdough"], mood=5),
]

# Little flourishes that get stuck to the end of a story and never come off.
FLOURISHES = [
    "and not for the first time", "in broad daylight", "wearing only slippers",
    "while the vicar looked on", "and laughed about it", "and there may be photographs",
    "which explains the smell", "and the council has been informed", "on a Sunday, too",
    "for money", "and it runs in the family", "and nobody has seen the cat since",
    "just like in 1974", "and that's only what they admit to", "with a trifle",
    "in front of the children", "and somebody from the BBC rang",
]

# Things that go missing, where from, and the usual sort of reason.
LOOT = [
    ("the vicar's bicycle clips", "church"), ("the church's second-best candlestick", "church"),
    ("the pub's dartboard", "pub"), ("the landlord's lucky tankard", "pub"),
    ("the shop's prize-winning cheese", "shop"), ("the big jar of humbugs", "shop"),
    ("the school skeleton, Mr Bones", "school"), ("the school tortoise", "school"),
    ("the hall tea urn", "hall"), ("the hall's portrait of the Queen Mother", "hall"),
    ("the baker's sourdough starter, Clint", "bakery"), ("the wedding-cake topper from the bakery window", "bakery"),
    ("the doctor's comfortable chair", "surgery"), ("the surgery's 1987 copy of Country Life", "surgery"),
    ("the largest pumpkin in the parish", "allotments"), ("the scarecrow's trousers", "farm"),
]
MOTIVES = [
    "They only meant to borrow it, and then it got awkward.",
    "They wanted to see whether anyone would notice.",
    "They said it looked lonely.",
    "It was a bet, and they won it, and they regret nothing.",
    "They were going to mend it as a surprise.",
    "They maintain it was promised to their grandmother in 1931.",
    "They had been sleepwalking, or so they say.",
    "They couldn't bear the way it was being looked after.",
]

SMALL_ADS = [
    "FOR SALE: one trombone, or will swap for silence. Apply {name}.",
    "WANTED: matching left wellington. Size nine. No time-wasters. {name}.",
    "LOST: sense of proportion, somewhere between the {pub} and home. {name}.",
    "FREE to good home: courgettes. Please. {name}, any time, day or night.",
    "LESSONS in the spoons. Beginners pitied. {name}.",
    "FOUND: one glove. Will the owner please stop dropping them. {name}.",
    "FOR SALE: exercise bicycle, as new, extremely as new. {name}.",
    "PIANO TUNED, or at any rate discouraged. {name}.",
    "SWAP: 400 jam jars for an explanation of why I have 400 jam jars. {name}.",
    "WANTED: fourth for bridge. Previous fourth no longer speaking to us. {name}.",
    "LADDER for hire. Return it this time, you know who you are. {name}.",
    "FOR SALE: wedding dress, worn once by mistake. {name}.",
    "GHOSTS removed, chimneys swept. Same brush. {name}.",
    "KNITTED goods to order. Allow nine years. {name}.",
]
THOUGHTS = [
    "A closed gate is only an open gate that somebody has thought about.",
    "Be kind to the grumpy. They got up early to be like that.",
    "He who borrows a ladder must one day come down.",
    "The early bird catches the worm, but nobody ever asks the worm what it was doing up.",
    "A shared biscuit is half a biscuit, but twice the conversation.",
    "Do not count another man's leeks.",
    "The river is never in a hurry, and it has never once been late.",
    "Let him who has never reversed into the lychgate cast the first stone.",
    "Rain falls on the just and the unjust, but the unjust usually have the just's umbrella.",
]
LETTERS = [
    ("Sir - I see that {fact}. In my day this would not have been possible, as we did not have the time. Yours, {name}."),
    ("Sir - Much has been made of the fact that {fact}. May I be the first to say that I saw it coming. Yours in sorrow, {name}."),
    ("Sir - Is it true that {fact}? If so, I should like it to stop. If not, I should like to know who told me. Yours etc., {name}."),
    ("Sir - Now that {fact}, can we please return to the matter of the bins? Yours, for the ninth time, {name}."),
]
FALLBACK_LETTER = "Sir - Nothing whatever has happened this week and I should like to thank everyone responsible. Yours, {name}."
