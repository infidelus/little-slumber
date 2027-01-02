"""
The scrapbook: everything that you have to show for being here, stuck in with glue.

Nothing is kept in this file. Every game, puzzle and good deed remembers how you got on with it,
and all this does is to go round and ask each of them. That means that the scrapbook is right
from the first time that it is opened, even in a village that is years old.
"""
from . import settling, doorframe, wrongcoats, onetorch, chairs, tooth, threelegged, lunchbox, givingback, parcel, tealeaves, jokes, sillydays, sweets, sleepover, busqueue, oddone, goodbye, welly, imaginary, dollshouse, passiton, captions, winking, charades, hopscotch, footprints, tugofwar, babysitting, waitingroom, haircut, nextdoor, bedtime, catwatch, strolling, crossed, shoes, napkins, pinball, birthdays, teamsheet, introduce, thoughts, topiary, limericks, draughts, surprise, snowglobe, gobetween, lostproperty, lardycake, nicknames, ferry, tangram, auction, kaleidoscope, ghostwalk, bingo, aeroplane, foldedpaper, wordsearch, flickbook, modelvillage, clocks, hideseek, schoolphoto, owls, birdtable, benches, marbles, library, ancestors, roast, poster, barndance, locks, sampler, problems, handbells, quilt, balloon, bowls, batting, pulpit, dresser, patience, training, villagesign, golf, pottery, swaps, maze, robot, paperround, conjuror, fences, foxgeese, carpark, detector, snowballs, adventure, basic, papercraft, onfoot, camera, bicycle, passage, skittles, flags, window, firstfoot, milk, morris, conkers, counter, dreams, favours, forecast, garden, guessing, kite, lambs, leaks, mole, resolutions, snails, spy, tin, valentines, words


def _many(n, one, more=""):
    return f"{words.NUMBERS[n] if n < len(words.NUMBERS) else n} {one if n == 1 else more or one + 's'}"


def _wins(book):
    """How many people have been beaten on this slate, and how many games it took."""
    slate = (book or {}).get("slate", {})
    return sum(won for won, _ in slate.values()), sum(won > 0 for won, _ in slate.values())


def _rosettes(v):
    got = {k: n for k, n in ((v.sheep or {}).get("rosettes") or {}).items() if n > 0}
    return got and "Won " + " and ".join(_many(got[c], f"{c} rosette") for c in ("red", "blue", "yellow") if c in got) + " with the sheepdog", got.get("red", 0) > 0


def _bells(v):
    best = (v.bells or {}).get("best") or {}
    return best and f"Rang the church bells, to within {min(best.values()) / 1000:.2f} of a second", bool(best) and min(best.values()) <= words.BELL_LEVELS[0]


def _placed(past, key, what):
    """The best that was managed in something that comes round once a year."""
    best = min((p[key] for p in past if p.get(key)), default=0)
    return best and f"{('First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth')[best - 1] if best <= 8 else 'Nearly last'} {what}", best == 1


def _said(n, text, star):
    return n and text, bool(n) and star


def _settled(v):
    """What there is to say about living here."""
    if not v.you:
        return "", False
    n = len(settling.ticked(v))
    return ("Settled in" if "settled" in v.you else "Moved in") + f", and did {words.NUMBERS[n] if n else 'none'} of the ten things on the list", n == len(settling.THINGS)


def entries(v):
    """Every page of it, as (which page of the game it belongs to, what it says, whether it has earned a gold star, how to earn one, and a hint for while it is blank)."""
    knit, trains, roof, fogged, kites, dart, desk, wall, ask, marsh = (getattr(v, name) or {} for name in ("needles", "trains", "roof", "fog", "kite", "darts", "desk", "walling", "asking", "marsh"))
    crib, dominoes = _wins(v.crib), _wins(v.dominoes)
    figures, fish = len((v.stars or {}).get("found", [])), sum(k in words.FISH for k in (v.angling or {}).get("book", {}))
    guessed = sum(g.get("status") == "known" and bool(g.get("guess")) and g["guess"] == g.get("secret") for g in v.visits)
    jumpers, tunes, served = knit.get("number", 0), len(roof.get("heard", [])), (v.counter or {}).get("best", 0)
    gifts, dug, right = len((v.favours or {}).get("shelf", [])), (v.treasure or {}).get("past", []), (v.quiz or {}).get("best", 0)
    spotted, settled, drawn = len(v.notebook), len(v.at_rest), len(v.gallery)
    return [
        ("case", *_said(v.solved, f"Solved {_many(v.solved, 'mystery', 'mysteries')}", v.solved >= 3), "for solving three", "Something will go missing."),
        ("stranger", *_said(guessed, f"Knew who {_many(guessed, 'stranger')} at the pub really {'was' if guessed == 1 else 'were'}", guessed >= 3), "for being right about three", "Who is that at the pub?"),
        ("you", *_settled(v), "for everything on the list on the doormat", "There is a cottage with nobody in it"),
        ("onfoot", *_said(onfoot.tally(v)[0], f"Met {_many(onfoot.tally(v)[0], 'missing gnome')} while out for a walk", onfoot.tally(v)[1]), "for finding all nine missing gnomes", "A small red hat, which nobody has asked for back"),
        ("bicycle", *_said(bicycle.tally(v)[0], f"Beat {_many(bicycle.tally(v)[0], 'person', 'people')} twice round the village on a bicycle", bicycle.tally(v)[1]), "for beating three people twice round the village", "A bicycle clip. The other one is still on somebody’s trousers"),
        ("camera", *_said(camera.tally(v)[0], f"Stuck {_many(camera.tally(v)[0], 'photograph')} in the camera club’s album", camera.tally(v)[1]), "for photographing twelve things out of twenty-four", "A lens cap. It was on at the time"),
        ("papercraft", *_said(papercraft.tally(v)[0], f"Made {_many(papercraft.tally(v)[0], 'building')} out of paper", papercraft.tally(v)[1]), "for making three buildings out of paper", "A very small cottage, slightly glued to a thumb"),
        ("basic", *_said(basic.tally(v)[0], f"Mended {_many(basic.tally(v)[0], 'program')} on the old computer", basic.tally(v)[1]), "for mending all five of the magazine’s programs", "A page from a magazine, with a line crossed out"),
        ("adventure", *_said(adventure.tally(v)[0], f"Caught the bus {_many(adventure.tally(v)[0], 'time')}, on the old computer", adventure.tally(v)[1]), "for finishing The Last Bus with every point", "A cassette, with a label in very careful writing"),
        ("carpark", *_said(carpark.tally(v)[0], f"Got {_many(carpark.tally(v)[0], 'person', 'people')} out of the car park", carpark.tally(v)[1]), "for getting twelve of them out, with one from each field", "A ticket for a car park that was free"),
        ("detector", *_said(detector.tally(v)[0], f"Dug up {_many(detector.tally(v)[0], 'thing')} worth having", detector.tally(v)[1]), "for all twelve of the things that are worth digging up", "Some mud. There’s something in it, but it’s only a stone"),
        ("snowballs", *_said(snowballs.tally(v)[0], f"Got {_many(snowballs.tally(v)[0], 'person', 'people')} with a snowball", snowballs.tally(v)[1]), "for ten different people, one snowball at a time", "It was a snowball. It’s a damp patch now"),
        ("fences", *_said(fences.tally(v)[0], f"Beat {_many(fences.tally(v)[0], 'person', 'people')} at fences", fences.tally(v)[1]), "for beating three different people at fences", "A bent nail"),
        ("foxgeese", *_said(foxgeese.tally(v)[0], f"Won {_many(foxgeese.tally(v)[0], 'game')} of fox and geese", foxgeese.tally(v)[1]), "for winning as the fox, and for winning as the geese", "A feather, and some orange fluff"),
        ("conjuror", *_said(conjuror.tally(v)[0], f"Did {_many(conjuror.tally(v)[0], 'conjuring trick')}, and nobody saw how", conjuror.tally(v)[1]), "for being able to do all five of the tricks", "The queen of hearts, who was in on it"),
        ("paperround", *_said(paperround.tally(v)[0], f"Did the paper round on {_many(paperround.tally(v)[0], 'day')}", paperround.tally(v)[1]), "for five rounds without going a yard further than you had to", "A bicycle clip"),
        ("robot", *_said(robot.tally(v)[0], f"Taught the drawing robot {_many(robot.tally(v)[0], 'picture')}", robot.tally(v)[1]), "for teaching the drawing robot all twelve pictures", "Paper, with a wheel mark on it"),
        ("maze", *_said(maze.tally(v)[0], f"Got to the middle of the hedge maze {_many(maze.tally(v)[0], 'time')}", maze.tally(v)[1]), "for finding the middle, and everything that was lost in there", "Hedge, from a sleeve"),
        ("swaps", *_said(swaps.tally(v)[0], f"Swapped {_many(swaps.tally(v)[0], 'button')} for something much bigger", swaps.tally(v)[1]), "for getting there in the fewest swaps, without anybody saying no", "A button, which was where it started"),
        ("pottery", *_said(pottery.tally(v)[0], f"Made {_many(pottery.tally(v)[0], 'pot')}", pottery.tally(v)[1]), "for making one of everything that a pot can be", "Clay, which will come out in the wash"),
        ("thoughts", *_said(thoughts.tally(v)[0], f"Knew what six people were thinking, straight off, {_many(thoughts.tally(v)[0], 'time')}", thoughts.tally(v)[1]), "for knowing what all six are thinking, straight off, three times", "A penny, which you were given back"),
        ("topiary", *_said(topiary.tally(v)[0], f"Cut a hedge into {_many(topiary.tally(v)[0], 'different thing')}, and people could tell what", topiary.tally(v)[1]), "for six things that people could recognise", "A leaf, and there are plenty more"),
        ("limericks", *_said(limericks.tally(v)[0], f"Recited {_many(limericks.tally(v)[0], 'limerick')} in the pub", limericks.tally(v)[1]), "for delighting six different people", "A beer mat, with writing on the back"),
        ("draughts", *_said(draughts.tally(v)[0], f"Won {_many(draughts.tally(v)[0], 'game')} of draughts", draughts.tally(v)[1]), "for beating three different people", "A draught, that’s really a button"),
        ("surprise", *_said(surprise.tally(v)[0], f"Gave {_many(surprise.tally(v)[0], 'a surprise party', 'surprise parties')}, and nobody let it out", surprise.tally(v)[1]), "for five parties, in as few conversations as possible", "A paper hat, and half a balloon"),
        ("snowglobe", *_said(snowglobe.tally(v)[0], "Shook the snow globe, and was noticed", snowglobe.tally(v)[1]), "for shaking it with everything in it", "A snow globe. Don’t look too closely"),
        ("cats", *_said(catwatch.tally(v)[0], f"Has seen the cats doing {_many(catwatch.tally(v)[0], 'thing', 'different things')}", catwatch.tally(v)[1]), "for ten things that a cat does", "A box, with a cat in it"),
        ("welly", *_said(welly.tally(v)[0], f"Won the welly wanging {_many(welly.tally(v)[0], 'time', 'times')}", welly.tally(v)[1]), "for winning three times", "One welly, left foot, which they’ve said that you can keep"),
        ("goodbye", *_said(goodbye.tally(v)[0], f"Got away from {_many(goodbye.tally(v)[0], 'house', 'houses')} without hurting anybody’s feelings", goodbye.tally(v)[1]), "for five proper goodbyes", "A slice of cake, in a napkin, that you didn’t ask for"),
        ("oddone", *_said(oddone.tally(v)[0], f"Spotted the odd one out {_many(oddone.tally(v)[0], 'time', 'times')}", oddone.tally(v)[1]), "for six out of six in a day", "Three socks the same, and a glove"),
        ("busqueue", *_said(busqueue.tally(v)[0], f"Put {_many(busqueue.tally(v)[0], 'queue', 'queues')} back in order, first time", busqueue.tally(v)[1]), "for five queues, right first time", "A bus ticket, a little damp"),
        ("sleepover", *_said(sleepover.tally(v)[0], f"Got everybody to sleep on {_many(sleepover.tally(v)[0], 'night', 'nights')}, without much trouble", sleepover.tally(v)[1]), "for four quiet nights", "A torch, still on"),
        ("sweets", *_said(sweets.tally(v)[0], f"Helped {_many(sweets.tally(v)[0], 'child', 'children')} to spend every penny", sweets.tally(v)[1]), "for eight bags of sweets with no help", "A paper bag, with one aniseed ball stuck to it"),
        ("sillydays", *_said(sillydays.tally(v)[0], f"Ran {_many(sillydays.tally(v)[0], 'silly day', 'silly days')} that couldn’t have gone better", sillydays.tally(v)[1]), "for three days that couldn’t have gone better", "A moustache, slightly used"),
        ("jokes", *_said(jokes.tally(v)[0], f"Told a joke that got to {_many(jokes.tally(v)[0], 'person', 'people')}", jokes.tally(v)[1]), "for a joke that got to twenty people", "A button that came off while somebody was laughing"),
        ("tealeaves", *_said(tealeaves.tally(v)[0], f"Read {_many(tealeaves.tally(v)[0], 'cup', 'cups')} of tea leaves that came true", tealeaves.tally(v)[1]), "for five cups that came true", "A saucer that somebody left on the doorstep"),
        ("parcel", *_said(parcel.tally(v)[0], f"Did the music for pass the parcel at {_many(parcel.tally(v)[0], 'party', 'parties')}, and everybody got a go", parcel.tally(v)[1]), "for five parcels", "Some wrapping paper, folded up to use again"),
        ("givingback", *_said(givingback.tally(v)[0], f"Did {_many(givingback.tally(v)[0], 'round', 'rounds')} with the barrow, taking back what people had borrowed", givingback.tally(v)[1]), "for five rounds with the barrow", "A label from a ladder, with four names crossed out"),
        ("lunchbox", *_said(lunchbox.tally(v)[0], f"Packed {_many(lunchbox.tally(v)[0], 'lunch', 'lunches')} for a school trip, with nothing touching that shouldn’t have been", lunchbox.tally(v)[1]), "for five packed lunches", "A note that says “Thank you for the onion”"),
        ("threelegged", *_said(threelegged.tally(v)[0], f"Beat Upper Muttering in {_many(threelegged.tally(v)[0], 'three-legged relay', 'three-legged relays')}", threelegged.tally(v)[1]), "for beating them five times", "A red scarf, with a knot in it"),
        ("tooth", *_said(tooth.tally(v)[0], f"Fetched {_many(tooth.tally(v)[0], 'tooth', 'teeth')} from under a pillow, in the dark", tooth.tally(v)[1]), "for five teeth", "A milk tooth, in a matchbox"),
        ("chairs", *_said(chairs.tally(v)[0], f"Saw to it that {_many(chairs.tally(v)[0], 'person', 'people')} won at musical chairs", chairs.tally(v)[1]), "for five people who won on their birthday", "A slightly bent needle"),
        ("onetorch", *_said(onetorch.tally(v)[0], f"Got {_many(onetorch.tally(v)[0], 'lot', 'lots')} of people home in the dark", onetorch.tally(v)[1]), "for doing five as quickly as they could be done", "A torch that still works"),
        ("doorframe", *_said(doorframe.tally(v)[0], f"Measured {_many(doorframe.tally(v)[0], 'child', 'children')}", doorframe.tally(v)[1]), "for getting five right first time", "A very short pencil"),
        ("wrongcoats", *_said(wrongcoats.tally(v)[0], f"Sorted out {_many(wrongcoats.tally(v)[0], 'muddle of coats', 'muddles of coats')}", wrongcoats.tally(v)[1]), "for doing five in the fewest swaps", "A coat button. Nobody has said that it’s theirs"),
        ("imaginary", *_said(imaginary.tally(v)[0], f"Found a chair at {_many(imaginary.tally(v)[0], 'pretend tea party', 'pretend tea parties')}", imaginary.tally(v)[1]), "for five tea parties without sitting on anybody", "A very small cup. You were told not to spill any"),
        ("dollshouse", *_said(dollshouse.tally(v)[0], f"Recognised {_many(dollshouse.tally(v)[0], 'doll’s house', 'doll’s houses')}", dollshouse.tally(v)[1]), "for recognising five doll’s houses straight off", "A very small armchair. It’s got a very small biscuit down the side"),
        ("passiton", *_said(passiton.tally(v)[0], f"Worked out {_many(passiton.tally(v)[0], 'row')} of whisperers", passiton.tally(v)[1]), "for five rows of whisperers, in three goes each", "A tin can on a string. There’s nobody on the other end"),
        ("captions", *_said(captions.tally(v)[0], f"Won the caption competition {_many(captions.tally(v)[0], 'time')}", captions.tally(v)[1]), "for winning the caption competition three times", "A pencil, with THE GAZETTE on the side and no lead in it"),
        ("winking", *_said(winking.tally(v)[0], f"Caught somebody winking {_many(winking.tally(v)[0], 'time')}", winking.tally(v)[1]), "for catching five people winking", "A cup with no handle, from when somebody went off the back of a chair"),
        ("charades", *_said(charades.tally(v)[0], f"Was right at charades {_many(charades.tally(v)[0], 'time')}", charades.tally(v)[1]), "for getting eight right at charades", "A cushion, which has been through a lot"),
        ("hopscotch", *_said(hopscotch.tally(v)[0], f"Got home at hopscotch {_many(hopscotch.tally(v)[0], 'time')}", hopscotch.tally(v)[1]), "for getting home at hopscotch six times", "A very small piece of pink chalk"),
        ("footprints", *_said(footprints.tally(v)[0], f"Knew who’d been through the mud {_many(footprints.tally(v)[0], 'time')}", footprints.tally(v)[1]), "for getting six patches of mud right", "A plaster cast of a foot. It’s yours"),
        ("tug", *_said(tugofwar.tally(v)[0], f"Won {_many(tugofwar.tally(v)[0], 'tug of war', 'tugs of war')}", tugofwar.tally(v)[1]), "for winning five tugs of war", "A handkerchief, with half a boot print on it"),
        ("babysitting", *_said(babysitting.tally(v)[0], f"Got {_many(babysitting.tally(v)[0], 'baby', 'babies')} to sleep", babysitting.tally(v)[1]), "for getting five babies to sleep", "A small sock"),
        ("waitingroom", *_said(waitingroom.tally(v)[0], f"Sorted out {_many(waitingroom.tally(v)[0], 'waiting room')} without a tut", waitingroom.tally(v)[1]), "for five waiting rooms without a tut", "The list, once it had dried"),
        ("haircut", *_said(haircut.tally(v)[0], f"Cut {_many(haircut.tally(v)[0], 'head')} of hair, just like the picture", haircut.tally(v)[1]), "for five that are just like the picture", "A bit of somebody’s hair"),
        ("nextdoor", *_said(nextdoor.tally(v)[0], f"Knew what was in {_many(nextdoor.tally(v)[0], 'parcel')}, and never opened one", nextdoor.tally(v)[1]), "for knowing what’s in six parcels", "A bit of string, for a parcel"),
        ("bedtime", *_said(bedtime.tally(v)[0], f"Told a story, and got {_many(bedtime.tally(v)[0], 'person', 'people')} off to sleep", bedtime.tally(v)[1]), "for five people, all fast asleep", "A book, with nothing in it yet"),
        ("stroll", *_said(strolling.tally(v)[0], f"Went for a walk, and was shown where {_many(strolling.tally(v)[0], 'person', 'people')} would rather be", strolling.tally(v)[1]), "for being shown five people’s places", "A pair of muddy boots"),
        ("crossed", *_said(crossed.tally(v)[0], f"Listened to {_many(crossed.tally(v)[0], 'telephone call', 'telephone calls')}, and knew who it was", crossed.tally(v)[1]), "for five of them, without making a noise", "A telephone, off the hook"),
        ("shoes", *_said(shoes.tally(v)[0], f"Was {_many(shoes.tally(v)[0], 'other person', 'other people')}, and nobody noticed", shoes.tally(v)[1]), "for being five of them", "A pair of shoes that aren’t yours"),
        ("napkins", *_said(napkins.tally(v)[0], f"Folded {_many(napkins.tally(v)[0], 'different napkin')}", napkins.tally(v)[1]), "for knowing a dozen of them", "A napkin, which won’t lie flat now"),
        ("pinball", *_said(pinball.tally(v)[0], f"Got {pinball.tally(v)[0]:,} at pinball", pinball.tally(v)[1]), "for the top of the wall", "A ball bearing, and an apology"),
        ("birthdays", *_said(birthdays.tally(v)[0], f"Sent just the right card to {_many(birthdays.tally(v)[0], 'person', 'people')}", birthdays.tally(v)[1]), "for six people", "An envelope, addressed in felt pen"),
        ("teamsheet", *_said(teamsheet.tally(v)[0], f"Picked a side that won, {_many(teamsheet.tally(v)[0], 'time')}", teamsheet.tally(v)[1]), "for five wins", "A list of eleven names, and one of them’s a dog"),
        ("introduce", *_said(introduce.tally(v)[0], f"Made {_many(introduce.tally(v)[0], 'pair')} of friends", introduce.tally(v)[1]), "for four pairs of friends", "Two teacups, and one saucer"),
        ("gobetween", *_said(gobetween.tally(v)[0], f"Got {_many(gobetween.tally(v)[0], 'pair')} of people speaking again", gobetween.tally(v)[1]), "for mending four quarrels", "A message, with most of it crossed out"),
        ("lostproperty", *_said(lostproperty.tally(v)[0], f"Gave back {_many(lostproperty.tally(v)[0], 'lost thing')}", lostproperty.tally(v)[1]), "for getting eight right first time", "A luggage label, with a question mark on it"),
        ("lardycake", *_said(lardycake.tally(v)[0], f"Worked out {_many(lardycake.tally(v)[0], 'secret recipe')}", lardycake.tally(v)[1]), "for getting six of them in good time", "A recipe, with one word rubbed out"),
        ("nicknames", *_said(nicknames.tally(v)[0], f"Knew who somebody was by {_many(nicknames.tally(v)[0], 'nickname')}, first time", nicknames.tally(v)[1]), "for getting ten of them first time", "A label off a coat peg, with the wrong name on it"),
        ("ferry", *_said(ferry.tally(v)[0], f"Rowed {_many(ferry.tally(v)[0], 'boatload')} across the river", ferry.tally(v)[1]), "for doing eight in the fewest trips", "An oar, with a tooth mark in it"),
        ("tangram", *_said(tangram.tally(v)[0], f"Made {_many(tangram.tally(v)[0], 'picture')} out of a broken tile", tangram.tally(v)[1]), "for doing ten without any help", "Seven pieces of tile, in an envelope"),
        ("auction", *_said(auction.tally(v)[0], f"Went to {_many(auction.tally(v)[0], 'auction')}", auction.tally(v)[1]), f"for coming home £{auction.STAR} better off", "A ticket, off a lot"),
        ("kaleidoscope", *_said(kaleidoscope.tally(v)[0], "Made a kaleidoscope", kaleidoscope.tally(v)[1]), "for letting eight people have a look", "A cardboard tube, that rattles"),
        ("ghostwalk", *_said(ghostwalk.tally(v)[0], f"Led {_many(ghostwalk.tally(v)[0], 'ghost walk')} round the village", ghostwalk.tally(v)[1]), "for bringing them all back", "A lantern, still warm"),
        ("bingo", *_said(bingo.tally(v)[0], f"Played bingo {_many(bingo.tally(v)[0], 'time')} at the hall", bingo.tally(v)[1]), "for a full house", "A bingo ticket, and a lot of ink"),
        ("aeroplane", *_said(aeroplane.tally(v)[0], f"Threw {_many(aeroplane.tally(v)[0], 'paper aeroplane')} off the church tower", aeroplane.tally(v)[1]), "for coming down on ten different things", "A hymn sheet, with a bent nose"),
        ("foldedpaper", *_said(foldedpaper.tally(v)[0], f"Played Consequences {_many(foldedpaper.tally(v)[0], 'time')}", foldedpaper.tally(v)[1]), "for unfolding all four of them", "A bit of paper, folded eight times"),
        ("wordsearch", *_said(wordsearch.tally(v)[0], f"Finished {_many(wordsearch.tally(v)[0], 'word search', 'word searches')}", wordsearch.tally(v)[1]), "for finishing five of them, and reading what’s left", "The back page of a parish magazine"),
        ("flickbook", *_said(flickbook.tally(v)[0], f"Showed somebody a flick book {_many(flickbook.tally(v)[0], 'time')}", flickbook.tally(v)[1]), "for making one that really goes", "The corner of an exercise book"),
        ("modelvillage", *_said(modelvillage.tally(v)[0], f"Got to the bottom of the model village {_many(modelvillage.tally(v)[0], 'time')}", modelvillage.tally(v)[1]), "for getting all the way down", "A very small church"),
        ("clocks", *_said(clocks.tally(v)[0], f"Mended {_many(clocks.tally(v)[0], 'clock')}", clocks.tally(v)[1]), "for mending all ten of the clocks", "A pocket watch that’s nearly right"),
        ("hideseek", *_said(hideseek.tally(v)[0], f"Found everybody in {_many(hideseek.tally(v)[0], 'game')} of hide and seek", hideseek.tally(v)[1]), "for finding all five in twelve looks", "A leaf. It was in somebody’s hair"),
        ("schoolphoto", *_said(schoolphoto.tally(v)[0], f"Put the names to {_many(schoolphoto.tally(v)[0], 'old school photograph')}", schoolphoto.tally(v)[1]), "for four of them", "The key to the school cupboard"),
        ("owls", *_said(owls.tally(v)[0], f"Read {_many(owls.tally(v)[0], 'note')} that {'was' if owls.tally(v)[0] == 1 else 'were'} in code", owls.tally(v)[1]), "for all twelve of them", "A drawing of an owl. It winks"),
        ("birdtable", *_said(birdtable.tally(v)[0], f"Met {_many(birdtable.tally(v)[0], 'bird')} at the school’s bird table", birdtable.tally(v)[1]), "for every bird in the book", "A feather, and nobody can agree whose"),
        ("benches", *_said(len(v.benches or []), f"Put up {_many(len(v.benches or []), 'bench', 'benches')}, and {_many(benches.tally(v)[0], 'person has', 'people have')} sat down", benches.tally(v)[1]), "for a hundred sit-downs on your own benches", "A small brass plaque"),
        ("marbles", *_said(marbles.tally(v)[0], f"Got the marbles into the right jars {_many(marbles.tally(v)[0], 'time')}", marbles.tally(v)[1]), "for doing all fifteen of the marble runs", "Somebody’s best marble"),
        ("library", *_said(library.tally(v)[0], f"Read {_many(library.tally(v)[0], 'library book')}" + (f", and found somebody to love {words.NUMBERS[library.tally(v)[2]]} of them" if library.tally(v)[2] else ""), library.tally(v)[1]), "for reading every book on the van", "A library ticket"),
        ("ancestors", *_said(ancestors.tally(v)[0], f"Found {_many(ancestors.tally(v)[0], 'long-lost cousin')} for people here", ancestors.tally(v)[1]), "for answering all twelve letters", "A foreign stamp"),
        ("roast", *_said(roast.tally(v)[0], f"Cooked {_many(roast.tally(v)[0], 'Sunday dinner')} with all of it ready at one o’clock", roast.tally(v)[1]), "for all eight of them", "A wooden spoon"),
        ("poster", *_said(poster.tally(v)[0], f"Made {_many(poster.tally(v)[0], 'travel poster')}", poster.tally(v)[1]), "for putting one up at the bus stop", "A very small poster"),
        ("barndance", *_said(barndance.tally(v)[0], f"Called {_many(barndance.tally(v)[0], 'barn dance')} in as few calls as anybody could", barndance.tally(v)[1]), "for all ten of them", "The second page"),
        ("locks", *_said(locks.tally(v)[0], f"Worked {_many(locks.tally(v)[0], 'flight')} at the locks with as little water as anybody could", locks.tally(v)[1]), "for all ten of them", "A windlass"),
        ("sampler", *_said(sampler.tally(v)[0], f"Done {_many(sampler.tally(v)[0], 'picture')} in cross-stitch", sampler.tally(v)[1]), "for all sixteen of them", "A heart, on a small piece of cloth"),
        ("problems", *_said(problems.tally(v)[0], f"Told {_many(problems.tally(v)[0], 'person', 'people')} what to do", problems.tally(v)[1]), "for ten people who are better off", "A letter, with a biscuit in it"),
        ("handbells", *_said(handbells.tally(v)[0], f"Taught the handbell ringers {_many(handbells.tally(v)[0], 'tune')}", handbells.tally(v)[1]), "for all the tunes that aren’t just for Christmas", "A handbell, with a very clean handle"),
        ("quilt", *_said(quilt.tally(v)[0], f"Finished {_many(quilt.tally(v)[0], 'patchwork quilt')}", quilt.tally(v)[1]), "for making one of every sort", "Some scraps, and a great many pins"),
        ("balloon", *_said(balloon.tally(v)[0], f"Went up in the Flying Marrow {_many(balloon.tally(v)[0], 'time')}", balloon.tally(v)[1]), "for coming down right on the cross", "A balloon, which looks like something from the allotments"),
        ("bowls", *_said(bowls.tally(v)[0], f"Won {_many(bowls.tally(v)[0], 'game')} of bowls", bowls.tally(v)[1]), "for having all three woods count at once", "Woods, a mat, and a tape measure that everybody watches"),
        ("golf", *_said(golf.tally(v)[0], f"Went round the crazy golf {_many(golf.tally(v)[0], 'time')}", golf.tally(v)[1]), f"for going round the crazy golf in {golf.PAR} or fewer", "A pencil, which was supposed to go back"),
        ("villagesign", *_said(villagesign.tally(v)[0], f"Painted {_many(villagesign.tally(v)[0], 'village sign')}", villagesign.tally(v)[1]), "for putting up a new village sign", "A dab of paint, still not dry"),
        ("training", *_said(training.tally(v)[0], f"Taught a dog {_many(training.tally(v)[0], 'trick')}", training.tally(v)[1]), "for teaching one dog all six tricks", "The last biscuit"),
        ("patience", *_said(patience.tally(v)[0], f"Had the patience come out {_many(patience.tally(v)[0], 'time')}", patience.tally(v)[1]), "for having it come out three times", "One card, face up"),
        ("dresser", *_said(dresser.tally(v)[0], f"Went through {_many(dresser.tally(v)[0], 'pair')} of photographs", dresser.tally(v)[1]), "for finding everything in three pairs of photographs", "A clean patch on a dusty shelf"),
        ("pulpit", *_said(pulpit.tally(v)[0], f"Finished {_many(pulpit.tally(v)[0], 'notice')} for the vicar", pulpit.tally(v)[1]), "for five of the vicar’s missing words", "A drawing pin, and the hole it came out of"),
        ("batting", *_said(batting.tally(v)[0], f"Won {_many(batting.tally(v)[0], 'game')} of cricket", batting.tally(v)[1]), "for winning three games of cricket", "A grass stain, in the shape of a knee"),
        ("passage", *_said(passage.tally(v)[0], "Found out what was behind the barrels", passage.tally(v)[1]), "for getting to the end of the passage", "A drip, and a bit of spider’s web"),
        ("skittles", *_said(skittles.tally(v)[0], f"Won {_many(skittles.tally(v)[0], 'game')} of skittles", skittles.tally(v)[1]), "for winning three games of skittles", "A splinter, taped down, with a date"),
        ("flags", *_said(flags.tally(v)[0], f"Read {_many(flags.tally(v)[0], 'message')} from the church tower", flags.tally(v)[1]), "for reading five messages in semaphore", "Two holes, where somebody has pinned a card up"),
        ("window", *_said(window.mended(v)[0], f"Mended {_many(window.mended(v)[0], 'window')} in the church", window.mended(v)[1]), "for mending three church windows", "There is a bit of blue glass stuck to this page"),
        ("firstfoot", *_said(firstfoot.tally(v)[0], f"Had the right person on {_many(firstfoot.tally(v)[0], 'doorstep')} at New Year", firstfoot.tally(v)[1]), "for all six doors, at New Year", "There is some coal dust on this page"),
        ("morris", *_said(morris.tally(v)[0], f"Beat {_many(morris.tally(v)[0], 'person', 'people')} at Nine Men’s Morris", morris.tally(v)[1]), "for beating three different people at Nine Men’s Morris", "Three pebbles go here, in a row"),
        ("milk", *_said(milk.tally(v)[0], f"Taught the milk float {_many(milk.tally(v)[0], 'round')}", milk.tally(v)[1]), "for teaching the milk float all twelve rounds", "There is a ring here, the size of a milk bottle"),
        ("conkers", *_said(conkers.tally(v)[0], f"Had {conkers.called(conkers.tally(v)[0])}, at conkers", conkers.tally(v)[1]), "for having a ten-er, at conkers", "A piece of string has been through here"),
        ("garden", *_said(garden.tally(v)[0], f"Had something out in the front garden for {_many(garden.tally(v)[0], 'month')} running", garden.tally(v)[1]), "for having something out for twelve months running", "Somebody has left a trowel here"),
        ("guessing", *_said((v.guessing or {"won": 0})["won"], f"Won the guessing game {_many((v.guessing or {'won': 0})['won'], 'time')}", (v.guessing or {"won": 0})["won"] >= guessing.STAR), "for winning it five times", "Has it got a hat?"),
        ("spy", *_said((v.spying or {"spied": 0})["spied"], f"Spied {_many((v.spying or {'spied': 0})['spied'], 'thing')}, with your little eye", (v.spying or {"full": 0})["full"] >= spy.STAR), "for three full pages of the I-Spy book", "Something beginning with I"),
        ("snails", *_said(snails.tally(v)[0], f"Backed the winning snail {_many(snails.tally(v)[0], 'time')}", snails.tally(v)[1]), "for backing the winner five times", "Something went past here, slowly"),
        ("forecast", *_said((v.signs or {"right": 0})["right"], f"Was right about the weather {_many((v.signs or {'right': 0})['right'], 'time')}", (v.signs or {"best": 0})["best"] >= forecast.GOOD), "for being right seven days running", "There is a cow who knows something"),
        ("resolutions", *_said(resolutions.tally(v)[0], f"Got {_many(resolutions.tally(v)[0], 'thing')} right about New Year’s resolutions", resolutions.tally(v)[1]), "for keeping one of your own until the end of January", "There is a drawing pin in the door of the hall"),
        ("bees", *_said((v.bees or {"made": 0})["made"], f"Filled {_many((v.bees or {'made': 0})['made'], 'jar')} with honey, by telling the bees the news", (v.bees or {"star": False})["star"]), "for a jar with nothing in it but the truth", "The bees at the allotments haven’t been told anything"),
        ("company", *_said((v.company or {"well": 0})["well"], f"Gave tea to {_many((v.company or {'well': 0})['well'], 'guest')} who went home happy", (v.company or {"best": False})["best"]), "for getting everything right, and saying nothing about it", "Nobody has seen inside your front room"),
        ("exchange", *_said((v.exchange or {"put": 0})["put"], f"Put {_many((v.exchange or {'put': 0})['put'], 'caller')} through to the right person", (v.exchange or {"star": False})["star"]), "for a whole morning without a wrong number", "The telephone exchange has nobody sitting at it"),
        ("marking", *_said((v.marking or {"marked": 0})["marked"], f"Marked {_many((v.marking or {'marked': 0})['marked'], 'news book')}", (v.marking or {"star": False})["star"]), "for a whole week without a mistake of your own", "There is a red pen on the teacher’s desk"),
        ("hapenny", *_said((v.hapenny or {"won": 0})["won"], f"Won {_many((v.hapenny or {'won': 0})['won'], 'game')} of shove ha’penny", (v.hapenny or {"won": 0})["won"] >= 5), "for five wins", "There is a jam jar in the pub, with five halfpennies in it"),
        ("tin", *_said((v.tin or {"dug": 0})["dug"], f"Dug up {_many((v.tin or {'dug': 0})['dug'], 'tin')}", (v.tin or {"longest": 0})["longest"] >= max(tin.YEARS)), "for one that had been down there for ten years", "Somebody has an empty biscuit tin, and a spade"),
        ("mole", *_said((v.mole or {"caught": 0})["caught"], f"Found {_many((v.mole or {'caught': 0})['caught'], 'mole')}", (v.mole or {"star": False})["star"]), f"for finding one with {words.NUMBERS[mole.GOOD]} sticks, and no help", "Somebody is making a mess of the green"),
        ("dreams", *_said((v.dreams or {"had": 0})["had"], f"Had {_many((v.dreams or {'had': 0})['had'], 'dream')}", len((v.dreams or {"seen": []})["seen"]) == len(dreams.SCENES)), "for having had every sort of dream there is", "Something from your sleep"),
        ("valentines", *_said(valentines.tally(v)[0], f"Delivered {_many(valentines.tally(v)[0], 'valentine')} to the right person", valentines.tally(v)[1]), "for getting all six right in one year", "Something pink"),
        ("lambs", *_said(lambs.tally(v)[0], f"Gave {_many(lambs.tally(v)[0], 'lamb')} back", lambs.tally(v)[1]), "for all six, with no mistakes and no help", "Whose is this?"),
        ("chorus", *_said((v.chorus or {}).get("known"), f"Knew {_many(len((v.chorus or {}).get('known', [])), 'bird')} by ear", (v.chorus or {}).get("full", 0) >= 1), "for all five on one tape", "Who is singing?"),
        ("sweeping", *_said((v.broom or {}).get("goes"), f"Swept up {(v.broom or {}).get('best', 0)} leaves in every hundred", (v.broom or {}).get("star")), "for 95 in a hundred, and then looking for hedgehogs", "They come down in October."),
        ("ride", *_said((v.ride or {}).get("rides"), f"Rode round on {_many((v.ride or {}).get('rides', 0), 'bus', 'buses')}, and told the conductor {_many((v.ride or {}).get('right', 0), 'thing')}", (v.ride or {}).get("full", 0) >= 1), "for getting everything right on the last bus of the day", "Any more fares?"),
        ("rainbow", *_said((v.rainbow or {}).get("total"), f"Went to the end of {_many((v.rainbow or {}).get('total', 0), 'rainbow')}", (v.rainbow or {}).get("total", 0) >= 3), "for three rainbows", "Wait for the rain to stop."),
        ("washing", *_said((v.washing or {}).get("total"), f"Took the washing home {_many((v.washing or {}).get('total', 0), 'time')}", (v.washing or {}).get("first", 0) >= 3), "for being right first time, three times", "It has blown down again."),
        ("knitting", *_said(jumpers, f"Knitted {_many(jumpers, 'jumper')}", jumpers >= 10), "for ten jumpers", "Something woolly."),
        ("railway", *_said(trains.get("sent"), f"Sent out {_many(trains.get('sent', 0), 'train')}", trains.get("neat", 0) >= 3), "for three trains in the fewest moves", "The 4.15 is late."),
        ("counter", *_said(served, f"Scored {served} out of {counter.MOST} behind the counter of the shop", served == counter.MOST), "for a perfect day in the shop", "Somebody wants serving."),
        ("quiz", *_said(right, f"Got {_many(right, 'question')} right in the quiz", right >= 5), "for five right answers", "How well do you know them?"),
        ("fishing", *_said(fish, f"Caught {_many(fish, 'kind')} of fish", fish >= 7), "for seven kinds of fish", "Something slippery."),
        ("notebook", *_said(spotted, f"Spotted {_many(spotted, 'kind')} of creature", spotted >= 12), "for twelve kinds of creature", "Something with fur or feathers."),
        ("stars", *_said(figures, f"Joined up {_many(figures, 'figure')} in the stars", figures >= 10), "for ten figures", "Look up, when it’s dark."),
        ("kite", *_said(kites.get("record"), f"Flew a kite through {_many(kites.get('record', 0), 'cloud')}", kites.get("record", 0) >= kite.CLOUDS), "for all seven clouds", "It needs a breeze."),
        ("sticks", *_said((v.sticks or {}).get("won"), f"Won {_many((v.sticks or {}).get('won', 0), 'match', 'matches')} at Pooh sticks", (v.sticks or {}).get("clean", 0) >= 1), "for winning three–nil", "On the bridge, with a twig."),
        ("sheep", *_rosettes(v), "for a red rosette", "Come by. Away."),
        ("darts", *_said(dart.get("won"), f"Won {_many(dart.get('won', 0), 'game')} of darts", dart.get("won", 0) >= 5), "for five wins", "Mind the clock."),
        ("crib", *_said(crib[0], f"Won {_many(crib[0], 'game')} of cribbage", crib[1] >= 3), "for beating three different people", "Fifteen two, fifteen four."),
        ("dominoes", *_said(dominoes[0], f"Won {_many(dominoes[0], 'game')} of dominoes", dominoes[1] >= 3), "for beating three different people", "Fives and threes."),
        ("bells", *_bells(v), "for ringing like one person with six arms", "Something with a rope."),
        ("desk", *_said(desk.get("issues"), f"Edited the Gazette {_many(desk.get('issues', 0), 'time')}", desk.get("beaten", 0) >= 1), "for selling more than the cat does", "Hold the front page."),
        ("walling", *_said(wall.get("built"), f"Mended {_many(wall.get('built', 0), 'gap')} in the wall", wall.get("perfect", 0) >= 1), "for a perfect one", "They did all fit once."),
        ("asking", *_said(ask.get("found"), f"Sent {_many(ask.get('found', 0), 'driver')} to the right place", ask.get("first", 0) >= 5), "for five who got there first time", "Somebody is lost."),
        ("marsh", *_said(marsh.get("walks"), f"Crossed the marsh {_many(marsh.get('walks', 0), 'time')}, for {_many(marsh.get('boots', 0), 'boot') if marsh.get('boots') else 'no boots at all'}", marsh.get("dry", 0) >= 1), "for getting over with dry feet", "Mind your boots."),
        ("fog", *_said(fogged.get("total"), f"Found {_many(fogged.get('total', 0), 'person', 'people')} in the fog", fogged.get("clean", 0) >= 3), "for three without knocking on the wrong door", "When you can’t see it."),
        ("leaks", *_said(tunes, f"Got {_many(tunes, 'tune')} out of the hall roof", tunes >= len(leaks.TUNES)), "for every tune that it knows", "When it rains."),
        ("treasure", *_said(len(dug), f"Dug up {dug[-1]['name'][0].lower() + dug[-1]['name'][1:]}" if dug else "", any(p.get("holes") == 1 for p in dug)), "for digging only one hole", "You will need a spade."),
        ("drawing", *_said(drawn, f"Drew {_many(drawn, 'portrait')}, more or less", drawn >= 5), "for five portraits", "Sit still, please."),
        ("favours", *_said(gifts, f"Was given {_many(gifts, 'present')} for being kind", gifts >= len(favours.GIFTS) // 2), f"for {words.NUMBERS[len(favours.GIFTS) // 2]} on the mantelpiece", "You would have to live here."),
        ("churchyard", *_said(settled, f"Settled the business of {_many(settled, 'ghost')}", settled >= 3), "for three ghosts", "Only one night a year."),
        ("bakeoff", *_placed((v.baking or {}).get("past", []), "place", "in the bake-off"), "for coming first", "In October, with an apron on."),
        ("raft", *_placed((v.raft or {}).get("past", []), "mine", "in the raft race"), "for coming first", "In July. Bring a towel."),
    ]


def page(village):
    pages = [dict(page=key, text=text or "", star=bool(text and star), wants=wants, hint=hint) for key, text, star, wants, hint in entries(village)]
    you = village.people.get(village.you["id"]) if village.you else None
    return dict(whose=you.first if you else "", pages=pages, stuck=sum(bool(p["text"]) for p in pages), stars=sum(p["star"] for p in pages))
