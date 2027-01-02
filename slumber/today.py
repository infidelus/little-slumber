"""
What is worth doing in the village at this very moment.

There is a good deal going on, and not all of it can wait. This picks out the
few things that matter most just now. Once you have done something, it drops
off the list. Looking at the list changes nothing.

Some things go on for weeks, so they have days off. One place is kept for something that
can be done on any day at all, and it is a different one tomorrow.
"""
import random
from datetime import date

from . import firstfoot, batting, pulpit, passage, skittles, flags, window, morris, milk, paperround, conkers, forecast, garden, guessing, snails, spy, resolutions, bees, company, exchange, resident, settling, lambs, marking, hapenny, mole, tin, valentines, sweeping, favours, fog, kite, leaks, raft, tune, seaside, allotments, almanac, bakeoff, beast, bestkept, breakfast, christmas, council, dinner, dominoes, eclipses, supper, callers, concert, crib, drawing, eggs, fete, football, ghosts, letters, mystery, pancakes, pig, powercut, skating, stranger, treasure, flood, sportsday, jumble, bounds, straw, asking, walling, desk, sheep, darts, theatre, words, jigsaw, wassail, marsh, hopes, bonfire, maypole, wireless, stars

DAY = 1440
ENOUGH = 4                     # any more than this and it starts to feel like work
PRESSING = 80                  # anything that matters as much as this is said every time
OFTEN_RESTING = {"treasure": .82, "drawing": .7, "allotments": .6}       # and these are there for months, so they rest for longer. The others have half of their days off
PATIENT = ("welly", "goodbye", "oddone", "busqueue", "sleepover", "sweets", "parcel", "givingback", "lunchbox", "threelegged", "tooth", "chairs", "onetorch", "doorframe", "wrongcoats", "imaginary", "dollshouse", "passiton", "captions", "winking", "charades", "dreams", "hopscotch", "footprints", "tug", "babysitting", "waitingroom", "haircut", "nextdoor", "bedtime", "stroll", "crossed", "shoes", "napkins", "pinball", "birthdays", "teamsheet", "above", "comic", "snakes", "introduce", "alike", "beetle", "neighbour", "lives", "thoughts", "topiary", "blanket", "limericks", "draughts", "surprise", "gobetween", "lostproperty", "lardycake", "nicknames", "ferry", "tangram", "auction", "kaleidoscope", "ghostwalk", "bingo", "aeroplane", "foldedpaper", "wordsearch", "flickbook", "modelvillage", "clocks", "hideseek", "schoolphoto", "owls", "birdtable", "benches", "marbles", "library", "ancestors", "roast", "poster", "barndance", "locks", "sampler", "problems", "handbells", "quilt", "bowls", "carpark", "detector", "fences", "bicycle", "case", "bees", "forecast", "snails", "spy", "garden", "conkers", "milk", "morris", "window", "flags", "skittles", "passage", "batting", "pulpit", "dresser", "patience", "golf", "swaps", "paperround", "conjuror", "foxgeese", "adventure", "basic", "papercraft", "camera", "company", "kite", "leaks", "darts", "hapenny", "marking", "exchange", "you", "sheep", "treasure", "stranger", "asking", "walling", "allotments", "drawing", "jigsaw", "council", "wireless", "quiz", "fishing", "crib", "dominoes")
ANY_DAY = [                    # what it says, what the button says, and the page
    ("The village band will play anything that you write, within reason.", "Write a tune", "band"), ("There is a spare rope in the church tower.", "Ring the bells", "bells"),
    ("There is a short way to the pub, if you don't mind losing a boot.", "Go across the marsh", "marsh"), ("Somebody has to mind the shop, and nobody will say what they came in for.", "Go behind the counter", "counter"),
    ("There is a jar in the church porch, with people's wishes in it.", "Read a few", "hopes"), ("Two people are talking, and there is a tree that you could be looking at.", "Listen in", "listening"),
    ("About one person in three here keeps a diary, and they don't hide them very well.", "Be ashamed of yourself", "diaries"), ("The museum is open. It is a cabinet.", "Go round it", "museum"),
    ("Every cat in the village has more than one name.", "Find out where they go", "cats"), ("Somebody here can see the future, although only as far as Sunday.", "Read your stars", "horoscope"),
    ("Everybody here has a past, and most of them have got a different version of somebody else’s.", "Read about somebody’s life", "lives"),
    ("They’re throwing a welly about on the green. It’s all quite serious.", "Have a go", "welly"),
    ("You’ve been asked round for a cup of tea. Getting in is easy enough.", "Then get out again", "goodbye"),
    ("Three of these people have got something in common, and the other one would like you to know that they haven’t.", "Have a look at them", "oddone"),
    ("There’s some coughing at the bus stop. Somebody has pushed in, and nobody’s going to say so.", "Sort them out", "busqueue"),
    ("There’s a sleepover at the hall, and they’re all asleep. They were all asleep the last time that you looked, as well.", "Look again", "sleepover"),
    ("It’s pocket money day, and there’s a queue at the shop that only comes up to the counter.", "Open the jars", "sweets"),
    ("The suggestion box is full, and somebody has put “Moustaches” on three of them.", "Read the slips", "sillydays"),
    ("You’ve remembered a joke, and for once you’ve remembered the end of it.", "Tell somebody", "jokes"),
    ("Somebody has finished their tea, and would like to know what’s in the cup.", "Read the leaves", "tealeaves"),
    ("There’s a parcel, and a ring of people on the floor, and somebody has to work the music.", "Sit everybody down", "parcel"),
    ("Everybody on the lane has got something that was only borrowed. You’ve got a wheelbarrow.", "Put the kettle on", "givingback"),
    ("The school’s going on a trip, and somebody’s lunch won’t go in the box.", "Find the lid", "lunchbox"),
    ("Upper Muttering have sent a challenge. It’s for eight people, and twelve legs.", "Find some scarves", "threelegged"),
    ("Somebody has lost a tooth, and nobody can get near the pillow without waking them up.", "Take your shoes off", "tooth"),
    ("There’s a birthday party at the hall, and nobody to work the gramophone.", "Go to the party", "chairs"),
    ("Everybody went out to look at the bats, and there’s one torch to get them all home with.", "Go and help", "onetorch"),
    ("There’s a door frame with pencil marks all the way up it, and somebody who says that they’ve grown.", "Get the pencil", "doorframe"),
    ("The lights went out at the hall, and everybody has gone home in the wrong coat.", "Sort out the coats", "wrongcoats"),
    ("There’s a tea party, and some of the people at it are imaginary. Mind who you sit on.", "Find your chair", "imaginary"),
    ("There’s a doll’s house at the hall, and it’s somebody’s real house, with everything in it.", "Work out whose", "dollshouse"),
    ("A message went along a row of chairs at the hall, and something else entirely came out.", "Work out who did what to it", "passiton"),
    ("There’s a cartoon in the window of the Gazette, and nobody’s written anything underneath it.", "Think of something", "captions"),
    ("Eight people are sitting round a table at the hall, and one of them keeps winking.", "Find out who", "winking"),
    ("They’re playing charades, and somebody’s on the rug being one of the neighbours.", "Work out who it is", "charades"),
    ("Three people had a dream last night, and it was about somebody that they know.", "Work out whose is whose", "dreams"),
    ("The children have chalked a hopscotch on the ground, and they’ve all made up a rule.", "Have a go at hopscotch", "hopscotch"),
    ("It’s muddy by the gate, and somebody’s been through it. So has somebody else.", "Look at the footprints", "footprints"),
    ("There’s a rope on the green, and the pub and the church have both got hold of it.", "Do the shouting", "tug"),
    ("Somebody would like to go out for the evening, and there’s a baby.", "Mind the baby", "babysitting"),
    ("The doctor’s waiting room is full, and the list has gone into the fish tank.", "Work out who’s next", "waitingroom"),
    ("Somebody’s at the back door with a towel, and a picture out of a magazine.", "Cut their hair", "haircut"),
    ("There’s a parcel for somebody down the road, and they’re out.", "Take it in, and give it a little shake", "nextdoor"),
    ("Somebody small won’t go to sleep, and it’s your turn to go up.", "Tell them a story", "bedtime"),
    ("Somebody would come for a walk, if anybody asked them.", "Go for a walk", "stroll"),
    ("There’s somebody on your telephone, and they aren’t talking to you.", "Listen in", "crossed"),
    ("You could wake up as somebody else, as long as nobody notices.", "Try their shoes on", "shoes"),
    ("There are twenty-four ways to fold a napkin, and somebody won’t tell you any of them.", "Have a go", "napkins"),
    ("There’s a pinball table in the hall, and five people who you know are asleep on it.", "Wake them up", "pinball"),
    ("It’s always somebody’s birthday soon, and you could make the card yourself.", "Look in the birthday book", "birthdays"),
    ("There’s a match on Saturday, and nobody’s picked the team.", "Pick the team", "teamsheet"),
    ("You can see the whole of yesterday from above, and run it backwards.", "Have a look", "above"),
    ("Somebody’s been following people about with a pencil, and yesterday’s come out as a comic.", "Read the comic", "comic"),
    ("There’s a new board out for the snakes and ladders, and you may recognise some of the snakes.", "Have a game", "snakes"),
    ("Somebody here could do with a friend, and you know everybody.", "Introduce them", "introduce"),
    ("People are saying that you remind them of somebody.", "Find out who", "alike"),
    ("There’s a beetle drive at the hall, with sandwiches.", "Go and draw a beetle", "beetle"),
    ("You must know somebody who’d like it here.", "Bring them in", "neighbour"),
    ("Six people are sitting on the churchyard wall, and none of them is saying anything.", "Offer them a penny", "thoughts"),
    ("There’s a big square hedge outside the hall, and a pair of shears leaning on it.", "Pick them up", "topiary"),
    ("Somebody’s knitting the weather, a row at a time, and it’s got as far as yesterday.", "Have a look", "blanket"),
    ("Somebody’s saying limericks in the pub, and the landlord’s looking for another volunteer.", "Do one", "limericks"),
    ("The draughts board has turned up behind the bar. So have twenty-three of the draughts, and a button.", "Have a game", "draughts"),
    ("Somebody’s got a birthday coming, and nobody’s allowed to say anything. That includes you.", "Arrange a surprise party", "surprise"),
    ("There’s a snow globe on the mantelpiece, and there’s somebody in it who looks just like the vicar.", "Shake it", "snowglobe"),
    ("Two people here aren’t speaking, and one of them has asked whether you’d mind passing something on. It isn’t very nice.", "Leave a word out", "gobetween"),
    ("There are three things in the lost property box, and it isn’t even lunchtime. One of them is ticking.", "Get the box out", "lostproperty"),
    ("Nobody’s ever found out what’s in the lardy cake. Somebody’s put out nine jars and an apron, in case you’d like to try.", "Find out", "lardycake"),
    ("Somebody’s being called something behind their back, and it isn’t their name.", "Find out who", "nicknames"),
    ("The bridge is being painted. There’s a fox, a goose and a bag of corn waiting by the river, and they’re all looking at you.", "Get in the boat", "ferry"),
    ("Somebody’s dropped a tile. It’s in seven pieces, and one of them looks a bit like a hat.", "Pick up the pieces", "tangram"),
    ("There’s an auction at the hall. You’ve got twenty pounds, and somebody’s selling a stuffed pike.", "Find a seat", "auction"),
    ("There’s a cardboard tube in the bin outside the hall, and some mirror. It’d be a pity to waste it.", "Make a kaleidoscope", "kaleidoscope"),
    ("Six people are standing by the bus stop, waiting for a ghost walk, and there isn’t anybody to lead it.", "Light the lantern", "ghostwalk"),
    ("There’s bingo at the village hall, and they’ve kept you a chair.", "Eyes down", "bingo"),
    ("Somebody has left the door of the church tower open, and there’s a pile of old hymn sheets at the top.", "Throw paper aeroplanes", "aeroplane"),
    ("Three people are sitting round a table with a pencil each, and four bits of paper.", "Play Consequences", "foldedpaper"),
    ("There’s a word search in the back of the parish magazine, and the letters that are left over say something.", "Find out what", "wordsearch"),
    ("There’s a pile of old exercise books at the school, and nobody’s drawn in the corners.", "Make a flick book", "flickbook"),
    ("Somebody’s made a model of the village. It’s got a model village in it, and so has that.", "Lean over and look", "modelvillage"),
    ("There’s a bench full of stopped clocks at the back of the shop, and a box of cogs.", "Mend one", "clocks"),
    ("You can hear somebody giggling behind the church. It’s hide and seek, and you’re it.", "Come out, come out", "hideseek"),
    ("Somebody’s found a box of old school photographs, and there isn’t a name on any of them.", "See who you know", "schoolphoto"),
    ("There’s a note in a library book, and it isn’t in any language that anybody’s heard of.", "Have a look at it", "owls"),
    ("The school wants somebody to fill the bird table, and count what comes.", "Sit very still", "birdtable"),
    ("The parish council has some money left for a bench, and can’t agree where to put it.", "Tell them", "benches"), ("There’s a marble run on the back of the hall door, and it goes wrong at the third bend.", "Mend it", "marbles"), ("The library van has left some books behind, and people have written in them.", "Read one", "library"), ("Somebody a long way off thinks that they’re related to somebody here.", "Find out", "ancestors"), ("There’s a chicken, and an oven, and people coming at one.", "Cook Sunday dinner", "roast"), ("The parish council would like a poster, to bring a few more people here. Not many.", "Make one", "poster"), ("There’s a barn dance, and the caller has lost the second page.", "Call the rest of it", "barndance"), ("There are boats waiting at the locks, going both ways, and nobody’s got a windlass.", "Lend a hand", "locks"), ("There’s a sampler to be done in the village hall, and the pattern is nothing but numbers.", "Find out what it’s of", "sampler"), ("People have written to the problem page, and there’s nobody there to answer.", "Sit down at the typewriter", "problems"), ("There are eight handbells on the table in the hall, and four people who only know how to dust them.", "Teach them a tune", "handbells"), ("There’s a patchwork quilt on the frame in the hall, and most of it isn’t there yet.", "Sit down at it", "quilt"), ("Somebody has put a small blue mat down, and is looking about for somebody to play bowls with.", "Have a game", "bowls"), ("Everybody has parked in the field, and the ice-cream van can’t get out.", "Move them", "carpark"), ("There’s a metal detector that you can borrow, and it’s already beeping at something.", "Take it out", "detector"), ("There’s a bicycle leaning on the pub, and a small child who says that nobody can catch them.", "Borrow it", "bicycle"), ("There’s a spare bit at the end of the allotments, a pile of fence, and only one hammer.", "Put up a fence", "fences"), ("The camera club has an album with twenty-four empty pages, and one very good picture of a thumb.", "Join", "camera"), ("Nine garden gnomes have walked out. Nobody can see them from up here, so somebody will have to go down.", "Put your boots on", "onfoot"), ("Somebody has made the whole of the next village out of paper, and people here have taken it personally.", "Get the scissors", "papercraft"), ("There’s a magazine from years ago in the jumble, and it’s full of computer programs that don’t work.", "Mend one", "basic"), ("There’s an old computer in the jumble, with a cassette still in it.", "Load the tape", "adventure"), ("There are thirteen geese on a board in the pub, and they’re all looking at the fox.", "Play a game", "foxgeese"), ("Somebody in the pub has asked you to think of a number, and they’re looking very sure of themselves.", "Think of one", "conjuror"), ("The school has a robot that draws, and it’s sitting on a sheet of paper, waiting to be told what.", "Tell it something", "robot"), ("Somebody is calling from the middle of the hedge maze, and they don’t sound worried yet.", "Go in after them", "maze"), ("You’ve found a button. There’s somebody in the village who’d swap something for that.", "Ask round", "swaps"), ("There’s a potter’s wheel in the back room of the hall, and a lump of clay that nobody has claimed.", "Have a go", "pottery"), ("The crazy golf is open. It’s round the back of the hall, and there’s a cat on the first hole.", "Go round", "golf"), ("The village sign is white, or it was, and all it says is what everybody else’s says.", "Paint a better one", "villagesign"), ("There’s a dog looking at you, as if you had a biscuit.", "Teach it something", "training"), ("There’s a pack of cards on the table by the window, and nobody using it.", "Deal", "patience"), ("Somebody has two photographs of their dresser, and a suspicion.", "Have a look at them", "dresser"), ("There is a word missing from the vicar’s notice.", "Work it out", "pulpit"), ("They’re playing cricket, and they are one short.", "Pick up a bat", "batting"), ("There’s a draught in the pub cellar, and it’s coming from behind the barrels.", "Find out why", "passage"), ("There are nine wooden pins in the shed behind the pub, and somebody has just put them all up.", "Knock them down", "skittles"), ("Somebody is on top of the church tower, waving two flags. It isn’t for help. It goes on for too long.", "See what it says", "flags"), ("Most of the church window is on the floor of the church, and the vicar is standing in it.", "Put it back", "window"), ("There is a game scratched into the bench in the church porch, and it’s older than the bench.", "Play Nine Men’s Morris", "morris"), ("Somebody has got twenty little cards out, and you are on none of them.", "Play the guessing game", "guessing"), ("There is a photograph album, and there is a thumb in most of it.", "Turn the pages", "album"), ("There are seventeen sorts of creature about, and one of them does not exist.", "Open the notebook", "notebook"),
    ("The churchyard is full of people with something to say.", "Read the headstones", "churchyard"), ("There is a crossword in the Gazette, and some of it is about the neighbours.", "Find a pencil", "crossword"),
    ("You could have a cottage here, and a hat.", "Move in", "you"), ("Somebody has stood a mug of tea on the knitting pattern.", "Work out what it was", "knitting"), ("There is a railway on somebody’s dining table, and the next train isn’t ready.", "Go and shunt something", "railway"), ("There is a scrapbook with your name on the front, and somebody has got the glue out.", "See what is in it", "scrapbook"), ("There is somebody on the bridge with two sticks, and one of them is for you.", "Go and drop it", "sticks"), ("All the washing blew down in the night, and nobody had put their name in anything.", "See whose it is", "washing"), ("There is a tape recorder on the windowsill, with five birds on it.", "Listen to the dawn chorus", "chorus"), ("The number 12 goes all the way round and comes back, and the conductor asks questions.", "Get on the bus", "ride"), ("Somebody at the bus stop says that it will be along in a minute.", "Look at the timetable", "traffic"),
]


def suggestions(village):
    """Up to four of them, with the most pressing first."""
    day, found = village.minute // DAY, everything(village)
    pressing = [thing for matters, thing in found if matters >= PRESSING][:ENOUGH]
    if len(pressing) == ENOUGH:
        return pressing

    def weight(one):
        """Something that will wait has some days off."""
        matters, thing = one
        resting = thing["page"] in PATIENT and random.Random(f"rest {village.seed} {day} {thing['page']}").random() < OFTEN_RESTING.get(thing["page"], .5)
        return matters / 2 if resting else matters

    others = [thing for _, thing in sorted(((matters, thing) for matters, thing in found if matters < PRESSING), key=weight, reverse=True)]
    chosen = pressing + others[:ENOUGH - 1 - len(pressing)]
    text, see, page = _any_day(village, day, [thing["page"] for thing in chosen])
    return chosen + [dict(text=text, see=see, page=page)]


TIN = [("Somebody has an empty biscuit tin, and a spade, and nothing to put in it.", "Bury something for later", "tin")]
MOLE = [("There is a new molehill on the green this morning, and it’s still warm.", "Listen for the mole", "mole")]
LEAVES = [("The green is covered in leaves, and the gardener has gone for tea.", "Borrow the broom", "sweeping")]


def _any_day(village, day, already):
    """Today's from the list. All of them have a turn before any of them comes round again."""
    choices = [one for one in ANY_DAY + LEAVES * bool(sweeping.season(village)) + TIN * bool(not village.tin or not village.tin["now"]) + MOLE * bool(mole.is_open(village) and not mole.page(village)["over"]) if not (one[2] == "you" and village.you)]
    random.Random(f"any day {village.seed} {day // len(choices)}").shuffle(choices)
    choices = choices[day % len(choices):] + choices[:day % len(choices)]
    return next(one for one in choices if one[2] not in already)


def everything(village):
    """All that there is to be done, as (how much it matters, what to say about it), with the most pressing first."""
    found, now, today = [], village.minute % DAY, village.today()

    def add(matters, text, see, page):
        if isinstance(text, list):             # something that might be here for weeks doesn't say the same thing every day
            text = text[village.minute // DAY % len(text)]
        found.append((matters, dict(text=text, see=see, page=page)))

    if tin.is_ready(village):
        add(85, "The stick on the green says that today is the day.", "Dig up the tin", "tin")

    # Tonight only.
    up = ghosts.about(village)
    if up:
        add(100, f"{len(up)} of the people in the churchyard {'have' if len(up) > 1 else 'has'} got up, and only until dawn.", "Find out what they want", "churchyard")
    elif (today.month, today.day) == (10, 31) and now < ghosts.RISE:
        add(60, "It is Hallowe'en. They say the churchyard is best avoided after eight.", "Read the headstones", "churchyard")
    show = village.show
    if show and show["script"] and not show["done"]:
        add(99, "The pantomime has started.", "Take your seat", "panto")
    elif theatre.may_cast(village):
        days = (almanac.date(today.year, *theatre.SHOW_DAY) - today).days
        add(66, f"The pantomime is {'tomorrow' if days == 1 else f'in {days} days'}, and it is not too late to change who plays the cow.", "See the cast", "panto")

    if dinner.serving(village):
        add(98, "Everybody has sat down to Christmas dinner, and there are crackers.", "Look in at the window", "dinner")

    # Things to be solved.
    case, visit = mystery.open_case(village), stranger.current(village)
    if case:
        left = case["guesses"]
        # It matters most at the beginning and the end of the week, unless you have started on it.
        old = (village.minute - case["found"]) // DAY
        add(80 if old < 2 or old >= 5 or case["asked"] or case["accused"] else 61, f"Somebody has taken {case['item']}. You have {left} guess{'es' if left != 1 else ''} left.", "Look into it", "case")
    if visit and visit["due"] is not None:
        add(90, "The stranger is about to explain everything. This is the last chance to say who you think it is.", "Make up your mind", "stranger")
    elif visit and not visit.get("guess"):
        add(58, ["There is a stranger at the pub, and you have not said who you think it is.", "The stranger at the pub has been seen again, doing something that nobody can explain.", "Everybody has a theory about the stranger at the pub. Some of them have two.", "The stranger at the pub is still here, and you still haven’t said who you think it is."], "See what has been noticed", "stranger")

    driver = asking.waiting(village)
    if driver:
        add(54, f"There is a van at the side of the road with {driver['thing']} in it, and the driver is looking at a map upside down.", "Tell them the way", "asking")

    seen = beast.current(village)
    if seen and not seen["solved"]:
        times = len(seen["seen"])
        add(82, "Somebody has seen something in the dark. It was bigger than a cat." if times == 1 else f"The Beast has been seen {'twice' if times == 2 else f'{times} times'} now, and it is getting bigger.", "Hear what they saw", "beast")
    elif seen and not seen.get("quiet"):
        add(82, "You know what the Beast is, and nobody else does.", "Decide what to say", "beast")

    if walling.is_open(village):
        add(46, ["There is a gap in the wall at Far Field, and the sheep have noticed.", "There is still a gap in the wall at Far Field. One of the sheep has been standing next to it, whistling.", "Somebody ought to see to the wall at Far Field, and it isn’t going to be the sheep."], "Mend it", "walling")

    if settling.is_open(village):
        n = len(settling.THINGS) - len(settling.ticked(village))
        add(63 if village.minute - village.you["since"] < 3 * DAY else 45, f"There is a list on your doormat, of how things are done here. There {'is one thing' if n == 1 else f'are {words.NUMBERS[n]} things'} left on it.", "Read the list", "you")

    if resolutions.is_open(village) and not village.resolve["now"]["guess"]:
        add(94, "Six people have made New Year’s resolutions, and pinned them to the door of the hall. One of them won’t last the week.", "Say which", "resolutions")

    if firstfoot.is_open(village):
        add(98, "Six people are waiting to be told whose doorstep to go over first, once it’s the New Year. It matters more than you would think.", "Tell them", "firstfoot")

    if village.window and window.is_broken(village):
        going = not village.window["now"]["day"]
        add(45 if going else 41, "There is still some glass on the floor of the church, and a draught." if going else "Something else has gone through the church window.", "Put it back", "window")

    if village.flags and flags.is_waving(village):
        add(40, "Somebody is waving flags on the church tower again, and they aren’t waving at you.", "See what it says", "flags")

    if pulpit.current(village):
        add(43, "The vicar’s notice still has a word missing, and people have started making suggestions.", "Have another go", "pulpit")

    if batting.current(village):
        add(45, "They’re all still standing about, waiting for you to bat.", "Go back in", "batting")

    if passage.is_waiting(village):
        add(42, "You’re half way along a passage, under the village.", "Carry on along it", "passage")

    game = skittles.current(village)
    if game and not game["done"]:
        add(44, "Your pins are still up, in the shed behind the pub.", "Finish the game", "skittles")

    game = morris.current(village)
    if game and not game["over"]:
        add(46, "The pebbles are where you left them, on the bench in the porch, and it’s your turn.", "Finish the game", "morris")

    if not paperround.is_done(village):
        add(36, "The papers are in the bag, the bicycle is outside the shop, and there’s nobody on it.", "Do the round", "paperround")

    done, every = milk.tally(village)
    if not every:
        add(33, f"The milk float that drives itself can do {done} of its {len(milk.ROUNDS)} rounds, and is waiting to be told about the next." if done else "The dairy has got a milk float that drives itself, and nobody has told it where to go.", "Tell it where to go", "milk")

    if conkers.is_open(village):
        page = conkers.page(village)
        if page["match"]:
            add(60, "Somebody under the horse chestnut is still holding a conker out, and their arm is getting tired.", "Hit it", "conkers")
        elif not page["mine"]:
            add(48, "There are conkers under the tree, and everybody else is picking up the shiny ones.", "Find a good one", "conkers")
        elif not all(o["played"] for o in page["others"]):
            add(44, f"You have {page['mine']['called']} in your pocket, and there are people about with string.", "Play conkers", "conkers")

    if garden.is_open(village):
        beds = garden.page(village)
        if not all(beds["beds"]):
            add(52, "There is some bare earth in front of your cottage, and people have noticed." if any(beds["beds"]) else "There is a bit of ground outside your front door, and nobody has ever done anything with it.", "Plant something", "garden")
        elif beds["cut"]:
            add(38, "Something is out in your front garden, and somebody would be glad of a bunch.", "Cut a few", "garden")

    game = guessing.current(village)
    if game and not game["done"]:
        add(58, f"{game['first']} is still holding a card, and waiting for you to ask something.", "Carry on", "guessing")

    if spy.is_open(village):
        left = sum(not one["got"] for one in village.spying["page"])
        add(40, "There is a new page in the I-Spy book, with six things on it to look for." if left == len(village.spying["page"]) else f"There {'is one thing' if left == 1 else f'are {left} things'} still to find in the I-Spy book.", "Open the book", "spy")

    if snails.is_open(village):
        add(46, ["Six snails are waiting on a damp cloth. One of them has started without the others.", "The snails are on the table outside the pub, and somebody has to say go.", "There is a snail race today. It will be over by lunch, or by tea."][village.minute // DAY % 3], "Back a snail", "snails")

    if forecast.is_open(village):
        add(45, ["The cow has lain down, or else she hasn’t. Somebody ought to say what that means.", "Somebody’s knee has something to say about tomorrow.", "Nobody knows whether to put the washing out tomorrow."][village.minute // DAY % 3], "Say if it will rain", "forecast")

    if bees.is_open(village):
        add(46, ["Something has happened, and nobody has told the bees.", "The bees at the allotments would like to know what is going on. They can tell if you are making it up.", "There is news, and there is a hive that hasn’t heard it."][village.minute // DAY % 3], "Tell the bees", "bees")

    if company.wanted(village):
        add(44, ["You have a front room, and nobody in it.", "Somebody would come to tea, if you asked. You would then have to get them to go home.", "There is cake, and somebody ought to be told that there isn’t enough of it."][village.minute // DAY % 3], "Ask somebody to tea", "company")

    if exchange.is_open(village):
        add(46, ["There are six lights on at the telephone exchange, and nobody sitting at it.", "Six people want to be put through, and none of them can remember the name.", "The telephone exchange needs somebody who knows everybody, or thinks that they do."], "Put them through", "exchange")

    if marking.is_open(village):
        add(47, ["The children have written about their weekend, and so have told the whole school what goes on at home.", "There is a pile of news books on the teacher’s desk, and a red pen on top of it.", "One of the news books at school is about somebody that you know. They all are."], "Mark the books", "marking")

    arrows = darts.current(village)
    if arrows and not arrows["done"]:
        add(54, f"You want {arrows['left'][0]} at darts, and {village.people[arrows['who']].first} is holding your drink.", "Throw", "darts")
    elif now >= 18 * 60 and not darts.page(village)["why"]:
        add(44, "Nobody is using the dartboard in the pub.", "Have a throw", "darts")
    coins = hapenny.current(village)
    if coins and not coins["done"]:
        add(53, f"{village.people[coins['who']].first} has put a beer mat on the ha’penny board, to save your place.", "Give it a shove", "hapenny")
    elif now >= 18 * 60 and not dominoes._why_not(village):
        add(43, "There are five old halfpennies in a jam jar in the pub, next to a slate.", "Give one a shove", "hapenny")

    if fog.is_open(village):
        add(84, f"There is somebody out in the fog, saying “Hello?” It is {fog.page(village)['who']}.", "Go and find them", "fog")

    if leaks.is_open(village) and not leaks.page(village)["done"]:
        add(59, ["It is raining in the hall, although not as much as outside, and it very nearly has a tune.", "The hall roof is dripping in time. It wants somebody with a good ear, and a bucket.", "There are several puddles in the hall, and each of them has its own ideas about the music."], "Fetch a bucket", "leaks")

    if kite.is_open(village) and not kite.page(village)["goes"]:
        if village.sky() == "wind":
            add(64, "It is blowing hard, and people have taken kites up to the green.", "Hold on", "kite")
        else:
            add(45, ["There is a bit of a breeze, and a kite in the cupboard.", "It’s dry, there’s a breeze, and the clouds are about the right height.", "Somebody has been in the cupboard and found a kite. It was you."], "Take it out", "kite")

    if sheep.is_open(village) and not sheep.page(village)["goes"]:
        add(47, [f"The sheep are all over Far Field, and there is a dog called {sheep.dog(village)} who only needs telling.", f"{sheep.dog(village)} the sheepdog has been looking at you, and then at Far Field, and then at you.", "The sheep want fetching in from Far Field. The sheep would put it differently."], "Whistle", "sheep")

    if desk.is_open(village) and not desk.page(village)["sent"]:
        add(83, ["The editor of the Gazette has gone to lie down, and there is a front page to fill by Saturday.", "The front page of the Gazette is still empty, and the printer has started sending notes.", "Nobody has written Saturday’s front page. The editor has been seen under the desk."], "Sit in the big chair", "desk")

    # The front door.
    wanted, knocking = favours.current(village), favours.waiting(village)
    if knocking and not wanted["yes"]:
        add(89, f"{knocking} is at your front door, and wants something.", "Open it", "favours")
    elif knocking:
        add(89, f"{knocking} would like to know what you know, and has brought a cake.", "Say something", "favours")
    elif wanted and wanted["kind"] != "secret" and not (wanted["kind"] == "hens" and village.minute // DAY in wanted["days"]):
        add(81, f"You did say that you would do something for {village.people[wanted['from']].first}.", "Get on with it", "favours")

    # The post.
    new = letters.unread(village)
    if new:
        add(88, "There is a letter for you." if new == 1 else f"There are {new} letters for you.", "Open the post", "letters")

    if pancakes.is_open(village) and pancakes.current(village)["you"] is None:
        add(97, "It is Pancake Day. There are five runners on the green, and a spare frying pan.", "Join in", "pancakes")

    if football.is_open(village) and not football.current(village)["shootout"]:
        add(97, "The Top End is playing the Bottom End on the green. It is going to be penalties, and nobody can get up.", "Take them", "football")

    if maypole.is_open(village) and not maypole.current(village)["goes"]:
        add(97, "It is May Day, and there are eight ribbons. Nobody can agree who is to hold which.", "Sort them out", "maypole")

    guy = bonfire.current(village)
    if guy and guy["lit"] is None and bonfire.on_the_map(village):
        if bonfire.is_open(village):
            add(98, "It is Bonfire Night. Everybody is looking at the sky, and nothing is in it." if guy["plan"] else "It is Bonfire Night, and nobody has bought any fireworks.", "Do something", "bonfire")
        else:
            add(74, f"There is a guy outside the shop, called {guy['name']}, who could be better dressed.", "See to it", "bonfire")

    if wassail.is_open(village) and not all(t["sung"] for t in wassail.current(village)["trees"]):
        add(97, "It is Twelfth Night, and three apple trees want singing to. Nobody can remember the words.", "Write some", "wassail")

    if any(e["key"] == "newyear" for e in village.events) and not marsh.page(village).get("done") and not marsh.page(village)["why"]:
        add(97, "It is the New Year's Day walk, and nobody wants to go in front.", "Lead the way", "marsh")

    if any(s["found"] for s in (village.hopes or {}).get("slips", [])):
        add(66, "You know who wrote one of the slips in the church porch, and have done nothing about it.", "See to it", "hopes")

    if jigsaw.suspects(village):
        add(50, "The jigsaw in the pub is finished, apart from the last piece. Somebody has it in their pocket.", "Work out who", "jigsaw")

    bones, sitting = dominoes.current(village), dominoes.here(village)
    if bones and not bones["done"]:
        yours, theirs = (words.COUNTING[n] for n in bones["score"])
        add(55, f"Your game of dominoes is still on the table in the pub. It is {yours} to you, and {theirs} to {village.people[bones['who']].first}.", "Sit down again", "dominoes")
    elif sitting and now >= 18 * 60 and (village.dominoes or {}).get("day") != village.minute // DAY:
        add(46, f"{sitting[0].name} is in the pub, and would like a game of dominoes.", "Sit down", "dominoes")

    hunt = eggs.current(village)
    if hunt and eggs.left(hunt):
        missing = len(eggs.left(hunt))
        first = eggs.is_today(village) and now < eggs.STARTS
        add(96 if first else 57, "There are Easter eggs hidden all over the village, and the children do not start until two." if first
            else f"There {'is still one Easter egg' if missing == 1 else f'are still {words.NUMBERS[missing]} Easter eggs'} hidden somewhere.", "Read the clues", "eggs")

    if fete.is_today(village) and now < fete.PRIZES:
        stalls = fete.current(village)
        if now < fete.OPENS:
            add(97, "The Village Fete opens at noon, and you have been put down to judge the dog show.", "See what there is", "fete")
        elif len(stalls["prizes"]) < 3 and stalls["dogs"]:
            add(97, "The dogs are in the ring, and there is no judge. It seems to be you.", "Judge the dog show", "fete")
        elif stalls["cake"]["yours"] is None:
            add(97, "Nobody has guessed the weight of the cake properly yet.", "Have a guess", "fete")

    rink = village.rink
    if village.weather["snow"] > 3 and 9 * 60 <= village.minute % DAY < 16 * 60 and village.minute // DAY % 3 != 2:
        add(72, ["There’s enough snow for a snowball, and there are people about who haven’t had one.", "Somebody has made a pile of snowballs on the green, and walked away from it.", "The vicar has gone past, whistling, in the snow, with no idea at all."], "Pick some up", "snowballs")
    if skating.is_open(village) and not (rink and rink["day"] == village.minute // DAY):
        add(87, "The pond has frozen, which does not happen often. There are three judges, and somebody has lent them chairs.", "Go skating", "skating")

    man = village.snowman
    if man and not man["dressed"]:
        add(70, [f"There is a snowman on the green, called {man['name'].split(',')[0]}, with no hat.", f"{man['name'].split(',')[0]}, the snowman, still has nothing on.", f"People are walking past {man['name'].split(',')[0]} the snowman without looking. It’s the lack of a hat."], "Do something about that", "snowman")

    plan = supper.page(village) if supper.ready(village) else None      # looking must not change anything
    if plan and plan["guests"] and plan["ahead"] <= 2 and not plan["begun"] and not supper.finished(village):
        when = ("tonight", "tomorrow", "on " + plan["day"].split()[0])[plan["ahead"]]
        add(84, f"{plan['name']} is {when}, and nobody has worked out who is sitting where.", "Do the seating plan", "supper")

    waiting = callers.left(village)
    if waiting:
        add(98, "Somebody is knocking on your door. It is a sheet, or somebody in one.", "Open it", "callers")

    if concert.is_on(village) and not (village.concert and village.concert["day"] == village.minute // DAY):
        add(94, "The band is playing on the green, and the conductor has gone for an ice cream. The baton is on a chair.", "Pick it up", "concert")

    if pig.current(village):
        add(98, f"{pig.name(village)} the pig has got out, and {'somebody has to get her home' if pig.current(village)['found'] else 'there are footprints'}.", "Get a bucket" if pig.current(village)["found"] else "Follow them", "pig")
    if straw.current(village) and any(not f["guess"] and not (f["spoken"] and not f["like"]) for f in straw.current(village)["figures"]):
        add(80, "It is scarecrow week. They all look like somebody, except for one.", "Go and look at them", "scarecrows")
    if valentines.is_open(village):
        add(95, "There are six valentines in the post, and no names on any of them.", "Deliver them", "valentines")
    if lambs.is_open(village):
        add(82, "The lambs have got under the fence, and nobody knows whose is whose.", "Sort them out", "lambs")
    if bounds.is_open(village) and not bounds.current(village)["done"]:
        add(95, "They are beating the bounds this morning, and nobody can remember where the bounds are.", "Pick up a stick", "bounds")
    if jumble.is_open(village) and jumble.current(village)["turn"] < len(jumble.current(village)["queue"]):
        add(95, "The jumble sale is on, and nobody is minding the stall.", "Go behind the table", "jumble")
    if sportsday.is_open(village) and not all(race["called"] for race in sportsday.current(village)["races"]):
        add(95, "It is school sports day, and nobody wants to say who won.", "Hold the tape", "sportsday")
    if flood.is_open(village) and not all(one["held"] for one in flood.current(village)["lanes"]):
        add(96, f"The {village.names['river']} will be over the bank at three o’clock, and there are sandbags to put down.", "Get your boots on", "flood")
    chart = treasure.current(village)
    if chart:
        add(58, f"{'You have a treasure map, and nobody has found the treasure yet' if chart['mended'] else 'There was a treasure map behind a picture in the museum. It is in five pieces'}.", "Look at the map", "treasure")
    outing = seaside.current(village)
    if outing and len(outing["found"]) < len(outing["missing"]):
        left = len(outing["missing"]) - len(outing["found"])
        if outing["told"]:
            add(52, f"Everybody is home from {outing['resort']}, but there is a photograph of the beach, and {left} of them {'is' if left == 1 else 'are'} still in it somewhere.", "Look for them", "seaside")
        else:
            add(93, f"The coach would like to leave {outing['resort']}, and {left} of the people who ought to be on it {'is' if left == 1 else 'are'} still on the beach.", "Find them", "seaside")

    humming = tune.current(village)
    if humming and not humming["found"] and len(humming["sung"]) >= 4:
        add(78, f"{len(humming['sung'])} people are humming the same tune, and somebody must have started it.", "Find out who", "tune")

    rafts = raft.current(village)
    if raft.is_open(village):
        last = rafts["day"] == village.minute // DAY
        if last or not rafts["mine"]:
            add(90 if last and not rafts["mine"] else 63, f"The raft race is {'this afternoon' if last else 'on Saturday'}, and {'yours is ready' if rafts['mine'] else 'there is a barn door, and a heap of things that might float'}.", "Have another look at it" if rafts["mine"] else "Build a raft", "raft")
    elif rafts and rafts["result"] and village.minute // DAY == rafts["day"]:
        add(88 if not rafts["told"] else 57, "The rafts are on the river, or in it." if not rafts["told"] else "The raft race is over, and most of the rafts have been found.", "Watch the race", "raft")

    if bakeoff.is_open(village):
        cake = bakeoff.current(village)
        last = cake["day"] == village.minute // DAY
        if not cake["entry"]:
            add(90 if last else 61, f"The bake-off is {'this afternoon' if last else 'on Saturday'}, and {'your cake isn’t on the table yet' if cake['tries'] else 'there is a recipe with something spilt on it'}.", "Go to the kitchen", "bakeoff")
    if powercut.is_out(village):
        add(100, "All the lights have gone out. There is a story going round at the pub, and a man on the telephone who wants help with some wires.", "Find a candle", "powercut")
    elif powercut.current(village) and powercut.on_the_map(village)["story"]:
        add(97, "The lights are back on, but nobody at the pub will have them until the story is finished.", "Go and listen", "powercut")
    show = bestkept.current(village)
    if show and show["score"] is None:
        untidy, undone, days = len(bestkept._left(show)), sum(not job["who"] for job in show["jobs"]), show["day"] - village.minute // DAY
        if bestkept.judge_about(village):
            add(99, f"The judge is walking round the village, and there {'is one thing' if untidy == 1 else f'are {untidy} things'} still lying about." if untidy else "The judge is walking round the village, and can’t find anything to complain about.", "Run on ahead" if untidy else "Go and watch", "bestkept")
        elif (untidy or undone) and (days or now < bestkept.STARTS):
            add(88 if days < 2 else 62, f"The Best Kept Village judge comes {['today', 'tomorrow'][days] if days < 2 else f'in {words.NUMBERS[days]} days'}, and the place is {'a disgrace' if untidy > 6 else 'nearly ready'}.", "Get it ready", "bestkept")
    party = breakfast.current(village)
    if party and not breakfast.begun(village):
        first, second = (village.people[i].first for i in party["pair"])
        days = (date.fromisoformat(party["day"]) - village.today()).days
        left = [what for what, done in (("the seats", None not in party["seats"][:len(party["guests"])]), ("the cake", party["cake"]), ("the speech", party["speech"])) if not done]
        if left:
            when = ["today", "tomorrow"][days] if days < 2 else f"in {words.NUMBERS[days]} days" if days <= 12 else "soon"
            add(90 if days <= 3 else 58, f"{first} and {second} are getting married {when}, and nobody has seen to {left[0] if len(left) == 1 else ', '.join(left[:-1]) + ' or ' + left[-1]}.", "See to it", "breakfast")
    cards = crib.current(village)
    if cards and not cards["done"]:
        add(54, f"Your game of cribbage is still on the table in the pub, and {village.people[cards['who']].first} has not looked at your cards. Probably.", "Sit down again", "crib")
    if drawing.waiting(village):
        add(53, [f"There are five portraits of {village.drawing['sitter']['first']} on the wall of the hall, and the teacher has lost the list of who drew them.", f"{village.drawing['sitter']['first']} is on the wall of the hall five times, and doesn’t think that any of them is a likeness.", f"Nobody will own up to the portrait of {village.drawing['sitter']['first']} with three ears. There are four others to be going on with."], "Work it out", "drawing")
    elif village.drawing and drawing.started(village) and not drawing.pinned_up(village):
        add(82, f"{village.drawing['sitter']['first']} is sitting very still in the village hall, and there is a spare easel.", "Draw", "drawing")

    # The sky.
    eclipse = eclipses.now(village)
    if eclipse and village.sky() in eclipses.CLEAR:
        add(97, f"There is an eclipse of the {eclipse['kind']} going on.", "Go and look", "stars")
    lying = [] if stars.looked_tonight(village) or not stars.is_dark(village) else stars.out_there(village)
    if lying and stars.best_night(village.date_of(village.minute - 12 * 60)):
        add(86, "It is one of the best nights of the year for shooting stars, and there are people lying all over the green.", "Lie down as well", "stars")
    elif lying:
        add(65, f"{lying[0].name} is lying on the green, looking at the stars.", "Lie down as well", "stars")

    # The wireless.
    radio = village.wireless or dict(heard=[], written=-1, solved=0)
    if wireless.expected(village):
        add(93, "Somebody is on the bench by the pond, trying to look as if they are not waiting for anybody.", "Go and sit down", "wireless")
    elif radio["written"] == radio["solved"]:
        add(42, "There is an envelope with some numbers on it, and you have not worked out what they say.", "Have another look", "wireless")
    elif village.is_dark() and "numbers" not in radio["heard"]:
        add(41, "There is something on the wireless that is not in the listings. It is only there after dark.", "Turn the dial", "wireless")
    elif not radio["heard"]:
        add(25, "There is an old wireless on the shelf, and it still works, if you give it a moment.", "Switch it on", "wireless")

    # The council.
    board, meeting = council.current(village), council.next_meeting(village)
    days, motion = (meeting - today).days, board["motion"]
    when = "this evening" if not days else "tomorrow evening" if days == 1 else f"in {days} days"
    if motion and board["word"] != village.minute // DAY:
        add(85 if days < 2 else 50, f"The parish council votes {when} on whether {council.question(village, motion)}.", "Have a word with somebody", "council")
    elif not motion and days > council.NOTICE:
        add(28, "The parish council has nothing to discuss. You could change that.", "Put down a motion", "council")

    # The allotments.
    plots = allotments.current(village)
    if allotments.may_act(village):
        mine, veg = plots["plots"][allotments.YOURS], plots["veg"]
        name = plots["named"] or f"your {veg}"
        days = (almanac.date.fromisoformat(plots["weighed"]) - today).days
        if mine["pests"]:
            add(75, [f"Something is eating {name}.", f"There are holes in {name}, and there weren’t yesterday.", f"{name[0].upper()}{name[1:]} is being eaten, and has started to look at you.", f"Whatever is living on {name} has told its friends."], "Go and see to it", "allotments")
        elif plots["clues"] and not plots["caught"]:
            add(62, [f"Somebody has been interfering with the {veg}s at night, and has left clues.", f"Somebody is up to something among the {veg}s after dark, and people are looking at each other."], "Work out who", "allotments")
        else:
            add(56 if days < 14 else 40, f"Nobody has seen to {name} today." + (f" It is weighed in {days} day{'s' if days != 1 else ''}." if 0 < days < 14 else ""), "Visit the allotments", "allotments")

    # Christmas.
    swap = christmas.this_year(village)
    if swap and not swap["opened"]:
        add(64, "There are parcels under the tree, and nobody has said that you can't feel them.", "Feel the parcels", "presents")

    # And if there is nothing else.
    quiz = village.quiz
    if not quiz or quiz["day"] != village.minute // DAY or len(quiz["answers"]) < len(quiz["questions"]):
        add(30, ["Today's quiz is about the people who live here.", "There’s a new quiz today, and the answers are all walking about outside."], "See how well you know them", "quiz")
    if village.is_dark() and today.month in (10, 11, 12, 1, 2) and "bishop" not in (village.angling or {}).get("book", {}):
        add(45, "Something very large is moving about under the bridge.", "Fetch some cheese", "fishing")
    else:
        add(20, "The river is quiet, and there is room on the bridge.", "Go fishing", "fishing")
    found.sort(key=lambda f: -f[0])
    return found
