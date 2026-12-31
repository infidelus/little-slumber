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
# Where the young go when they leave, and what they say they are going for.
LEAVING = ["to university, to read Geology", "to university, to read whatever was left", "to London, to be discovered",
           "to sea, or at least to Grimsby", "to art college, with a very large folder", "travelling, with a very small rucksack",
           "to join a band", "to agricultural college, to learn what they had been doing wrong", "to Leeds, for reasons of love",
           "to train as a chef, which came as a surprise to anybody who had eaten there"]
MOVING_AWAY = ["to be nearer the grandchildren", "to somewhere with a cinema", "to Norfolk, which is flatter",
               "after a disagreement with the hot water", "to open a tea room in Whitby", "for a quieter life, if such a thing exists"]

# What people write on postcards once they have gone.
WISH_YOU_WERE_HERE = [
    "There are eleven kinds of bread here and nobody to discuss them with.", "I have seen a lift. I took the stairs.",
    "The ducks here are not the same.", "Everybody is very busy. I have not found out with what.",
    "Please tell {friend} I still have the casserole dish.", "The neighbours keep themselves to themselves. It is horrible.",
    "I have been asked where I am from, and they thought I was making it up.", "It is raining, but not properly.",
    "Has anybody fallen in the pond? Nobody tells me anything.", "I told them about {friend}. They want to meet {friend}.",
    "They have a bus every ten minutes. I don't know where they are all going.", "Tell {friend} I was right about the hedge.",
]
# Visits between villages (see visiting.py).
BAGS = ["The suitcase needed sitting on.", "There was a flask, a map, and a second flask.", "It is forty minutes by bus, so nobody expects to see them again.",
        "The whole lane came out to offer advice."]
ROOM_ABOVE_THE_PUB = ["The good towels have been put out.", "The landlord has hidden the bucket.", "Eleven people happened to be passing at the time.",
                      "A bed has been aired, and an opinion of the bus company sought."]
HEARD_ABOUT_ELSEWHERE = ["said that sort of thing would never happen here.", "asked for it to be repeated, slowly.", "is thinking of moving there.",
                         "said that explained a great deal.", "had heard it was worse than that."]
WAVED_OFF = ["was still waving some time after the bus had gone.", "handed over a cake the size of a wheel.", "says it was only dust.",
             "got on as well, by mistake, and had to be put down at the bridge."]
HOME_AGAIN = ["There are photographs. There are a great many photographs.", "It has been compared with here, and here has won, narrowly.",
              "People are being told about their scones.", "Nobody has been able to get a word in since."]
# Codes refer to these by number, so please add new ones at the end.
SOUVENIRS = ["a tea towel of their church", "a jar of something chutney-adjacent", "a stick of rock with the wrong village through it", "one very good turnip",
             "a china duck", "a framed bus timetable", "somebody else's umbrella", "a cutting from a hedge", "a pencil that says \u2018A Present from the Bridge\u2019",
             "half a fruit cake, under protest", "a small bell", "a commemorative spoon, commemorating a spoon"]
LETTER_OPENINGS = ["Dear all, I have been to {village} and I have got back, which are the two main things.", "Dear all, {village} is very like home, but with everything in the wrong place.",
                   "Dear all, they do things differently in {village}. They put the milk in when they feel like it."]
LETTER_FRIEND = ["I was looked after by {friend}. We agreed about nearly everything, and {first} is coming to see the hedge.", "{friend} showed me round. It took nine minutes, and then {first} showed me round again.",
                 "I have made a friend in {friend}. {first} cried at the bus stop, or had something in both eyes."]
LETTER_FOE = ["I shall not be exchanging Christmas cards with {foe}. {first} knows why.", "I was civil to {foe} throughout, and I hope {first} felt it.",
              "There is a person there called {foe}. I will say no more, until I am asked."]
LETTER_CLOSINGS = ["It is for the mantelpiece, and I will not be taking questions.", "I hope nobody has touched my bins.", "Put the kettle on.", "I have missed the ducks. Ours look you in the eye."]
FAREWELLS = ["There was a sandwich for the journey, and a second one for the end of the lane.", "The whole lane waved. It took some time.",
             "Somebody is pretending to have something in their eye.", "A scarf was provided. It was August-weight, but still.",
             "The bedroom is to be left exactly as it was, except for the new sewing machine."]
LEFT_BEHIND = ["They left a forwarding address and a wardrobe that would not go down the stairs.", "The removal van got stuck at the bridge, as is traditional.",
               "They took the good gate with them, which is being talked about.", "They left eleven jars of chutney and no explanation."]
MOVED_IN = ["The curtains have been discussed.", "Nine separate people have called round with a cake.", "They own a trampoline. Nobody has said anything yet.",
            "They seem perfectly nice, which is being looked into.", "They have already been told about the damp, the bins and the goose.",
              "There is a piano. It took six people, and it is still in the garden.", "One of the boxes is ticking, and the postie has been told not to worry.", "They waved at everybody, which will wear off.", "Somebody has already lent them a ladder, to see what happens.", "They have asked where the nearest supermarket is, and nobody liked to say.", "The removal van got as far as the bridge, and thought about it for an hour."]

# ---------------------------------------------------------------------------
# Strangers (see stranger.py). "guess" follows "the stranger is".
# ---------------------------------------------------------------------------
SECRETS = {
    "critic": dict(guess="a restaurant critic", reveal="{name} writes about restaurants for a London newspaper. The {pub} "
                   "has been given four stars, and the gravy a paragraph of its own."),
    "scout": dict(guess="a television location scout", reveal="{name} finds places for television dramas. {village} was "
                  "very nearly chosen, but was felt to be \u2018a bit much\u2019."),
    "novelist": dict(guess="a crime novelist", reveal="{name} writes murder mysteries. The next is set in a village "
                     "suspiciously like this one, and {cousin} does not survive chapter two."),
    "relative": dict(guess="somebody's long-lost cousin", reveal="{name} is {cousin}'s long-lost cousin, and had been trying "
                     "to find a good moment to say so. They have the same ears."),
    "birds": dict(guess="on the trail of a rare bird", reveal="{name} had come to find a wryneck, last seen here in 1953. "
                  "It was on the pub sign the whole time."),
    "treasure": dict(guess="a treasure hunter", reveal="{name} had a map showing Roman gold under {village}. It was dug up this morning, "
                     "and is a biscuit tin, containing a button and a note saying \u2018too late\u2019."),
    "judge": dict(guess="a Best Kept Village judge", reveal="{name} is a judge for the Best Kept Village competition. "
                  "{village} came second. The matter of the goose was raised."),
    "actor": dict(guess="a famous actor in hiding", reveal="{name} is the detective in that thing on Sunday nights, and "
                  "wanted a rest from being recognised. Nobody recognised {them}, and {they} is a little hurt."),
    "ghosts": dict(guess="a ghost hunter", reveal="{name} investigates hauntings. The {pub} was found to contain "
                   "one draught, one owl, and something in the cellar that {they} would rather not put in writing."),
}
# Things some people will believe about anybody. None of these is ever true.
WILD_THEORIES = dict(spy="a spy", council="from the council", vampire="a vampire", coat="two children in one long coat",
                     tax="hiding from the tax man", king="the King, having a few days off", twin="their own identical twin")
PURPOSES = ["\u2018private\u2019", "\u2018reasons\u2019", "\u2018I would rather not say\u2019", "\u2018yes\u2019",
            "\u2018the air\u2019, crossed out, and then \u2018the food\u2019, also crossed out"]
# Each sighting: where, what they are doing, what a witness reports, and which secrets it fits.
SIGHTINGS = [
    ("green", "taking photographs", "{name} photographing the green from eleven different angles", ["scout", "judge", "novelist"]),
    ("green", "comparing an old photograph", "{name} holding up an old photograph and comparing it with the cottages", ["relative", "treasure", "scout"]),
    ("green", "measuring the grass", "{name} on hands and knees, measuring the grass with a ruler", ["judge", "scout"]),
    ("green", "pacing about", "{name} pacing across the green, counting under {their} breath", ["treasure", "scout", "actor"]),
    ("pub", "writing in a small notebook", "{name} writing in a small notebook in the pub, and covering it with an elbow", ["critic", "novelist", "judge", "ghosts"]),
    ("pub", "having three puddings", "{name} order three puddings and eat exactly one spoonful of each", ["critic", "judge"]),
    ("pub", "tasting the gravy", "{name} taste the gravy with eyes closed, and whisper to it", ["critic", "actor"]),
    ("pub", "asking about the cellar", "{name} asking whether anybody had ever gone down to the cellar and not come back", ["ghosts", "novelist", "treasure"]),
    ("pub", "studying a family tree", "{name} hiding a family tree inside a menu", ["relative", "novelist"]),
    ("churchyard", "copying a headstone", "{name} copying the names from the oldest headstones", ["relative", "novelist", "ghosts"]),
    ("churchyard", "weeping a little", "{name} weeping in the churchyard, then stopping to look at {their} watch", ["actor", "relative"]),
    ("churchyard", "tapping the ground", "{name} tapping the ground in the churchyard with a stick, and listening", ["treasure", "ghosts"]),
    ("shop", "buying dark glasses", "{name} buying dark glasses and a much larger hat", ["actor", "critic"]),
    ("shop", "buying a torch", "{name} buying a torch, a flask and nine batteries", ["ghosts", "treasure", "birds"]),
    ("shop", "reading the small print", "{name} reading the back of every jar of chutney in the shop, and nodding", ["critic", "judge", "novelist"]),
    ("shop", "turning away", "{name} turn away quickly when the shopkeeper said \u2018don't I know you?\u2019", ["actor", "relative", "critic"]),
    ("bridge", "talking to the river", "{name} on the bridge, saying the same sentence aloud in six different voices", ["actor", "novelist"]),
    ("bridge", "dropping a sack in", "{name} drop a sack of flour off the bridge and time how long it took to sink", ["novelist", "scout"]),
    ("wood", "listening", "{name} standing perfectly still in the wood, with one hand behind an ear", ["birds", "ghosts"]),
    ("wood", "up a tree", "{name} halfway up a tree with an expensive pair of binoculars", ["birds", "scout"]),
    ("pond", "lying down", "{name} lying full length beside the pond, whispering to a duck", ["birds", "actor"]),
    ("field", "walking in straight lines", "{name} walking up and down Far Field in very straight lines", ["treasure", "birds"]),
    ("pond", "looking in the reeds", "{name} up to the knees in the pond, looking for something and shushing people", ["birds", "treasure", "judge"]),
]

# ---------------------------------------------------------------------------
# Secret Santa (see christmas.py). Each gift is (what it is, what it looks like
# wrapped). People often give something to do with their own hobby.
# ---------------------------------------------------------------------------
GIFTS = {
    "vegetables": [("a prize leek", "long, and smelling of soup"), ("a sack of seed potatoes", "lumpy"), ("a jar of last year's beetroot", "round, and slightly leaking")],
    "fishing": [("a tin of maggots", "small, and moving"), ("a spare float", "tiny"), ("a framed photograph of a perch", "flat")],
    "birdwatching": [("a recording of a bittern", "flat and square"), ("a nesting box", "the shape of a nesting box"), ("half a pair of binoculars", "short and heavy")],
    "bell-ringing": [("earplugs", "very small"), ("a length of good rope", "coiled"), ("a handbell", "ringing whenever it is moved")],
    "darts": [("a dartboard signed by the giver", "round and flat"), ("three darts and a box of plasters", "sharp at one end")],
    "painting": [("a portrait of them from memory", "flat, and still wet"), ("a painting of the pond", "flat"), ("another painting of the pond", "flat")],
    "knitting": [("a scarf eleven feet long", "soft, and in two bags"), ("a hat with one ear", "soft"), ("a knitted cover for something", "soft, with holes")],
    "baking": [("a fruit cake that can be stood on", "heavy"), ("a gingerbread model of their own house", "fragile, with crumbs"), ("an attempted sponge", "sinking in the middle")],
    "model trains": [("a very small station master", "tiny"), ("a 1961 timetable", "flat and square"), ("a signal box to the correct scale", "tiny, with instructions")],
    "metal detecting": [("a mounted ring-pull", "tiny, in a large box"), ("either a Roman coin or a washer", "small and round"), ("a bucket of interesting rust", "bucket-shaped")],
    "poetry": [("a poem about their hat", "a single envelope"), ("an ode in nineteen parts", "a very thick envelope"), ("a rhyming dictionary with the good ones underlined", "book-shaped")],
    "cribbage": [("a pack of fifty-one cards", "small and square"), ("a cribbage board made from a bannister", "long and thin")],
    "anybody": [
        ("bath salts", "square, and scented through the paper"), ("a calendar of goats", "flat"), ("a candle that smells of rain", "a cylinder"),
        ("an egg timer", "ticking"), ("one glove", "soft, and rather small"), ("a book they lent the giver in March", "book-shaped"),
        ("a jigsaw of the sea", "rattling"), ("a jar of marmalade", "jar-shaped"), ("a tea towel of the Isle of Wight", "soft and flat"),
        ("slippers", "soft, and shaped like feet"), ("a new kettle", "obviously a kettle"), ("a singing fish", "humming"),
        ("a good torch", "a cylinder"), ("a pot plant", "a pot plant with a bow on"), ("a second-hand teapot", "teapot-shaped"),
        ("an opened box of the good chocolates", "light for its size"), ("a doorstop in the shape of a hen", "hen-shaped"), ("a woolly hat", "soft"),
        ("an umbrella", "nobody is fooled"), ("a book about drains", "book-shaped"), ("a biscuit tin with buttons in it", "rattling"),
        ("a photograph of the giver", "flat"), ("handkerchiefs", "small and flat"), ("a pocket watch", "small, and ticking"),
        ("a polished onion", "round"), ("a snow globe of Swindon", "round and heavy"), ("a very good cheese", "announcing itself"),
        ("a radio", "square, and quietly on"), ("a lamp shaped like a goose", "goose-shaped"), ("a voucher for a lift to the station", "a single envelope"),
    ],
}
# What people say, from dismayed to delighted.
THANKS = [
    ["You shouldn't have", "Well, there it is", "I'll put it with the others", "I don't know what to say, and I've tried", "It's certainly a present"],
    ["Very useful", "That's kind", "I had been nearly thinking of getting one", "It'll come in", "Oh! Yes. Lovely"],
    ["How did you know?", "It's perfect", "I'm not crying", "I shall never use another", "Nobody has ever got me the right thing before"],
]

# ---------------------------------------------------------------------------
# Moving in yourself (see resident.py). For each way of starting a conversation:
# who likes it, who can't bear it, and what comes of it, from bad to good.
# ---------------------------------------------------------------------------
OPENINGS = {
    "weather": dict(label="Mention the weather", did="mentioned the weather to", likes=["chatty", "dreamy", "shy"], hates=["daring"],
        replies=[["{name} said that yes, there was some.", "{name} has lost relatives to weather, it turns out."],
                 ["{name} agreed that it was.", "{name} thought it might do something later."],
                 ["{name} had been hoping somebody would bring that up. It took forty minutes.", "It turns out {name} keeps records."]]),
    "praise": dict(label="Pay a compliment", did="paid a compliment to", likes=["proud", "kind", "tidy"], hates=["grumpy", "honest"],
        replies=[["{name} asked what you were after.", "{name} said it was only an old thing, and went indoors."],
                 ["{name} said \u201cOh,\u201d and then \u201cOh\u201d again.", "{name} thanked you, warily."],
                 ["{name} went pink, and walked home the long way round so as to be seen.", "{name} told you where it came from, what it cost, and what it would cost now."]]),
    "truth": dict(label="Say exactly what you think", did="said exactly what was on everybody's mind to", likes=["honest", "daring", "grumpy"], hates=["proud", "shy", "kind"],
        replies=[["{name} will be thinking of a reply until about Thursday.", "{name} had been quite happy up to then."],
                 ["{name} said you were entitled to your opinion, in the tone people use for that.", "{name} blinked, and changed the subject to gravel."],
                 ["{name} laughed so much that a window was opened to see what it was.", "\u201cAt last,\u201d said {name}."]]),
    "news": dict(label="Ask what they've heard", did="asked for the latest from", likes=["nosy", "chatty", "early"], hates=["honest", "shy"],
        replies=[["{name} does not hold with gossip, and has told several people so.", "{name} said it was none of anybody's business, least of all yours."],
                 ["{name} looked both ways.", "{name} said they weren't one to talk, and talked."],
                 ["{name} put the kettle on and shut the window.", "{name} had been waiting all day to be asked."]]),
    "help": dict(label="Offer a hand", did="offered a hand to", likes=["kind", "tidy", "dreamy"], hates=["proud", "grumpy"],
        replies=[["{name} can manage, thank you.", "{name} asked whether it looked as though help was needed. It did, but still."],
                 ["{name} let you hold something for a while.", "{name} said to come back on Tuesday. It was not clear which."],
                 ["You were given a ladder to hold, and are now considered sound.", "{name} was so pleased that you left with half a cake."]]),
}
# How you are regarded, by the average of what everybody thinks of you.
STANDING = [(35, "The village would be lost without you, and has nearly said so."), (22, "You are thought well of, even behind your back."),
            (12, "You have been nodded at in the shop."), (5, "People know which house is yours."),
            (-2, "You are new, and it is being watched with interest."), (-999, "There has been some talk. Try offering somebody a hand.")]
NEW_DOG = ["It has already met the vicar's trousers.", "It is thought to be mostly spaniel.", "The cats have called a meeting.",
           "It answers to the name about one time in five.", "It has been introduced to the ducks, who were not impressed."]
GONE_HOME = "back to wherever it was before"

# ---------------------------------------------------------------------------
# The quiz (see quiz.py): from none right to all six.
# ---------------------------------------------------------------------------
QUIZ_VERDICTS = ["You have wandered into the wrong village.", "They let you keep the pencil.", "That is what the labrador got.",
                 "A respectable score, for a visitor.", "People have stopped lowering their voices.",
                 "You have been watching from behind a curtain, haven't you?", "The quizmaster has asked to see your notes."]
QUIZ_GOSSIP = ["It was agreed that taking part is what counts.", "Nobody knows what to make of it.", "There will be an inquiry."]

# ---------------------------------------------------------------------------
# The churchyard (see ghosts.py).
# ---------------------------------------------------------------------------
EPITAPHS = [
    "Was told about the ladder", "Not lost, but gone to Swindon", "Said it was only a cough", "I would rather be fishing",
    "Beloved by most", "At last, some peace and quiet", "It was the other mushroom", "Sorely missed by the goat",
    "Never late but once", "Gone to see about the roof", "Always knew best", "Has gone to put the kettle on", "This was not my idea",
    "The bull was in the other field after all", "Here lies a lawyer, as usual", "Resting. Do not fuss",
    "Three times runner-up", "I can still hear you",
]
# What a ghost is after: a hobby, a trait, or the oldest person here.
# Each has what the ghost says, and what the right villager did about it.
WANTS = {
    "vegetables": ("I buried my best spade and never told a soul where. I'll only tell somebody who would use it.", "was told where to dig"),
    "fishing": ("There's a pike under that bridge that owes me a hat. I need somebody patient, with a rod.", "promised to have a word with the pike"),
    "birdwatching": ("I heard a bird the morning I went, and I never knew what it was. Who'd know it if I whistled?", "said it was a blackcap"),
    "bell-ringing": ("They rang one short at my funeral. I counted. Somebody could put that right.", "went up the tower and rang the one that was missing"),
    "darts": ("I died needing double top. I don't want to talk about it. I want somebody to throw it.", "threw it, first time"),
    "painting": ("Nobody ever did my likeness. I'd sit very still. I'm good at it now.", "did a likeness, mostly in white"),
    "knitting": ("It's the cold I mind. You'd think somebody could run me up a little something.", "handed over a scarf, which stayed up by itself"),
    "baking": ("I took my recipe for seed cake with me, out of spite. I'm sorry now. Who'd make it properly?", "wrote the recipe down on a sleeve"),
    "model trains": ("I was waiting for a train when it happened. I should like to see one come in. A small one would do.", "ran the 4.15 specially"),
    "metal detecting": ("I dropped my wedding ring in the long field. I've been walking up and down it for years.", "found the ring in eleven minutes"),
    "poetry": ("They put the wrong verse on my stone. It doesn't even scan. I need somebody who minds about such things.", "came up with a better verse, and it scanned"),
    "cribbage": ("I was two pegs from winning. The board's still set up, where I am. I only want to finish the game.", "finished the game, and had the manners to lose"),
    "chatty": ("Nobody's said a word to me since the funeral. I don't mind what it's about, so long as it goes on a bit.", "talked until nearly two in the morning"),
    "nosy": ("I had a secret, and it was a good one, and nobody ever asked. Find me somebody who'd ask.", "asked, and asked again, and got all of it"),
    "kind": ("I borrowed a ladder and never took it back. I need to give it to the sort of person who'd only lend it out again.", "took the ladder, and has already lent it to somebody"),
    "grumpy": ("Everybody's so cheerful about being dead. I want somebody to be thoroughly miserable with.", "sat on the wall and disapproved of things, in company"),
    "shy": ("They all scream, or want to chat. I'd like to sit beside somebody who'd rather not say anything.", "sat there quietly, which was the whole idea"),
    "proud": ("I won a cup in my day, and nobody remembers. I want to show it to somebody who knows what a cup means.", "admired the cup, and mentioned a few others"),
    "dreamy": ("I used to know a cloud that looked like my sister. Who still looks up?", "has seen it too, and more than once"),
    "tidy": ("Look at the moss on me. I'm ashamed to be seen. Isn't there anybody left with standards?", "fetched a small brush"),
    "daring": ("I always meant to climb the church tower and never dared. I'd go, if somebody went up with me.", "went up, and came down again"),
    "honest": ("They all said it was a lovely funeral. I want somebody who'll tell me the truth about the sandwiches.", "told the truth about the sandwiches"),
    "early": ("I haven't seen a sunrise since I went. We have to be in by five. Somebody up at that hour could describe one.", "described a sunrise, with a good deal of pride"),
    "nightowl": ("It's the small hours that drag. I only want to know that somebody else is awake.", "has promised to wave from the landing"),
    "oldest": ("I want whoever has been about the longest. There's something they'd remember.", "remembered it, and laughed for some time"),
}
HAUNTED = [
    "met somebody on the path who walked through the hedge without mentioning it.",
    "said good evening to a stranger, and then noticed the lack of feet.",
    "got home very quickly, and would like the landing light left on.",
    "saw something pale by the wall, and told it the church was closed.",
    "was asked the year by somebody see-through, and did not like how the answer was taken.",
]
WRONG_PERSON = [
    "{name} came, and stood there, and was no help at all. It was the wrong person.",
    "The ghost looked {name} up and down, and shook its head. It came off, briefly.",
    "\u201cNo,\u201d said the ghost. \u201cBut thank you for coming out, {name}.\u201d",
    "{name} fainted, which was no use to anybody. Try somebody else.",
]

# The neighbours, who are all in a mood about something.
RIVALS = ["Nether Grumbling", "Upper Muttering", "Great Huffing", "Long Sulking", "Much Fretting", "Little Bickering",
          "Old Scowling", "Lower Tutting", "Moping-in-the-Marsh", "Wrangle St Mary"]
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
    dict(key="wheelie", where="green", did=["put out", "put out", "raced", "has been banned from driving"],
         thing=["the wrong bin", "the wrong bin on the wrong day", "a wheelie bin down the hill", "a wheelie bin on the public highway"], mood=-4),
    dict(key="sausage", where="shop", did=["dropped", "lost", "was pursued by six dogs over", "is wanted in three counties for"],
         thing=["a sausage", "a string of sausages", "the vicar's sausages", "the great sausage robbery"], mood=-6),
    dict(key="echo", where="bridge", did=["shouted at", "had words with", "lost an argument with", "is no longer on speaking terms with"],
         thing=["the echo under the bridge", "the echo", "an echo that answered back", "an echo that started it"], mood=5),
    dict(key="hymn", where="church", did=["sang", "sang", "kept going through", "had to be asked to stop"],
         thing=["the wrong hymn", "the wrong hymn very loudly", "a hymn nobody else knew", "a hymn with actions"], mood=-5),
    dict(key="bun", where="bakery", did=["bought", "bought", "arm-wrestled the baker for", "has put down a deposit on"],
         thing=["the last iced bun", "every iced bun in the shop", "an iced bun the size of a hat", "the world's supply of iced buns"], mood=9),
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
         did=["lost", "chased", "ran a mile after", "was dragged across a field by"],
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
    dict(key="scarf", where="home", did=["knitted", "knitted", "is still knitting", "cannot find the end of"],
         thing=["a scarf", "a nine-foot scarf", "a scarf that reaches the bus stop", "a scarf visible from space"], mood=8),
    dict(key="recipe", where="bakery", did=["asked about", "wrote down", "stole", "is selling to the French"],
         thing=["the recipe for the lardy cake", "the secret of the lardy cake", "the only copy of the lardy cake recipe", "the lardy cake, and the baker's good name"], mood=5),
    dict(key="queue", where="shop", did=["waited in", "went to the front of", "started a fight in", "has been banned for life from"],
         thing=["the queue for stamps", "the queue", "the longest queue since the Coronation", "every queue in the district"], mood=-5),
    dict(key="kite", where="green", needs=dict(weather=["wind", "clear", "cloud"], season=["spring", "summer", "autumn"]),
         did=["flew", "lost control of", "was lifted off the ground by", "was last seen over Norfolk holding"],
         thing=["a small kite", "a large kite", "a kite made from bed sheets", "a kite with a crew"], mood=9),
    dict(key="duck", where="pond", did=["fed", "befriended", "has named every one of", "is teaching close-order drill to"],
         thing=["a duck", "three ducks", "the ducks", "the ducks, who seem keen"], mood=8),
    dict(key="crumpet", where="home", did=["dropped", "slipped on", "is suing over", "will never speak again of"],
         thing=["a buttered crumpet", "a buttered crumpet", "four buttered crumpets", "the Great Crumpet Disaster"], mood=-6),
    dict(key="carolling", where="green", needs=dict(season=["winter"]), did=["practised", "practised", "was paid to stop", "set off three car alarms with"],
         thing=["the descant to a carol", "a carol in the wrong key", "'Good King Wenceslas'", "the high bit in 'O Holy Night'"], mood=7),
    dict(key="puddle", where="green", needs=dict(weather=["rain", "drizzle", "storm"]), did=["trod in", "misjudged", "vanished into", "was rescued by helicopter from"],
         thing=["a puddle", "a deep puddle", "a puddle with a current", "what the council insists is a puddle"], mood=-7),
    dict(key="fogged", where="bridge", needs=dict(weather=["fog"]), did=["said good morning to", "had a long chat with", "proposed marriage to", "is now engaged to"],
         thing=["a post, in the fog", "a post, mistaking it for the doctor", "the bridge", "a passing cow"], mood=-2),
    dict(key="conker", where="wood", needs=dict(season=["autumn"]), did=["found", "polished", "baked, pickled and varnished", "defeated all comers with"],
         thing=["a good conker", "a magnificent conker", "a conker of banned dimensions", "a conker now held by the police"], mood=11),
    dict(key="mushroom", where="wood", needs=dict(season=["autumn"]), did=["picked", "ate", "had a vision after eating", "speaks fluent Latin since eating"],
         thing=["a mushroom", "an unusual mushroom", "a glowing mushroom", "a whole basket of glowing mushrooms"], mood=4),
    dict(key="bluebell", where="wood", needs=dict(season=["spring"]), did=["admired", "wept at", "lay down among", "had to be raked out from under"],
         thing=["the bluebells", "the bluebells", "the bluebells for an hour", "the bluebells, by then quite overgrown"], mood=12),
    dict(key="lamb", where="field", needs=dict(season=["spring"]), did=["was followed by", "was mistaken for its mother by", "has been given custody of", "is now legally"],
         thing=["a lamb", "a lamb", "eleven lambs", "a sheep"], mood=12),
    dict(key="icecream", where="green", needs=dict(season=["summer"], weather=["clear", "cloud"]), did=["dropped", "wept over", "held a small funeral for", "has commissioned a statue of"],
         thing=["an ice cream", "a double ice cream", "a ninety-nine with two flakes", "the finest ice cream of a generation"], mood=-6),
    dict(key="wasp", where="pub", needs=dict(season=["summer", "autumn"]), did=["swatted at", "fled from", "surrendered a pint to", "pays protection money to"],
         thing=["a wasp", "a very large wasp", "a wasp the size of a thumb", "a wasp known locally as Derek"], mood=-5),
    dict(key="tooth", where="surgery", did=["asked the doctor about", "fainted at", "was sent to a specialist about", "is in the medical journals for"],
         thing=["a sore thumb", "the sight of a sticking plaster", "a sneeze that lasted all afternoon", "having two left feet, officially"], mood=-4),
    dict(key="homework", where="school", did=["forgot", "blamed the dog for", "forged", "has been awarded a doctorate for"],
         thing=["the reading book", "missing homework", "a note from the Prime Minister", "an essay entirely about gravel"], mood=-3),
    dict(key="egg", where="farm", did=["dropped", "found", "is sitting on", "is expecting great things from"],
         thing=["an egg", "a double-yolker", "an egg bigger than a teapot", "an egg that hums"], mood=3),
    dict(key="tractor", where="farm", needs=dict(adult=True), did=["stalled", "abandoned", "raced", "eloped in"],
         thing=["the tractor", "the tractor", "the tractor at forty miles an hour", "a stolen tractor"], mood=-4),
    dict(key="headstone", where="churchyard", did=["read", "tripped over", "apologised to", "takes tea every Thursday with"],
         thing=["an old headstone", "a headstone", "a headstone with their own name on it", "somebody who has been dead since 1788"], mood=-2),
    dict(key="telescope", where="home", needs=dict(weather=["clear"]), did=["saw", "wrote to the papers about", "exchanged signals with", "has been offered a lift by"],
         thing=["a shooting star", "a bright light over the farm", "a light that stopped and turned round", "visitors from very far away, possibly Leeds"], mood=10),
    dict(key="spilt", where="pub", needs=dict(adult=True), did=["spilt", "spilt", "bathed a passing dog in", "has been asked to leave the county over"],
         thing=["half a pint", "a whole round", "the landlord's best bitter", "a barrel and a half"], mood=-5),
    dict(key="crisps", where="pub", did=["opened", "ate", "would not share", "is said to be living on"],
         thing=["a bag of crisps", "six bags of crisps", "a box of crisps, with the cardboard", "the landlord's secret crisps"], mood=4),
    dict(key="dominoes", where="pub", needs=dict(adult=True), did=["lost", "lost", "stormed out over", "has mortgaged the cottage over"],
         thing=["a game of dominoes", "eleven games of dominoes", "the double six", "the great domino final"], mood=-5),
    dict(key="pickledegg", where="pub", did=["ate", "ate", "was dared to eat", "owes everything to"],
         thing=["a pickled egg", "the oldest pickled egg", "the whole jar of pickled eggs", "an egg that was only there for display"], mood=3),
    dict(key="joke", where="pub", needs=dict(adult=True), did=["told", "told", "forgot the end of", "has been reported to the constable for"],
         thing=["a joke about a horse", "a very long joke about a horse", "the joke about the bishop", "the only joke ever banned from the pub"], mood=7),
    dict(key="beermat", where="pub", did=["balanced", "balanced", "spent all evening on", "has planning permission for"],
         thing=["a beer mat on its edge", "nine beer mats on each other", "a house made of beer mats", "a cathedral made of beer mats"], mood=8),
    dict(key="chair", where="pub", needs=dict(adult=True), did=["sat in", "sat in", "refused to get out of", "has been measured for"],
         thing=["somebody else's chair", "the chair by the fire", "the chair that nobody sits in", "the haunted chair"], mood=-3),
    dict(key="change", where="shop", did=["counted", "counted", "disputed", "is going to court over"],
         thing=["the change", "the change, twice", "the change, in pennies", "tuppence, on principle"], mood=2),
    dict(key="beans", where="shop", did=["knocked over", "knocked over", "was buried under", "is still trapped behind"],
         thing=["a tin of beans", "a pyramid of beans", "every tin in the shop", "a landslide of soup"], mood=-7),
    dict(key="postcard", where="shop", did=["bought", "bought", "sent", "is collecting"],
         thing=["a postcard of a donkey", "two postcards of a donkey", "forty postcards of the same donkey", "the postcards that the shop keeps under the counter"], mood=5),
    dict(key="pen", where="shop", did=["borrowed", "kept", "made off with", "is wanted in connection with"],
         thing=["the shop's pen", "the pen on the string", "the pen, the string and part of the counter", "every pen in the Post Office"], mood=3),
    dict(key="magazine", where="shop", did=["read", "read", "corrected the spelling in", "is on the cover of"],
         thing=["a magazine without buying it", "a magazine about tractors", "a magazine in a brown paper bag", "'Modern Gravel'"], mood=4),
    dict(key="stamp", where="shop", did=["licked", "licked", "got stuck to", "was very nearly posted with"],
         thing=["a stamp", "a second-class stamp", "a whole sheet of stamps", "the King's head, several times"], mood=1),
    dict(key="doughnut", where="bakery", did=["dropped jam from", "wore most of", "squeezed", "has been named in an inquiry into"],
         thing=["a doughnut", "two doughnuts", "the last of the doughnuts", "a doughnut that went off without warning"], mood=-5),
    dict(key="sample", where="bakery", did=["tried", "tried", "went round twice for", "has been living on"],
         thing=["a free sample", "four free samples", "the free samples, and the plate", "something that was not a free sample"], mood=7),
    dict(key="gingerbread", where="bakery", did=["bit the head off", "bit the head off", "apologised to", "gave evidence against"],
         thing=["a gingerbread man", "two gingerbread men", "a whole family of gingerbread men", "a gingerbread man who saw everything"], mood=3),
    dict(key="crust", where="bakery", did=["asked for", "insisted on", "wept for", "wrote a poem about"],
         thing=["the crusty end of the loaf", "both ends of the loaf", "the burnt one", "a loaf like they made before the war"], mood=4),
    dict(key="ball", where="green", did=["caught", "caught", "was nearly hit by", "has turned professional because of"],
         thing=["a ball that somebody had dropped", "a ball, one-handed", "a ball, while eating", "a ball that had come from the next village"], mood=9),
    dict(key="bench", where="green", did=["sat on", "sat on", "stuck to", "has become part of"],
         thing=["a wet bench", "a bench that had just been painted", "the wrong bench", "a bench with a plaque to a sworn enemy"], mood=-5),
    dict(key="lead", where="green", did=["got tangled in", "was towed by", "was proposed to because of", "is still tied up in"],
         thing=["a dog lead", "two dog leads", "five dogs going different ways", "a very long lead with nobody at the end of it"], mood=-4),
    dict(key="cartwheel", where="green", did=["attempted", "attempted", "was photographed doing", "is still recovering from"],
         thing=["a cartwheel", "two cartwheels", "a handstand", "a cartwheel for money"], mood=6),
    dict(key="molehill", where="green", did=["tripped over", "tripped over", "declared war on", "was outwitted by"],
         thing=["a molehill", "a line of molehills", "the mole, who was out", "a mole with a plan of the village"], mood=-5),
    dict(key="whistling", where="green", did=["whistled", "whistled", "was asked to stop whistling", "is known to the constable for whistling"],
         thing=["a tune", "half a tune", "the same tune for three hours", "a tune that only dogs and the vicar can hear"], mood=5),
    dict(key="daisies", where="green", needs=dict(season=["spring", "summer"]), did=["made", "made", "was found wearing", "is selling"],
         thing=["a daisy chain", "a daisy chain nine feet long", "a daisy hat", "a full suit of daisies"], mood=10),
    dict(key="leaves", where="green", needs=dict(season=["autumn"]), did=["kicked", "jumped into", "was lost in", "is living in"],
         thing=["a heap of leaves", "a heap of leaves that somebody had just swept", "the biggest heap of leaves in the county", "a heap of leaves with a hedgehog in charge of it"], mood=10),
    dict(key="stick", where="pond", needs=dict(season=["spring", "summer", "autumn"]), did=["threw", "threw", "went in after", "has been sent a bill for"],
         thing=["a stick for a dog that was not looking", "a good stick", "the best stick in the village", "somebody's fence post"], mood=2),
    dict(key="boat", where="pond", needs=dict(season=["spring", "summer", "autumn"]), did=["sailed", "sailed", "was rammed by", "is now an admiral because of"],
         thing=["a paper boat", "a paper boat made from the parish accounts", "a whole fleet of paper boats", "a paper boat that fired back"], mood=9),
    dict(key="frog", where="pond", needs=dict(season=["spring", "summer"]), did=["picked up", "held a conversation with", "kissed", "is engaged to"],
         thing=["a frog", "a rather large frog", "a frog who seemed to know the way", "a frog claiming to be from a good family"], mood=5),
    dict(key="reflection", where="pond", needs=dict(season=["spring", "summer", "autumn"]), did=["admired", "admired", "waved to", "has fallen out with"],
         thing=["a reflection in the pond", "a reflection in the pond, from both sides", "somebody better-looking in the pond", "a reflection that was a second behind"], mood=5),
    dict(key="poohsticks", where="bridge", did=["won", "won", "cheated at", "was disqualified from"],
         thing=["a game of Pooh sticks", "nine games of Pooh sticks", "a game of Pooh sticks against nobody", "the Pooh sticks, over a small motor"], mood=9),
    dict(key="glove", where="bridge", did=["dropped", "dropped", "dived in after", "has offered a reward for"],
         thing=["a glove in the river", "both gloves in the river", "a sandwich in the river", "the good scissors in the river"], mood=-7),
    dict(key="heron", where="bridge", did=["startled", "startled", "was looked down on by", "takes fishing lessons from"],
         thing=["a heron", "a very tall heron", "a heron who had been there since Tuesday", "a heron with a better coat"], mood=4),
    dict(key="cow", where="field", did=["was stared at by", "was stared at by", "lost a staring match with", "has been asked for an explanation by"],
         thing=["a cow", "a row of cows", "a cow with strong opinions", "the whole herd, one at a time"], mood=2),
    dict(key="gate", where="field", did=["climbed", "got wedged in", "was seen arguing with", "is blamed by the farmer for"],
         thing=["a gate", "the five-barred gate", "a gate that was already open", "a gate, and for what came through it"], mood=-3),
    dict(key="scarecrow", where="field", did=["raised a hat to", "had a chat with", "swapped coats with", "has been mistaken for"],
         thing=["the scarecrow", "the scarecrow, who agreed", "a scarecrow with a university degree", "the scarecrow, for most of the week"], mood=4),
    dict(key="haybale", where="field", needs=dict(season=["summer", "autumn"]), did=["sat on", "rolled", "was chased downhill by", "is wanted for letting go of"],
         thing=["a hay bale", "a very large hay bale", "a hay bale with a head start", "a hay bale last seen in the next county"], mood=5),
    dict(key="nettles", where="field", needs=dict(season=["spring", "summer", "autumn"]), did=["walked into", "walked into", "lost a shoe in", "was talked out of"],
         thing=["some nettles", "a good many nettles", "the nettles, in shorts", "the nettles, which were waiting"], mood=-8),
    dict(key="cuckoo", where="wood", needs=dict(season=["spring"]), did=["heard", "heard", "did an impression of", "was answered by"],
         thing=["a cuckoo", "the first cuckoo of the year", "a cuckoo that turned out to be a clock", "a cuckoo with a cold"], mood=8),
    dict(key="den", where="wood", did=["found", "moved into", "is charging rent for", "has been elected mayor of"],
         thing=["a den made of sticks", "a den with two rooms", "a den with a letter box", "a den with its own harvest festival"], mood=8),
    dict(key="path", where="wood", did=["lost", "lost", "wandered for three days without", "was led home by squirrels after losing"],
         thing=["the path", "the path, while standing on it", "the path and both sandwiches", "any sense of direction"], mood=-6),
    dict(key="blackberries", where="wood", needs=dict(season=["autumn"]), did=["picked", "ate", "was caught red-handed with", "is purple because of"],
         thing=["a few blackberries", "a whole basket of blackberries", "next year's blackberries", "blackberries that were promised to somebody else"], mood=9),
    dict(key="squirrel", where="wood", did=["was watched by", "shared a biscuit with", "was burgled by", "is paying off"],
         thing=["a squirrel", "a squirrel", "two squirrels working together", "a squirrel with connections"], mood=4),
    dict(key="chairs", where="hall", did=["stacked", "stacked", "was trapped under", "holds the county record for"],
         thing=["a few chairs", "all the chairs", "the chairs, with somebody still in one", "a tower of chairs that can be seen from the road"], mood=4),
    dict(key="lightswitch", where="hall", did=["could not find", "could not find", "fell over the piano looking for", "has never forgiven"],
         thing=["the light switch", "the light switch, in daylight", "the light switch, which is in the cupboard", "whoever put the light switch there"], mood=-3),
    dict(key="piano", where="hall", did=["played", "played", "got lost in", "brought down the ceiling with"],
         thing=["a few notes on the hall piano", "'Chopsticks' on the hall piano", "all of 'Chopsticks', with the twiddly bits", "a piano duet, alone"], mood=7),
    dict(key="raffle", where="hall", did=["won", "won", "swapped", "has been asked to give back"],
         thing=["a tin of peaches in the raffle", "the same tin of peaches in the raffle", "all nine prizes in the raffle", "a raffle prize that was still alive"], mood=9),
    dict(key="hassock", where="church", did=["mended", "knelt on", "fell asleep on", "smuggled home"],
         thing=["a hassock", "a hassock with a duck on it", "the bishop's hassock", "nine hassocks, arranged as a bed"], mood=4),
    dict(key="flowers", where="church", did=["arranged", "arranged", "rearranged", "came to blows over"],
         thing=["the church flowers", "the church flowers, after somebody else had", "the church flowers, to look like a cow", "the flowers for somebody else's wedding"], mood=5),
    dict(key="candle", where="church", did=["lit", "lit", "set off the alarm with", "was singed by"],
         thing=["a candle", "all the candles", "one candle too many", "a candle the size of a lamp post"], mood=5),
    dict(key="spelling", where="churchyard", did=["corrected", "corrected", "lay awake over", "has written to the Archbishop about"],
         thing=["the spelling on a headstone", "the dates on a headstone", "a comma on a headstone", "a headstone that rhymes"], mood=1),
    dict(key="yew", where="churchyard", did=["walked round", "walked round", "got dizzy under", "has been spoken to by"],
         thing=["the old yew", "the old yew three times, for luck", "the old yew, backwards", "the old yew, which has seen it all"], mood=3),
    dict(key="paint", where="school", did=["spilt", "spilt", "sat in", "was painted into a corner with"],
         thing=["a pot of blue paint", "three pots of paint", "all the paint there was", "the good paint, which was being saved"], mood=-4),
    dict(key="sums", where="school", did=["finished", "finished", "was carried shoulder-high for", "has upset the government with"],
         thing=["a page of sums", "a page of sums, upside down", "a sum with letters in it", "a sum that nobody else can follow"], mood=7),
    dict(key="hamster", where="school", did=["fed", "lost", "spent all day looking for", "was outsmarted by"],
         thing=["the class hamster", "the class hamster and its wheel", "a hamster with a head for heights", "a hamster who had a map"], mood=4),
    dict(key="milk", where="farm", did=["spilt", "spilt", "cried over", "was swept away by"],
         thing=["some milk", "a whole bucket of milk", "the entire morning's milk", "a tide of milk that reached the road"], mood=-3),
    dict(key="pig", where="farm", did=["scratched the back of", "scratched the back of", "got into conversation with", "was beaten at cards by"],
         thing=["a pig", "a pig that had asked nicely", "the prize pig", "a pig who used to be somebody"], mood=8),
    dict(key="wellington", where="farm", did=["lost", "lost", "was pulled clean out of", "has given up all hope of"],
         thing=["a wellington in the mud", "both wellingtons in the mud", "a wellington that a calf was wearing", "a wellington now three feet down"], mood=-6),
    dict(key="slug", where="allotments", needs=dict(season=["spring", "summer", "autumn"]), did=["found", "removed", "was up all night with", "has come to terms with"],
         thing=["a slug", "forty slugs", "a slug the size of a slipper", "a slug that had brought its family"], mood=-4),
    dict(key="shed", where="allotments", did=["tidied", "tidied", "got locked in", "has been living in"],
         thing=["a shed", "somebody else's shed", "a shed with no floor", "a shed that is bigger on the inside"], mood=4),
    dict(key="watering", where="allotments", needs=dict(season=["spring", "summer", "autumn"]), did=["watered", "flooded", "had to be rowed across", "has been declared a danger to"],
         thing=["the beans", "the beans, in the rain", "everybody's beans", "the lower allotments"], mood=3),
    dict(key="rake", where="allotments", did=["stepped on", "stepped on", "was knocked flat by", "has fought a duel with"],
         thing=["a rake", "a rake that had been left out", "the same rake, twice", "two rakes, who had planned it"], mood=-7),
    dict(key="robin", where="allotments", did=["was joined by", "shared a worm with", "was ordered about by", "now works for"],
         thing=["a robin", "a rather fat robin", "a robin who knew where to dig", "a robin with a clipboard"], mood=10),
    dict(key="waiting", where="surgery", did=["read", "read", "was cured by", "is suing the authors of"],
         thing=["an old magazine in the waiting room", "a magazine from 1994", "a leaflet about ears", "every leaflet about ears"], mood=2),
    dict(key="scales", where="surgery", did=["was weighed on", "argued with", "broke", "has sworn never again to stand on"],
         thing=["the scales", "the scales, in a big coat", "the scales, one foot at a time", "the scales, which were clearly wrong"], mood=-3),
    dict(key="jam", where="home", did=["made", "made", "was glued to the floor by", "has filled the bath with"],
         thing=["a jar of jam", "forty jars of jam", "jam that would not set", "jam that will never come off"], mood=7),
    dict(key="sock", where="home", did=["lost", "lost", "searched the village for", "held a wake for"],
         thing=["a sock", "a second sock, from another pair", "seven left socks", "a sock that had been in the family"], mood=-2),
    dict(key="shelf", where="home", needs=dict(adult=True), did=["put up", "put up", "was struck by", "blames the government for"],
         thing=["a shelf", "a shelf that slopes", "a shelf that goes through to next door", "a shelf that took the wall with it"], mood=3),
    dict(key="bath", where="home", did=["sang in", "fell asleep in", "flooded the stairs from", "had to be winched out of"],
         thing=["the bath", "the bath, with a hat on", "a bath full of rhubarb", "a bath that had not been plumbed in"], mood=6),
    dict(key="tea", where="home", did=["forgot", "forgot", "has gone into mourning for", "wrote a letter of apology to"],
         thing=["a cup of tea", "three cups of tea", "a pot of tea in the airing cupboard", "a cup of tea from last Thursday"], mood=-2),
    dict(key="window", where="home", did=["waved from", "waved from", "was stuck in", "conducts all business from"],
         thing=["an upstairs window", "the bathroom window", "next door's window", "a window that was not there yesterday"], mood=3),
    dict(key="mouse", where="home", did=["saw", "stood on a chair because of", "gave up the kitchen to", "now cooks for"],
         thing=["a mouse", "a fairly confident mouse", "two mice and a suitcase", "a mouse with its own key"], mood=-5),
    dict(key="clock", where="home", did=["wound", "wound", "was woken by", "has been living an hour ahead because of"],
         thing=["the clock", "every clock in the house", "a clock that goes backwards", "a clock that strikes thirteen"], mood=2),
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
    ("the school skeleton (Mr Bones)", "school"), ("the school tortoise", "school"),
    ("the hall tea urn", "hall"), ("the hall's portrait of the Queen Mother", "hall"),
    ("the baker's sourdough starter (Clint)", "bakery"), ("the wedding-cake topper from the bakery window", "bakery"),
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
    "LOST: sense of proportion, somewhere between {pub} and home. {name}.",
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
    ("Sir - I was astonished to read nothing in your last issue about the fact that {fact}. What are you hiding? Yours, {name}."),
    ("Sir - My mother always said it would end like this, and now {fact}. She was talking about something else, but still. Yours, {name}."),
    ("Sir - I hear that {fact}. I make no comment. I merely enclose a drawing. Yours, {name}."),
    ("Sir - {fact}, and yet the bus shelter remains unpainted. I leave your readers to draw their own conclusions. Yours, {name}."),
    ("Sir - I write in defence of whoever it was. So what if {fact}? We have all been young. Yours, {name}."),
    ("Sir - When I was told that {fact}, I had to sit down. I was already sitting down, so I had to get up first. Yours, {name}."),
]
FALLBACK_LETTER = "Sir - Nothing whatever has happened this week and I should like to thank everyone responsible. Yours, {name}."

# ---------------------------------------------------------------------------
# The allotments (see allotments.py). "heavy" is a very good one, in pounds.
# ---------------------------------------------------------------------------
GIANTS = {
    "marrow":  dict(season="summer", heavy=74, many="marrows"),
    "pumpkin": dict(season="summer", heavy=190, many="pumpkins"),
    "onion":   dict(season="summer", heavy=11, many="onions"),
    "leek":    dict(season="winter", heavy=13, many="leeks"),
    "cabbage": dict(season="winter", heavy=66, many="cabbages"),
    "swede":   dict(season="winter", heavy=48, many="swedes"),
}
PLOT_WARNINGS = [
    "Somebody has been seen counting the paces to {whose}, and pretending to be out for a walk.",
    "The latch on the allotment gate has been oiled. Nobody oils it. The nearest thing to it is {whose}.",
    "A torch has been bought at the shop, for cash. Later there was a light being tried out near {whose}.",
    "Somebody asked what time everybody goes to bed, and then asked who looks after {whose}.",
]
DIRTY_DEEDS = [
    "somebody loosened the {veg}", "somebody gave the {veg} a stern poke with a fork", "somebody let the air out of the soil",
    "somebody played the trombone at the {veg}", "somebody borrowed half the compost", "somebody told the {veg} it would never amount to anything",
]
QUIET_NIGHTS = [
    "You sat up all night. A hedgehog came, looked at the flask, and left.",
    "Nothing stirred all night but an owl, which was only asking who.",
    "You sat up until four, and were then asleep until seven, but it was a very watchful sort of asleep.",
    "It was a quiet night. You have learned a good deal about cabbages.",
]
ROTTEN_EXCUSES = [
    "I thought it looked lonely.", "I was walking in my sleep, and this is my sleeping fork.", "I came to wish the {veg} good luck.",
    "I am the hedgehog.", "This is my plot. Is this not my plot? They all look alike in a balaclava.",
]
ROTTER_REVEALED = "It explains a good deal. Nobody is saying anything, very loudly."
SHOP_BOUGHT = [
    "Still had the price on.", "Label found underneath: \u2018Produce of Spain\u2019.", "Turned out to be two, and glue.",
    "Papier m\u00e2ch\u00e9. Very well done, but papier m\u00e2ch\u00e9.", "Found to be mostly football.",
]
ALSO_RAN = [
    "Very nearly noticed.", "Good colour.", "Will make soup.", "The judge was kind about it.", "Highly commended, by its owner.",
    "Said to have a lovely personality.", "Lost marks for sulking.",
]
FEEDS = [
    "It has had a bucket of something from the farm. The windows along the lane have closed.",
    "You gave it cold tea and an eggshell, which somebody\u2019s grandfather swore by.",
    "It has had some of the good stuff, from the tin with no label.",
    "You gave it half a pint of stout, and a stern look to anybody watching.",
]
PLOT_TALK = [
    "You told {name} about your day. It is a very good listener.",
    "You read {name} the weather forecast. It seemed to lean towards the rain.",
    "You told {name} that you believe in it. Two people walked past and said nothing.",
    "You sang to {name}. There has been a request for you not to.",
    "You had a frank talk with {name} about ambition.",
]

# ---------------------------------------------------------------------------
# The cats (see cats.py).
# ---------------------------------------------------------------------------
CAT_ALIASES = ["Sir Reginald", "Mister Whiskers", "Puddle", "Duchess", "Kevin", "The Colonel", "Tiddles", "Poor Little Thing", "Admiral", "Gravy", "Big Susan", "Teacake",
               "Boots", "Lord Fluff", "Sausage", "Mrs Patterson", "Dave", "Oi", "Treacle", "Winston", "Tuna", "Professor", "Not You Again", "Princess", "Clive"]
CAT_DINNERS = ["a tin of sardines", "the end of the chicken", "the good ham", "a saucer of cream", "some pilchards", "half a pork pie", "leftover trout", "what was going to be lunch",
               "a bit of cheese, thrown", "the proper cat food, sniffed at", "a poached egg", "the inside of a sandwich", "kippers", "somebody else's cat's dinner"]
CAT_BUILDS = ["Slim, and mentions it.", "In good shape.", "Comfortable.", "Well covered.", "Built like a cushion.", "Mostly horizontal.", "Has been mistaken for a pouffe."]
CAT_COMMENTS = ["The cat has declined to comment.", "The cat was asleep throughout.", "Everybody has agreed to stop feeding it, and nobody has.", "The cat is looking for a fresh start, two doors down."]

# ---------------------------------------------------------------------------
# The parish council (see council.py). For each thing it may vote on: who is for
# it, who is against it, what they say, how it was paid for and what comes of it.
# ---------------------------------------------------------------------------
PROJECTS = {
    "statue": dict(label="a statue of {name}", likes=["proud", "chatty"], hates=["shy", "honest"], paid="It was paid for with a raffle, and the likeness is best from behind.",
        **{"for": ["Every proper village has somebody on a plinth.", "The pigeons have nowhere to go."],
           "against": ["We have to look at them as it is.", "I've seen the drawings. Why is there a cape?"]},
        seen=["{name} said good morning to the statue of {whom}, and waited.", "{name} has put a hat on the statue of {whom}.", "{name} says the statue of {whom} follows you round the green.", "{name} was found explaining to a pigeon who {whom} was."]),
    "lamps": dict(label="lamps round the green", likes=["nightowl", "nosy"], hates=["early", "dreamy"], paid="They were paid for by a sponsored silence, which was enjoyed by all.",
        **{"for": ["I walked into the pond on Thursday. Again.", "I'd like to see who it is."],
           "against": ["You won't be able to see the stars.", "If you can't find your way home, you've stayed too long."]},
        seen=["{name} read a whole newspaper under a lamp, to get the value out of it.", "{name} has met several moths.", "{name} walked round the green after dark, purely because it is possible.", "{name} waved at somebody under a lamp, and it was the lamp."]),
    "library": dict(label="a library in a telephone box", likes=["dreamy", "shy"], hates=["daring", "grumpy"], paid="The telephone box was found in a barn, with somebody still on hold.",
        **{"for": ["It'd be somewhere to go that isn't the pub.", "I have four hundred books and one chair."],
           "against": ["It'll be nothing but thrillers with the last page gone.", "What if I need to telephone?"]},
        seen=["{name} borrowed a thriller from the telephone box. The last page has gone.", "{name} got stuck in the library, and had read most of it by teatime.", "{name} returned a book to the library with a full list of corrections.", "{name} picked up the telephone in the library, out of habit, and shushed it."]),
    "swing": dict(label="a swing on the green", likes=["daring", "kind"], hates=["tidy", "grumpy"], paid="It was paid for out of the tea money, so there will be no biscuits until March.",
        **{"for": ["It's for the children. Mostly.", "I haven't had a go on a swing since 1974."],
           "against": ["There'll be laughing. At all hours.", "Think of the grass."]},
        seen=["{name} was seen on the swing, and says it was a safety inspection.", "{name} has now been higher on the swing than the vicar.", "{name} got off the swing while it was still going.", "{name} queued for the swing behind three children, with dignity."]),
    "duckhouse": dict(label="a house for the ducks", likes=["kind", "dreamy"], hates=["honest", "grumpy"], paid="It has two storeys and a veranda, and cost more than anybody is prepared to say.",
        **{"for": ["They've been very patient.", "I've already bought the curtains."],
           "against": ["They're ducks. They live outside. That's the whole idea.", "My own roof leaks."]},
        seen=["{name} knocked at the duck house and was not let in.", "{name} says the ducks have started locking up at night.", "{name} is sure there was a light on in the duck house.", "{name} has been measuring the duck house, and then their own kitchen."]),
    "hives": dict(label="beehives by the allotments", likes=["early", "daring"], hates=["shy", "tidy"], paid="The bees came on the bus, and most of them got off here.",
        **{"for": ["Honey. That's my whole speech.", "They work harder than some of this council."],
           "against": ["There are forty thousand of them and thirty of us.", "I don't care for the way they look at me."]},
        seen=["{name} told the bees all the news, and they took it badly.", "{name} bought a jar of village honey and will not say what was in it.", "{name} came home from the beehives faster than usual.", "{name} wore two hats and a tea towel to visit the bees."]),
    "gnome": dict(label="a six-foot gnome", likes=["daring", "chatty"], hates=["proud", "tidy"], paid="It arrived in the night, on a lorry, and the driver would not stop to be thanked.",
        **{"for": ["It would put us on the map.", "Upper Muttering only has a five-foot one."],
           "against": ["I moved here for the view.", "It's the eyes."]},
        seen=["{name} maintains that the gnome has moved.", "{name} gave the gnome directions before noticing.", "{name} has started crossing the green on the other side from the gnome.", "{name} gave the gnome a fishing rod. It has caught as much as anybody."]),
    "well": dict(label="a wishing well", likes=["dreamy", "proud"], hates=["honest", "early"], paid="It is four feet deep, and there is a tap at the bottom, but the effect is good.",
        **{"for": ["I've got a wish ready.", "It would pay for itself, in pennies."],
           "against": ["It's a hole with a roof on.", "I made a wish once, and look."]},
        seen=["{name} made a wish at the well and has asked for a receipt.", "{name} dropped a glove down the wishing well, and wished for it back.", "{name} threw a button in the wishing well, and hopes nobody is checking.", "{name} heard a splash in the wishing well, and has decided not to look."]),
}
ARGUMENTS = {
    "children": dict(text="Think of the children", likes=["kind", "chatty"], hates=["grumpy", "honest"],
        yes=["{name} thought of the children, and had to sit down.", "{name} said that settled it."], no=["{name} said they had been thinking of the children, and would like to stop.", "{name} asked which children, and wanted names."]),
    "neighbours": dict(text="Think how it will annoy the next village", likes=["proud", "daring"], hates=["shy", "kind"],
        yes=["{name} smiled slowly.", "{name} asked whether it could be seen from there."], no=["{name} said that was not a very nice reason.", "{name} has a sister in the next village."]),
    "gossip": dict(text="You'll never guess who's on the other side", likes=["nosy", "nightowl"], hates=["honest", "tidy"],
        yes=["{name} guessed, and guessed right, and is with you.", "{name} pulled up a chair."], no=["{name} said they would rather hear about the motion.", "{name} did not care to know."]),
    "money": dict(text="It will hardly cost a thing either way", likes=["tidy", "grumpy", "honest"], hates=["dreamy", "proud"],
        yes=["{name} checked the figures, twice, and shook your hand.", "{name} said it was the first sense anybody had talked all year."], no=["{name} said that was exactly what was wrong with this village.", "{name} had stopped listening at \u201ccost\u201d."]),
    "feeling": dict(text="Close your eyes and picture the green", likes=["dreamy", "shy", "early"], hates=["nosy", "daring"],
        yes=["{name} closed their eyes, and was some time coming back.", "{name} pictured it, and sighed, and said very well."], no=["{name} closed one eye, and kept the other on you.", "{name} pictured it, and it was raining."]),
}
UNMOVED = ["{name} said they would bear it in mind, and possibly will.", "{name} nodded all the way through and then asked what the motion was.", "{name} said \u201cHm.\u201d It was a slightly helpful \u201cHm.\u201d"]
OTHER_BUSINESS = ["The matter of the hedge was put off again.", "The biscuits were found to be last month's.", "Somebody asked who had moved the noticeboard. Nobody had noticed.", "The minutes of the last meeting were read, and denied.",
                  "The drains were mentioned with feeling.", "A window was opened, and then, after a vote, closed.", "The matter of the goose was referred to a smaller committee.", "It was agreed that something should be done, though not what.",
                  "The clerk asked for a new pencil. It was refused.", "The meeting closed early, so that people could talk about it properly outside."]

# ---------------------------------------------------------------------------
# Fishing (see fishing.py). How common each fish is, what it eats, when it is
# about, whether it prefers poor light, and how heavy it gets, in ounces.
# ---------------------------------------------------------------------------
BAIT = {"bread": "a bit of bread", "worm": "a worm", "maggots": "maggots", "cheese": "cheese"}
_ALL_YEAR = list(range(1, 13))
FISH = {
    "minnow": dict(short="Minnow", name="a minnow", common=2.0, bait=["maggots", "bread"], months=[4, 5, 6, 7, 8, 9], dim=False, wet=False, ounces=(0.1, 0.9), about="It has gone back in to grow.", hint="Maggots, on a bright summer's day."),
    "roach": dict(short="Roach", name="a roach", common=2.2, bait=["bread", "maggots"], months=_ALL_YEAR, dim=False, wet=False, ounces=(2, 34), about="A sensible fish.", hint="Bread, by daylight, all year round."),
    "perch": dict(short="Perch", name="a perch", common=1.8, bait=["worm"], months=[8, 9, 10, 11, 12, 1, 2], dim=False, wet=False, ounces=(3, 48), about="It has put its back up.", hint="A worm, in the cold months."),
    "chub": dict(short="Chub", name="a chub", common=1.5, bait=["cheese", "bread"], months=_ALL_YEAR, dim=False, wet=True, ounces=(10, 96), about="It had already eaten.", hint="Cheese. It is not fussy, but it likes cheese."),
    "grayling": dict(short="Grayling", name="a grayling", common=1.2, bait=["maggots", "worm"], months=[10, 11, 12, 1, 2, 3], dim=False, wet=False, ounces=(5, 40), about="It smells very faintly of thyme.", hint="Maggots, on a clear winter's day."),
    "trout": dict(short="Trout", name="a trout", common=1.2, bait=["worm"], months=[4, 5, 6, 7, 8, 9], dim=True, wet=True, ounces=(6, 80), about="It has spots, and knows they suit it.", hint="A worm on a wet summer's evening."),
    "bream": dict(short="Bream", name="a bream", common=1.0, bait=["bread", "worm"], months=[6, 7, 8, 9, 10], dim=True, wet=False, ounces=(24, 144), about="It is the shape of a tea tray.", hint="Bread, at dusk, in summer."),
    "eel": dict(short="Eel", name="an eel", common=1.0, bait=["worm", "cheese"], months=[5, 6, 7, 8, 9, 10], dim=True, wet=True, ounces=(8, 72), about="It left by itself, over the grass.", hint="A worm, after dark, in the rain."),
    "barbel": dict(short="Barbel", name="a barbel", common=0.7, bait=["cheese"], months=[6, 7, 8, 9, 10, 11], dim=True, wet=True, ounces=(48, 208), about="It has a better moustache than the constable.", hint="Cheese, late on, in summer or autumn."),
    "bishop": dict(short="The Bishop", name="the Bishop", common=0.12, bait=["cheese"], months=[10, 11, 12, 1, 2], dim=True, wet=False, ounces=(400, 640), about="", hint="Something very large lives under the bridge. It comes up on winter nights, and the older people say it likes cheese."),
}
RIVERBED = {
    "boot": dict(name="a boot", said="{name} has the other one, and has been hopping since March."),
    "teeth": dict(name="a set of false teeth", said="They belong to {name}, who said \u201cThank you\u201d, and then, a moment later, said it again more clearly."),
    "kettle": dict(name="a kettle", said="{name} says that it only needs a rinse."),
    "umbrella": dict(name="an umbrella", said="{name} lost it in a gale, along with the argument about whether to take one."),
    "bottle": dict(name="a message in a bottle", said="It says \u201cHelp\u201d. {name} wrote it, during a very long lunch."),
    "trombone": dict(name="a trombone", said="{name} had thrown it in, by request, and there will be a meeting about this."),
    "crown": dict(name="a crown", said="It is from the school play. {name} was King Herod in it, and has never really stopped."),
    "sign": dict(name="a sign saying NO FISHING", said="{name} put it up in 1998 and had wondered why people kept fishing."),
}
TOO_SOON = ["Too soon. That was only a nibble. The bait has gone, and so has the fish.", "You pulled up a clean hook and a small amount of weed.", "Not yet! It was only reading the label."]
TOO_LATE = ["Too late. It has eaten the bait and gone. It was the size of {size}.", "It got away. You are nearly sure that it was the size of {size}.", "By the time you pulled, it had finished and wiped its mouth. It was as big as {size}, at least."]


# ---------------------------------------------------------------------------
# Christmas dinner
# ---------------------------------------------------------------------------
DINNERS = [
    "Christmas dinner at {home} went very well until {cook} lit the pudding. The curtains were due for a change.",
    "{cook} of {home} put the sprouts on in November, to be on the safe side. They were still not popular.",
    "The turkey at {home} turned out not to fit in the oven. {cook} has asked everybody to stop bringing it up.",
    "{cook} forgot the bread sauce until everybody had finished. It was served on its own, and people were very kind about it.",
    "Somebody at {home} had the sixpence in the pudding, and is being watched. {cook} would like it back.",
    "{cook} made a nut roast at {home}. It has been described as brave.",
    "At {home}, {cook} dropped the roast potatoes, picked them up again, and told nobody except the Gazette.",
    "Everybody at {home} said they could not eat another thing. {cook} then brought out the cheese, and they could.",
]

# The question, and the answer. They are supposed to be like this.
CRACKERS = [
    ("What do you get if you cross a snowman with a vampire?", "Frostbite."),
    ("Why did the scarecrow win a prize?", "He was outstanding in his field."),
    ("What do you call a duck at Christmas?", "A Christmas quacker."),
    ("What sort of music do elves like?", "Wrap."),
    ("Why did the vicar take a ladder to church?", "It was high mass."),
    ("What did one snowman say to the other?", "Can you smell carrots?"),
    ("Why don't leeks tell secrets?", "They can't help it. It's in the name."),
    ("What do you call a sheep with no legs?", "A cloud."),
    ("What is brown and sticky?", "A stick."),
    ("Why was the turkey in the band?", "It was the only one with drumsticks."),
    ("What did the river say to the bridge?", "Nothing. It just waved."),
    ("How does Good King Wenceslas like his pizza?", "Deep pan, crisp and even."),
    ("Why did the baker give it up?", "There was no dough in it."),
    ("What do you call an old snowman?", "Water."),
    ("Why did the clock get sent out of school?", "It would not stop tocking."),
    ("What do you get if you cross a bell with a skunk?", "Jingle smells."),
    ("Who hides in the bakery at Christmas?", "A mince spy."),
    ("Why are cows so well informed?", "They read the moos-paper."),
    ("What falls at the North Pole and never gets hurt?", "Snow."),
    ("Why did the hen go to the parish council?", "To put forward an egg-enda."),
    ("What do you call a man with a spade in his head?", "Doug."),
    ("What do you call a man without one?", "Douglas."),
    ("What did the big candle say to the little candle?", "I'm going out tonight."),
    ("Why did the fisherman send back his jumper?", "There was a catch in it."),
    ("What is the best thing to put in a Christmas pudding?", "Your teeth."),
    ("Why can't a bicycle stand up by itself?", "It's two tyred."),
    ("What is orange and sounds like a parrot?", "A carrot."),
    ("Why did the ghost go to the pub?", "For the spirits."),
    ("What do you call a fish with no eyes?", "A fsh."),
    ("What do you call a cat that has eaten a duck?", "A duck-filled fatty puss."),
]
CRACKER_PRIZES = [
    "a very small screwdriver", "a plastic comb", "nail clippers that do not", "a fish that tells your fortune",
    "a tape measure one foot long", "a puzzle made of two bent nails", "a whistle, which has been put somewhere safe",
    "a moustache", "a spinning top", "a set of tiny playing cards, without the four of clubs", "a key ring shaped like a duck",
    "nothing at all, and a feeling of having been cheated", "a magnifying glass that makes things smaller",
]
GROANS = {
    "grumpy": ["\u201cNo,\u201d says {name}.", "{name} says it was in last year's as well.", "{name} asks to be excused."],
    "kind": ["{name} laughs, which is generous.", "\u201cOh, that is a good one,\u201d says {name}, who does not believe it."],
    "shy": ["{name} smiles at the sprouts.", "{name} gets it quietly, a minute later."],
    "chatty": ["{name} knows another one just like it, and is not to be stopped.", "{name} explains it to everybody."],
    "small": ["{name} laughs until there is gravy.", "{name} wants it read out again. And again.", "{name} will be telling it until March."],
    "": ["There is a groan. {name} started it.", "{name} asks for the potatoes.", "{name} says the hat is slipping.", "\u201cWho writes these?\u201d says {name}."],
}


# ---------------------------------------------------------------------------
# The post
# ---------------------------------------------------------------------------
POST_TOPICS = {
    "how":       dict(label="Ask how they are", wrote="You asked how they were."),
    "neighbour": dict(label="Ask what they think of somebody", wrote="You asked about {name}."),
    "admire":    dict(label="Admire their hobby", wrote="You said something nice about their hobby."),
    "advice":    dict(label="Ask for advice", wrote="You asked for some advice."),
    "yesterday": dict(label="Ask what they did yesterday", wrote="You asked what they did yesterday."),
    "young":     dict(label="Ask what they were like when they were young", wrote="You asked what they were like when they were young."),
    "gossip":    dict(label="Ask if there’s any gossip", wrote="You asked if there was any gossip."),
    "complain":  dict(label="Complain about the ducks", wrote="You complained about the ducks."),
}
LETTER_DEAR = {
    "first": ["Dear Sir, Madam or Other", "Dear Whoever This Is", "Dear Correspondent", "To whom it may concern (you)"],
    "again": ["Dear Friend", "Dear You Again", "My dear correspondent"],
}
LETTER_HOW = {
    "good": ["I am very well, thank you for asking. I have been humming.", "Never better. I went up the stairs two at a time and only regretted the second one.",
             "I am so cheerful that people have begun to ask what I have done."],
    "middling": ["I can't complain. I have tried, but nobody is ever in.", "Fair to middling. Nearer to middling, now I look at it.",
                 "I am all right. I put that down to regular meals and low expectations."],
    "bad": ["Since you ask, not good. I have been to bed early three nights running, out of spite.", "I have been better. I was better on Tuesday.",
            "I am in a mood. It is a proper one, and I should like it respected."],
}
LETTER_THANKS = ["Thank you for your kind words. I have pinned them up in the kitchen.", "Nobody has ever said that before. I read it twice, and then I read it to the cat.",
                 "Well. I don't know what to say, which makes a change."]
LETTER_HOBBY = {
    "vegetables": "I do talk to them, yes. The leeks are the best listeners. Marrows only want to talk about themselves.",
    "fishing": "I have not caught anything since the spring, but that was never really the point. The point is that nobody follows me on to the bridge.",
    "birdwatching": "On Thursday I saw something extraordinary in the wood. It turned out to be a glove, but for a minute there it was a waxwing.",
    "bell-ringing": "People think it is all in the arms. It is all in knowing when to let go. I found that out from the ceiling.",
    "darts": "The secret is to look at the board and think about something else. I think about soup.",
    "painting": "I have now painted the pond forty times. It has not once looked the same, or like a pond.",
    "knitting": "It started as a scarf. I have been told I can stop, but nobody has been able to show me how.",
    "baking": "The sponge is not supposed to lean. We have decided to say that it is.",
    "model trains": "The 4.15 has only been late twice, and there was an inquiry both times. I chaired it.",
    "metal detecting": "I have two hundred and six ring-pulls now. Number two hundred and four is something quite special.",
    "poetry": "I still have nothing to go with 'duckweed'. If you think of anything, please send it by return, and do not tell the others.",
    "cribbage": "It is a simple game, and anybody who says that I do not know the rules is thinking of the other rules.",
}
LETTER_ADVICE = {
    "chatty": "My advice is to talk to somebody about it. If you can't find anybody, talk to somebody anyway. Then tell me what they said, all of it, and what they were wearing.",
    "nosy": "Before I can advise you, I shall need to know exactly what happened, who was there, and whether the curtains were open.",
    "kind": "Whatever it is, have something to eat first. Then come and borrow my ladder. It may not be a ladder sort of problem, but you would be surprised.",
    "grumpy": "My advice is don't. I have found that it covers nearly everything.",
    "shy": "I am probably not the person to ask. I usually go behind the hedge and wait until it has stopped. It generally does.",
    "proud": "I have never had a problem of that kind myself, but I once won a cup for something similar.",
    "dreamy": "Lie down on the grass and look up until you have forgotten what it was. If you remember it, look up some more.",
    "tidy": "Fold everything. By the time that everything has been folded, you will know what to do, and it will all be in the right drawer.",
    "daring": "Do it. Do it quickly. If it goes wrong, do it again from higher up.",
    "honest": "You asked, so I will tell you: you already know what to do, and you are writing letters instead.",
    "early": "Get up at five. I don't know what your problem is, but it will not be up yet, and you can deal with it in its sleep.",
    "nightowl": "Sleep on it. If you can't sleep, come and stand on the bridge about two. I am usually there. We need not speak.",
}
LETTER_COMPLAINT = {
    "grumpy": ["At last, somebody with sense. I have been saying so for years. Have you thought about the bicycles?", "I agree with every word, and I have some more words that you left out."],
    "kind": ["I am sorry you have had trouble with the ducks. I had a word with them. They were very nice about it, which is more than can be said for your letter.",
             "Oh dear. They don't mean it, you know. Try taking them a bit of lettuce, and starting again."],
    "other": ["I am not in charge of the ducks. Nobody is in charge of the ducks. That is rather the thing about them.",
              "Your complaint has been passed to the ducks, who have considered it carefully and eaten it."],
}
LETTER_OPINION = {
    "love": ["There is nobody better than {first}. You may tell {them} I said so, but not when I am in the room.", "{first} is the best thing about this village, and I am including the pub."],
    "like": ["I have a lot of time for {first}. Not all day, but a lot.", "{first} is all right. I don't say that about many people. I have a list."],
    "neither": ["{name}? I nod. {first} nods. It works very well and I would not want to spoil it.", "I have no opinion of {first}, and I hope {first} would say the same of me."],
    "dislike": ["I would rather not say anything about {first}. I notice that I have started a new sheet of paper, however.", "{first} means well. I am told that {first} means well."],
    "loathe": ["I will not have that name in the house. I have cut it out of your letter and put it on the fire.", "You ask me about {first}. I had been having quite a nice morning."],
}
LETTER_NEWS = {
    "engaged": ["You will have heard about me and {first}. I keep looking at the calendar, and it keeps being true."],
    "courting": ["I have been seeing something of {first}. We walked round the pond, and then nobody could think of a reason to stop.", "If you see {first}, don't say that I mentioned {them}. Or do. No, don't."],
    "feud": ["I am not speaking to {first}. You need not ask why. I will tell you.", "{first} and I are not on terms. I cross the road, and then {first} crosses the road, and we have the same trouble on the other side."],
}
LETTER_JOB = {
    "postie": "I delivered this one myself. It felt very odd putting it in the bag. I nearly said good morning to me.",
    "vicar": "There are nine hymn books missing, and I am trying to think of a way of bringing it up in a sermon.",
    "baker": "You must forgive the flour. It gets into everything. I found some in a clock.",
    "landlord": "Somebody has walked off with one of my beer mats, and I should like it known that I count them.",
    "constable": "There is very little crime here, so please take this as an official request not to start any.",
    "teacher": "I have thirty spellings to mark, and all of them are of the same word.",
    "farmer": "One of the cows has learned how to open the gate. She has not told the others yet.",
    "doctor": "I cannot discuss my patients, but do keep away from anybody who offers to show you their toe.",
    "gardener": "I have done the edges. I would be obliged if everybody kept off the edges.",
    "novelist": "The novel is going well. I have changed the name on the front, and only the inside is left to do.",
    "computers": "I have turned it off and on again. That is all I am at liberty to say.",
    "potter": "It was going to be a vase. It is now a dish. By Friday I expect it will be an ashtray.",
    "shopkeeper": "We have run out of string. If anybody asks, I said it would be in on Friday.",
}
LETTER_STRANGER = ["How did you know that I was here? Who told you to write? I am on holiday. People go on holiday.",
                   "Thank you for your letter. I am not able to answer any questions at present, including the one about how I am.",
                   "I think you have the wrong person. I often am the wrong person. Please burn this."]
LETTER_CHILD = {
    "how": ["I am fine. I have a wobbly tooth. I have named it.", "I am good most of the time."],
    "neighbour": ["That is all I know."],
    "admire": ["Thank you. I am very good at it. I am better than the grown ups.", "Thank you for my letter. It is my first one so I ate the stamp."],
    "advice": ["If you are sad you should have a biscuit. If you are not sad you should have a biscuit.", "You should ask a grown up. Not my ones."],
    "yesterday": ["I did lots of things.", "I will tell you but it is long."],
    "young": ["I am still young. Ask me again when I am a hundred.", "When I was little I was smaller."],
    "gossip": ["I am not allowed to say. I will say it small.", "Grown ups stop talking when I come in so I have to hide."],
    "complain": ["The ducks are my friends. I told them what you said. They know where you live.", "You are wrong about the ducks."],
}
LETTER_CLOSE = {
    "new": ["Yours faithfully", "Yours, somewhat surprised", "Yours sincerely"],
    "known": ["Yours as ever", "With good wishes", "Yours, and mind how you go"],
    "warm": ["Your friend", "Ever yours", "With love, if that is allowed"],
    "child": ["From", "Love from", "Goodbye from"],
}
LETTER_PS = {
    "chatty": "There was something else, and I will think of it as soon as I have licked the envelope. It was a good one, too.",
    "nosy": "I could not help noticing your handwriting. Were you sitting down?",
    "kind": "I have put a biscuit in. If it is crumbs, it was a biscuit.",
    "grumpy": "The price of stamps is a disgrace.",
    "shy": "You need not reply. I would not mind if you did.",
    "proud": "Please note the paper. It was a prize.",
    "dreamy": "I have just seen a cloud that looks like your letter.",
    "tidy": "Please return the envelope. It can be used again.",
    "daring": "I posted this from the top of a wall.",
    "honest": "Your spelling is not what it might be.",
    "early": "Written at ten to five in the morning. Lovely and quiet.",
    "nightowl": "Written at half past two in the morning. Lovely and quiet.",
}


# ---------------------------------------------------------------------------
# The snowman
# ---------------------------------------------------------------------------
SNOWMEN = ["Kevin", "Sir Walter Drift", "Big Susan", "Mr Cold", "Lady Slush", "Uncle Keith", "The Admiral", "Gerald", "Cousin Doreen",
           "{first}, after {first} {last}, who has not been told", "Not {first} {last}, whatever anybody says", "Professor Frost", "Little Barry"]
SNOW_HATS = {"none": "no hat", "bucket": "a bucket", "top": "a top hat from the dressing-up box"}
SNOW_NOSES = {"carrot": "a carrot", "parsnip": "a parsnip", "sprout": "a sprout", "peg": "a clothes peg"}
SNOW_SCARVES = {"none": "no scarf", "red": "a red scarf", "mustard": "a mustard scarf", "plum": "a plum scarf", "tinsel": "tinsel"}
SNOW_FACES = {"smile": "pleased", "surprised": "surprised", "stern": "disappointed in you", "wink": "up to something"}
SNOW_ARRIVALS = ["have built a snowman on the green. It is called {name}, and it has no hat.", "have built another snowman. It is called {name}. It has been told nothing about the last one.",
                 "have put up a snowman called {name}, who is leaning slightly, and has no hat.", "have rolled up most of the green and called it {name}.",
                 "have made a snowman. It is called {name}, and its head is the third one they tried."]
SNOW_WARNINGS = ["{name} is thinner than yesterday, and nobody likes to mention it.", "{name} has started to lean, and says it is nothing.", "{name} has a drip on the end of its nose.",
                 "{name} is standing in a puddle, and everybody is being very cheerful in front of it."]
SNOW_EPITAPHS = ["There will be a short silence at the pub.", "The ducks have been told.", "It is what anybody would have wanted, apart from staying.",
                 "The children have been given a biscuit.", "People are saying that it is in a better place, by which they mean the pond.",
                 "One of the cats is sitting where it was.", "Somebody has put a flower there, and somebody else has put a bucket."]
SNOW_REMARKS = {
    "chatty": "I had a lovely talk with {name}. Such a good listener.",
    "nosy": "Whose carrots are they using? That's what I'd like to know. I've counted mine.",
    "kind": "I took {name} a hot water bottle. I see now that I shouldn't have.",
    "grumpy": "It hasn't done a day's work since it got here.",
    "shy": "It's nice having somebody on the green who doesn't say good morning.",
    "proud": "I built a bigger one in 1987. There was a photograph.",
    "dreamy": "I think {name} moved. Only a bit. It was looking at the moon.",
    "tidy": "Somebody will have to mop that up, and we all know who.",
    "daring": "I dared {name} to go in the pond. It'll get there in the end.",
    "honest": "The head's too big. I told it so.",
    "early": "I say good morning to {name} at five o'clock. It's the only other one up.",
    "nightowl": "It's very good company after midnight. It doesn't mind the owl.",
}


# ---------------------------------------------------------------------------
# Skating on the pond
# ---------------------------------------------------------------------------
SKATE_FIGURES = {   # what it is called, and what it starts from, out of six
    "eight": ("a figure of eight", 4.4), "star": ("a star", 4.6), "heart": ("a heart", 4.4), "spiral": ("a spiral", 4.2),
    "circle": ("a circle", 3.8), "loop": ("a loop the loop", 3.6), "triangle": ("a triangle", 3.5), "square": ("a square", 3.5),
    "wave": ("a wavy line", 3.2), "zigzag": ("a zigzag", 3.2), "modern": ("something modern", 3.0), "potato": ("a potato", 2.8),
    "scribble": ("a scribble", 2.2), "line": ("a straight line into the reeds", 1.8),
}
SKATE_TASTES = {    # what each sort of judge says: when it was their sort of thing, and when it was not
    "chatty": ("I had time to tell the others all about my knee. Marvellous.", "Over before I'd finished my sentence."),
    "nosy": ("It crossed itself. I do like to see where a line has been.", "It never once crossed its own path. What is it hiding?"),
    "kind": ("I'd have given it six for turning up.", "I'm sure it was lovely."),
    "grumpy": ("Hm.", "I've seen better from a duck."),
    "shy": ("Short. Thank you.", "It went on a long time, with everybody looking."),
    "proud": ("Very nearly as good as mine, in 1987.", "I'd have attempted something harder. I have, in fact."),
    "dreamy": ("Round and round. I forgot I was judging.", "It had corners in its heart."),
    "tidy": ("It finished exactly where it started. I could weep.", "The ends don't meet. The ends don't MEET."),
    "daring": ("Danger! At last!", "Nobody was ever in any peril."),
    "honest": ("That was a clean line, and I say so.", "It wobbled. You all saw it wobble."),
    "early": ("Skated before noon, as it should be.", "By this time of day the best of the ice has gone."),
    "nightowl": ("Ice wants a bit of dusk on it.", "Too early. I could hardly see it for daylight."),
}
SKATE_FALLS = ["{first} would like it known that the ice moved.", "{first} got up at once and bowed, which is the main thing.",
               "{first} stayed down for a while, to look at the sky.", "The ducks applauded.", "{first} says that it was part of the figure."]


# ---------------------------------------------------------------------------
# The stalls at the Village Fete
# ---------------------------------------------------------------------------
FETE_CAKES = {      # what it is, and what an ordinary one weighs, in ounces
    "sponge": ("a Victoria sponge", 30), "lemon": ("a lemon drizzle cake", 38), "chocolate": ("a chocolate cake", 50), "fruit": ("a fruit cake", 84),
}
CAKE_GUESSERS = {   # how far out they tend to be, one way and then either way, and what they said as they wrote it down
    "honest": (0, 0.04, "I weighed one like it once, and I say so openly."),
    "nosy": (0, 0.06, "I may have picked it up while nobody was looking."),
    "tidy": (0, 0.06, "I counted the eggs and allowed for the plate."),
    "early": (0, 0.1, "I was here at nine, when it was still warm."),
    "shy": (-0.06, 0.12, "I didn't like to stare at it."),
    "kind": (-0.25, 0.06, "I put a bit less than I thought. It seemed rude not to."),
    "grumpy": (0.4, 0.08, "It'll be like lead. It was last year."),
    "chatty": (0, 0.25, "I asked everybody, and then I averaged them. Or was it the other way about?"),
    "nightowl": (0, 0.28, "What time is it? What cake?"),
    "proud": (0.2, 0.28, "I am never wrong about cake."),
    "daring": (0, 0.5, "I shut my eyes and wrote down a number!"),
    "dreamy": (0, 0.5, "It looked like a cloud, so I put what a cloud weighs."),
}
DOG_PRIZES = {
    "waggiest": ("Waggiest tail", "Judged on speed, breadth, and what gets knocked over."),
    "owner": ("Dog most like its owner", "To be handled with tact."),
    "home": ("Dog the judge would most like to take home", "This is not an offer, whatever the owner says."),
}
DOG_TURNS = [
    "{dog} sat when told to, stayed when told to, and winked.", "{dog} ate the rosette for second place.", "{dog} has been round the ring twice and is now running it.",
    "{dog} brought {owner} a stick. It was one of the legs of the cake stall.", "{dog} would not walk, and was carried round by {owner} like a tray.",
    "{dog} wagged so hard that a scout fell over.", "{dog} howled along with the brass band, and was the better of the two.", "{dog} shook hands with everybody, including the tent pole.",
    "{dog} found a sausage that nobody else had known about, and was very moved.", "{dog} lay down in the middle of the ring and is thought to be asleep.",
    "{dog} did everything that {owner} said, about a minute afterwards.", "{dog} is wearing a bow tie, and {owner} is wearing the same one.",
]
DOG_WINS = ["{owner} cried. {dog} ate the card.", "There was applause, and a certain amount of sniffing.", "{dog} did a lap of honour, and has not come back."]
DOG_AGAIN = ["", "{dog} again. There was a murmur.", "{dog} once more. {owner} has started to make a speech."]
SHY_SAYS = ["Not one. A man in the next field has asked you to stop.", "One coconut. It may have been about to fall off anyway.", "Two. The stallholder has stopped smiling.",
            "Three! That is a prize, and the prize is a coconut.", "Four! Every one that isn't glued on. The stallholder would like a word."]


# ---------------------------------------------------------------------------
# The Easter egg hunt
# ---------------------------------------------------------------------------
NUMBERS = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
EGG_CLUES = {
    "church": "I could have reached this one from the pulpit, with a longer arm.", "pub": "Hiding eggs is thirsty work. I leaned on a wall to think about it.",
    "shop": "This one is next to a great many things that cost more than they did last year.", "bakery": "It smelled of buns, and I was very brave.",
    "school": "By the wall that the seven times table is kept behind.", "hall": "Where the raffle is drawn, but on the outside.",
    "surgery": "Somebody inside was saying \u2018aah\u2019.", "farm": "Something mooed at me. I put the egg down and left.",
    "bench": "Sit down for a minute. You are nearly on it.", "churchyard": "It is among people who can be trusted not to tell.",
    "pond": "The ducks know, and one of them has been sitting on it.", "bridge": "On the near bank. If it rolls, it belongs to the sea.",
    "shed": "With the rakes, where a marrow might mistake it for a relation.", "scarecrow": "A person in a field held out both arms, and said nothing. I took it as permission.",
    "wood": "You will not see it for the trees. It is at the foot of the last one.",
}
EGG_HOMES = ["By a wall belonging to {name}, who was in the bath, and singing.", "Beside {name}\u2019s cottage. I knocked something over, and blamed a cat.",
             "Under the end window at {name}\u2019s. The curtains moved. I waved."]
EGG_NOTES = [
    "Painted by {first}, who has included the vicar. The vicar has not noticed.", "Painted by {first}, in the dark, by the look of it.",
    "Painted by {first}. It is signed, dated, and numbered one of one.", "{first} painted this, and is not happy with the back of it.",
    "{first} painted this one while on the telephone.", "Painted by {first}, who had meant to have it for breakfast.",
    "The work of {first}, who used up the paint from the kitchen window.", "Painted by {first}. A second name has been scratched out.",
    "{first} says that it is a view of the village from above. It is a very good likeness of an egg.", "Painted by {first}. It rattles.",
    "Painted by {first}, who asks for it to be sent back afterwards.", "{first} painted this. There is a thumb print, which is also {first}\u2019s.",
    "Painted by {first}. On the bottom, very small, it says \u2018help\u2019.", "By {first}, after a famous painting, though not very closely after.",
]


# ---------------------------------------------------------------------------
# The Pancake Race
# ---------------------------------------------------------------------------
PANCAKE_PACE = {    # seconds, compared with everybody else
    "daring": -1.6, "early": -0.8, "proud": -0.6, "nosy": 0.2, "honest": 0, "kind": 1.0, "chatty": 1.2, "tidy": 0.8, "shy": -0.4, "grumpy": 0.9, "dreamy": 2.2, "nightowl": 1.8,
}
PANCAKE_TALK = {
    "daring": "I'm going to toss it over the church.", "early": "I've been round four times already. It's my third pancake.", "proud": "I have my own pan. It was my grandmother's. She never lost.",
    "nosy": "What have you put in yours?", "honest": "I bought mine, and I'll say so if asked.", "kind": "If anybody drops theirs, they can have mine.",
    "chatty": "I told them I'd run if I could keep talking, and they said nobody had ever managed to stop me.", "tidy": "I shall be wearing gloves.", "shy": "I run quite fast, to get it over with.",
    "grumpy": "It's a waste of lemon.", "dreamy": "Look, that cloud is a pancake.", "nightowl": "Is it always this bright?",
}
PANCAKE_PLACES = ["First! Against people who have been training since Christmas.", "Second. The winner is being very nice about it, which is worse.", "Third, and there is a ribbon for that, though it is brown.",
                  "Fourth. A respectable place, and nobody will ever mention it.", "Fifth. You did overtake a dog.", "Last, but the pancake was generally admired."]


# ---------------------------------------------------------------------------
# Private diaries
# ---------------------------------------------------------------------------
DIARY_PLACES = ["under the mattress", "behind the clock", "in the piano stool", "inside a book about drainage", "in the bread bin", "under the good towels", "in a biscuit tin marked “Nails”",
                "behind the jam", "in the left wellington", "on top of the wardrobe", "beneath the cat", "in the grandfather clock", "inside the good teapot", "behind a loose brick", "with the seed packets", "in a hatbox, under the hat", "among the cookery books", "in the coal scuttle", "down the back of the sofa",
                "in a drawer marked “String”", "behind the bath", "inside a stuffed owl", "in the shed, under the shed things", "in the oven, which is a risk", "with the Christmas decorations"]
DIARY_SUSPICION = [
    ["This book was not quite where I left it.", "Somebody has moved the ribbon in this diary. It may have been me.", "There is a thumbprint on yesterday. I do not think it is my thumb."],
    ["This has been moved AGAIN. I have left a hair across the cover.", "If anybody is reading this, I know who you are. (I do not know who they are.)", "Somebody is reading this. Good evening."]]
DIARY_HIDING = ["The hair has gone from the cover. That settles it. This is going somewhere else, and I shall not be writing down where.",
                "Somebody has been reading this, and they have not even had the decency to correct the spelling. I am moving it.",
                "To whoever it is: I hope you enjoyed yourself. This book is going away for a week."]
DIARY_GUILT = ["I did not sleep well, and I would rather not say why.", "I have done something that I am not proud of. I shall not write it down, even here.", "If anybody asks, I was in bed.",
               "I keep thinking that somebody knows. Nobody has said anything. That is how I can tell."]
DIARY_FOND = ["{first} said good morning to me. I said “Tuesday”.", "Saw {first} from the window. Moved to the other window.", "{first} has a very nice way of closing a gate.",
              "I have worked out that {first} goes to the shop at about eleven. It is a coincidence that I do too.", "I nearly said something to {first}. I asked about the bins instead.",
              "{first} laughed at my joke. I have been trying to remember what the joke was.", "I would not say that I think about {first} a lot. I would not say it to {them}, anyway."]
DIARY_CROSS = ["Saw {first}. Crossed the road. Had to cross back, as I live on that side.", "I have nothing to say about {first}. I have started a separate notebook for it.", "{first} waved. I expect it was a mistake.",
               "I was perfectly civil to {first}. It took it out of me.", "{first} is still here, I see."]
DIARY_BIRTHDAY = ["I am {age} today. I do not feel any different, but the chair does.", "{age} today. There was cake. I was asked how old I was, and there was a pause.", "It is my birthday. I am {age}, and I got socks."]
DIARY_KINDNESS = ["{first} was very good about it.", "{first} helped, and has not mentioned it since. I shall remember that.", "Thank goodness for {first}."]
DIARY_LAUGHED = ["{first} laughed. I shall not forget it.", "{first} thought it was funny. {first} would.", "I could hear {first} laughing from quite a long way off."]
DIARY_UNSEEN = ["Nobody saw.", "I do not believe that anybody noticed.", "There were no witnesses, so that is the end of it."]
DIARY_SEEN = ["I expect that I shall hear about it.", "People saw. It will be all round the village by Thursday.", "It was not a large thing, but give them a week."]
DIARY_RECORD = ["That is all that happened.", "I was there, and they were not.", "I have written it here so that somebody has it right.", "I do not know where they get it from."]
DIARY_TOLD = ["I am told that", "It is all round the village that", "I heard today that", "They are saying that", "Guess what? No, you are a book. Well,"]
DIARY_DULL = ["I have been thinking of doing it myself.", "I had hoped for something better.", "I said that it was early days.", "Nobody seemed to know what to say after that.", "I suppose that somebody has to."]
DIARY_HEARD = ["I am not one to gossip, so I only told four people.", "It does not sound likely, but I hope that it is true.", "I never would have thought it. I have thought about little else.", "I may have improved it slightly when I passed it on.",
               "I said “No!” in the right place.", "I had to sit down.", "I have promised not to tell anybody, so I am telling you."]
DIARY_WENT = {
    "chatty": "I hardly got a word in, apart from the ones I said.", "nosy": "I sat where I could see who was with whom.", "kind": "I stayed behind to put the chairs away.", "grumpy": "It was no better than last time, and I shall go to the next one.",
    "shy": "Somebody spoke to me, but I got through it.", "proud": "Several people were glad to see me, and I let them say so.", "dreamy": "I am told that I enjoyed it.", "tidy": "The tablecloth was crooked, and I was the only one suffering.",
    "daring": "It could have done with a rope.", "honest": "I told them what I thought of it. They had not asked.", "early": "I was there forty minutes before anybody else.", "nightowl": "It was over just as I was waking up.",
}
DIARY_MUSINGS = {
    "chatty": ["I tried saying nothing for an hour. It was eleven minutes.", "Had a lovely talk with somebody at the bus stop. There is no bus on that day, so we had plenty of time.", "I must learn to listen. I have told several people so.", "Said hello to eleven people and a scarecrow. The scarecrow was the best listener.", "I rang my sister, and she put the phone down on the table. I could hear the kettle.", "I told the butcher about my knee. I told my knee about the butcher."],
    "nosy": ["Next door had a parcel. It was flat. I have ruled out a trumpet.", "Four different people went past before nine. I have it all written down elsewhere.", "Somebody has new curtains, and has not said a word to anyone. What are they behind?", "There was a light on at the wrong time in a house that I shall not name. Third from the left.", "I walked past slowly. Then I had to walk past again, as I had forgotten something.", "I now have the binoculars for the birds. There are very few birds."],
    "kind": ["I lent the ladder out. I now have no ladder, but I have a jar of chutney.", "There was a snail on the path. I moved it. It has come back.", "I have made too much soup again. I know four doors to leave it at.", "Gave my umbrella away. It then rained, which only proves that it was needed.", "I told everybody that their scones were the best. It has caused trouble.", "I let four people go ahead of me at the shop. There was nothing left by then but soap."],
    "grumpy": ["Nothing went wrong today. I don't trust it.", "There is far too much birdsong, and none of it is any good.", "I was asked how I was. I told them. They will not do that again.", "Somebody whistled. I have written to the paper.", "They have changed the biscuits. They say that they haven't.", "A bicycle went past. It rang at me."],
    "shy": ["I had a whole conversation ready for the shop. They only asked if I wanted a bag.", "Hid behind a hedge from somebody. They were hiding there too. We nodded.", "A quiet day. I should like another, please.", "The doorbell rang. I lay on the floor until it was over.", "Somebody complimented my scarf. I have put the scarf away.", "I waved at somebody. They were waving at somebody else. I may have to move."],
    "proud": ["I did not mention the trophy once today. I should like that noted.", "Dusted the certificates. There are nine, if you count the swimming.", "Somebody asked for my advice. They were asking the way, but still.", "Two people stopped to look at my front door. I had been standing next to it for an hour.", "I let somebody else win at cards. I then explained this to them.", "I have been told that I am modest. I said that nobody is more so."],
    "dreamy": ["There was a cloud like a teapot. By the time I had found somebody to show, it was a boot.", "I went upstairs for something. I am still upstairs.", "I forgot lunch. Or else it was very light.", "I watched the river. It went past. It was still going when I left.", "I put the milk in the airing cupboard. I have not found out where the towels went.", "I had a good idea at breakfast, but it had gone by toast."],
    "tidy": ["Did the spoons. They now all face the same way, and I feel much better.", "I have alphabetised the seeds. There was some trouble over the runner beans.", "Swept the path. A leaf fell. We looked at each other.", "Folded everything. Then I found one more thing, and had to begin again.", "The jars now go from small to large. I went back downstairs to look at them.", "Found a crumb. We need not go into where."],
    "daring": ["I have worked out how to get onto the hall roof. I have not worked out why.", "Went the long way round, over things.", "I ate the yoghurt. The date on it was only an opinion.", "Jumped the ditch. Mostly.", "I have bought a longer rope.", "I was told not to touch it. It was quite warm."],
    "honest": ["I was asked if I liked the hat. We are not speaking now.", "Told the truth all day. It was tiring for everybody.", "I found a penny and handed it in. The constable did not know what to do with it.", "Somebody asked how old I thought they were. I shall be more careful when they ask the next question.", "I took back a library book, and told them about the jam.", "I said that it was the worst cake I had ever eaten. It was my own cake."],
    "early": ["Up at five. Nobody to tell about it until eight.", "Saw the sunrise. It was wasted on everyone else.", "I have had a full day, and it is only half past nine in the morning as I write most of this.", "I had swept the step before the milk came. The milk was impressed.", "In bed by half past nine, writing this. The sun has no staying power.", "I met nobody at all between five and seven. They do not know what they are missing, and I have told them."],
    "nightowl": ["It is late, and I have just had my best idea. It is about shelves.", "The moon was out. We had a sandwich.", "I am told that there was a morning today. I shall take their word for it.", "The owl and I are on nodding terms.", "I went for a walk at midnight. I met a hedgehog, and we were both a little embarrassed.", "Breakfast at two. I call it breakfast."],
}
DIARY_CHILD = ["Nothing hapened. I had toast.", "This is PRIVATE. If you are reading this you are a sausage.", "I saw a worm. It was a good one.", "I am going to be an explorer. I am not allowed past the bridge.", "We had peas. I counted them. There were 31 and then there were none.",
               "I have a secret but I have forgotten it.", "I found a stick. It is my best stick now. The old one knows.", "I asked why eleven times today. The record is forty.", "I was good until eleven o'clock.", "I put a note in a bottle and put it in the river. It said hello from me.", "I lost a tooth. I found it again. It was in the bun.", "I beleive there is a troll. He has a coat."]
DIARY_WEATHER = {
    "snow": ["Snow. I have looked at it from every window.", "Still snow about. The village looks as though it has been put away for the winter.", "More snow than yesterday, or else I am shorter.", "I cleared the path. It has been put back.", "Somebody has thrown a snowball at my window. I have kept it, as evidence.", "Everything is white, including next door's car, which is an improvement.", "The snow squeaks. I went out twice to check."],
    "storm": ["A proper storm. Something of mine is now in somebody else's garden.", "Wind and thunder. I have counted the roof tiles, from indoors."],
    "rain": ["Rain. The good sort, straight down.", "It rained, and I got the washing in eleven seconds too late.", "Wet. The ducks were unbearable about it.", "Rained all the time that I was out, and not at all while I was in."],
    "fog": ["Fog. I said hello to a post.", "Fog all over. It was rather nice not to be able to see anybody."],
    "drizzle": ["Drizzle. It never quite makes up its mind here.", "Damp, but not enough to complain about properly."],
    "cold": ["Cold. I wore the second jumper over the first.", "Bitter out. The kettle has hardly been off."],
    "warm": ["Hot. I sat in the shade and disagreed with it.", "Lovely and warm. Everybody says it won't last, and they look pleased about it."],
    "nothing": ["Ordinary sort of weather.", "The weather was nothing to write about, so I shan't.", "A nice plain day.", "There was some weather, but it went round us.", "The sky was up, as usual."],
}


# ---------------------------------------------------------------------------
# The jigsaw in the pub
# ---------------------------------------------------------------------------
JIGSAWS = [         # which picture (see SCENES in jigsaw.js), and what it says on the lid
    ("christmas", "“Christmas on the Green”"), ("fete", "“A Summer Fete”"), ("church", "“Church in Springtime”"), ("bridge", "“Old Bridge, Autumn”"), ("snow", "“The Village Asleep Under Snow”"),
    ("pub", "“The Dear Old Pub”"), ("pond", "“Pond (Ducks Not Included)”"), ("farm", "“Harvest Time”"), ("mayday", "“Round the Maypole”"), ("wood", "“Mostly Trees (Difficult)”"),
]
JIGSAW_ENDINGS = ["having happened to find the last piece about their person. Nobody clapped.", "with a piece that they say was in their sleeve. It is a sleeveless cardigan.", "and has been told that everybody knew.",
                  "and took a bow. They were asked how long they had had it, and went to see about the fire.", "with a cry of “Well, look at that!” that had clearly been practised."]
JIGSAW_HELP = ["{first} put one in without even stopping. It was the one that you had been holding.", "{first} said that you want to do the edges first, and then did one from the middle.", "{first} found one straight away, and has been insufferable since.",
               "{first} tried nine, and the ninth went in. It took a thump.", "{first} said “sky”, and was right.", "{first} put one in, and then took your seat.", "{first} said that they never do jigsaws, and did a bit of the roof."]
JIGSAW_POCKETS = ["a conker, two buttons and a boiled sweet with a history", "a length of string, and a shorter length of string", "nothing at all, which they thought was suspicious too", "a shopping list that says only “ham?”",
                  "a different piece, from a different jigsaw", "three left gloves", "a tape measure, and an apple with one bite out of it", "a bus ticket from 1987", "some birdseed, and a surprised look"]


# ---------------------------------------------------------------------------
# The museum
# ---------------------------------------------------------------------------
MUSEUM_FIRST = [     # a drawing (see EXHIBITS in museum.js), what it is, and what the card says
    ("stone", "A stone", "Given by the field. There are others, but this is the one we have."),
    ("card", "A card", "This card shows where the other stone was."),
]
MUSEUM_OBJECTS = {   # what is left over from each sort of incident
    "wheelie": ("lid", "The lid of a bin"), "sausage": ("sausage", "A sausage, varnished"), "bun": ("bun", "An iced bun"), "pond": ("boot", "A boot, still damp"), "marrow": ("marrow", "A marrow"),
    "swan": ("feather", "A swan's feather"), "goose": ("feather", "A goose feather"), "scone": ("scone", "A scone, burnt"), "hat": ("hat", "A hat"), "letter": ("envelope", "An envelope"), "darts": ("dart", "A dart"),
    "parcel": ("parcel", "Some brown paper, and what was in it"), "coin": ("penny", "An old penny"), "bicycle": ("bell", "The bell from a bicycle"), "biscuit": ("biscuit", "A biscuit. There were two"),
    "bees": ("bee", "A bee, resting"), "kettle": ("teapot", "The hall teapot, mended"), "crossword": ("pencil", "A pencil, chewed"), "loaf": ("loaf", "A loaf, now very hard"), "scarf": ("scarf", "A scarf"),
    "kite": ("kite", "A small kite"), "crumpet": ("crumpet", "A crumpet, butter side down"), "conker": ("conker", "A conker"), "mushroom": ("mushroom", "A mushroom. Do not lick"), "icecream": ("cone", "A cone"),
    "homework": ("book", "A reading book, returned late"), "egg": ("egg", "An egg, mostly"), "tooth": ("plaster", "A sticking plaster"), "telescope": ("telescope", "A telescope"),
    "change": ("penny", "Tuppence"), "pen": ("pencil", "The shop's pencil, on part of its string"), "postcard": ("card", "A postcard of a donkey, face down"), "wellington": ("boot", "A wellington, and some of the mud"),
    "joke": ("card", "A joke, written down"), "raffle": ("card", "A raffle ticket"), "magazine": ("book", "A magazine about tractors"), "crust": ("loaf", "The crusty end of a loaf"), "robin": ("feather", "A robin's feather"),
    "recipe": ("envelope", "A recipe, on the back of an envelope"), "fox": ("sandwich", "Part of a sandwich"),
}
MUSEUM_NEWS = ["The museum has a new exhibit: {name}. {curator} would like it known that the cabinet is dusted on Fridays.", "{curator} has found room in the museum for {name}. Something had to be moved a little to the left.",
               "New at the museum: {name}. Entry is free, and so far nobody has asked for more than that.", "{curator} has put {name} in the museum, with a card. People have been in to see if the card mentions them.",
               "{name} is now in the museum. {curator} has moved the lamp, so that you can see it, or in some cases so that you can’t.", "The museum has been given {name}. Nobody has said by whom, and {curator} has not asked.",
               "{curator} is showing people {name}, at the museum, whether or not they came in for that.", "There is something new in the museum cabinet: {name}. The old card has been turned over and used again.",
               "{curator} has written a card for {name}, which can now be seen in the museum, if you stand in the right place.", "{name} has gone into the museum. {curator} has roped it off, with string.", "The museum would like to thank whoever left {name} on the step.",
               "{curator} has put {name} next to the window, where the light is better, and then a bit further back, where it isn’t.", "{name} is in the museum. A child has asked what it does.", "The museum has {name} now, and {curator} has stopped answering the telephone with “hello”."]
GUILT = ["The mystery went unsolved for a week, and guilt did the rest.", "Nobody had worked it out, and in the end that was what hurt.", "After a week of being looked at by a cat, somebody had had enough.",
         "The constable had closed the notebook, and somebody opened it again.", "It came out over a cup of tea, as most things do.", "A week went by. There was a cough at the back of the shop."]
MUSEUM_CORRECTED = ["{first} wrote out a new card, sighing at every word.", "{first} said that it was a much better story before, and put it right.", "{first} asked how you could possibly know that, and then changed it.",
                    "{first} has corrected the card, in smaller writing."]
MUSEUM_COMMENTS = {
    "chatty": "I was only going to stay for a minute, and I told the curator so for an hour.", "nosy": "Very interesting. What is behind the cabinet?", "kind": "Lovely. I have left a cushion for the stone.",
    "grumpy": "Smaller than last time.", "shy": "I came when nobody was here. Thank you for nobody being here.", "proud": "I notice that I am not in it.", "dreamy": "I liked the one that looked like a cloud. I think it was the window.",
    "tidy": "The third card from the left is crooked. I have dealt with it.", "daring": "I touched one.", "honest": "I did not enjoy it, but I was indoors.", "early": "You were shut. It was ten past five.", "nightowl": "Looks best with a torch.",
}


# ---------------------------------------------------------------------------
# The bell tower
# ---------------------------------------------------------------------------
BELL_LEAN = {"daring": -35, "early": -30, "chatty": -12, "proud": -10, "dreamy": 40, "nightowl": 30, "shy": 15, "grumpy": 10}      # thousandths of a second: minus is early
BELL_LEVELS = [45, 80, 130, 210, 600]      # how far out you may be, on average, for each of the remarks below
BELL_SAID = ["Beautifully struck. It sounded like one person with six arms.", "Very good. A cow stopped to listen.", "Not bad at all. You could tell what it was.", "It had its moments. They were not in order.", "People came out to see what had fallen over."]
BELL_QUOTES = [["I have waited eleven years for that.", "Nobody say anything. Just listen to it stop."], ["You have done this before, or you have stood near somebody who has.", "We might let you do a wedding."],
               ["You're getting it. Don't look at the rope, look at the people.", "Better than my first go. I went up with mine."], ["The trick is to pull it when it is your turn.", "I followed you, and I should not have done."],
               ["We all have to start somewhere. It might be the handbells.", "The bats have left."]]
BELL_NEWS = ["The church bells were rung today without a single mistake that anybody noticed.", "Somebody rang the changes today, and did it so well that people stopped arguing to listen."]
BELL_COMPLAINTS = ["The church bells were rung today, in an order that has not been tried before.", "There was a noise from the church tower today. The vicar has explained that it was on purpose."]


# ---------------------------------------------------------------------------
# Different ways of saying the things that happen most weeks
# ---------------------------------------------------------------------------
OPENINGS_BY = ["{first} cut the ribbon, and then, by accident, some bunting.", "{first} cut the ribbon with the shop’s second-best scissors, on the ninth go.", "{first} made a speech. It was short, because the wind took the other pages.", "{first} pulled a cord, and a sheet came down, and so did the pole.",
           "{first} was going to cut the ribbon, but a goose had been through it.", "{first} declared it open, and then had to ask somebody to open it.", "{first} cut the ribbon. Several people have kept a piece, and it wasn’t a long ribbon.", "{first} said a few words, and one of them was “budget”."]
CONFRONTED = ["{who} was surprised to learn from {teller} that “{told}”.", "{teller} told {who}, in confidence, that “{told}”. There was a silence.", "{who} has heard from {teller} that “{told}”, and would have liked to be told sooner.",
              "“{told},” said {teller}, before noticing who was listening. It was {who}.", "{who} asked what everybody was laughing at. It turned out that “{told}”. {teller} had been saying so all day.",
              "{teller} let slip to {who} that “{told}”. {who} has asked for that in writing.",
              "“Is it true,” said {teller}, “that {told}?” {who} was the last person who should have been asked.", "{who} had a cup of tea halfway up when {teller} mentioned that “{told}”. It went down the wrong way.", "{teller} thought that {who} had gone, and hadn’t finished saying that “{told}”.", "“{told}.” That was {teller}, telling {who}, and slowing down towards the end.", "{who} went into it thoroughly with {teller}, who had only repeated what everybody was saying, which was that “{told}”.", "{teller} told {who} a very good story about “somebody”. It was that “{told}”, and {who} knew the ending.", "Word has got round to {who} that “{told}”. {teller} brought it, and stayed to watch.", "{who} has offered to tell {teller} what really happened. {teller} said that “{told}” was better.", "{teller} asked {who}, kindly, whether it was over now. The rest of the village thinks that “{told}”.", "“{told},” said {teller}. “That was me,” said {who}, “and it wasn’t like that at all.”"]
BIRTHDAYS = ["{name} is {age} today.", "{name} is {age} today, and has been told not to lift anything.", "It is {name}'s birthday. The cake says {age}, and so does {name}, when pressed.", "{name} has turned {age}. There was singing, and it was nearly together.",
             "{name} is {age} today, and got a scarf.",
              "{name} is {age} today, and says that it doesn’t feel any different, apart from the knees.", "Somebody has tied a balloon to {name}'s gate. It has {age} on it, in felt pen.", "{name} is {age} today. Everybody signed the card, and somebody signed it twice.", "It is {name}'s birthday, and the number of candles was {age}, until somebody opened the door.", "{name} is {age} today, and would rather that nobody made a fuss. They have noticed that nobody has.", "Today {name} is {age}. There was a cake, and there is now a plate."]
TRUCES = ["{a} and {b} are speaking again, neither being able to remember what it was about.", "{a} said good morning to {b}, by accident, and it seems to have ended the matter.", "{a} and {b} have agreed that it was the weather’s fault.",
          "{a} and {b} were both looking at the same cloud, and one of them said something about it. That was that.", "{b} held a gate open for {a}, for rather a long time. They are friends again, or at any rate neighbours.",
          "{a} found that nobody else in the village knew how {b}’s wheelbarrow worked, and it is all over.", "{a} and {b} have made it up, and are now both annoyed with somebody else.", "{a} laughed at something, and it was {b} who had said it. They have decided to leave it there."]
JIGSAW_NEARLY = ["The jigsaw at {pub} is finished, apart from one piece. Everybody has looked under the table, and at each other.", "There is one piece missing from the jigsaw at {pub}. All those present have said how odd that is.",
                 "The jigsaw at {pub} has a hole in it. Nobody has seen anything, and they all said so at once.", "Twenty-nine pieces of the jigsaw at {pub} are in. Somebody has suggested a search, and somebody else has gone home.",
              "The jigsaw at {pub} wants one more piece. They have looked in the dog.", "Everybody at {pub} is looking at the place where the last piece of the jigsaw ought to be. One of them isn’t looking very hard.", "The last piece of the jigsaw at {pub} was there at lunchtime. Three people are sure of it, and one is very sure.", "There is a gap in the jigsaw at {pub}, and there is somebody who keeps saying what a nice evening it is."]
JIGSAW_NEW = ["There is a new jigsaw out on the corner table at {pub}. It is {title}, and all the pieces are said to be there.", "{title} is the new jigsaw at {pub}. Somebody has already lost their temper with the sky.",
              "Somebody has tipped out a new jigsaw at {pub}. The lid says {title}, and nobody is allowed to look at the lid.",
              "{title} is out on the corner table at {pub}. All of the edges were done in ten minutes, and it has gone quiet since.", "There is a new jigsaw at {pub}. It is {title}, and it was twenty pence at the jumble sale, which is a warning.", "The new jigsaw at {pub} is {title}. Two people have already claimed the same corner."]


# ---------------------------------------------------------------------------
# The Boxing Day football match
# ---------------------------------------------------------------------------
FOOTBALL_STRAIGHT = {"honest": 0.25, "kind": 0.12, "shy": 0.1, "tidy": 0.1, "daring": -0.25, "nosy": -0.2, "chatty": -0.1, "grumpy": -0.15, "nightowl": -0.35}      # how likely they are to kick it where they are looking
FOOTBALL_TALK = {
    "honest": "I'm going to kick it where I'm looking. It seems only fair.", "daring": "Watch my eyes. Go on, watch them.", "nosy": "I've been studying you. You'll go the wrong way.", "kind": "Do say if it's too hard.",
    "grumpy": "I'm not telling you where it's going.", "shy": "Could everybody look somewhere else?", "chatty": "I'm not looking at anything in particular, am I? Am I?", "tidy": "I shall put it neatly in, and fetch it afterwards.",
    "proud": "I scored one of these in 1987. You may have read about it.", "dreamy": "Which one is our goal?", "early": "I've been warmed up since six.", "nightowl": "I can't see the ball. That might be the goal.",
}
FOOTBALL_SILENT = "Right, then."
FOOTBALL_AFTER = {
    "won": ["You won, just. You have been carried as far as the pub, and dropped.", "You won easily. They are talking about a plaque, or at least a mug."],
    "lost": ["You lost, but only just, and everybody has been very decent about it. You will hear about it until next December.", "You lost rather badly. Somebody has given you a satsuma."],
    "drew": ["Level again. Both sides have claimed it.", "Level again. Both sides have claimed it."],
}
FOOTBALL_NOTES = [
    "{a} scored with a thermos flask.", "{a} played the whole match in a paper hat.", "{a} was sent off for eating.", "{a} went in goal and was later found there.", "{a} headed the ball and has had to sit down.", "The ball was a sprout for some of it. {a} has apologised.",
    "{a} changed sides at half-time, for the better biscuits.", "A dog scored twice. {a} is claiming one of them.", "{a} blew the whistle, which was not theirs.", "{a} took a free kick and lost a slipper.",
]
GAZETTE_CAME = ["The {village} Gazette arrived, still warm.", "The {village} Gazette came through the door, and so did some of the hedge.", "The {village} Gazette is out. Everybody has turned to the back page first.", "The {village} Gazette arrived. Those who are in it have bought two.",
                "The {village} Gazette arrived, slightly chewed.", "The {village} Gazette is here, and denies everything it said last week.",
              "The {village} Gazette is out, and several people are reading it standing up.", "The {village} Gazette came early, and it was yesterday’s news by lunch.", "The {village} Gazette arrived. It has already been used to swat something.", "The {village} Gazette is out. There is a mistake in it, for people who like to find one.", "The {village} Gazette arrived upside down, and some say that it reads better.", "The {village} Gazette is here. Somebody has cut something out of every copy in the shop."]
FIRM_FRIENDS = ["{a} and {b} have become firm friends.", "{a} and {b} have become firm friends, and are finishing each other's biscuits.", "{a} and {b} are now firm friends. Neither of them can remember how it started.", "{a} and {b} have become such good friends that they have stopped being polite.",
                "{a} and {b} are thick as thieves these days, and nothing has been stolen yet.", "{a} and {b} have a joke that nobody else understands. They are firm friends now, and rather tiresome.",
                "{a} has lent {b} a book, and doesn't expect to see it again. They are firm friends.", "{a} and {b} went for a short walk, and came back four hours later as firm friends.", "{a} and {b} now sit next to each other without being asked to.",
                "{a} and {b} have found out that they dislike all the same people, and are firm friends.", "{a} has a mug at {b}'s house now. There is no going back from that.", "{a} and {b} waved to each other from opposite ends of the high street, for some time. They are firm friends."]
TWITCHING = ["{a} saw {it}, and told everybody twice.", "{a} saw {it}, and stood still for so long that somebody asked if anything was wrong.", "{a} saw {it}. By the evening it had been a good deal closer.", "{a} saw {it}, and whispered about it, at the top of their voice.",
             "{a} saw {it}, and had left the binoculars at home.", "{a} saw {it}, and wrote it on a hand, and then washed up.", "{a} saw {it}. It saw {first} first.", "{a} saw {it}, and would like everybody to stop asking whether it was a duck."]


# ---------------------------------------------------------------------------
# The Twelfth Night wassail
# ---------------------------------------------------------------------------
TREE_NAMES = ["Old Gregory", "The Duchess", "Aunt Prudence", "The Bishop", "Long Meg", "Captain Pippin", "Granny Russet", "The Leaning Major", "Lady Codlin", "Black Tom"]
TREE_HINTS = {      # what somebody will tell you about a tree, for each of the four tempers
    "flatter": ["That one came up better after the Queen's cousin admired it. It has been waiting for somebody else to.", "I told it that it was looking well, and it stood up straighter. I know what I saw.", "It leans towards the photographer. Every year."],
    "threaten": ["My grandfather used to walk up to it with an axe, whistling. Never had to use it. Forty baskets.", "It does nothing until it is frightened. We had a man here for the drains, with a saw, and it blossomed in March.", "You have to be firm with that one. It thinks we're soft."],
    "bribe": ["Somebody spilt a pint on its roots once, and it fruited until December.", "It never does anything for nothing, that tree. I respect that.", "I left my sandwiches under it, and they were gone, and we had a very good year. I say no more."],
    "joke": ["It shakes when the children fall over. That's not wind.", "I dropped a ladder on my foot under that tree, and it had blossom on it by teatime.", "The vicar read to it, and it sulked. It wants cheering up, if you ask me."],
}
WASSAIL_VERSES = [      # three verses of two lines. Any first line rhymes with any second line
    [dict(flatter="There never was a finer tree,", threaten="We've brought an axe for you to see,", bribe="There's cider here, and some for thee,", joke="A pigeon sat on you for tea,"),
     dict(flatter="So tall and fair for all to see!", threaten="And firewood's what you soon may be!", bribe="And cake, as much as you can... tree!", joke="And what it left fell down on me!")],
    [dict(flatter="We bow our heads to every bough,", threaten="The saw is sharp, we tell you now,", bribe="We've toast to hang on every bough,", joke="Last night you frightened Farmer's cow,"),
     dict(flatter="The King has none as fine, we vow!", threaten="So bear, or we will show you how!", bribe="And ale, if you will take it now!", joke="She's up a ladder even now!")],
    [dict(flatter="You are the glory of the shire here,", threaten="We burnt the last one, very near here,", bribe="We'll pour you half a pint of beer here,", joke="The vicar sang, and lost his ear here,"),
     dict(flatter="And people come for miles to peer here!", threaten="And there's a stump that you should fear here!", bribe="And twice as much, if you bear this year here!", joke="We've stuck it on a branch, just here, here!")],
]
TREE_ANSWERS = ["Nothing. {name} has the look of somebody waiting for a bus.", "{name} creaked, in a considering sort of way. It liked some of that.", "Every twig on {name} shivered at once, and there was no wind at all."]
APPLE_DAY = ["They have been put in one bowl, and people are being careful with them.", "There will be pies until Christmas.", "There are apples in the bath, the font and the Post Office. Please take some."]
APPLE_THANKS = ["Somebody has remembered who wrote the wassail in January.", "Some of the credit goes to whoever wrote the wassail in January.", "Whoever wrote the wassail in January has been asked to do it again, for ever."]


# ---------------------------------------------------------------------------
# Minding the shop. What is on the shelves, and ways of not quite asking for it.
# ---------------------------------------------------------------------------
SHELVES = {
    "candles": ["It's for when the lights go. No, not one of those with a switch. The dripping sort.", "I've made a cake, and somebody is going to be ninety. I shall need rather a lot.", "They go down as they go along. The vicar gets through dozens.", "The power's gone at our end, and I've been round twice with a match and burnt my fingers.", "It's a romantic supper. We want to be able to see each other, but not too well."],
    "string": ["Something to tie the gate up with until the gate is mended. It has been eleven years.", "How long is it, do you know? People are always asking.", "I've a parcel, and a balloon, and a trouser problem, and it'll do for all three.", "I've got a kite, and that's all I've got. It went without me.", "The cat likes to chase it. The beans like to climb it. I like to have some in my pocket."],
    "stamps": ["I want something with the King on it that I can lick.", "I've written to my sister, and I've stuck it down, and it's ready for the box, all but the corner.", "They're very small, they've gone up again, and they stick to your tongue.", "It's in the envelope, it's got the address on, and the postman still won't take it.", "My brother collects them. He won't let anybody use one."],
    "marmalade": ["It's for the toast. Not the red. The one with bits in.", "There's a bear who keeps it under his hat.", "Oranges, but after something has happened to them.", "It's for breakfast. She makes me eat it at the other end of the table, because of the peel.", "It's like jam, but it's cross about something."],
    "batteries": ["The wireless has died. It isn't the wireless's fault, it's what's inside.", "I put the last ones in the wrong way round, and now the wireless plays everything backwards.", "They come in twos, they've a plus at one end, and they're never the size you've got.", "The clock's stopped at ten past four, and I can't wind it, because it isn't that sort.", "My grandson had a toy drum for Christmas that plays itself. I took these out, and now I feel guilty."],
    "umbrella": ["I left the last one on a bus. And the one before that.", "It's indoors when it's wet, and it's with me when it's dry.", "Don't open it in here, will you? It's bad luck.", "The sky's gone black over Bill's mother's.", "It turned inside out by the church, and then it went without me."],
    "tea": ["We've run out. I don't need to say what of. You can see my hands shaking.", "There's been a bit of bad news, and somebody's put the kettle on, and now they're just looking at it.", "Leaves. Not from a tree. Well, from a sort of tree. From a long way off.", "Builder's. Strong enough to stand the spoon up in.", "It's four o'clock, and there's a pot, and there's a cup, and there's nothing to go between them."],
    "mousetrap": ["We have a visitor. He's very small, and he's had the cheese.", "It goes snap. I shall need you to load it for me.", "There's something behind the skirting board, and it's started a family.", "The cat has met him, and they've come to an arrangement. So it's down to me.", "You put a bit of cheese on it, and then you forget where you left it, and then you find it with your toe."],
    "birdseed": ["It's for my friends in the garden. They don't come in. They just look through the window.", "I put some out every morning, and a squirrel says thank you.", "The robin's been tapping on the glass. He's very particular.", "There's a chaffinch giving me such a look.", "They've had all the berries, and there's a frost coming, and I can't bear their little faces."],
    "soap": ["I've been under the tractor. As you can see. As you can smell.", "It was in the bath with me, and then it shot out from under me, and now I can't find it.", "It makes you clean, and it gets smaller the more you do it. There's a lesson there.", "It's for behind the ears. Not mine. His.", "I've had a word with my son about it. I've had several words. He thinks it's a sort of cheese."],
    "hot-water bottle": ["My feet are like ice, and my other half has started to complain.", "It wants filling, and hugging, and it goes cold at about four in the morning.", "It's rubber, it wobbles, and it wears a little knitted jacket.", "It's for my lap in the evenings. The dog's getting too heavy.", "I put the kettle on for it every night, and it's never once said thank you."],
    "matches": ["I've got the candles. I've got the fire laid. I've been sitting there in the dark, looking at it.", "They come in a little box, all facing the same way, with red hats on.", "You can only use each one once. I had a cousin like that.", "I want to light the stove, and I've been rubbing two sticks together since Sunday.", "They're for striking. No, nobody's walking out."],
    "light bulb": ["How many of us does it take to change one? Just me, as it happens, if you've got one.", "It's gone pop on the landing, and now I'm going up to bed by feel.", "It's what appears over your head when you have an idea. I've not needed one till now.", "I've been reading by the fridge.", "Bayonet, not screw. Pearl, not clear. Sixty, not forty. And he only wanted to see the stairs."],
    "wool": ["I've done one sleeve. I got a bit carried away, and it's nine feet long, and now I've run out.", "The sheep has finished with it, and I've got the needles.", "The cat had the last ball. She's behind the sofa with it now.", "It's for a scarf. I've done the first forty feet.", "Mustard, if you've got it. Two ounces. He'll have it on by Christmas, whether he likes it or not."],
    "glue": ["There's been an accident with a teapot. It was in one piece, and I'd like it to be again.", "I need something to join two things that don't want to be joined. No, not a vicar.", "Last time, I had to go to the doctor's with a chair.", "The sole's come off my shoe, and I don't hold with cobblers.", "It's for my model aeroplane. I'd got the last lot on the wings, and the table, and the cat."],
    "mints": ["I had the pickled onions last night, and I'm seeing somebody at six.", "They're for the sermon. You have to suck them quietly. It lasts me two, if he keeps it short.", "Something for my breath. The horse likes them too.", "They've got a hole in them. I like that. It's less to carry.", "I'm going to the dentist, and I'd like to make a good impression."],
    "pegs": ["It's a good drying day, and I've just watched a pair of long johns go over the church.", "They hold on to your smalls for you. There's a spring in them.", "I use them on the line. My nephew puts one on his nose.", "My sheets are in the next field, and the cow's wearing one.", "Wooden, please. The plastic ones ping."],
    "torch": ["I'm going to have a look in the loft. There's a noise. I want to be able to see it before it sees me.", "You hold it under your chin and frighten your sister with it.", "It's for finding the path home from the pub. It's got a button on the side.", "We're going to look for hedgehogs, and they don't come when it's light.", "Somebody's got to go down to the cellar, and I'd like to shine something ahead of them."],
    "dog biscuits": ["They're not for me. I did try one. They're bone-shaped, and they need salt.", "He sits. He gives a paw. He wants paying.", "Somebody at home has been a very good boy.", "He's got a wet nose, and he's got my slipper, and I want to make an exchange.", "He's been to the vet, and I promised him something. He heard me promise."],
    "pickled onions": ["It's for the ploughman's. Round, and brown, and they fight back.", "You have to chase them round the jar with a fork. They make your eyes water.", "I'm not planning on kissing anybody until Thursday.", "There's cheese, and there's a pork pie, and there's something missing. It makes a noise when you bite it.", "I had one at Christmas, and it's only just let me go."],
    "sticking plasters": ["It's nothing. It's hardly bleeding. Could I have the ones with the elephants on?", "I've been teaching myself to whittle.", "It's my heel. They're new shoes, and I've got as far as here in them.", "I've been having a disagreement with the cheese grater.", "He's come off his bicycle again. Both knees, this time, and an elbow."],
    "birthday card": ["It's my mother's big day tomorrow. By which I mean it's today. By which I mean it was yesterday.", "Something with a badger on the front, and nothing too friendly inside.", "I need to be able to write 'and many more of them', and mean it.", "He'll be forty, and he's not to know that we know.", "I've bought the socks. I need something to go with the socks, with a rhyme in it."],
    "reading glasses": ["Do you have... I can't quite make out the label. That's rather the point.", "I've looked everywhere for them. My wife says they were on my head, and then I sat down.", "Either my arms are getting shorter, or the newspaper is getting smaller.", "I've been putting the gravy in the coffee.", "I followed the recipe to the letter. It turned out to be the crossword."],
    "alarm clock": ["I keep waking up at the right time, but on the wrong day.", "I want something that will shout at me in the morning. I used to have a husband.", "Ours was the cockerel. We had him on Sunday, with gravy, and now I'm late for everything.", "I missed the bus. I missed it on Monday, as well. I'm going to miss it tomorrow, unless you've got something.", "It has a bell on top, and I hit it every day, and it still comes back for more."],
    "broom": ["It's for the path. The leaves come down, and I put them next door, and they come back.", "I've got a cat, and I've got a pointed hat, and I'd like to stop getting the bus.", "It has a long handle, and bristles, and it lives in the cupboard with my husband's boots."],
    "bucket": ["There's a hole in ours. Dear Liza says I'm to mend it, but I'd rather have another.", "The roof's letting in, and I've used all the saucepans.", "The cow's ready, and I've got the stool, and it's going everywhere."],
    "rubber gloves": ["It's the washing-up. My hands have gone like prunes.", "I've got to put my arm down the sink, and I don't want to know what's there.", "Yellow. They go up to the elbow. They squeak when you clap."],
    "scissors": ["I've got a coupon in the newspaper, and I've been trying to get it out with my teeth.", "I'm going to do my own fringe. No, I've thought about it.", "You're not to run with them."],
    "envelopes": ["I've written it, and I've folded it, and now everybody in the Post Office can read it.", "The ones with windows are for bills, and I want the other sort. For a love letter. It's for a friend.", "You lick the flap, and it's the worst taste in the world, and then you remember what you left out."],
    "honey": ["It's from the bees up at the allotments. They don't know that I'm buying it.", "It's for a sore throat. In hot water, with lemon. It's runny, and it's golden, and it gets on the door handles.", "The bear likes it. No, the other bear. The one with not much brain."],
    "sardines": ["They're in a tin, with no heads on, and it's more crowded than the bus on market day.", "You get a little key, and the key breaks, and then you're having toast.", "The cat's sitting by the cupboard with a fork."],
    "custard powder": ["I've got the crumble. I've had the crumble since one o'clock. It's just sitting there, dry.", "It's yellow, it's got lumps, and I wouldn't have a pudding without it.", "It comes in a tin, and you stir it into the milk, and you mustn't stop, not even if the house is on fire."],
    "nails": ["I've got the hammer. I've got the plank. I've got my thumb ready.", "The fence is lying down again. I'm going to have a bang at it.", "Two-inch. A quarter of a pound. The ones that go in straight, if you have them."],
    "tape measure": ["He says it's six foot, and I say it isn't, and there's a wardrobe stuck on the stairs.", "It's for my waist. I'd like one that's a bit generous.", "The marrow's definitely bigger. I want to be able to prove it."],
    "bootlaces": ["Mine have snapped, and I've come here with my feet curled up.", "They go through the little holes, and round the hooks, and under the door of the bus.", "I've been told to pull myself up by mine, and I've not got any."],
    "toothbrush": ["I'm staying at my sister's, and I'm not using hers again.", "The dog's had mine. His breath is lovely.", "Up and down, not side to side. Twice a day. Mine's got no hair left."],
    "comb": ["It's for my hair. Both of them.", "I want to look nice for the photograph. It's been a windy walk, and there's a twig in it.", "You can part with it, or you can put a bit of paper round it and play a tune."],
    "balloons": ["It's a party, and I've got plenty of breath.", "They're all colours, and they frighten the cat, and by Sunday they've gone wrinkly behind the settee.", "Red ones, if you can. You blow them up, and you let go, and they do something rude."],
    "playing cards": ["We had fifty-one, and it's been a very strange game of whist.", "It's for patience. I've got no patience left.", "Hearts, I like. It's the clubs that let me down."],
    "seeds": ["I'm going to have hollyhocks. It says so on the packet. It said so last year.", "You put them in the ground, and then the pigeons come, and then you buy some more.", "They're ever so small. You'd never think there was a cabbage in there."],
    "doormat": ["Everybody walks all over ours, and it's worn out.", "It says WELCOME, but not in a way that means it. It's for wiping your feet.", "There's mud right down the hall, and it's got his bootprints in it, and he says it was the dog."],
    "padlock": ["Somebody's been in my shed. They haven't taken anything. They tidied it.", "It comes with two little keys, and I shall lose them both, and then it'll be really secure.", "It's for the biscuit tin. I've tried asking nicely."],
    "whistle": ["I've been asked to referee, and all I've got is a loud cough.", "You blow it, and the dog comes. Not our dog. But a dog comes.", "It's got a pea in it. It isn't for eating."],
    "toilet paper": ["It's a bit delicate. We've had to start on the Gazette.", "It comes on a roll. You'd be surprised how quickly things get desperate.", "Soft, please. We had the other sort during the war, and nobody's forgotten."],
    "bicycle pump": ["I've gone flat. At the back. I've pushed it all the way from the bridge.", "It goes in, and it goes out, and my arm aches, and it's still squashy when you sit on the saddle.", "Everybody at our house gets about on two wheels, and none of them are round."],
    "gravy powder": ["I've done the beef, and I've done the potatoes, and I've made a hole in the middle for it.", "It's brown. It goes over everything on a Sunday. You can hide a sprout under it.", "You put it in the boat. No, not that sort of boat."],
    "eggs": ["I want half a dozen, and I've got to get home on a bicycle.", "They're for my breakfast. Four minutes, with soldiers.", "It's for a cake. You have to break them, or it doesn't work. Ask the hens."],
    "teapot": ["Ours has lost its spout. It just sort of floods.", "It's short, and it's stout. There's a handle, and there's a spout.", "It's got a cosy, and the cosy's all right. It's what was in the cosy that got dropped."],
}
COUNTER_PLAIN = ["Morning. Or is it?", "Oh, it's you. Well, never mind.", "I only came in for one thing.", "Now then.", "I won't keep you."]
COUNTER_OPENINGS = {
    "chatty": ["I can't stop. I've only been here since eight.", "You'll never guess who I've just seen. No, I'll tell you after."], "shy": ["(whispering) Is there anybody else in here?", "It's a bit embarrassing."], "grumpy": ["It used to be on that shelf. It used to be a proper shelf.", "I don't suppose you'll have it."],
    "nosy": ["What did the last one buy?", "So who's minding the back?"], "kind": ["No hurry. You look after yourself first.", "I've brought you a flapjack."], "proud": ["I dare say you know who I am.", "I'd like the best one you have, naturally."],
    "dreamy": ["Is this the shop? Oh, good.", "I had a list. I've made a boat out of it."], "tidy": ["That tin is a quarter of an inch out. I'll wait.", "I have the right money, in order of size."], "daring": ["I'll have the most dangerous one you've got.", "Go on, surprise me. But it does have to be this."],
    "honest": ["You're not as good at this as the usual one, are you?", "I'll say it straight out. Well, nearly."], "early": ["I was here at six. You weren't.", "I've been up for hours, and I still forgot it."], "nightowl": ["Is it always this light in here?", "I've only just got up. Don't rattle anything."],
}
COUNTER_RIGHT = {2: ["That's the very thing. How did you know?", "There. That wasn't so hard, was it?", "You're wasted out there. Keep the farthing.", "Yes! I've been trying to think what it was called since Tuesday."], 1: ["That's it. Why ever did you give me the other thing?", "At last. I'd nearly forgotten what I came for.", "That's the one. We got there together."]}
COUNTER_WRONG = ["What would I do with that? It says '{item}' on it.", "No. No, I've a cupboard full of those. Listen.", "Is that a joke? Let me put it another way.", "Not that. Although now you mention it. No. Not that.", "Bless you, no. I'll say it slowly."]
COUNTER_GONE = ["It was {wanted}. I'll try the next village.", "Never mind. It was only {wanted}. I'll go without, like we did in the old days.", "{wanted}. I wanted {wanted}. I don't know how I could have made it any plainer."]
COUNTER_VERDICTS = ["Not one mistake. You have been offered the job, a brown coat and a stool.", "Very good. The till is nearly right, and only one person is waiting outside to complain.", "Well, the shop is still here. Several things have gone to the wrong homes.", "You have been thanked, and asked to leave by the back."]
COUNTER_NEWS = ["Somebody minded the shop today and gave every single person what they wanted. It has never happened before.", "Everybody came out of the shop today with the right thing. One or two of them checked."]


# ---------------------------------------------------------------------------
# The walk across the marsh
# ---------------------------------------------------------------------------
MARSH_SUNK = ["{a} has gone in up to the knee. The leg has come back. The wellington has not.", "There was a noise like a kiss, and {a} is now wearing one wellington.", "{a} said 'It looks all right to me', and it wasn't.", "{a} has gone in, and come out, and is hopping.",
              "That was not grass. {a} would like everybody to stop laughing.", "The marsh has taken a wellington from {a}, and does not give receipts."]
MARSH_ARRIVED = ["Everybody has reached the pub, with both feet dry. The landlord has asked which way you came, and does not believe you.", "Everybody has reached the pub. One of them has one wet sock, and will be telling people about it.",
                 "Everybody has reached the pub, though two of them are sharing a pair of wellingtons.", "Everybody has reached the pub, eventually. The landlord has put newspaper down.", "Everybody has reached the pub. They have asked whether there is a road, and there is."]


# ---------------------------------------------------------------------------
# The jar in the church porch. "slips" are what is written, "favour" is what you can do
# about it, and "after" is what the news says, which never knows that it was you.
# ---------------------------------------------------------------------------
HOPES = {
    "sorry": dict(slips=["I said something I should not have said. I have thought of a better thing to say, but it has been too long now.", "I would like it to be over. I can't be the one to go first, because I said that I wouldn't.", "I cross the road so as not to meet somebody. It's a very small village, and I'm wearing out my shoes."],
                  favour="Put a note through {b}'s door that says 'Sorry', and is not signed", after="{b} has had a note that said 'Sorry', and went straight round to {a}, who had not written it, and was sorry too. They are speaking again."),
    "friend": dict(slips=["I would like somebody to sit next to. I don't mind if they talk.", "I know everybody, and I say good morning to all of them. It's the afternoons.", "I made too much soup again. It would be nice to make the right amount, for two."],
                   favour="Leave two cups out at the hall, and tell {first} and {b} separately that there is tea", after="{a} and {b} have found that they take their tea the same way. They were at it until somebody wanted to lock up."),
    "dog": dict(slips=["I talk to the kettle. I think I would rather talk to something that looks up.", "I have a hook by the door that's just right for a lead.", "I go for a walk every evening, and people look at me as though I've lost something."],
                favour="Mention {first} to the farmer, whose dog has had puppies", after="{a} opened the door to find a basket on the step, with {thing} in it. {thing} has already had one of the slippers."),
    "birthday": dict(slips=["It's my birthday soon. I'm not saying anything. I'm only saying that I'm not saying anything.", "I don't want any fuss made this year. A bit of fuss. Not none.", "I shall be a year older shortly, and I expect that nobody has noticed, and I'm quite all right."],
                     favour="Leave a card for {first}, signed 'From everybody'", after="{a} has had a birthday card signed 'From everybody', a little early, and has put it where people can see it from the road."),
    "hobby": dict(slips=["Everybody thinks that I only care about one thing. I should like to have a go at something else, and not be asked about it.", "I've done the same thing every Saturday for years, and I've started to go off it, and I've still got all the equipment.", "I want to try something new. If I'm no good at it, I would like nobody to have been watching."],
                  favour="Leave what {first} will need for {thing} on the back step, after dark", after="{a} has taken up {thing}. {first} says that it was meant to be, and that somebody must have left the things there by mistake."),
    "hat": dict(slips=["I saw myself in the shop window, and I thought, who's that, and why is that on their head? Or not on it.", "I should like to be somebody who can wear a different hat.", "My head's been the same since I came here. I'm not brave enough to go into the shop and try one on."],
                favour="Leave {thing} on the peg nearest the door, with {first}'s name in it", after="{a} has been seen in {thing}. Four people have said that it suits {them}, and one of those was not even asked."),
    "coat": dict(slips=["This coat has been to more funerals than the vicar.", "I'd like a different colour, just once. I've been the same colour since I was measured for it.", "People wave at my coat from the far side of the green. I'm not sure they know that I'm in it."],
                 favour="Send a parcel to {first}, with a {thing} coat in it", after="{a} has had a parcel with a {thing} coat in it, and has been round the green three times, slowly."),
    "noticed": dict(slips=["I do it every week, and I do it well, and nobody's ever said. I don't suppose anybody will.", "I'm not asking for a medal. I wouldn't know where to put it. I'd only like somebody to say 'That's good, that is.'", "If I stopped, I wonder how long it would be before anybody asked where I'd got to."],
                    favour="Leave {first} an unsigned note that says 'That's good, that is', and is about the {hobby}", after="{a} has had a note, from nobody, to say how well {their} {hobby} is coming along. {first} has read it to the postman."),
}
HAND = {      # how each sort of person writes a slip
    "chatty": "It goes on over the back, and up the side.", "nosy": "Somebody has unfolded all the others, to have a look.", "kind": "It has a small flower drawn in the corner, and 'only if it's no trouble'.", "grumpy": "The pen has gone through the paper.", "shy": "The writing is so small that you have to hold it up to the window.", "proud": "It is written with a very good pen.",
    "dreamy": "There is a picture of a cloud on it, and one word is missing.", "tidy": "It has been folded exactly into eight, and there are lines ruled on it in pencil.", "daring": "It is written in red, and underlined.", "honest": "It begins 'I may as well say so'.", "early": "It was in the jar before the church was unlocked.", "nightowl": "There is candle wax on it.",
}
HOPE_YES = ["{a} went pink, and asked who told you, and then looked at the floor and said yes.", "{a} said 'I don't know what you mean', in a way that meant that you had it right.", "{a} looked round to see who was listening, and nodded."]
HOPE_NO = ["{a} has no idea what you are talking about, and would now like to.", "It was not {a}, who has told you what they would have written, at length.", "{a} says no, and that it's a very good jar, though.", "Not {a}. You have been asked whether you are feeling quite well."]


# ---------------------------------------------------------------------------
# The photograph album
# ---------------------------------------------------------------------------
ALBUM_TITLES = {
    "newyear": "The New Year's Day walk", "wassail": "Singing to the apple trees", "pancake": "The Pancake Race, afterwards", "eggs": "The egg hunt", "mayday": "May Day", "midsummer": "Midsummer, before the sandwiches", "fete": "The Village Fete",
    "harvest": "The Harvest Supper", "veg": "The vegetable show, and some of the vegetables' owners", "halloween": "Hallowe'en", "bonfire": "Bonfire Night, from a safe distance", "carols": "Carols on the green", "midnight": "After the Christmas Eve service", "christmas": "Christmas morning",
    "boxing": "The Boxing Day football, both sides", "panto": "The pantomime, cast and survivors", "nye": "New Year's Eve, just before", "wedding": "The wedding of {a} and {b}",
}
ALBUM_WRONG = ["thumb", "blink", "blur", "crooked", "dog", "heads", "bird"]
ALBUM_NOTES = {
    "thumb": "The thumb is the photographer's.", "blink": "{a} blinked. {a} always blinks.", "blur": "{a} was asked to stand still.", "crooked": "It was the photographer who was crooked. The ground is quite flat.", "dog": "Nobody knows whose dog that is.",
    "heads": "It is a very good likeness of everybody's coats.", "bird": "The bird was not invited, and has the best expression.",
}
ALBUM_CHEESE = ["Everybody has said 'Cheese', except for one, who said 'Is it on?'", "You got them all in. Two of them were not even looking at each other.", "There was a click, and then everybody asked to see it, and then nobody liked it.", "It has come out very well. You can nearly tell who they are."]


# ---------------------------------------------------------------------------
# Bonfire Night
# ---------------------------------------------------------------------------
GUY_NAMES = ["Mr Straw", "Uncle Guy", "Sir Reginald", "Barry", "The Colonel", "Old Stuffing", "Clive", "Lord Haystack", "Our Kevin", "Professor Sacks"]
GUY_HEADS = {"sack": "a flour sack", "pumpkin": "an old pumpkin", "football": "a flat football", "pillow": "a good pillowcase"}
GUY_EXTRAS = {"nothing": "nothing else", "scarf": "a scarf", "spectacles": "spectacles", "moustache": "a moustache", "carrot": "a carrot, for a nose", "tie": "a tie"}
GUY_FATES = {"fire": "He will go on the top. He has been told, and has taken it very well.", "chair": "Somebody has found him a deckchair, and a blanket for his knees."}
GUY_ENDS = {"fire": "{name}, the guy{like} went up very well, and was applauded.", "chair": "{name}, the guy{like} watched it all from a deckchair, with a blanket, and was carried home."}
FIREWORKS = {     # what it costs in pence, how loud it is out of five, and how it looks from the outside
    "fountain": dict(name="Silver Fountain", price=20, loud=1, note="Fizzes politely."), "jack": dict(name="Jumping Jack", price=30, loud=2, note="Goes wherever you are standing."),
    "wheel": dict(name="Catherine Wheel", price=40, loud=2, note="Needs a post, and a nail, and a second nail."), "candle": dict(name="Roman Candle", price=50, loud=3, note="Coloured balls, one after another, and then one more."),
    "rain": dict(name="Golden Rain", price=70, loud=3, note="Comes down slowly, and very nearly all the way."), "whistler": dict(name="Whistling Winnie", price=60, loud=4, note="Upsets the dogs in the next village."),
    "rocket": dict(name="Moon Rocket", price=80, loud=4, note="Does not go to the moon."), "big": dict(name="The Vicar's Surprise", price=160, loud=5, note="Nobody has read the instructions out loud."),
}
FIREWORK_SAID = {
    0: ["\u2018We have had that one.\u2019", "Somebody coughed.", "\u2018Was that the same one?\u2019", "A child asked if it was home time."],
    1: ["\u2018Oh.\u2019", "\u2018Quite nice.\u2019", "There was one \u2018Ooh\u2019, and it was not joined.", "Somebody poured the soup."],
    2: ["\u2018Ooh!\u2019", "\u2018Ahh!\u2019", "\u2018That is a good one.\u2019", "Everybody looked up, with their mouths open."],
    3: ["\u2018OOOH!\u2019", "\u2018AAAHHH!\u2019", "Three people held hands who are not married.", "Somebody dropped a potato.", "\u2018Oh, I SAY!\u2019"],
}
FIREWORK_DUD = ["It went \u2018fzzt\u2019. Everybody was told to stand back, and stood back.", "Nothing happened, for quite a long time.", "It fell over, and had a lie down."]
FIREWORK_VERDICT = ["Most people preferred the soup to the fireworks.", "The fireworks were agreed to have been fireworks.", "The fireworks were very good, and somebody\u2019s neck hurts from looking up.", "Nobody has ever seen fireworks like it. They were heard in Much Fretting, where they were cross."]
FIREWORK_BOX = ["The fireworks all went off at once, in the box, and it was over in nine seconds.", "The fireworks were let off in the order that they came out of the box, by somebody who had lost their glasses.", "There was one rocket. It is thought to be in the vicarage gutter."]
FIREWORK_ADVICE = ["Start small. You want somewhere to go.", "Never let off a quiet one after a loud one. It is like whispering after a brass band.", "Nobody goes \u2018ooh\u2019 at the same one twice.", "Keep your biggest until last. That goes for most things."]


# ---------------------------------------------------------------------------
# May Day
# ---------------------------------------------------------------------------
RIBBONS = {"red": "#c4453a", "white": "#f7f2e4", "yellow": "#efc23c", "blue": "#4a7db0", "green": "#5f9452", "pink": "#e79ab4"}
MAYPOLE_VERDICT = ["It is a pattern, in the way that spilt peas are a pattern. The pole will be undone, and everybody will say no more about it.", "Some of it is right. It is hard to say which, from here.", "That is very close. Two of them will have to change places, or three.", "It is exactly right. Nobody is to touch it. Nobody is even to lean on it."]
MAYPOLE_LEFT = ["Nobody had told them which ribbon to hold, and the pole now looks like a parcel.", "The plait came out differently on each side.", "They have been asked to leave it as it is, since nobody can get it off."]


# ---------------------------------------------------------------------------
# The Gazette crossword. Every answer is one word, from three letters to eleven.
# ---------------------------------------------------------------------------
CROSSWORD_JOB = "First name of {job}"
CROSSWORD_SETTERS = ["Badger", "Old Nettle", "The Verger", "Teaspoon", "Cumulus", "A Reader"]
CROSSWORD_DAYS = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
CROSSWORD_DONE = ["That is all of it. You may put the pen down, and look out of the window in a satisfied way.", "Finished. It is customary to leave it where somebody will see it.", "Every square. You have earned the biscuit that was the price of the paper."]
CROSSWORD_HELP = ["\u2018{answer},\u2019 said {a}, who had not been asked for quite that much.", "{a} read it upside down from across the table. \u2018{answer}.\u2019", "\u2018Is it {answer}?\u2019 said {a}, who knew perfectly well that it was.", "{a} coughed, and the cough sounded like \u2018{answer}\u2019."]
CROSSWORD = [
    ("SCONE", "Rhymes with 'gone', or with 'bone'. Families have split up over it"), ("KETTLE", "It has a whistle, and is always right"), ("TEAPOT", "Wears a woolly hat indoors"), ("MARROW", "Vegetable, grown to annoy other people"), ("DUCK", "What to do in the beams at the pub, or on the pond"),
    ("BISCUIT", "It was there a moment ago"), ("UMBRELLA", "Left on a bus, usually"), ("GNOME", "He fishes all year, and has never had a bite"), ("COMPOST", "Yesterday's dinner, looking forward to spring"), ("BUNTING", "Little flags, that nobody ever takes down"),
    ("RHUBARB", "What a crowd says, with custard"), ("DRIZZLE", "Weather, or a cake"), ("SHED", "Where somebody goes to think"), ("VICAR", "Works Sundays"), ("PARSNIP", "It will not be buttered by fine words"), ("CUSTARD", "Yellow, and hides the pudding"),
    ("BEE", "Busy, and buzzes"), ("OWL", "Up all night, and asks who"), ("JAM", "It goes on first. Or second. Do not write in"), ("CREAM", "It goes on second. Or first"), ("HEDGE", "It is fourteen inches over, and there has been a letter"), ("GATE", "Please shut it"),
    ("WELLINGTON", "A duke, a beef, and a wet foot"), ("SLUG", "A snail that has lost everything"), ("TURNIP", "Lantern, formerly"), ("RAFFLE", "You have won the bath salts back"), ("SPONGE", "It will rise, if nobody slams the door"), ("PICKLE", "To be in one, or to have it with cheese"),
    ("CARDIGAN", "Welsh town, with buttons"), ("DARTS", "Three of them, and one in the clock"), ("THIMBLE", "A very small hat, for sewing"), ("LADDER", "Borrowed in March"), ("TROMBONE", "It needs a good deal of room in front"), ("CRUMPET", "Full of holes, and better for it"),
    ("PIGEON", "It has seen your sandwich"), ("LEEK", "Welsh, and not a plumbing matter"), ("OTTER", "Seen by everybody else"), ("HAMMOCK", "Easier to get into. No, that is wrong too"), ("NETTLE", "Grasp it, they say. They are not here"), ("ANORAK", "A coat, or whoever is inside it"),
    ("EGG", "Came first. Unless it did not"), ("TEA", "The answer to most things"), ("PIE", "Two people brought the same one"), ("WASP", "Uninvited, with stripes"), ("MOLE", "There goes the lawn"), ("ROBIN", "Christmas card regular"), ("SNOOZE", "Forty winks, less a few"),
    ("ENVELOPE", "Its flap has to be licked"), ("NEWT", "Tight, supposedly"), ("TOAST", "It lands butter side down"), ("ORGAN", "Somebody has left a mint on the pedals"), ("INKWELL", "Dip here"), ("LANTERN", "Bring one, it is dark by four"), ("ACORN", "An oak, with patience"),
    ("STILE", "For getting over, in a skirt, with difficulty"), ("TWINE", "It lives in the drawer, with the other string"), ("ELBOW", "Not to be put on the table"), ("NAPKIN", "Folded into a swan, once"), ("TREACLE", "Slow, in January"), ("RADISH", "Small, red and cross"), ("EIDERDOWN", "It is on the floor by morning"),
    ("INSTEP", "Part of a foot, or what the marchers were not"), ("LILAC", "Colour of a bush, and of somebody's bathroom"), ("OBOE", "An ill wind that nobody blows good"), ("APRON", "It has flour on it, and an opinion"), ("ELM", "There used to be one here"), ("IVY", "It is holding up the vicarage"), ("UNCLE", "He does the trick with the coin"),
    ("HAT", "It makes everybody look like somebody else"), ("SOUP", "There is always too much, or a hair"), ("OAR", "Two are better, unless you like circles"), ("SPOON", "It ran away with the dish"), ("MOTH", "Has eaten the good jumper"), ("GOAT", "It has eaten the crossword, in some houses"), ("PEG", "Holds up the washing, or the cribbage"),
    ("PLUM", "A coat colour, or a good job"), ("TRIFLE", "A small matter, with sherry in it"), ("SOCK", "One of them is missing"), ("ATTIC", "The Christmas tree lives here with a wasps' nest"), ("DOILY", "Paper lace, for under a cake"), ("GRAVY", "It hides a great deal"), ("MINT", "In the pocket of a cardigan, with fluff"),
    ("PUDDLE", "Six feet deep, if you are four"), ("SNAIL", "At home wherever it goes"), ("TROWEL", "It is where you left it, and has rusted"), ("BATH", "City, with taps"), ("STAMP", "Lick it, or lose your temper"), ("QUILT", "Many old shirts, all friends"), ("YAWN", "You will do one now, if you think about it"),
    ("GEESE", "Two or more, and not to be argued with"), ("NAP", "It was only five minutes"), ("DITCH", "Where the bicycle was found"), ("CUP", "There is a storm in it"), ("KNOT", "Tie one, or say it is not"), ("BADGER", "To pester, in black and white"), ("ICE", "On the pond, but do not trust it"), ("RAKE", "Stand on this end once, and never again"),
    ("CHUTNEY", "It is what happens to tomatoes in the end"), ("MARMALADE", "Bears like it"), ("TANDEM", "The one at the back is not pedalling"), ("DAISY", "She loves me, she loves me not"), ("FOG", "What there is instead of a view"), ("SULK", "To say that nothing is the matter"), ("OATS", "Wild, when young"), ("AUNT", "She has knitted you something"),
    ("POCKET", "String, a conker, and half a biscuit are in here"), ("SPADE", "To be called one, by honest people"), ("WALTZ", "One, two, three, sorry"),
]

# Dominoes in the pub (see dominoes.py). This is how somebody plays, once you have sat opposite them and paid attention.
SPOTS = ["blank", "one", "two", "three", "four", "five", "six"]
COUNTING = ["nought"] + NUMBERS[1:] + ["thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"] + [f"twenty-{n}" for n in NUMBERS[1:10]] + ["thirty", "thirty-one"]
DOMINO_WAYS = {
    "chatty":   "talks the whole time, and now and then puts down the wrong one",
    "nosy":     "can see your dominoes in the window behind you",
    "kind":     "eases off when winning, and hopes that you haven't noticed",
    "grumpy":   "would sooner stop you than score",
    "shy":      "never likes to take more than four at once, in case people look round",
    "proud":    "is waiting for a fifteen, and will say so when it comes",
    "dreamy":   "plays whichever is nearest, and can't always count",
    "tidy":     "gets rid of the heavy ones first, and straightens the rest",
    "daring":   "will peg one hole too many, if nobody is counting",
    "honest":   "counts everything twice, and has never pegged a wrong hole",
    "early":    "is very good until half past eight, and then starts to yawn",
    "nightowl": "is no use at all until half past eight, and then wakes up",
}
DOMINO_STEADY = {"dreamy": "plays whichever is nearest", "daring": "takes whatever is going, and never minds what you might do next"}      # for those of them who can be trusted with a peg
DOMINO_CRIBBAGE = "plays cribbage, and can see a fifteen coming from across the green"
DOMINO_CLAIMS = ["{total}. That's {n}.", "{total}, for {n}.", "{total}. {N} to me.", "{total}, so that's {n}."]
DOMINO_NOTHING = ["{total}. Nothing.", "{total}. No good to anybody.", "{total}. Not a sausage.", "{total}, for nothing."]
DOMINO_TALK = {
    "begin": ["{a} turns them all face down and stirs them about. It sounds like a very small landslide.", "{a} clears a space between the crisps, and shuffles.", "\u201cFives and threes,\u201d says {a}. \u201cFirst to thirty-one. Loser puts them away.\u201d",
              "{a} stands seven of them up in a row without looking at them, which is worrying.", "{a} tips them out of the box. There are twenty-eight, and one has been chewed.", "{a} asks whether you know how to play, and deals before you can answer."],
    "shuffling": ["{a} leans over while the dominoes are being shuffled. \u201c{told}\u201d", "{a} shuffles, and speaks to the table. \u201c{told}\u201d", "{a} stops shuffling. \u201c{told}\u201d Then {a} goes on shuffling.", "\u201c{told}\u201d That was {a}, shuffling."],
    "again": ["They go round again. It still sounds like a landslide.", "{a} shuffles, and the double blank falls on the floor. It is put back.", "\u201cAnother,\u201d says {a}, and shuffles.", "The landlord takes the glasses, and wipes round you."],
    "big": ["{a} would like it known that this was planned.", "\u201cI nearly didn't play that one,\u201d says {a}.", "{a} moves the peg slowly, so that everybody can see it go.", "\u201cI had an aunt who used to do that,\u201d says {a}. \u201cThey had to stop her.\u201d",
            "{a} blows on the peg.", "\u201cPure luck,\u201d says {a}, not meaning it.", "{a} says sorry, and is not."],
    "nothing": ["{a} looks at it for some time, as though it might change.", "\u201cIt had to go somewhere,\u201d says {a}.", "\u201cDon't say anything,\u201d says {a}.", "\u201cThat's tactics, that is,\u201d says {a}.", "{a} says that it is all part of the plan.", "{a} looks round to see who was watching."],
    "small": ["{a} straightens the line with one finger.", "{a} has a sip of something, and looks at the ceiling.", "\u201cI know what you're thinking,\u201d says {a}. \u201cYou're wrong.\u201d", "{a} eats a crisp, and offers you the bag, which is empty.",
              "\u201cIt all adds up,\u201d says {a}.", "{a} hums something, and stops."],
    "yours": ["\u201cHm,\u201d says {a}.", "\u201cOh, very nice,\u201d says {a}, as if it were a cardigan.", "{a} asks whether you have played before.", "{a} counts the spots, and then counts them again.", "\u201cI was going to go there,\u201d says {a}.",
              "Somebody at the bar turns round.", "{a} says that it is early days."],
    "missed": ["{b}, who is only watching, breathes in.", "{b} starts to say something, and has a crisp instead.", "Behind you, {b} closes {btheir} eyes.", "{b} says that it isn't {btheir} place to say, and very nearly says it.", "{b} coughs, and looks at one of your other dominoes."],
    "knock": ["{a} can't go, and knocks on the table. Somebody at the bar says \u201cCome in\u201d.", "{a} goes through them twice, and knocks.", "{a} knocks, as if it were the table's fault.", "\u201cKnocking,\u201d says {a}, and knocks.", "{a} can't go, and knocks. A dog by the fire gets up, and lies down again."],
    "you knock": ["You knock. \u201cWho's there?\u201d says {a}. It has never been funny, and nobody has ever left it out.", "You can't go, and knock on the table. {a} tries not to look pleased.", "You knock. \u201cOh dear,\u201d says {a}, in the wrong voice.", "You knock. The glasses jump."],
    "they out": ["That was the last one. \u201cAnd one for going out,\u201d says {a}.", "It was the last one, and {a} takes another hole for going out."],
    "you out": ["That was your last one, so there is another hole for going out.", "You are out, which is another hole. {a} turns the rest over, to show you what might have been."],
    "stuck": ["Neither of you can go, so you both go to the bar.", "Nobody can go. {a} looks at you, and you look at {a}, and that is the end of that one.", "Neither of you can go. It is like a Sunday afternoon."],
    "won": ["{a} shakes hands, and says that the table slopes.", "{a} shakes hands, and asks to see the double blank again.", "\u201cWell played,\u201d says {a}, after a struggle.", "{a} shakes hands, and tells everybody that it was a present. It was not.", "{a} buys you a packet of crisps, and eats most of them."],
    "lost": ["{a} shakes hands, and tells you not to mind. Then {a} tells everybody else not to mind.", "{a} shakes hands, and says that it was closer than it looked. It was exactly as close as it looked.", "{a} shakes hands, and lets you put them away.",
             "\u201cYou'll get the hang of it,\u201d says {a}, shaking hands. \u201cI did. It took a winter.\u201d", "{a} shakes hands, and has already started telling somebody about it."],
    "caught": ["{a} counts it again, more slowly. It is {n}, and not {said}. \u201cWell, I never,\u201d says {a}, who had. The difference goes to you.", "\u201cIs it?\u201d says {a}. \u201cSo it is.\u201d It is {n}, and not {said}. That peg goes back, and yours goes on.",
               "There is a silence. It is {n}, and not {said}. {a} says that it must be the light. You take the difference."],
    "owned up": ["You point out that it is {n}, and not {said}. {a} looks at you as if you had handed in a wallet.", "You say that it is {n}, and not {said}. {a} moves the peg, and thanks you. Somebody at the bar shakes their head slowly."],
    "right after all": ["{a} counts it again, aloud, touching every spot. It is {n}. {a} takes another hole for the trouble.", "\u201cBy all means,\u201d says {a}, and counts it again. It is {n}, as it was before. That will cost you a hole.", "{a} counts it again. It is {n}, and {a} is hurt. A hole is thought to make up for it."],
}
DOMINO_HABITS = {
    "chatty":   ["\u201cSo I said, I said, is it my go? It was my go,\u201d says {a}. \u201cSo I said.\u201d", "\u201cWhere was I?\u201d says {a}. \u201cOh yes. It was a Tuesday.\u201d", "{a} is telling you about a gate."],
    "nosy":     ["{a} asks you to sit up a bit straighter, and looks at the window.", "{a} wonders aloud whether you will be playing the {tile} soon.", "\u201cNice, the {tile},\u201d says {a}. \u201cIf you had it, I mean.\u201d"],
    "kind":     ["\u201cTake your time,\u201d says {a}. \u201cIt's only dominoes.\u201d", "{a} pushes the crisps towards you.", "\u201cYou're doing ever so well,\u201d says {a}."],
    "grumpy":   ["\u201cThey don't make dominoes like they used to,\u201d says {a}. \u201cThey used to make them heavier.\u201d", "\u201cPut one down,\u201d says {a}. \u201cIt won't hatch.\u201d", "{a} says that it was better when there was a draught."],
    "shy":      ["{a} says something. It might have been \u201cyour go\u201d.", "{a} puts it down so quietly that you both have to look for it.", "{a} thanks you, and then wonders what for."],
    "proud":    ["\u201cI once had three fifteens running,\u201d says {a}. \u201cPeople still talk about it. I do.\u201d", "{a} mentions that there used to be a cup for this.", "{a} plays it as if there were a photographer."],
    "dreamy":   ["{a} is looking at the spots. \u201cThat one's Orion,\u201d says {a}.", "\u201cIs it me?\u201d says {a}. It has been for some time.", "{a} has made a small gate out of the others."],
    "tidy":     ["{a} moves the whole line half an inch to the left. \u201cThere,\u201d says {a}.", "{a} lifts your glass, wipes under it, and puts it back.", "{a} squares up the ends with a beer mat."],
    "daring":   ["{a} plays it with both eyes shut.", "\u201cBet you a pound,\u201d says {a}, and does not say what about.", "{a} moves the peg rather quickly."],
    "honest":   ["\u201cI'll be honest with you,\u201d says {a}. \u201cThat last one of yours was a mistake.\u201d", "{a} counts the holes aloud, touching each of them.", "{a} tells you that your collar is up on one side."],
    "early":    ["\u201cI've been up since five,\u201d says {a}. \u201cI could do this all day.\u201d", "{a} plays before you have let go of yours."],
    "early late": ["{a} yawns, and apologises to the double four.", "{a} asks what time it is, and does not like the answer.", "{a} is holding one of them upside down, and arguing with it."],
    "nightowl": ["{a} looks at the dominoes as if somebody had put them there for a joke.", "{a} asks whether it is always this bright in here.", "{a} says good morning."],
    "nightowl late": ["\u201cRight,\u201d says {a}, and sits up.", "{a} asks for another half, and looks at you properly for the first time.", "{a} says that the night is young, and plays without looking."],
}
DOMINO_WON = ["{you} has beaten {a} at dominoes, by {best} to {least}. {first} says that the table slopes.", "{a} has lost at dominoes to {you}, by {best} to {least}, and has asked to see the box.",
              "{you} has beaten {a} at dominoes, by {best} to {least}. {first} is taking it well, and will be taking it well all week."]
DOMINO_LOST = ["{a} has beaten {you} at dominoes, by {best} to {least}, and has only mentioned it to the people who came in.", "{a} has beaten {you} at dominoes, by {best} to {least}. There was a very small dance.",
               "{a} has beaten {you} at dominoes, by {best} to {least}, and is being nice about it, which is worse."]
DOMINO_STOPPED = ["\u201cI was winning,\u201d says {a}.", "{a} puts them back in the box, and counts them.", "{a} says that it doesn't matter, and then asks what the score was."]
DOMINO_GONE = "{a} has just left, and the chair is still warm"
DOMINO_RANKS = [(0, "Nobody here has seen you win."), (1, "You have won once, and it has been put down to luck."), (2, "You have won, and it has been put down to the chair."), (4, "People have begun to sit up when you come in."), (8, "Somebody has shown you which is the good chair."),
                (14, "They have stopped asking whether you know the rules."), (20, "When you sit down, other people stand up.")]
DOMINO_BEST = "There is nobody left to beat. Your name is on a small brass plate over the fireplace, and it is spelt right."
DOMINO_CHAMPION = "{you} has now beaten everybody in the village who plays dominoes. There is to be a small brass plate at {pub}, and the spelling is being checked."

# What somebody says when you talk to them, about something that you did before.
FONDLY = ["{first} is still telling people about {what}.", "It turns out that {first} has never forgotten {what}.", "{first} brought up {what}, and went a bit pink.",
          "{first} says that it goes back to {what}.", "Twice, {first} mentioned {what}."]
DARKLY = ["{first} has not forgotten {what}.", "It turned out to be about {what}.", "{first} brought up {what}, with the date.",
          "{first} wanted to go back to {what}.", "Nobody had mentioned {what}, until {first} did."]
