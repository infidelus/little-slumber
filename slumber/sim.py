"""
The village itself: the clock, and everything that happens when it ticks.

One tick is one village minute. Village.tick() is the heart of the program: it
moves people about, starts conversations, lets small incidents happen, and at
midnight turns over a new day.
"""
import json
import random
from datetime import date, timedelta

from . import jokes, tealeaves, resting, birthdays, teamsheet, neighbour, nicknames, labels, benches, library, album, allotments, almanac, annual, beast, bestkept, bonfire, breakfast, cats, chatter, christmas, council, diaries, jigsaw, dinner, eclipses, eggs, favours, fete, firstfoot, football, gazette, ghosts, gossip, problems, hopes, letters, marsh, maypole, meddling, mine, museum, mystery, pancakes, raft, resident, snowman, sport, stranger, stars, supper, horoscope, callers, concert, drawing, theatre, visiting, wildlife, wireless, words, wassail, powercut, pig, bakeoff, treasure, flood, sportsday, jumble, bounds, straw, tune, seaside, remarks, walling, desk, traffic, band, rainbow, sweeping, bees, conkers, exchange, forecast, garden, lambs, marking, resolutions, settling, snails, spy, tin, valentines
from .mapmaker import VillageMap
from .people import ESSENTIAL, JOBS, PeopleMaker, Person, compatibility

DAY = 1440
SAVE_VERSION = 1


class Village:
    def __init__(self, seed, today=None, warm_up=15):
        """Found a new village, then let it run for a fortnight so it has some history."""
        self.seed = seed
        self.rng = random.Random(seed)
        today = today or date.today()
        self.start = today - timedelta(days=warm_up)
        self.minute = 0
        self.names = self._choose_names()
        self.map = VillageMap(random.Random(seed), self.names)
        self.people = {}
        self.cats = []
        self.weather = almanac.next_weather(self.rng, self.start, {})
        self.tomorrow = almanac.next_weather(self.rng, self.start + timedelta(days=1), self.weather)
        self.chronicle = []        # everything of note: {id, t, kind, text, weight, who}
        self.stories = []
        self.cases = []
        self.heist = None
        self.solved = 0
        self.bonds = {}            # "p1|p2" -> {"kind": "friends", "since": minute}
        self.weddings = []
        self.papers = []
        self.events = []
        self.incident_times = []
        self.almanac_log = []      # one line of weather per day, for the newspaper
        self.scores = {}           # results of matches and quizzes, for the newspaper
        self.counters = {}
        self.annals = []           # the parish register: the things worth remembering for ever
        self.invitations = []      # teas arranged for another day
        self.league = None         # this season's football or cricket (see sport.py)
        self.wild = []             # creatures about at the moment (see wildlife.py)
        self.nature = []           # recent sightings by villagers: [minute, kind, person id]
        self.seen = {}             # when each kind was last seen by anybody
        self.notebook = {}         # what you have spotted yourself: kind -> minute
        self.visits = []           # strangers at the pub, past and present (see stranger.py)
        self.presents = None       # the latest Secret Santa (see christmas.py)
        self.haunting = None       # the latest Hallowe'en (see ghosts.py)
        self.at_rest = {}          # headstone -> who settled its business, and when
        self.you = None            # you, if you have moved in (see resident.py)
        self.quiz = None           # today's questions (see quiz.py)
        self.trips = dict(sent=[], hosted=[], twins=[])     # comings and goings between villages (see visiting.py)
        self.show = None           # the latest pantomime (see theatre.py)
        self.plots = None          # the allotments, and what is growing on them (see allotments.py)
        self.angling, self.line = None, None    # the fishing record book, and your line, if it is in the water (see fishing.py)
        self.post = None           # your letters, and the answers (see letters.py)
        self.football = None                    # the last Boxing Day match, and who has won before (see football.py)
        self.orchard = None                     # three apple trees, and what was sung to them (see wassail.py)
        self.counter = None                     # who is waiting to be served in the shop (see counter.py)
        self.marsh = None                       # the way across the marsh, and what it has cost (see marsh.py)
        self.hopes = None                       # the slips in the jar in the church porch (see hopes.py)
        self.baking = None                      # the bake-off (see bakeoff.py)
        self.seaside = None                     # the outing on the last Monday in August (see seaside.py)
        self.favours = None                     # what the neighbours want, if you live here (see favours.py)
        self.kite = None                        # how high it went, and whose roof it is on (see kite.py)
        self.roof = None                        # what is standing under the leaks in the hall (see leaks.py)
        self.fog = None                         # how many strangers you have found in it (see fog.py)
        self.hapenny = None                    # the game on the table by the window (see hapenny.py)
        self.garden = None                     # what you have planted, if you live here (see garden.py)
        self.conkers = None                    # yours, and what it has beaten (see conkers.py)
        self.parking = None                    # who you have got out of the car park, and how many moves it took (see carpark.py)
        self.digs = None                       # what you have dug up, and where you have been digging today (see detector.py)
        self.snowballs = None                  # everybody that you have hit with one (see snowballs.py)
        self.fences = None                     # the game of fences, and who has won the others (see fences.py)
        self.bicycle = None                    # who you have beaten on it, and how fast (see bicycle.py)
        self.snaps = None                      # the photographs you have stuck in (see camera.py)
        self.balloon = None                    # where you have flown to (see balloon.py)
        self.seek = None                       # the game of hide and seek (see hideseek.py)
        self.been = None                       # which buildings you have been inside, on foot (see onfoot.py)
        self.hellos = None                     # who you have said hello to, on foot (see onfoot.py)
        self.gnomes = None                     # which of the nine gnomes you have found (see onfoot.py)
        self.papered = None                    # which buildings you have made out of paper (see papercraft.py)
        self.basic = None                      # the programs that you have typed into the old computer (see basic.py)
        self.adventure = None                  # the game on the old computer, and how far you have got (see adventure.py)
        self.foxgeese = None                   # the game of fox and geese, and who has won the others (see foxgeese.py)
        self.conjuror = None                   # which conjuring tricks you can do, and what somebody is thinking of (see conjuror.py)
        self.paperround = None                 # how you have done on the paper round (see paperround.py)
        self.robot = None                      # what the drawing robot has been taught, and what is on the wall (see robot.py)
        self.maze = None                       # which hedge maze it is, and what you have found in it (see maze.py)
        self.swaps = None                      # what you have swapped a button for (see swaps.py)
        self.pots = None                       # what you have made on the potter's wheel, and who has it (see pottery.py)
        self.bowls = None                      # the game of bowls, and who with (see bowls.py)
        self.quilts = None                     # the quilt on the frame, and who has the others (see quilt.py)
        self.handbells = None                  # what the handbell ringers have been taught (see handbells.py)
        self.problems = None                   # the letters to the problem page, and what came of them (see problems.py)
        self.sampler = None                    # the cross-stitch in the village hall (see sampler.py)
        self.canal = None                      # the locks (see locks.py)
        self.barndance = None                  # the barn dance (see barndance.py)
        self.poster = None                     # the travel poster at the bus stop (see poster.py)
        self.roast = None                      # Sunday dinner, and which of them you have cooked (see roast.py)
        self.ancestors = None                  # the letters from long-lost cousins (see ancestors.py)
        self.library = None                    # which books you've read, and who has got one of them (see library.py)
        self.marbles = None                    # the marble run on the back of the hall door (see marbles.py)
        self.benches = None                    # the ones that you've put up, and who has sat on them (see benches.py)
        self.birdtable = None                  # what's on it, who's been, and which of them you know (see birdtable.py)
        self.owls = None                       # the notes in code that you've read, and the one that you're on (see owls.py)
        self.schoolphoto = None                # the photograph that you're putting names to, and the ones that you have (see schoolphoto.py)
        self.clocks = None                     # the clocks on the clockmender's bench (see clocks.py)
        self.miniature = None                  # the model village, and what's wrong with it (see modelvillage.py)
        self.flicks = None                     # your flick books, and who has seen them (see flickbook.py)
        self.hidden = None                     # the word search, and what the letters left over have said (see wordsearch.py)
        self.folded = None                     # Consequences, and the ones that are up in the hall (see foldedpaper.py)
        self.planes = None                     # the paper aeroplanes, and what they have come down on (see aeroplane.py)
        self.bingo = None                      # the bingo, and how far the game has got (see bingo.py)
        self.ghostwalk = None                  # the ghost walk, and how far round you are (see ghostwalk.py)
        self.kaleidoscope = None               # what is in the kaleidoscope, and who has had a look (see kaleidoscope.py)
        self.auction = None                    # the auction, and what you have come home with (see auction.py)
        self.tangram = None                    # the broken tile, and what has been made of it (see tangram.py)
        self.ferry = None                      # who is on which side of the river (see ferry.py)
        self.nicknames = None                  # what people are called (see nicknames.py)
        self.lardycake = None                  # whose recipes you've worked out (see lardycake.py)
        self.lostproperty = None               # what's in the box, and what's been given back (see lostproperty.py)
        self.gobetween = None                  # who you're carrying messages for (see gobetween.py)
        self.snowglobe = None                  # what's in the snow globe, and what people make of it (see snowglobe.py)
        self.sty = None                        # how you get on with the prize pig (see pig.py)
        self.surprise = None                   # the party that you're arranging, and how many have come off (see surprise.py)
        self.draughts = None                   # the game of draughts, and who has won the others (see draughts.py)
        self.limericks = None                  # the limericks that you have recited in the pub (see limericks.py)
        self.topiary = None                    # the hedge outside the hall, and what it has been (see topiary.py)
        self.thoughts = None                   # the six people on the churchyard wall (see thoughts.py)
        self.introductions = None  # who you have introduced to whom (see introduce.py)
        self.stroll = None         # who you are out for a walk with, and where people have shown you (see strolling.py)
        self.stories_told = None   # the bedtime story that you’re in the middle of, and the ones that you’ve told (see bedtime.py)
        self.parcels = None        # the parcel on your hall table, and the ones that you’ve taken in for people (see nextdoor.py)
        self.haircuts = None       # who’s in your kitchen with a towel on, and everybody that you’ve done (see haircut.py)
        self.waitingroom = None    # who’s sitting in the doctor’s waiting room, and who came in first (see waitingroom.py)
        self.babysitting = None    # whose baby you’re minding, and what every baby’s noises meant last time (see babysitting.py)
        self.tug = None            # the tug of war (see tugofwar.py)
        self.footprints = None     # who has been through the mud (see footprints.py)
        self.hopscotch = None                      # what the children have chalked, and how far you have got (see hopscotch.py)
        self.charades = None                       # who is being acted out, and by whom (see charades.py)
        self.winking = None                        # who is round the table, and who is winking (see winking.py)
        self.captions = None                       # what you have sent in to the caption competition (see captions.py)
        self.passiton = None                       # the row that is whispering, and who is in it (see passiton.py)
        self.dollshouse = None                     # the model on the table, and whose it is (see dollshouse.py)
        self.imagined = None                       # a tea party, and who you've met at them (see imaginary.py)
        self.wrongcoats = None                     # who went home from the hall in whose coat (see wrongcoats.py)
        self.doorframe = None                      # the pencil marks that you've made (see doorframe.py)
        self.onetorch = None                       # whoever is waiting to come home over the plank (see onetorch.py)
        self.chairs = None                         # whose party it is, and who's still in (see chairs.py)
        self.tooth = None                          # whose tooth it is, and which boards creak (see tooth.py)
        self.threelegged = None                    # who's in the relay, and how the practices went (see threelegged.py)
        self.lunchbox = None                       # whose lunch it is, and what they won't have touching what (see lunchbox.py)
        self.givingback = None                     # what's been borrowed, and the round with the barrow (see givingback.py)
        self.parcel = None                         # whose party it is, and which records there are (see parcel.py)
        self.tealeaves = None                      # whose cup it is, and what ought to come true by tomorrow (see tealeaves.py)
        self.jokes = None                          # the joke that’s going round, and who’s laughed at it (see jokes.py)
        self.sillydays = None                      # what sort of day it is, and who’s joined in (see sillydays.py)
        self.sweets = None                         # who’s in the shop with their pocket money, and what they want (see sweets.py)
        self.sleepover = None                      # who’s on the floor of the hall, and who’s awake (see sleepover.py)
        self.busqueue = None                       # who’s waiting for the number 12, and who was there first (see busqueue.py)
        self.oddone = None                         # four people, and three of them have something in common (see oddone.py)
        self.goodbye = None                        # whose house you’re trying to leave, and how it’s going (see goodbye.py)
        self.welly = None                          # today’s welly, and how far you’ve thrown it (see welly.py)
        self.crossed = None        # the telephone call that you are listening to (see crossed.py)
        self.shoes = None          # whose shoes you are in, and whose you have been in (see shoes.py)
        self.napkins = None        # which ones you can fold (see napkins.py)
        self.resting = None        # who is remembered, and by whom (see resting.py)
        self.pinball = None        # your best on the table in the hall (see pinball.py)
        self.birthdays = None      # the cards that you have sent, and the ones that you have had (see birthdays.py)
        self.teamsheet = None      # who you have picked for Saturday, and how the last lot got on (see teamsheet.py)
        self.beetle = None         # how you have got on at the beetle drive (see beetle.py)
        self.brought = None        # whoever you know who lives here, and the colours that have been chosen (see neighbour.py)
        self.golf = None                       # the crazy golf, and who you are going round with (see golf.py)
        self.sign = None                       # the village sign, and the ones before it (see villagesign.py)
        self.training = None                   # what the dogs have been taught, and what they think it was (see training.py)
        self.patience = None                   # a pack of cards, and somebody looking over your shoulder (see patience.py)
        self.dresser = None                    # two photographs, and what is different (see dresser.py)
        self.pulpit = None                     # the word on the board outside the church (see pulpit.py)
        self.batting = None                    # three overs of cricket (see batting.py)
        self.passage = None                    # how far along it you have got, under the pub (see passage.py)
        self.skittles = None                   # the game in the shed behind the pub (see skittles.py)
        self.flags = None                      # what is being waved about on the church tower (see flags.py)
        self.window = None                     # the church window, and what has gone back into it (see window.py)
        self.footing = None                    # who goes over which doorstep at New Year (see firstfoot.py)
        self.morris = None                     # the pebbles on the bench in the porch (see morris.py)
        self.milk = None                       # what you have told the milk float to do (see milk.py)
        self.guessing = None                   # twenty cards, and whoever you are playing (see guessing.py)
        self.spying = None                     # this week's page of the I-Spy book (see spy.py)
        self.snails = None                     # the snail racing, and which of them you fancied (see snails.py)
        self.signs = None                      # whether it will rain, and what you said (see forecast.py)
        self.resolve = None                    # what people have promised at New Year, and for how long (see resolutions.py)
        self.bees = None                       # what the bees have been told, and the honey (see bees.py)
        self.company = None                    # whoever has come to tea with you, and everybody who has (see company.py)
        self.exchange = None                   # the telephone exchange, and who is ringing (see exchange.py)
        self.marking = None                    # the news books from the school (see marking.py)
        self.tin = None                         # what is buried on the green, and until when (see tin.py)
        self.mole = None                        # how you are getting on with him (see mole.py)
        self.dreams = None                      # what you have dreamt about (see dreams.py)
        self.valentines = None                  # who has sent one, and where it went (see valentines.py)
        self.lambs = None                       # who has had one, and what it is called (see lambs.py)
        self.chorus = None                      # the birds that you know by ear (see chorus.py)
        self.broom = None                       # how well you sweep (see sweeping.py)
        self.ride = None                        # what you noticed on the bus (see busride.py)
        self.rainbow = None                     # whether you have been to the end of it (see rainbow.py)
        self.washing = None                     # whose it all is (see washing.py)
        self.sticks = None                      # Pooh sticks (see sticks.py)
        self.trains = None                      # the model railway, and what is standing where (see railway.py)
        self.needles = None                     # what you are knitting, and who has had to wear the rest (see knitting.py)
        self.tune = None                        # what everybody is humming (see tune.py)
        self.raft = None                        # the raft race (see raft.py)
        self.beast = None                       # what was seen in the dark (see beast.py)
        self.darts = None                       # the other slate behind the bar (see darts.py)
        self.sheep = None                       # how you got on with the sheepdog (see sheep.py)
        self.desk = None                        # who has been editing the Gazette (see desk.py)
        self.walling = None                     # the wall at Far Field (see walling.py)
        self.asking = None                      # who has been told the way today (see asking.py)
        self.straw = None                       # scarecrow week (see straw.py)
        self.edge = None                        # beating the bounds (see bounds.py)
        self.stall = None                       # the jumble sale (see jumble.py)
        self.races = None                       # school sports day (see sportsday.py)
        self.flood = None                       # when the river comes up (see flood.py)
        self.treasure = None                    # the torn map, and what has been dug up (see treasure.py)
        self.pig = None                         # the prize pig, when she is out (see pig.py)
        self.powercut = None                    # the night the lights went out (see powercut.py)
        self.bestkept = None                    # the Best Kept Village competition (see bestkept.py)
        self.breakfast = None                   # the wedding breakfast, and the ones before it (see breakfast.py)
        self.crib = None                        # the cribbage, and any game that is on (see crib.py)
        self.drawing = None                     # the drawing class, and who drew which (see drawing.py)
        self.gallery = []                       # what you have drawn there
        self.concert = None                     # the last time that you picked up the baton (see concert.py)
        self.callers = None                     # who has knocked on your door on Hallowe'en (see callers.py)
        self.band = None                        # who is in the band, and what is on the music stand (see band.py)
        self.horoscope = None                   # what is going to happen, unless you stop it (see horoscope.py)
        self.supper = None                      # the seating plan for the next supper in the hall (see supper.py)
        self.stars = None                       # what you have found in the sky, and who lies on the green looking at it (see stars.py)
        self.wireless = None                    # what you have found on it, and what is written on the envelope (see wireless.py)
        self.dominoes = None                    # the slate behind the bar, and any game that is on (see dominoes.py)
        self.crossword = None                   # this week's, and what is written in it (see crossword.py)
        self.maypole = None                     # May Day, and who held which ribbon (see maypole.py)
        self.guy = None                         # Bonfire Night, and what is in the tin (see bonfire.py)
        self.album = None                       # the photographs (see album.py)
        self.bells = None                       # how the ringing has gone (see bells.py)
        self.museum = None                      # what is in the cabinet in the hall (see museum.py)
        self.jigsaw = None                      # the one on the corner table in the pub (see jigsaw.py)
        self.diaries = {}                       # who wrote what, and who has been reading it (see diaries.py)
        self.pancakes = None                    # the last Pancake Race, and the record (see pancakes.py)
        self.eggs = None                        # this Easter's eggs, and who has found them (see eggs.py)
        self.fete = None                        # the stalls at the last Village Fete (see fete.py)
        self.rink = None                        # skating on the pond, and the best there has been (see skating.py)
        self.snowman, self.thawed = None, []    # the one on the green, and those who went before (see snowman.py)
        self.dinner = None         # who is sitting where at Christmas (see dinner.py)
        self.council = None        # the parish council, and what it has built (see council.py)
        self.year, self.annuals = annual.blank(self), []     # the tally for the Review of the Year, and old ones (see annual.py)
        self.last_meddle = -1      # the day number on which you last interfered
        self.chats = []            # who has just been nattering to whom (for the speech bubbles)
        self.overheard, self.saying = [], []    # what has just been said, for anybody listening in (see chatter.py)
        self.whys = {}             # why everybody is doing what they are doing (see _because)
        self._populate()
        allotments.current(self)
        self._plan_day()
        self.annals.append(dict(t=0, kind="village", text=f"This register was opened, with {len(self.people)} names in it."))
        self.run(warm_up * DAY)

    def _choose_names(self):
        rng = self.rng
        cottages = words.COTTAGES[:]
        rng.shuffle(cottages)
        return dict(village=f"{rng.choice(words.VILLAGE_FIRST)} {rng.choice(words.VILLAGE_SECOND)}",
                    river=f"River {rng.choice(words.RIVERS)}", pub=rng.choice(words.PUBS),
                    church=f"{rng.choice(words.SAINTS)} church",
                    cottages=[c if c == "Mole End" else f"{c} Cottage" for c in cottages[:20]])

    def _populate(self):
        rng, today = self.rng, self.today()
        maker = PeopleMaker(rng)
        surnames = words.SURNAMES[:]
        rng.shuffle(surnames)
        homes = self.homes()
        # Leave one cottage empty: somebody will want it.
        for i, home in enumerate(homes[:-1]):
            sort = ["family", "elders", "single", "couple"][i] if i < 4 else None
            for person in maker.household(today, home, surnames[i % len(surnames)], sort):
                self.people[person.id] = person
        self.counters["person"] = maker.next_id
        workers = [p for p in self.people.values() if 20 <= p.age(today) < 67]
        rng.shuffle(workers)
        for job, person in zip(JOBS, workers):
            person.job = job
            maker.set_hours(person, person.age(today))
        everyone = list(self.people.values())
        for a in everyone:
            for b in everyone:
                if a is not b and b.id not in a.relations:
                    a.relations[b.id] = max(-60, min(60, rng.gauss(compatibility(a, b) * 8 + 5, 12)))
            door = self.map.places[a.home]["door"]
            a.x, a.y, a.place, a.spot = door[0], door[1], a.home, list(door)
        names = words.CATS[:]
        rng.shuffle(names)
        for name, home in zip(names[:5], rng.sample(homes[:-1], 5)):
            x, y = self.map.places[home]["door"]
            self.cats.append(dict(name=name, home=home, x=x, y=y, colour=rng.choice(
                ["#d98a3d", "#3b3532", "#8d8a86", "#efe6d6", "#6d5140"])))

    # -- handy questions ----------------------------------------------------
    def new_id(self, kind):
        self.counters[kind] = self.counters.get(kind, 0) + 1
        return self.counters[kind]

    # Two things that only change at midnight, remembered because they are asked for so often.
    _day = (-1, None)          # (day number, date)
    _dawdlers = (-1, frozenset())   # (day number, the ids of slow walkers)

    def today(self):
        number = self.minute // DAY
        if self._day[0] != number:
            self._day = (number, self.start + timedelta(days=number))
        return self._day[1]

    def _is_slow(self, person):
        """Small children and the very old take one step a minute rather than two."""
        number = self.minute // DAY
        if self._dawdlers[0] != number:
            today = self.today()
            self._dawdlers = (number, {p.id for p in self.living() if not 5 <= p.age(today) <= 76})
        return person.id in self._dawdlers[1]

    def date_of(self, minute):
        return self.start + timedelta(days=minute // DAY)

    def hour(self):
        return (self.minute % DAY) / 60

    def season(self):
        return almanac.season_of(self.today())

    def clock(self, minute):
        hour, mins = divmod(minute % DAY, 60)
        return f"{hour % 12 or 12}.{mins:02d}{'am' if hour < 12 else 'pm'}"

    def sky(self):
        return self.weather["am"] if self.hour() < 13 else self.weather["pm"]

    def is_dark(self):
        rise, down = almanac.sun_times(self.today())
        return not rise <= self.minute % DAY <= down

    def living(self):
        return [p for p in self.people.values() if p.alive]

    def is_adult(self, person):
        return person.age(self.today()) >= 18

    def homes(self):
        return [k for k, p in self.map.places.items() if p["kind"] == "home"]

    def empty_homes(self):
        """Cottages with nobody in them, not counting people who are only away on a visit."""
        away = visiting.away(self)
        occupied = {p.home for p in self.people.values() if p.alive or p.id in away}
        return [h for h in self.homes() if h not in occupied]

    def workplace(self, person):
        place = JOBS[person.job][1]
        return person.home if place == "home" else place

    def place_name(self, place, speaker=None):
        if speaker and place == speaker.home:
            return "home"
        return self.map.places[place]["name"]

    def related(self, a, b):
        return (a.partner == b.id or a.id in b.parents or b.id in a.parents
                or bool(set(a.parents) & set(b.parents)) or a.home == b.home)

    # -- writing things down --------------------------------------------------
    def tell(self, text, kind="village", weight=3, who=()):
        """Add a line to the village chronicle. Heavier lines make the front page."""
        text = text[0].upper() + text[1:]
        self.chronicle.append(dict(id=self.new_id("line"), t=self.minute, kind=kind, text=text,
                                   weight=weight, who=[p.id for p in who]))
        del self.chronicle[:-900]
        annual.note(self, kind, who, text)
        if kind in ("romance", "farewell", "birth", "arrival", "departure", "event", "sport", "stranger") and weight >= 7:
            self.annals.append(dict(t=self.minute, kind=kind, text=text))
        for p in who:
            p.remember(self.minute, text)

    def adjust(self, a, b, amount):
        """Change what a thinks of b."""
        a.relations[b.id] = max(-100, min(100, a.relations.get(b.id, 0) + amount))

    def recall(self, person, other, amount, what):
        """
        Give somebody a memory of somebody else, good or bad, and let it colour their opinion.

        The words should follow "the time", as in "the time Percy laughed at the hat".
        """
        if person is other or not other.alive:
            return
        person.memories.append([self.minute, other.id, amount, f"the time {what}"])
        del person.memories[:-14]
        self.adjust(person, other, amount)
        bond = self.bonds.get("|".join(sorted((person.id, other.id))))
        if amount >= 13 and bond and bond["kind"] == "feud":
            # Kindness from somebody you are not speaking to is very hard to argue with.
            self.adjust(person, other, 45)
            self.adjust(other, person, 45)

    def strongest_memory(self, a, b, good):
        """The best (or worst) thing either of these two remembers about the other, if there is one."""
        found = []
        for one, other in ((a, b), (b, a)):
            for when, who, amount, what in one.memories:
                if who == other.id and (amount > 0) == good:
                    fading = 1 + (self.minute - when) / (30 * DAY)
                    found.append((abs(amount) / fading, what))
        return max(found)[1] if found else ""

    # -- the clock ------------------------------------------------------------
    def run(self, minutes):
        for _ in range(int(minutes)):
            self.tick()

    def tick(self):
        self.minute += 1
        now = self.minute % DAY
        if now == 0:
            self._new_day()
        for event in self.events:
            # Count heads before anybody has a chance to slip off home.
            if event["key"] == "sport" and event["start"] < now < event["end"] - 20 and now % 4 == 0:
                self._run_about(event)
            if event["key"] == "panto" and now == event["start"]:
                theatre.curtain_rises(self, event)
            if now == event["end"]:
                if event["key"] == "tea":
                    meddling.tea_is_over(self, event)
                elif event["key"] == "rehearsal":
                    theatre.rehearse(self)
                elif event["key"] == "panto":
                    theatre.curtain_falls(self, event)
                elif event["key"] == "veg":
                    allotments.weigh(self, event)
                else:
                    self._event_ends(event)
        for person in self.people.values():
            if not person.alive:
                continue
            if not person.place:
                self._walk(person)
            elif self.minute >= person.until:
                self._decide(person)
        if self.you:
            resident.watch(self)
        bestkept.watch(self)
        powercut.watch(self)
        pig.watch(self)
        traffic.watch(self)
        if now % 3 == 0:
            wildlife.stir(self)
            ghosts.watch(self)
        if now % 10 == 0:
            stranger.watch(self)
            tealeaves.watch(self)
            jokes.watch(self)
            christmas.watch(self)
            dinner.watch(self)
            letters.watch(self)
            snowman.watch(self)
            fete.watch(self)
            eggs.watch(self)
            diaries.watch(self)
            jigsaw.watch(self)
            museum.watch(self)
            wassail.watch(self)
            bonfire.watch(self)
            hopes.watch(self)
            problems.watch(self)
            library.watch(self)
            benches.watch(self)
            album.watch(self)
            wireless.watch(self)
            stars.watch(self)
            eclipses.watch(self)
            supper.watch(self)
            breakfast.watch(self)
            bakeoff.watch(self)
            treasure.watch(self)
            flood.watch(self)
            straw.watch(self)
            beast.watch(self)
            raft.watch(self)
            tune.watch(self)
            nicknames.watch(self)
            seaside.watch(self)
            lambs.watch(self)
            tin.watch(self)
            marking.watch(self)
            exchange.watch(self)
            bees.watch(self)
            resolutions.watch(self)
            forecast.watch(self)
            snails.watch(self)
            spy.watch(self)
            garden.watch(self)
            conkers.watch(self)
            firstfoot.watch(self)
            settling.watch(self)
            valentines.watch(self)
            rainbow.watch(self)
            favours.watch(self)
            callers.watch(self)
            visiting.watch(self)
            allotments.watch(self)
            if now % 60 == 0:
                annual.watch(self)
            self._conversations()
            if now % 20 == 0:
                cats.prowl(self)
                labels.met(self)
        if self.incident_times and now >= self.incident_times[0]:
            self.incident_times.pop(0)
            self._incident()
        for event in self.events:
            if event["key"] == "concert" and now == event["start"] - 60:
                for pid in band.players(self):
                    self.people[pid].until = self.minute
            if now == event["start"] - 25:
                # Down tools: it is time to set off.
                for pid in event["going"]:
                    self.people[pid].until = self.minute
        if self.heist:
            mystery.watch(self)
            if now == 8 * 60 and self.heist and "taken" in self.heist:
                mystery.discover(self)
        if now == 6 * 60 and self.today().weekday() == 5:
            self.papers.append(gazette.make_issue(self))
            del self.papers[:-30]
            self.tell(words.GAZETTE_CAME[self.minute // DAY // 7 % len(words.GAZETTE_CAME)].format(village=self.names["village"]), "paper", 2)
        if now % 10 == 0:
            horoscope.watch(self)            # last of all, to see whether it came true

    # -- getting about ----------------------------------------------------------
    def _walk(self, person):
        here, there = (person.x, person.y), tuple(person.spot)
        if here != there:
            way = self.map.directions_to(there)
            here = way.get(here, there)
            if here != there and not self._is_slow(person):
                here = way.get(here, there)
            person.x, person.y = here
        if here == there:
            person.place, person.going = person.going, ""
            person.log.append([self.minute, person.place])
            del person.log[:-60]

    def _send(self, person, place, activity, minutes):
        """Set somebody off towards a place. The minutes count from when they leave."""
        person.activity = activity
        person.until = self.minute + max(1, int(minutes))
        if person.place == place:
            return
        person.going, person.place = place, ""
        person.spot = list(self.map.spot_in(self.map.places[place], self.rng))

    def _because(self, p, rule, options=(), fine=1.0):
        """Make a note of why, for anybody who asks. It is not saved, and nothing in the village depends on it."""
        self.whys[p.id] = dict(rule=rule, t=self.minute, options=options, fine=fine)

    def _decide(self, p):
        """What shall I do now? The rules are tried in order, and the first that fits wins."""
        rng, now, today = self.rng, self.minute % DAY, self.today()
        hour, age = now / 60, p.age(today)

        # 0. Up to no good.
        if self.heist and self.heist["culprit"] == p.id and self.heist["stage"] in ("going", "home"):
            self._because(p, "secret")
            if self.heist["stage"] == "going":
                return self._send(p, self.heist["place"], "just stretching the legs", 240)
            return self._send(p, p.home, "hurrying home", 30)

        # Christmas dinner comes before anything else, and nobody is too small for it.
        table = dinner.seat(self, p)
        if table:
            self._because(p, "event")
            return self._send(p, table, "at Christmas dinner", dinner.DONE - now)

        # Nor is anybody too small for the seaside.
        trip = seaside.on_the_coach(self, p)
        if trip:
            self._because(p, "event")
            return self._send(p, trip["place"], f"at {trip['name']}", trip["end"] - now)

        # 1. The very young stay with their family.
        if age < 4:
            self._because(p, "small")
            parents = [self.people[i] for i in p.parents if i in self.people and self.people[i].alive]
            guide = next((q for q in parents if q.place and q.place != q.home
                          and self.map.places[q.place]["outdoors"]), None)
            if guide and 9 < hour < 17:
                return self._send(p, guide.place, "being pushed about in a pram", 45)
            return self._send(p, p.home, "asleep" if hour < 7 or hour > 18.5 else "making a mess", 45)

        # 2. Strange business, or something is on.
        errand = stranger.on_errand(self, p) if p.guest else None
        if errand:
            self._because(p, "event")
            return self._send(p, *errand)
        for event in self.events:
            early = 60 if event["key"] == "concert" and p.id in band.players(self) else 25      # they have to tune up
            if p.id in event["going"] and event["start"] - early <= now < event["end"] - 5:
                self._because(p, "event")
                self._send(p, event["place"], f"at {event['name']}", event["end"] - now)
                if event["key"] == "concert":
                    concert.find_a_place(self, p)
                return None

        # A Sunday afternoon, and somebody to go and see.
        flowers = resting.visiting_them(self, p)
        if flowers:
            self._because(p, "flowers")
            return self._send(p, *flowers)

        # The bus won't wait for anybody.
        trip = traffic.going(self, p)
        if trip:
            self._because(p, "bus")
            if trip[1] == traffic.HOMEWARD:
                traffic.home_again(self, p)
            self._send(p, *trip)
            return traffic.join(self, p, trip[1])

        # 3. An eclipse, or a clear night, for anybody who would rather look at that than go to bed.
        above = eclipses.going(self, p) or stars.lying_down(self, p)
        if above:
            self._because(p, "event" if "Moon" in above[1] or "eclipse" in above[1] else "stars")
            return self._send(p, *above)

        # 4. Bed.
        if hour < p.wake or hour >= p.bed:
            self._because(p, "bed")
            wake = p.wake * 60 - now if hour < p.wake else p.wake * 60 + DAY - now
            if p.place == p.home:
                return self._send(p, p.home, "asleep", wake)
            return self._send(p, p.home, "heading home to bed", 1)

        # 5. School and work.
        if 4 <= age < 18 and self._school_is_open(today):
            if 8.3 <= hour < 15.4:
                self._because(p, "work")
                return self._send(p, "school", "at school", 15.5 * 60 - now)
        if p.job:
            _, place, days, start, end = JOBS[p.job]
            if today.weekday() in days and start - 0.4 <= hour < end and not self._bank_holiday(today, p):
                self._because(p, "work")
                if place == "rounds":
                    return self._rounds(p, end * 60 - now)
                lunch = 12.5 + (int(p.id[1:]) % 4) * 0.25
                if hour < lunch and start < 11:
                    return self._send(p, self.workplace(p), "at work", lunch * 60 - now)
                if hour < lunch + 0.6 and start < 11 and end > 14:
                    where = rng.choice(["bakery", "green", p.home]) if self._pleasant() else p.home
                    return self._send(p, where, "having lunch", 35)
                return self._send(p, self.workplace(p), "at work", min(120, end * 60 - now))

        # 6. Anything you have written in my_village.py.
        idea = None if p.guest or p.you else mine.suggest(self, p)
        if idea:
            self._because(p, "mine")
            return self._send(p, *idea, min(rng.randint(35, 110), max(10, p.bed * 60 - now)))

        # 7. Free time.
        self._leisure(p, hour, age)

    def _school_is_open(self, day):
        md = (day.month, day.day)
        holiday = (md >= (12, 20) or md <= (1, 4) or (7, 22) <= md <= (9, 2)
                   or abs((day - almanac.easter(day.year)).days) <= 7)
        return day.weekday() < 5 and not holiday

    def _bank_holiday(self, day, person):
        return (day.month, day.day) in ((12, 25), (12, 26), (1, 1)) + (((day.month, day.day),) if seaside.is_the_day(day) else ()) and person.job not in ("vicar", "farmer")

    def _pleasant(self):
        return self.sky() in ("clear", "cloud", "wind") and self.weather["temp"] > 3

    def _rounds(self, p, left):
        """The postie, the gardener and the constable are always on their way somewhere."""
        if p.job == "postie":
            place, doing = self.rng.choice(self.homes() + ["shop", "pub", "church"]), "delivering the post"
        elif p.job == "gardener":
            place, doing = self.rng.choice(["green", "churchyard", "allotments", "pond"]), "tidying the edges"
        else:
            place, doing = self.rng.choice(["green", "bridge", "shop", "pub", "school", "churchyard"]), "on the beat"
        return self._send(p, place, doing, min(left, self.rng.randint(12, 30) if p.job == "postie" else 60))

    def _leisure(self, p, hour, age):
        rng, outside = self.rng, self._pleasant()
        dark = self.is_dark()
        fine = 1.0 if outside else 0.15
        if dark:
            fine *= 0.12
        options = [(3 + 3 * dark + 2 * ("shy" in p.traits), p.home, None)]
        spot, doing, _ = words.HOBBIES[p.hobby]
        if spot == "home":
            options.append((2.5, p.home, doing))
        elif spot == "pub":
            if age >= 18 and 17 <= hour < 22.5:
                options.append((3, "pub", doing))
        elif spot == "church":
            options.append((1.2, "church", doing))
        else:
            options.append((4 * fine, spot, doing))
        if giant := allotments.grows_here(self, p):
            options.append((2.5 * fine, "allotments", f"seeing to the {giant}"))
        options += [(1.5 * fine, "green", "sitting on the bench"), (1.2 * fine, "pond", "feeding the ducks"),
                    (0.8 * fine, "wood", "walking in the wood"), (0.4 * fine, "bridge", "leaning on the bridge"),
                    (0.5 * fine, "churchyard", "reading the headstones")]
        if age < 16:
            options += [(5 * fine, "green", "playing"), (2 * fine, "wood", "building a den"),
                        (1.5 * fine, "bridge", "playing Pooh sticks")]
        if self.weather["snow"] > 3 and 8 < hour < 17:
            options.append((6 if age < 16 else 1.5, "green", "throwing snowballs"))
        if self.weather["frozen"] and 8 < hour < 17:
            options.append((6 if age < 16 else 1 if age > 70 else 3, "pond", "skating"))
        if 9 <= hour < 17 and self.today().weekday() < 6:
            options.append((1.8, "shop", "buying a few bits"))
        if 8 <= hour < 13.5 and self.today().weekday() in (1, 2, 3, 4, 5):
            options.append((1.2, "bakery", "choosing a bun"))
        if age >= 18 and (12 <= hour < 14 or 17.5 <= hour < 22.3):
            options.append((1.6 + 2 * ("chatty" in p.traits), "pub", "having a quiet half"))
        if p.dog and 7 < hour < 21:
            options.append((5, rng.choice(["wood", "green", "field", "bridge"]), f"walking {p.dog}"))
        if 10 < hour < 20.5:
            friends = [self.people[i] for i, v in p.relations.items()
                       if v > 45 and i in self.people and self.people[i].alive]
            friends = [q for q in friends if q.home != p.home and q.place == q.home and q.activity != "asleep"]
            if friends:
                friend = rng.choice(friends)
                options.append((2.2, friend.home, f"visiting {friend.first}"))
        options += traffic.tempting(self, p) + rainbow.tempting(self, p) + sweeping.tempting(self, p) + benches.tempting(self, p)
        weights = [max(0.01, o[0]) for o in options]
        _, place, doing = rng.choices(options, weights)[0]
        self._because(p, "free", [(w, o[1], o[2]) for w, o in zip(weights, options)], fine)
        doing = doing or rng.choice(powercut.AT_HOME if powercut.is_out(self) else ["pottering", "having a cup of tea", "reading the paper", "doing the crossword",
                                     "listening to the wireless", "looking for the other sock"]
                                    if age >= 16 else ["drawing", "building something", "being noisy", "reading"])
        stay = rng.randint(35, 110)
        self._send(p, place, doing, min(stay, max(10, p.bed * 60 - self.minute % DAY)))
        traffic.join(self, p, doing)
        rainbow.join(self, p, doing)
        sweeping.join(self, p, doing)
        benches.join(self, p, doing)

    def _run_about(self, event):
        """Keep the players moving, with or without purpose."""
        for pid in event["going"]:
            p = self.people[pid]
            if p.place == event["place"] and self.rng.random() < 0.5:
                p.place, p.going = "", event["place"]
                p.spot = list(self.map.spot_in(self.map.places[event["place"]], self.rng))

    # -- talking ------------------------------------------------------------------
    def _conversations(self):
        together, away, town = {}, seaside.away(self), traffic.in_town(self)
        for p in self.people.values():
            if p.alive and p.place and p.activity not in ("asleep", "just stretching the legs"):
                together.setdefault("seaside" if p.id in away else "town" if p.id in town else p.place, []).append(p)
        for group in together.values():
            if len(group) < 2:
                continue
            for _ in range(min(6, 1 + len(group) // 4)):
                if self.rng.random() < 0.4:
                    a, b = self.rng.sample(group, 2)
                    self._chat(a, b)

    def _chat(self, a, b):
        today = self.today()
        if a.age(today) < 5 or b.age(today) < 5:
            return
        rng = self.rng
        self.chats.append([self.minute, a.id, b.id])
        del self.chats[:-30]
        before, self.saying = (a.relations.get(b.id, 0), b.relations.get(a.id, 0)), []
        like = compatibility(a, b)
        if self._might_court(a, b):
            like += 1.4          # hope makes everybody better company
        for one, other in ((a, b), (b, a)):
            pull = like * 0.32 + rng.gauss(0.12, 1.3)
            now = one.relations.get(other.id, 0)
            # Extreme feelings are hard to push further.
            pull *= 1 - abs(now) / 130 if pull * now > 0 else 1
            self.adjust(one, other, pull)
            one.mood += 0.4 if pull > 0 else -0.4
        if rng.random() < 0.38:
            gossip.pass_on(self, a, b)
        if rng.random() < 0.22:
            gossip.pass_on(self, b, a)
        stranger.compare_notes(self, a, b)
        tune.overheard(self, a, b)
        jokes.overheard(self, a, b)
        chatter.note(self, a, b, before, self.saying)
        self._check_bond(a, b)

    def _might_court(self, a, b):
        """Are these two both single, both grown up, and each other's sort of person?"""
        if a.partner or b.partner or a.guest or b.guest or a.you or b.you or self.related(a, b) or neighbour.left_alone(self, a) or neighbour.left_alone(self, b):
            return False
        today = self.today()
        ages = a.age(today), b.age(today)
        return (min(ages) >= 20 and abs(ages[0] - ages[1]) <= 14
                and a.fancies in ("either", b.they) and b.fancies in ("either", a.they))

    def _check_bond(self, a, b):
        """Have these two become friends, enemies, or something more?"""
        if self.related(a, b):
            return
        rng = self.rng
        key = "|".join(sorted((a.id, b.id)))
        bond = self.bonds.get(key)
        kind = bond["kind"] if bond else ""
        warmth = (a.relations[b.id] + b.relations[a.id]) / 2
        if kind == "feud":
            if warmth > -12:
                del self.bonds[key]
                reason = self.strongest_memory(a, b, good=True)
                why = f"It was {reason} that did it." if reason else "Neither will say who apologised."
                self.tell(f"{a.name} and {b.name} are speaking again. {why}", "friendship", 6, [a, b])
            return
        if warmth < -48 and self.is_adult(a) == self.is_adult(b):
            cause = self.strongest_memory(a, b, good=False) or rng.choice(["a borrowed ladder", "the height of a hedge", "a remark about gravy",
                                "whose turn it was to do the church flowers", "the correct way to make tea",
                                "something said in 1998", "a parking space", "the cribbage score",
                                "an unreturned casserole dish"])
            self.bonds[key] = dict(kind="feud", since=self.minute, cause=cause)
            self.tell(f"{a.name} and {b.name} have fallen out over {cause}.", "feud", 6, [a, b])
            return
        if not kind and warmth > 62 and self.is_adult(a) == self.is_adult(b):
            reason = self.strongest_memory(a, b, good=True)
            self.bonds[key] = dict(kind="friends", since=self.minute, cause=reason)
            since = f" It goes back to {reason}." if reason else ""
            line = words.FIRM_FRIENDS[self.minute // DAY % len(words.FIRM_FRIENDS)]
            self.tell(line.format(a=a.name, b=b.name) + since, "friendship", 4 if reason else 3, [a, b])
            return
        today = self.today()
        free = self._might_court(a, b)
        if kind == "friends" and free and warmth > 64 and rng.random() < 0.06:
            if any(v["kind"] in ("courting", "engaged") and set(k.split("|")) & {a.id, b.id}
                   for k, v in self.bonds.items()):
                return
            self.bonds[key] = dict(kind="courting", since=self.minute)
            self.tell(f"{a.name} and {b.name} were seen sharing an umbrella. It was not raining.",
                      "romance", 6, [a, b])
        elif kind == "courting" and free and self.minute - bond["since"] > 18 * DAY and rng.random() < 0.05:
            bond["kind"] = "engaged"
            day = today + timedelta(days=rng.randint(14, 28))
            day += timedelta(days=(5 - day.weekday()) % 7)
            self.weddings.append(dict(date=day.isoformat(), pair=[a.id, b.id]))
            self.tell(f"{a.name} and {b.name} are engaged! The wedding is on {day.day} {day:%B}.",
                      "romance", 8, [a, b])

    # -- small events ----------------------------------------------------------------
    def _incident(self, only=None):
        """Something small happens to somebody, somewhere it could really have happened. Returns whether it did."""
        rng, season, sky = self.rng, self.season(), self.sky()
        recent = [s["versions"][0]["key"] for s in self.stories[-20:]]
        possible, away = [], seaside.away(self) | traffic.in_town(self)
        for p in self.living():
            if p.id in away or not p.place or p.activity == "asleep" or p.age(self.today()) < 5 or (only and p is not only):
                continue
            kind = self.map.places[p.place]["kind"]
            for incident in words.INCIDENTS:
                needs = incident.get("needs", {})
                if (incident["where"] == kind and incident["key"] not in recent
                        and season in needs.get("season", [season]) and sky in needs.get("weather", [sky])
                        and (not needs.get("adult") or self.is_adult(p))
                        and (not needs.get("cold") or self.weather["frozen"])
                        and not (incident["key"] in ("pond", "swan") and self.weather["frozen"])):
                    possible.append((3 if kind != "home" else 0.25, p, incident))
        if not possible:
            return False
        _, person, incident = rng.choices(possible, [w for w, _, _ in possible])[0]
        witnesses = [q for q in self.living() if q.place == person.place and q is not person and q.id not in away
                     and q.activity != "asleep"][:4]
        story = gossip.new_story(self, incident, person, witnesses)
        person.mood += incident["mood"]
        self.tell(gossip.wording(self.people, story["versions"][0]) + "." + remarks.about(self, person, incident, witnesses, story["id"]), "incident", 4, [person])
        self._bystanders(person, incident, witnesses)
        nicknames.noted(self, person, incident, witnesses)
        return True

    def _bystanders(self, person, incident, witnesses):
        """How the people who saw it behaved, which will be remembered long after the thing itself."""
        rng = self.rng
        what = f"{incident['did'][0]} {incident['thing'][0]}"
        for w in witnesses:
            if self.related(person, w) or w.age(self.today()) < 5:
                continue
            if incident["key"] in ("loaf", "biscuit", "queue", "sprouts"):
                # These are only funny if it wasn't you who went without.
                if rng.random() < 0.5 and "kind" not in w.traits:
                    self.recall(w, person, -9, f"{person.first} {what}")
            elif incident["mood"] < 0:
                helpful = 0.35 + 0.4 * ("kind" in w.traits) - 0.25 * ("grumpy" in w.traits)
                helpful += person.relations.get(w.id, 0) / 200
                if rng.random() < helpful:
                    self.recall(person, w, 13, f"{w.first} was kind when {person.first} {what}")
                    self.adjust(w, person, 5)
                elif rng.random() < 0.6:
                    self.recall(person, w, -11, f"{w.first} laughed when {person.first} {what}")
            elif "proud" in w.traits and rng.random() < 0.5:
                self.recall(w, person, -8, f"{person.first} {what} and would not stop mentioning it")
            elif rng.random() < 0.25:
                self.recall(person, w, 8, f"{w.first} was there when {person.first} {what}")

    def _event_ends(self, event):
        album.occasion(self, event)
        if event["key"] == "candles":
            return None                      # powercut.py has the last word
        if event["key"] == "beastwatch":
            said = beast.result(self)
            return said and self.tell(said[0], "beast", 7, said[1])
        if event["key"] == "seaside":
            said = seaside.result(self)
            return said and self.tell(said[0], "event", 8, said[1])
        if event["key"] == "rafts":
            said = raft.result(self)
            return said and self.tell(said[0], "event", 8, said[1])
        if event["key"] == "bounds":
            said = bounds.result(self)
            return said and self.tell(said[0], "village", 7, said[1])
        if event["key"] == "jumble":
            said = jumble.result(self)
            return said and self.tell(said[0], "village", 7, said[1])
        if event["key"] == "sportsday":
            said = sportsday.result(self)
            return said and self.tell(said[0], "village", 7, said[1])
        if event["key"] == "bakeoff":
            said = bakeoff.result(self)
            return said and self.tell(said[0], "village", 7, said[1])
        if event["key"] == "council":
            return council.meet(self, [p for p in self.living() if p.place == event["place"]])
        if event["key"] == "supper":
            said = supper.result(self)
            return said and self.tell(f"Ten people sat down to {supper.NAMES[self.today().month]}. {said}", "event", 5)
        if event["key"] == "drawing":
            said = drawing.result(self)
            return said and self.tell(said[0], "event", 4, said[1])
        if event["key"] == "breakfast":
            said = breakfast.result(self)
            return said and self.tell(said[0], "romance", 6, said[1])
        if event["key"] == "concert":
            text, who = concert.result(self)
            return self.tell(text, "event", 5, who)
        if event["key"] == "panto" or not event["grand"] and event["key"] not in ("sport", "quiz", "dartsnight"):
            return
        there = [p for p in self.living() if p.place == event["place"]]
        if event["key"] == "sport":
            return sport.play(self, event, [p for p in there if p.id in event["going"]])
        for p in there:
            p.mood += 6
        rng = self.rng
        adults = [p for p in there if self.is_adult(p)]
        if len(adults) < 2:
            if event["grand"]:
                self.tell(f"Hardly anybody came to {event['name']}. The biscuits were not wasted.", "event", 5)
            return
        star, other = rng.sample(adults, 2)
        race = match = ""
        if event["key"] == "pancake":
            race, star, other = pancakes.result(self)
        verse = " " + wassail.result(self) if event["key"] == "wassail" else " " + bonfire.result(self) if event["key"] == "bonfire" else " " + maypole.result(self) if event["key"] == "mayday" else " " + supper.result(self) if event["key"] == "harvest" else ""
        if event["key"] == "boxing":
            match, star = football.result(self)
        lines = {
            "newyear": "{n} people walked off the mince pies. {a} led the way, confidently, into a bog.",
            "wassail": "{n} people sang to the apple trees. {a} insists the trees joined in.{verse}",
            "pancake": "{race}",
            "eggs": "{eggs}",
            "mayday": "{n} people danced round the maypole. {a} had to be unwound from it.{verse}",
            "midsummer": "{n} people stayed up for the longest day. {a} fell asleep before the sandwiches.",
            "fete": "{a} took first prize at the Village Fete, to the visible distress of {b}. {n} people came.",
            "harvest": "{n} people sat down to the Harvest Supper. {a} and {b} both brought the same pie.{verse}",
            "halloween": "{a} won best costume at the Hallowe'en party and has explained that it was not a costume.",
            "bonfire": "{n} people watched the bonfire. {a} was in charge of the matches, and will not be again.{verse}",
            "carols": "{n} people sang carols on the green. {a} held the last note until asked to put it down.",
            "midnight": "{n} people walked home from church by lantern. {a} wished everybody a merry Christmas, twice.",
            "christmas": "{n} people came to church on Christmas morning. {a} wore the jumper. {b} averted their eyes.",
            "boxing": "{match}",
            "nye": "{n} people saw the old year out. {a} knew all the words to Auld Lang Syne, or some words, anyway.",
            "wedding": "{n} people threw confetti. {a} caught the bouquet. {b} caught a cold.",
        }
        if event["key"] in lines:
            if event["key"] == "newyear":
                lines["newyear"] = marsh.result(self) or lines["newyear"]
            text = lines[event["key"]].format(a=star and star.name, b=other and other.name, race=race, n=len(there), eggs=eggs.result(self) if event["key"] == "eggs" else "",
                                              match=match, verse=verse.rstrip())
            self.tell(text, "event", 8, [star] if star else [])
        else:
            loser = other.name
            result = {"quiz": f"{star.name} won the pub quiz. {loser} maintains that the capital of Australia is Sydney.",
                      "dartsnight": f"{star.name} won darts night. {loser} hit the clock."}[event["key"]]
            self.scores[event["key"]] = [self.minute, result]
        contest = dict(quiz="at the pub quiz", dartsnight="on darts night", fete="at the fete",
                       pancake="in the Pancake Race")
        if event["key"] in contest and star and other and not self.related(star, other):
            if "proud" in other.traits or "grumpy" in other.traits:
                self.recall(other, star, -12, f"{star.first} beat {other.first} {contest[event['key']]}")
            elif rng.random() < 0.3:
                self.recall(star, other, 9, f"{other.first} was gracious about losing to {star.first}")

    # -- each new day -------------------------------------------------------------------
    def _new_day(self):
        today, rng = self.today(), self.rng
        self.almanac_log.append(dict(t=self.minute - 1, **self.weather))
        del self.almanac_log[:-14]
        self.weather = self.tomorrow
        self.tomorrow = almanac.next_weather(rng, today + timedelta(days=1), self.weather)
        for p in self.living():
            p.mood *= 0.8
            for other in p.relations:
                p.relations[other] *= 0.997
            self._birthday(p, today)
        self._feelings_cool()
        self._life_and_death(today)
        stranger.new_day(self)
        christmas.new_day(self)
        theatre.new_day(self)
        allotments.new_day(self)
        annual.new_day(self)
        cats.new_day(self)
        council.new_day(self)
        self._fill_jobs(today)
        self._plan_day()
        case = mystery.open_case(self)
        if case and self.minute - case["found"] > 7 * DAY:
            mystery.give_up(self, words.GUILT[self.minute // DAY // 7 % len(words.GUILT)])
        last = self.cases[-1]["found"] if self.cases else 6 * DAY
        if not case and not self.heist and self.minute - last > 3 * DAY and rng.random() < 0.4:
            mystery.plan(self)

    def _plan_day(self):
        today, rng = self.today(), self.rng
        walling.new_day(self)
        if (today.month, today.day) == theatre.SHOW_DAY and not theatre.cast(self):
            theatre.new_day(self)            # only for a village founded on the very day
        self.events = almanac.events_on(today) + theatre.rehearsals(self)
        for wedding in self.weddings[:]:
            if wedding["date"] <= today.isoformat():
                party = breakfast.begin(self, wedding["pair"], wedding["date"])
                self.weddings.remove(wedding)
                a, b = (self.people[i] for i in wedding["pair"])
                if a.alive and b.alive:
                    self._marry(a, b)
                    self.events = [e for e in self.events if e["place"] != "church" and e["key"] != "sport"]
                    self.events.append(dict(key="wedding", name=f"{a.first} and {b.first}'s wedding", place="church",
                                            start=13 * 60, end=15 * 60, keen=0.9, grand=True, pair=[a.id, b.id]))
                    if party:
                        self.events.append(party)
        for event in self.events:
            if event["key"] == "sport":
                event["opponent"] = sport.next_opponent(self)
                event["name"] = f"the {self.league['sport']} against {event['opponent']}"
            if event["key"] == "breakfast":
                continue                     # by invitation only
            if event["key"] == "rehearsal":
                continue                     # the cast, the whole cast and nobody but the cast
            going = []
            for p in self.living():
                keen = event["keen"]
                if p.age(today) < 16 and (event["place"] == "pub" or event["start"] > 21 * 60):
                    keen = 0
                if "shy" in p.traits:
                    keen *= 0.7
                if event["key"] in ("choir", "service") and p.hobby == "bell-ringing":
                    keen += 0.4
                if event["key"] == "circle":
                    keen = 0.8 if p.hobby == "knitting" else keen * (not p.job) * 0.6
                if event["key"] == "dartsnight" and p.hobby == "darts":
                    keen += 0.5
                if p.job == "vicar" and event["place"] == "church":
                    keen = 1
                if event["key"] == "council":
                    keen = council.keenness(self, p) if self.is_adult(p) else 0
                if event["key"] == "panto" and p.id in theatre.cast(self):
                    keen = 1
                if p.id in event.get("pair", []):
                    keen = 1                 # it would be noticed
                if p.age(today) >= 4 and rng.random() < keen:
                    going.append(p.id)
            if event["key"] in ("supper", "harvest"):          # there is a card on the table with their name on it
                going += [i for i in supper.going(self) if i not in going]
            if event["key"] == "drawing":
                going = drawing.begin(self)
            if event["key"] == "bounds":
                going += [i for i in bounds.begin(self) if i not in going]
            if event["key"] == "jumble":
                going += [i for i in jumble.begin(self) if i not in going]
            if event["key"] == "sportsday":
                going += [i for i in sportsday.begin(self) if i not in going]
            if event["key"] == "bakeoff":
                going += [i for i in bakeoff.begin(self) if i not in going]
            if event["key"] == "seaside":
                going = seaside.begin(self, going)
            if event["key"] == "rafts":
                going += [i for i in raft.begin(self) if i not in going]
            if event["key"] == "concert":
                going += [i for i in concert.going(self) if i not in going]
            if event["key"] == "sport":
                going += [one for one in teamsheet.will_come(self) if one not in going and self.people[one].alive]
            event["going"] = going
        looking = beast.event(self)
        if looking:
            self.events.append(looking)
        for tea in self.invitations[:]:
            if tea["day"] <= self.minute // DAY:
                self.invitations.remove(tea)
                self.events.append(tea)
        self.incident_times = sorted(rng.randint(8 * 60, 21 * 60) for _ in range(rng.choice([1, 1, 2, 2, 3])))

    def _birthday(self, p, today):
        if p.born[5:] == f"{today:%m-%d}" and p.born != today.isoformat():
            age = p.age(today)
            p.mood += 15
            note = " A telegram from the King is expected." if age == 100 else ""
            line = words.BIRTHDAYS[(age + p.she) % len(words.BIRTHDAYS)] if age > 12 else words.BIRTHDAYS[0]
            self.tell(line.format(name=p.name, age=age) + note, "birthday", 5 if age % 10 == 0 else 2, [p])
            birthdays.on_the_day(self, p)
            if age == 66 and p.job:
                title = JOBS[p.job][0]
                p.job = ""
                self.tell(f"{p.name} has retired as {title}. There was a clock.", "village", 6, [p])

    def _marry(self, a, b):
        a.partner, b.partner = b.id, a.id
        self.bonds.pop("|".join(sorted((a.id, b.id))), None)
        crowd = {p.id: len([q for q in self.living() if q.home == p.home]) for p in (a, b)}
        mover, stayer = (a, b) if crowd[a.id] < crowd[b.id] else (b, a)
        old_last = mover.last
        mover.home = stayer.home
        if self.rng.random() < 0.6:
            mover.last = stayer.last
        for one, other in ((a, b), (b, a)):
            one.relations[other.id] = 95
        extra = f" {mover.first} was formerly {mover.first} {old_last}." if mover.last != old_last else ""
        self.tell(f"{a.name} and {b.name} are to be married today at {self.names['church']}, and will live at "
                  f"{self.place_name(stayer.home)}.{extra}", "romance", 10, [a, b])

    def _life_and_death(self, today):
        rng = self.rng
        for p in self.living():
            age = p.age(today)
            if age > 76 and not p.you and not neighbour.left_alone(self, p) and rng.random() < (age - 75) * 0.02 / 365:
                self._farewell(p, age)
        for p in self.living():
            if p.she and p.partner and 22 <= p.age(today) <= 41:
                partner = self.people[p.partner]
                housemates = [q for q in self.living() if q.home == p.home]
                babies = [q for q in housemates if q.age(today) < 2]
                if partner.alive and not partner.she and len(housemates) < 6 and not babies and not (neighbour.left_alone(self, p) or neighbour.left_alone(self, partner)) \
                        and rng.random() < 0.16 / 365:
                    self._baby(p, partner, today)
        empty = self.empty_homes()
        if empty and rng.random() < 0.07:
            away = [p for p in self.people.values() if p.moved and p.parents and self.minute - p.left > 1300 * DAY
                    and p.age(today) < 45]
            if away and rng.random() < 0.6:
                # Those with a mother or father still here are the likeliest to come back.
                fond = [3 if any(self.people[i].alive for i in p.parents) else 1 for p in away]
                self._homecoming(rng.choices(away, fond)[0], empty[0], today)
            else:
                self._newcomers(empty[0], today)
        elif not empty and rng.random() < 1 / 420:
            self._household_leaves(today)
        self._post_arrives()
        for p in self.living():
            grown_up_at_home = p.age(today) in range(18, 27) and p.parents and not p.partner and \
                any(self.people[i].alive and self.people[i].home == p.home for i in p.parents)
            # Most go in September.
            if grown_up_at_home and self._free_to_go(p) and not neighbour.left_alone(self, p) and rng.random() < (0.02 if today.month == 9 else 0.0006):
                where = rng.choice(words.LEAVING)
                self._departs(p, where)
                self.tell(f"{p.name} has gone {where}. {rng.choice(words.FAREWELLS)}", "departure", 8, [p] + [self.people[i] for i in p.parents if self.people[i].alive])

    def _post_arrives(self):
        """Those who have left send a postcard now and then, for the first few years."""
        away = [p for p in self.people.values() if p.moved and not p.guest and 20 * DAY < self.minute - p.left < 1500 * DAY]
        if not away or self.rng.random() > min(0.05, 0.012 * len(away)):
            return
        p = self.rng.choice(away)
        # Written to whoever thinks most of them.
        friend = max((q for q in self.living() if self.is_adult(q) and not q.guest), key=lambda q: q.relations.get(p.id, 0), default=None)
        if friend:
            message = self.rng.choice(words.WISH_YOU_WERE_HERE).format(friend=friend.first)
            friend.mood += 5
            self.tell(f"A postcard has come from {p.name}, who went {p.moved}. \u201c{message}\u201d It has been read by "
                      f"{friend.first}, and before that by the postie.", "postcard", 5, [friend])

    def _free_to_go(self, p):
        """Nobody may leave in the middle of a mystery they are guilty of, or just before their own wedding."""
        case = mystery.open_case(self)
        guilty = (self.heist and self.heist["culprit"] == p.id) or (case and case["culprit"] == p.id)
        return not guilty and not p.guest and not p.you and not any(p.id in w["pair"] for w in self.weddings)

    def _departs(self, p, where):
        p.alive, p.moved, p.left, p.job = False, where, self.minute, ""
        self.bonds = {k: v for k, v in self.bonds.items() if p.id not in k.split("|")}
        for q in self.living():
            if q.relations.get(p.id, 0) > 40:
                q.mood -= 6

    def _household_leaves(self, today):
        """Now and then a whole cottage packs up, and somebody new gets the damp."""
        homes = {}
        for p in self.living():
            homes.setdefault(p.home, []).append(p)
        waiting = {self.people[i].home for i in visiting.away(self)}
        choices = [people for home, people in homes.items() if home not in waiting and all(self._free_to_go(p) and p.job != "vicar" and not neighbour.left_alone(self, p) for p in people)]
        if not choices:
            return
        # Anybody who has been here long enough to have a favourite bench is much less likely to go.
        people = self.rng.choices(choices, [.25 if any(p.age(today) >= 60 for p in people) else 1 for people in choices])[0]
        adults = [p for p in people if self.is_adult(p)]
        oldest = max(p.age(today) for p in people)
        where = self.rng.choice([w for w in words.MOVING_AWAY if "grandchildren" not in w or oldest >= 50])
        for p in people:
            self._departs(p, where)
        names = " and ".join(p.name for p in adults[:2]) + (" and family" if len(people) > 2 else "")
        self.tell(f"{names} moved away from {self.place_name(people[0].home)}, {where}. "
                  f"{self.rng.choice(words.LEFT_BEHIND)}", "departure", 8, people)

    def _homecoming(self, p, home, today):
        """Somebody who grew up here comes back, and not always alone."""
        years = round((self.minute - p.left) / (365 * DAY))
        door = self.map.places[home]["door"]
        p.alive, p.moved, p.home = True, "", home
        p.x, p.y, p.place, p.spot, p.until = door[0], door[1], home, list(door), self.minute
        for q in self.living():
            if q is not p:
                q.relations.setdefault(p.id, self.rng.gauss(4, 8))
                p.relations.setdefault(q.id, self.rng.gauss(4, 8))
        self._maker().set_hours(p, p.age(today))
        brought = self._brought_home(p, home, today)
        with_whom = ("" if not brought else f" {brought[0].first} has come too, and is being shown the duck pond." if len(brought) == 1
                     else f" {brought[0].first} has come too, and so has {brought[1].first}, who is {words.NUMBERS[brought[1].age(today)] if brought[1].age(today) else 'very new'}."
                     + (" There are grandparents to be told." if any(self.people[i].alive for i in p.parents) else ""))
        self.tell(f"{p.name} is home after {years} years away, and has taken {self.place_name(home)}. "
                  f"{p.their.capitalize()} accent is being discussed.{with_whom}", "arrival", 9, [p, *brought])

    def _brought_home(self, p, home, today):
        """Whoever has come back with them: nobody, or somebody they met, or somebody they met and a small child."""
        age = p.age(today)
        if p.partner or age < 22 or self.rng.random() < 0.35:
            return []
        maker = self._maker()
        she = p.fancies == "she" if p.fancies in ("she", "he") else not p.she
        other = maker.person(today, max(21, age + self.rng.randint(-3, 3)), p.last, home, she)
        other.partner, p.partner = p.id, other.id
        if other.fancies != "either":
            other.fancies = p.they
        brought = [other]
        youngest = min(age, other.age(today))
        if youngest >= 23 and self.rng.random() < 0.6:
            child = maker.person(today, self.rng.randint(0, min(4, youngest - 22)), p.last, home)
            child.parents = [p.id, other.id]
            brought.append(child)
        self.counters["person"] = maker.next_id
        for one in (p, *brought):
            for two in (p, *brought):
                if one is not two:
                    one.relations[two.id] = self.rng.randint(70, 95)
        self._settle(brought)
        return brought

    def _feelings_cool(self):
        """Feuds are tiring to keep up, and friendships need a little looking after."""
        for key, bond in list(self.bonds.items()):
            a, b = (self.people[i] for i in key.split("|"))
            if not (a.alive and b.alive):
                continue                     # one of them is away on a visit
            warmth = (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2
            days = (self.minute - bond["since"]) / DAY
            if bond["kind"] == "feud" and days > 45 and self.rng.random() < 1 / 160:
                del self.bonds[key]
                for one, other in ((a, b), (b, a)):
                    one.relations[other.id] = max(one.relations.get(other.id, 0), -10)
                self.tell(random.Random(f"truce {self.seed} {self.minute} {key}").choice(words.TRUCES).format(a=a.name, b=b.name), "friendship", 5, [a, b])
            elif bond["kind"] == "friends" and warmth < 40:
                del self.bonds[key]          # drifted apart, as people do, without any announcement

    def _farewell(self, p, age):
        resting.remember(self, p)
        p.alive, p.left = False, self.minute
        for q in self.living():
            fond = q.relations.get(p.id, 0)
            q.mood -= max(0, fond / 5)
        if p.partner:
            self.people[p.partner].partner = ""
            p_partner = self.people[p.partner]
            p_partner.mood -= 30
        self.bonds = {k: v for k, v in self.bonds.items() if p.id not in k.split("|")}
        # Let the details go, so that the save file does not grow for ever.
        p.log, p.memories, p.relations, p.job = [], [], {}, ""
        for q in self.people.values():
            q.relations.pop(p.id, None)
        known = {"vegetables": "leeks", "fishing": "patience", "darts": "double top", "knitting": "scarves",
                 "baking": "sponge", "cribbage": "sharp cribbage", "poetry": "one good poem"}.get(p.hobby, "good company")
        self.tell(f"{p.name} has died peacefully in {p.their} sleep, aged {age}. {p.first} will be remembered for "
                  f"{known}.", "farewell", 10, [p])

    def _maker(self):
        return PeopleMaker(self.rng, [p.first for p in self.people.values()], self.counters["person"])

    def _settle(self, newcomers):
        """Introduce new arrivals to everybody else."""
        for p in newcomers:
            self.people[p.id] = p
            door = self.map.places[p.home]["door"]
            p.x, p.y, p.place, p.spot, p.until = door[0], door[1], p.home, list(door), self.minute
        for p in newcomers:
            for q in self.living():
                if q is not p and q.id not in p.relations:
                    p.relations[q.id] = self.rng.gauss(4, 8)
                    q.relations[p.id] = self.rng.gauss(4, 8)

    def _baby(self, mother, father, today):
        maker = self._maker()
        baby = maker.person(today, 0, mother.last, mother.home)
        baby.born = today.isoformat()
        baby.parents = [mother.id, father.id]
        self.counters["person"] = maker.next_id
        for q in self.living():
            if q.home == mother.home:
                baby.relations[q.id] = q.relations[baby.id] = 90
        self._settle([baby])
        self.tell(f"{mother.name} and {father.name} have a baby {'girl' if baby.she else 'boy'}, {baby.first}. "
                  f"All are well, if a little tired.", "birth", 10, [mother, father, baby])

    def _newcomers(self, home, today):
        maker = self._maker()
        taken = {p.last for p in self.living()}
        last = self.rng.choice([s for s in words.SURNAMES if s not in taken] or words.SURNAMES)
        people = maker.household(today, home, last, self._sort_wanted(today))
        self.counters["person"] = maker.next_id
        self._settle(people)
        names = " and ".join(p.first for p in people if p.age(today) >= 18)
        self.tell(f"{names} {last} moved into {self.place_name(home)}. {self.rng.choice(words.MOVED_IN)}",
                  "arrival", 7, people)

    def _sort_wanted(self, today):
        """What sort of people take an empty cottage. A village that is short of the old, or of the young, tends to get some."""
        ages = [p.age(today) for p in self.living() if not (p.guest or p.visiting)]
        old, young = sum(age >= 65 for age in ages), sum(age < 16 for age in ages)
        return self.rng.choices(["family", "couple", "single", "elders", "elder"],
                                [2 if young > 12 else 4 if young > 6 else 9, 3, 3, *((3, 3) if old < 4 else (1, 1) if old < 7 else (0, 0))])[0]

    def _fill_jobs(self, today):
        away = visiting.away(self)
        held = {p.job for p in self.people.values() if p.job and (p.alive or p.id in away)}
        for job in JOBS:
            if job in held or (job not in ESSENTIAL and self.rng.random() > 0.02):
                continue
            free = [p for p in self.living() if not p.job and not p.guest and not p.you and 19 <= p.age(today) < 66]
            if not free and job in ESSENTIAL:
                # Somebody with a less pressing job steps up.
                free = [p for p in self.living() if p.job and p.job not in ESSENTIAL and p.age(today) < 66]
            if free:
                p = self.rng.choice(free)
                p.job = job
                self._maker().set_hours(p, p.age(today))
                self.tell(f"{p.name} has started work as the village's new {JOBS[job][0]}.", "village", 5, [p])

    # -- saving and loading -----------------------------------------------------------
    KEEP = ["seed", "minute", "names", "cats", "weather", "tomorrow", "chronicle", "stories", "cases", "heist",
            "solved", "bonds", "weddings", "papers", "events", "incident_times", "almanac_log", "scores", "counters",
            "annals", "invitations", "last_meddle", "league",
            "wild", "nature", "seen", "notebook", "visits", "presents", "haunting", "at_rest", "you", "quiz", "trips", "show", "plots", "year", "annuals", "council", "angling", "dinner", "post", "snowman", "thawed", "rink", "fete", "eggs", "pancakes", "diaries", "jigsaw", "museum", "bells", "football", "orchard", "counter", "marsh", "hopes", "album", "guy", "maypole", "crossword", "dominoes", "wireless", "stars", "supper", "horoscope", "band", "callers", "concert", "drawing", "gallery", "crib", "breakfast", "bestkept", "powercut", "pig", "baking", "treasure", "flood", "races", "stall", "edge", "straw", "asking", "walling", "desk", "sheep", "darts", "beast", "raft", "tune", "seaside", "favours", "kite", "roof", "fog", "needles", "trains", "sticks", "washing", "rainbow", "ride", "broom", "chorus", "lambs", "valentines", "dreams", "mole", "tin", "hapenny", "marking", "exchange", "company", "bees", "resolve", "signs", "snails", "spying", "guessing", "garden", "conkers", "milk", "morris", "footing", "window", "flags", "skittles", "passage", "batting", "pulpit", "dresser", "patience", "training", "sign", "golf", "pots", "swaps", "maze", "robot", "paperround", "conjuror", "foxgeese", "adventure", "basic", "papered", "gnomes", "hellos", "been", "seek", "balloon", "snaps", "bicycle", "fences", "snowballs", "digs", "parking", "bowls", "quilts", "handbells", "problems", "sampler", "canal", "barndance", "poster", "roast", "ancestors", "library", "marbles", "benches", "birdtable", "owls", "schoolphoto", "clocks", "miniature", "flicks", "hidden", "folded", "planes", "bingo", "ghostwalk", "kaleidoscope", "auction", "tangram", "ferry", "nicknames", "lardycake", "lostproperty", "gobetween", "snowglobe", "sty", "surprise", "draughts", "limericks", "topiary", "thoughts", "brought", "beetle", "introductions", "teamsheet", "birthdays", "pinball", "resting", "napkins", "shoes", "crossed", "stroll", "stories_told", "parcels", "haircuts", "waitingroom", "babysitting", "tug", "footprints", "hopscotch", "charades", "winking", "captions", "passiton", "dollshouse", "imagined", "wrongcoats", "doorframe", "onetorch", "chairs", "tooth", "threelegged", "lunchbox", "givingback", "parcel", "tealeaves", "jokes", "sillydays", "sweets", "sleepover", "busqueue", "oddone", "goodbye", "welly"]
    # Things added since the first villages were saved, and what to assume for those.
    NEWER = dict(annals=list, invitations=list, last_meddle=lambda: -1,
                 league=lambda: None, wild=list, nature=list, seen=dict, notebook=dict, visits=list, presents=lambda: None,
                 haunting=lambda: None, at_rest=dict, you=lambda: None, quiz=lambda: None,
                 trips=lambda: dict(sent=[], hosted=[], twins=[]), show=lambda: None, plots=lambda: None, year=lambda: None, annuals=list, council=lambda: None, angling=lambda: None, dinner=lambda: None, post=lambda: None, snowman=lambda: None, rink=lambda: None, fete=lambda: None, eggs=lambda: None, pancakes=lambda: None, diaries=dict, jigsaw=lambda: None, museum=lambda: None, bells=lambda: None, football=lambda: None, orchard=lambda: None, counter=lambda: None, marsh=lambda: None, hopes=lambda: None, album=lambda: None, guy=lambda: None, maypole=lambda: None, crossword=lambda: None, dominoes=lambda: None, stars=lambda: None, supper=lambda: None, horoscope=lambda: None, band=lambda: None, callers=lambda: None, concert=lambda: None, drawing=lambda: None, gallery=list, crib=lambda: None, breakfast=lambda: None, bestkept=lambda: None, powercut=lambda: None, pig=lambda: None, baking=lambda: None, treasure=lambda: None, flood=lambda: None, races=lambda: None, stall=lambda: None, edge=lambda: None, straw=lambda: None, asking=lambda: None, walling=lambda: None, desk=lambda: None, sheep=lambda: None, darts=lambda: None, beast=lambda: None, raft=lambda: None, tune=lambda: None, seaside=lambda: None, favours=lambda: None, kite=lambda: None, roof=lambda: None, fog=lambda: None, needles=lambda: None, trains=lambda: None, sticks=lambda: None, washing=lambda: None, rainbow=lambda: None, ride=lambda: None, broom=lambda: None, chorus=lambda: None, lambs=lambda: None, valentines=lambda: None, dreams=lambda: None, mole=lambda: None, tin=lambda: None, hapenny=lambda: None, marking=lambda: None, exchange=lambda: None, company=lambda: None, bees=lambda: None, resolve=lambda: None, signs=lambda: None, snails=lambda: None, spying=lambda: None, guessing=lambda: None, garden=lambda: None, conkers=lambda: None, milk=lambda: None, morris=lambda: None, footing=lambda: None, window=lambda: None, flags=lambda: None, skittles=lambda: None, passage=lambda: None, batting=lambda: None, pulpit=lambda: None, dresser=lambda: None, patience=lambda: None, training=lambda: None, sign=lambda: None, golf=lambda: None, pots=lambda: None, swaps=lambda: None, maze=lambda: None, robot=lambda: None, paperround=lambda: None, conjuror=lambda: None, foxgeese=lambda: None, adventure=lambda: None, basic=lambda: None, papered=lambda: None, gnomes=lambda: None, hellos=lambda: None, been=lambda: None, seek=lambda: None, balloon=lambda: None, snaps=lambda: None, bicycle=lambda: None, fences=lambda: None, snowballs=lambda: None, digs=lambda: None, parking=lambda: None, bowls=lambda: None, quilts=lambda: None, handbells=lambda: None, problems=lambda: None, sampler=lambda: None, canal=lambda: None, barndance=lambda: None, poster=lambda: None, roast=lambda: None, ancestors=lambda: None, library=lambda: None, marbles=lambda: None, benches=lambda: None, birdtable=lambda: None, owls=lambda: None, schoolphoto=lambda: None, clocks=lambda: None, miniature=lambda: None, flicks=lambda: None, hidden=lambda: None, folded=lambda: None, planes=lambda: None, bingo=lambda: None, ghostwalk=lambda: None, kaleidoscope=lambda: None, auction=lambda: None, tangram=lambda: None, ferry=lambda: None, nicknames=lambda: None, lardycake=lambda: None, lostproperty=lambda: None, gobetween=lambda: None, snowglobe=lambda: None, sty=lambda: None, surprise=lambda: None, draughts=lambda: None, limericks=lambda: None, topiary=lambda: None, thoughts=lambda: None, brought=lambda: None, beetle=lambda: None, introductions=lambda: None, teamsheet=lambda: None, birthdays=lambda: None, pinball=lambda: None, resting=lambda: None, napkins=lambda: None, shoes=lambda: None, crossed=lambda: None, stroll=lambda: None, stories_told=lambda: None, parcels=lambda: None, haircuts=lambda: None, waitingroom=lambda: None, babysitting=lambda: None, tug=lambda: None, footprints=lambda: None, hopscotch=lambda: None, charades=lambda: None, winking=lambda: None, captions=lambda: None, passiton=lambda: None, dollshouse=lambda: None, imagined=lambda: None, wrongcoats=lambda: None, doorframe=lambda: None, onetorch=lambda: None, chairs=lambda: None, tooth=lambda: None, threelegged=lambda: None, lunchbox=lambda: None, givingback=lambda: None, parcel=lambda: None, tealeaves=lambda: None, jokes=lambda: None, sillydays=lambda: None, sweets=lambda: None, sleepover=lambda: None, busqueue=lambda: None, oddone=lambda: None, goodbye=lambda: None, welly=lambda: None, wireless=lambda: None, thawed=list)

    def to_dict(self):
        data = {name: getattr(self, name) for name in self.KEEP}
        data.update(version=SAVE_VERSION, start=self.start.isoformat(), rng=self.rng.getstate(),
                    people=[p.to_dict() for p in self.people.values()])
        return data

    @classmethod
    def from_dict(cls, data):
        if data.get("version") != SAVE_VERSION:
            raise ValueError("This village was saved by a different version of the program.")
        village = cls.__new__(cls)
        for name in cls.KEEP:
            setattr(village, name, data[name] if name in data or name not in cls.NEWER else cls.NEWER[name]())
        # If you have taken a mishap out of my_village.py, the stories about it go too.
        known = {i["key"] for i in words.INCIDENTS}
        village.stories = [s for s in village.stories if s["versions"][0]["key"] in known]
        village.chats, village.whys, village.overheard, village.saying, village.line = [], {}, [], [], None
        village.start = date.fromisoformat(data["start"])
        kind, numbers, gauss = data["rng"]
        village.rng = random.Random()
        village.rng.setstate((kind, tuple(numbers), gauss))
        village.map = VillageMap(random.Random(village.seed), village.names)
        village.people = {p["id"]: Person.from_dict(p) for p in data["people"]}
        allotments.current(village)
        village.year = village.year or annual.blank(village)
        return village

    def dumps(self):
        return json.dumps(self.to_dict())
