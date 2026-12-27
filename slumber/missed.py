"""
What went on at the big days when you weren't there.

Every yearly event keeps a list of how it went. If nobody at the window joined in, there isn't much
to say about it, and it used to be said in the same words every year. These take turns instead, so
it is a long time before the same thing is said twice, and longer still before it is said twice running.
"""
LINES = {
    "jumble": ["Nobody was minding the stall.", "There was nobody on the stall, and an honesty box. It was mostly buttons.", "The stall minded itself, and somebody bought the tablecloth.",
               "Nobody was in charge of the prices, so everybody made up their own, and they were all the same one.", "There was a dog behind the stall, and people paid it.", "The vase was there again. Nobody was minding the stall, and nobody minded the vase.",
               "The stall was left to look after itself, and so were four coats that weren’t for sale.", "Nobody was on the stall. Two people did up each other’s parcels, and went home with the same things that they had brought."],
    "bounds": ["Nobody had the map. The walk came home from the wrong direction, and may have hit part of somewhere else.", "Nobody could say where the edge was, so they hit everything, to be on the safe side.", "The parish came out slightly bigger than last year. Nobody has mentioned it to the neighbours.",
               "They went round it the other way, and met themselves at the stile.", "Half of them followed the hedge, and the other half followed the dog. The dog was nearer.", "It rained, and the bounds were beaten from inside a barn, by pointing.",
               "They were all home by eleven, and won’t say which bit they missed.", "Somebody’s sandwiches were left on the boundary stone, and have been taken as a claim."],
    "pig": ["She came in by herself at five, had her tea, and would not discuss it.", "She walked in at tea time with a lettuce, and nobody has reported one missing yet.", "She came home at five, and shut the gate behind her.", "She was back for her tea, and had been in somebody’s paddling pool.",
            "She came home by herself, wearing part of a hedge.", "She was back at five on the dot. People have set their watches by worse.", "She came in at tea time, and went straight to bed without being asked, which is how they knew.",
            "She walked back through the middle of the village at five, and three people said good evening to her.", "She came home by herself. There is a trotter print on the bowling scoreboard, and it is winning.", "She was home for her tea, smelling of the sea. It is forty miles away."],
    "maypole": ["Nobody was in charge of the ribbons.", "Nobody was in charge of the ribbons, and one of the dancers had to be cut out.", "The ribbons were left to the children, who made a very good net.", "Nobody called the steps. Half of them danced, and the other half were wrapped.",
                "Nobody was in charge, and the pole was the only one that didn’t move.", "The ribbons did what they liked. It has been called modern.", "Nobody was in charge of the ribbons. There is a knot in it that the sailing club has asked to see.", "Nobody said when to stop, so they went on until there wasn’t any ribbon."],
    "fireworks": ["The fireworks looked after themselves.", "Nobody chose the fireworks, and they went off in the order that they came out of the tin.", "The fireworks were let off by somebody who had never read the instructions, and has now.", "There were eleven bangs and a long silence, which was the best part.",
                  "The rocket went sideways, and there was a round of applause from the next village.", "Nobody was in charge of the fireworks. The Catherine wheel went home on its own.", "Most of the fireworks were damp, and the sparklers had to do the work of twelve.", "Nobody planned the fireworks, and they all went off at once. It was over very quickly, and people want it again."],
    "lambs": ["The farmer sorted them out, with a list, and says that there is no mystery about it.", "Nobody came to help, so the lambs did it themselves, at tea time.", "They were sorted out in the end with six bits of coloured wool.",
              "The farmer did it in the dark, by the noise.", "Nobody sorted them out. Two of the lambs held out for a better offer.", "It was done by standing well back, and waiting until they were hungry.",
              "The farmer did it. One of them was put down as “spare”, and turned out to be a dog."],
    "valentines": ["The postie put them all on the noticeboard, and by lunch they had gone.", "They were all given to the vicar, who was very touched.", "Nobody was in to sort them out, so they went back to the people who sent them, which was worse.",
                   "The postie guessed. Nothing has been quite the same in two of the houses.", "They were left in the bus shelter, and were collected, one at a time, by people whistling."],
    "firstfoot": ["The first over most of the doorsteps was a cat.", "Nobody was sent anywhere, so everybody went to the same house, and it has had all the luck.", "The postie was first at all six doors, on the second, with a bill.",
                  "Nobody had decided anything, and four people spent midnight in the street, being polite.", "One man went out of his own back door, and in at the front, and says that it counts."],
    "resolutions": ["Nobody said who it would be, and afterwards everybody said that they had.", "They all gave up, except for one, who had forgotten about it.", "The door was painted in February, with four of them still on it.",
                    "They were taken down one at a time, at night, by the people who had put them up.", "Everybody had known all along, and nobody had liked to say."],
    "beast": ["Nobody ever found out what it was.", "It was never seen again, and several people miss it.", "Nobody found out what it was, though eleven people had always known.", "It stopped as soon as somebody bought a camera.", "Nobody ever got to the bottom of it. A saucer of milk was found by the hedge, and it was empty.",
              "It was put down to the light, and then to the cider.", "Nobody found out. A cat has been looking pleased with itself, but they do that.", "The newspaper rang up about it, and by then nobody had seen anything."],
}


def line(village, key, turn):
    """What to say about the one with this number, which is the year unless it happens more often than that."""
    return LINES[key][(turn + village.seed) % len(LINES[key])]


def told(village, key, past, was_missed, into="missed"):
    """The same list, with something said about each of the ones that you weren't at. The saved list is left alone."""
    return [dict(p, **{into: line(village, key, p["year"])}) if was_missed(p) else p for p in past]
