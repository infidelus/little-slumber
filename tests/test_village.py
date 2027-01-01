"""
Checks that the village behaves itself. Run them with:

    python3 -m unittest
"""
import ast
import collections
import contextlib
import fractions
import io
import itertools
import json
import math
import os
import re
import shutil
import signal
import socket
import string
import random
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
import urllib.error
import urllib.request
import zipfile
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import slumber
from slumber import album, allotments, almanac, annual, bells, bonfire, cats, chatter, constellations, council, counter, crossword, diaries, dinner, dominoes, eclipses, eggs, fete, fishing, football, christmas, ghosts, gossip, heavens, hopes, jigsaw, letters, marsh, resident, skating, snowman, maypole, meddling, mystery, mine, museum, pancakes, quiz, plays, sport, stars, stranger, supper, telescope, theatre, today, visiting, wassail, wildlife, wireless, words
from slumber import shortcut, hearsay, winking, charades, hopscotch, footprints, tugofwar, babysitting, waitingroom, haircut, nextdoor, bedtime, catwatch, strolling, crossed, shoes, napkins, resting, pinball, birthdays, teamsheet, penfriends, fromabove, comic, feelings, snakes, introduce, alike, theircard, beetle, neighbour, lives, thoughts, labels, topiary, limericks, draughts, surprise, snowglobe, gobetween, lostproperty, lardycake, nicknames, ferry, tangram, auction, kaleidoscope, ghostwalk, keepsafe, bingo, aeroplane, foldedpaper, wordsearch, flickbook, modelvillage, clocks, schoolphoto, owls, birdtable, benches, marbles, library, ancestors, roast, poster, barndance, locks, sampler, problems, handbells, quilt, bakeoff, bowls, bicycle, camera, band, bestkept, breakfast, callers, concert, crib, drawing, horoscope, pig, powercut, programmes, server, treasure, flood, sportsday, jumble, bounds, straw, yearahead, remarks, asking, walling, desk, sheep, darts, beast, raft, tune, seaside, favours, kite, leaks, fog, knitting, railway, scrapbook, sticks, missed, washing, traffic, rainbow, busride, sweeping, chorus, nap, lambs, valentines, dreams, mole, tin, hapenny, marking, exchange, settling, cottage, company, bees, resolutions, forecast, snails, spy, guessing, garden, conkers, milk, morris, batting, pulpit, dresser, patience, training, villagesign, golf, pottery, swaps, maze, robot, paperround, conjuror, fences, foxgeese, carpark, detector, snowballs, adventure, basic, papercraft, onfoot, hideseek, balloon, hours, unfinished, passage, skittles, flags, window, firstfoot, update, families, mapmaker
from slumber.people import JOBS, compatibility
from slumber.server import Keeper, open_server
from slumber.sim import DAY, Village

WINTER = date(2026, 12, 22)


class Almanac(unittest.TestCase):
    def test_easter(self):
        self.assertEqual(almanac.easter(2024), date(2024, 3, 31))
        self.assertEqual(almanac.easter(2027), date(2027, 3, 28))

    def test_midsummer_is_lighter_than_midwinter(self):
        rise, down = almanac.sun_times(date(2026, 6, 21))
        rise2, down2 = almanac.sun_times(date(2026, 12, 21))
        self.assertGreater(down - rise, 15.5 * 60)
        self.assertLess(down2 - rise2, 8.5 * 60)


class Map(unittest.TestCase):
    def test_every_place_can_be_reached_in_many_villages(self):
        import random
        from slumber.mapmaker import VillageMap
        for seed in range(25):
            names = dict(church="c", pub="p", cottages=[f"c{i}" for i in range(20)])
            village_map = VillageMap(random.Random(seed), names)
            way = village_map.directions_to(village_map.places["pub"]["door"])
            for key, place in village_map.places.items():
                spot = village_map.spot_in(place, random.Random(1))
                self.assertIn(tuple(spot), way, f"seed {seed}: cannot get to {key}")
            self.assertGreaterEqual(len([p for p in village_map.places.values() if p["kind"] == "home"]), 12)


class LivingVillage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.village = Village(7, WINTER)
        cls.village.run(40 * DAY)

    def test_not_the_same_thing_every_week(self):
        village = Village(6, date(2027, 1, 3), warm_up=0)
        village.run(60 * DAY)
        happened = [s["versions"][0]["key"] for s in village.stories if not s.get("invented")]
        self.assertGreater(len(happened), 40)
        self.assertGreater(len(set(happened)), len(happened) * 0.6)
        for i, key in enumerate(happened):
            self.assertNotIn(key, happened[max(0, i - 15):i])

    def test_rumours_to_choose_from(self):
        village = Village(6, date(2027, 1, 3), warm_up=0)
        someone = village.living()[0]
        today = meddling.rumours_today(village, someone)
        self.assertEqual(len({r["key"] for r in today}), 24)
        self.assertEqual(today, meddling.rumours_today(village, someone))
        village.run(DAY)
        self.assertNotEqual(today, meddling.rumours_today(village, someone))

    def test_every_way_of_saying_it(self):
        for line in words.CONFRONTED:
            self.assertEqual({p for p in ("{who}", "{teller}", "{told}") if p in line}, {"{who}", "{teller}", "{told}"})
        for line in words.BIRTHDAYS:
            self.assertIn("{age}", line)
            self.assertIn("{name}", line)

    def test_same_village_every_time_the_program_starts(self):
        """Python shuffles its sets differently each time it is started, so this has to start it twice."""
        script = ("import hashlib; from datetime import date; from slumber.sim import Village; v = Village(2, date(2027, 4, 25), warm_up=0); "
                  "v.run(9 * 1440); print(hashlib.md5(v.dumps().encode()).hexdigest())")
        lives = {subprocess.run([sys.executable, "-c", script], cwd=Path(__file__).parent.parent, env=dict(os.environ, PYTHONHASHSEED=shuffle),
                                capture_output=True, text=True, check=True).stdout for shuffle in ("0", "3")}
        self.assertEqual(len(lives), 1)

    def test_same_seed_same_village(self):
        self.assertEqual(Village(3, WINTER).dumps(), Village(3, WINTER).dumps())

    def test_saving_changes_nothing(self):
        copy = Village.from_dict(json.loads(self.village.dumps()))
        again = Village.from_dict(json.loads(self.village.dumps()))
        copy.run(3 * DAY)
        again.run(3 * DAY)
        self.assertEqual(copy.dumps(), again.dumps())

    def test_everybody_sleeps_at_home(self):
        copy = Village.from_dict(json.loads(self.village.dumps()))
        copy.run(3.5 * 60)
        for p in copy.living():
            self.assertEqual((p.place, p.activity), (p.home, "asleep"), p.name)

    def test_people_only_stand_where_they_can_walk(self):
        way = self.village.map.directions_to(self.village.map.places["pub"]["door"])
        for p in self.village.living():
            self.assertIn((p.x, p.y), way)

    def test_gossip_grows_from_the_truth(self):
        self.assertTrue(any(len(s["versions"]) > 3 for s in self.village.stories))
        for story in self.village.stories:
            self.assertEqual(gossip.how_wrong(story["versions"][0]), 0)
            for i, version in enumerate(story["versions"][1:], 1):
                self.assertLess(version["parent"], i)

    def test_feuds_have_reasons(self):
        everybody = self.village.people.values()
        self.assertTrue(any(p.memories for p in everybody))
        for p in everybody:
            for _, other, amount, what in p.memories:
                self.assertIn(other, self.village.people)
                self.assertNotEqual(other, p.id)
                self.assertTrue(what.startswith("the time "))
        for bond in self.village.bonds.values():
            if bond["kind"] == "feud":
                self.assertTrue(bond["cause"])

    def test_leaving_and_coming_home(self):
        village = Village.from_dict(json.loads(self.village.dumps()))
        child = next(p for p in village.living() if p.parents)
        village._departs(child, "to sea")
        self.assertNotIn(child, village.living())
        village.run(5 * DAY)
        empty = child.home
        for p in village.living():
            if p.home == empty:
                village._departs(p, "to Norfolk")
        village._homecoming(child, empty, village.today())
        self.assertEqual((child.alive, child.moved, child.home), (True, "", empty))
        village.run(10 * DAY)
        self.assertIn(child, village.living())

    def test_a_farewell_leaves_no_loose_ends(self):
        village = Village.from_dict(json.loads(self.village.dumps()))
        gone = max(village.living(), key=lambda p: p.age(village.today()))
        village._farewell(gone, 90)
        self.assertFalse([p for p in village.living() if gone.id in p.relations or p.partner == gone.id])
        village.run(10 * DAY)

    def test_old_feuds_blow_over(self):
        village = Village.from_dict(json.loads(self.village.dumps()))
        a, b = [p for p in village.living() if village.is_adult(p)][:2]
        key = "|".join(sorted((a.id, b.id)))
        village.bonds = {key: dict(kind="feud", since=village.minute - 60 * DAY, cause="a hedge")}
        for _ in range(3000):
            village._feelings_cool()
        self.assertNotIn(key, village.bonds)

    def test_christmas_was_well_attended(self):
        lines = [l["text"] for l in self.village.chronicle if l["kind"] == "event"]
        self.assertGreaterEqual(len(lines), 6)
        self.assertFalse([l for l in lines if l.startswith("Hardly")])

    def test_the_gazette_comes_out_weekly(self):
        self.assertGreaterEqual(len(self.village.papers), 6)
        self.assertTrue(self.village.papers[-1]["date"].startswith("Saturday"))


class Mysteries(unittest.TestCase):
    def test_clues_always_point_to_one_person(self):
        found = 0
        for seed in (11, 12):
            village = Village(seed, WINTER)
            for _ in range(60):
                village.run(DAY)
                case = mystery.open_case(village)
                if not case or case["asked"]:
                    continue
                found += 1
                culprit = village.people[case["culprit"]]
                same = [p for p in village.living() if village.is_adult(p)
                        and (p.hobby, p.coat, p.height) == (culprit.hobby, culprit.coat, culprit.height)]
                self.assertEqual(same, [culprit])
                self.assertNotIn(culprit.id, case["witnesses"])
                # The missing third clue has to be available from a witness.
                said = " ".join(mystery.interview(village, village.people[case["witnesses"][0]]))
                self.assertIn("somebody hurrying", said)
                self.assertIn("In bed", " ".join(mystery.interview(village, culprit)))
        self.assertGreater(found, 5)

    def test_accusing(self):
        village = Village(11, WINTER)
        while not mystery.open_case(village):
            village.run(DAY)
        case = mystery.open_case(village)
        wrong = next(p for p in village.living() if p.id != case["culprit"] and village.is_adult(p))
        self.assertIs(mystery.accuse(village, wrong), False)
        self.assertEqual(case["guesses"], 2)
        self.assertIs(mystery.accuse(village, village.people[case["culprit"]]), True)
        self.assertEqual(case["status"], "solved")


class Meddling(unittest.TestCase):
    def setUp(self):
        self.village = Village(7, WINTER, warm_up=2)
        self.village.run(9 * 60)
        self.a, self.b, self.c = [p for p in self.village.living() if self.village.is_adult(p)][:9:4]

    def test_only_once_a_day(self):
        self.assertTrue(meddling.leave_a_pie(self.village, self.a))
        self.assertIsNone(meddling.leave_a_pie(self.village, self.b))
        self.village.run(DAY)
        self.assertTrue(meddling.leave_a_pie(self.village, self.b))

    def test_a_rumour_spreads_and_its_subject_objects(self):
        self.assertTrue(meddling.whisper(self.village, self.a, self.b, "swan"))
        story = self.village.stories[-1]
        self.assertNotIn(self.b.id, story["heard"])
        # Put the gossip and the subject in a room together. The subject finds out, and is not pleased.
        copy = Village.from_dict(json.loads(self.village.dumps()))
        copy.stories = copy.stories[-1:]
        gossip.pass_on(copy, copy.people[self.a.id], copy.people[self.b.id])
        self.assertIn("simply not true", copy.chronicle[-1]["text"])
        # Meanwhile, left to itself, the story gets about.
        self.village.run(5 * DAY)
        self.assertGreater(len(story["heard"]), 5)

    def test_tea_really_happens(self):
        for other in (self.b, self.c):
            self.assertTrue(meddling.invite_to_tea(self.village, self.a, other))
            self.village.run(DAY)
        lines = [l["text"] for l in self.village.chronicle if l["kind"] == "tea"]
        self.assertEqual(len(lines), 2)
        self.assertFalse([l for l in lines if "never came" in l])

    def test_every_incident_has_a_full_ladder(self):
        from slumber.words import INCIDENTS
        self.assertEqual(len({i["key"] for i in INCIDENTS}), len(INCIDENTS))
        kinds = {p["kind"] for p in self.village.map.places.values()}
        for incident in INCIDENTS:
            self.assertEqual((len(incident["did"]), len(incident["thing"])), (4, 4), incident["key"])
            self.assertIn(incident["where"], kinds)

    def test_villages_saved_before_meddling_still_open(self):
        old = json.loads(self.village.dumps())
        for name in ("annals", "invitations", "last_meddle", "league", "wild", "nature", "seen", "notebook", "visits", "presents"):
            del old[name]
        for person in old["people"]:
            del person["memories"]
        self.assertEqual(Village.from_dict(old).last_meddle, -1)


class League(unittest.TestCase):
    def check(self, day, kind):
        village = Village(9, day, warm_up=1)
        village.run(50 * DAY)
        league = village.league
        self.assertEqual(league["sport"], kind)
        self.assertGreaterEqual(league["round"], 4)
        for name, row in league["teams"].items():
            self.assertEqual(row["played"], league["round"], name)
            self.assertEqual(row["points"], row["won"] * 3 + row["drawn"])
        self.assertEqual(sum(r["scored"] for r in league["teams"].values()),
                         sum(r["conceded"] for r in league["teams"].values()))
        self.assertTrue(village.papers[-1]["league"])
        return village

    def test_football(self):
        self.check(date(2026, 10, 3), "football")

    def test_cricket_scorecards_add_up(self):
        village = self.check(date(2027, 5, 3), "cricket")
        card = village.league["last"]["card"]
        if card:
            self.assertEqual(sum(row[2] or 0 for row in card[:-1]), card[-1][2])
            self.assertEqual(len(card), 13)

    def test_the_highlights(self):
        art = (Path(__file__).parent.parent / "slumber/web/league.js").read_text(encoding="utf-8")
        for how in sport.WAYS + sport.OUTS:
            key = re.search(f'"{re.escape(how)}": "([a-z]+)"', art)
            self.assertTrue(key, how)
            self.assertRegex(art, rf"[ ,]{key[1]}\(\) {{")
        for name in words.RIVALS:
            self.assertIn(f'"{name}": ["#', art)
        for name in sport.STAND_INS:
            self.assertIn(f'"{name}": ', art)
        for day, kind in ((date(2026, 10, 3), "football"), (date(2027, 5, 3), "cricket")):
            village = self.check(day, kind)
            log, home = village.league["log"], village.names["village"]
            self.assertEqual(len(log), village.league["round"])
            row = village.league["teams"][home]
            self.assertEqual(sum(m["score"][0] for m in log if m["score"]), row["scored"])
            self.assertEqual(sum(m["score"][0] > m["score"][1] for m in log if m["score"]), row["won"])
            for one in sport.highlights(village, village.league["last"]):
                self.assertTrue(one["name"])
                self.assertTrue(one["how"] in sport.WAYS + sport.OUTS or one.get("six"))
        self.assertIsNone(sport.score("Here", dict(opponent="There", result="Here v There: abandoned. The pitch has joined the pond.")))
        del village.league["log"]                                       # a season that was already going
        village.run(14 * DAY)
        self.assertTrue(village.league["log"])

    def test_the_season_is_settled(self):
        village = Village(9, date(2027, 9, 1), warm_up=1)
        village.run(45 * DAY)
        self.assertEqual(village.league["sport"], "football")
        self.assertTrue([l for l in village.annals if l["kind"] == "sport" and "league" in l["text"]])


class NewVillage(unittest.TestCase):
    def test_the_introduction(self):
        with tempfile.TemporaryDirectory() as folder:
            for seed in range(3):
                hello = Keeper(Path(folder) / "village.json", new=True, seed=seed, day=date(2026, 5, 11)).away
                self.assertTrue(hello["fresh"])
                self.assertGreater(hello["people"], 25)
                self.assertTrue(hello["going_on"])
            again = Keeper(Path(folder) / "village.json")
            self.assertIsNone(again.away)                        # no fuss the second time


class Christmas(unittest.TestCase):
    def test_everybody_gives_and_gets(self):
        village = Village(8, date(2026, 12, 23), warm_up=8)
        swap = village.presents
        self.assertEqual(sorted(g["by"] for g in swap["gifts"]), sorted(g["to"] for g in swap["gifts"]))
        self.assertFalse([g for g in swap["gifts"] if g["by"] == g["to"]])
        before = christmas.under_the_tree(village)
        self.assertNotIn("by", before["parcels"][0])             # no peeping
        self.assertNotIn("gift", before["parcels"][0])
        village.run(3 * DAY)
        self.assertTrue(village.presents["opened"])
        self.assertTrue([l for l in village.chronicle if "Secret Santa presents have been opened" in l["text"]])
        self.assertIn("gift", christmas.under_the_tree(village)["parcels"][0])
        village.run(14 * DAY)
        self.assertIsNone(christmas.under_the_tree(village))      # Twelfth Night: everything comes down

    def test_an_unwanted_present_can_come_back(self):
        village = Village(8, date(2026, 12, 23), warm_up=8)
        a, b = [p for p in village.living() if village.is_adult(p)][:2]
        gift = dict(by=a.id, to=b.id, gift="bath salts", parcel="square", again=b.id, hobby=a.hobby)
        village.presents["gifts"] = [gift]
        christmas.open_presents(village, village.presents)
        self.assertEqual(gift["liked"], 0)
        self.assertIn("recognised it", village.chronicle[-1]["text"])

    def test_you_may_join_late_and_choose(self):
        village = Village(8, date(2026, 12, 23), warm_up=8)
        me = resident.move_in(village, MovingIn.FORM)
        gifts = village.presents["gifts"]
        self.assertEqual(sorted(g["by"] for g in gifts), sorted(g["to"] for g in gifts))
        self.assertFalse([g for g in gifts if g["by"] == g["to"]])
        choice = christmas.under_the_tree(village)["choice"]
        christmas.choose(village, 2)
        village.run(3 * DAY)
        given = next(g for g in christmas.under_the_tree(village)["parcels"] if g["by"]["id"] == me.id)
        self.assertEqual((given["gift"], given["to"]), (choice["options"][2], choice["to"]))
        with self.assertRaises(ValueError):
            christmas.choose(village, 1)
        village.run(362 * DAY)                                   # and next year you are in it from the start
        self.assertEqual(len(christmas.under_the_tree(village)["choice"]["options"]), 5)

    def test_every_hobby_has_a_present(self):
        self.assertEqual(set(words.GIFTS), set(words.HOBBIES) | {"anybody"})


class Mishaps(unittest.TestCase):
    def test_one_bad_minute_does_not_stop_the_clock(self):
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", new=True, seed=3, day=date(2026, 5, 11))
            keeper.hours.heard_from("somebody")                  # it only goes this fast if there is anybody to see it
            keeper.speed, honest, faults = 90, keeper.village.tick, []

            def tick():
                honest()
                if not faults:
                    faults.append(1)
                    raise RuntimeError("the pond has gone")

            keeper.village.tick = tick
            clock = threading.Thread(target=keeper.wind_the_clock, daemon=True)
            before = keeper.village.minute
            with contextlib.redirect_stdout(io.StringIO()) as said:
                clock.start()
                time.sleep(1)
                keeper.running = False
                clock.join(5)
            self.assertGreater(keeper.village.minute, before + 20)
            self.assertIn("carrying on", said.getvalue())
            self.assertIn("the pond has gone", (Path(folder) / "problems.txt").read_text(encoding="utf-8"))


class MovingIn(unittest.TestCase):
    FORM = dict(first="Mary-Lou", last="O'Dowd", age="52", traits=["kind", "nosy"], hobby="darts", coat="red", hat="no hat at all",
                height="tall", pronoun="they")

    def test_a_year_in_the_village(self):
        village = Village(21, date(2026, 5, 1), warm_up=5)
        me = resident.move_in(village, self.FORM)
        self.assertEqual((me.name, me.their), ("Mary-Lou O'Dowd", "their"))
        with self.assertRaises(ValueError):
            resident.move_in(village, self.FORM)
        village = Village.from_dict(json.loads(village.dumps()))
        for day in range(60):
            village.run(DAY)
            up = [p for p in village.living() if p.activity != "asleep" and p.age(village.today()) > 5 and not p.you]
            if up:
                resident.talk(village, village.rng.choice(up), village.rng.choice(list(words.OPENINGS)))
        village.run(305 * DAY)
        me = resident.you(village)
        self.assertTrue(me.alive and not me.job and not me.partner)
        self.assertTrue([l for l in village.chronicle if me.id in l["who"]])
        self.assertTrue(resident.standing(village)["memories"])
        self.assertNotIn(me.id, [c["culprit"] for c in village.cases])
        resident.move_out(village)
        self.assertIsNone(resident.standing(village))
        village.run(5 * DAY)
        resident.move_in(village, self.FORM)                     # you may always change your mind

    def test_you_go_where_you_are_told(self):
        village = Village(21, date(2026, 5, 1), warm_up=5)
        me = resident.move_in(village, self.FORM)
        village.run(12 * 60)
        resident.go(village, "pond")
        village.run(45)
        self.assertEqual(me.place, "pond")
        other = next(p for p in village.living() if p.activity == "at work")
        resident.talk(village, other, "news")
        village.run(60)
        self.assertFalse(resident.may_talk(village, other))
        self.assertIn("said enough", resident.talk(village, other, "news"))

    def test_a_dog_needs_walking(self):
        village = Village(21, date(2026, 5, 1), warm_up=5)
        me = resident.move_in(village, self.FORM)
        with self.assertRaises(ValueError):
            resident.walk_the_dog(village)
        resident.get_a_dog(village, "Rex")
        self.assertEqual(me.activity, "walking Rex")
        with self.assertRaises(ValueError):
            resident.get_a_dog(village, "Another Rex")

    def test_the_departed_write_home(self):
        village = Village(21, date(2026, 5, 1), warm_up=5)
        gone = next(p for p in village.living() if village.is_adult(p) and not p.partner and not p.guest)
        village._departs(gone, words.LEAVING[0])
        village.run(25 * DAY)
        village.rng.seed(1)
        for _ in range(900):
            village._post_arrives()
        cards = [l["text"] for l in village.chronicle if l["kind"] == "postcard"]
        self.assertTrue(cards)
        self.assertIn(gone.name, cards[0])

    def test_silly_names_are_refused(self):
        for name in ("", "<b>", "{name}", "x" * 30, "7", " - "):
            with self.assertRaises(ValueError, msg=name):
                resident.tidy_name(name)
        for name in ("Zo\u00eb", "O'Dowd", "Mary-Lou", "van der Berg", "X"):
            self.assertEqual(resident.tidy_name(name), name)


class Quiz(unittest.TestCase):
    def test_a_round(self):
        for seed in (3, 14):
            village = Village(seed, date(2026, 6, 1), warm_up=12)
            for _ in range(4):
                sheet = quiz.paper(village)
                self.assertEqual(sheet["of"], quiz.ROUND)
                self.assertNotIn("right", sheet["questions"][0])     # no peeping
                self.assertEqual([len(t["who"]) for t in sheet["tables"]], [3, 3, 3])
                self.assertEqual(len({p["id"] for t in sheet["tables"] for p in t["who"]}), 9)
                for i in range(quiz.ROUND):
                    question = quiz.todays(village)["questions"][i]
                    self.assertEqual(len(set(question["options"])), 4)
                    asked = quiz.paper(village)["questions"][-1]
                    self.assertTrue(not (asked["pic"] and asked["faces"]))       # that would be giving it away
                    if asked["faces"]:
                        self.assertEqual([village.people[one].name for one in asked["faces"]], question["options"])
                    self.assertTrue(all(len(t["right"]) == i for t in quiz.paper(village)["tables"]))
                    sheet = quiz.answer(village, i, question["right"])
                self.assertEqual((sheet["score"], sheet["finished"]), (quiz.ROUND, True))
                with self.assertRaises(ValueError):
                    quiz.answer(village, 0, 0)
                village.run(DAY)
            self.assertEqual(quiz.paper(village)["best"], quiz.ROUND)

    def test_what_can_be_asked(self):
        village = Village(8, date(2027, 6, 5))
        folk = [p for p in village.living() if village.is_adult(p) and not p.guest]
        pal = next(p for p in folk[1:] if p.home != folk[0].home and not village.related(folk[0], p))
        village.bonds["|".join(sorted((folk[0].id, pal.id)))] = dict(kind="friends", since=0)
        possible = quiz._possible(village)
        self.assertLessEqual({"face", "coat", "age", "friend", "where", "weather", "home", "hobby"}, {q[0] for q in possible})
        for kind, text, right, wrong, *pic in possible:
            self.assertRegex(text, r"^[A-Z].*\?$")
            if kind == "friend":
                friend = next(p for p in village.living() if p.name == right)
                asked = next(p for p in village.living() if text.endswith(f" {p.name}?"))
                self.assertEqual(village.bonds["|".join(sorted((friend.id, asked.id)))]["kind"], "friends")
            if kind == "face":
                self.assertEqual(village.people[pic[0]].name, right)

    def test_looking_at_somebody_elses(self):
        village = Village(8, date(2027, 6, 5))
        first = quiz.paper(village)
        self.assertEqual((first["can_look"], first["looked"], [t["put"] for t in first["tables"]]), (True, None, [[], [], []]))
        for number, table in [(1, 0), (0, 3), (0, -1)]:
            with self.assertRaises(ValueError):
                quiz.look(village, number, table)
        sheet = quiz.look(village, 0, 1)
        peeped = sheet["looked"]["put"]
        self.assertFalse(sheet["can_look"])
        self.assertNotIn("right", sheet["questions"][0])
        with self.assertRaises(ValueError):
            quiz.look(village, 0, 1)
        village = Village.from_dict(json.loads(village.dumps()))
        self.assertEqual(quiz.paper(village)["looked"], sheet["looked"])
        heard = []
        for i in range(quiz.ROUND):
            sheet = quiz.answer(village, i, 0)
            self.assertIsNone(sheet["looked"])                          # it was only for the one question
            asked = sheet["questions"][i]
            heard.append(asked["heard"])
            for table in sheet["tables"]:
                self.assertEqual(table["put"][i] == asked["right"], table["right"][i])
        self.assertEqual(sheet["tables"][1]["put"][0], peeped)          # and it's what they really put
        self.assertEqual(len(set(heard)), quiz.ROUND)
        self.assertNotRegex(" ".join(heard), r"[{}]")
        for kind, lines in quiz.HEARD.items():
            for line in lines:
                line.format(a="Enid", right="Tuesday")

    def test_a_quiz_from_before_there_were_tables(self):
        village = Village(8, date(2027, 6, 5))
        quiz.todays(village).pop("tables")
        for i in range(quiz.ROUND):
            sheet = quiz.answer(village, i, 0)
        self.assertEqual((sheet["finished"], sheet["tables"]), (True, []))


class MyVillage(unittest.TestCase):
    def setUp(self):
        self.lists = [words.INCIDENTS, words.DOGS, words.SURNAMES, words.LETTERS, words.FEMALE, words.YOUNG_FEMALE,
                      words.MALE, words.YOUNG_MALE, words.GIFTS["anybody"]]
        self.before = [l[:] for l in self.lists]
        self.folder = tempfile.TemporaryDirectory()

    def tearDown(self):
        for words_list, old in zip(self.lists, self.before):
            words_list[:] = old
        mine.habits[:], mine.rule = [], None
        self.folder.cleanup()

    def load(self, text):
        file = Path(self.folder.name) / "my_village.py"
        file.write_text(text, encoding="utf-8")
        return mine.load(file)

    def test_the_file_as_it_comes(self):
        added, wrong = mine.load(Path(__file__).parents[1] / "my_village.py")
        self.assertEqual(wrong, [])

    def test_the_examples_in_it_work(self):
        text = (Path(__file__).parents[1] / "my_village.py").read_text(encoding="utf-8")
        added, wrong = self.load(re.sub(r"(?m)^    # (?=[\"(]|dict|if|    return)", "    ", text))
        self.assertEqual((wrong, len(added)), ([], 8))
        self.assertIn("Mabel", words.FEMALE)
        self.assertEqual(len(mine.habits), 1)
        person = SimpleNamespace(traits=["dreamy", "shy"])
        self.assertEqual(mine.rule(person, SimpleNamespace(weather="rain"))[0], "pond")

    def test_mistakes_are_explained(self):
        for text, clue in [('DOGS = ["Rex"\nLETTERS = []', "line"), ("DOGS = [Rex]", "Line 1"), ("DOGS = 7", "list"), ("DOGS = [7]", "speech marks"),
                           ('LETTERS = ["Dear {sir}"]', "curly"), ('PRESENTS = ["a hat"]', "round"),
                           ('MISHAPS = [dict(where="moon")]', "where"), ('MISHAPS = [dict(where="pub", did=["a"], thing=["b"])]', "four")]:
            added, wrong = self.load(text)
            self.assertFalse(added, text)
            self.assertIn(clue, wrong[0], text)

    def test_habits(self):
        self.load("""HABITS = [dict(who="everybody", where="pond", doing="saluting the ducks", start=9, end=21, days=["Sunday"], chance=1)]""")
        village = Village.from_dict(json.loads(Village(5, date(2026, 6, 6), warm_up=2).dumps()))
        doing = {}
        for _ in range(3):                                   # Saturday, Sunday and Monday
            village.run(13 * 60)
            doing[f"{village.today():%A}"] = sum(p.activity == "saluting the ducks" for p in village.living())
            village.run(11 * 60)
        self.assertEqual((doing["Saturday"], doing["Monday"]), (0, 0))
        self.assertGreater(doing["Sunday"], 10)

    def test_what_next(self):
        added, wrong = self.load("""
def what_next(person, now):
    person.traits.append("mischief")
    if person.age > 60 and 10 < now.hour < 16:
        return "churchyard", "looking for a good spot"
""")
        self.assertEqual(wrong, [])
        village = Village(5, date(2026, 6, 6), warm_up=2)
        village.run(14 * 60)
        spotted = [p for p in village.living() if p.activity == "looking for a good spot"]
        self.assertTrue(spotted)
        self.assertTrue(all(p.age(village.today()) > 60 for p in spotted))
        self.assertTrue(all(len(p.traits) == 2 for p in village.living()))

    def test_mistakes_in_what_next(self):
        start = "def what_next(person, now):\n    "
        for text, clue in [("return person.shoes", "line 2"), ('return "pond"', "gave back"), ('return "moon", "walking"', "nowhere"), ("return 1 / 0", "zero")]:
            self.assertIn(clue, self.load(start + text)[1][0])
            self.assertIsNone(mine.rule)
        # One that only shows up later stops the function, and not the village.
        self.assertEqual(self.load(start + "return None if now.year == 2026 else person.shoes")[1], [])
        with contextlib.redirect_stdout(io.StringIO()) as said:
            Village(5, date(2027, 1, 3), warm_up=2)
        self.assertIn("line 2", said.getvalue())
        self.assertIsNone(mine.rule)

    def test_mistakes_in_habits(self):
        good = dict(who="shy", where="pond", doing="hiding", start=9, end=17)
        self.assertEqual(self.load(f"HABITS = [{good}]")[1], [])
        for part, value in [("who", "juggling"), ("where", "moon"), ("doing", 7), ("start", 18), ("end", "late"), ("days", ["Tues"]), ("chance", 50)]:
            added, wrong = self.load(f"HABITS = [{dict(good, **{part: value})}]")
            self.assertEqual((len(added), len(wrong)), (0, 1), part)
        self.assertIn("full name", self.load('HABITS = [dict(who="Olive", where="pond", doing="x", start=1, end=2)]')[1][0])

    def test_a_mishap_can_be_taken_out_again(self):
        self.load('MISHAPS = [dict(where="green", did=["a"] * 4, thing=["cheese"] * 4)]')
        village = Village(5, date(2026, 6, 1), warm_up=2)
        incident, person = words.INCIDENTS[-1], village.living()[0]
        gossip.new_story(village, incident, person, [])
        saved = json.loads(village.dumps())
        words.INCIDENTS.pop()
        village = Village.from_dict(saved)
        self.assertNotIn(incident["key"], [s["versions"][0]["key"] for s in village.stories])
        village.run(DAY)


class PeopleWithDogs(unittest.TestCase):
    def test_nobody_is_left_out_for_having_a_dog(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(20)
        for p in v.living():                                        # everybody's been given one
            p.dog = p.dog or "Gravy"
        self.assertEqual(len(birthdays.able(v)), len(v.living()))
        self.assertGreater(len(teamsheet.able(v)), 11)
        self.assertEqual(len(pinball.in_bed(v)), pinball.BEDS)
        self.assertTrue(pinball.wall(v) and introduce.lonely(v) and gobetween.pairs(v) and surprise.whose(v) and comic.page(v, ""))
        self.assertTrue(all(feelings._talks(v, p) for p in v.living() if v.is_adult(p) and not p.guest))


class Remembered(unittest.TestCase):
    def setUp(self):
        self.v = Village(3, date(2027, 1, 5), warm_up=3)                # a Tuesday
        self.p = max((p for p in self.v.living() if not p.guest), key=lambda p: p.age(self.v.today()))
        self.fond = {q.id for q in self.v.living() if q.relations.get(self.p.id, 0) >= resting.FOND}

    def test_the_words(self):
        for some in (resting.STONE, resting.SAID):
            self.assertEqual(set(some), set(words.TRAITS))
        self.assertEqual(set(resting.HOBBY), set(words.HOBBIES))
        for text in list(resting.STONE.values()) + list(resting.HOBBY.values()):
            self.assertLessEqual(len(text), resting.LONGEST)
        for month in range(1, 13):
            self.assertGreaterEqual(sum(month in months for _, months in resting.FLOWERS.values()), 2)
        script = (Path(__file__).parent.parent / "slumber/web/churchyard.js").read_text(encoding="utf-8")
        for key in resting.FLOWERS:
            self.assertRegex(script, rf"[ {{]{key}: \[")

    def test_whoever_was_fond_of_them_is_asked(self):
        self.assertEqual(resting.page(self.v)["ours"], [])
        self.v._farewell(self.p, 90)
        before = self.v.dumps()
        one = resting.page(self.v)["ours"][0]
        self.assertEqual((one["id"], self.v.dumps()), (self.p.id, before))
        self.assertTrue(one["said"])
        self.assertLessEqual({q["who"] for q in one["said"]}, self.fond)
        self.assertEqual(len({q["text"] for q in one["said"]}), len(one["said"]))
        self.assertFalse([q["text"] for q in one["said"] if "{" in q["text"]])
        self.assertNotIn(self.p.id, [s["id"] for s in resting.page(self.v)["stones"]])

    def test_somebody_comes_on_a_sunday(self):
        self.v._farewell(self.p, 90)
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        came = {}
        for _ in range(40 * 144):
            self.v.run(10)
            for q in self.v.living():
                if q.activity == resting.TAKING.format(first=self.p.first) and q.place == "churchyard":
                    came.setdefault(self.v.today(), set()).add(q.id)
        self.assertGreaterEqual(len(came), 2)
        self.assertEqual({day.weekday() for day in came}, {6})
        self.assertTrue(all(len(who) == 1 for who in came.values()))
        self.assertGreater(len(set.union(*came.values())), 1)
        self.assertTrue(resting.page(self.v)["ours"][0]["flowers"])

    def test_flowers_and_a_stone(self):
        self.v._farewell(self.p, 90)
        kind = resting.in_flower(self.v)[0]
        with self.assertRaises(ValueError):
            resting.leave(self.v, self.p.id, kind)                         # nobody would know who they were from
        resident.move_in(self.v, MovingIn.FORM)
        self.assertIn("snowdrops", resting.leave(self.v, self.p.id, "snowdrops"))
        with self.assertRaises(ValueError):
            resting.leave(self.v, self.p.id, "snowdrops")
        resting.inscribe(self.v, self.p.id, "  Liked   a biscuit. ")
        one = resting.page(self.v)["ours"][0]
        self.assertEqual((one["words"], one["been"], one["flowers"][0]["you"]), ("Liked a biscuit", True, True))
        self.assertEqual(next(s for s in ghosts.churchyard(self.v)["stones"] if s["id"] == self.p.id)["epitaph"], "Liked a biscuit")
        self.v.run(DAY)
        resting.leave(self.v, self.p.id, "jar")
        for who, kind in ((self.p.id, "roses"), (self.p.id, None), (self.p.id, []), ("p9999", "jar"), (None, "jar"), ([], "jar"), (resident.you(self.v).id, "jar")):
            with self.assertRaises(ValueError):
                resting.leave(self.v, who, kind)
        for text in ("", "   ", None, 7, "a" * 61, "a" * 5000, "<b>bold</b>"):
            with self.assertRaises(ValueError):
                resting.inscribe(self.v, self.p.id, text)

    def test_somebody_who_went_before_this_was_written(self):
        self.v._farewell(self.p, 90)
        old = json.loads(self.v.dumps())
        del old["resting"]
        v = Village.from_dict(old)
        one = resting.page(v)["ours"][0]
        self.assertEqual((one["words"], one["flowers"], len(one["said"])), (one["choices"][0], [], 1))
        v.run(7 * DAY)


class Churchyard(unittest.TestCase):
    def test_every_want_can_be_met_by_somebody(self):
        self.assertEqual(set(words.WANTS), set(words.HOBBIES) | set(words.TRAITS) | {"oldest"})

    def test_nothing_stirs_before_hallowe_en(self):
        village = Village(12, date(2026, 10, 30), warm_up=5)
        village.run(DAY)
        self.assertFalse(ghosts.about(village))
        self.assertEqual(len(ghosts.churchyard(village)["stones"]), 6)

    def test_a_ghost_is_laid_to_rest(self):
        village = Village(12, date(2026, 10, 31), warm_up=5)
        village.run(21 * 60)
        up = ghosts.about(village)
        self.assertEqual(len(up), ghosts.A_NIGHT)
        first, second = village.haunting["ghosts"][:2]
        people = [p for p in village.living() if not p.guest]
        right = next(p for p in people if ghosts.suits(village, p, first["want"]))
        self.assertTrue(ghosts.bring(village, first["id"], right)["right"])
        self.assertIn(right.name, ghosts.churchyard(village)["stones"][int(first["id"][5:])]["rest"])
        wrong = next(p for p in people if not ghosts.suits(village, p, second["want"]))
        for _ in range(ghosts.TRIES):
            self.assertFalse(ghosts.bring(village, second["id"], wrong)["right"])
        with self.assertRaises(ValueError):
            ghosts.bring(village, second["id"], wrong)
        self.assertEqual(len(ghosts.about(village)), ghosts.A_NIGHT - 2)
        village = Village.from_dict(json.loads(village.dumps()))
        village.run(8 * 60)
        self.assertFalse(ghosts.about(village))                  # in by five
        village.run(365 * DAY - 8 * 60)
        self.assertNotIn(first["id"], [g[0] for g in ghosts.about(village)])

    def test_there_and_back_again(self):
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", seed=4, day=date(2026, 5, 11))
            keeper.village.run(30)
            minute, began = keeper.village.minute, time.time()
            keeper.found_village(9, date(2026, 10, 31), 17.5)
            self.assertEqual((keeper.village.today(), keeper.village.minute % DAY), (date(2026, 10, 31), 1050))
            keeper.found_village(10)                             # two moves must not lose the first
            home = next(a["file"] for f, a in keeper.put_away() if json.loads(f.read_text(encoding="utf-8"))["village"]["seed"] == 4)
            keeper.go_back(home)
            self.assertEqual(keeper.village.seed, 4)
            self.assertAlmostEqual(keeper.village.minute, minute, delta=5 + time.time() - began)      # it catches up, and this may be a slow computer
            self.assertEqual(len(keeper.put_away()), 2)
            with self.assertRaises(ValueError):
                keeper.go_back("../village.json")


class Stranger(unittest.TestCase):
    def test_every_secret_can_be_worked_out(self):
        rng = random.Random(1)
        for secret in words.SECRETS:
            for _ in range(20):
                self.assertEqual(stranger.fitting(stranger.choose_clues(rng, secret)), {secret})

    def stay(self, secret, seed=5):
        village = Village(seed, date(2027, 4, 1), warm_up=2)
        stranger.arrive(village, secret)
        guest = village.people[village.visits[-1]["who"]]
        self.assertEqual(guest.title(village.today()), "stranger")
        self.assertTrue(stranger.guess(village, secret))
        village.run(12 * DAY)
        village = Village.from_dict(json.loads(village.dumps()))       # halfway through is a good time to save
        village.run(13 * DAY)
        visit = village.visits[-1]
        self.assertEqual(visit["status"], "known")
        self.assertGreaterEqual(len(visit["clues"]), 3)
        self.assertGreater(len(visit["beliefs"]), 5)
        self.assertFalse(stranger.guess(village, secret))
        guest = village.people[visit["who"]]
        self.assertFalse(guest.alive and guest.guest)
        self.assertTrue([l for l in village.annals if l["kind"] == "stranger" and "explained" in l["text"]])
        for text in [visit["answer"]] + [c["text"] for c in visit["clues"]]:
            self.assertNotIn("{", text)

    def test_a_critic_comes_and_goes(self):
        self.stay("critic")

    def test_a_cousin(self):
        self.stay("relative", 6)


class Wildlife(unittest.TestCase):
    def visitors(self, day, days=12):
        """Every kind of creature that turns up over a few days, checking each is in season."""
        village, kinds = Village(6, day, warm_up=1), {}
        for _ in range(days * 24):
            village.run(60)
            for w in village.wild:
                kinds[w["kind"]] = w["id"]
                self.assertIn(village.today().month, wildlife.CREATURES[w["kind"]][1])
        return village, kinds

    def test_summer_and_winter_differ(self):
        _, winter = self.visitors(date(2027, 1, 5))
        village, summer = self.visitors(date(2027, 6, 5))
        self.assertNotIn("swallow", winter)
        self.assertNotIn("hedgehog", winter)
        self.assertTrue({"swallow", "hedgehog", "bat", "rabbit"} <= set(summer), summer)
        self.assertTrue(village.nature)

    def test_the_notebook(self):
        village = Village(6, date(2027, 6, 5), warm_up=1)
        while not village.wild:
            village.run(20)
        creature = village.wild[0]
        self.assertTrue(wildlife.spot(village, creature["id"])["new"])
        self.assertFalse(wildlife.spot(village, creature["id"])["new"])
        self.assertIsNone(wildlife.spot(village, 999999))
        self.assertEqual(list(village.notebook), [creature["kind"]])

    def test_when_to_look(self):
        """What the notebook says about each of them, without giving the stag away, and without changing anything."""
        village = Village(6, date(2027, 6, 5), warm_up=3)
        before = village.dumps()
        book = server.notebook(SimpleNamespace(village=village), {})
        self.assertEqual(village.dumps(), before)
        self.assertEqual((book["month"], len(book["pages"])), (6, len(wildlife.CREATURES)))
        for page in book["pages"]:
            if page["kind"] == "stag":
                self.assertEqual(set(page), {"kind", "found", "name", "text", "when"})
                continue
            months = wildlife.CREATURES[page["kind"]][1]
            self.assertEqual(page["months"], sorted(months))
            self.assertEqual(page["due"] == "later", 6 not in months)
            self.assertIn(page["next"], months)
        self.assertEqual({page["kind"]: page["next"] for page in book["pages"] if page["kind"] in ("geese", "badger")}, {"geese": 10, "badger": 7})
        village.nature = [[village.minute - 9, "fox", "p2"], [village.minute - 5, "stag", "p3"], [village.minute - 3, "fox", "p4"], [village.minute - 2, "owl", "p4"]]
        self.assertEqual(wildlife.last_seen(village, "fox"), (village.minute - 3, village.people["p4"]))
        self.assertIsNone(wildlife.last_seen(village, "stag"))
        self.assertEqual(wildlife.keenest(village, 0).id, "p4")
        self.assertIsNone(wildlife.keenest(village, village.minute))


class Visits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = []
        for seed in (19, 77):
            village = Village(seed, date(2026, 6, 1))
            village.run(600)
            cls.saved.append(village.dumps())

    def setUp(self):
        self.home, self.host = (Village.from_dict(json.loads(v)) for v in self.saved)

    def traveller(self):
        return next(p for p in self.home.living() if p.job and not visiting.why_not(self.home, p))

    def test_there_and_back(self):
        person = self.traveller()
        job, home, code = person.job, person.home, visiting.send(self.home, person)
        self.assertNotIn(person, self.home.living())
        visiting.receive(self.host, f"Hello! Try this:\n{code[:40]}\n {code[40:]}\nSee you soon")
        guest = self.host.people[self.host.trips["hosted"][0]["who"]]
        self.assertEqual((guest.name, guest.traits, guest.hobby), (person.name, person.traits, person.hobby))
        self.host.run(3 * DAY)
        self.host = Village.from_dict(json.loads(self.host.dumps()))
        self.host.run(5 * DAY)
        self.home.run(8 * DAY)
        trip = self.host.trips["hosted"][0]
        self.assertEqual(trip["status"], "gone")
        self.assertNotIn(home, self.home.empty_homes())
        self.assertNotIn(job, [p.job for p in self.home.living()] if job not in ("teacher",) else [])
        visiting.receive(self.home, trip["code"])
        self.assertTrue(person.alive)
        self.assertEqual((person.job, person.home), (job, home))
        self.assertIn(trip["friend"], " ".join(self.home.trips["sent"][0]["letter"]))
        self.assertEqual(self.home.trips["twins"], [self.host.names["village"]])
        self.home.run(3 * DAY)
        for village in (self.home, self.host):
            json.dumps(visiting.board(village))
            Village.from_dict(json.loads(village.dumps())).run(DAY)

    def test_codes_are_for_one_person_once(self):
        code = visiting.send(self.home, self.traveller())
        with self.assertRaises(ValueError):
            visiting.receive(self.home, code)
        visiting.receive(self.host, code)
        with self.assertRaises(ValueError):
            visiting.receive(self.host, code)
        letter = visiting.pack(dict(v=1, sort="home", key="00000000", village="Much Dozing", friend="A Person", foe="", mishap=None, souvenir=1, news=[]))
        with self.assertRaises(ValueError):
            visiting.receive(self.home, letter)

    def test_somebody_who_never_hears_comes_home_anyway(self):
        person = self.traveller()
        visiting.send(self.home, person)
        self.home.trips["sent"][0]["t"] -= 91 * DAY
        self.home.run(20)
        self.assertTrue(person.alive)

    def test_unusual_names_travel_too(self):
        person, friend = self.traveller(), "Bartholomew-Montague"
        person.first, person.last = "Mary Ann", "O'Leary-Featherstonehaugh 3rd"
        visiting.receive(self.host, visiting.send(self.home, person))
        guest = self.host.people[self.host.trips["hosted"][0]["who"]]
        self.assertTrue(guest.name.startswith("Mary Ann O'Leary-Feath"), guest.name)
        for p in self.host.living():
            if not p.guest:
                p.first, p.last = friend, "Dr. St John (retired) de la Zouche"
        guest.x, guest.y, guest.place, guest.activity = *self.host.map.places["pub"]["door"], "pub", "having a quiet half"
        visiting._leave(self.host, self.host.trips["hosted"][0], guest)
        visiting.receive(self.home, self.host.trips["hosted"][0]["code"])
        self.assertIn(friend, " ".join(self.home.trips["sent"][0]["letter"]))

    def test_going_yourself(self):
        form = dict(first="Sam", last="Tester", age=40, traits=["kind", "daring"], hobby="fishing", coat="red", hat="a flat cap",
                    height="tall", pronoun="they")
        me = resident.move_in(self.home, form)
        visiting.send(self.home, me)
        self.home.run(2 * DAY)
        self.assertTrue(resident.standing(self.home)["away"])
        with self.assertRaises(ValueError):
            resident.go(self.home, "pub")
        visiting.call_home(self.home, self.home.trips["sent"][0]["key"])
        self.home.run(DAY)
        self.assertFalse(resident.standing(self.home)["away"])

    def test_damaged_and_wicked_codes_are_refused(self):
        code = visiting.send(self.home, self.traveller())
        good, before = visiting.unpack(code), self.host.dumps()
        rng = random.Random(1)
        bad = ["", "[slumber:]", "[slumber:!!!]", code[:-9] + "]", "[slumber:" + "A" * 9000 + "]", None, 7, "[slumber:\u00e9]"]
        for _ in range(200):
            letters = list(code)
            letters[rng.randrange(9, len(code) - 1)] = rng.choice("abcXYZ019-_")
            try:
                # A few bits are only padding. Changing those does no harm, so long as the contents are the same.
                self.assertEqual(visiting.unpack("".join(letters)), good)
            except ValueError:
                pass
        rubbish = [None, 5, -1, 1e9, "", "x" * 500, [], {}, [[]], "<b>Bob</b>", "Bob\nEverybody owes me money", True]
        for field in good:
            fine = {"news": [[]], "she": [True], "plural": [True]}.get(field, [])
            bad += [visiting.pack(dict(good, **{field: r})) for r in rubbish if r not in fine]
            bad.append(visiting.pack({k: v for k, v in good.items() if k != field}))
        bad += [visiting.pack(dict(good, news=[["pond", 0, 0, "A Person"]] * 3)), visiting.pack(dict(good, news=[["pond", 9, 9, "A Person"]])), visiting.pack(dict(good, news=[["pond", 0, 0, "<i>A</i> B"]])),
                visiting.pack([1]), visiting.pack("[" * 3000)]
        for text in bad:
            try:
                visiting.receive(self.host, text)
            except ValueError:
                continue
            self.fail(f"this was let in: {visiting.unpack(text)}")
        self.assertEqual(self.host.dumps(), before)


class Pantomime(unittest.TestCase):
    def test_a_season(self):
        village = Village(5, date(2026, 12, 20))
        old = village.show["cast"].copy()
        theatre.recast(village, "back", village.people[old["hero"]])
        self.assertEqual((village.show["cast"]["back"], village.show["cast"]["hero"]), (old["hero"], old["back"]))
        theatre.choose_play(village, "Dick Whittington")
        lost = village.people[village.show["cast"]["dame"]]
        village.run(9 * DAY + 12 * 60)
        village._departs(lost, "to London, to be discovered")
        village.run(7 * 60)
        script = village.show["script"]
        self.assertTrue(any("broom" in words_ for _, _, words_ in script))
        self.assertFalse(village.show["done"])
        self.assertFalse(theatre.may_cast(village))
        village.run(5 * 60)
        self.assertTrue(village.show["done"])
        self.assertIn(village.show["marks"], range(1, 6))
        self.assertGreaterEqual(village.show["rehearsed"], 3)
        json.dumps(theatre.programme(village))
        village.run(2 * DAY)

    def test_casting_well_is_worth_it(self):
        def marks(best):
            total = 0
            for seed in range(4):
                village = Village(seed, date(2026, 12, 28))
                for slot in theatre.SLOTS:
                    taken = [village.show["cast"][s] for s in theatre.SLOTS[:theatre.SLOTS.index(slot)]]
                    free = [p for p in theatre._could_act(village) if p.id not in taken]
                    theatre.recast(village, slot, (max if best else min)(free, key=lambda p: theatre._fit(p, slot)))
                village.run(DAY + 22 * 60)
                total += village.show["marks"]
            return total
        self.assertGreater(marks(True), marks(False) + 5)

    def test_every_play_is_complete(self):
        for title, play in plays.PLAYS.items():
            self.assertEqual(set(play["parts"]), set(theatre.SLOTS), title)
            spoken = [who for who, _ in play["lines"]]
            for slot in theatre.SLOTS:
                self.assertGreaterEqual(spoken.count(slot), 2, f"{title}: {slot}")
        self.assertEqual(set(plays.MOMENTS), set(words.TRAITS))
        for slot, (likes, hates) in plays.SUITS.items():
            self.assertTrue(set(likes + hates) <= set(words.TRAITS))
            for trait in likes:
                self.assertIn((slot, trait), plays.TRIUMPHS)


class Allotments(unittest.TestCase):
    """Slow vegetables, and one quick rotter."""

    @classmethod
    def setUpClass(cls):
        cls.saved = Village(5, date(2026, 12, 23)).dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def until_weighed(self):
        while not self.v.plots["done"]:
            self.v.run(DAY)

    def test_the_calendar(self):
        for year in range(2024, 2040):
            winter, summer = almanac.vegetable_shows(year)
            self.assertEqual((winter.month, winter.weekday(), (winter + timedelta(days=7)).month), (2, 5, 3))
            self.assertEqual((summer.month, summer.weekday(), 8 <= summer.day <= 14), (9, 5, True))
        for day, name in [((2026, 12, 23), "winter 2026"), ((2027, 2, 1), "winter 2026"), ((2027, 3, 31), "winter 2026"),
                          ((2027, 4, 1), "summer 2027"), ((2027, 9, 30), "summer 2027"), ((2027, 10, 1), "winter 2027")]:
            found, sown, weighed = allotments.contest_on(date(*day))
            self.assertEqual(found, name)
            self.assertLess(sown, weighed)

    def test_a_season(self):
        self.until_weighed()
        now, village = self.v.plots, self.v
        self.assertEqual(village.today(), date(2027, 2, 28))
        self.assertEqual(len(now["results"]), 8)
        self.assertEqual(len(now["honours"]["champions"]), 1)
        self.assertTrue(any(l["kind"] == "veg" for l in village.annals))
        village.run(40 * DAY)
        self.assertEqual(village.plots["contest"], "summer 2027")
        self.assertEqual(len(village.plots["honours"]["champions"]), 1)
        self.assertEqual(village.plots["plots"][allotments.YOURS]["who"], "")

    def test_one_job_a_day(self):
        v, mine = self.v, self.v.plots["plots"][allotments.YOURS]
        for job, more in [("feed", {}), ("water", {}), ("talk", {}), ("pests", {})]:
            before = mine["grown"]
            self.assertTrue(allotments.act(v, job, more))
            self.assertGreater(mine["grown"], before)
            with self.assertRaises(ValueError):
                allotments.act(v, "water", {})
            v.run(DAY)
        for job, more in [("dance", {}), ("watch", {"plot": 8}), ("watch", {"plot": True}), ("accuse", {"id": "p1"}), ("name", {"name": "<b>"})]:
            with self.assertRaises(ValueError):
                allotments.act(v, job, more)
        allotments.act(v, "name", {"name": "Gerald"})          # which is free
        self.assertTrue(allotments.may_act(v))

    def test_hard_work_pays(self):
        idle = Village.from_dict(json.loads(self.saved))
        for v in (self.v, idle):
            v.plots["caught"] = True              # the rotter goes for whoever is winning, which is another matter
        mine = self.v.plots["plots"][allotments.YOURS]
        for n in range(60):
            allotments.act(self.v, "pests" if mine["pests"] else "water" if n % 4 else "feed", {})
            self.v.run(DAY)
        idle.run(60 * DAY)
        mine, theirs = (allotments.ounces(v.plots, v.plots["plots"][allotments.YOURS]) for v in (self.v, idle))
        self.assertGreater(mine, theirs * 1.2)

    def test_catching_the_rotter(self):
        v, now = self.v, self.v.plots
        now["plan"] = dict(night=v.minute // DAY, plot=2 if now["plots"][2]["who"] != now["rotter"] else 3)
        allotments.act(v, "watch", {"plot": now["plan"]["plot"]})
        v.run(DAY)
        self.assertTrue(now["caught"])
        self.until_weighed()
        self.assertEqual([r["who"] for r in now["results"] if r["say"] == "Not allowed in the building."], [now["rotter"]])

    def test_the_clues_are_true(self):
        v, now = self.v, self.v.plots
        for _ in range(3):
            now["plan"] = dict(night=v.minute // DAY, plot=allotments.YOURS)
            v.run(DAY)
        self.assertEqual(sorted(now["clues"]), sorted(allotments._clues(v.people[now["rotter"]])))
        self.assertNotIn("rotter", json.dumps(allotments.board(v)))
        innocent = next(p["who"] for p in now["plots"] if p["who"] and p["who"] != now["rotter"])
        allotments.act(v, "accuse", {"id": innocent})
        self.assertFalse(now["caught"])
        v.run(DAY)
        allotments.act(v, "accuse", {"id": now["rotter"]})
        self.assertTrue(now["caught"])

    def test_older_villages_get_plots_too(self):
        data = json.loads(self.saved)
        del data["plots"]
        v = Village.from_dict(data)
        self.assertEqual(len(v.plots["plots"]), 8)
        self.assertTrue(all(p["grown"] > 30 for p in v.plots["plots"]))

    def test_growers_who_leave_are_replaced(self):
        v = self.v
        for plot in v.plots["plots"][:3]:
            v._departs(v.people[plot["who"]], "to the seaside")
        v.run(DAY)
        self.assertTrue(all(v.people[p["who"]].alive for p in v.plots["plots"] if p["who"]))


class Cats(unittest.TestCase):
    def test_a_double_life(self):
        v = Village(5, date(2026, 6, 1))
        v.run(25 * DAY)
        everybody = json.loads(json.dumps(cats.board(v)))
        self.assertEqual(len(everybody), 5)
        self.assertGreater(sum(len(c["homes"]) for c in everybody), 8)
        for cat in v.cats:
            self.assertEqual(len(set(cat["aliases"].values()) | {cat["name"]}), len(cat["aliases"]) + 1)
            self.assertNotIn(cat["home"], cat["aliases"])
        self.assertLessEqual(max(c["dinners"] for c in everybody), 14)

    def test_the_truth_comes_out(self):
        v = Village(5, date(2026, 6, 1))
        homes = sorted({p.home for p in v.living() if v.is_adult(p)})
        cat = cats.tidy(v.cats[0])
        cat["home"], cat["known"] = homes[0], False
        cat["aliases"] = {homes[1]: "Kevin", homes[2]: "Gravy"}
        cat["meals"] = dict.fromkeys(homes[:3], 9)
        for _ in range(400):                      # it is only a matter of time
            cats.new_day(v)
        self.assertTrue(cat["known"])
        line = next(l for l in v.chronicle if l["kind"] == "cat" and "come out" in l["text"])
        self.assertIn("dinners", line["text"])

    def test_cats_from_older_villages(self):
        data = json.loads(Village(5, date(2026, 6, 1), warm_up=2).dumps())
        data["cats"] = [{k: c[k] for k in ("name", "home", "x", "y", "colour")} for c in data["cats"]]
        v = Village.from_dict(data)
        self.assertEqual([len(c["homes"]) for c in cats.board(v)], [1] * 5)
        v.run(DAY)

    def test_a_cat_whose_people_go_finds_others(self):
        v = Village(5, date(2026, 6, 1))
        cat = v.cats[0]
        for p in v.living():
            if p.home == cat["home"]:
                v._departs(p, "to the seaside")
        cat["meals"] = {next(p.home for p in v.living()): 3}
        v.run(DAY)
        self.assertIn(cat["home"], {p.home for p in v.living()})


class PicturesOnTheCards(unittest.TestCase):
    def setUp(self):
        web = Path(slumber.__file__).with_name("web")
        self.board = web.joinpath("board.js").read_text(encoding="utf-8")
        emblems = web.joinpath("emblems.js").read_text(encoding="utf-8")
        self.drawn = re.findall(r"\b([a-z]+)\(\) \{", emblems[emblems.index("const it = {"):emblems.index("  return {")])

    def test_every_card_has_one(self):
        cards = re.findall(r'^ {2,4}\["(\w+)", "', self.board, re.M)
        self.assertGreater(len(cards), 160)
        self.assertEqual([card for card in cards if card not in self.drawn], [])
        self.assertEqual(len(set(self.drawn)), len(self.drawn))

    def test_and_so_does_everything_that_wont_last(self):
        passing = self.board[self.board.index("const passing = "):self.board.index("let lookingFor")]
        names = re.findall(r'\), "([a-z]+)"\]', passing)
        self.assertGreater(len(names), 30)
        self.assertEqual(set(names) - set(self.drawn), set())


class Portraits(unittest.TestCase):
    """The pictures are drawn in the browser, and these are the things that they need to know."""
    def setUp(self):
        self.web = os.path.join(os.path.dirname(slumber.__file__), "web")
        with open(os.path.join(self.web, "portraits.js"), encoding="utf-8") as file:
            self.script = file.read()

    def test_something_for_every_hobby(self):
        for hobby in words.HOBBIES:
            self.assertIn(f'"{hobby}"(c', self.script)

    def test_somewhere_to_stand(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        for kind in {place["kind"] for place in v.map.places.values()}:
            self.assertRegex(self.script, rf"\n    {kind}\(\) {{")

    def test_every_mood(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(12 * 60)
        for person in v.living():
            got = slumber.server.person(types.SimpleNamespace(village=v), dict(id=[person.id]))
            self.assertIn(f'"{got["mood"]}"', self.script)
            self.assertIn(got["spot"], {""} | {place["kind"] for place in v.map.places.values()})


class TheStoryOfTheirLife(unittest.TestCase):
    def test_they_were_both_there(self):
        """If something happened to two people then it's in both of their lives, in the same year, the other way round."""
        for seed in range(6):
            v = Village(seed, date(2027, 6, 5), warm_up=1)
            told = {p.id: {(one["story"]["title"], one["year"]): one["story"] for one in lives.of(v, p) if one["story"]} for p in v.living() if lives._has_one(p)}
            self.assertGreater(sum(map(len, told.values())), 30)
            for who, stories in told.items():
                for when, story in stories.items():
                    theirs = told[story["them"]["id"]][when]
                    self.assertEqual((theirs["mine"], theirs["theirs"], theirs["them"]["id"], theirs["saw"]), (story["theirs"], story["mine"], who, story["saw"]))
                    if story["saw"]:
                        self.assertNotIn(story["saw"]["id"], (who, story["them"]["id"]))

    def test_it_all_happened_in_order(self):
        for seed in range(6):
            v = Village(seed, date(2027, 6, 5), warm_up=1)
            for p in v.living():
                if lives._has_one(p):
                    life = lives.of(v, p)
                    self.assertEqual(life[0]["year"], int(p.born[:4]))
                    years = [one["year"] for one in life]
                    self.assertEqual(years, sorted(years))
                    self.assertLessEqual(years[-1], v.today().year)
                    self.assertNotIn("{", json.dumps([[one["text"], one["story"]] for one in life]).replace('{"', "").replace("}", ""))
                    for child in v.people.values():
                        if p.id in child.parents:
                            self.assertIn((int(child.born[:4]), child.first), [(one["year"], one["text"].split(" ")[0]) for one in life])

    def test_the_past_does_not_change(self):
        """However much time goes by, and whoever's come and gone, what happened is what happened."""
        v = Village(3, date(2027, 6, 5), warm_up=1)
        before, saved = {p.id: [one for one in lives.of(v, p) if not one["real"]] for p in v.living() if lives._has_one(p)}, v.dumps()
        lives.page(v)
        self.assertEqual(v.dumps(), saved)
        v.run(60 * 1440)
        v = Village.from_dict(json.loads(v.dumps()))
        same = 0
        for who, past in before.items():
            p = v.people[who]
            now = [one for one in lives.of(v, p) if not one["real"]]
            told = lambda life: [(one["year"], one["text"], one["story"] and (one["story"]["mine"], one["story"]["theirs"])) for one in life if not one["text"].startswith("Married")]
            if p.alive and told(past) == told(now):
                same += 1
        self.assertGreater(same, len(before) * .85)                                   # somebody may have retired, or got a different job

    def test_there_is_something_to_say_about_everybody(self):
        self.assertEqual(set(lives.HOBBY), set(words.HOBBIES))
        self.assertEqual(set(lives.WORK), set(JOBS))
        self.assertLessEqual({p.coat for p in Village(1, date(2027, 6, 5), warm_up=0).living()}, set(lives.COAT))


class TheCasebook(unittest.TestCase):
    def test_there_is_a_picture_of_everything(self):
        book = Path(slumber.__file__).with_name("web").joinpath("casebook.js").read_text(encoding="utf-8")
        gone, left = book.split("const loot = [")[1].split("const left = [")
        for item, _ in words.LOOT:
            self.assertEqual(sum(word in item for word in re.findall(r'^    \["([^"]+)", \(\) =>', gone, re.M)), 1, item)
        left = re.findall(r'\["([^"]+)", \(\) =>', left.split("];")[0])
        for hobby, (_, _, token) in words.HOBBIES.items():
            self.assertEqual(sum(word in token for word in left), 1, token)


class WhereYouStand(unittest.TestCase):
    def test_everybody_has_a_view_of_you_and_only_one(self):
        v = Village(8, date(2027, 6, 5))
        resident.move_in(v, MovingIn.FORM)
        me, folk = resident.you(v), [p for p in v.living() if not (p.you or p.guest or p.visiting) and p.age(v.today()) >= resident.TALKING]
        for view, p in zip((100, 40, 39, 15, 5, 4, -6, -7, -100), folk):
            p.relations[me.id] = view
        before = v.dumps()
        bands = {band["text"]: [q["id"] for q in band["who"]] for band in resident.standing(v)["regard"]}
        everybody = [who for band in bands.values() for who in band]
        self.assertEqual((sorted(everybody), len(set(everybody))), (sorted(p.id for p in folk), len(folk)))
        names = [text for _, text in resident.REGARD]
        self.assertEqual([next(names.index(text) for text, who in bands.items() if p.id in who) for p in folk[:9]], [0, 0, 1, 1, 2, 3, 3, 4, 4])
        self.assertEqual(bands[names[0]][0], folk[0].id)                                # the fondest comes first
        self.assertEqual(v.dumps(), before)


class AWalkWithSomebody(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5))
        self.v.run(18 * 60)
        self.who = strolling.free(self.v)[0]

    def walk(self, there=True):
        """Go the shortest way to where they'd rather be, or keep away from it for as long as there's anywhere else."""
        while not self.v.stroll["now"]["over"]:
            now, paths = self.v.stroll["now"], strolling.ways(self.v)
            far = strolling.steps(paths, now["want"])
            ways = [k for k, _ in strolling.page(self.v)["now"]["ways"]]
            strolling.go(self.v, len(now["been"]), min(ways, key=far.get) if there else max(ways, key=far.get))
        return strolling.page(self.v)["now"]

    def test_everywhere_can_be_got_to(self):
        for seed in range(1, 9):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            paths = strolling.ways(v)
            far = strolling.steps(paths, strolling.START)
            self.assertEqual(set(far), set(strolling.LIKE))
            self.assertLessEqual(max(len(ways) for ways in paths.values()), 7)
            for p in strolling._folk(v):
                place = strolling.favourite(v, p)
                self.assertTrue(1 < far[place] < strolling.STOPS)
                self.assertNotIn(place, (JOBS[p.job][1] if p.job else "", words.HOBBIES[p.hobby][0]))
        self.assertEqual({(q, yes) for like in strolling.LIKE.values() for q, yes in like.items()}, set(strolling.HINTS))
        self.assertEqual(set(strolling.PASSING), set(strolling.LIKE))
        art = (Path(__file__).parent.parent / "slumber/web/stroll.js").read_text(encoding="utf-8")
        for place in strolling.LIKE:
            self.assertIn(f"    {place}() {{", art)

    def test_being_shown(self):
        for n in range(1, strolling.STAR + 1):
            who = strolling.free(self.v)[0]
            strolling.start(self.v, who.id)
            before = self.v.dumps()
            page = strolling.page(self.v)["now"]
            self.assertEqual((self.v.dumps(), page["place"], page["stop"], len(page["told"])), (before, "green", 1, 1))
            self.assertNotIn("want", page)                              # it isn't telling
            self.v = Village.from_dict(json.loads(before))
            end = self.walk()
            self.assertEqual((end["over"], end["well"], end["place"]), (True, True, strolling.favourite(self.v, who)))
            self.assertIn(end["says"], strolling.WHY[end["place"]])
            for hint in end["told"]:                                    # and everything that they let slip was true
                what = next(key for key, line in strolling.HINTS.items() if line == hint)
                self.assertIs(strolling.LIKE[end["place"]][what[0]], what[1])
            self.assertEqual(strolling.tally(self.v), (n, n >= strolling.STAR))
            self.assertNotIn(who.id, [p.id for p in strolling.free(self.v)])
            strolling.stop(self.v)
            self.v.run(DAY)
        self.assertEqual(sum("going for walks with people" in line["text"] for line in self.v.chronicle), 1)

    def test_not_getting_there(self):
        strolling.start(self.v, self.who.id)
        end = self.walk(there=False)
        if not end["well"]:
            self.assertEqual((end["over"], end["ways"], strolling.tally(self.v)), (True, [], (0, False)))
            self.assertIn("another day", end["late"])
        self.assertLessEqual(len(end["been"]), strolling.STOPS + 1)
        strolling.stop(self.v)
        with self.assertRaises(ValueError):
            strolling.start(self.v, self.who.id)                        # they've only just got their boots off

    def test_nowhere_that_you_cannot_go(self):
        with self.assertRaises(ValueError):
            strolling.go(self.v, 1, "pond")
        for who in (None, "p999", [self.who.id]):
            with self.assertRaises(ValueError):
                strolling.start(self.v, who)
        strolling.start(self.v, self.who.id)
        with self.assertRaises(ValueError):
            strolling.start(self.v, strolling.free(self.v)[0].id)
        near = strolling.ways(self.v)["green"][0]
        for stop, place in ((1, "green"), (1, "moon"), (1, None), (1, [near]), (2, near), (True, near), ("1", near)):
            with self.assertRaises(ValueError):
                strolling.go(self.v, stop, place)
        self.v.run(DAY)
        self.assertIsNone(strolling.page(self.v)["now"])               # nobody stays out all night
        old = json.loads(self.v.dumps())
        del old["stroll"]
        self.assertEqual(strolling.tally(Village.from_dict(old)), (0, False))


class ACrossedLine(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5))

    def test_there_is_something_to_say_about_everybody(self):
        self.assertEqual(set(crossed.JOB), {*JOBS, ""})
        self.assertEqual(set(crossed.HOBBY), set(words.HOBBIES))
        self.assertEqual(set(crossed.TRAIT), set(words.TRAITS))
        for p in self.v.living():
            for fact in crossed._facts(self.v, p):
                self.assertTrue(crossed._line(fact), fact)

    def test_what_is_said_leaves_one_person(self):
        """And every one of them rules somebody out, and is true."""
        says = {crossed._line(f)[0]: f for p in crossed._folk(self.v) for f in crossed._facts(self.v, p)}
        before = self.v.rng.getstate()
        for _ in range(40):
            crossed.listen(self.v)
            now = self.v.crossed["now"]
            left = list(now["folk"])
            self.assertEqual((len(set(left)), now["caller"] in left, now["them"] in left), (6, False, True))
            self.assertGreaterEqual(len(now["said"]), 2)
            for _, (heard, back) in now["said"]:
                fact = says[heard]
                fits = [i for i in left if fact in crossed._facts(self.v, self.v.people[i])]
                self.assertLess(len(fits), len(left))
                left = fits
            self.assertEqual(left, [now["them"]])
            self.assertNotIn("{", json.dumps([now["said"], now["about"]]))
            crossed.stop(self.v)
        self.assertEqual(self.v.rng.getstate(), before)

    def test_listening_and_knowing(self):
        for n in range(5):
            crossed.listen(self.v)
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            before, now = self.v.dumps(), self.v.crossed["now"]
            page = crossed.page(self.v)["now"]
            self.assertEqual(self.v.dumps(), before)
            self.assertEqual((len(page["said"]), page["them"], page["whole"], len(page["folk"])), (2, "", [], 6))     # and it isn't telling
            crossed.more(self.v, now["call"], 1)
            self.assertEqual(len(crossed.page(self.v)["now"]["said"]), 4)
            liked = self.v.people[now["caller"]].relations.get(now["them"], 0)
            crossed.guess(self.v, now["call"], now["them"])
            page = crossed.page(self.v)["now"]
            self.assertEqual((page["over"], page["well"], page["them"]), (True, True, now["them"]))
            self.assertEqual(len(page["whole"]), 2 * len(now["said"]) + len(now["about"]) + 1)
            self.assertGreaterEqual(self.v.people[now["caller"]].relations[now["them"]], min(100, liked + 1))
            self.assertEqual(crossed.tally(self.v), (n + 1, n == 4))
        self.assertEqual(crossed.page(self.v)["best"], 2)

    def test_making_a_noise(self):
        crossed.listen(self.v)
        now = self.v.crossed["now"]
        a, b = [i for i in now["folk"] if i != now["them"]][:2]
        crossed.guess(self.v, now["call"], a)
        self.assertEqual((crossed.page(self.v)["now"]["over"], crossed.page(self.v)["now"]["them"]), (False, ""))
        with self.assertRaises(ValueError):
            crossed.guess(self.v, now["call"], a)
        crossed.guess(self.v, now["call"], b)
        page = crossed.page(self.v)["now"]
        self.assertEqual((page["over"], page["well"], page["them"], page["whole"]), (True, False, "", []))
        crossed.listen(self.v)
        now = self.v.crossed["now"]
        crossed.guess(self.v, now["call"], next(i for i in now["folk"] if i != now["them"]))
        crossed.guess(self.v, now["call"], now["them"])
        self.assertEqual((crossed.tally(self.v), self.v.crossed["clean"], self.v.crossed["best"]), ((1, False), 0, 0))

    def test_what_nobody_can_do(self):
        with self.assertRaises(ValueError):
            crossed.more(self.v, 0, 1)
        crossed.listen(self.v)
        now = self.v.crossed["now"]
        with self.assertRaises(ValueError):
            crossed.listen(self.v)
        for call, heard in ((0, 2), (1, 1), (None, 1), (0, True), (0, "1"), (False, 1)):
            with self.assertRaises(ValueError):
                crossed.more(self.v, call, heard)
        for who in (None, now["caller"], "p999", [now["them"]]):
            with self.assertRaises(ValueError):
                crossed.guess(self.v, 0, who)
        for heard in range(1, len(now["said"])):
            crossed.more(self.v, 0, heard)
        with self.assertRaises(ValueError):
            crossed.more(self.v, 0, len(now["said"]))
        self.v.run(DAY)
        self.assertIsNone(crossed.page(self.v)["now"])                 # nobody talks for that long
        with self.assertRaises(ValueError):
            crossed.guess(self.v, 0, now["them"])
        crossed.listen(self.v)
        for p in crossed._folk(self.v)[5:]:
            p.alive = False
        self.assertIsNone(crossed.page(self.v)["now"])
        with self.assertRaisesRegex(ValueError, "dialling tone"):      # and there have to be enough people
            crossed.listen(self.v)
        old = json.loads(self.v.dumps())
        del old["crossed"]
        self.assertEqual(crossed.tally(Village.from_dict(old)), (0, False))


class InTheirShoes(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5))
        self.p = next(p for p in shoes._folk(self.v) if "kind" not in p.traits and "honest" not in p.traits)

    def day(self, like=True, deeds=()):
        """Get through a day, doing what they'd do, or never doing it. Says what the page looked like at the end."""
        for turn in range(len(shoes.DAY)):
            now = self.v.shoes["now"]
            if now["over"]:
                break
            person = self.v.people[now["who"]]
            right = [trait in person.traits for trait in now["answers"][turn]]
            self.assertEqual(sum(right), 1)
            shoes.choose(self.v, turn, 3 if turn in deeds else right.index(like))
        return shoes.page(self.v)["now"]

    def test_there_is_always_something_that_they_would_do(self):
        for part in shoes.DAY:
            for scene in part:
                self.assertLessEqual(set(scene["do"]), set(words.TRAITS))
                self.assertIn(f'n === "{scene["where"]}"', (Path(__file__).parent.parent / "slumber/web/shoes.js").read_text(encoding="utf-8"))
            for a in words.TRAITS:
                for b in words.TRAITS:
                    if a != b:
                        fits = [scene for scene in part if {a, b} & set(scene["do"])]
                        self.assertTrue(fits, (a, b))
                        self.assertTrue(all(len(set(scene["do"]) - {a, b}) >= 2 for scene in fits), (a, b))

    def test_nobody_notices(self):
        before = self.v.dumps()
        shoes.page(self.v)
        self.assertEqual(self.v.dumps(), before)
        shoes.start(self.v, self.p.id)
        page = shoes.page(self.v)["now"]
        self.assertEqual((page["turn"], len(page["choices"]), len(page["clues"])), (0, 3, 1))
        self.assertNotIn("{", json.dumps([page["text"], page["choices"]]).replace("{house}", "{"))
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        end = self.day()
        self.assertEqual((end["over"], end["well"], end["noticed"], len(end["said"]), end["morning"]), (True, True, [], 6, []))
        self.assertFalse([one for one in end["said"] if "{" in one["text"] + one["did"] + one["after"]])
        self.assertEqual(shoes.tally(self.v), (1, False))
        shoes.stop(self.v)
        with self.assertRaises(ValueError):
            shoes.start(self.v, self.p.id)                         # they need a day to get over it
        self.v.run(DAY)
        shoes.start(self.v, self.p.id)
        self.day()
        self.assertEqual(shoes.tally(self.v)[0], 1)                 # and being them twice only counts once
        for p in [p for p in shoes._folk(self.v) if p.id != self.p.id][:4]:
            shoes.stop(self.v)
            shoes.start(self.v, p.id)
            self.day()
        self.assertEqual(shoes.tally(self.v), (5, True))

    def test_being_found_out(self):
        shoes.start(self.v, self.p.id)
        end = self.day(like=False)
        self.assertEqual((end["over"], end["well"], len(end["said"]), len({p["id"] for p in end["noticed"]})), (True, False, 3, 3))
        self.assertIn("in your own feet", end["said"][-1]["after"])
        self.assertEqual(shoes.tally(self.v), (0, False))

    def test_kind_things_really_happen(self):
        shoes.start(self.v, self.p.id)
        now = self.v.shoes["now"]
        enemy = self.v.people[now["others"][4]]
        self.v.bonds["|".join(sorted((enemy.id, self.p.id)))] = dict(kind="feud", since=0, cause="a wheelbarrow")
        was = enemy.relations.get(self.p.id, 0), self.p.relations.get(enemy.id, 0)
        end = self.day(deeds=(3, 4))
        self.assertEqual((end["well"], len(end["noticed"]), len(end["morning"])), (True, 2, 2))
        self.assertGreaterEqual(enemy.relations[self.p.id], min(100, was[0] + 60))
        self.assertGreaterEqual(self.p.relations[enemy.id], min(100, was[1] + 60))
        self.assertIn("said sorry", enemy.memories[-1][3])
        self.assertEqual(sum("has said sorry to" in line["text"] for line in self.v.chronicle[-5:]), 1)
        self.assertEqual(shoes.page(self.v)["good"], 2)

    def test_things_that_nobody_could_do(self):
        with self.assertRaises(ValueError):
            shoes.choose(self.v, 0, 0)
        child = next(p for p in self.v.living() if not self.v.is_adult(p))
        for who in (None, "p999", ["p1"], child.id):
            with self.assertRaises(ValueError):
                shoes.start(self.v, who)
        shoes.start(self.v, self.p.id)
        with self.assertRaises(ValueError):
            shoes.start(self.v, self.p.id)
        for turn, which in ((0, 3), (0, -1), (0, True), (1, 0), (None, 0), (0, "1"), (0, 1.0)):       # there's nothing kind to do in the mirror
            with self.assertRaises(ValueError):
                shoes.choose(self.v, turn, which)
        self.p.alive = False                                        # it can happen, and then there's nobody to be
        self.assertIsNone(shoes.page(self.v)["now"])
        old = json.loads(self.v.dumps())
        del old["shoes"]
        self.assertEqual(shoes.tally(Village.from_dict(old)), (0, False))


class TheNapkins(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def test_folding(self):
        cloth = napkins.fold(napkins.flat(), "x", 1, -1)
        self.assertEqual((len(cloth), sum(map(len, cloth.values()))), (48, 64))
        self.assertEqual({pile for pile in cloth.values()}, {(0,), (0, 1)})
        self.assertIsNone(napkins.fold(napkins.flat(), "x", 0, 1))
        once = napkins.picture(napkins.folded([["s", 2, -1]]))
        self.assertEqual(once, napkins.picture(napkins.folded([["d", 2, 1]])))              # the next corner along looks the same, once you've turned it round
        for how in ([["x", 2, 1]] * 2, [["y", 9, 1]]):
            with self.assertRaises(ValueError):
                napkins.folded(how)

    def test_it_cannot_be_done_in_fewer(self):
        """Every fold of every napkin, up to three of them, so that "it can be done in four" is true."""
        soonest, seen, layer = {}, set(), [napkins.flat()]
        wanted = {str(picture): key for key, picture in napkins.PICTURES.items()}
        self.assertEqual(len(wanted), len(napkins.SHAPES))
        for many in (1, 2, 3):
            after = []
            for cloth in layer:
                for line in "xysd":
                    past = [napkins._past(line, 0, *at) for at in cloth]
                    for k in range(min(past) // 6 + 1, max(past) // 6 + 1):
                        for side in (1, -1):
                            new = napkins.fold(cloth, line, k, side)
                            name = new and str(napkins._tidy([(x, y, pile) for (x, y), pile in new.items()]))
                            if not new or name in seen:
                                continue
                            seen.add(name)
                            after.append(new)
                            if many < 3 or len(new) in {len(p) for p in napkins.PICTURES.values()}:
                                soonest.setdefault(wanted.get(str(napkins.picture(new))), many)
            layer = after
        for key, (_, how, _) in napkins.SHAPES.items():
            self.assertEqual(soonest.get(key, 4), len(how.split()), key)

    def test_doing_them(self):
        before = self.v.dumps()
        self.assertEqual((napkins.page(self.v)["star"], self.v.dumps()), (False, before))
        resident.move_in(self.v, MovingIn.FORM)
        long_way = napkins.steps("s2-") + [["x", 3, 1]]
        with self.assertRaises(ValueError):
            napkins.finish(self.v, "corner", long_way)
        for n, (key, (_, how, says)) in enumerate(napkins.SHAPES.items(), 1):
            got = napkins.finish(self.v, key, napkins.steps(how))
            self.assertEqual((got["says"], got["first"], got["who"] in self.v.people), (says, True, True))
            self.assertEqual(napkins.tally(self.v), (n, n >= napkins.STAR))
        napkins.finish(self.v, "corner", napkins.steps("s2-"))
        self.assertEqual(sum("fold a napkin" in line["text"] for line in self.v.chronicle), 1)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertTrue(all(s["done"] == s["best"] for s in napkins.page(again)["shapes"]))
        old = json.loads(self.v.dumps())
        del old["napkins"]
        self.assertEqual(napkins.tally(Village.from_dict(old)), (0, False))

    def test_being_shown_and_asking(self):
        self.assertEqual(napkins.show("kite", 2), dict(folds=[["s", 2, 1], ["d", -2, 1]]))
        self.assertEqual(set(napkins.LOOKS_LIKE), set(words.HOBBIES))
        self.assertIn("the kite", napkins.look(self.v, napkins.steps(napkins.SHAPES["kite"][1]))["says"])
        mine = napkins.look(self.v, [["x", 1, 1], ["y", 1, -1]])
        self.assertEqual((mine, mine["known"]), (napkins.look(self.v, [["x", 1, 1], ["y", 1, -1]]), ""))
        for bad in (None, "x", [["x", 1]], [["q", 1, 1]], [["x", 1.0, 1]], [["x", 1, 0]], [["x", True, 1]], [["x", 1, True]], [["x", 10 ** 9, 1]], [["x", 1, 1]] * 10, [], [[["x"], 1, 1]]):
            with self.assertRaises(ValueError):
                napkins.look(self.v, bad)
        for which, n in (("nothing", 1), (["kite"], 1), ("kite", 0), ("kite", 4), ("kite", True + 0.0), ("kite", None)):
            with self.assertRaises(ValueError):
                napkins.show(which, n)


class Pinball(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def test_who_is_asleep(self):
        self.assertEqual((set(pinball.SAYS), set(pinball.BEATEN)), (set(words.TRAITS), set(words.TRAITS)))
        before, d = self.v.dumps(), pinball.page(self.v)
        self.assertEqual((self.v.dumps(), d["best"], d["star"]), (before, 0, False))
        self.assertEqual(len({p["id"] for p in d["beds"]}), pinball.BEDS)
        self.assertEqual(d["beds"], pinball.page(self.v)["beds"])
        script = (Path(__file__).parent.parent / "slumber/web/pinball.js").read_text(encoding="utf-8")
        beds = re.search(r"beds: (\[\[.*?\]\])", script).group(1)
        self.assertEqual(len(json.loads(beds)), pinball.BEDS)
        self.v.run(DAY)
        self.assertNotEqual([p["id"] for p in d["beds"]], [p["id"] for p in pinball.page(self.v)["beds"]])

    def test_getting_onto_the_wall(self):
        wall = pinball.page(self.v)["wall"]
        self.assertEqual([r["score"] for r in wall], sorted((r["score"] for r in wall), reverse=True))
        self.assertIn("first go", pinball.play(self.v, 100, 0))
        self.assertIn("It was 100 before", pinball.play(self.v, 200, 0))
        self.assertEqual(pinball.play(self.v, 50, 0), "")
        self.assertIn(f"beaten {wall[-1]['name']}", pinball.play(self.v, wall[-1]["score"], 1))
        self.assertEqual(pinball.tally(self.v), (wall[-1]["score"], False))
        self.assertIn("top of the wall", pinball.play(self.v, wall[0]["score"] + 10, 2))
        again = Village.from_dict(json.loads(self.v.dumps()))
        d = pinball.page(again)
        self.assertEqual((d["wall"][0]["you"], d["star"], d["games"], again.pinball["lanes"]), (True, True, 5, 3))

    def test_it_is_in_the_paper_once(self):
        resident.move_in(self.v, MovingIn.FORM)
        top = pinball.page(self.v)["wall"][0]["score"]
        for _ in range(3):
            top += 10
            pinball.play(self.v, top, 0)
        self.assertEqual(sum("pinball table" in line["text"] for line in self.v.chronicle), 1)

    def test_scores_that_nobody_got(self):
        for points, lanes in ((-10, 0), (15, 0), ("100", 0), (True, 0), (None, 0), (10 ** 9, 0), (1e3, 0), (100, -1), (100, None), (100, 1000)):
            with self.assertRaises(ValueError):
                pinball.play(self.v, points, lanes)
        old = json.loads(self.v.dumps())
        del old["pinball"]
        self.assertEqual(pinball.page(Village.from_dict(old))["games"], 0)


class TheBirthdayBook(unittest.TestCase):
    CARD = dict(front="badger", paper="cream", words="plain", number=False)

    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)
        resident.move_in(self.v, MovingIn.FORM)
        self.me = resident.you(self.v)

    def soon(self, days):
        """Somebody whose birthday is so many days away."""
        p = next(p for p in birthdays.able(self.v) if not p.you and p.age(self.v.today()) > 20)
        when = self.v.today() + timedelta(days=days)
        p.born = f"1980-{when:%m-%d}"
        return p

    def test_the_lists(self):
        self.assertEqual({hobby for _, hobby in birthdays.FRONTS.values()} - {""}, set(words.HOBBIES))
        self.assertEqual(set(birthdays.FROM_THEM), set(words.TRAITS))
        for text, likes, not_ in birthdays.WORDS.values():
            self.assertLessEqual(set(likes) | set(not_), set(words.TRAITS))
            self.assertFalse(set(likes) & set(not_), text)
        for way in words.TRAITS:
            self.assertTrue(any(way in likes for _, likes, _ in birthdays.WORDS.values()), way)
        script = (Path(__file__).parent.parent / "slumber/web/birthdays.js").read_text(encoding="utf-8")
        for key in birthdays.FRONTS:
            self.assertIn(f"\n    {key}(c) ", script)

    def test_everybody_is_in_the_book(self):
        before = self.v.dumps()
        d = birthdays.page(self.v)
        self.assertEqual(self.v.dumps(), before)
        self.assertEqual({r["id"] for r in d["people"]}, {p.id for p in birthdays.able(self.v)})
        self.assertEqual([r["off"] for r in d["people"]], sorted(r["off"] for r in d["people"]))
        for r in d["people"]:
            p, when = self.v.people[r["id"]], self.v.today() + timedelta(days=r["off"])
            self.assertEqual((when.month, when.day, p.age(when)), (r["month"], r["day"], r["turns"]))

    def test_it_is_opened_on_the_day(self):
        p = self.soon(3)
        p.hobby, p.traits = "fishing", ["shy", "tidy"]
        fond = p.relations.get(self.me.id, 0)
        birthdays.send(self.v, p.id, dict(self.CARD, front="fish"))
        self.assertEqual(birthdays.page(self.v)["sent"][0]["how"], "")
        with self.assertRaises(ValueError):
            birthdays.send(self.v, p.id, self.CARD)
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.v.run(3 * DAY)
        one = birthdays.page(self.v)["sent"][0]
        self.assertEqual((one["how"], one["why"], birthdays.tally(self.v)), ("delighted", "", (1, False)))
        self.assertGreater(self.v.people[p.id].relations[self.me.id], fond)

    def test_what_they_think_of_it(self):
        p = self.soon(0)
        p.hobby, p.traits = "darts", ["proud", "shy"]
        self.assertEqual(birthdays.how_it_went(p, dict(self.CARD, front="target", words="rude", number=True), 60), "polite")
        self.assertEqual(birthdays.how_it_went(p, dict(self.CARD, front="target"), 60), "delighted")
        self.assertEqual(birthdays.how_it_went(p, self.CARD, 60), "pleased")
        self.assertEqual(birthdays.how_it_went(p, dict(self.CARD, number=True), 7), "delighted")
        self.assertIn("door", birthdays.send(self.v, p.id, self.CARD))
        self.assertEqual(birthdays.page(self.v)["sent"][0]["how"], "pleased")
        for q in birthdays.able(self.v):                 # there's a good card for everybody
            q_age = q.age(self.v.today())
            self.assertTrue(any(birthdays.how_it_went(q, dict(front=f, words=w, paper="cream", number=n), q_age) == "delighted" for f in birthdays.FRONTS for w in birthdays.WORDS for n in (True, False)), q.traits)

    def test_your_own(self):
        age = self.me.age(self.v.today())
        when = self.v.today() + timedelta(days=2)
        birthdays.my_day(self.v, when.month, when.day)
        self.assertEqual(self.me.age(self.v.today()), age)
        fond = [p for p in birthdays.able(self.v) if not p.you and p.age(self.v.today()) > 6][:3]
        for p in fond:
            p.relations[self.me.id] = 60
        self.v.run(2 * DAY)
        got = birthdays.page(self.v)["got"][0]
        self.assertEqual(got["age"], age + 1)
        self.assertLessEqual({p.id for p in fond}, {one["who"] for one in got["cards"]})
        for month, day in ((2, 29), (2, 30), (13, 1), (0, 1), (1, 0), ("1", 1), (True, 1), (None, None), (1, 10 ** 30)):
            with self.assertRaises(ValueError):
                birthdays.my_day(self.v, month, day)

    def test_what_cannot_be_posted(self):
        p, late = self.soon(3), self.soon
        for who, card in ((None, self.CARD), ("p999", self.CARD), (self.me.id, self.CARD), ([], self.CARD), (p.id, None), (p.id, {}), (p.id, dict(self.CARD, front="cow")), (p.id, dict(self.CARD, front=[])), (p.id, dict(self.CARD, paper=["cream"])), (p.id, dict(self.CARD, number=60))):
            with self.assertRaises(ValueError):
                birthdays.send(self.v, who, card)
        late(30)
        with self.assertRaises(ValueError):
            birthdays.send(self.v, p.id, self.CARD)
        old = json.loads(self.v.dumps())
        del old["birthdays"]
        self.assertEqual(birthdays.page(Village.from_dict(old))["sent"], [])


class TheTeamSheet(unittest.TestCase):
    def village(self, month):
        v = Village(8, date(2027, month, 1), warm_up=4)
        v.run(700)
        return v

    def eleven(self, v):
        """The best for each place, one after another."""
        left, out = teamsheet.able(v), []
        for role, _, _ in teamsheet.SHEETS[teamsheet.page(v)["sport"]]:
            out.append(max(left, key=lambda p: teamsheet.worth(v, p, role)))
            left.remove(out[-1])
        return [p.id for p in out]

    def test_the_words(self):
        ways = set(words.TRAITS) | {"tall", "short"}
        self.assertEqual(set(teamsheet.SAYS), set(words.TRAITS))
        for some in (teamsheet.SUITS, teamsheet.SPOILS):
            self.assertEqual(set(some), set(teamsheet.ROLES))
            for lines in some.values():
                self.assertLessEqual(set(lines), ways)
        for role in teamsheet.ROLES:
            self.assertFalse(set(teamsheet.SUITS[role]) & set(teamsheet.SPOILS[role]), role)
        for sheet in teamsheet.SHEETS.values():
            self.assertEqual(len(sheet), 11)
        self.assertEqual(teamsheet.FOOTBALL[-1][0], "goal")

    def test_they_play_where_you_put_them(self):
        for month, sport_ in ((1, "football"), (6, "cricket")):
            v = self.village(month)
            before = v.dumps()
            d = teamsheet.page(v)
            self.assertEqual((d["sport"], d["side"], d["report"], v.dumps()), (sport_, None, None, before))
            side = self.eleven(v)
            teamsheet.hand_in(v, side)
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(teamsheet.page(v)["side"], side)
            rounds = v.league["round"] if v.league else 0
            for _ in range(15):
                v.run(DAY)
                if teamsheet.page(v)["report"]:
                    break
            d = teamsheet.page(v)
            self.assertEqual((d["side"], d["last"]), (None, side))
            self.assertEqual(v.league["last"]["result"], d["report"]["result"])
            self.assertGreater(v.league["round"], rounds)
            self.assertEqual([row["role"] for row in d["report"]["rows"]], [role for role, _, _ in teamsheet.SHEETS[sport_]])
            self.assertGreater(sum(row["id"] == one for row, one in zip(d["report"]["rows"], side)), 7)
            self.assertEqual(len({row["name"] for row in d["report"]["rows"]}), 11)
            self.assertTrue(all(1 <= row["mark"] <= 10 and row["said"] for row in d["report"]["rows"]))
            self.assertEqual(d["won"] + d["drawn"] + d["lost"], 0 if d["report"]["how"] == "off" else 1)

    def test_it_matters_where_they_go(self):
        v = self.village(1)
        p = teamsheet.able(v)[0]
        p.traits, p.height = ["dreamy"], "short"
        dozing = teamsheet.worth(v, p, "goal")
        p.traits, p.height = ["tidy"], "tall"
        self.assertGreater(teamsheet.worth(v, p, "goal"), dozing + .2)
        a, b = teamsheet.able(v)[:2]
        v.bonds = {"|".join(sorted((a.id, b.id))): dict(kind="feud", since=0, cause="a hedge")}
        self.assertEqual(teamsheet.not_speaking(v, {a.id, b.id, p.id}), [sorted((a.id, b.id))])

    def test_what_nobody_will_take(self):
        v = self.village(1)
        side = self.eleven(v)
        for wrong in (None, "eleven", [], side[:10], side[:10] + side[:1], side[:10] + ["p999"], side[:10] + [None], side + side[:1]):
            with self.assertRaises(ValueError):
                teamsheet.hand_in(v, wrong)
        with self.assertRaises(ValueError):
            teamsheet.tear_up(v)
        teamsheet.hand_in(v, side)
        teamsheet.tear_up(v)
        self.assertEqual(teamsheet.will_come(v), [])
        old = json.loads(v.dumps())
        del old["teamsheet"]
        self.assertEqual(teamsheet.page(Village.from_dict(old))["won"], 0)


class YesterdayFromAbove(unittest.TestCase):
    def test_everybody_can_get_there(self):
        for seed, day in ((8, date(2027, 6, 5)), (5, date(2027, 12, 20)), (3, date(2027, 1, 12))):
            v = Village(seed, day)
            v.run(700)
            before, got = v.dumps(), fromabove.page(v)
            self.assertGreater(len(got["people"]), 25)
            for p in got["people"]:
                for (a, since, until), (b, start, _) in zip(p["stops"], p["stops"][1:]):
                    self.assertLessEqual(since, until)
                    self.assertLessEqual(until, start)
                    corners = got["ways"][f"{a}>{b}"]
                    self.assertEqual((corners[0], corners[-1]), (list(v.map.places[a]["door"]), list(v.map.places[b]["door"])))
                    self.assertTrue(all(x == s or y == t for (x, y), (s, t) in zip(corners, corners[1:])))
                self.assertTrue(all(stop[0] in got["where"] for stop in p["stops"]))
            for thing in got["things"]:
                self.assertRegex(thing["text"], r"^[A-Z].*\.$")
                self.assertTrue(0 <= thing["at"] <= DAY)
            self.assertGreater(len(got["things"]), 1)
            self.assertEqual(v.dumps(), before)

    def test_two_people_who_just_missed_each_other(self):
        v = Village(8, date(2027, 6, 5))
        a, b = [p for p in v.living() if v.is_adult(p) and not p.guest][:2]
        v.bonds.clear()
        v.bonds["|".join(sorted((a.id, b.id)))] = dict(kind="friends", since=0)
        days = {a.id: [["home0", 0, 500], ["shop", 510, 600], ["home0", 610, 1440]], b.id: [["home1", 0, 590], ["shop", 603, 700]]}
        self.assertEqual(fromabove._missed(v, days, {}), (3, a.id, b.id, "shop", 600))
        days[b.id][1][1] = 599
        self.assertIsNone(fromabove._missed(v, days, {}))              # they said hello in the doorway

    def test_a_brand_new_village_has_no_yesterday(self):
        self.assertEqual(fromabove.page(Village(8, date(2027, 6, 5), warm_up=0))["people"], [])


class YesterdayTheComic(unittest.TestCase):
    def test_it_all_happened(self):
        for seed, day in ((8, date(2027, 6, 5)), (5, date(2027, 12, 20)), (3, date(2027, 1, 12))):
            v = Village(seed, day)
            v.run(700)
            before, days, (_, able) = v.dumps(), lostproperty.yesterday(v), comic.everybody(v)
            self.assertGreater(len(able), 20)
            companions = 0
            for p in able:
                got = comic.page(v, p.id)
                one = got["one"]
                self.assertEqual(one["id"], p.id)
                self.assertEqual(comic.page(v, p.id), got)
                self.assertTrue(2 <= len(one["panels"]) <= comic.MOST + 2, len(one["panels"]))
                times = [panel["at"] for panel in one["panels"]]
                self.assertEqual(times, sorted(times))
                for panel in one["panels"]:
                    self.assertRegex(panel["caption"], r"^[A-Z“].*[^.]$")
                    self.assertNotEqual("says" in panel, "think" in panel)
                    if panel.get("truth"):
                        self.assertTrue(any(s["who"] == p.id and v.clock(s["t"]) == panel["clock"] for s in v.stories))
                    elif panel["place"] != "bed":
                        where = next(place for place, a, b in days[p.id] if a <= panel["at"] <= b)
                        self.assertEqual(v.map.places[where]["kind"], panel["place"])
                    for line in panel.get("says", []):
                        companions += 1
                        self.assertIn(line["who"], one["looks"])
                        self.assertTrue(any(place == where and a <= panel["at"] <= b for place, a, b in days[line["who"]]))
            self.assertGreater(companions, 40)
            start = (v.minute // 1440 - 1) * 1440
            for story in v.stories:                      # anything that happened to anybody gets drawn
                if start <= story["t"] < start + 1440 and story["who"] in {p.id for p in able}:
                    self.assertTrue(any(panel.get("truth") for panel in comic.page(v, story["who"])["one"]["panels"]))
            self.assertEqual(v.dumps(), before)

    def test_a_brand_new_village_has_no_yesterday(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        self.assertEqual(comic.page(v, "p3"), dict(people=[], one=None))

    def test_what_they_say_depends_on_whether_they_like_each_other(self):
        v = Village(8, date(2027, 6, 5))
        a, b = [p for p in v.living() if v.is_adult(p) and not p.partner and comic._reads(p, v)][:2]
        v.bonds.pop("|".join(sorted((a.id, b.id))), None)
        for n, manner in ((50, "fond"), (0, "nodding"), (-40, "cool")):
            a.relations[b.id] = b.relations[a.id] = n
            self.assertEqual(comic._manner(v, a, b), manner)
        self.assertEqual(set(comic.TOGETHER), {"fond", "nodding", "cool", "feud", "sweethearts", "child", "children"})
        for some in comic.TOGETHER.values():
            self.assertTrue(all(len(line) <= 44 for pair in some for line in pair))


class ChoosingSomebody(unittest.TestCase):
    def test_the_page_of_faces_has_what_it_needs(self):
        """It works on any list of people, so everybody has to have the right sort of id, and everything that it says or searches."""
        script = (Path(server.__file__).parent / "web" / "choosing.js").read_text(encoding="utf-8")
        folk = server.roll(SimpleNamespace(village=Village(8, date(2027, 6, 5), warm_up=0)), {})
        for p in folk:
            self.assertRegex(p["id"], r"^p\d+$")
            for key in set(re.findall(r"\bp\.(\w+)", script)):
                self.assertIn(key, p)


class WhoLikesWhom(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5))
        folk = [p for p in self.v.living() if self.v.is_adult(p) and feelings._talks(self.v, p)]
        self.a = folk[0]
        self.b = next(p for p in folk if p.home != self.a.home and not self.v.related(self.a, p))

    def test_what_they_think(self):
        a, b = self.a, self.b
        for n in range(-100, 101):
            a.relations[b.id] = n
            self.assertRegex(feelings.view(a, b), rf"^{a.first} \S.*{b.first}.*\.$")
        a.relations[b.id], b.relations[a.id] = 70, -50
        said = feelings.between(self.v, a.id, b.id)
        self.assertEqual(said["lines"][:2], [f"{a.first} thinks the world of {b.first}.", f"{b.first} can’t stand {a.first}."])
        self.v.recall(a, b, 12, f"{b.first} found the hat")
        self.assertIn(f"Still smiles about the time {b.first} found the hat.", [m["text"] for m in feelings.between(self.v, a.id, b.id)["remembers"]])
        for one, other in ((a.id, a.id), (a.id, "p99999"), ("", ""), (None, 3)):
            with self.assertRaises(ValueError):
                feelings.between(self.v, one, other)

    def test_every_pair_has_something_to_be_said(self):
        folk = [p for p in self.v.living() if feelings._talks(self.v, p)]
        before = self.v.dumps()
        for a in folk:
            for b in folk:
                if a is not b:
                    said = feelings.between(self.v, a.id, b.id)
                    self.assertGreaterEqual(len(said["lines"]), 3)
                    for text in said["lines"] + [m["text"] for m in said["remembers"]]:
                        self.assertRegex(text, r"^\S.*[^.]\.$")
        feelings.worth_watching(self.v)
        self.assertEqual(self.v.dumps(), before)

    def test_what_is_worth_watching(self):
        a, b, v = self.a, self.b, self.v
        key = "|".join(sorted((a.id, b.id)))
        v.bonds.pop(key, None)
        ids = lambda name: [{q["a"]["id"], q["b"]["id"]} for q in feelings.worth_watching(v)[name]]
        a.relations[b.id] = b.relations[a.id] = 61
        self.assertIn({a.id, b.id}, ids("warming"))
        a.relations[b.id] = b.relations[a.id] = -47
        self.assertIn({a.id, b.id}, ids("cooling"))
        a.relations[b.id], b.relations[a.id] = 100, -90
        self.assertEqual(feelings.worth_watching(v)["lopsided"][0]["a"]["id"], a.id)
        v.bonds[key] = dict(kind="feud", since=v.minute - 3 * 1440, cause="a hedge")
        tie = next(t for t in feelings.worth_watching(v)["ties"] if {t["a"]["id"], t["b"]["id"]} == {a.id, b.id})
        self.assertEqual((tie["kind"], tie["cause"], tie["long"]), ("feud", "a hedge", "for 3 days"))
        self.assertIn("They aren’t speaking, for 3 days, because of a hedge.", feelings.between(v, a.id, b.id)["lines"])


class SnakesAndLadders(unittest.TestCase):
    def test_the_board(self):
        for seed in range(300):
            ladders, slides = snakes.layout(random.Random(seed))
            ends = [n for pair in ladders + slides for n in pair]
            self.assertEqual((len(ladders), len(slides), len(set(ends))), (snakes.EACH, snakes.EACH, 4 * snakes.EACH))
            self.assertTrue(all(1 < n < snakes.SQUARES for n in ends))
            self.assertTrue(all(high - low >= 5 and snakes._spot(high)[1] > snakes._spot(low)[1] for low, high in ladders + slides))

    def test_it_is_made_of_what_happened(self):
        for v in (Village(8, date(2027, 6, 5), warm_up=0), Village(8, date(2027, 6, 5)), Village(5, date(2027, 12, 20))):
            before = v.dumps()
            page = snakes.page(v)
            self.assertEqual(v.dumps(), before)
            self.assertEqual(snakes.page(v), page)
            said = [one["text"] for one in page["ladders"] + page["snakes"]]
            self.assertEqual(len(set(said)), 2 * snakes.EACH)
            for text in said:
                self.assertRegex(text, r"^[A-Z].*[^.]$")
                self.assertLessEqual(len(text), snakes.LONGEST)
            for one in page["ladders"] + page["snakes"]:
                self.assertTrue(one["who"] == "" or one["who"] in v.people)
        good, bad = snakes.happenings(v)
        self.assertGreaterEqual(min(len(good), len(bad)), snakes.EACH)
        self.assertEqual({one["text"] for one in good} & {one["text"] for one in bad}, set())

    def test_the_first_sentence(self):
        self.assertEqual(snakes._first("Percy found a coin. Nobody was surprised."), "Percy found a coin")
        self.assertEqual(snakes._first("“Oh. Well,” said Percy."), "")
        self.assertEqual(snakes._first("x" * 200 + "."), "")


class Introductions(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def pick(self, a, b, day, most):
        """The best thing to say in each silence, or the worst."""
        return [(max if most else min)(range(3), key=lambda n: introduce._worth(a, b, three[n])) for three in introduce._subjects(self.v, a, b, day)]

    def meet(self, p, q, most=True):
        introduce.start(self.v, p.id, q.id)
        for turn, which in enumerate(self.pick(p, q, self.v.minute // 1440, most)):
            introduce.bring_up(self.v, turn, which)
        return introduce.page(self.v)["now"]

    def test_everybody_has_something_to_say(self):
        for way in words.TRAITS:
            self.assertGreaterEqual(sum(way in s[1] for s in introduce.SUBJECTS.values()), 2)
            self.assertGreaterEqual(sum(way in s[2] for s in introduce.SUBJECTS.values()), 1)
            self.assertIn(way, introduce.AFTER)
        self.assertEqual({w for pair in words.BAD_PAIRS for w in pair} - set(introduce.AVOID), set())
        self.assertEqual(set(introduce.HOBBIES), set(words.HOBBIES))
        self.assertEqual(set(introduce.WHERE), set(words.HOBBIES))

    def test_there_is_always_somebody_who_would_do(self):
        for seed in range(6):
            self.v = Village(seed, date(2027, 6, 5), warm_up=0)
            self.v.run(20)
            asking = introduce.lonely(self.v)
            self.assertEqual(len(asking), 3)
            for p in asking:
                six = introduce.candidates(self.v, p)
                self.assertNotIn(p, six)
                self.assertEqual(len({q.id for q in six}), len(six))
                best = [introduce.score(self.v, p, q, 1, self.pick(p, q, 1, True)) for q in six]
                self.assertGreaterEqual(max(best), introduce.FRIENDS)
                self.assertTrue(introduce.wanted(p).startswith("I’d like somebody who"))
                for q in six:
                    for three in introduce._subjects(self.v, p, q, 1):
                        self.assertEqual(len(set(three)), 3)

    def test_making_friends(self):
        before = self.v.dumps()
        introduce.page(self.v)
        self.assertEqual(self.v.dumps(), before)
        resident.move_in(self.v, MovingIn.FORM)
        p = introduce.lonely(self.v)[0]
        day = self.v.minute // 1440
        q = max(introduce.candidates(self.v, p), key=lambda q: introduce.score(self.v, p, q, day, self.pick(p, q, day, True)))
        now = self.meet(p, q)
        self.assertEqual(now["how"], "friends")
        self.assertEqual(self.v.bonds["|".join(sorted((p.id, q.id)))]["kind"], "friends")
        self.assertGreater(p.relations[q.id], 62)
        self.assertEqual(introduce.tally(self.v), (1, False))
        with self.assertRaises(ValueError):
            introduce.bring_up(self.v, 4, 0)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(introduce.page(again), introduce.page(self.v))
        introduce.stop(self.v)
        self.assertEqual(introduce.tally(self.v), (1, False))
        self.assertEqual(introduce.page(self.v)["met"][0]["became"], "They’re friends.")
        self.v.run(3 * 1440)                                                           # and it lasts
        self.assertIn(introduce.page(self.v)["met"][0]["became"], ("They’re friends.", "They’re courting."))
        old = json.loads(self.v.dumps())
        del old["introductions"]
        self.assertEqual(introduce.page(Village.from_dict(old))["met"], [])

    def test_it_can_go_badly(self):
        p = introduce.lonely(self.v)[0]
        q = min(introduce.candidates(self.v, p), key=lambda q: compatibility(p, q))
        was = p.relations.get(q.id, 0)
        self.assertEqual(self.meet(p, q, False)["how"], "awful")
        self.assertLess(p.relations[q.id], was)
        introduce.stop(self.v)
        with self.assertRaises(ValueError):                                            # not twice in one day
            introduce.start(self.v, p.id, q.id)
        self.assertEqual(introduce.tally(self.v), (0, False))

    def test_leaving_early_and_somebody_going_away(self):
        p = introduce.lonely(self.v)[0]
        q = introduce.candidates(self.v, p)[0]
        introduce.start(self.v, p.id, q.id)
        introduce.stop(self.v)                                                         # nobody has said anything, so there's no harm done
        introduce.start(self.v, p.id, q.id)
        introduce.bring_up(self.v, 0, 0)
        introduce.stop(self.v)
        self.assertEqual([one["how"] for one in self.v.introductions["met"]], ["awful"])
        self.v.introductions = dict(now=dict(a=p.id, b="p99999", day=0, said=[], over=False, how=""))
        self.assertIsNone(introduce.page(self.v)["now"])
        with self.assertRaises(ValueError):
            introduce.bring_up(self.v, 0, 0)

    def test_nonsense(self):
        for who, other in (("", ""), (None, None), ("p1", ["p2"]), (3, 4), ({}, {})):
            with self.assertRaises(ValueError):
                introduce.start(self.v, who, other)
        p = introduce.lonely(self.v)[0]
        introduce.start(self.v, p.id, introduce.candidates(self.v, p)[0].id)
        for turn, which in ((0, 3), (0, -1), (1, 0), (0, True), (True, 0), ("0", 0), (0, None), (0, 1.0)):
            with self.assertRaises(ValueError):
                introduce.bring_up(self.v, turn, which)


class WhichOfUsAreYou(unittest.TestCase):
    def test_the_questions_are_fair(self):
        ways = [way for _, answers in alike.QUESTIONS for answer in answers for way in answer[:-1]]
        self.assertEqual({way: ways.count(way) for way in words.TRAITS}, dict.fromkeys(words.TRAITS, 3))
        self.assertEqual({way: ways.count(way) for way in words.HOBBIES}, dict.fromkeys(words.HOBBIES, 1))
        self.assertEqual(len(ways), 3 * len(words.TRAITS) + len(words.HOBBIES))
        self.assertEqual(len(alike.WHENEVER), len(alike.QUESTIONS))
        for text, answers in alike.QUESTIONS:
            self.assertTrue(text.endswith("."))
            for answer in answers:
                self.assertRegex(answer[-1], r"^[a-z].*[^.]$")

    def test_who_you_turn_out_to_be(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(20)
        before, dice, seen = v.dumps(), random.Random(3), {}
        for _ in range(3000):
            r = alike.result(v, "".join(str(dice.randrange(len(answers))) for _, answers in alike.QUESTIONS))
            seen[r["id"]] = seen.get(r["id"], 0) + 1
            self.assertEqual(len({r["id"], r["bit"]["id"], r["pinch"]["id"], r["least"]["id"]}), 4)
        self.assertEqual(set(seen), {p.id for p in alike._anybody(v)})                  # it could be anybody
        self.assertLess(max(seen.values()), 450)
        for p in alike._anybody(v):                                                    # and somebody who answers as they would is them, or somebody just like them
            own = [next((i for i, a in enumerate(answers) if set(a[:-1]) & {*p.traits, p.hobby}), 0) for _, answers in alike.QUESTIONS]
            who = v.people[alike.result(v, "".join(map(str, own)))["id"]]
            self.assertTrue(set(who.traits) & set(p.traits), p.name)
        for wrong in ("", "012", "9999999999", "012301230x", "٠١٢٣٠١٢٣٠١", None, "01230123011"):
            with self.assertRaises(ValueError):
                alike.result(v, wrong)
        self.assertEqual(v.dumps(), before)


class SortingOutTheResidents(unittest.TestCase):
    def test_everybody_has_what_the_list_is_sorted_by(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(20)
        keeper = type("Keeper", (), dict(village=v))()
        before, folk = v.dumps(), []
        for minutes in (0, 600, 700):                                                   # the middle of the night, the morning and the evening
            v.run(minutes)
            folk = server.roll(keeper, {})
            self.assertEqual(len(folk), len(v.living()))
            for one in folk:
                self.assertRegex(one["where"], r"^(at|somewhere in|on the way to) \S")
                self.assertTrue(one["doing"] and one["house"] and one["traits"])
                self.assertEqual(server.SPIRITS[one["level"]][1], one["spirits"])
                page = server.person(keeper, {"id": [one["id"]]})
                self.assertEqual((page["place"], page["mood"]), (one["where"], one["spirits"]))
        self.assertNotEqual(before, v.dumps())
        after = v.dumps()
        server.roll(keeper, {})
        self.assertEqual(v.dumps(), after)


class ComingBackToAPage(unittest.TestCase):
    def test_every_page_can_be_come_back_to(self):
        web = Path(slumber.__file__).with_name("web")
        app = web.joinpath("app.js").read_text(encoding="utf-8")
        start = app.index("const others = {")
        known = set(re.findall(r"(?:[{,]\s+|^\s+)(\w+):", app[start:app.index("if (others[tab])", start)], re.M))
        pages = {page for one in web.glob("*.js") for page in re.findall(r'(?<![.\w])tab = "(\w+)"', one.read_text(encoding="utf-8"))}
        self.assertGreater(len(pages), 150)
        self.assertEqual(pages - known - {"news", "people", "gossip", "case", "paper"}, set())


class APostcardFromThem(unittest.TestCase):
    def test_what_everybody_writes(self):
        self.assertEqual(set(theircard.HELLO), set(words.TRAITS))
        self.assertEqual(set(theircard.HOBBY), set(words.HOBBIES))
        self.assertEqual(set(theircard.WEATHER), {sky for odds in almanac.SKIES.values() for sky in odds} | {"snow"})
        self.assertEqual(set(theircard.WEATHER), set(theircard.AND))
        v = Village(8, date(2027, 6, 5))
        v.run(600)
        before, own = v.dumps(), 0
        for p in v.living():
            if p.guest or p.visiting:
                continue
            said = {theircard.page(v, p.id, go)["text"] for go in range(12)}
            self.assertGreater(len(said), 1)
            for text in said:
                self.assertLessEqual(len(text), theircard.LONGEST + 80)
                self.assertNotRegex(text, r"[{}]|\.\.|  ")
                own += " I " in text
        self.assertGreater(own, 50)
        self.assertEqual(v.dumps(), before)                                            # they've only thought about it
        for nobody in ("p999", "", None):
            with self.assertRaises(ValueError):
                theircard.page(v, nobody, 0)

    def test_putting_it_in_their_own_words(self):
        p = Village(8, date(2027, 6, 5), warm_up=0).living()[0]
        say = lambda text: theircard._in_my_words(p, text.format(name=p.name, first=p.first))
        self.assertEqual(say("{name} opened a bag of crisps. {first} says that there is an art to it."), "I opened a bag of crisps.")
        self.assertEqual(say("{name} has lost a hat."), "I have lost a hat.")
        for wrong in ("{name} dropped his hat.", "Somebody saw {name}.", "{name} talked to {first}."):
            self.assertEqual(say(wrong), "")


class BeingShownRound(unittest.TestCase):
    def test_everything_they_point_at_is_there(self):
        web = Path(slumber.__file__).with_name("web")
        page, tour = web.joinpath("index.html").read_text(encoding="utf-8"), web.joinpath("tour.js").read_text(encoding="utf-8")
        news = web.joinpath("app.js").read_text(encoding="utf-8")
        wanted = set(re.findall(r'pointAt\("([^"]+)"\)', tour))
        self.assertGreater(len(wanted), 4)
        for one in wanted:
            for part in one.split():
                name = part.lstrip("#.")
                self.assertTrue(f'id="{name}"' in page or f"<{name} " in page or re.search(rf'className: "[^"]*\b{name}\b', news), one)


class TheBeetleDrive(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(14 * 60)

    def test_an_evening(self):
        before = self.v.dumps()
        there = [p["id"] for p in beetle.page(self.v)["here"]]
        self.assertEqual((self.v.dumps(), len(set(there))), (before, 3))
        for wrong in ((0, there, [1, 2, 3]), (1, there, [1, 2, 3]), (1, there, [40, 2, 3, 4]), (1, there, [True, 2, 3, 4]), (1, there[:1] * 3, [1, 2, 3, 4]), (1, ["p999"], [1, 2]), (1, [[]], [1, 2]),
                      (1, None, [1]), (1, [], [5]), (5, [], [1] * 5), ("1", there, [1, 2, 3, 4])):
            with self.assertRaises(ValueError, msg=wrong):
                beetle.finish(self.v, *wrong)
        self.assertEqual(self.v.dumps(), before)
        self.assertIn("You’ve won", beetle.finish(self.v, 1, there, [30, 20, 10, 5]))
        self.assertIn("draw", beetle.finish(self.v, 1, there, [30, 30, 10, 5]))
        mood = self.v.people[there[0]].mood
        self.assertIn(self.v.people[there[0]].first, beetle.finish(self.v, 2, there[:2], [3, 4, 30, 5]))
        self.assertGreater(self.v.people[there[0]].mood, mood)
        self.assertEqual(sum("beetle drive" in l["text"] for l in self.v.chronicle), 1)       # once a day is plenty
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual((beetle.tally(self.v), beetle.page(self.v)["best"]), ((1, 3), 30))

    def test_the_numbers_on_the_page(self):
        page = Path(slumber.__file__).with_name("web").joinpath("beetle.js").read_text(encoding="utf-8")
        bits = re.findall(r'(\d): \["[^"]+", (\d), (\d)\]', page)
        self.assertEqual([n for n, _, _ in bits], list("123456"))
        self.assertEqual(sum(int(many) * int(worth) for _, many, worth in bits), beetle.WHOLE)
        self.assertEqual(set(re.search(r"COAT_BEETLES = \{ (.+?) \}", page)[1].replace(":", "").replace(",", "").split()[::2]), set(words.COATS))


class SomebodyYouKnow(unittest.TestCase):
    FORM = dict(first="Mabel", last="Thistle", age="50", pronoun="she", traits=["kind", "chatty"], hobby="baking", coat="blue", hat="a straw hat", height="tall", job="", dog="", skin="5", hair="7")

    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)
        self.empty = next(k for k in neighbour.homes(self.v) if k.startswith("home "))

    def bring(self, **what):
        neighbour.bring(self.v, dict(self.FORM, **what))
        return self.v.people[self.v.brought["who"][-1]]

    def test_a_family(self):
        before = self.v.dumps()
        neighbour.page(self.v)
        self.assertEqual(self.v.dumps(), before)                                       # looking changes nothing
        old = next(p for p in self.v.living() if p.job == "doctor")
        mabel = self.bring(home=self.empty, job="doctor", dog="Biscuit")
        self.assertEqual((mabel.job, old.job, mabel.dog), ("doctor", "", "Biscuit"))
        wilf = self.bring(first="Wilf", pronoun="he", home=f"partner {mabel.id}")
        self.assertEqual((mabel.partner, wilf.partner, wilf.home), (wilf.id, mabel.id, mabel.home))
        child = self.bring(first="Ivy", age="7", home=f"child {mabel.id}")
        self.assertEqual(child.parents, [mabel.id, wilf.id])
        mum = self.bring(first="Nora", age="80", home=f"parent {wilf.id}")
        self.assertEqual(wilf.parents, [mum.id])
        self.assertNotIn(f"partner {mabel.id}", neighbour.homes(self.v))
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(self.v.brought["looks"][child.id], [5, 7])
        self.assertEqual([p["name"] for p in neighbour.page(self.v)["people"]], ["Mabel Thistle", "Wilf Thistle", "Ivy Thistle", "Nora Thistle"])
        self.assertNotIn("Upper Muttering", " ".join(e["text"] for e in lives.of(self.v, self.v.people[mum.id])))

    def test_somebody_else_makes_room(self):
        choice = next(k for k in neighbour.homes(self.v) if k.startswith("instead "))
        home = choice.split()[1]
        there = [p for p in self.v.living() if p.home == home]
        mabel = self.bring(home=choice)
        self.assertFalse(any(p.alive for p in there))
        self.assertTrue(all(p.moved for p in there))
        self.assertEqual([p.id for p in self.v.living() if p.home == home], [mabel.id])
        self.assertNotIn(choice, neighbour.homes(self.v))                              # and nobody makes room for the next one
        self.v.run(3 * 1440)

    def test_what_nobody_would_believe(self):
        with self.assertRaises(ValueError):
            self.bring(home=self.empty, age="12")                                      # not by herself
        mabel = self.bring(home=self.empty)
        for wrong in (dict(), dict(first="Bob", age="-1"), dict(first="Bob", age="106"), dict(first="<b>"), dict(first="Bob", skin="6"), dict(first="Bob", hair="-1"), dict(first="Bob", job="king"),
                      dict(first="Bob", age="70", job="nurse"), dict(first="Bob", traits=["kind", "kind"]), dict(first="Bob", home="home pond"), dict(first="Bob", home="partner p1"),
                      dict(first="Bob", age="40", home=f"child {mabel.id}"), dict(first="Bob", age="55", home=f"parent {mabel.id}"), dict(first="Bob", age="17", home=f"partner {mabel.id}")):
            before = self.v.dumps()
            with self.assertRaises(ValueError, msg=wrong):
                self.bring(**{"home": f"friend {mabel.id}", **wrong})
            self.assertEqual(self.v.dumps(), before)

    def test_nothing_big_happens(self):
        """Somebody's mother of a hundred and two is still here in five years."""
        mum = self.bring(first="Nora", age="102", home=self.empty)
        her = self.bring(first="Una", age="24", home=f"friend {mum.id}")
        him = self.bring(first="Rex", age="25", pronoun="he", home=f"partner {her.id}")
        self.assertFalse(any(self.v._might_court(mum, p) for p in self.v.living()))
        for _ in range(1500):
            self.v._life_and_death(self.v.today())
        self.assertTrue(mum.alive and her.alive and him.alive)
        self.assertFalse(any(her.id in p.parents for p in self.v.people.values()))
        neighbour.let_it_happen(self.v, True)
        self.assertFalse(neighbour.left_alone(self.v, mum))
        for _ in range(1500):
            self.v._life_and_death(self.v.today())
        self.assertFalse(mum.alive)

    def test_going_home(self):
        mabel = self.bring(home=self.empty)
        wilf = self.bring(first="Wilf", pronoun="he", home=f"partner {mabel.id}")
        ivy = self.bring(first="Ivy", age="7", home=f"child {mabel.id}")
        neighbour.send_home(self.v, wilf.id)
        self.assertEqual((mabel.partner, wilf.alive), ("", False))
        with self.assertRaises(ValueError):
            neighbour.send_home(self.v, mabel.id)                                      # who would mind Ivy?
        with self.assertRaises(ValueError):
            neighbour.send_home(self.v, "p1")                                          # they live here
        neighbour.send_home(self.v, ivy.id)
        neighbour.send_home(self.v, mabel.id)
        self.assertEqual(neighbour.page(self.v)["people"], [])
        self.v.run(3 * 1440)

    def test_something_different_to_wear(self):
        new = dict(coat="red", hat="a bobble hat", height="short", skin="2", hair="3")
        me = resident.move_in(self.v, MovingIn.FORM)
        neighbour.new_clothes(self.v, me.id, new)
        self.assertEqual((me.coat, me.hat, me.height, self.v.brought["looks"][me.id]), ("red", "a bobble hat", "short", [2, 3]))
        for who, form in (("p1", new), (None, new), (me.id, dict(new, coat="invisible")), (me.id, dict(new, skin=None, hair=None))):
            with self.assertRaises(ValueError):
                neighbour.new_clothes(self.v, who, form)
        self.assertEqual([p.id for p in self.v.living() if neighbour.may_dress(self.v, p)], [me.id])

    def test_your_own_family(self):
        me = resident.move_in(self.v, MovingIn.FORM)
        wife = self.bring(home=f"partner {me.id}")
        self.assertEqual((me.partner, wife.home), (wife.id, me.home))
        self.v.run(5 * 1440)
        resident.move_out(self.v)
        self.assertEqual(wife.partner, "")

    def test_the_colours(self):
        page = Path(slumber.__file__).with_name("web").joinpath("neighbour.js").read_text(encoding="utf-8")
        for name, many in (("SKIN", neighbour.SKINS), ("HAIR", neighbour.HAIRS)):
            for sort in ("COLOURS", "NAMES"):
                self.assertEqual(len(re.search(rf"{name}_{sort} = \[([^]]+)\]", page)[1].split(",")), many)


class PrizesForTheYear(unittest.TestCase):
    def test_every_prize_has_been_made(self):
        """Somebody has drawn all of the things that you can win, and nothing that you can't."""
        drawn = re.findall(r'^  "(The [\w ]+)"\(c\) \{', Path(slumber.__file__).with_name("web").joinpath("annual.js").read_text(encoding="utf-8"), re.M)
        self.assertEqual(sorted(drawn), sorted(name for name, _ in annual.PRIZES.values()))


class FacesInTheNews(unittest.TestCase):
    def test_who_told_who(self):
        """The gossip page can put a face to everybody who passed it on."""
        class Keeper:
            village = Village(8, date(2027, 6, 5))
        told = [step for story in server.rumours(Keeper, {}) for step in story["chain"]]
        self.assertTrue(any(step["teller"] for step in told))
        for step in told:
            for who, name in ((step["teller"], step["by"]), (step["told"], step["to"])):
                self.assertEqual(Keeper.village.people[who].name if who else "", name)

    def test_what_sort_of_thing_it_was(self):
        """Every sort of news that has a picture has one that's been drawn."""
        web = Path(slumber.__file__).with_name("web")
        drawn, faces = (web.joinpath(name).read_text(encoding="utf-8") for name in ("emblems.js", "faces.js"))
        for key in re.findall(r': "(\w+)"', re.search(r"NEWS_PICTURES = \{(.*?)\}", faces).group(1)):
            self.assertIn(f" {key}() {{", drawn)


class APennyForThem(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5))

    def test_there_is_only_one_answer(self):
        """Nobody on the wall could be thinking what somebody else is."""
        for _ in range(8):
            got = thoughts._choose(self.v)
            self.assertEqual(len({p.id for p, _, _ in got}), thoughts.WALL)
            for p, one, text in got:
                self.assertIn(one["key"], {q["key"] for q in thoughts.true_of(self.v, p)})
                self.assertFalse(any(one["key"] in thoughts._keys(self.v, q) for q, _, _ in got if q is not p))
                self.assertNotIn("{", text)
            self.v.run(1440)

    def test_a_game(self):
        before = self.v.dumps()
        wall = thoughts.page(self.v)["wall"]
        self.assertEqual(self.v.dumps(), before)                                       # looking changes nothing
        thoughts.start(self.v)
        now = thoughts.page(self.v)["now"]
        self.assertEqual([p["id"] for p in now["people"]], [p["id"] for p in wall])
        self.assertEqual({t["of"] for t in now["thoughts"]}, {None})                  # and it doesn't give anything away
        self.assertNotIn("kind", now["thoughts"][0])
        answer = [t["of"] for t in self.v.thoughts["game"]["thoughts"]]
        for bad in (None, [], answer[:5], answer[:5] + answer[:1], [1] * 6, answer + answer):
            with self.assertRaises(ValueError):
                thoughts.guess(self.v, bad)
        with self.assertRaises(ValueError):
            thoughts.act(self.v, 0)
        self.assertEqual(thoughts.guess(self.v, answer[1::-1] + answer[2:]), thoughts.SOME[4])
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual([t["of"] for t in thoughts.page(self.v)["now"]["thoughts"]], [None, None] + answer[2:])
        thoughts.guess(self.v, answer)
        self.assertEqual(thoughts.tally(self.v), (0, False))                          # it wasn't straight off
        mood = self.v.people[answer[0]].mood
        thoughts.act(self.v, 0)
        self.assertGreater(self.v.people[answer[0]].mood, mood)
        with self.assertRaises(ValueError):
            thoughts.act(self.v, 1)
        self.assertIsNotNone(thoughts.page(self.v)["now"]["did"])
        self.v.run(1440)
        self.assertIsNone(thoughts.page(self.v)["now"])

    def test_everybody_has_something_on_their_mind(self):
        web = Path(slumber.__file__).with_name("web")
        drawn = web.joinpath("emblems.js").read_text(encoding="utf-8")
        for _ in range(20):
            for person in self.v.living():
                got = thoughts.thinking(self.v, person)
                self.assertEqual(got is None, person.age(self.v.today()) < 3)
                if got:
                    self.assertNotIn("{", got["text"])
                    self.assertTrue(got["pic"].get("face") in self.v.people or f" {got['pic']['card']}() {{" in drawn, got)
            self.v.run(163)
        for table, keys in ((thoughts.HOBBIES, words.HOBBIES), (thoughts.WORK, JOBS), (thoughts.CHARACTER, words.TRAITS)):
            self.assertEqual(set(table), set(keys))

    def test_everything_that_you_can_do_about_it(self):
        thoughts.start(self.v)
        game = self.v.thoughts["game"]
        a, b = [t["of"] for t in game["thoughts"]][:2]
        for kind in thoughts.DEEDS:
            game.update(over=True, did=None)
            game["thoughts"][0].update(kind=kind, who=b if kind in ("avoid", "fond", "feud", "courting", "engaged") else "")
            before = self.v.people[b].relations.get(a, 0) + self.v.people[a].relations.get(b, 0)
            self.assertNotIn("{", thoughts.act(self.v, 0))
            self.assertEqual(self.v.people[b].relations.get(a, 0) + self.v.people[a].relations.get(b, 0) > before, bool(game["thoughts"][0]["who"]))


class SomebodysWinking(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def begin(self, number=0):
        self.v.winking = dict(winking._book(self.v), number=number, today=0, now=None)
        winking.start(self.v)
        return self.v.winking["now"]

    def test_it_can_always_be_worked_out(self):
        self.assertEqual(set(winking.GOES), set(words.TRAITS))
        for number in range(60):
            now = self.begin(number)
            self.assertEqual((len(set(now["folk"])), len(set(now["gone"]))), (winking.PLAYERS, winking.GOERS))
            self.assertNotIn(now["winker"], now["gone"])
            could = set(now["folk"])
            for n, (who, saw) in enumerate(zip(now["gone"], now["saw"])):
                self.assertIn(now["winker"], saw)                                     # they were always looking at whoever it was
                self.assertFalse(set(saw) & set(now["gone"][:n + 1]))
                could = (could & set(saw)) - set(now["gone"][:n + 1])
                if n == 1:
                    self.assertGreater(len(could), 1)
            self.assertEqual(could, {now["winker"]})

    def test_catching_them(self):
        for n in range(1, winking.STAR + 1):
            now = self.begin(n)
            if n > 1:
                winking.one_goes(self.v, n, 0)
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            winking.accuse(self.v, n, now["winker"])
            page = winking.page(self.v)
            self.assertEqual((page["now"]["right"], page["good"], page["star"], page["best"]), (True, n, n >= winking.STAR, 0))
            self.assertNotRegex(str([page["now"]["end"]] + [g["text"] for g in page["now"]["gone"]]), r"\{")

    def test_not_catching_them(self):
        now = self.begin()
        for n in range(winking.GOERS):
            self.assertFalse(self.v.winking["now"]["over"])
            with self.assertRaises(ValueError):
                winking.start(self.v)
            winking.one_goes(self.v, 0, n)
            with self.assertRaises(ValueError):                                     # the same message, twice
                winking.one_goes(self.v, 0, n)
        self.assertEqual((winking.page(self.v)["now"]["over"], winking.page(self.v)["now"]["right"], winking.tally(self.v)), (True, False, (0, False)))
        now = self.begin(1)
        winking.one_goes(self.v, 1, 0)
        with self.assertRaises(ValueError):
            winking.accuse(self.v, 1, now["gone"][0])
        for who in now["gone"][1:3]:
            self.assertFalse(self.v.winking["now"]["over"])
            winking.accuse(self.v, 1, who)
        page = winking.page(self.v)["now"]
        self.assertEqual((page["over"], page["right"], len(page["wrong"])), (True, False, 2))

    def test_nonsense_and_going_home(self):
        for n in range(winking.A_DAY):
            winking.start(self.v)
            now = self.v.winking["now"]
            for number, who in [(n + 1, now["winker"]), (None, now["winker"]), (n, None), (n, "p9999"), (n, [now["winker"]])]:
                with self.assertRaises(ValueError):
                    winking.accuse(self.v, number, who)
            for out in (1, -1, None, "0", False):
                with self.assertRaises(ValueError):
                    winking.one_goes(self.v, n, out)
            winking.accuse(self.v, n, now["winker"])
        with self.assertRaises(ValueError):
            winking.start(self.v)
        self.v.run(DAY)
        self.assertIsNone(winking.page(self.v)["now"])
        old = json.loads(self.v.dumps())
        del old["winking"]
        self.assertEqual(winking.tally(Village.from_dict(old)), (0, False))


class TheFamilyTreeOfARumour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(8, date(2027, 6, 5), warm_up=15)
        cls.v.run((11 * 60 - cls.v.minute) % DAY)

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.v.dumps()))

    def test_every_tree_hangs_together(self):
        before = self.v.dumps()
        for story in self.v.stories:
            tree = hearsay.tree(self.v, story["id"])
            self.assertEqual(tree["versions"][0]["parent"], -1)
            self.assertFalse(tree["versions"][0]["changed"])
            for n, v in enumerate(tree["versions"][1:], 1):
                self.assertTrue(v["n"] == n and 0 <= v["parent"] < n and v["by"] and v["changed"])
                self.assertNotEqual(v["text"], tree["versions"][v["parent"]]["text"])
            self.assertLess(tree["wildest"], len(tree["versions"]))
            believers = [p["id"] for v in tree["versions"] for p in v["believe"]]
            self.assertEqual(len(believers), len(set(believers)))
            self.assertLessEqual(set(believers), set(story["heard"]))
        self.assertEqual(before, self.v.dumps())

    def wrong(self):
        """Everybody who's been told something that isn't so, and isn't asleep: (story, person)."""
        return [(s["id"], p["id"]) for s in self.v.stories for v in hearsay.tree(self.v, s["id"])["versions"][1:] for p in v["believe"] if not p["why"]]

    def test_putting_people_right(self):
        seen = set()
        for _ in range(6):
            for n, (number, who) in enumerate(self.wrong()[:hearsay.A_DAY]):
                got = hearsay.put_right(self.v, number, who)
                seen.add(got["right"])
                self.assertNotRegex(got["text"], r"[{}]")
                story = next(s for s in self.v.stories if s["id"] == number)
                self.assertEqual(story["heard"][who] == 0, got["right"])
                with self.assertRaises(ValueError):                         # once is enough
                    hearsay.put_right(self.v, number, who)
                self.assertEqual(hearsay.tree(self.v, number)["left"], hearsay.A_DAY - n - 1)
            with self.assertRaises(ValueError):
                hearsay.put_right(self.v, *self.wrong()[0])
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            self.v.run(DAY)
        self.assertEqual(seen, {True, False})

    def test_nonsense(self):
        number, who = self.wrong()[0]
        story = next(s for s in self.v.stories if s["id"] == number)
        for n, one in [(99999, who), (None, who), (True, who), (str(number), who), (number, None), (number, "p9999"), (number, [who]), (number, story["who"])]:
            with self.assertRaises(ValueError):
                hearsay.put_right(self.v, n, one)
        story["invented"] = True
        with self.assertRaises(ValueError):
            hearsay.put_right(self.v, number, who)
        keeper = type("Keeper", (), dict(village=self.v))
        for nonsense in ("", "x", "-1", "99999", "9" * 40):
            self.assertIsNone(server.family_tree(keeper, {"id": [nonsense]})["versions"])


class Charades(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def begin(self, number):
        self.v.charades = dict(charades._book(self.v), number=number, today=0, now=None)
        charades.start(self.v)
        return self.v.charades["now"]

    def test_there_is_a_way_to_act_out_everything(self):
        self.assertEqual(set(charades.MIMES) - set(charades.LOOKS), set(words.HOBBIES) | set(words.TRAITS))
        self.assertEqual(set(charades.MANNER), set(words.TRAITS))
        art = (Path(__file__).parent.parent / "slumber/web/charades.js").read_text(encoding="utf-8")
        for key, (does, means, shout, like) in charades.MIMES.items():
            self.assertRegex(art, rf'(?m)^  "?{key}"?: {{ secs')
            self.assertEqual(len(set(like) & set(charades.MIMES) - {key}), 4, key)
            self.assertTrue(does.endswith(".") and shout.endswith("!") and not means.endswith("."))
        for p in charades._everybody(self.v):
            self.assertIn(p.hat, charades.HATS)
            self.assertGreaterEqual(len(charades.true_of(self.v, p)), 4)

    def test_it_can_only_be_one_person(self):
        for number in range(0, 60, 2):
            now = self.begin(number)
            target, page = self.v.people[now["target"]], charades.page(self.v)["now"]
            self.assertLessEqual(set(now["acts"]), set(charades.true_of(self.v, target)))
            self.assertEqual(set(charades._fits(self.v, now["acts"])) - {now["who"]}, {target.id})
            for key, shouts in zip(now["acts"], now["shouts"]):                # exactly one of them's right
                self.assertEqual([k for _, k in shouts if k in charades.true_of(self.v, target)], [key])
            self.assertEqual(len(set(now["room"])), 3)
            self.assertNotIn(now["who"], now["room"])
            self.assertFalse({"target", "end", "sat"} & set(page) or "means" in page["acts"][0] or len(page["acts"]) != 1)
            self.assertNotIn(now["who"], [p["id"] for p in page["folk"]])

    def test_guessing(self):
        now = self.begin(0)
        wrong = [p["id"] for p in charades.page(self.v)["now"]["folk"] if p["id"] != now["target"]]
        for number, who in [(1, now["target"]), (False, now["target"]), (0, None), (0, now["who"]), (0, "p9999"), (0, ["p1"])]:
            with self.assertRaises(ValueError):
                charades.guess(self.v, number, who)
        charades.guess(self.v, 0, wrong[0])
        self.assertEqual((self.v.charades["now"]["seen"], self.v.charades["now"]["over"]), (2, False))
        with self.assertRaises(ValueError):
            charades.guess(self.v, 0, wrong[0])
        with self.assertRaises(ValueError):
            charades.start(self.v)
        while self.v.charades["now"]["seen"] < len(now["acts"]):
            charades.another(self.v, 0)
        with self.assertRaises(ValueError):
            charades.another(self.v, 0)
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        charades.guess(self.v, 0, wrong[1])
        page = charades.page(self.v)
        self.assertEqual((page["now"]["over"], page["now"]["right"], page["good"], page["now"]["target"]["id"]), (True, False, 0, now["target"]))
        now = self.begin(2)
        charades.guess(self.v, 2, now["target"])
        page = charades.page(self.v)
        self.assertEqual((page["now"]["right"], page["good"], page["yours"]), (True, 1, True))
        self.assertNotIn("{", page["now"]["end"] + page["now"]["sat"])

    def test_your_turn(self):
        for number in range(1, 30, 2):
            now = self.begin(number)
            keys = charades.true_of(self.v, self.v.people[now["target"]])
            three = next(t for t in itertools.combinations(keys, 3) if charades._fits(self.v, t) == [now["target"]])
            for key in three:
                if not self.v.charades["now"]["over"]:
                    charades.act(self.v, number, key)
            page = charades.page(self.v)
            self.assertTrue(page["now"]["right"])
            self.assertEqual(page["now"]["acts"][-1]["no"], "")
            self.assertNotRegex(str([page["now"]["end"]] + [a["says"] for a in page["now"]["acts"]]), r"\{")
        self.assertTrue(page["star"])
        self.begin(31)
        for number, key in [(31, "juggling"), (31, None), (31, ["dog"]), (30, "dog"), (True, "dog")]:
            with self.assertRaises(ValueError):
                charades.act(self.v, number, key)
        for key in ("cap", "bare", "straw"):                                  # nobody's got three hats
            charades.act(self.v, 31, key)
        page = charades.page(self.v)["now"]
        self.assertEqual((page["over"], page["right"], page["acts"][1]["left"]), (True, False, 0))

    def test_going_home(self):
        for n in range(charades.A_DAY):
            charades.start(self.v)
            self.v.charades["now"]["over"] = True
        self.assertEqual(charades.page(self.v)["more"], 0)
        with self.assertRaises(ValueError):
            charades.start(self.v)
        self.v.run(DAY)
        self.assertIsNone(charades.page(self.v)["now"])
        charades.start(self.v)
        old = json.loads(self.v.dumps())
        del old["charades"]
        self.assertEqual(charades.tally(Village.from_dict(old)), (0, False))


class Hopscotch(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_there_is_always_a_way_and_every_rule_matters(self):
        met = set()
        for many, secret in ((2, False), (3, False), (2, True), (3, True)):
            for n in range(12):
                grid, rules = hopscotch._chalk(random.Random(n), many, secret)
                self.assertEqual((len(rules), sum(bool(r.get("secret")) for r in rules)), (many + secret, int(secret)))
                way = hopscotch._quickest(grid, rules)
                self.assertTrue(hopscotch.LONGER <= len(way) <= hopscotch.LONGEST and len(set(way)) == len(way) and way[-1] < hopscotch.WIDE)
                for i, to in enumerate(way):
                    self.assertIn(to, hopscotch._next_to(way[:i]))
                    self.assertFalse(any(hopscotch._breaks(r, grid, way[:i], to) for r in rules))
                met |= {r["kind"] for r in rules}
        self.assertEqual(met, set(hopscotch.RULES))

    def test_getting_home_six_times(self):
        for n in range(1, hopscotch.STAR + 1):
            hopscotch.start(self.v)
            now = self.v.hopscotch["now"]
            self.assertEqual(len({r["who"] for r in now["rules"]}), len(now["rules"]))
            for to in hopscotch._quickest(now["grid"], now["rules"]):
                hopscotch.hop(self.v, now["number"], to)
            shown = hopscotch.page(self.v)["now"]
            self.assertEqual((shown["shouts"], any(r["secret"] for r in shown["rules"])), ([], n > 3))
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            hopscotch.hop(self.v, now["number"], "home")
            page = hopscotch.page(self.v)
            self.assertEqual((page["now"]["right"], page["good"], page["star"]), (True, n, n >= hopscotch.STAR))
            self.assertNotRegex(json.dumps([page["now"]["end"], page["now"]["rules"]]).replace("}", "").replace("{\"id\"", ""), r"[{]")
            if not page["more"]:
                with self.assertRaises(ValueError):
                    hopscotch.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(hopscotch.page(self.v)["now"])

    def test_a_secret_comes_out_in_the_end(self):
        self.v.hopscotch = dict(hopscotch._book(self.v), good=3)
        hopscotch.start(self.v)
        now = self.v.hopscotch["now"]
        secret = now["rules"][-1]
        self.assertNotIn(hopscotch.RULES[secret["kind"]][1][:12], json.dumps(hopscotch.page(self.v), ensure_ascii=False))
        # Go along until there's a hop that breaks the secret one and nothing else, and then keep on doing it.
        path = []
        for to in hopscotch._quickest(now["grid"], now["rules"][:-1]):
            if hopscotch._breaks(secret, now["grid"], path, to):
                break
            hopscotch.hop(self.v, now["number"], to)
            path.append(to)
        for n in range(1, hopscotch.SHOUTS + 1):
            self.assertEqual(hopscotch.page(self.v)["now"]["rules"][-1]["secret"], n <= hopscotch.BLURT)
            hopscotch.hop(self.v, now["number"], to)
            self.assertEqual(self.v.hopscotch["now"]["path"], path)
        page = hopscotch.page(self.v)
        self.assertEqual((page["now"]["over"], page["now"]["right"], page["good"], len(page["now"]["shouts"])), (True, False, 3, hopscotch.SHOUTS))
        with self.assertRaises(ValueError):
            hopscotch.hop(self.v, now["number"], to)

    def test_nonsense(self):
        for do in (lambda: hopscotch.hop(self.v, 0, 32), lambda: hopscotch.back(self.v, 0)):
            with self.assertRaises(ValueError):
                do()
        hopscotch.start(self.v)
        for number, to in [(1, 32), (False, 32), (None, 32), (0, 0), (0, "home"), (0, -1), (0, 35), (0, True), (0, "32"), (0, None), (0, [32])]:
            with self.assertRaises(ValueError):
                hopscotch.hop(self.v, number, to)
        way = hopscotch._quickest(self.v.hopscotch["now"]["grid"], self.v.hopscotch["now"]["rules"])
        for to in way[:3]:
            hopscotch.hop(self.v, 0, to)
        with self.assertRaises(ValueError):
            hopscotch.hop(self.v, 0, way[1])
        hopscotch.back(self.v, 0)
        self.assertEqual(self.v.hopscotch["now"]["path"], way[:2])
        hopscotch.back(self.v, 0, True)
        self.assertEqual(self.v.hopscotch["now"]["path"], [])
        old = json.loads(self.v.dumps())
        del old["hopscotch"]
        self.assertEqual(hopscotch.tally(Village.from_dict(old)), (0, False))


class Footprints(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_everybody_has_feet(self):
        art = (Path(__file__).parent.parent / "slumber/web/footprints.js").read_text(encoding="utf-8")
        for kind in footprints.KINDS:
            self.assertRegex(art, rf"(?m)^  {kind}\(o")
        for kind, wild in footprints.FOUND.items():
            self.assertIn(kind, footprints.KINDS)
            self.assertIn(wild, wildlife.CREATURES)
        self.assertGreaterEqual(len(footprints.about(Village(8, date(2027, 1, 5), warm_up=0))), 8)

    def test_you_can_always_see_who_was_on_top(self):
        for many in (3, 4):
            for n in range(25):
                lines = footprints._lines(random.Random(n), many)
                trails = [footprints._steps(line, [other for other in lines if other is not line], 90, False, lines[k + 1:]) for k, line in enumerate(lines)]
                for i, a in enumerate(lines):
                    for j, b in enumerate(lines[i + 1:], i + 1):
                        spot = footprints._cross(a, b)
                        for steps in (trails[i], trails[j]):
                            self.assertLess(min(math.dist(spot, step[:2]) for step in steps), 19)
                for steps in trails:                                         # nobody treads on their own feet
                    self.assertGreater(min(math.dist(a[:2], b[:2]) for a, b in zip(steps, steps[1:])), 40)

    def test_six_patches(self):
        for n in range(1, footprints.STAR + 1):
            footprints.start(self.v)
            now = self.v.footprints["now"]
            shown = footprints.page(self.v)["now"]
            self.assertNotIn("truth", shown)
            order = [t["kind"] for t in now["trails"]]
            self.assertEqual((len(order), len(set(order))), (3 if n <= footprints.HARDER else 4,) * 2)
            footprints.say(self.v, now["number"], order[::-1])
            self.assertEqual((self.v.footprints["now"]["tries"][0]["been"], self.v.footprints["now"]["tries"][0]["placed"]), (len(order), len(order) % 2))
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            footprints.say(self.v, now["number"], order)
            page = footprints.page(self.v)
            self.assertEqual((page["now"]["right"], page["now"]["truth"], page["good"], page["star"]), (True, order, n, n >= footprints.STAR))
            self.assertNotRegex(" ".join(page["now"]["story"]), r"[{}]")
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    footprints.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(footprints.page(self.v)["now"])

    def test_nonsense_and_three_goes(self):
        with self.assertRaises(ValueError):
            footprints.say(self.v, 0, [])
        footprints.start(self.v)
        with self.assertRaises(ValueError):
            footprints.start(self.v)
        order = [t["kind"] for t in self.v.footprints["now"]["trails"]]
        for number, some in [(1, order), (False, order), (None, order), (0, None), (0, order[:2]), (0, order[:2] + order[:1]), (0, order[:2] + ["yeti"]), (0, order[:2] + [["fox"]]), (0, "fox")]:
            with self.assertRaises(ValueError):
                footprints.say(self.v, number, some)
        wrong = [k for k in footprints.KINDS if k not in order]
        footprints.say(self.v, 0, wrong[:3])
        with self.assertRaises(ValueError):
            footprints.say(self.v, 0, wrong[:3])
        for n in (1, 2):
            footprints.say(self.v, 0, order[:2] + [wrong[n]])
        now = footprints.page(self.v)["now"]
        self.assertEqual((now["over"], now["right"], now["truth"], [t["been"] for t in now["tries"]]), (True, False, order, [0, 2, 2]))
        old = json.loads(self.v.dumps())
        del old["footprints"]
        self.assertEqual(footprints.tally(Village.from_dict(old)), (0, False))


class TheTugOfWar(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def match(self, knows=True):
        """One match. Whoever knows what's coming always shouts the right thing, and whoever doesn't always gets it wrong."""
        tugofwar.start(self.v)
        now = self.v.tug["now"]
        best = max(itertools.combinations(now["pool"], tugofwar.TEAM), key=lambda team: tugofwar.pull(now["weights"], now["pairs"], team))
        tugofwar.choose(self.v, now["number"], list(best))
        while not self.v.tug["now"]["over"]:
            now, shown = self.v.tug["now"], tugofwar.page(self.v)["now"]
            does, shows, tell = tugofwar.coming(self.v, now)
            self.assertEqual((shown["shows"], shown["tell"]), (shows, tell))
            self.assertNotIn("does", shown)                              # it's only what it looks like
            call = {"heave": "dig", "dig": "breathe", "breathe": "heave"}[does] if knows else {"heave": "breathe", "dig": "heave", "breathe": "dig"}[does]
            if now["breath"] < {"heave": 2, "dig": 1}.get(call, 0):
                call = "breathe"
            tugofwar.shout(self.v, now["number"], now["beat"], call)
            self.assertNotRegex(self.v.tug["now"]["last"]["said"] + tell, r"[{}]")
            self.v = Village.from_dict(json.loads(self.v.dumps()))
        return self.v.tug["now"]

    def test_everything_has_something_said_about_it(self):
        self.assertEqual({(a, b) for a, b, moved in tugofwar.SAID}, set(itertools.product(tugofwar.CALLS, repeat=2)))
        self.assertEqual(set(tugofwar.TELLS), set(tugofwar.CALLS))
        self.assertTrue(tugofwar.BOLD | tugofwar.STRAIGHT <= set(words.TRAITS))

    def test_five_matches(self):
        for n in range(1, tugofwar.STAR + 1):
            now = self.match()
            self.assertEqual((now["won"], now["ends"]), (True, [1, 1]))
            self.assertNotRegex(now["home"], r"[{}]")
            page = tugofwar.page(self.v)
            self.assertEqual((page["won"], page["star"], page["played"]), (n, n >= tugofwar.STAR, n))
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    tugofwar.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(tugofwar.page(self.v)["now"])
        self.v.tug["today"] = 0
        now = self.match(knows=False)
        self.assertEqual((now["won"], tugofwar.tally(self.v)), (False, (tugofwar.STAR, True)))

    def test_nonsense(self):
        with self.assertRaises(ValueError):
            tugofwar.choose(self.v, 0, [])
        tugofwar.start(self.v)
        with self.assertRaises(ValueError):
            tugofwar.start(self.v)
        now = self.v.tug["now"]
        self.assertFalse(set(now["pool"]) & set(now["them"]))
        team = now["pool"][:5]
        with self.assertRaises(ValueError):
            tugofwar.shout(self.v, 0, 0, "heave")                        # there's nobody on the end of it yet
        for number, some in [(1, team), (False, team), (0, None), (0, team[:4]), (0, [team[0]] * 5), (0, team[:4] + now["them"][:1]), (0, team[:4] + [[team[4]]]), (0, "p1p2p")]:
            with self.assertRaises(ValueError):
                tugofwar.choose(self.v, number, some)
        tugofwar.choose(self.v, 0, team)
        for number, beat, call in [(1, 0, "dig"), (0, 1, "dig"), (0, False, "dig"), (0, None, "dig"), (0, 0, "push"), (0, 0, None), (0, 0, ["dig"])]:
            with self.assertRaises(ValueError):
                tugofwar.shout(self.v, number, beat, call)
        self.v.tug["now"]["breath"] = 0
        for call in ("heave", "dig"):
            with self.assertRaises(ValueError):
                tugofwar.shout(self.v, 0, 0, call)
        tugofwar.shout(self.v, 0, 0, "breathe")
        old = json.loads(self.v.dumps())
        del old["tug"]
        self.assertEqual(tugofwar.tally(Village.from_dict(old)), (0, False))


class MindingTheBaby(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def evening(self, sure=True):
        """One evening. If you aren’t sure, you go by the notes, and by what hasn’t worked."""
        babysitting.start(self.v)
        number, before = self.v.babysitting["now"]["number"], self.v.dumps()
        while True:
            now = babysitting.page(self.v)["now"]
            if now["over"]:
                return now
            self.assertNotIn("all", now)                                 # it isn't given away
            saved = self.v.babysitting["now"]
            truth = babysitting.meaning(self.v, saved["key"], saved["visit"])[now["noise"]]
            used = [want for noise, want in now["notes"].items() if noise != now["noise"]]
            left = [w for w in babysitting.WANTS if w not in used + now["wrong"].get(now["noise"], [])]
            clue = [w for w in left if babysitting.WANTS[w][3].format(b=now["name"]) == now["hint"]]
            guess = now["notes"].get(now["noise"]) or (clue + [w for w in left if w == now["before"].get(now["noise"])] + left)[0]
            babysitting.give(self.v, number, truth if sure else guess)
            self.v = Village.from_dict(json.loads(self.v.dumps()))

    def test_every_baby_is_different(self):
        self.assertEqual(set(babysitting.HOBBIES), set(words.HOBBIES))
        self.assertEqual(set(babysitting.TRAITS), set(words.TRAITS))
        art = (Path(__file__).parent.parent / "slumber/web/babysitting.js").read_text(encoding="utf-8")
        for noise in babysitting.NOISES:
            self.assertIn(f"  {noise}: [\"#", art)
        for want in babysitting.WANTS:
            self.assertIn(f"  {want}(c, put) {{", art)
        seen = set()
        for key in ("p1", "p2", "p3", "p4"):
            before = babysitting.meaning(self.v, key, 0)
            self.assertEqual(sorted(before.values()), sorted(babysitting.WANTS))
            after = babysitting.meaning(self.v, key, 1)
            self.assertEqual(sum(before[n] != after[n] for n in before), 3)
            self.assertEqual(sorted(after.values()), sorted(babysitting.WANTS))
            seen.add(tuple(before.values()))
        self.assertEqual(len(seen), 4)

    def test_five_asleep(self):
        for n in range(1, babysitting.STAR + 1):
            now = self.evening()
            self.assertEqual((now["asleep"], now["goes"], now["done"]), (True, babysitting.NEED, babysitting.NEED))
            self.assertNotRegex(" ".join([now["out"], now["home"], now["last"]["said"], *self.v.babysitting["now"]["looks"]]), r"[{}]")
            page = babysitting.page(self.v)
            self.assertEqual((page["got"], page["star"]), (n, n >= babysitting.STAR))
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    babysitting.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(babysitting.page(self.v)["now"])

    def test_you_can_do_it_by_finding_out(self):
        asleep = 0
        for n in range(12):
            asleep += self.evening(sure=False)["asleep"]
            self.v.babysitting["today"] = 0
        self.assertGreaterEqual(asleep, 7)
        self.assertTrue(any(known["visits"] > 1 for known in self.v.babysitting["known"].values()))

    def test_nonsense_and_nobody_small(self):
        with self.assertRaises(ValueError):
            babysitting.give(self.v, 0, "bottle")
        babysitting.start(self.v)
        with self.assertRaises(ValueError):
            babysitting.start(self.v)
        now = self.v.babysitting["now"]
        truth = babysitting.meaning(self.v, now["key"], 0)[now["noises"][0]]
        wrong = next(w for w in babysitting.WANTS if w != truth)
        for number, want in [(1, truth), (False, truth), (None, truth), (0, None), (0, "gin"), (0, [truth]), (0, 3)]:
            with self.assertRaises(ValueError):
                babysitting.give(self.v, number, want)
        babysitting.give(self.v, 0, wrong)
        with self.assertRaises(ValueError):
            babysitting.give(self.v, 0, wrong)                           # once was enough
        self.assertEqual(babysitting.page(self.v)["now"]["wrong"], {now["noises"][0]: [wrong]})
        old = json.loads(self.v.dumps())
        del old["babysitting"]
        self.v = Village.from_dict(old)
        self.assertEqual(babysitting.tally(self.v), (0, False))
        for p in self.v.living():                                        # everybody has grown up
            if p.age(self.v.today()) < 10:
                p.born = "2010-01-01"
        now = self.evening()
        self.assertEqual((now["grand"], len(now["parents"]), now["asleep"]), (True, 1, True))
        self.assertNotRegex(now["out"] + now["home"], r"[{}]")


class TheWaitingRoom(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_there_is_only_one_answer(self):
        self.assertEqual(set(waitingroom.TRAITS), set(words.TRAITS))
        self.assertEqual(set(waitingroom.SORRY), set(words.TRAITS))
        self.assertEqual(set(waitingroom.HOBBIES), set(words.HOBBIES))
        for size in (4, 5, 6):
            for n in range(12):
                folk, dice = [f"p{i}" for i in range(size)], random.Random(n)
                fibber = None if size == 4 else dice.choice(folk)
                order, said = waitingroom._puzzle(dice, folk, fibber)
                self.assertEqual(waitingroom.orders(said, int(size > 4)), [tuple(order)])
                self.assertEqual([who for who in folk if not waitingroom.true(*said[who], who, order)], [fibber] * bool(fibber))

    def test_five_without_a_tut(self):
        for n in range(1, waitingroom.STAR + 2):
            waitingroom.start(self.v)
            with self.assertRaises(ValueError):
                waitingroom.start(self.v)
            page = waitingroom.page(self.v)["now"]
            self.assertNotIn("order", page)                              # it isn't given away
            self.assertNotIn("fibber", page)
            self.assertEqual((len(page["folk"]), page["fib"]), (4 if n == 1 else 5 if n <= waitingroom.STAR else 6, n > 1))
            now = self.v.waitingroom["now"]
            if now["fibber"]:
                self.assertNotIn("honest", self.v.people[now["fibber"]].traits)
            self.assertNotRegex(" ".join([*now["says"].values(), *now["matter"].values()]), r"[{}]")
            for who in now["order"]:
                self.v = Village.from_dict(json.loads(self.v.dumps()))
                waitingroom.send(self.v, n - 1, who)
            page = waitingroom.page(self.v)
            self.assertEqual((page["got"], page["star"], page["now"]["perfect"], page["now"]["order"]), (n, n >= waitingroom.STAR, True, now["order"]))
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    waitingroom.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(waitingroom.page(self.v)["now"])

    def test_tutting_and_other_nonsense(self):
        with self.assertRaises(ValueError):
            waitingroom.send(self.v, 0, "p1")
        waitingroom.start(self.v)
        order = self.v.waitingroom["now"]["order"]
        for number, who in [(1, order[0]), (False, order[0]), (None, order[0]), (0, None), (0, "p9999"), (0, [order[0]]), (0, 3)]:
            with self.assertRaises(ValueError):
                waitingroom.send(self.v, number, who)
        waitingroom.send(self.v, 0, order[2])
        waitingroom.send(self.v, 0, order[0])
        with self.assertRaises(ValueError):
            waitingroom.send(self.v, 0, order[0])                        # they’ve gone in
        waitingroom.send(self.v, 0, order[2])
        self.assertFalse(waitingroom.page(self.v)["now"]["over"])
        waitingroom.send(self.v, 0, order[3])
        page = waitingroom.page(self.v)
        self.assertEqual((page["now"]["over"], page["now"]["perfect"], page["now"]["tuts"], page["got"]), (True, False, 3, 0))
        with self.assertRaises(ValueError):
            waitingroom.send(self.v, 0, order[1])
        old = json.loads(self.v.dumps())
        del old["waitingroom"]
        self.assertEqual(waitingroom.tally(Village.from_dict(old)), (0, False))


class HaircutsInTheKitchen(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_what_they_ask_for(self):
        for traits in (haircut.CHAT, haircut.LIKED, haircut.HATED):
            self.assertEqual(set(traits), set(words.TRAITS))
        before, seen = haircut.grown(self.v, 0), set()
        for key in haircut.WISHES:
            want = haircut.wish(key, before)
            self.assertEqual(len(want), haircut.BITS)
            self.assertTrue(all(3 <= w <= was for w, was in zip(want, before)))
            self.assertEqual(haircut.how_far(want, want), 0)
            self.assertGreater(haircut.how_far(before, want), 6)       # doing nothing is never good enough
            seen.add(tuple(want))
        self.assertEqual(len(seen), len(haircut.WISHES))
        # Too short is worse than too long.
        want = haircut.wish("dandelion", before)
        self.assertGreater(haircut.how_far([w - 3 for w in want], want), haircut.how_far([w + 3 for w in want], want))

    def test_five_good_ones(self):
        who = []
        for n in range(1, haircut.STAR + 1):
            haircut.start(self.v)
            with self.assertRaises(ValueError):
                haircut.start(self.v)
            now = haircut.page(self.v)["now"]
            who.append(now["who"]["id"])
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            haircut.finish(self.v, now["number"], now["wish"])
            page = haircut.page(self.v)
            self.assertEqual((page["got"], page["star"], page["now"]["how"], page["cuts"][0]["cut"]), (n, n >= haircut.STAR, "good", now["wish"]))
            self.assertNotRegex(" ".join([now["asks"], *now["chat"], page["now"]["said"]]), r"[{}]")
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    haircut.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(haircut.page(self.v)["now"])
        self.assertEqual(len(set(who)), haircut.STAR)                   # it takes a month to grow

    def test_a_bad_one_and_other_nonsense(self):
        with self.assertRaises(ValueError):
            haircut.finish(self.v, 0, [0] * haircut.BITS)
        haircut.start(self.v)
        now = haircut.page(self.v)["now"]
        was = now["grown"]
        for number, cut in [(1, now["wish"]), (False, now["wish"]), (None, now["wish"]), (0, None), (0, "short"), (0, []), (0, was), (0, [0] * 55), (0, [w + 1 for w in was]), (0, [-1] * 56), (0, [1.5] * 56), (0, [True] * 56), (0, [None] * 56)]:
            with self.assertRaises(ValueError):
                haircut.finish(self.v, number, cut)
        news = len(self.v.chronicle)
        haircut.finish(self.v, 0, [0] * haircut.BITS)
        page = haircut.page(self.v)
        self.assertEqual((page["got"], page["now"]["how"], len(self.v.chronicle)), (0, "bad", news + 1))
        with self.assertRaises(ValueError):
            haircut.finish(self.v, 0, now["wish"])
        old = json.loads(self.v.dumps())
        del old["haircuts"]
        self.assertEqual(haircut.tally(Village.from_dict(old)), (0, False))


class AParcelForNextDoor(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_everything_that_might_be_in_one(self):
        art = (Path(__file__).parent.parent / "slumber/web/nextdoor.js").read_text(encoding="utf-8")
        for key, thing in nextdoor.THINGS.items():
            self.assertEqual(len(thing), 9)
            self.assertIn(f"\n    {key}() {{", art)
            self.assertIn(thing[7], ["", *words.HOBBIES])
            for way, place in nextdoor.PLACE.items():
                self.assertIn(thing[place], nextdoor.NOTICE[way])
        self.assertEqual({thing[7] for thing in nextdoor.THINGS.values()} - {""}, set(words.HOBBIES))
        self.assertEqual(set(nextdoor.RIGHT), set(words.TRAITS))
        self.assertEqual(set(nextdoor.SPOILT), set(nextdoor.DO))

    def test_there_is_always_a_way_to_be_sure(self):
        easy, folk = 0, nextdoor._neighbours(self.v)
        for number in range(400):
            real, might, spoilt = nextdoor._pack(self.v, number, folk[number % len(folk)], [])
            self.assertEqual((len(set(might)), len({nextdoor.THINGS[key][1] for key in might})), (6, 1))
            self.assertIn(real, might)
            self.assertLessEqual(len(spoilt), 2)
            sure = nextdoor.certain(real, might, spoilt)
            self.assertTrue(sure)
            easy += sure == 1
        self.assertLess(easy, 20)                                       # it hardly ever only takes the one sniff

    def test_taking_them_in(self):
        for n in range(1, nextdoor.STAR + 1):
            nextdoor.start(self.v)
            with self.assertRaises(ValueError):
                nextdoor.start(self.v)
            now = nextdoor.page(self.v)["now"]
            person = self.v.people[now["who"]["id"]]
            self.assertTrue(self.v.is_adult(person) and person.home and not person.you)
            self.assertIsNone(now["real"])                              # it doesn't tell the browser
            for way in [way for way, _, done in now["ways"] if not done][:3]:
                nextdoor.poke(self.v, now["number"], way)
            now = nextdoor.page(self.v)["now"]
            self.assertEqual((now["left"], len(now["noticed"])), (0, 3))
            with self.assertRaises(ValueError):
                nextdoor.poke(self.v, now["number"], "lift")
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            nextdoor.say(self.v, now["number"], self.v.parcels["now"]["real"])
            page = nextdoor.page(self.v)
            self.assertEqual((page["got"], page["star"], page["had"][0]["right"]), (n, n >= nextdoor.STAR, True))
            self.assertNotIn("{", page["now"]["said"])
            if page["more"] == 0:
                with self.assertRaises(ValueError):
                    nextdoor.start(self.v)
                self.v.run(DAY)
                self.assertIsNone(nextdoor.page(self.v)["now"])
        self.assertEqual(len({one["key"] for one in nextdoor.page(self.v)["had"]}), nextdoor.STAR)

    def test_getting_it_wrong_and_other_nonsense(self):
        with self.assertRaises(ValueError):
            nextdoor.poke(self.v, 0, "shake")
        nextdoor.start(self.v)
        now = self.v.parcels["now"]
        for number, way in [(1, "lift"), (True, "lift"), ("0", "lift"), (None, "lift"), (0, "open"), (0, None), (0, ["lift"]), *((0, way) for way in now["spoilt"])]:
            with self.assertRaises(ValueError):
                nextdoor.poke(self.v, number, way)
        elsewhere = next(key for key in nextdoor.THINGS if key not in now["might"])
        for key in (elsewhere, None, ["hen"], "nothing"):
            with self.assertRaises(ValueError):
                nextdoor.say(self.v, 0, key)
        wrong = next(key for key in now["might"] if key != now["real"])
        nextdoor.say(self.v, 0, wrong)
        page = nextdoor.page(self.v)
        self.assertEqual((page["got"], page["wrong"], page["now"]["real"][0], page["now"]["guess"]), (0, 1, now["real"], wrong))
        with self.assertRaises(ValueError):
            nextdoor.say(self.v, 0, now["real"])
        old = json.loads(self.v.dumps())
        del old["parcels"]
        self.assertEqual(nextdoor.tally(Village.from_dict(old)), (0, False))

    def test_the_people_near_you(self):
        resident.move_in(self.v, MovingIn.FORM)
        me = resident.you(self.v)
        folk = nextdoor._neighbours(self.v)
        self.assertTrue(folk and all(p.home != me.home and not p.you for p in folk))
        nextdoor.start(self.v)
        nextdoor.say(self.v, 0, self.v.parcels["now"]["real"])
        person = self.v.people[self.v.parcels["now"]["who"]]
        self.assertTrue(any("took in a parcel" in m[3] for m in person.memories))


class ABedtimeStory(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def begin(self):
        child = bedtime.listeners(self.v)[0]
        bedtime.start(self.v, child.id, bedtime.heroes(self.v, child)[0].id)
        return self.v.stories_told["now"]

    def best(self, now, sleepy=True):
        """Every way that it could go, to find one that gets them off to sleep, or one that certainly doesn't."""
        if now["awake"] <= 0 or len(now["picks"]) == 6:
            return [] if (now["awake"] <= 0) == sleepy else None
        for key in bedtime.choices(self.v, now):
            awake, keen, _ = bedtime.after(now, len(now["picks"]), key)
            rest = self.best(dict(now, awake=awake, keen=keen, picks=[*now["picks"], key]), sleepy)
            if rest is not None:
                return [key, *rest]

    def test_somebody_to_tell_it_to(self):
        for p in bedtime.listeners(self.v):
            self.assertTrue(2 <= p.age(self.v.today()) <= 11)
            heroes = bedtime.heroes(self.v, p)
            self.assertEqual((len(heroes), p in heroes), (3, False))
        for p in self.v.living():
            if p.age(self.v.today()) < 18:
                p.alive = False
        self.assertTrue(all(self.v.is_adult(p) for p in bedtime.listeners(self.v)))
        self.assertTrue(self.begin()["said"])

    def test_it_can_always_be_done(self):
        art = (Path(__file__).parent.parent / "slumber/web/bedtime.js").read_text(encoding="utf-8")
        for number in range(60):
            now = dict(self.begin(), number=number)
            self.assertIsNotNone(self.best(now), number)
            self.assertIsNotNone(self.best(now, sleepy=False), number)
            for kind in bedtime.DOES:                           # but not by only ever doing the one thing
                one = now
                while one["awake"] > 0 and len(one["picks"]) < 6:
                    key = next(k for k, line in bedtime.PAGES[len(one["picks"])][1].items() if line[0] == kind and k not in (now["want"], now["not_"]))
                    awake, keen, _ = bedtime.after(one, len(one["picks"]), key)
                    one = dict(one, awake=awake, keen=keen, picks=[*one["picks"], key])
                self.assertGreater(one["awake"], 0, kind)
            self.v.stories_told = None
        for ask, page in bedtime.PAGES:
            self.assertEqual(sorted(kind for kind, _, _ in page.values()), ["cosy", "cosy", "silly", "silly", "wild", "wild"])
            for key in page:
                self.assertIn(f" {key}() {{", art)
        self.assertEqual(set(bedtime.WANTS), {*bedtime.PAGES[1][1], *bedtime.PAGES[2][1]})
        self.assertEqual(set(bedtime.THEM), set(bedtime.PAGES[2][1]))

    def test_telling_them(self):
        for n in range(1, bedtime.STAR + 1):
            now = self.begin()
            before = self.v.dumps()
            self.assertEqual(len({bedtime.PAGES[0][1][key][0] for key, _ in bedtime.page(self.v)["now"]["ways"]}), 3)
            self.assertEqual(before, self.v.dumps())
            self.v = Village.from_dict(json.loads(before))
            for page, key in enumerate(self.best(now)):
                bedtime.tell(self.v, page, key)
                self.assertNotRegex(" ".join(bedtime.page(self.v)["now"]["lines"] + [bedtime.page(self.v)["now"]["says"]]), r"[{}]")
            end = bedtime.page(self.v)
            self.assertEqual((end["now"]["over"], end["now"]["ways"], end["books"][0]["slept"], bedtime.tally(self.v)), ("asleep", [], True, (n, n >= bedtime.STAR)))
            self.assertNotIn(now["who"], [p["id"] for p in end["folk"]])
            bedtime.stop(self.v)
            self.v.minute += DAY
        self.assertEqual(sum("nothing but a story" in line["text"] for line in self.v.chronicle), 1)

    def test_keeping_them_up(self):
        for page, key in enumerate(self.best(self.begin(), sleepy=False)):
            bedtime.tell(self.v, page, key)
        end = bedtime.page(self.v)
        self.assertEqual((end["now"]["over"], len(end["books"][0]["lines"]), bedtime.tally(self.v)), ("up", 6, (0, False)))
        with self.assertRaises(ValueError):
            bedtime.tell(self.v, 6, "yawn")

    def test_not_making_it_up(self):
        child = bedtime.listeners(self.v)[0]
        hero = bedtime.heroes(self.v, child)[0].id
        for who, about in ((None, hero), ("p999", hero), ([child.id], hero), (child.id, child.id), (child.id, None), (child.id, [hero])):
            with self.assertRaises(ValueError):
                bedtime.start(self.v, who, about)
        with self.assertRaises(ValueError):
            bedtime.tell(self.v, 0, "house")
        now = self.begin()
        ways = bedtime.choices(self.v, now)
        other = next(key for key in bedtime.PAGES[0][1] if key not in ways)
        for page, key in ((0, other), (0, "moon"), (0, None), (0, [ways[0]]), (1, ways[0]), ("0", ways[0]), (False, ways[0])):
            with self.assertRaises(ValueError):
                bedtime.tell(self.v, page, key)
        old = json.loads(self.v.dumps())
        del old["stories_told"]
        self.assertEqual(bedtime.tally(Village.from_dict(old)), (0, False))


class CatWatching(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=2)

    def test_they_get_about(self):
        found, art = set(), (Path(__file__).parent.parent / "slumber/web/catwatch.js").read_text(encoding="utf-8")
        for hour in range(24 * 6):
            out = [k for k in (catwatch.doing(self.v, n)["key"] for n in range(5)) if k not in ("bed", "dark", "hedge")]
            self.assertLessEqual(max([out.count(k) for k in out], default=0), 2)
            for number, cat in enumerate(self.v.cats):
                before = self.v.dumps() if hour < 3 else ""
                now = catwatch.doing(self.v, number)
                self.assertEqual(before, self.v.dumps() if hour < 3 else "")
                self.assertEqual(now, catwatch.doing(self.v, number))
                self.assertNotRegex(now["text"], r"[{}]|at \.|at ,")
                self.assertNotIn(now["key"], ("wall", "tree", "path", "hunt", "wash") if self.v.is_dark() else ("dark",))
                found.add(now["key"])
            self.v.run(60)
        self.assertGreaterEqual(len(found), catwatch.STAR)          # so there's a star to be had in less than a week
        for key in catwatch.DOINGS:
            self.assertIn(f"    {key}() {{", art)

    def test_nobody_goes_out_in_the_rain(self):
        self.v.run((13 * 60 - self.v.minute) % DAY)
        self.v.weather = dict(self.v.weather, am="rain", pm="rain")
        for hour in range(6):
            for number in range(5):
                self.assertNotIn(catwatch.doing(self.v, number)["key"], catwatch.FINE)
            self.v.minute += 60

    def test_going_over_to_one(self):
        now = catwatch.doing(self.v, 2)["key"]
        self.assertEqual((catwatch.tally(self.v), catwatch.look(self.v, 2), catwatch.look(self.v, 2)), ((0, False), "new", ""))
        self.assertEqual([(s["key"], s["cat"]) for s in catwatch.seen(self.v) if s["cat"] is not None], [(now, 2)])
        for number in (5, -1, None, "2", True, [2]):
            with self.assertRaises(ValueError):
                catwatch.look(self.v, number)
        self.v.cats[4]["seen"] = list(catwatch.DOINGS)[:10]
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertTrue(catwatch.tally(again)[1])


class CatLabels(unittest.TestCase):
    def setUp(self):
        self.v = Village(5, date(2026, 6, 1), warm_up=0)
        self.v.run(8 * 60)
        self.homes = sorted({p.home for p in self.v.living() if self.v.is_adult(p)})
        self.cat = cats.tidy(self.v.cats[0])
        self.cat.update(home=self.homes[0], known=False, aliases={self.homes[1]: "Kevin"}, meals=dict.fromkeys(self.homes[:2], 9), round=[])

    def _at(self, home):
        return next(p for p in self.v.living() if p.home == home and self.v.is_adult(p))

    def test_what_people_write(self):
        for asks in labels.QUESTIONS:
            self.assertIn(self.cat["name"], labels.tie(self.v, 0, asks))
            for n, home in enumerate(self.homes[:5]):
                for dish in (words.CAT_DINNERS[n * 3 % len(words.CAT_DINNERS)], "another"):          # the second time, they've said it already
                    labels.fed(self.v, self.cat, home, self._at(home), dish)
            said = labels.page(self.v, self.cat)["said"]
            self.assertEqual(len(said), 5)
            self.assertFalse(any("{" in one["text"] for one in said))
            if asks == "name":
                self.assertIn("Kevin", said[1]["text"])

    def test_showing_everybody(self):
        labels.tie(self.v, 0, "owner")
        labels.fed(self.v, self.cat, self.homes[0], self._at(self.homes[0]), "kippers")
        self.assertFalse(labels.can_show(self.v, self.cat))
        with self.assertRaises(ValueError):
            labels.show(self.v, 0)
        labels.fed(self.v, self.cat, self.homes[1], self._at(self.homes[1]), "kippers")
        self.assertTrue(labels.can_show(self.v, self.cat))
        self.assertIs(labels.news(self.v), self.cat)
        labels.read(self.v, 0)
        self.assertIsNone(labels.news(self.v))
        labels.show(self.v, 0)
        self.assertIn("“Kevin”", self.v.chronicle[-1]["text"])
        self.assertFalse(labels.can_show(self.v, self.cat))
        labels.take_off(self.v, 0)
        self.assertIsNone(labels.page(self.v, self.cat))

    def test_out_and_about(self):
        """People do write on them, all by themselves, and there's only so much room."""
        for n in range(5):
            labels.tie(self.v, n, "owner")
        self.v.run(8 * DAY)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(json.dumps(cats.board(again)), json.dumps(cats.board(self.v)))
        for cat in self.v.cats:
            said = labels.page(self.v, cat)["said"]
            self.assertLessEqual(len(said), labels.FULL)
            self.assertEqual(len({one["who"]["id"] for one in said}), len(said))
        self.assertGreater(sum(len(cat["label"]["said"]) for cat in self.v.cats), 8)

    def test_nonsense(self):
        for number, asks in ((9, "owner"), (-1, "owner"), (True, "owner"), ("0", "owner"), (0, "rude"), (0, None), (0, [])):
            with self.assertRaises(ValueError):
                labels.tie(self.v, number, asks)
        with self.assertRaises(ValueError):
            labels.take_off(self.v, 1)


class Snowman(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(6, date(2026, 12, 1))
        for _ in range(30 * 24):
            if cls.v.snowman:
                break
            cls.v.run(60)

    def test_a_whole_life(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        whole = v.snowman["name"]
        name = whole.split(",")[0]
        self.assertTrue(any(whole in l["text"] for l in v.chronicle))
        sizes = [1]
        for _ in range(120 * 24):
            v.run(60)
            if not v.snowman or v.snowman["name"] != whole:
                break
            sizes.append(v.snowman["size"])
        self.assertLess(min(sizes), 0.7)
        self.assertEqual(v.thawed[0]["name"], whole)
        self.assertTrue(any("has gone, after" in l["text"] and name in l["text"] for l in v.chronicle))

    def test_dressing(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        for part in snowman.page(v)["parts"]:
            for option in part["options"]:
                snowman.dress(v, part["key"], option["key"])
                self.assertTrue(snowman.on_the_map(v))
        for part, choice in (("hat", "crown"), ("legs", "two"), ("size", 9), ("nose", None)):
            with self.assertRaises(ValueError):
                snowman.dress(v, part, choice)
        snowman.dress(v, "hat", "borrowed0")
        owner = v.people[v.snowman["lenders"][0][0]]
        v.run(2 * DAY)
        self.assertTrue(any(owner.name in l["text"] and "back" in l["text"] and l["kind"] == "snowman" for l in v.chronicle))

    def test_none_in_summer(self):
        v = Village(6, date(2026, 6, 1), warm_up=2)
        self.assertIsNone(v.snowman)
        self.assertIsNone(snowman.page(v)["man"])
        with self.assertRaises(ValueError):
            snowman.dress(v, "hat", "bucket")

    def test_words(self):
        self.assertEqual(set(words.SNOW_REMARKS), set(words.TRAITS))


class Skating(unittest.TestCase):
    @staticmethod
    def draw(path, steps=90, shake=0, seed=1):
        dice = random.Random(seed)
        return [[186 + 90 * x + dice.uniform(-shake, shake), 118 + 90 * y + dice.uniform(-shake, shake)] for x, y in (path(i / steps) for i in range(steps + 1))]

    @staticmethod
    def corners(*spots):
        def path(t):
            i = min(len(spots) - 2, int(t * (len(spots) - 1)))
            k = t * (len(spots) - 1) - i
            return tuple(a + (b - a) * k for a, b in zip(spots[i], spots[i + 1]))
        return path

    @classmethod
    def setUpClass(cls):
        turn = 2 * math.pi
        heart = lambda t: (math.sin(turn * t) ** 3, -(13 * math.cos(turn * t) - 5 * math.cos(2 * turn * t) - 2 * math.cos(3 * turn * t) - math.cos(4 * turn * t)) / 17)
        cls.shapes = dict(circle=lambda t: (math.sin(turn * t), math.cos(turn * t)), eight=lambda t: (math.sin(turn * t), math.sin(2 * turn * t) / 2),
                          spiral=lambda t: (math.sin(17 * t) * (0.1 + 0.9 * t), math.cos(17 * t) * (0.1 + 0.9 * t)), heart=heart,
                          star=cls.corners(*[(math.sin(i * 2 * turn / 5), -math.cos(i * 2 * turn / 5)) for i in range(6)]),
                          triangle=cls.corners((0, -1), (0.9, 0.7), (-0.9, 0.7), (0, -1)), square=cls.corners((-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8), (-0.8, -0.8)),
                          line=lambda t: (2 * t - 1, 0.3 * t), wave=lambda t: (3 * t - 1.5, 0.4 * math.sin(2 * turn * t)),
                          zigzag=cls.corners((-1.5, 0.5), (-0.9, -0.5), (-0.3, 0.5), (0.3, -0.5), (0.9, 0.5), (1.5, -0.5)))
        cls.v = Village(3, date(2026, 12, 1))
        while not skating.is_open(cls.v):
            cls.v.run(30)

    def test_shapes(self):
        for kind, path in self.shapes.items():
            for shake in (0, 1, 2):
                for seed in range(4):
                    self.assertEqual(skating.figure(skating.measure(self.draw(path, shake=shake, seed=seed))), kind, (kind, shake))
            self.assertEqual(skating.figure(skating.measure(self.draw(path)[::-1])), kind)

    def test_marks(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        fell = 0
        for path in self.shapes.values():
            for skater in skating.skaters(v):
                r = skating.skate(v, self.draw(path), skater.id)
                self.assertEqual(len(r["judges"]), 3)
                self.assertTrue(all(0 < j["mark"] <= 6 and j["id"] != skater.id for j in r["judges"]))
                fell += r["fell"] is not None
        self.assertTrue(0 < fell < 40, fell)
        self.assertEqual(len(skating.page(v)["best"]), skating.KEPT)
        self.assertTrue(skating.on_the_map(v))
        self.assertLessEqual(sum(l["kind"] == "skating" for l in v.chronicle), 2)
        while skating.frozen(v):
            v.run(60)
        self.assertFalse(skating.on_the_map(v))
        with self.assertRaises(ValueError):
            skating.skate(v, self.draw(self.shapes["circle"]), "p1")

    def test_nonsense(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        good, who = self.draw(self.shapes["circle"]), skating.skaters(v)[0].id
        for points in (None, [], "circle", good * 9, [[5, 5]] * 40, [[1e9, 1]] * 20, [[float("nan"), 1]] * 20, [["1", 1]] * 20, [[1]] * 20, [[True, 1]] * 20):
            with self.assertRaises(ValueError):
                skating.skate(v, points, who)
        for nobody in ("p9999", None, 3):
            with self.assertRaises(ValueError):
                skating.skate(v, good, nobody)

    def test_people_go_too(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        seen = 0
        while skating.frozen(v):
            v.run(20)
            seen += any(p.activity == "skating" and p.place == "pond" for p in v.living())
        self.assertTrue(seen)

    def test_words(self):
        self.assertEqual(set(words.SKATE_TASTES), set(words.TRAITS))


class TheFete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 7, 10), warm_up=2)
        cls.v.run(12.5 * 60 - cls.v.minute % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def told(self, v):
        return [l["text"] for l in v.chronicle if l["kind"] == "fete"]

    def test_the_cake(self):
        v = self.copy()
        cake = fete.current(v)["cake"]
        self.assertEqual(fete.page(v)["cake"]["weight"], "")
        for pounds, ounces in ((0, 0), (1, 16), (-1, 4), (1.5, 0), ("2", 3), (True, 1), (None, 2)):
            with self.assertRaises(ValueError):
                fete.guess(v, pounds, ounces)
        fete.guess(v, *divmod(cake["weight"], 16))
        with self.assertRaises(ValueError):
            fete.guess(v, 1, 1)
        v.run(4 * 60)
        self.assertEqual(fete.page(v)["cake"]["winner"], "you")
        self.assertTrue(any("exactly as guessed" in t for t in self.told(v)))

    def test_without_you(self):
        v = self.copy()
        v.run(5 * 60)
        self.assertTrue(any("won the cake" in t for t in self.told(v)))
        self.assertTrue(any("the vicar" in t for t in self.told(v)))
        self.assertTrue(fete.page(v)["done"])
        v.run(9 * DAY)
        self.assertFalse(fete.page(v)["on"])

    def test_the_dogs(self):
        v = self.copy()
        dogs = fete.current(v)["dogs"]
        for prize, who in (("best", dogs[0]["id"]), ("waggiest", "p9999"), (None, None)):
            with self.assertRaises(ValueError):
                fete.award(v, prize, who)
        for prize in words.DOG_PRIZES:
            self.assertTrue(fete.award(v, prize, dogs[0]["id"]))
        with self.assertRaises(ValueError):
            fete.award(v, "waggiest", dogs[1]["id"])
        self.assertTrue(any("won every prize" in t for t in self.told(v)))
        v.run(5 * 60)
        self.assertFalse(any("the vicar" in t for t in self.told(v)))

    def test_the_coconuts(self):
        v = self.copy()
        for hits in (-1, 5, 2.0, True, None, "3"):
            with self.assertRaises(ValueError):
                fete.shy(v, hits)
        for hits in (0, 1, 4, 4):
            fete.shy(v, hits)
        self.assertEqual(sum("coconuts" in t for t in self.told(v)), 1)
        v.run(5 * 60)
        with self.assertRaises(ValueError):
            fete.shy(v, 1)

    def test_careful_people_guess_best(self):
        off = {"honest": [], "daring": []}
        for seed in range(60):
            v = Village(seed, date(2027, 7, 10), warm_up=0)
            cake = fete.current(v)["cake"]
            self.assertNotIn(cake["weight"], [g["guess"] for g in cake["book"]])
            for g in cake["book"]:
                if g["trait"] in off:
                    off[g["trait"]].append(abs(math.log(g["guess"] / cake["weight"])))
        self.assertLess(3 * sum(off["honest"]) / len(off["honest"]), sum(off["daring"]) / len(off["daring"]))

    def test_nobody_has_a_dog(self):
        v = Village(2, date(2027, 7, 10), warm_up=0)
        for p in v.living():
            p.dog = ""
        v.run(20 * 60)
        self.assertEqual(fete.page(v)["dogs"], [])
        self.assertTrue(self.told(v))

    def test_words(self):
        self.assertEqual(set(words.CAKE_GUESSERS), set(words.TRAITS))
        self.assertEqual(len(words.SHY_SAYS), fete.COCONUTS)


class EasterEggs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 3, 28), warm_up=2)
        cls.v.run((9 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_without_you(self):
        v = self.copy()
        v.run(7 * 60)
        self.assertEqual(len(eggs.left(eggs.current(v))), eggs.LEFT)
        self.assertTrue(any("won the egg hunt" in l["text"] and "Four eggs are still" in l["text"] for l in v.chronicle))
        self.assertTrue(all(e.get("clue") or e["note"] for e in eggs.page(v)["eggs"]))
        v.run(8 * DAY)
        self.assertFalse(eggs.page(v)["on"])
        self.assertEqual(eggs.on_the_map(v), [])

    def test_all_of_them(self):
        v = self.copy()
        for n in (-1, 12, True, None, "1", 1.0):
            with self.assertRaises(ValueError):
                eggs.find(v, n)
        for n in range(eggs.MANY):
            self.assertEqual(eggs.find(v, n)["left"], eggs.MANY - 1 - n)
        with self.assertRaises(ValueError):
            eggs.find(v, 3)
        self.assertTrue(any("Every one of them" in l["text"] for l in v.chronicle))
        v.run(7 * 60)
        self.assertTrue(any("against children" in l["text"] for l in v.chronicle))

    def test_hiding_places(self):
        for seed in range(25):
            v = Village(seed, date(2027, 3, 28), warm_up=0)
            v.run((8 * 60 - v.minute) % DAY)
            found = eggs.current(v)["eggs"]
            self.assertEqual(len(found), eggs.MANY)
            self.assertEqual(len({e["style"] for e in found}), eggs.MANY)
            for i, e in enumerate(found):
                self.assertNotIn(v.map.get(int(e["x"]), int(e["y"])), ("~", None), (seed, e["spot"]))
                for other in found[:i]:
                    self.assertGreater(math.dist((e["x"], e["y"]), (other["x"], other["y"])), 1, (seed, e["spot"], other["spot"]))

    def test_words(self):
        self.assertGreaterEqual(len(words.EGG_NOTES), eggs.MANY)


class PancakeDay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 2, 9), warm_up=2)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def news(self, v):
        v.run(3 * 60)
        return [l["text"] for l in v.chronicle if "Pancake Race" in l["text"]][-1]

    def test_without_you(self):
        v = self.copy()
        race = pancakes.page(v)
        self.assertEqual(len(race["runners"]), pancakes.RUNNERS)
        first = race["order"][0]                    # two of them can have the same time, and then it is by a nose
        self.assertEqual(first["time"], min(r["time"] for r in race["runners"]))
        self.assertTrue(self.news(v).startswith(first["name"]))
        self.assertEqual(pancakes.page(v)["record"]["time"], first["time"])
        v.run(DAY)
        self.assertFalse(pancakes.page(v)["on"])

    def test_with_you(self):
        v = self.copy()
        for seconds in (0, 11, 9999, None, "20", True, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                pancakes.run(v, seconds)
        self.assertEqual(pancakes.run(v, 90)["place"], 5)
        self.assertEqual(pancakes.run(v, 15.04)["place"], 0)
        self.assertEqual(pancakes.run(v, 60)["best"], 15.0)
        self.assertTrue(self.news(v).startswith("A visitor won the Pancake Race in 15.0 seconds"))
        with self.assertRaises(ValueError):
            pancakes.run(v, 20)

    def test_words(self):
        self.assertEqual(set(words.PANCAKE_PACE), set(words.TRAITS))
        self.assertEqual(set(words.PANCAKE_TALK), set(words.TRAITS))
        self.assertEqual(len(words.PANCAKE_PLACES), pancakes.RUNNERS + 1)


class Diaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 5, 10), warm_up=6)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_some_people_keep_one(self):
        books = diaries.shelf(self.v)["books"]
        self.assertEqual(len({b["where"] for b in books}), len(books))
        self.assertTrue(4 < len(books) < len(self.v.living()) * 0.6)
        for book in books:
            pages = diaries.read(self.copy(), book["id"])["pages"]
            self.assertTrue(all(p["text"] and "{" not in p["text"] for p in pages))

    def test_it_tells_the_truth(self):
        """Whatever the village is saying, the owner writes down what really happened."""
        v, seen = self.copy(), 0
        for _ in range(12):
            v.run(DAY)
            for story in v.stories:
                book = v.diaries.get(story["who"])
                text = next((t for m, t in book["pages"] if m // DAY == story["t"] // DAY), "") if book else ""
                if text and not story.get("invented"):
                    seen += f"I {diaries._wording(story['versions'][0])}" in text
        self.assertGreater(seen, 3)

    def test_they_notice(self):
        v = self.copy()
        pid = diaries.shelf(v)["books"][0]["id"]
        for day in range(diaries.PATIENCE):
            diaries.read(v, pid)
            diaries.read(v, pid)                   # twice in one day is no worse than once
            v.run(DAY)
            last = v.diaries[pid]["pages"][-1][1]
            self.assertTrue(any(last.startswith(t) for t in sum(words.DIARY_SUSPICION, words.DIARY_HIDING)), last)
        with self.assertRaises(ValueError):
            diaries.read(v, pid)
        self.assertTrue(next(b for b in diaries.shelf(v)["books"] if b["id"] == pid)["hidden"])
        v.run(diaries.HIDDEN * DAY)
        diaries.read(v, pid)

    def test_nobody_at_all(self):
        for pid in ("nobody", None, 7):
            with self.assertRaises(ValueError):
                diaries.read(self.v, pid)

    def test_words(self):
        self.assertEqual(set(words.DIARY_WENT), set(words.TRAITS))
        self.assertEqual(set(words.DIARY_MUSINGS), set(words.TRAITS))


class TheJigsaw(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 5, 10), warm_up=1)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def nearly(self):
        v = self.copy()
        while jigsaw.loose(v):
            jigsaw.play(v, "place", jigsaw.loose(v)[0])
        return v

    def test_left_to_themselves(self):
        v = self.copy()
        v.run(30 * DAY)
        news = [l["text"] for l in v.chronicle if "jigsaw" in l["text"]]
        self.assertTrue(any("apart from one piece" in t for t in news))
        self.assertTrue(any("has finished the jigsaw" in t for t in news))
        self.assertGreater(v.jigsaw["number"], 0)

    def test_nobody_mentions_the_missing_piece(self):
        page = jigsaw.page(self.v)
        self.assertEqual(len(page["loose"]) + len(page["done"]), jigsaw.PIECES - 1)
        self.assertNotIn("missing", page)
        self.assertEqual(page["suspects"], [])

    def test_somebody_has_it(self):
        v = self.nearly()
        page = jigsaw.page(v)
        self.assertEqual(page["stage"], "missing")
        coats = [v.people[p["id"]].coat for p in page["suspects"]]
        self.assertEqual((len(coats), sum(f"a {c} coat" in page["clue"] for c in coats)), (4, 1))
        for p in page["suspects"]:
            if p["id"] != v.jigsaw["who"]:
                self.assertIn("No jigsaw", jigsaw.play(v, "ask", who=p["id"]))
                with self.assertRaises(ValueError):
                    jigsaw.play(v, "ask", who=p["id"])
        jigsaw.play(v, "ask", who=v.jigsaw["who"])
        page = jigsaw.page(v)
        self.assertEqual((page["stage"], len(page["done"])), ("finished", jigsaw.PIECES))
        with self.assertRaises(ValueError):
            jigsaw.play(v, "help")

    def test_silly_moves(self):
        v = self.copy()
        for n in (-1, 30, True, None, "3", 2.0, v.jigsaw["missing"]):
            with self.assertRaises(ValueError):
                jigsaw.play(v, "place", n)
        for do, who in (("ask", v.jigsaw["who"]), ("ask", None), ("eat", None)):
            with self.assertRaises(ValueError):
                jigsaw.play(v, do, who=who)

    def test_help_alone_is_enough(self):
        v = self.copy()
        while jigsaw.loose(v):
            self.assertTrue(jigsaw.play(v, "help"))

    def test_every_picture_can_be_painted(self):
        drawn = (Path(__file__).parent.parent / "slumber" / "web" / "jigsaw.js").read_text(encoding="utf-8")
        for key, _ in words.JIGSAWS:
            self.assertIn(f"{key}: [", drawn)


class TheMuseum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 1, 5), warm_up=0)
        cls.v.run(70 * DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_it_fills_up(self):
        shelf = museum.page(self.v)["shelf"]
        self.assertEqual(len(shelf), museum.SPACES)
        self.assertEqual(len({e["id"] for e in shelf}), museum.SPACES)
        self.assertFalse([e for e in shelf if "{" in e["label"] + e["truth"]])
        self.assertGreater(sum(bool(e["truth"]) for e in shelf), 2)
        self.assertEqual(len(museum.page(self.v)["comments"]), 3)

    def test_putting_a_label_right(self):
        v = self.copy()
        wrong = next(e for e in museum.page(v)["shelf"] if e["truth"])
        museum.speak_up(v, "correct", wrong["id"])
        now = next(e for e in museum.page(v)["shelf"] if e["id"] == wrong["id"])
        self.assertEqual((now["label"], now["legend"], now["truth"]), (wrong["truth"], wrong["label"], ""))
        with self.assertRaises(ValueError):
            museum.speak_up(v, "correct", wrong["id"])

    def test_gold_stars(self):
        v = self.copy()
        oldest = [e["id"] for e in museum.page(v)["shelf"]]
        for number in oldest[:museum.KEEPSAKES]:
            museum.speak_up(v, "keep", number)
        with self.assertRaises(ValueError):
            museum.speak_up(v, "keep", oldest[-1])
        v.run(40 * DAY)
        left = [e["id"] for e in museum.page(v)["shelf"]]
        self.assertEqual(left[:museum.KEEPSAKES], oldest[:museum.KEEPSAKES])
        self.assertNotIn(oldest[museum.KEEPSAKES], left)
        museum.speak_up(v, "keep", left[0])
        museum.speak_up(v, "keep", left[-1])

    def test_a_snowman_is_remembered(self):
        v = self.copy()
        v.thawed = [dict(name="Gerald", nose="carrot", days=3, on=v.today().isoformat())]
        v.run(7 * DAY)
        self.assertIn("Gerald", next(e for e in museum.page(v)["shelf"] if e["drawing"] == "carrot")["label"])

    def test_do_not_touch(self):
        first = museum.page(self.v)["shelf"][0]["id"]
        for do, number in (("keep", 0), ("keep", None), ("keep", "1"), ("keep", True), ("lick", first)):
            with self.assertRaises(ValueError):
                museum.speak_up(self.v, do, number)

    def test_everything_has_a_picture(self):
        drawn = (Path(__file__).parent.parent / "slumber" / "web" / "museum.js").read_text(encoding="utf-8")
        for drawing in ["carrot"] + [o[0] for o in words.MUSEUM_FIRST] + [o[0] for o in words.MUSEUM_OBJECTS.values()]:
            self.assertIn(f"    {drawing}(c) {{", drawn)
        self.assertLessEqual(set(words.MUSEUM_OBJECTS), {i["key"] for i in words.INCIDENTS})
        self.assertEqual(set(words.MUSEUM_COMMENTS), set(words.TRAITS))


class TheBellTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 5, 10), warm_up=1)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_a_band(self):
        page = bells.page(self.v)
        self.assertEqual((page["why"], len({p["id"] for p in page["band"]})), ("", bells.BELLS - 1))
        self.assertEqual(page, bells.page(self.copy()))
        keen = sum(p.hobby == "bell-ringing" for p in self.v.living() if 12 <= p.age(self.v.today()) <= 80)
        self.assertEqual(sum(p["keen"] for p in page["band"]), min(keen, bells.BELLS - 1))

    def test_ringing(self):
        v = self.copy()
        for off in (0, 60, 100, 200, 600):
            self.assertIn(bells.rung(v, "hunt", off)["said"], words.BELL_SAID)
        self.assertEqual(bells.page(v)["best"], {"hunt": 0})
        self.assertEqual(len([l for l in v.chronicle if l["text"] in words.BELL_NEWS + words.BELL_COMPLAINTS]), 1)       # not more than one a day
        for piece, off in (("hunt", -1), ("hunt", 601), ("hunt", None), ("hunt", "5"), ("hunt", True), ("hunt", float("nan")), ("tune", 5), (None, 5)):
            with self.assertRaises(ValueError):
                bells.rung(v, piece, off)

    def test_not_at_night(self):
        v = self.copy()
        v.run(12 * 60)
        self.assertTrue(bells.page(v)["why"])
        with self.assertRaises(ValueError):
            bells.rung(v, "rounds", 5)

    def test_words(self):
        self.assertEqual(len(words.BELL_LEVELS), len(words.BELL_SAID))
        self.assertEqual(len(words.BELL_LEVELS), len(words.BELL_QUOTES))
        self.assertEqual(words.BELL_LEVELS[-1], bells.WORST)
        self.assertLessEqual(set(words.BELL_LEAN), set(words.TRAITS))


class BoxingDay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2026, 12, 26), warm_up=1)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def news(self, v):
        v.run(4 * 60)
        return [l["text"] for l in v.chronicle if l["text"].startswith("Boxing Day football")][-1]

    def test_the_two_ends(self):
        ends = football.ends(self.v)
        self.assertEqual(len(ends["top"]) + len(ends["bottom"]), len([p for p in self.v.living() if p.home and not p.guest]))
        self.assertFalse({p.home for p in ends["top"]} & {p.home for p in ends["bottom"]})
        self.assertLess(abs(len(ends["top"]) - len(ends["bottom"])), 10)
        page = football.page(self.v)
        self.assertEqual((len(page["sides"]["top"]), len(page["sides"]["bottom"])), (5, 5))
        self.assertEqual(page, football.page(self.copy()))

    def test_without_you(self):
        v = self.copy()
        self.assertNotIn("penalties", self.news(v))
        self.assertEqual(len(football.page(v)["past"]), 1)
        with self.assertRaises(ValueError):
            football.played(v, "top", 5, 5)
        v.run(DAY)
        self.assertEqual((football.page(v)["on"], len(football.page(v)["past"])), (False, 1))

    def test_with_you(self):
        for end, scored, saved, how, winner in (("top", 4, 3, "won", "top"), ("top", 1, 0, "lost", "bottom"), ("bottom", 5, 5, "won", "bottom"), ("bottom", 3, 2, "drew", "")):
            v = self.copy()
            for wrong in (("up", 1, 1), ("top", 6, 1), ("top", 1, -1), ("top", "3", 1), ("top", True, 1), ("top", 1.0, 1), (None, 1, 1)):
                with self.assertRaises(ValueError):
                    football.played(v, *wrong)
            self.assertEqual(football.played(v, end, scored, saved)["how"], how)
            with self.assertRaises(ValueError):
                football.played(v, end, 5, 5)
            self.assertIn("penalties", self.news(v))
            self.assertEqual(football.page(v)["past"][0]["winner"], winner)

    def test_words(self):
        self.assertLessEqual(set(words.FOOTBALL_STRAIGHT) | set(words.FOOTBALL_TALK), set(words.TRAITS))
        for line in words.FOOTBALL_NOTES:
            self.assertIn("{a}", line)


class TwelfthNight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 1, 5), warm_up=1)
        cls.v.run((16 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def sing(self, v, well):
        """Sing to all three, as well or as badly as possible."""
        for i, tree in enumerate(wassail.current(v)["trees"]):
            first, second = [next(n for n, style in enumerate(order) if (style == tree["temper"]) == well) for order in wassail._lines(v, i)]
            self.assertEqual(wassail.sing(v, i, first, second)["liked"], 2 if well else 0)

    def test_the_trees(self):
        page = wassail.page(self.v)
        self.assertEqual(page, wassail.page(self.copy()))
        self.assertTrue(page["open"])
        self.assertEqual(len({t["name"] for t in page["trees"]}), 3)
        self.assertNotIn("temper", json.dumps(page))                    # that would be telling
        self.assertGreater(len({t["temper"] for t in self.v.orchard["trees"]}), 1)

    def test_singing_and_apples(self):
        baskets = []
        for well in (True, False):
            v = self.copy()
            for wrong in ((3, 0, 0), (-1, 0, 0), (0, 4, 0), (0, "1", 0), (0, True, 0), (None, 0, 0), (0, 0, 1.0)):
                with self.assertRaises(ValueError):
                    wassail.sing(v, *wrong)
            self.sing(v, well)
            with self.assertRaises(ValueError):
                wassail.sing(v, 0, 0, 0)
            v.run(4 * 60)
            self.assertTrue(any("was new this year" in l["text"] for l in v.chronicle))
            with self.assertRaises(ValueError):
                wassail.sing(v, 1, 0, 0)
            v.run(DAY)
            self.assertTrue(wassail.page(v)["waiting"])
            v.minute += DAY * (date(2027, 10, 21) - v.today()).days      # the summer, in a hurry
            v.minute += 11 * 60 - v.minute % DAY
            wassail.watch(v)
            wassail.watch(v)
            page = wassail.page(v)
            self.assertEqual((len(page["past"]), page["past"][0]["you"], page["waiting"]), (1, True, False))
            baskets.append(page["past"][0]["baskets"])
        self.assertGreater(baskets[0], baskets[1] * 2)

    def test_without_you(self):
        v = self.copy()
        v.run(4 * 60)
        self.assertTrue(all(t["sung"] and not t["sung"]["you"] for t in v.orchard["trees"]))
        self.assertTrue(any("sang to the apple trees" in l["text"] for l in v.chronicle))
        self.assertFalse(any("was new this year" in l["text"] for l in v.chronicle))

    def test_words(self):
        self.assertEqual(set(words.TREE_HINTS), set(wassail.STYLES))
        self.assertEqual(len(words.WASSAIL_VERSES), 3)
        lines = [line for verse in words.WASSAIL_VERSES for choices in verse for line in choices.values()]
        self.assertEqual((len(lines), len(set(lines))), (24, 24))


class MindingTheShop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 5, 10), warm_up=1)             # a Monday
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_the_queue(self):
        page = counter.page(self.v)
        self.assertEqual((page["why"], len(page["queue"]), page["score"]), ("", counter.QUEUE, 0))
        self.assertEqual(page, counter.page(self.copy()))
        self.assertNotIn("wanted", page)                                 # that would be telling
        self.assertEqual(len(page["shelves"]), counter.ROOM)
        self.assertLessEqual(set(self.v.counter["wanted"]), set(page["shelves"]))
        v, asked = self.copy(), []
        for _ in range(4):
            asked += counter.current(v)["wanted"]
            v.run(DAY)
        self.assertEqual(len(set(asked)), 4 * counter.QUEUE)             # nothing twice in the same few days
        self.assertIn(page["customer"]["clue"], words.SHELVES[self.v.counter["wanted"][0]])

    def test_everything_right(self):
        v = self.copy()
        for item in list(counter.current(v)["wanted"]):
            self.assertTrue(counter.serve(v, item)["done"])
        page = counter.page(v)
        self.assertEqual((page["score"], page["best"], page["verdict"]), (12, 12, words.COUNTER_VERDICTS[0]))
        self.assertTrue(any(l["text"] in words.COUNTER_NEWS for l in v.chronicle))
        with self.assertRaises(ValueError):
            counter.serve(v, "tea")
        before = set(v.counter["wanted"])
        v.run(DAY)
        page = counter.page(v)
        self.assertEqual((page["score"], page["at"], page["best"]), (0, 0, 12))
        self.assertFalse(before & set(v.counter["wanted"]))

    def test_two_tries(self):
        v = self.copy()
        wanted = counter.current(v)["wanted"]
        wrong = next(i for i in counter.page(v)["shelves"] if i not in wanted)
        first = counter.page(v)["customer"]
        self.assertEqual(counter.serve(v, wrong)["wanted"], "")
        second = counter.page(v)["customer"]
        self.assertEqual(first["id"], second["id"])
        self.assertNotEqual(first["clue"], second["clue"])
        self.assertTrue(counter.serve(v, wanted[0])["right"])
        self.assertEqual(counter.page(v)["score"], 1)
        counter.serve(v, wrong)
        self.assertEqual(counter.serve(v, wrong)["wanted"], wanted[1])
        self.assertEqual((counter.page(v)["score"], counter.page(v)["at"]), (1, 2))
        for silly in (None, 3, "gunpowder", ["tea"], True):
            with self.assertRaises(ValueError):
                counter.serve(v, silly)

    def test_shut(self):
        v = self.copy()
        v.run(8 * 60)
        self.assertTrue(counter.page(v)["why"])
        with self.assertRaises(ValueError):
            counter.serve(v, "tea")
        v.run(5 * DAY + 16 * 60)                                       # Sunday morning
        self.assertEqual(v.today().weekday(), 6)
        self.assertEqual((counter.page(v)["why"], counter.page(v)["customer"]), ("the shop is shut today", None))

    def test_words(self):
        clues = [clue for each in words.SHELVES.values() for clue in each]
        self.assertEqual(len(clues), len(set(clues)))
        for item, each in words.SHELVES.items():
            self.assertGreaterEqual(len(each), 3)
            for clue in each:
                self.assertNotIn(item, clue.lower())
        self.assertLessEqual(set(words.COUNTER_OPENINGS), set(words.TRAITS))
        script = (Path(counter.__file__).parent / "web" / "counter.js").read_text(encoding="utf-8")
        for item in words.SHELVES:
            self.assertIn(f'"{item}": c =>', script)


class TheMarsh(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2027, 1, 1), warm_up=1)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def way(self, v):
        """The shortest dry way, by somebody who has seen the map."""
        bogs, came, edge = set(marsh.current(v)["bogs"]), {marsh.START: None}, [marsh.START]
        while edge:
            cell = edge.pop(0)
            for n in marsh.around(cell, corners=False):
                if n not in came and n not in bogs:
                    came[n] = cell
                    edge.append(n)
        path, cell = [], marsh.GOAL
        while cell != marsh.START:
            path.append(cell)
            cell = came[cell]
        return path[::-1]

    def test_the_ground(self):
        page = marsh.page(self.v)
        self.assertEqual((page["why"], page["trod"], page["bogs"], len(page["party"])), ("", {marsh.START: 0}, [], 9))
        self.assertEqual(page, marsh.page(self.copy()))
        self.assertEqual(len(marsh.around(0)), 3)
        self.assertEqual(len(marsh.around(marsh.SIZE + 1)), 8)
        self.assertEqual(len(marsh.around(marsh.SIZE - 1, corners=False)), 2)
        for day in range(200):                                           # there is always a way
            self.assertTrue(marsh._passable(set(marsh._lay(self.v, day))))

    def test_leading_everybody_across(self):
        v = self.copy()
        for cell in self.way(v):
            got = marsh.step(v, cell)
            self.assertFalse(got["bog"])
        page = marsh.page(v)
        self.assertEqual((got["done"], page["done"], page["walks"], page["dry"], page["boots"]), (True, True, 1, 1, 0))
        for again in (lambda: marsh.step(v, marsh.START), lambda: marsh.sniff(v)):
            with self.assertRaises(ValueError):
                again()
        v.run(4 * 60)
        self.assertTrue(any("without the loss of a single wellington" in l["text"] for l in v.chronicle))

    def test_falling_in(self):
        v = self.copy()
        for wrong in (-1, marsh.SIZE ** 2, "3", None, True, 2.0, marsh.GOAL):
            with self.assertRaises(ValueError):
                marsh.step(v, wrong)
        bogs = marsh.current(v)["bogs"]
        for cell in self.way(v):
            marsh.step(v, cell) if cell != marsh.GOAL else None
            bog = next((b for b in bogs if b in marsh.around(cell, corners=False)), None)
            if bog is not None:
                break
        self.assertTrue(marsh.step(v, bog)["bog"])
        self.assertEqual((marsh.page(v)["boots"], marsh.page(v)["sunk"], marsh.page(v)["at"]), (1, [bog], cell))
        with self.assertRaises(ValueError):
            marsh.step(v, bog)

    def test_something_sticking_out_of_it(self):
        found, day = {}, self.v.minute // DAY
        for later in range(60):
            bogs = marsh._lay(self.v, day + later)
            cell, key = marsh._leave(self.v, day + later, bogs, [])
            self.assertIn(cell, marsh._reached(set(bogs)))              # you can always get to it
            self.assertNotIn(cell, [marsh.GOAL, marsh.START, *bogs])
            found[key] = found.get(key, 0) + 1
        self.assertEqual(set(found), set(marsh.FINDS))
        self.assertIsNone(marsh._leave(self.v, day, marsh._lay(self.v, day), list(marsh.FINDS)))
        v = self.copy()
        there, key = marsh.page(v)["find"]
        bogs, edge, came = set(marsh.current(v)["bogs"]), [marsh.START], {marsh.START: None}
        while there not in came:
            cell = edge.pop(0)
            for n in marsh.around(cell, corners=False):
                if n not in came and n not in bogs and n != marsh.GOAL:
                    came[n] = cell
                    edge.append(n)
        path = [there]
        while came[path[-1]] is not None:
            path.append(came[path[-1]])
        for cell in path[::-1][1:]:
            said = marsh.step(v, cell)["said"]
        self.assertIn(marsh.FINDS[key][1], said)
        self.assertEqual((marsh.page(v)["find"], marsh.page(v)["got"]), (None, [[key, *marsh.FINDS[key]]]))
        self.assertNotIn(marsh.FINDS[key][1], marsh.step(v, there)["said"])
        v.run(DAY)
        self.assertEqual([one[0] for one in marsh.page(v)["got"]], [key])
        self.assertNotEqual(marsh.page(v)["find"][1], key)
        art = (Path(__file__).parent.parent / "slumber/web/marsh.js").read_text(encoding="utf-8")
        for key in marsh.FINDS:
            self.assertIn(f"    {key}() {{", art)

    def test_a_walk_that_was_already_going(self):
        v = self.copy()
        marsh.current(v)
        for key in ("find", "got"):                                     # it was started before there was anything to find
            v.marsh.pop(key, None)
        for cell in self.way(v):
            marsh.step(v, cell)
        self.assertEqual((marsh.page(v)["done"], marsh.page(v)["got"], marsh.page(v)["find"]), (True, [], None))

    def test_the_dog_is_never_wrong(self):
        v = self.copy()
        for cell in self.way(v)[:-1]:
            marsh.step(v, cell)
        for _ in range(marsh.SNIFFS):
            marsh.sniff(v)
        self.assertLessEqual(set(marsh.page(v)["sniffed"]), set(v.marsh["bogs"]))

    def test_not_in_the_dark(self):
        v = self.copy()
        marsh.page(v)
        v.run(8 * 60)
        self.assertTrue(marsh.page(v)["why"])
        with self.assertRaises(ValueError):
            marsh.step(v, marsh.START)
        self.assertTrue(any("into a bog" in l["text"] for l in v.chronicle))
        v.run(DAY - 2 * 60)
        self.assertEqual(marsh.page(v)["on"], False)
        v.run(DAY - 6 * 60)
        self.assertEqual((marsh.page(v)["newyear"], len(marsh.page(v)["party"])), (False, 4))


class TheJarInThePorch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 5, 10), warm_up=20)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def slip(self, v, kind):
        """Put a slip of a particular kind in the jar, from the first person who could have written it."""
        dice = random.Random(1)
        for p in v.living():
            for k, other, thing in hopes._possible(v, p, dice):
                if k == kind:
                    s = dict(n=900, kind=k, who=p.id, other=other, thing=thing, line=0, since=v.minute // DAY, asked=-1, wrong=[], found=False)
                    v.hopes["slips"] = [s]
                    return s, p
        return None, None

    def test_the_jar(self):
        page = hopes.page(self.v)
        self.assertEqual(len(page["slips"]), hopes.SLIPS)
        self.assertEqual(page, hopes.page(self.copy()))
        for slip in page["slips"]:
            self.assertEqual((slip["who"], slip["favour"]), (None, ""))        # that would be telling
        self.assertEqual(len({s["who"] for s in self.v.hopes["slips"]}), hopes.SLIPS)

    def test_guessing(self):
        v = self.copy()
        slip = hopes.page(v)["slips"][0]["n"]
        who = next(s["who"] for s in v.hopes["slips"] if s["n"] == slip)
        wrong = next(p.id for p in v.living() if p.id != who)
        for n, name in ((slip, "nobody"), (slip, None), (slip, 3), (99999, wrong), ("1", wrong), (True, wrong), (None, wrong)):
            with self.assertRaises(ValueError):
                hopes.guess(v, n, name)
        with self.assertRaises(ValueError):
            hopes.grant(v, slip)
        self.assertFalse(hopes.guess(v, slip, wrong)["right"])
        with self.assertRaises(ValueError):
            hopes.guess(v, slip, who)                                      # one a day
        v.hopes["slips"][0]["asked"] = -1
        self.assertTrue(hopes.guess(v, slip, who)["right"])
        self.assertEqual(hopes.page(v)["slips"][0]["who"]["id"], who)
        before = len(v.chronicle)
        hopes.grant(v, slip)
        self.assertEqual(len(v.chronicle), before + 1)
        self.assertEqual((hopes.page(v)["many"], len(hopes.page(v)["slips"])), (1, hopes.SLIPS - 1))
        with self.assertRaises(ValueError):
            hopes.grant(v, slip)
        v.run(DAY)
        self.assertEqual(len(hopes.page(v)["slips"]), hopes.SLIPS)          # somebody else has been by

    def test_it_really_happens(self):
        for kind in words.HOPES:
            v = self.copy()
            if kind == "sorry":
                a, b = next((a, b) for a in v.living() for b in v.living() if v.is_adult(a) and v.is_adult(b) and not v.related(a, b))
                v.bonds["|".join(sorted((a.id, b.id)))] = dict(kind="feud", since=v.minute, cause="a hedge")
            if kind == "birthday":
                p = v.living()[0]
                p.born = p.born[:5] + (v.today() + timedelta(days=5)).isoformat()[5:]
            slip, p = self.slip(v, kind)
            self.assertIsNotNone(slip, kind)
            slip["found"] = True
            said = hopes.grant(v, 900)["said"]
            self.assertNotIn("{", said)
            self.assertIn(p.first, said)
            if kind in ("hat", "coat", "dog", "hobby"):
                self.assertEqual(getattr(p, kind), slip["thing"])
            if kind == "friend":
                self.assertGreaterEqual(v.people[slip["other"]].relations[p.id], 45)
            if kind == "sorry":
                self.assertNotIn("|".join(sorted((p.id, slip["other"]))), v.bonds)
            v.run(2 * DAY)
            Village.from_dict(json.loads(v.dumps()))

    def test_clues_come_out_slowly(self):
        v = self.copy()
        slip, _ = self.slip(v, "coat")
        self.assertEqual(len(hopes._clues(v, slip)), 1)
        slip["since"] -= 2
        self.assertEqual(len(hopes._clues(v, slip)), 2)
        slip["since"] -= 9
        clues = hopes._clues(v, slip)
        self.assertEqual(len(clues), 3)
        self.assertNotIn("wool has caught", clues[2])

    def test_what_has_got_onto_the_paper(self):
        art = (Path(__file__).parent.parent / "slumber/web/hopes.js").read_text(encoding="utf-8")
        for hobby in words.HOBBIES:
            self.assertRegex(art, rf"(?m)^  \"?{hobby}\"?\(c")
        for trait in words.TRAITS:
            self.assertRegex(art, rf'hand === "{trait}"|\b{trait}: \d')
        v = self.copy()
        for kind in ("coat", "hat"):
            slip, p = self.slip(v, kind)
            self.assertEqual(hopes._marks(v, slip), dict(crumb=p.hobby, hand="", wool=""))          # nobody has looked very hard yet
            slip["since"] -= 9
            marks = hopes._marks(v, slip)
            self.assertIn(marks["hand"], p.traits)
            self.assertEqual(marks["wool"], "" if kind == "coat" else p.coat)
        for one in hopes.page(v)["people"]:
            p = v.people[one["id"]]
            self.assertEqual((one["hobby"], one["coat"], int(one["born"].split()[0])), (p.hobby, p.coat, int(p.born[8:10])))

    def test_words(self):
        self.assertEqual(set(words.HAND), set(words.TRAITS))
        for hope in words.HOPES.values():
            self.assertEqual(set(hope), {"slips", "favour", "after"})
            for slip in hope["slips"]:
                self.assertNotIn("{", slip)


class TheAlbum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(2, date(2026, 12, 23), warm_up=1)
        cls.v.run(4 * DAY + 12 * 60)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_occasions(self):
        page = album.page(self.v)
        self.assertEqual(page, album.page(self.copy()))
        titles = [p["title"] for p in page["photos"]]
        for title in ("Carols on the green", "Christmas morning", "The Boxing Day football, both sides"):
            self.assertIn(title, titles)
        for photo in page["photos"]:
            self.assertLessEqual(len(photo["who"]), album.MOST)
            self.assertNotIn(photo["by"]["id"], [p["id"] for p in photo["who"]])
            self.assertIn(photo["victim"], [p["id"] for p in photo["who"]])

    def test_a_new_baby(self):
        v = self.copy()
        before = len(v.album["photos"])
        home = next(p.home for p in v.living() if p.partner)
        baby = next(p for p in v.living() if p.home == home)
        v.run(10)
        v.tell("There is a baby.", "birth", 10, [baby])
        v.run(20)
        self.assertEqual(len(v.album["photos"]), before + 1)
        self.assertIn("one day old", v.album["photos"][-1]["title"])

    def test_taking_your_own(self):
        v = self.copy()
        place = album.page(v)["places"][0][0]
        for wrong in ("the moon", None, 3, ["pub"]):
            with self.assertRaises(ValueError):
                album.take(v, wrong)
        empty = next(k for k in v.map.places if k not in [p.place for p in v.living()])
        with self.assertRaises(ValueError):
            album.take(v, empty)
        got = album.take(v, place)
        page = album.page(v)
        self.assertEqual((page["photos"][-1]["n"], page["photos"][-1]["mine"], page["may"]), (got["n"], True, False))
        with self.assertRaises(ValueError):
            album.take(v, place)
        for wrong in (None, "1", True, 999):
            with self.assertRaises(ValueError):
                album.remove(v, wrong)
        album.remove(v, got["n"])
        self.assertNotIn(got["n"], [p["n"] for p in album.page(v)["photos"]])

    def test_the_oldest_falls_out(self):
        v = self.copy()
        for _ in range(album.PAGES + 5):
            album._keep(v, "Another", "green", v.living()[:5])
        self.assertEqual(len(v.album["photos"]), album.PAGES)
        Village.from_dict(json.loads(v.dumps()))

    def test_words(self):
        self.assertEqual(set(words.ALBUM_WRONG), set(words.ALBUM_NOTES))


class BonfireNight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2026, 10, 28), warm_up=1)
        cls.v.run((9 * 60 - cls.v.minute) % DAY + DAY * (1 if cls.v.today().day == 28 else 0))
        while cls.v.today().day != 29:
            cls.v.run(DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def night(self):
        v = self.copy()
        v.run(7 * DAY)
        event = next(e for e in v.events if e["key"] == "bonfire")
        v.run(event["start"] + 5 - v.minute % DAY)
        return v

    def test_pennies(self):
        v = self.copy()
        self.assertFalse(bonfire.page(Village(3, date(2026, 6, 1), warm_up=1))["on"])
        who = next(p for p in v.living() if v.is_adult(p) and not p.guest)
        bonfire.dress(v, "coat", who.coat)
        bonfire.dress(v, "hat", who.hat)
        like = bonfire.page(v)["like"]
        before = v.guy["money"]
        v.run(4 * 60)
        self.assertGreaterEqual(v.guy["money"] - before, 80)
        self.assertEqual(v.guy["seen"], [like["id"]])
        for part, thing in (("coat", "tartan"), ("shoes", "red"), (None, None), ("hat", ["a flat cap"]), (["hat"], "a flat cap")):
            with self.assertRaises(ValueError):
                bonfire.dress(v, part, thing)

    def test_the_plan(self):
        v = self.copy()
        bonfire.current(v)["money"] = 200
        for wrong in (None, "rocket", ["rocket"] * 9, ["banger"], [3], ["big", "big"], [["rocket"]]):
            with self.assertRaises(ValueError):
                bonfire.plan(v, wrong)
        bonfire.plan(v, ["fountain", "big"])
        self.assertEqual(bonfire.page(v)["plan"], ["fountain", "big"])
        with self.assertRaises(ValueError):
            bonfire.light(v)                                       # not until the night
        with self.assertRaises(ValueError):
            bonfire.decide(v, "sea")

    def test_order_matters(self):
        v = self.night()
        v.weather["sky"] = "clear"
        best = ["fountain", "jack", "wheel", "candle", "rain", "whistler", "rocket", "big"]
        totals = []
        for order in (best, best[::-1], ["rocket"] * 8):
            w = Village.from_dict(json.loads(v.dumps()))
            w.guy["money"] = 900
            bonfire.plan(w, order)
            bonfire.light(w)
            totals.append(w.guy["lit"]["total"] + 3 * sum(s["dud"] for s in w.guy["lit"]["show"]))
            with self.assertRaises(ValueError):
                bonfire.light(w)
        self.assertEqual(totals[0], 24)
        self.assertGreater(totals[0], totals[1])
        self.assertGreater(totals[1], totals[2])

    def test_the_news(self):
        for fate, plan in (("chair", ["fountain", "rocket"]), ("fire", []), ("", [])):
            v = self.night()
            if fate:
                bonfire.decide(v, fate)
            bonfire.plan(v, plan)
            name = v.guy["name"]
            v.run(4 * 60)
            line = next(l["text"] for l in v.chronicle[::-1] if "watched the bonfire" in l["text"])
            self.assertIn(name, line)
            self.assertNotIn("{", line)
            self.assertNotIn("  ", line)
            self.assertIsNone(bonfire.on_the_map(v))
            self.assertEqual(len(bonfire.page(v)["past"]), 1)
            with self.assertRaises(ValueError):
                bonfire.plan(v, [])
            v.run(DAY)
            page = bonfire.page(v)
            self.assertEqual((page["on"], len(page["past"])), (False, 1))

    def test_words(self):
        self.assertEqual(set(words.FIREWORK_SAID), {0, 1, 2, 3})
        self.assertEqual(len(words.FIREWORK_VERDICT), 4)
        self.assertEqual(set(words.GUY_FATES), set(words.GUY_ENDS))


class MayDay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2027, 5, 1), warm_up=1)
        cls.v.run(9 * 60 + 30 - cls.v.minute % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_a_plait(self):
        ribbons = list("abcdefgh")
        grid = maypole.plait(ribbons)
        self.assertEqual({x for row in grid for x in row}, set(ribbons))
        for r in range(7):
            for c in range(8):
                way = 1 if (r + c) % 2 == 0 else -1                 # clockwise ribbons move one along with every row, and the rest move back
                self.assertEqual(grid[r][c], grid[r + 1][(c + way) % 8])
        self.assertEqual(maypole.alike(grid, maypole.plait(ribbons[2:] + ribbons[:2])), 100)      # it is only the pole turned round
        self.assertLess(maypole.alike(grid, maypole.plait(ribbons[::-1])), 100)

    def test_every_year_is_a_puzzle(self):
        for seed in range(25):
            v = self.copy()
            v.seed, v.maypole = seed, None
            pole = maypole.current(v)
            self.assertEqual(sorted(pole["card"]), sorted(pole["box"]))
            self.assertEqual(len(pole["box"]), 8)
            self.assertLess(maypole.alike(maypole.plait(pole["card"]), maypole.plait(pole["box"])), 80)

    def test_dancing(self):
        v = self.copy()
        page = maypole.page(v)
        self.assertEqual((page["open"], page["left"], len(page["dancers"])), (True, 3, 8))
        self.assertNotIn(v.maypole["card"], page.values())
        self.assertEqual(page, maypole.page(self.copy()))
        for wrong in (None, "red", [], ["red"] * 8, [1] * 8, page["box"][:7], [["red"]] * 8):
            with self.assertRaises(ValueError):
                maypole.dance(v, wrong)
        self.assertLess(maypole.dance(v, page["box"])["alike"], 100)
        self.assertEqual(maypole.dance(v, v.maypole["card"])["alike"], 100)
        with self.assertRaises(ValueError):
            maypole.dance(v, page["box"])                           # nobody is to touch it
        v.run(5 * 60)
        line = next(l["text"] for l in v.chronicle[::-1] if "round the maypole" in l["text"])
        self.assertIn("just as it did in", line)
        with self.assertRaises(ValueError):
            maypole.dance(v, page["box"])
        v.run(DAY)
        self.assertEqual(maypole.page(v), dict(on=False, past=[dict(year=2027, best=100)]))

    def test_only_three_goes(self):
        v = self.copy()
        for _ in range(maypole.GOES):
            maypole.dance(v, maypole.page(v)["box"])
        with self.assertRaises(ValueError):
            maypole.dance(v, v.maypole["card"])

    def test_nobody_in_charge(self):
        v = self.copy()
        v.run(5 * 60)
        line = next(l["text"] for l in v.chronicle[::-1] if "round the maypole" in l["text"])
        self.assertTrue(any(line.endswith(end) for end in words.MAYPOLE_LEFT))


class TheCrossword(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2027, 6, 7), warm_up=1)
        cls.v.run(10 * 60)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def full(self, puzzle):
        letters = ["."] * len(puzzle["letters"])
        for at, letter in crossword._answers(puzzle).items():
            letters[at] = letter
        return "".join(letters)

    def test_every_crossword_is_sound(self):
        v = self.copy()
        for seed in range(12):
            v.seed, v.crossword = seed, None
            puzzle = crossword.current(v)
            self.assertGreaterEqual(len(puzzle["clues"]), 11)
            self.assertLessEqual(max(puzzle["across"], puzzle["down"]), crossword.SIZE)
            self.assertEqual(len({c["answer"] for c in puzzle["clues"]}), len(puzzle["clues"]))
            # Read every run of letters in the grid back again. There must be a clue for each, and nothing else.
            grid, w = self.full(puzzle), puzzle["across"]
            rows = [grid[y * w:y * w + w] for y in range(puzzle["down"])]
            found = sorted(r for line in rows + ["".join(col) for col in zip(*rows)] for r in line.split(".") if len(r) > 1)
            self.assertEqual(found, sorted(c["answer"] for c in puzzle["clues"]))
            local = {a.upper() for a, _ in crossword._local(v)}
            self.assertGreaterEqual(sum(c["answer"] in local for c in puzzle["clues"]), 5)

    def test_filling_it_in(self):
        v = self.copy()
        page = crossword.page(v)
        self.assertEqual(page, crossword.page(self.copy()))
        self.assertNotIn("answer", page["clues"][0])
        blank = page["letters"]
        black = page["squares"].index(".")
        for wrong in (None, "", blank + ".", blank[:black] + "A" + blank[black + 1:], blank.replace(".", "a"), blank.replace(".", "\u00c9")):
            with self.assertRaises(ValueError):
                crossword.fill(v, wrong)
        right = self.full(v.crossword)
        at = page["squares"].index("#")
        crossword.fill(v, blank[:at] + ("Q" if right[at] != "Q" else "Z") + blank[at + 1:])
        self.assertEqual(crossword.check(v)["wrong"], [at])
        before = len(v.chronicle)
        self.assertTrue(crossword.fill(v, right)["done"])
        self.assertIn("in ink", v.chronicle[-1]["text"])
        self.assertEqual(len(v.chronicle), before + 1)
        with self.assertRaises(ValueError):
            crossword.fill(v, blank)

    def test_asking(self):
        v = self.copy()
        for n, down in ((99, True), ("1", True), (1, "yes"), (None, None), (True, True)):
            with self.assertRaises(ValueError):
                crossword.ask(v, n, down)
        for c in crossword.current(v)["clues"]:
            if not v.crossword["done"]:
                self.assertNotIn("{", crossword.ask(v, c["n"], c["down"])["said"])
        self.assertTrue(v.crossword["done"])
        self.assertIn("help", v.chronicle[-1]["text"])

    def test_a_new_one_on_saturday(self):
        v = self.copy()
        first = crossword.page(v)
        v.run(3 * DAY)
        self.assertEqual(crossword.page(v)["week"], first["week"])         # Thursday
        v.run(DAY + 14 * 60 + 5 * 60)
        self.assertEqual((v.today().weekday(), crossword.page(v)["week"]), (5, first["week"]))
        v.run(60)
        page = crossword.page(v)
        self.assertEqual(page["week"], first["week"] + 1)
        self.assertEqual(len(page["last"]["clues"]), len(first["clues"]))

    def test_little_words_do_not_keep_coming_back(self):
        v = self.copy()
        seen = []
        for week in range(5):
            v.crossword = crossword._set(v, week)
            general = {(a, c) for a, c in words.CROSSWORD}
            seen += [c["answer"] for c in v.crossword["clues"] if (c["answer"], c["clue"]) in general]
        self.assertEqual(len(seen), len(set(seen)))

    def test_words(self):
        answers = [answer for answer, _ in words.CROSSWORD]
        self.assertEqual(len(answers), len(set(answers)))
        for answer in answers:
            self.assertTrue(answer.isalpha() and answer.isupper() and 3 <= len(answer) <= 11, answer)


class ThePageHasTurned(unittest.TestCase):
    """What you do on yesterday's page must never be put down to today's."""
    def test_midnight(self):
        from slumber import server
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", new=True, seed=5, day=date(2027, 6, 7))
            v = keeper.village
            v.run((11 * 60 - v.minute) % DAY)
            sheet, shop, marsh_was = server.quiz_paper(keeper, {}), server.shop_counter(keeper, {}), server.marsh_page(keeper, {})
            grid = crossword.page(v)
            self.assertEqual(len(server.quiz_answer(keeper, dict(number=0, choice=1, day=sheet["day"]))["questions"]), 2)
            v.run(DAY)
            late = server.quiz_answer(keeper, dict(number=0, choice=1, day=sheet["day"]))
            self.assertTrue(late["note"])
            self.assertEqual(v.quiz["answers"], [])
            self.assertEqual(late["day"], sheet["day"] + 1)
            self.assertFalse(server.hand_over(keeper, dict(item=shop["shelves"][0], day=shop["day"]))["ok"])
            self.assertFalse(server.walk_the_marsh(keeper, dict(cell=1, day=marsh_was["day"]))["ok"])
            self.assertFalse(v.marsh and v.marsh["day"] == v.minute // DAY and len(v.marsh["trod"]) > 1)
            v.run(7 * DAY)
            before = crossword.current(v)["letters"]
            for move in (dict(do="fill", letters=grid["letters"]), dict(do="check"), dict(do="ask", n=grid["clues"][0]["n"], down=grid["clues"][0]["down"])):
                self.assertTrue(server.crossword_move(keeper, dict(move, week=grid["week"]))["turned"])
            self.assertEqual((v.crossword["letters"], v.crossword["checks"], v.crossword["helped"]), (before, 0, []))
            self.assertTrue(server.crossword_move(keeper, dict(do="check", week=v.crossword["week"]))["ok"])


class Dominoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2027, 3, 4), warm_up=2)
        cls.v.run((19 * 60 + 45 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def seat(self, v, *traits, hobby="fishing", first=0):
        """Put somebody at the table who plays like this."""
        person = [p for p in v.living() if v.is_adult(p)][first]
        person.place, person.activity, person.traits, person.hobby = "pub", "having a quiet half", list(traits), hobby
        return person

    def go(self, v):
        """Do something sensible, and say what came of it."""
        game = dominoes.current(v)
        if game["won"] or game["result"]:
            return dominoes.carry_on(v, game["turn"])
        found = dominoes.moves(game["line"], game["yours"])
        if not found:
            return dominoes.knock(v, game["turn"])
        best = max(found, key=lambda m: m["points"])
        return dominoes.play(v, game["turn"], best["tile"], best["end"])

    def test_the_rules(self):
        self.assertEqual([dominoes.points(n) for n in (0, 1, 2, 3, 5, 6, 9, 10, 12, 15, 18, 20)], [0, 0, 0, 1, 1, 2, 3, 2, 4, 8, 6, 4])
        self.assertEqual([dominoes.total(line) for line in ([], [[6, 6]], [[3, 5]], [[6, 6], [6, 3]], [[1, 4], [4, 4]], [[5, 5], [5, 2], [2, 2]])], [0, 12, 8, 15, 9, 14])
        line = [[2, 5], [5, 1]]
        self.assertEqual(dominoes.laid(line, [2, 6], "left"), [[6, 2]] + line)
        self.assertEqual(dominoes.laid(line, [0, 1], "right"), line + [[1, 0]])
        self.assertIsNone(dominoes.laid(line, [2, 6], "right"))
        self.assertEqual({m["end"] for m in dominoes.moves(line, [[1, 2]])}, {"left", "right"})
        self.assertEqual(dominoes.moves(line, [[3, 4]]), [])
        # The beer mat has every total that is worth anything.
        possible = {a * (2 if da else 1) + b * (2 if db else 1) for a in range(7) for b in range(7) for da in (0, 1) for db in (0, 1)} | {sum(t) for t in dominoes.BOX}
        self.assertEqual(sorted(n for n in possible - {0} if dominoes.points(n) and n not in (24, 21)), list(dominoes.WORTH))

    def test_whole_games(self):
        for n, traits in enumerate((("chatty", "kind"), ("grumpy", "tidy"), ("dreamy", "daring"), ("shy", "proud"), ("honest", "early"), ("nosy", "nightowl"))):
            v = self.copy()
            person, dice, news = self.seat(v, *traits), v.rng.getstate(), len(v.chronicle)
            v.seed = 100 + n
            dominoes.start(v, person.id)
            self.assertEqual(person.activity, "playing dominoes")
            for _ in range(400):
                game = dominoes.current(v)
                line = game["line"]
                self.assertTrue(all(a[1] == b[0] for a, b in zip(line, line[1:])))
                out = [tuple(sorted(t)) for t in line + game["yours"] + game["theirs"]]
                self.assertEqual((len(out), len(set(out))), (14, 14))
                self.assertLessEqual(max(game["score"]), dominoes.TARGET)
                if line:
                    self.assertLess(game["first"], len(line))
                if game["done"]:
                    break
                before = game["turn"]
                for step in self.go(v)["steps"]:
                    self.assertNotIn("{", step["said"])
                    self.assertTrue(step["said"][-1] in ".\u201d" and step["said"][0].isupper() or step["said"][0] == "\u201c", step["said"])
                self.assertEqual(game["turn"], before + 1)
            self.assertTrue(game["done"])
            self.assertEqual(max(game["score"]), 31)
            self.assertEqual(v.dominoes["slate"], {person.id: [1, 0] if game["won"] == "you" else [0, 1]})
            self.assertEqual(len(v.chronicle), news + 1)
            self.assertIn("dominoes", v.chronicle[-1]["text"])
            self.assertEqual(v.rng.getstate(), dice)
            self.assertEqual(dominoes.page(v)["here"][0]["ways"], dominoes.ways(person))
            with self.assertRaises(ValueError):
                dominoes.carry_on(v, game["turn"])

    def test_you_cannot_see_theirs(self):
        v = self.copy()
        dominoes.start(v, self.seat(v, "honest", "tidy").id)
        shown = 0
        for _ in range(400):
            game, page = dominoes.current(v), dominoes.page(v)["game"]
            if game["done"]:
                break
            self.assertEqual(page["theirs"], len(game["theirs"]))
            if game["result"] or game["won"]:
                shown += 1
                self.assertEqual(page["shown"], game["theirs"])
            else:
                self.assertEqual(page["shown"], [])
                self.assertNotIn("right", json.dumps([page["claim"], page["note"]]))
                self.assertEqual(page["knock"], not dominoes.moves(game["line"], game["yours"]))
            self.go(v)
        self.assertGreater(shown, 1)

    def test_under_the_tea_towel(self):
        v = self.copy()
        person = self.seat(v, "kind", "shy")
        dominoes.start(v, person.id)
        self.go(v)
        self.assertFalse(dominoes.page(v)["game"]["waited"])
        before, v = v.dominoes, Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(v.dominoes, before)
        v.run(9 * DAY + 6 * 60)
        v.people[person.id].place, v.people[person.id].activity = "farm", "looking at a gate"
        page = dominoes.page(v)["game"]
        self.assertTrue(page["waited"])
        self.assertIn("looking at a gate", page["note"])
        while not dominoes.current(v)["done"]:
            self.go(v)
        self.assertFalse(dominoes.page(v)["game"]["waited"])
        # If they are no longer about, the landlord puts it away.
        dominoes.start(v, self.seat(v, "kind", "shy", first=1).id)
        v.people[v.dominoes["game"]["who"]].alive = False
        page = dominoes.page(v)
        self.assertIsNone(page["game"])
        self.assertIn("put away", page["said"])

    def test_worth_doing(self):
        from slumber import today
        v, enough = self.copy(), today.ENOUGH
        person = self.seat(v, "honest", "tidy")
        self.addCleanup(setattr, today, "ENOUGH", enough)
        today.ENOUGH = 99
        said = lambda: [s["text"] for _, s in today.everything(v) if s["page"] == "dominoes"]
        self.assertIn("would like a game", said()[0])
        dominoes.start(v, person.id)
        self.assertIn(f"nought to {person.first}" if not any(dominoes.current(v)["score"]) else person.first, said()[0])
        while not dominoes.current(v)["done"]:
            self.go(v)
        self.assertEqual(said(), [])                        # once a day is enough to be asked
        v.run((9 * 60 - v.minute) % DAY)
        self.assertEqual(said(), [])                        # and nobody asks at breakfast

    def test_nonsense(self):
        from slumber import server
        v = self.copy()
        keeper, person = SimpleNamespace(village=v), self.seat(v, "honest", "tidy")
        child = next(p for p in v.living() if not v.is_adult(p))
        child.place = "pub"
        for who in (None, 3, [], "nobody", child.id, next(p for p in v.living() if p.place != "pub").id):
            answer = server.domino_move(keeper, dict(do="start", **{"with": who}))
            self.assertFalse(answer["ok"])
            self.assertTrue(answer["said"][0].isupper() and answer["said"].endswith("."))
        with self.assertRaises(KeyError):
            server.domino_move(keeper, dict(do="cheat"))
        self.assertTrue(server.domino_move(keeper, dict(do="start", **{"with": person.id}))["ok"])
        self.assertFalse(server.domino_move(keeper, dict(do="start", **{"with": person.id}))["ok"])
        game = dominoes.current(v)
        while not dominoes.moves(game["line"], game["yours"]):
            self.go(v)
        turn, move, was = game["turn"], dominoes.moves(game["line"], game["yours"])[0], json.dumps(v.dominoes)
        for body in (dict(tile=move["tile"], end="up"), dict(tile=[9, 9], end="left"), dict(tile=None, end=None), dict(tile="66", end="left"), dict(tile=game["theirs"][0], end=move["end"]), dict(tile=move["tile"], end=move["end"], turn=turn - 1),
                     dict(tile=move["tile"], end=move["end"], turn=str(turn)), dict(do="knock"), dict(do="next"), dict(do="count", on="yes")):
            answer = server.domino_move(keeper, {**dict(do="play", turn=turn), **body})
            self.assertFalse(answer["ok"], body)
            self.assertTrue(answer["said"][0].isupper() and answer["said"].endswith("."))
        self.assertEqual(json.dumps(v.dominoes), was)
        good = dict(do="play", tile=move["tile"], end=move["end"], turn=turn)
        self.assertTrue(server.domino_move(keeper, good)["ok"])
        self.assertFalse(server.domino_move(keeper, good)["ok"])                 # a double click
        self.assertTrue(server.domino_move(keeper, dict(do="count", on=False))["ok"])
        self.assertFalse(dominoes.page(v)["counting"])
        self.assertTrue(server.domino_move(keeper, dict(do="stop"))["ok"])
        self.assertIsNone(dominoes.page(v)["game"])
        self.assertEqual(v.dominoes["slate"], {})

    def claim(self, said, right, before=(4, 9), out=False):
        """A game in which they have just said that something was worth this much."""
        v = self.copy()
        v.resident = None
        person = self.seat(v, "daring", "dreamy")
        dominoes.start(v, person.id)
        game = dominoes.current(v)
        while game["result"] or not dominoes.moves(game["line"], game["yours"]):
            self.go(v)
        game["score"], game["was"], game["won"], game["slipped"], game["spared"] = list(before), list(before), "", max(0, said - right), max(0, right - said)
        game["claim"] = dict(said=said, right=right, total=9, before=before[1], out=out)
        dominoes._peg(game, 1, said + out)
        return v, game

    def test_count_that_again(self):
        v, game = self.claim(4, 3)
        self.assertEqual(game["score"], [4, 13])
        said = dominoes.check(v, game["turn"])["steps"][0]["said"]
        self.assertEqual((game["score"], game["caught"], game["slipped"]), ([5, 12], 1, 0))
        self.assertIn("three holes", said)
        with self.assertRaises(ValueError):
            dominoes.check(v, game["turn"])                  # once is enough
        v, game = self.claim(2, 3)
        dominoes.check(v, game["turn"])
        self.assertEqual((game["score"], game["spared"]), ([4, 12], 0))
        v, game = self.claim(3, 3)
        dominoes.check(v, game["turn"])
        self.assertEqual(game["score"], [4, 13])

    def test_a_win_that_was_not(self):
        v, game = self.claim(3, 2, before=(20, 28))
        self.assertEqual((game["score"], game["won"], game["done"]), ([20, 31], "them", False))
        with self.assertRaises(ValueError):
            dominoes.stop(v)
        dominoes.check(v, game["turn"])
        self.assertEqual((game["score"], game["won"], game["done"]), ([21, 30], "", False))
        # Or you may shake hands, and be told about it afterwards.
        v, game = self.claim(3, 2, before=(20, 28))
        said = dominoes.carry_on(v, game["turn"])["steps"][-1]["said"]
        self.assertTrue(game["done"])
        self.assertIn("one hole more than was right", said)
        # Their mistake can be enough to win it for you.
        v, game = self.claim(3, 2, before=(30, 28))
        dominoes.check(v, game["turn"])
        self.assertEqual((game["score"], game["won"], game["done"]), ([31, 30], "you", True))

    def test_who_will_play(self):
        v = self.copy()
        for p in v.living():
            if p.place == "pub" and p.activity != "at work":
                p.place, p.activity = "farm", "looking at a gate"
        self.assertTrue(all(p.activity == "at work" for p in dominoes.here(v)))
        for p in v.living():
            if p.place == "pub":
                p.place = "farm"
        self.assertEqual(dominoes.here(v), [])
        self.assertIn("nobody", dominoes.page(v)["why"])
        person = self.seat(v, "honest", "tidy")
        self.assertEqual(dominoes.here(v), [person])
        person.activity = "at the pub quiz"
        self.assertEqual(dominoes.here(v), [])
        v.events = [dict(key="quiz", name="the pub quiz", place="pub", start=0, end=DAY, keen=0.5, grand=False, going=[person.id])]
        self.assertIn("the pub quiz", dominoes.page(v)["why"])

    def test_how_they_play(self):
        v = self.copy()
        # Nobody honest, and nobody who plays cribbage, pegs a wrong one. The daring go one over, until they are caught.
        dice, game = random.Random(1), dict(caught=0)
        self.assertEqual({dominoes._claims(game, self.seat(v, "honest", "daring"), 3, dice) for _ in range(200)}, {3})
        self.assertEqual({dominoes._claims(game, self.seat(v, "dreamy", "daring", hobby="cribbage"), 3, dice) for _ in range(200)}, {3})
        self.assertEqual({dominoes._claims(game, self.seat(v, "shy", "daring"), 3, dice) for _ in range(200)}, {3, 4})
        self.assertEqual({dominoes._claims(dict(caught=1), self.seat(v, "shy", "daring"), 3, dice) for _ in range(200)}, {3})
        self.assertEqual({dominoes._claims(game, self.seat(v, "shy", "dreamy"), 3, dice) for _ in range(200)}, {2, 3, 4})
        # Given a fifteen, nearly everybody takes it. The shy would rather not, and the kind let you catch up.
        hand = dict(line=[[6, 6], [6, 4]], theirs=[[3, 4], [0, 4], [4, 5]], yours=[[0, 0], [1, 1]], score=[4, 5], cannot=[])
        takes = lambda person, **more: sum(dominoes._choose(v, {**hand, **more}, person, random.Random(n))["points"] == 8 for n in range(60))
        self.assertGreater(takes(self.seat(v, "honest", "proud")), 57)
        self.assertGreater(takes(self.seat(v, "kind", "honest")), 57)
        self.assertLess(takes(self.seat(v, "kind", "honest"), score=[4, 15]), 6)
        self.assertLess(takes(self.seat(v, "shy", "honest")), 6)
        # An early riser is a different person after half past eight.
        early = self.seat(v, "early", "honest")
        self.assertTrue(dominoes._awake(v, early))
        v.run(60)
        self.assertFalse(dominoes._awake(v, early))

    def test_the_words(self):
        from slumber import words
        self.assertEqual((len(words.COUNTING), words.COUNTING[15], words.COUNTING[31]), (32, "fifteen", "thirty-one"))
        traits = {t for p in self.v.people.values() for t in p.traits}
        self.assertEqual(set(words.DOMINO_WAYS), {k for k in words.DOMINO_HABITS if " " not in k})
        self.assertLessEqual(traits, set(words.DOMINO_WAYS))
        self.assertEqual([many for many, _ in words.DOMINO_RANKS], sorted(many for many, _ in words.DOMINO_RANKS))
        filled = dict(a="Una", their="their", them="them", b="Bill", btheir="their", told="A thing.", total="nine", n="three holes", said="four", tile="double six")
        for lines in list(words.DOMINO_TALK.values()) + list(words.DOMINO_HABITS.values()):
            for line in lines:
                said = line.format(**filled)
                self.assertTrue(said[-1] in ".\u201d" and (said[0].isupper() or said[0] == "\u201c"), said)
                self.assertEqual(said.count("\u201c"), said.count("\u201d"), said)

    def test_beating_everybody(self):
        v = self.copy()
        players = dominoes._players(v)
        dominoes.start(v, self.seat(v, "honest", "tidy").id)
        game = dominoes.current(v)
        v.dominoes["slate"] = {p.id: [1, 0] for p in players if p.id != game["who"]}
        self.assertNotIn("brass plate", dominoes.page(v)["rank"])
        while game["result"] or not dominoes.moves(game["line"], game["yours"]):
            self.go(v)
        game["score"], game["won"], game["claim"] = [30, 2], "", dict(said=4, right=3, total=9, before=2, out=False)
        dominoes.check(v, game["turn"])
        self.assertTrue(game["done"])
        self.assertIn("brass plate", v.chronicle[-1]["text"])
        self.assertIn("brass plate", dominoes.page(v)["rank"])
        self.assertEqual(dominoes.page(v)["beaten"], len(players))


class TheWireless(unittest.TestCase):
    TUNES = {"The Pips", "A Cat", "Three Blind Mice", "Silent Night", "Good King Wenceslas", "Deck the Halls", "Jingle Bells", "We Wish You a Merry Christmas"} | set(wireless.TUNES)

    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2027, 3, 4), warm_up=8)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def until(self, v, wanted, days=3):
        for _ in range(days * DAY):
            if wanted():
                return
            v.tick()
        self.fail("it never happened")

    def after_dark(self, v):
        """Wait until somebody is reading out numbers, and work out what they say from the number of ducks."""
        self.until(v, lambda: len(wireless.broadcast(v, "numbers")["lines"]) > 4)
        lines = wireless.broadcast(v, "numbers")["lines"]
        ducks = next(line for line in lines if type(line) is str and "Duck." in line).count("Duck.")
        code = [[int(n) for n in re.findall(r"\d+", line["text"])] for line in lines if type(line) is dict and "code" in line]
        text = " ".join("".join(chr((n - 1 - ducks) % 26 + 65) for n in word) for word in code)
        return code, text, {str(n): letter for word, plain in zip(code, text.split()) for n, letter in zip(word, plain)}

    def test_there_is_always_something_on(self):
        for seed, day in ((3, date(2027, 2, 28)), (8, date(2026, 12, 30)), (14, date(2027, 10, 30)), (21, date(2026, 12, 23))):
            v, last = Village(seed, day, warm_up=1), {}
            for _ in range(2 * 24 * 3):
                v.run(20)
                for key, _ in wireless.STATIONS:
                    show = wireless.broadcast(v, key)
                    self.assertTrue(show["start"] <= v.minute < show["until"], (key, v.clock(v.minute)))
                    self.assertEqual(show, wireless.broadcast(v, key))
                    # Nothing begins until the last thing has finished.
                    before = last.get(key, show)
                    self.assertTrue(show["id"] == before["id"] or v.minute >= before["until"], (key, show["title"]))
                    last[key] = show
                    self.assertTrue(show["title"] and show["lines"])
                    for line in show["lines"]:
                        if type(line) is dict and "tune" in line:
                            self.assertIn(line["tune"], self.TUNES)
                            continue
                        text = line["text"] if type(line) is dict else line
                        self.assertNotRegex(text, r"[{}]|  | ,|,,|the the ", text)
                        self.assertRegex(text, r"^[\u201c\u2018(A-Z0-9].*[.?!)\u201d\u2019\u2026:]$")
                        self.assertEqual(text.count("("), text.count(")"), text)

    def test_every_tune_is_in_the_browser(self):
        web = Path(wireless.__file__).parent / "web"
        written = (web / "wireless.js").read_text("utf-8").replace("\\u00e8", "\u00e8") + (web / "sound.js").read_text("utf-8")
        for name in self.TUNES:
            self.assertIn(f'"{name}"', written)

    def test_listening_changes_nothing(self):
        v = self.copy()
        before = v.dumps()
        for key in ("local", "numbers"):
            wireless.broadcast(v, key)
        page = wireless.page(v)
        self.assertEqual(v.dumps(), before)
        self.assertEqual(([s["key"] for s in page["stations"]], page["heard"], page["envelope"], page["bench"]), ([k for k, _ in wireless.STATIONS], [], None, False))
        self.assertEqual([s["key"] for s in page["stations"] if s["marked"]], ["local", "light", "heavy", "over"])
        self.assertEqual(sum(g["on"] for g in page["guide"]) + (v.minute % DAY < 320), 1)

    def test_the_forecast_is_never_wrong(self):
        for seed in range(4):
            v = Village(seed, date(2027, 1, 5 + seed), warm_up=1)
            for _ in range(8):
                self.until(v, lambda: v.minute % DAY == 5 * 60 + 25)
                said = " ".join(wireless.broadcast(v, "local")["lines"])
                self.assertIn(programmes.POND_WEATHER[v.weather["am"]], said)
                if v.weather["pm"] != v.weather["am"]:
                    self.assertIn(programmes.POND_WEATHER[v.weather["pm"]][:-1] + " later", said)
                v.tick()

    def test_the_tapes(self):
        v = self.copy()
        self.until(v, lambda: v.minute % DAY == 13 * 60)
        on_now = wireless.broadcast(v, "local", v.minute - v.minute % DAY + 7 * 60)
        taped = wireless.tape(v, 7 * 60)
        self.assertEqual((taped["title"], taped["lines"], taped["key"]), (on_now["title"], on_now["lines"], "tape"))
        for wrong in (18 * 60, 7 * 60 + 1, None, "420", 7.0, True, -1):
            with self.assertRaises(ValueError):
                wireless.tape(v, wrong)

    def test_finding_them(self):
        v = self.copy()
        for key, _ in reversed(wireless.STATIONS):
            page = wireless.found(v, key)
        self.assertEqual(page["heard"], [k for k, _ in wireless.STATIONS])
        self.assertEqual(len(wireless.found(v, "sea")["heard"]), 8)
        for wrong in ("teapot", None, 3, ["sea"]):
            with self.assertRaises(ValueError):
                wireless.found(v, wrong)

    def test_the_numbers(self):
        v, friends = self.copy(), None
        for go in range(wireless.TINS):
            code, text, answer = self.after_dark(v)
            with self.assertRaises(ValueError):
                wireless.check(v, answer)               # there is nothing on the envelope yet
            page = wireless.write_down(v)
            self.assertEqual(page["envelope"]["words"], code)
            self.assertNotIn(text, json.dumps(page))
            self.assertIn("not written anything", wireless.check(v, {})["said"])
            first = next(iter(answer))
            got = wireless.check(v, dict(answer, **{first: "Q" if answer[first] != "Q" else "Z"}))
            self.assertEqual((got["solved"], got["said"]), (False, "One of those is wrong."))
            got = wireless.check(v, {n: a for n, a in answer.items() if n != first})
            self.assertEqual((got["solved"], got["said"]), (False, "So far, so good. There is one letter still to find."))
            self.assertEqual(wireless.page(v)["envelope"]["letters"], {n: a for n, a in answer.items() if n != first})
            for n in range(len(programmes.HINTS)):
                self.assertEqual(len(wireless.ask_for_a_hint(v)["envelope"]["hints"]), n + 1)
            with self.assertRaises(ValueError):
                wireless.ask_for_a_hint(v)
            v = Village.from_dict(json.loads(v.dumps()))
            got = wireless.check(v, {n: a.lower() for n, a in answer.items()})
            self.assertEqual((got["solved"], got["message"], got["tins"], got["envelope"]), (True, text, go + 1, None))
            self.assertIn("biscuit", " ".join(got["story"]))
            self.assertNotIn("{", " ".join(got["story"]))
            # That is all until tomorrow night.
            self.assertEqual(wireless.broadcast(v, "numbers")["title"], "A hum")
            with self.assertRaises(ValueError):
                wireless.write_down(v)
        self.assertTrue(got["bench"])
        self.assertFalse(wireless.expected(v))
        with self.assertRaises(ValueError):
            wireless.sit_down(v)
        self.until(v, lambda: wireless.expected(v))
        self.assertEqual([s["page"] for _, s in today.everything(v) if "bench" in s["text"]], ["wireless"])
        one, shelf = wireless.sender(v), len(v.museum["shelf"])
        friends = {p.id: p.relations.get(one.id, 0) for p in v.living()}
        got = wireless.sit_down(v)
        friend = v.people[v.wireless["friend"]]
        self.assertGreater(friend.relations[one.id], friends[friend.id])
        self.assertGreaterEqual(min(friend.relations[one.id], one.relations[friend.id]), 45)
        self.assertEqual((got["met"], got["bench"], len(v.museum["shelf"])), (one.name, False, shelf + 1))
        self.assertIn(one.first, v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            wireless.sit_down(v)
        # They carry on, as they have got used to it. If they cannot, then somebody else does.
        code, text, answer = self.after_dark(v)
        self.assertIn(one.first, " ".join(line for line in wireless.broadcast(v, "numbers")["lines"] if type(line) is str))
        one.alive = False
        self.assertIn(friend.first, " ".join(line for line in wireless.broadcast(v, "numbers")["lines"] if type(line) is str))
        one.alive = True
        wireless.write_down(v)
        self.assertEqual(wireless.check(v, answer)["message"], text)

    def test_every_message_can_be_worked_out(self):
        v = self.copy()
        self.after_dark(v)
        seen = []
        for solved in range(wireless.TINS + len(programmes.SIGNALS)):
            wireless._state(v).update(solved=solved, rest=-1)
            seen.append(self.after_dark(v)[1])
            self.assertRegex(seen[-1], r"^[A-Z]+( [A-Z]+)*$")
        self.assertEqual(sorted(seen[wireless.TINS:]), sorted(programmes.SIGNALS))
        self.assertTrue(all(any(place in text for place in programmes.PLACES) for text in seen[:wireless.TINS]))

    def test_scribbling(self):
        v = self.copy()
        self.after_dark(v)
        wireless.write_down(v)
        for wrong in (None, [], "A", {"1": "AB"}, {"1": ""}, {"1": 3}, {"0": "A"}, {"27": "A"}, {"x": "A"}, {1: "A"}, {"1": "\u00e9"}, {"\u0661": "A"}, {"1": None}, {str(n): "A" for n in range(1, 40)}):
            with self.assertRaises(ValueError):
                wireless.fill(v, wrong)
        self.assertEqual(wireless.page(v)["envelope"]["letters"], {})
        # Whatever was on the envelope is still there in the morning, although the voice is not.
        wireless.fill(v, {"07": "e"})
        self.until(v, lambda: not v.is_dark())
        self.assertEqual(wireless.page(v)["envelope"]["letters"], {"7": "E"})

    def test_a_record_for_somebody(self):
        for n, say in enumerate(programmes.REQUESTS):
            v = self.copy()
            v.run(n * 400)
            someone = wireless.page(v)["ask"]["people"][n]["id"]
            page = wireless.ask(v, someone, say, "Daisy Bell")
            self.assertEqual((page["ask"]["done"], page["ask"]["coming"]["name"]), (True, v.people[someone].name))
            with self.assertRaises(ValueError):
                wireless.ask(v, someone, say, "Daisy Bell")
            self.until(v, lambda: v.minute >= v.wireless["request"]["at"])
            lines = wireless.broadcast(v, "light")["lines"]
            self.assertIn(programmes.REQUESTS[say], lines[1])
            self.assertIn({"tune": "Daisy Bell"}, lines)
            self.assertTrue(any(v.people[someone].first in c["text"] and "wireless" in c["text"] for c in v.chronicle[-6:]), [c["text"] for c in v.chronicle[-6:]])
            self.assertIsNone(wireless.page(v)["ask"]["coming"])
            v.run(DAY)
            wireless.ask(v, someone, say, "Greensleeves")
        v = self.copy()
        for who, say, tune in (("nobody", "know", "Daisy Bell"), (someone, "teapot", "Daisy Bell"), (someone, "know", "Teapot"), (None, None, None), ([], {}, 3), (someone, ["know"], "Daisy Bell"), (someone, "know", {})):
            with self.assertRaises(ValueError):
                wireless.ask(v, who, say, tune)

    def test_saying_sorry(self):
        """Somebody who has done something knows very well what the message means."""
        v = self.copy()
        a = v.people[wireless.page(v)["ask"]["people"][0]["id"]]
        b = next(p for p in v.living() if v.is_adult(p) and not p.visiting and p.home != a.home)
        for p in v.living():
            p.memories = [m for m in p.memories if m[1] != a.id or m[2] >= 0]
        v.recall(b, a, -40, "sat on my hat")
        before = b.relations.get(a.id, 0)
        wireless.ask(v, a.id, "know", "Greensleeves")
        self.until(v, lambda: v.wireless["request"]["played"])
        self.assertGreater(b.relations.get(a.id, 0), before)
        self.assertIn("say sorry", b.memories[-1][3])

    def test_worth_doing(self):
        v = self.copy()
        said = lambda: [s["text"] for _, s in today.everything(v) if s["page"] == "wireless"]
        keep, today.ENOUGH = today.ENOUGH, 99
        try:
            self.until(v, lambda: v.minute % DAY == 12 * 60)
            self.assertIn("still works", said()[0])
            self.after_dark(v)
            self.assertIn("after dark", said()[0])
            wireless.found(v, "numbers")
            self.assertEqual(said(), [])
            wireless.write_down(v)
            self.assertIn("envelope", said()[0])
        finally:
            today.ENOUGH = keep


class TheNightSky(unittest.TestCase):
    """The sums were checked against a proper astronomy library, and these are its answers."""

    # The day, the minutes past midnight in Greenwich, and then how high up each thing was, and in which direction.
    TRUTH = [
            (date(2026, 12, 24), 1320, [('Sun', -52.2, 308.4), ('Moon', 46.1, 110.8), ('Venus', -48.8, 25.2), ('Mars', 3.0, 75.6), ('Jupiter', 12.1, 83.7), ('Saturn', 22.0, 240.0)]),
            (date(1969, 7, 20), 1260, [('Sun', -5.7, 315.5), ('Moon', 10.3, 246.9), ('Venus', -17.2, 357.8), ('Mars', 12.7, 191.1), ('Jupiter', 12.3, 254.9), ('Saturn', -18.7, 36.7)]),
            (date(2061, 7, 28), 60, [('Sun', -17.8, 11.7), ('Moon', -8.8, 234.7), ('Venus', -25.4, 335.2), ('Mars', -23.5, 282.0), ('Jupiter', -12.2, 24.6), ('Saturn', -2.1, 47.9)]),
    ]

    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 1, 14), warm_up=8)

    def night(self, sky="clear", hour=22):
        """The same village, on a night with that weather."""
        v = Village.from_dict(json.loads(self.v.dumps()))
        for day in (v.weather, v.tomorrow):
            day.update(am=sky, pm=sky)
        while v.minute % DAY != hour * 60:
            v.tick()
        return v

    def test_the_heavens_are_where_they_should_be(self):
        for day, minutes, bodies in self.TRUTH:
            now = heavens.days_since_2000(day, minutes)
            for name, height, bearing in bodies:
                mine = heavens.moon_above(now) if name == "Moon" else heavens.above(heavens.sun(now) if name == "Sun" else heavens.planet(name, now), now)
                self.assertLess(heavens.apart((bearing, height), mine[::-1]), .4, (day, name))
        self.assertAlmostEqual(heavens.days_since_2000(date(2027, 7, 1), 60, summer=True), heavens.days_since_2000(date(2027, 7, 1), 0))
        full, growing = heavens.moon_lit(heavens.days_since_2000(date(2026, 12, 24), 90))
        self.assertGreater(full, .995)
        self.assertGreater(heavens.above((37.95, 89.26), 9000)[0], 51.5)        # the Pole Star does not go anywhere

    def test_every_figure_is_made_of_real_stars(self):
        many = stars.catalogue()
        self.assertEqual(len(many), 2913)
        self.assertEqual([s[2] for s in many], sorted(s[2] for s in many))
        self.assertEqual((many[0][4], many[1][4], many[2][4]), ("Sirius", "Arcturus", "Vega"))
        for figure in constellations.FIGURES:
            points = [n for line in stars.joined(figure["key"]) for n in line]
            self.assertLessEqual(stars.needed(figure), len(set(points)))
            self.assertLess(max(heavens.apart(many[points[0]], many[n]) for n in points), 40, figure["key"])
            # Every one of them can be seen on some night or other.
            self.assertTrue(any(stars._is_up(figure["key"], 9900 + k * 7.31) for k in range(60)), figure["key"])
        self.assertLessEqual(set(constellations.STARS), set(stars._by_name()))
        self.assertEqual(set(constellations.LYING), set(words.TRAITS))

    def test_it_gets_dark_every_night_of_the_year(self):
        for n in range(0, 366, 9):
            day = date(2027, 1, 1) + timedelta(days=n)
            self.assertTrue(16 * 60 < stars.dark_from(day) < 23 * 60 + 30, (day, stars.dark_from(day)))

    def test_somebody_lies_on_the_green_when_it_is_clear(self):
        v = self.night()
        first = stars.stargazer(v)
        self.assertIn(first.id, [p.id for p in stars.out_there(v)])
        self.assertEqual(server.why(type("K", (), dict(village=v)), {"id": [first.id]})["rule"], "stars")
        self.assertEqual([s["page"] for _, s in today.everything(v) if "lying" in s["text"]], ["stars"])
        stars.look(v)
        self.assertFalse(any("lying" in s["text"] for _, s in today.everything(v)))
        v.run(3 * 60)
        self.assertEqual(stars.out_there(v), [])
        for sky in ("rain", "fog", "cloud"):
            self.assertEqual(stars.out_there(self.night(sky)), [], sky)

    def test_finding_one(self):
        v = self.night()
        mats = stars.page(v)["mats"]
        self.assertEqual([m["key"] for m in mats][:3], ["saucepan", "nail", "hanger"])
        self.assertTrue(all(stars._is_up(m["key"], stars.days(v)) for m in mats))
        points = stars.joined("saucepan")[0]
        for key, chosen in (("saucepan", points[:3]), ("saucepan", points[:3] * 2), ("saucepan", points[:3] + [0]), ("teacup", points), ("saucepan", None), ("saucepan", ["1", "2", "3", "4"]), ("saucepan", [True] * 4)):
            with self.assertRaises(ValueError):
                stars.found(v, key, chosen)
        self.assertIn("lid", stars.found(v, "saucepan", points[:4])["told"]["story"])
        with self.assertRaises(ValueError):
            stars.found(v, "saucepan", points)
        page = stars.page(Village.from_dict(json.loads(v.dumps())))
        self.assertEqual(([f["key"] for f in page["found"]], page["mats"][0]["key"]), (["saucepan"], "nail"))
        for sky, hour in (("rain", 22), ("clear", 12)):
            v = self.night(sky, hour)
            self.assertEqual(stars.page(v)["mats"], [])
            with self.assertRaises(ValueError):
                stars.found(v, "nail", stars.joined("nail")[0])

    def test_everything_that_is_said_makes_sense(self):
        v = self.night()
        for figure in constellations.FIGURES:
            told = stars._about(v, figure)
            self.assertFalse(re.search(r"[{}]|\.\.|  ", " ".join(told.values())), told)
            self.assertFalse(figure["proper"].endswith("."), figure["key"])
        for n in range(24 * 9):
            text = " ".join(stars._line_about(v, w) for w in stars.wanderers(v, v.minute + n * 157)) + " ".join(wireless.broadcast(v, "local", v.minute - v.minute % DAY + n * DAY + 22 * 60 + 6)["lines"] if n < 4 else [])
            self.assertFalse(re.search(r"[{}]|None|\.\.|  ", text), text)
        self.assertEqual(wireless.broadcast(v, "local", v.minute - v.minute % DAY + 22 * 60 + 6)["title"], "What Is Up There")

    def test_one_of_your_own(self):
        v = self.night()
        name = stars.offered(v, 2)[0]
        for lines, called, turn in (([], name, 2), ([[1, 1]], name, 2), ([[1, 2, 3]], name, 2), ([[0, 99999]], name, 2), ([[-1, 2]], name, 2), ([[1, True]], name, 2), ("no", name, 2), ([[1, 2]] * 13, name, 2), ([[1, 2]], "Rude Word", 2), ([[1, 2]], name, "2"), ([[1, 2]], None, 2)):
            with self.assertRaises(ValueError):
                stars.make_up(v, lines, called, turn)
        for n in range(stars.MOST_OWN):
            stars.make_up(v, [[n, n + 1], [n + 1, n + 2]], stars.offered(v, 0)[0], 0)
        page = stars.page(v)
        self.assertEqual((len({y["name"] for y in page["yours"]}), page["room"]), (stars.MOST_OWN, False))
        with self.assertRaises(ValueError):
            stars.make_up(v, [[1, 2]], stars.offered(v, 0)[0], 0)
        stars.rub_out(v, page["yours"][0]["id"])
        for wrong in (page["yours"][0]["id"], "2", None, True):
            with self.assertRaises(ValueError):
                stars.rub_out(v, wrong)

    def test_wishes(self):
        v = self.night("cloud")
        choices = {c["key"]: c["label"] for c in stars.page(v)["wish"]["choices"]}
        self.assertEqual(set(choices), set(constellations.WISHES))
        with self.assertRaises(ValueError):
            stars.make_a_wish(v, "money")
        stars.make_a_wish(v, "snow")
        with self.assertRaises(ValueError):
            stars.make_a_wish(v, "fine")
        v.run(12 * 60)
        self.assertEqual((v.sky(), v.weather["snow"] > 5), ("snow", True))
        self.assertTrue(any("everybody has gone to look for a tray" in c["text"] for c in v.chronicle))
        # One made in the small hours, and another the next evening, both come true.
        v = self.night("cloud", hour=2)
        stars.make_a_wish(v, "friends")
        a, b = (v.people[i] for i in v.stars["coming"][0]["who"])
        while v.minute % DAY != 22 * 60:
            v.tick()
        v.weather["pm"] = "clear"
        stars.make_a_wish(v, "secret")
        self.assertEqual(len(v.stars["coming"]), 2)
        v.run(DAY)
        self.assertEqual(v.stars["coming"], [])
        self.assertTrue(any(a.name in c["text"] and "pleasant" in c["text"] for c in v.chronicle))

    def test_the_best_night_of_the_year(self):
        v = Village(3, date(2027, 8, 12), warm_up=2)
        v.weather.update(am="clear", pm="clear")
        while v.minute % DAY != 23 * 60 + 35:
            v.tick()
        self.assertGreater(len(stars.out_there(v)), 2)
        self.assertEqual(stars.page(v)["shower"]["name"], "the Perseids")
        v.run(10 * 60)
        self.assertTrue(any("shooting stars last night" in c["text"] for c in v.chronicle))

    def test_what_the_browser_is_told(self):
        v = self.night()
        keeper = type("K", (), dict(village=v))
        for body in (dict(do="look"), dict(do="found", key="nail", stars=stars.joined("nail")[0]), dict(do="name", lines=[[3, 4]], name=stars.offered(v, 0)[0], turn=0), dict(do="rub out", id=1), dict(do="wish", key="secret")):
            got = server.point_at(keeper, body)
            self.assertTrue(got["ok"], body)
            self.assertIn("mats", got)
        got = server.point_at(keeper, dict(do="wish", key="secret"))
        self.assertEqual((got["ok"], got["said"][-1]), (False, "."))
        with self.assertRaises(KeyError):
            server.point_at(keeper, dict(do="explode"))
        self.assertEqual(len(server.sky_page(keeper, {"turn": ["-1"]})["names"]), stars.OFFERED)
        self.assertEqual(len(stars.chart(v)["people"]), len([p for p in v.living() if not p.guest and not p.visiting]))


MOONS = [(3000.25, [(3.85, False), (7.18, True), (12.34, False), (24.4, False)]), (9907.5, [(5.19, False), (6.09, False), (0.16, False), (3.5, True)]), (11000.75, [(0.77, True), (9.01, True), (3.75, True), (26.19, True)])]


class TheTelescope(unittest.TestCase):
    def night(self, day=date(2027, 2, 14), many=5):
        v = Village(3, day, warm_up=2)
        v.weather.update(am="clear", pm="clear")
        while v.minute % DAY != 22 * 60:
            v.tick()
        stars._state(v)["found"] = [f["key"] for f in constellations.FIGURES[:many]]
        return v

    def test_the_moons_of_jupiter(self):
        """How far out each of them was, from the same proper library, and whether it was on the near side."""
        for days, theirs in MOONS:
            for (x, y, near), (out, side) in zip(heavens.jupiter_moons(days), theirs):
                self.assertAlmostEqual(math.hypot(x, y), out, delta=.2)
                self.assertEqual(near, side)

    def test_you_have_to_earn_it(self):
        v = self.night(many=4)
        self.assertEqual((stars.page(v)["scope"]["lent"], "one more figure" in stars.page(v)["scope"]["said"]), (False, True))
        with self.assertRaises(ValueError):
            stars.point(v, "moon")
        with self.assertRaises(ValueError):
            stars.draw(v)
        left = next(m for m in stars.page(v)["mats"])
        self.assertIn("telescope", stars.found(v, left["key"], [n for line in left["lines"] for n in line])["lent"])
        self.assertTrue(stars.page(v)["scope"]["lent"])

    def test_looking_and_drawing(self):
        v = self.night()
        up = {t["key"]: t["up"] for t in stars.page(v)["scope"]["things"]}
        self.assertEqual((up["moon"], up["jupiter"], up["sun"]), (True, True, False))
        stars.point(v, "moon")
        for wrong in ("sun", "teapot", None, 3):
            with self.assertRaises(ValueError):
                stars.point(v, wrong)
        stars.draw(v)
        with self.assertRaises(ValueError):
            stars.draw(v)                                    # one row a night
        scope = stars.page(Village.from_dict(json.loads(v.dumps())))["scope"]
        self.assertEqual(([t["key"] for t in scope["things"] if t["seen"]], scope["drawings"][0]["day"], len(scope["drawings"][0]["moons"]), scope["drawn"]), (["moon"], "14 Feb", 4, True))
        v.stars["scope"]["seen"] = [t[0] for t in telescope.THINGS if t[0] != "jupiter"]
        stars.point(v, "jupiter")
        self.assertTrue(any("put the kettle on" in c["text"] for c in v.chronicle))
        v.weather["pm"] = "rain"
        self.assertFalse(any(t["up"] for t in stars.page(v)["scope"]["things"]))

    def test_the_eclipses_are_the_real_ones(self):
        real = {date(1999, 8, 11): "Sun", date(2015, 3, 20): "Sun", date(2015, 9, 28): "Moon", date(2026, 8, 12): "Sun", date(2026, 8, 28): "Moon", date(2027, 8, 2): "Sun", date(2028, 1, 26): "Sun", date(2028, 12, 31): "Moon", date(2029, 12, 20): "Moon"}
        for day, kind in real.items():
            self.assertEqual((eclipses.on(day) or {}).get("kind"), kind, day)
        self.assertEqual(eclipses._in(2027), [date(2027, 8, 2)])                       # and no others
        self.assertGreater(eclipses.on(date(2026, 8, 12))["much"], .88)
        self.assertEqual(eclipses.coming(date(2026, 12, 25)), date(2027, 8, 2))
        self.assertIsNone(eclipses.on(date(2026, 3, 3)))                               # that one was for Australia

    def test_everybody_comes_out(self):
        for day, seen in ((date(2027, 8, 1), "colander"), (date(2029, 12, 19), "The shadow is round")):
            best = eclipses.on(day + timedelta(days=1))["best"]
            v, most = Village(3, day, warm_up=2), 0
            v.run(17 * 60 + 5 - v.minute % DAY)
            self.assertTrue(any("eclipse of the" in c["text"] and "tomorrow" in c["text"] for c in v.chronicle))
            v.run(DAY - 17 * 60)
            v.weather.update(am="clear", pm="clear")
            while v.minute % DAY != best + 10 - best % 10:
                v.tick()
            most = sum(p.activity in eclipses.LOOKING.values() for p in v.living())
            self.assertGreater(most, 8)
            page = stars.page(v)
            self.assertTrue(page["eclipse"]["now"]["clear"])
            self.assertTrue(any(s["page"] == "stars" and "eclipse" in s["text"] for _, s in today.everything(v)))
            v.run(50)
            self.assertTrue(any(seen in c["text"] and "tomorrow" not in c["text"] for c in v.chronicle), day)
            self.assertFalse(any(p.activity in eclipses.LOOKING.values() for p in v.living()))

    def test_every_word_of_it(self):
        text = [t[3] for t in telescope.THINGS] + [c[-1] for c in telescope.CRATERS + telescope.SEAS]
        self.assertEqual(len(text), len(set(text)))
        for name, up, along, km, said in telescope.CRATERS + telescope.SEAS:
            self.assertLess(max(abs(up), abs(along)), 72, name)
            self.assertTrue(said.endswith("."), name)


class TheSupper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 1, 26), warm_up=12)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def answer(self, plan):
        """Somebody who is good at this sort of thing."""
        at, fuss = {}, lambda g: -sum(g == w["who"] or g in w["others"] for w in plan["wishes"])
        order = sorted(plan["guests"], key=fuss)

        def place(n):
            if n == len(order):
                return True
            for seat in set(range(supper.SEATS)) - set(at.values()):
                at[order[n]] = seat
                if all(supper.kept(w, at) is not False for w in plan["wishes"]) and place(n + 1):
                    return True
                del at[order[n]]
            return False
        self.assertTrue(place(0), "it can't be done")
        return at

    def test_the_calendar(self):
        for year in range(2026, 2034):
            days = [date(year, 1, 1) + timedelta(days=n) for n in range(365)]
            days = [d for d in days if any(e["key"] in ("supper", "harvest") for e in almanac.events_on(d))]
            self.assertIn(len(days), (10, 11))                                     # Hallowe'en sometimes has the hall
            self.assertTrue(all(d.month != 12 and (d + timedelta(days=7)).month != d.month for d in days))
            for d in days:
                self.assertEqual(sum(e["place"] == "hall" and e["end"] > 18 * 60 for e in almanac.events_on(d)), 1, d)

    def test_it_can_always_be_done(self):
        for seed in range(1, 7):
            v = Village(seed, date(2027, 1, 26), warm_up=4)
            plan = supper.current(v)
            self.assertEqual((len(set(plan["guests"])), len(plan["wishes"]) >= supper.SEATS), (supper.SEATS, True))
            self.answer(plan)
            for wish in plan["wishes"]:
                self.assertFalse(re.search(r"[{}]|\.\.|  ", wish["text"]), wish["text"])
                self.assertTrue(wish["text"].endswith("."))

    def test_pleasing_everybody(self):
        v = self.copy()
        for who, seat in self.answer(supper.current(v)).items():
            supper.sit(v, who, seat)
        self.assertTrue(all(w["kept"] for w in supper.page(v)["wishes"]))
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(3 * DAY + 19 * 60 - v.minute % DAY)
        self.assertEqual(v.today().weekday(), 4)
        guests = supper.current(v)["guests"]
        self.assertGreater(sum(v.people[g].place == "hall" for g in guests), 7)
        self.assertTrue(supper.page(v)["begun"])
        with self.assertRaises(ValueError):
            supper.sit(v, guests[0], 3)
        with self.assertRaises(ValueError):
            supper.clear(v)
        v.run(3 * 60)
        self.assertTrue(any("Every single person got the seat" in c["text"] for c in v.chronicle))
        page = supper.page(v)
        self.assertEqual((page["name"], page["past"][0]["kept"] == page["past"][0]["of"], page["past"][0]["notes"], page["seats"]), ("The Pie Supper", True, [], [None] * supper.SEATS))

    def test_not_bothering(self):
        v = self.copy()
        v.run(3 * DAY + 22 * 60 - v.minute % DAY)
        self.assertTrue(any("alphabetical order" in c["text"] for c in v.chronicle))
        last = supper.page(v)["past"][0]
        self.assertEqual((last["planned"], len(last["notes"])), (False, last["of"] - last["kept"]))

    def test_the_harvest_supper(self):
        v = Village(4, date(2027, 9, 25), warm_up=2)
        v.run(22 * 60 - v.minute % DAY)
        self.assertTrue(any("sat down to the Harvest Supper" in c["text"] and "alphabetical" in c["text"] for c in v.chronicle))

    def test_moving_people_about(self):
        v = self.copy()
        a, b = supper.current(v)["guests"][:2]
        supper.sit(v, a, 0)
        supper.sit(v, b, 4)
        supper.sit(v, a, 4)
        self.assertEqual((supper.current(v)["seats"][0], supper.current(v)["seats"][4]), (b, a))
        supper.sit(v, a, None)
        self.assertNotIn(a, supper.current(v)["seats"])
        for who, seat in ((a, 10), (a, -1), (a, True), (a, "1"), (a, 1.0), ("p999", 1), (None, 1)):
            with self.assertRaises(ValueError):
                supper.sit(v, who, seat)
        supper.clear(v)
        self.assertEqual(supper.current(v)["seats"], [None] * supper.SEATS)
        v.people[a].alive = False                                                   # somebody can't come after all
        self.assertNotIn(a, supper.current(v)["guests"])

    def test_what_is_worth_doing(self):
        v = self.copy()
        v.run(2 * DAY)
        self.assertTrue(any(s["page"] == "supper" for _, s in today.everything(v)))
        keeper = type("K", (), dict(village=v))
        got = server.seat_somebody(keeper, dict(do="sit", who="nobody", seat=1))
        self.assertEqual((got["ok"], got["said"]), (False, "They are not coming."))
        self.assertTrue(server.seat_somebody(keeper, dict(do="clear"))["ok"])


class YourStars(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(6, date(2027, 5, 4), warm_up=6)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_they_are_always_right_if_nobody_interferes(self):
        for minutes in (0, 7):                                       # it must not matter when you ask
            v = self.copy()
            v.run(minutes)
            horoscope.cast(v)
            fates = v.horoscope["signs"]
            self.assertGreater(len(fates), 8)
            self.assertEqual(len({f["sign"] for f in fates}), len(fates))
            for f in fates:
                self.assertTrue(v.minute < f["t"] < v.horoscope["until"])
                self.assertFalse(re.search(r"[{}]|  ", f["text"]), f["text"])
                self.assertEqual(horoscope.sign(date.fromisoformat(v.people[f["who"]].born)), f["sign"])
            v.run(3 * DAY)
            v = Village.from_dict(json.loads(v.dumps()))             # nor whether you go away in the middle
            v.run(4 * DAY + 10)
            self.assertEqual((v.horoscope["right"], v.horoscope["wrong"]), (len(fates), 0))
            self.assertTrue(any("was right about everything" in c["text"] for c in v.chronicle))

    def test_looking_ahead_changes_nothing(self):
        v = self.copy()
        horoscope.cast(v)
        horoscope.page(v)
        after = json.loads(v.dumps())
        after["horoscope"] = None
        self.assertEqual(after, json.loads(self.v.dumps()))

    def test_meddling(self):
        v = self.copy()
        horoscope.cast(v)
        v.rng.random()                                               # this is all it takes
        v.run(7 * DAY + 10)
        book = v.horoscope
        self.assertGreater(book["wrong"], 0)
        self.assertEqual(book["right"] + book["wrong"], len(book["signs"]))
        self.assertTrue(all(f["after"].startswith("It came true" if f["true"] else "It did not") for f in book["signs"]))
        horoscope.cast(v)                                            # and the score is kept
        self.assertEqual((v.horoscope["wrong"], v.horoscope["weeks"], v.horoscope["by"]), (book["wrong"], 2, book["by"]))

    def test_once_a_week(self):
        keeper = type("K", (), dict(village=self.copy()))
        self.assertFalse(horoscope.page(keeper.village)["on"])
        self.assertTrue(server.have_them_done(keeper, dict(do="cast"))["on"])
        self.assertFalse(server.have_them_done(keeper, dict(do="cast"))["ok"])

    def test_birthdays(self):
        for month, day, sign, really in ((1, 1, "Capricorn", "Sagittarius"), (1, 20, "Aquarius", "Capricorn"), (3, 20, "Pisces", "Pisces"), (3, 21, "Aries", "Pisces"),
                                         (12, 5, "Sagittarius", "Ophiuchus"), (12, 31, "Capricorn", "Sagittarius"), (11, 25, "Sagittarius", "Scorpio")):
            born = date(1960, month, day)
            self.assertEqual((horoscope.sign(born), horoscope.really(born)), (sign, really), born)

    def test_the_wheel(self):
        from slumber import heavens
        at = {w["name"]: w for w in horoscope.wheel(heavens.days_since_2000(date(2027, 2, 20), 720))}
        for name, where in (("The Sun", 331.6), ("The Moon", 145.1), ("Mercury", 327.8), ("Venus", 289.6), ("Mars", 150.4), ("Jupiter", 140.8), ("Saturn", 12.2)):
            self.assertAlmostEqual(at[name]["at"], where, delta=.3)
        self.assertEqual([n for n, w in at.items() if w["backwards"]], ["Mercury", "Mars", "Jupiter"])


class TheBand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 6, 8), warm_up=3)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_who_is_in_it(self):
        v = self.copy()
        who = band.players(v)
        self.assertEqual((len(set(who)), None in who), (5, False))
        self.assertEqual(who, band.players(v))
        band.keep(v, band.TUNES["Ode to Joy"], 1)
        v.people[who[2]].alive = False
        after = band.players(v)
        self.assertNotIn(who[2], after)
        self.assertEqual([a == b for a, b in zip(who, after)], [True, True, False, True, True])      # the rest keep their instruments
        self.assertEqual(set(band.WAYS), set(words.TRAITS))

    def test_the_tunes(self):
        for name, tune in band.TUNES.items():
            self.assertEqual(band._checked(tune, 0), (tune, 0), name)

    def test_the_village_tune_is_on_the_wireless(self):
        from slumber import wireless
        v = self.copy()
        lane = 19 * 60 + 5 - v.minute % DAY
        before = wireless.broadcast(v, "local", v.minute + lane)["lines"]
        self.assertIsNone(band.air(v))
        band.choose(v, band.TUNES["Twinkle, Twinkle"], 1, "  Pudding   {March}  ")
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(band.air(v), dict(tune="Pudding {March}", abc="C2C2G2G2A2A2G4F2F2E2E2D2D2C4", beat=.22))
        self.assertEqual(wireless.broadcast(v, "local", v.minute + lane)["lines"][2:], before)
        self.assertIn(band.air(v), wireless.broadcast(v, "light", v.minute - v.minute % DAY + 12 * 60)["lines"])
        news = [c for c in v.chronicle if "Pudding {March}" in c["text"]]
        band.choose(v, band.TUNES["London Bridge"], 2, "Another")
        self.assertEqual((len(news), any("Another" in c["text"] for c in v.chronicle)), (1, False))

    def test_things_that_it_will_not_play(self):
        v, good = self.copy(), band.TUNES["Ode to Joy"]
        for tune, pace, name in ((good + ".", 1, "A"), (good[:-1], 1, "A"), ("H" * 32, 1, "A"), (None, 1, "A"), (list(good), 1, "A"), (good, 3, "A"), (good, True, "A"), (good, -1, "A"),
                                 (good, 1, ""), (good, 1, None), (good, 1, "A" * 31), (good, 1, "A\u202eB"), ("." * 32, 1, "A")):
            with self.assertRaises(ValueError):
                band.choose(v, tune, pace, name)
        self.assertIsNone(v.band)
        keeper = type("K", (), dict(village=v))
        self.assertFalse(server.strike_up_the_band(keeper, dict(do="keep", tune="", pace=1))["ok"])
        self.assertEqual(server.strike_up_the_band(keeper, dict(do="keep", tune="." * 32, pace=2))["pace"], 2)


class TheDoorstep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 10, 31), warm_up=3)
        cls.v.run((16 * 60 + 10 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_there_is_only_one_answer(self):
        for seed in range(1, 6):
            v = Village(seed, date(2027, 10, 31), warm_up=2)
            v.run((16 * 60 - v.minute) % DAY)
            book = v.callers["list"]
            self.assertEqual((len({c["who"] for c in book}), len({c["costume"] for c in book})), (callers.CALLERS, callers.CALLERS))
            for c in book:
                self.assertEqual(len(set(c["names"])), callers.NAMES)
                self.assertEqual([i for i in c["names"] if callers._fits(v, v.people[i], c)], [c["who"]])
        self.assertEqual((set(callers.SLIPS), set(callers.MORE)), (set(words.TRAITS), set(words.HOBBIES)))

    def test_nobody_is_given_away(self):
        v = self.copy()
        seen = callers.page(v)["callers"]
        self.assertEqual((len(seen), seen[0]["done"], seen[0]["more"], "who" in seen[0], "right" in seen[0]), (1, False, "", False, False))
        callers.ask(v, 0)
        self.assertTrue(callers.page(v)["callers"][0]["more"])

    def test_guessing(self):
        for right in (0, 1, 2, 8):
            v = self.copy()
            for n, c in enumerate(v.callers["list"]):
                self.assertTrue(any(s["page"] == "callers" for _, s in today.everything(v)))
                callers.guess(v, n, c["who"] if n < right else next(i for i in c["names"] if i != c["who"]))
                v = Village.from_dict(json.loads(v.dumps()))
            page = callers.page(v)
            self.assertEqual((page["right"], page["left"], len(page["callers"])), (right, 0, 8))
            self.assertTrue(any("costume" in c["text"] and "door" in c["text"] or "nobody was recognised" in c["text"] for c in v.chronicle))
            with self.assertRaises(ValueError):
                callers.guess(v, 7, c["who"])

    def test_things_that_do_not_work(self):
        v = self.copy()
        for n, who in ((1, "p1"), (True, "p1"), ("0", "p1"), (None, "p1"), (0, "nobody"), (0, None), (0, ["p1"])):
            with self.assertRaises(ValueError):
                callers.guess(v, n, who)
        v.run(DAY)
        self.assertFalse(callers.page(v)["here"])
        keeper = type("K", (), dict(village=v))
        self.assertFalse(server.open_the_door(keeper, dict(do="ask", n=0))["ok"])
        self.assertFalse(callers.page(Village(3, date(2027, 6, 1), warm_up=1))["here"])


class TheNoticeboard(unittest.TestCase):
    """The board is all in the browser, so this only checks that nothing has been left off it, or pinned up twice."""

    def test_every_notice_goes_somewhere(self):
        web = Path(__file__).parent.parent / "slumber" / "web"
        board, app = (web / "board.js").read_text(encoding="utf-8"), (web / "app.js").read_text(encoding="utf-8")
        cards = re.findall(r'^    \["(\w+)", "[^"]+", "[^"]+", \(\) => (\w+)\(\)\],$', board, re.M)
        self.assertGreaterEqual(len(cards), 30)
        self.assertEqual(len(cards), len({key for key, _ in cards}))
        known = next(line for line in app.splitlines() if "const others = {" in line) + app.split("const others = {", 1)[1].split("};", 1)[0]
        everything = "".join(f.read_text(encoding="utf-8") for f in web.glob("*.js"))
        for key, draws in cards:
            self.assertRegex(everything, rf"function {draws}\(")
            if key != "map":
                self.assertRegex(known, rf"\b{key}:", key)


    def test_it_is_easy_to_find_your_way_about(self):
        """No heading has nearly everything under it, or hardly anything."""
        board = (Path(__file__).parent.parent / "slumber" / "web" / "board.js").read_text(encoding="utf-8")
        parts = re.findall(r'^  \["([^"]+)", \[\n(.*?)^  \]\],$', board[:board.index("const FIRST")], re.M | re.S)
        self.assertEqual(len(parts), 10)
        for name, cards in parts:
            self.assertTrue(5 <= cards.count("() =>") <= 18, name)


class HideAndSeekFromAbove(unittest.TestCase):
    def village(self, hour=12, day=5):
        v = Village(5, date(2027, 6, day), warm_up=0)
        v.run(20)
        v.run((hour * 60 - v.minute) % 1440)
        return v

    def left(self, v):
        now = v.seek["above"]["now"]
        return [h for h in now["hid"] if h["id"] not in now["found"]]

    def test_a_whole_game(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((hideseek.above(v)["why"], hideseek.above(v)["now"], v.dumps()), ("", None, before))
        hideseek.begin_above(v)
        with self.assertRaises(ValueError):
            hideseek.begin_above(v)
        hid, sides = self.left(v), hideseek._sides(v)
        self.assertGreater(len(sides), 15)
        self.assertEqual(len({h["place"] for h in hid}), len(hid))
        self.assertTrue(all(h["side"] in sides[h["place"]] for h in hid))
        for n in range(len(hid)):
            v = Village.from_dict(json.loads(v.dumps()))
            got = hideseek.look(v, self.left(v)[0]["place"])
            self.assertEqual((got["found"] in {h["id"] for h in hid}, got["over"]), (True, n == len(hid) - 1))
        self.assertIn("That’s everybody", got["said"])
        self.assertEqual((hideseek.tally(v), hideseek.above(v)["best"]), ((1, True), len(hid)))
        self.assertIn("hide and seek", v.chronicle[-1]["text"])
        self.assertEqual(hideseek.page(v)["games"], 0)             # which is for the other way of playing
        hideseek.start(v)
        self.assertEqual(hideseek.tally(v), (1, True))

    def test_somebody_loses_their_nerve(self):
        v = self.village()
        hideseek.begin_above(v)
        for n in range(1, 9):
            empty = next(key for key in hideseek._sides(v) if key not in {h["place"] for h in self.left(v)})
            before = {h["id"]: h["place"] for h in self.left(v)}
            got = hideseek.look(v, empty)
            after = {h["id"]: h["place"] for h in self.left(v)}
            self.assertEqual(bool(got["ran"]), n == hideseek.FLIT)
            self.assertEqual([i for i in before if before[i] != after[i]], [got["ran"]["id"]] if got["ran"] else [])
            self.assertEqual(len(set(after.values())), len(after))
            self.assertTrue(any(words in got["said"] for _, words in hideseek.NEAR))
        self.assertIn("called them all in", hideseek.call_in(v))
        self.assertEqual((hideseek.tally(v), hideseek.above(v)["now"]), ((0, False), None))

    def test_when_nobody_can_come_out(self):
        for hour in (3, 8, 21, 23):
            v = self.village(hour)
            self.assertTrue(hideseek.above(v)["why"])
            with self.assertRaises(ValueError):
                hideseek.begin_above(v)
            self.assertEqual(nap.page(v)["waiting"]["hideseek"], "morning")

    def test_nonsense(self):
        v = self.village()
        for go in (lambda: hideseek.look(v, "church"), lambda: hideseek.call_in(v)):
            with self.assertRaises(ValueError):
                go()
        hideseek.begin_above(v)
        for place in (None, 1, "", "pond", "nowhere", ["church"], {}):
            with self.assertRaises(ValueError):
                hideseek.look(v, place)
        self.assertEqual(v.seek["above"]["now"]["looks"], 0)


class TheGhostWalk(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def test_the_visitors_and_the_stories(self):
        for sort in ghostwalk.KINDS:
            self.assertEqual([sum(v[n] == sort for v in ghostwalk.VISITORS) for n in (1, 2)], [3, 3])      # so three ways of putting it are always enough
            self.assertEqual([len(set(ghostwalk.REACTS[sort][how])) for how in ("love", "hate")], [3, 3])
        self.assertEqual(len({v[1:3] for v in ghostwalk.VISITORS}), 12)
        kinds = {p["kind"] for p in self.village.map.places.values()}
        for place, stories in ghostwalk.STORIES.items():
            self.assertIn(place, kinds)
            self.assertEqual(set(stories), set(ghostwalk.KINDS))
            for text in stories.values():
                self.assertNotIn("{", text.format(a="A", ghost="B", place="C"))

    def test_every_walk_can_be_done(self):
        for go in range(25):
            party, stops, offers, best = ghostwalk._plan(8, go)
            self.assertEqual((len(set(party)), len(set(stops)), stops[-1]), (6, 6, "church"))
            ways = [tips for tips, left, _ in (ghostwalk.walk(party, told) for told in itertools.product(*offers)) if not left]
            self.assertTrue(3 <= len(ways) <= ghostwalk.EASY)
            self.assertEqual(max(ways), best)

    def lead(self, told):
        v = self.village
        ghostwalk.start(v)
        for stop in range(6):
            now = ghostwalk.page(v)["now"]
            if now["over"]:
                break
            self.assertEqual(now["stop"], stop)
            ghostwalk.tell(v, stop, told(now, stop))
            after = ghostwalk.page(v)["now"]["after"]
            self.assertEqual(len({a.split(" ", 1)[1] for a in after}), len(after))
        now = ghostwalk.page(v)["now"]
        self.assertTrue(now["over"])
        return now

    def test_going_round(self):
        v = self.village
        party, _, offers, best = ghostwalk._plan(8, 0)
        good = next(told for told in itertools.product(*offers) if ghostwalk.walk(party, told)[0] == best and not ghostwalk.walk(party, told)[1])
        now = self.lead(lambda now, stop: good[stop])
        self.assertEqual((now["tips"], now["most"], [p["gone"] for p in now["people"]]), (best, best, [None] * 6))
        self.assertEqual(ghostwalk.tally(v), (1, True))
        for n in range(12):
            now = self.lead(lambda now, stop: now["offers"][n % 3][0])
            for p in now["people"]:
                self.assertEqual(p["gone"] is None, p["patience"] > 0)
        self.assertEqual(ghostwalk.tally(v)[0], 13)
        self.assertEqual(len([e for e in v.chronicle if "ghost walk" in e["text"]]), 2)

    def test_nonsense(self):
        v = self.village
        with self.assertRaises(ValueError):
            ghostwalk.tell(v, 0, "fact")
        ghostwalk.start(v)
        offers = [kind for kind, _ in ghostwalk.page(v)["now"]["offers"]]
        missing = next(k for k in ghostwalk.KINDS if k not in offers)
        for stop, kind in [(1, offers[0]), (True, offers[0]), ("0", offers[0]), (None, offers[0]), (0, missing), (0, None), (0, []), (0, "lies")]:
            with self.assertRaises(ValueError):
                ghostwalk.tell(v, stop, kind)
        ghostwalk.tell(v, 0, offers[0])
        with self.assertRaises(ValueError):
            ghostwalk.tell(v, 0, offers[0])                                      # pressing it twice
        before = v.dumps()
        self.assertEqual(ghostwalk.page(v), ghostwalk.page(Village.from_dict(json.loads(before))))
        self.assertEqual(v.dumps(), before)


class TheKaleidoscope(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def test_filling_it(self):
        v = self.village
        for nonsense in (None, "red", [], ["red"], ["red", "red"], ["red", 3], ["red", "cheese"], ["red", ["blue"]], list(kaleidoscope.THINGS)[:7]):
            with self.assertRaises(ValueError):
                kaleidoscope.fill(v, nonsense)
        with self.assertRaises(ValueError):
            kaleidoscope.show(v)                                                 # there isn't anything in it
        self.assertIsNone(v.kaleidoscope)
        kaleidoscope.fill(v, ["star", "red"])
        self.assertEqual(kaleidoscope.page(v)["inside"], ["red", "star"])
        script = Path(kaleidoscope.__file__).with_name("web").joinpath("kaleidoscope.js").read_text(encoding="utf-8")
        for thing in kaleidoscope.THINGS:
            self.assertIn(f"{thing}: (c", script)

    def test_letting_people_have_a_look(self):
        v = self.village
        kaleidoscope.fill(v, ["marble", "leaf", "clip"])
        said = []
        for n in range(kaleidoscope.ENOUGH):
            self.assertEqual(kaleidoscope.tally(v), (1, False))
            said.append(kaleidoscope.show(v))
        self.assertEqual(kaleidoscope.tally(v), (1, True))
        self.assertEqual(len(set(v.kaleidoscope["looked"])), kaleidoscope.ENOUGH)
        self.assertEqual(len([e for e in v.chronicle if "kaleidoscope" in e["text"]]), 1)
        for n in range(80):                                                      # long after everybody's had a go
            said.append(kaleidoscope.show(v))
        self.assertEqual(len(v.kaleidoscope["looked"]), len(set(v.kaleidoscope["looked"])))
        self.assertFalse([s for s in said if "{" in s])
        self.assertEqual(len(kaleidoscope.page(v)["said"]), 5)
        before = v.dumps()
        self.assertEqual(kaleidoscope.page(v), kaleidoscope.page(Village.from_dict(json.loads(before))))
        self.assertEqual(v.dumps(), before)


class TheAuction(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def go(self, limit, v=None):
        """Go to a whole sale, bidding up to whatever the limit says for each of the lots."""
        v = v or self.village
        auction.start(v)
        while not auction.page(v)["now"]["over"]:
            now = auction.page(v)["now"]
            self.assertLessEqual(now["price"], 20)
            thing, said = auction._plan(v.seed, now["go"])[0][now["lot"]]
            auction.bid(v, now["turn"], "b" if now["price"] + 1 <= min(now["purse"], limit(thing, said)) else "p")
        return auction.page(v)["now"]

    def test_the_lots_and_the_words(self):
        script = Path(auction.__file__).with_name("web").joinpath("auction.js").read_text(encoding="utf-8")
        for key, a, name, sort, good in auction.THINGS:
            self.assertIn(f"    {key}(c) {{", script)
            self.assertIn(sort, auction.SORTS)
            for text, _, truth in auction.SAYS.values():
                said = text.format(A=f"{a} {name}".capitalize(), x=name)
                self.assertNotIn("{", said + truth)
        hints = " ".join(words for _, some in auction.page(self.village)["words"] for words in some)
        for words in ("enthusiast", "honest", "of some age", "much loved", "in good order", "as you see it", "a mark", "cupboard", "bank"):
            self.assertIn(words, hints)
        self.assertEqual(len(auction.SAYS), 9)

    def test_listening_is_worth_it(self):
        knows, believes = [], []
        for n in range(25):
            for how, limit in ((knows, lambda thing, said: auction.worth(thing, said) - 1), (believes, lambda thing, said: auction.THINGS[thing][4] - 1)):
                moves = ""
                while auction._sell(8, n, moves)["lot"] < auction.LOTS:
                    here = auction._sell(8, n, moves)
                    moves += "b" if here["price"] + 1 <= min(here["purses"][3], limit(*auction._plan(8, n)[0][here["lot"]])) else "p"
                here = auction._sell(8, n, moves)
                self.assertTrue(all(purse >= 0 for purse in here["purses"]))
                self.assertEqual(sum(one["price"] for one in here["sold"] if one["to"] is not None) + sum(here["purses"]), 80)
                how.append(sum(auction.worth(*auction._plan(8, n)[0][one["lot"]]) - one["price"] for one in here["sold"] if one["to"] == 3))
        self.assertGreater(min(knows), 0)
        self.assertGreater(max(knows), auction.STAR)
        self.assertLess(sum(believes), 25 * 3)

    def test_going_to_a_sale(self):
        v = self.village
        now = self.go(lambda thing, said: 0)
        self.assertEqual((now["purse"], now["profit"], auction.tally(v), auction.page(v)["best"], auction.page(v)["home"]), (20, 0, (1, False), None, []))
        for n in range(12):
            now = self.go(lambda thing, said: int(auction.worth(thing, said) * .7))
            self.assertEqual(now["profit"], sum(s["worth"] - s["price"] for s in now["sold"] if s["yours"]))
        self.assertEqual(auction.tally(v), (13, True))
        self.assertGreaterEqual(auction.page(v)["best"], auction.STAR)
        self.assertLessEqual(len(auction.page(v)["home"]), 12)
        self.assertEqual(len([e for e in v.chronicle if "from the auction" in e["text"]]), 1)

    def test_nonsense(self):
        v = self.village
        with self.assertRaises(ValueError):
            auction.bid(v, 0, "b")
        auction.start(v)
        with self.assertRaises(ValueError):
            auction.start(v)                                                     # one at a time
        for turn, how in [(1, "b"), (True, "b"), (None, "b"), ("0", "b"), (0, "bb"), (0, None), (0, ["b"]), (0, "")]:
            with self.assertRaises(ValueError):
                auction.bid(v, turn, how)
        auction.bid(v, 0, "b")
        with self.assertRaises(ValueError):
            auction.bid(v, 0, "b")                                               # pressing it twice
        before = v.dumps()
        self.assertEqual(auction.page(v), auction.page(Village.from_dict(json.loads(before))))
        self.assertEqual(v.dumps(), before)


class TheBrokenTile(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def answer(self, n):
        _, across, down = tangram.picture(n)
        return [[way, x + across, y + down] for way, x, y in tangram.PICTURES[n][3]]

    def test_the_pictures(self):
        self.assertEqual(len({p[0] for p in tangram.PICTURES}), len(tangram.PICTURES))
        self.assertEqual({kind: len(ways) for kind, ways in tangram.WAYS.items()}, dict(L=4, M=4, S=4, Q=1, P=4))
        self.assertEqual(len(set(tangram._covered(tangram.TRAY))), 64)           # nothing's underneath anything else
        for n in range(len(tangram.PICTURES)):
            covered = tangram._covered(self.answer(n))
            self.assertEqual((len(covered), set(covered)), (64, set(tangram.picture(n)[0])))
            self.assertTrue(all(0 <= x < tangram.WIDE and 0 <= y < 9 for x, y, _ in covered))
        self.assertEqual(len({frozenset(tangram.picture(n)[0]) for n in range(len(tangram.PICTURES))}), len(tangram.PICTURES))

    def test_doing_them(self):
        v = self.village
        for n in range(tangram.ENOUGH):
            self.assertEqual(tangram.tally(v), (n, False))
            tangram.start(v, n)
            self.assertEqual(tangram.page(v)["pictures"][n]["name"], "")         # it's a secret
            answer = self.answer(n)
            tangram.put(v, n, answer[:6] + [list(tangram.TRAY[6])])
            self.assertEqual((tangram.page(v)["now"]["over"], tangram.page(v)["now"]["name"]), (False, ""))
            # The two big ones are the same, so it's just as good with them the other way about.
            tangram.put(v, n, [answer[1], answer[0]] + answer[2:])
            self.assertEqual((tangram.page(v)["now"]["over"], tangram.page(v)["now"]["name"]), (True, tangram.PICTURES[n][1]))
        self.assertEqual(tangram.tally(v), (tangram.ENOUGH, True))
        self.assertEqual(len([e for e in v.chronicle if "one broken tile" in e["text"]]), 1)

    def test_being_helped(self):
        v = self.village
        for n in range(len(tangram.PICTURES)):
            tangram.start(v, n)
            for _ in range(6):
                tangram.show(v, n)
            now = tangram.page(v)["now"]
            self.assertFalse(now["over"])
            self.assertEqual(now["pieces"][:6], self.answer(n)[:6])
            tangram.put(v, n, self.answer(n))
            self.assertEqual(tangram.page(v)["pictures"][n]["done"], 1)
        self.assertEqual(tangram.tally(v), (len(tangram.PICTURES), False))       # there's no star for that
        tangram.start(v, 3)
        tangram.put(v, 3, self.answer(3))
        tangram.start(v, 3)
        tangram.show(v, 3)
        tangram.put(v, 3, self.answer(3))
        self.assertEqual(tangram.page(v)["pictures"][3]["done"], 2)              # and having done it once by yourself still counts

    def test_nonsense(self):
        v = self.village
        for number in (None, True, -1, 24, "3", 2.0):
            with self.assertRaises(ValueError):
                tangram.start(v, number)
        with self.assertRaises(ValueError):
            tangram.put(v, 0, self.answer(0))
        tangram.start(v, 0)
        good = [list(piece) for piece in tangram.TRAY]
        for pieces in (None, [], good[:6], good + [[0, 0, 0]], [[4, 0, 0]] + good[1:], [[0, 9, 0]] + good[1:], [[0, -1, 0]] + good[1:], [[0, 0, 14]] + good[1:], [[0, 0, True]] + good[1:], [[0, 0]] + good[1:], ["abc"] + good[1:], [[0, 0, 1.5]] + good[1:]):
            with self.assertRaises(ValueError):
                tangram.put(v, 0, pieces)
        with self.assertRaises(ValueError):
            tangram.put(v, 1, good)
        before = v.dumps()
        self.assertEqual(json.dumps(tangram.page(v)), json.dumps(tangram.page(Village.from_dict(json.loads(before)))))
        self.assertEqual(v.dumps(), before)


class TheFerry(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def way(self, number):
        """What to put in the boat each time, to do it in the fewest trips."""
        names, seats = ferry.JOBS[number]
        everybody = frozenset(names.split())
        waiting, seen = [(everybody, True, ())], {(everybody, True)}
        for near, here, loads in waiting:
            if not near and not here:
                return loads
            bank = near if here else everybody - near
            for load in ferry._loads(sorted(everybody), seats):
                then = (near - load if here else near | load), not here
                if load <= bank and not ferry.quarrel(bank - load) and then not in seen:
                    seen.add(then)
                    waiting.append((*then, loads + (sorted(load),)))

    def test_who_is_going(self):
        script = Path(ferry.__file__).with_name("web").joinpath("ferry.js").read_text(encoding="utf-8")
        for fare in ferry.FARES:
            self.assertIn(f"    {fare}(c) {{", script)
        self.assertEqual(len(set(ferry.JOBS)), len(ferry.JOBS))
        for n, (names, seats) in enumerate(ferry.JOBS):
            who = names.split()
            self.assertTrue(set(who) <= set(ferry.FARES))
            self.assertEqual("one" in who, "other" in who)
            for fare in who:                                                     # there's nobody who isn't any bother
                self.assertTrue(any(fare in (a, b) and {a, b} <= set(who) for a, b, _, _ in ferry.TROUBLE), (n, fare))
        self.assertEqual([ferry.fewest(n) for n in (0, 1, 13, 14)], [3, 7, 11, 11])

    def test_doing_them_all(self):
        v = self.village
        for n in range(len(ferry.JOBS)):
            self.assertEqual(ferry.tally(v), (n, n >= ferry.ENOUGH))
            ferry.start(v, n)
            for trip, load in enumerate(self.way(n)):
                self.assertEqual(ferry.row(v, trip, load), "")
            now = ferry.page(v)["now"]
            self.assertEqual((now["over"], now["trips"], now["slips"]), (True, ferry.fewest(n), 0))
        self.assertEqual(len([e for e in v.chronicle if "so has the piano" in e["text"]]), 1)

    def test_getting_it_wrong(self):
        v = self.village
        ferry.start(v, 1)
        said = ferry.row(v, 0, ["corn"])
        self.assertIn("feathers", said)
        now = ferry.page(v)["now"]
        self.assertEqual((now["trips"], now["slips"], now["here"], all(f["near"] for f in now["fares"])), (0, 1, True, True))
        for trip, load in [(0, ["goose"]), (True, ["goose"]), (None, ["goose"]), (1, "goose"), (1, ["goose", "goose"]), (1, ["goose", "corn"]), (1, ["cow"]), (1, [3]), (1, None), (1, [["goose"]])]:
            with self.assertRaises(ValueError):
                ferry.row(v, trip, load)
        for trip, load in enumerate(self.way(1), 1):
            ferry.row(v, trip, load)
        self.assertEqual((ferry.page(v)["jobs"][1]["best"], ferry.page(v)["perfect"]), (8, 0))
        with self.assertRaises(ValueError):
            ferry.row(v, 8, [])                                                  # they're all over there
        ferry.start(v, 1)
        for trip, load in enumerate(self.way(1)):
            ferry.row(v, trip, load)
        self.assertEqual((ferry.page(v)["jobs"][1]["best"], ferry.page(v)["perfect"]), (7, 1))
        for number in (None, True, -1, len(ferry.JOBS), "1"):
            with self.assertRaises(ValueError):
                ferry.start(v, number)

    def test_two_people_who_are_not_speaking(self):
        v = self.village
        a, b = [p for p in v.living() if v.is_adult(p)][:2]
        v.bonds = {f"{a.id}|{b.id}": dict(kind="feud", since=0)}
        ferry.start(v, 6)
        now = ferry.page(v)["now"]
        self.assertTrue({a.first, b.first} <= {f["name"] for f in now["fares"]})
        self.assertTrue(any(a.first in rule and b.first in rule for rule in now["rules"]))
        with self.assertRaises(ValueError):
            ferry.row(v, 0, ["one", "other"])
        before = v.dumps()
        self.assertEqual(ferry.page(v), ferry.page(Village.from_dict(json.loads(before))))
        self.assertEqual(v.dumps(), before)


class Nicknames(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def test_everything_has_a_name_for_it(self):
        keys = [incident["key"] for incident in words.INCIDENTS]
        self.assertEqual(sorted(keys), sorted(nicknames.NAMES))
        self.assertEqual(len(set(nicknames.NAMES.values())), len(keys))
        self.assertEqual(set(nicknames.LIKES), set(words.TRAITS))
        self.assertEqual(set(nicknames.NATURES), set(words.TRAITS))
        self.assertTrue(set(words.HATS) <= set(nicknames.HATS))

    def test_it_takes_two_goes_and_somebody_watching(self):
        v = self.village
        v.nicknames = nicknames._empty()
        a, b, c = [p for p in v.living() if v.is_adult(p)][:3]
        pond, bun = nicknames.INCIDENTS["pond"], nicknames.INCIDENTS["bun"]
        nicknames.noted(v, a, pond, [b])
        nicknames.noted(v, a, bun, [b])
        self.assertEqual(v.nicknames["names"], [])
        nicknames.noted(v, a, pond, [])                                          # nobody saw
        self.assertEqual(v.nicknames["names"], [])
        nicknames.noted(v, a, pond, [b])
        self.assertEqual([(one["nick"], one["who"], one["by"]) for one in v.nicknames["names"]], [("Puddleduck", a.id, b.id)])
        nicknames.noted(v, a, bun, [b])                                          # one's enough for anybody
        self.assertEqual(len(v.nicknames["names"]), 1)
        self.assertNotIn(a.first, v.chronicle[-1]["text"])
        for _ in range(2):
            nicknames.noted(v, c, pond, [b])
        self.assertEqual(v.nicknames["names"][-1]["nick"], "The Other Puddleduck")
        v.minute += nicknames.SOON + 1
        nicknames.noted(v, b, bun, [a])
        self.assertEqual(list(v.nicknames["seen"]), [b.id])                      # the rest's been forgotten
        v.minute += nicknames.LASTS
        for _ in range(2):
            nicknames.noted(v, a, bun, [b])
        self.assertEqual([one["nick"] for one in v.nicknames["names"] if one["who"] == a.id], ["Icing"])

    def test_the_clues_are_enough(self):
        v = self.village
        for one in nicknames._book(v)["names"]:
            line = [v.people[i] for i in one["line"]]
            self.assertEqual((len(line), len(one["clues"])), (nicknames.AROUND, 2))
            fits = [p.id for p in line if one["clues"][0] in [c[2] for c in nicknames._visible(p)] and one["clues"][1] in [c[2] for c in nicknames._known(p)]]
            self.assertEqual(fits, [one["who"]])

    def test_working_it_out(self):
        v = self.village
        v.nicknames = None                                                       # as it'd be in an old village
        before = v.dumps()
        now = nicknames.page(v)["now"]
        self.assertEqual(v.dumps(), before)
        self.assertNotIn("who", now)
        who = nicknames._book(v)["names"][0]["who"]
        self.assertEqual(nicknames.called(v, v.people[who]), "")
        wrong = next(p["id"] for p in now["line"] if p["id"] != who)
        self.assertFalse(nicknames.guess(v, now["number"], wrong)["right"])
        for number, name in [(now["number"], wrong), (True, who), (None, who), (99, who), (now["number"], None), (now["number"], ["p1"]), (now["number"], "p999")]:
            with self.assertRaises(ValueError):
                nicknames.guess(v, number, name)
        self.assertTrue(nicknames.guess(v, now["number"], who)["right"])
        self.assertEqual((nicknames.tally(v), nicknames.called(v, v.people[who]), nicknames.on_the_map(v)), ((0, False), now["nick"], {who: now["nick"]}))
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(nicknames.page(again), nicknames.page(v))
        for right in range(1, 5):
            now = nicknames.page(v)["now"]
            nicknames.guess(v, now["number"], next(one["who"] for one in v.nicknames["names"] if one["n"] == now["number"]))
            self.assertEqual(nicknames.tally(v)[0], right)
        self.assertIsNone(nicknames.page(v)["now"])

    def test_starting_one(self):
        v = self.village
        self.assertEqual(set(nicknames.PASSES) | set(nicknames.KEEPS), set(words.TRAITS))
        self.assertFalse(set(nicknames.PASSES) & set(nicknames.KEEPS))
        resident.move_in(v, MovingIn.FORM)
        v.nicknames = nicknames._empty()
        for tried in ("tell", "keep"):
            v.minute += (nicknames.WEEK + 1) * DAY
            v.nicknames["names"] = []
            who = next(p for p in v.living() if v.is_adult(p) and not p.you and sum(nicknames._passes(v, q, p) for q in nicknames._tellable(v, p)) > 2)
            nicknames.noted(v, who, nicknames.INCIDENTS["pond"], [])
            before = v.dumps()
            start = nicknames.page(v)["start"]
            self.assertEqual(v.dumps(), before)
            deed = next(d for d in start["deeds"] if d["who"] == who.id)
            self.assertEqual((deed["nick"], len(deed["about"]), start["wait"]), ("Puddleduck", 6, 0))
            will = [p["id"] for p in deed["about"] if nicknames._passes(v, v.people[p["id"]], who)]
            wont = [q.id for q in nicknames._tellable(v, who) if not nicknames._passes(v, q, who)]
            self.assertGreaterEqual(len(will), nicknames.CATCHES)
            told = will[:2] + wont[:1] if tried == "tell" else will[:1] + wont[:2]
            me = v.you["id"]
            for bad in [(who.id, "bun", told), ("p999", "pond", told), ([who.id], "pond", told), (who.id, None, told), (who.id, "pond", told[:2]), (who.id, "pond", [told[0]] * 3), (who.id, "pond", told[:2] + [who.id]), (who.id, "pond", told[:2] + [me]), (who.id, "pond", told[:2] + [["p1"]]), (who.id, "pond", "p1p")]:
                with self.assertRaises(ValueError):
                    nicknames.spread(v, *bad)
            got = nicknames.spread(v, who.id, "pond", told)
            self.assertEqual((got["right"], nicknames.called(v, who)), (True, "Puddleduck") if tried == "tell" else (False, ""))
            self.assertNotRegex(" ".join([got["said"], *got["lines"]]), r"[{}]")
            v = Village.from_dict(json.loads(v.dumps()))
            page = nicknames.page(v)
            self.assertEqual((page["start"]["started"], page["start"]["wait"], page["start"]["deeds"], page["first"]), (1, nicknames.WEEK, [], 0))
            if tried == "tell":
                self.assertIn("only the once", page["known"][0]["why"])
            with self.assertRaises(ValueError):
                nicknames.spread(v, who.id, "pond", told)

    def test_it_can_be_you(self):
        v = self.village
        resident.move_in(v, MovingIn.FORM)
        me, other = v.people[v.you["id"]], next(p for p in v.living() if v.is_adult(p) and not p.you)
        for _ in range(2):
            nicknames.noted(v, me, nicknames.INCIDENTS["ladder"], [other])
        self.assertEqual(nicknames.called(v, me), "Wobbles")
        self.assertIn(me.first, v.chronicle[-1]["text"])


class OneNameEach(unittest.TestCase):
    def test_no_two_pages_have_the_same_style(self):
        """The ferry once had a river, and so did the fishing, and one of them came out squashed. The few here are the same thing twice on purpose."""
        sheet = re.sub(r"/\*.*?\*/", lambda one: "\n" * one[0].count("\n"), (Path(__file__).parent.parent / "slumber/web/style.css").read_text(encoding="utf-8"), flags=re.S)
        places = collections.defaultdict(list)
        for rule in re.finditer(r"([^{}]+)\{", sheet):
            for name in rule[1].split(","):
                if re.fullmatch(r"(#content )?\.[\w-]+", name.strip()):
                    places[name.strip().split(".")[-1]].append(sheet[:rule.end()].count("\n") + 1)
        self.assertGreater(len(places), 200)
        self.assertEqual({name for name, lines in places.items() if max(lines) - min(lines) > 12}, {"answer", "broadsheet", "entry", "line", "page"})


class PicturesOnPages(unittest.TestCase):
    def test_every_picture_belongs_to_a_page(self):
        web = Path(nicknames.__file__).with_name("web")
        pictures = re.findall(r"^  scene\.(\w+) = ", web.joinpath("scenes.js").read_text(encoding="utf-8"), re.M)
        board = web.joinpath("board.js").read_text(encoding="utf-8")
        yearly = re.findall(r'^  \["(\w+)", "', board.split("const ANNUALS = [")[1].split("\n];")[0], re.M)
        cards = re.findall(r'^    \["(\w+)", "', board, re.M) + yearly
        self.assertEqual(set(yearly) - set(pictures), {"bestkept", "lambs", "bakeoff"})         # they've always got a picture of their own
        self.assertGreater(len(pictures), 60)
        self.assertEqual(len(set(pictures)), len(pictures))
        self.assertEqual(set(pictures) - set(cards), set())


class SecretRecipes(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def solve(self, sort):
        """Always bake something that could still be right, which is what a sensible person would do."""
        lardycake.start(self.v, sort)
        layers, things, _ = lardycake.SORTS[sort]
        could = list(itertools.permutations(list(lardycake.SHELF)[:things], layers))
        for turn in range(20):
            cake = list(could[len(could) // 2])
            lardycake.bake(self.v, turn, cake)
            now = lardycake.page(self.v)["now"]
            if now["over"]:
                return turn + 1
            could = [one for one in could if lardycake.marks(cake, one) == now["tries"][-1][1]]
            self.assertEqual(now["left"], len(could))
        self.fail("it can't be done")

    def test_marks(self):
        self.assertEqual(lardycake.marks(["a", "b", "c", "d"], ["a", "c", "b", "e"]), [1, 2])
        self.assertEqual(lardycake.marks(["a", "b"], ["a", "b"]), [2, 0])
        self.assertEqual(lardycake.marks(["a", "b"], ["c", "d"]), [0, 0])

    def test_there_are_three_different_people_and_one_is_the_baker(self):
        offers = lardycake.page(self.v)["offers"]
        self.assertEqual(len({one["who"] for one in offers}), 3)
        self.assertEqual(offers[2]["cake"], lardycake.LARDY)
        self.assertEqual(self.v.people[offers[2]["who"]].job, "baker")

    def test_looking_doesnt_change_anything_and_the_secret_stays_one(self):
        before = json.dumps(self.v.to_dict())
        self.assertNotIn("secret", json.dumps(lardycake.page(self.v)))
        self.assertEqual(json.dumps(self.v.to_dict()), before)
        lardycake.start(self.v, 1)
        self.assertNotIn("secret", json.dumps(lardycake.page(self.v)))

    def test_all_three_can_be_worked_out(self):
        for sort in (0, 1, 2):
            self.assertLessEqual(self.solve(sort), 9)
        page = lardycake.page(self.v)
        self.assertEqual(len(page["got"]), 3)
        self.assertEqual(page["got"][0]["cake"], lardycake.LARDY)
        self.assertNotIn(lardycake.LARDY, [one["cake"] for one in page["offers"]])
        self.assertTrue(any("lardy cake is out" in line["text"] for line in self.v.chronicle))
        lardycake.stop(self.v)
        self.assertEqual(len(lardycake.page(self.v)["got"]), 3)

    def test_the_lardy_cake_is_always_the_same_until_somebody_gets_it(self):
        lardycake.start(self.v, 2)
        first = self.v.lardycake["now"]["secret"]
        lardycake.stop(self.v)
        self.solve(0)
        lardycake.start(self.v, 2)
        self.assertEqual(self.v.lardycake["now"]["secret"], first)

    def test_what_isnt_allowed(self):
        for sort in (3, -1, True, "0", None):
            self.assertRaises(ValueError, lardycake.start, self.v, sort)
        self.assertRaises(ValueError, lardycake.bake, self.v, 0, ["raisins", "treacle", "walnuts", "lemon"])
        lardycake.start(self.v, 0)
        wrong = next(list(one) for one in itertools.permutations(list(lardycake.SHELF)[:6], 4) if list(one) != self.v.lardycake["now"]["secret"])
        for cake in (None, wrong[:3], wrong[:3] + [wrong[0]], wrong[:3] + ["jam"], wrong[:3] + [4], wrong[:3] + [[]], wrong + ["ginger"]):
            self.assertRaises(ValueError, lardycake.bake, self.v, 0, cake)
        self.assertRaises(ValueError, lardycake.bake, self.v, 1, wrong)
        self.assertRaises(ValueError, lardycake.bake, self.v, False, wrong)
        lardycake.bake(self.v, 0, wrong)
        self.assertRaises(ValueError, lardycake.bake, self.v, 0, wrong)
        self.assertRaises(ValueError, lardycake.bake, self.v, 1, wrong)

    def test_everybody_has_something_to_say(self):
        self.assertEqual({t for p in self.v.living() for t in p.traits} - set(lardycake.CAUGHT), set())

    def test_it_is_kept(self):
        lardycake.start(self.v, 0)
        cake = self.v.lardycake["now"]["secret"][::-1]
        lardycake.bake(self.v, 0, cake)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(lardycake.page(again), lardycake.page(self.v))
        old = json.loads(self.v.dumps())
        del old["lardycake"]
        self.assertEqual(lardycake.page(Village.from_dict(old))["got"], [])


class LostProperty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        village = Village(8, date(2027, 6, 5), warm_up=3)
        village.run(600)
        cls.saved = village.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def test_yesterday_is_in_order_and_nobody_is_in_two_places(self):
        days = lostproperty.yesterday(self.v)
        self.assertGreater(len(days), 20)
        for spans in days.values():
            for (place, since, until), after in zip(spans, spans[1:] + [None]):
                self.assertIn(place, self.v.map.places)
                self.assertLessEqual(since, until)
                self.assertLessEqual(until, after[1] if after else 1440)

    def test_yesterday_is_what_really_happened(self):
        v, seen = self.v, []
        v.run(1440 - v.minute % 1440)
        for _ in range(11):
            v.run(120)
            seen.append((v.minute % 1440, {p.id: p.place for p in v.living() if p.place and not p.dog}))
        v.run(1440 - v.minute % 1440 + 5)
        days = lostproperty.yesterday(v)
        checked = 0
        for t, places in seen:
            for who, place in places.items():
                for where, since, until in days.get(who, []):
                    if since < t < until:
                        self.assertEqual(place, where, (who, t))
                        checked += 1
        self.assertGreater(checked, 200)

    def test_every_label_is_true_of_one_person_and_nobody_else(self):
        v = self.v
        for _ in range(5):
            lostproperty.look(v)
            days = lostproperty.yesterday(v)
            box = v.lostproperty["box"]
            self.assertEqual(len(box), 3)
            self.assertEqual(len({one["who"] for one in box} | {one["thing"] for one in box}), 6)
            for one in box:
                self.assertGreater(len(one["label"]), 1)
                self.assertEqual([who for who, spans in days.items() if all(lostproperty.holds(fact, spans) for fact in one["label"])], [one["who"]])
                self.assertNotIn(v.people[one["who"]].home, [part for fact in one["label"] for part in fact])
            v.run(1440)

    def test_looking_doesnt_change_anything_or_say_whose_it_is(self):
        before = self.v.dumps()
        self.assertEqual(lostproperty.page(self.v)["box"], [])
        self.assertEqual(self.v.dumps(), before)
        lostproperty.look(self.v)
        self.assertTrue(all(one["who"] is None for one in lostproperty.page(self.v)["box"]))

    def test_giving_things_back(self):
        v = self.v
        lostproperty.look(v)
        day, box = v.minute // 1440, v.lostproperty["box"]
        wrong = next(who for who in lostproperty.yesterday(v) if who != box[0]["who"])
        right, said = lostproperty.give(v, day, 0, wrong)
        self.assertFalse(right)
        self.assertIn(v.people[wrong].first, said)
        self.assertRaises(ValueError, lostproperty.give, v, day, 0, wrong)
        for which in range(3):
            self.assertTrue(lostproperty.give(v, day, which, box[which]["who"])[0])
        self.assertEqual((v.lostproperty["back"], v.lostproperty["first"]), (3, 2))
        self.assertTrue(any("lost property box is empty" in line["text"] for line in v.chronicle))
        self.assertRaises(ValueError, lostproperty.give, v, day, 0, box[0]["who"])
        lostproperty.look(v)
        self.assertEqual(lostproperty.tally(v), (3, False))
        self.assertTrue(all(one["done"] for one in v.lostproperty["box"]))

    def test_what_isnt_allowed(self):
        v, day = self.v, self.v.minute // 1440
        self.assertRaises(ValueError, lostproperty.give, v, day, 0, "p1")
        lostproperty.look(v)
        for args in ((day - 1, 0, "p1"), (str(day), 0, "p1"), (day, 3, "p1"), (day, -1, "p1"), (day, True, "p1"), (day, 0, "p9999"), (day, 0, None), (day, 0, [])):
            self.assertRaises(ValueError, lostproperty.give, v, *args)
        v.run(1440)
        self.assertRaises(ValueError, lostproperty.give, v, day, 0, "p1")

    def test_a_brand_new_village_has_no_yesterday(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(20)
        self.assertEqual(lostproperty.page(v)["people"], [])
        self.assertRaises(ValueError, lostproperty.look, v)

    def test_it_is_kept(self):
        lostproperty.look(self.v)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(lostproperty.page(again), lostproperty.page(self.v))
        old = json.loads(self.v.dumps())
        del old["lostproperty"]
        self.assertEqual(lostproperty.page(Village.from_dict(old))["box"], [])

    def test_everything_has_a_picture(self):
        script = Path(lostproperty.__file__).with_name("web").joinpath("lostproperty.js").read_text(encoding="utf-8")
        for thing in lostproperty.THINGS:
            self.assertIn(f"    {thing}(c) {{", script)


class TheGoBetween(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    @staticmethod
    def keep(number, score):
        """Which words to keep, to get something that's worth that much."""
        words, kept = gobetween.MESSAGES[number][0].lower().split(), []
        at = 0
        for word in gobetween.MESSAGES[number][1][score][0].lower().split():
            at = words.index(word, at) + 1
            kept.append(at - 1)
        return kept

    def play(self, score=2):
        while not (now := self.v.gobetween["now"])["over"]:
            turn = len(now["passed"])
            self.assertTrue(gobetween.pass_on(self.v, turn, self.keep(now["messages"][turn], score)))
        return now

    def test_everything_can_be_made_by_leaving_words_out(self):
        for number, (text, out) in enumerate(gobetween.MESSAGES):
            self.assertIn(2, out, text)
            ways = [way.lower() for some in out.values() for way in some]
            self.assertEqual(len(ways), len(set(ways)), text)
            self.assertLessEqual(set(out), {2, 1, -2})
            self.assertEqual(text.count("{"), int("{cause}" in text.split()))
            self.assertFalse(re.search(r"[.,!?]", text), "it's put in afterwards")
            for way in ways:
                self.assertNotEqual(way, text.lower())
                words = iter(text.lower().split())
                self.assertTrue(all(word in words for word in way.split()), way)
            for score in out:
                self.assertEqual(gobetween.worth(number, self.keep(number, score)), score)
            self.assertEqual(gobetween.worth(number, list(range(len(text.split())))), -1)

    def test_two_people_who_arent_speaking_make_it_up(self):
        a, b = [p for p in self.v.living() if self.v.is_adult(p)][:2]
        key = "|".join(sorted((a.id, b.id)))
        self.v.bonds[key] = dict(kind="feud", since=self.v.minute, cause="a borrowed ladder")
        a.relations[b.id] = b.relations[a.id] = -90
        first = gobetween.page(self.v)["pairs"][0]
        self.assertTrue(first["feud"])
        gobetween.start(self.v, 0)
        self.assertTrue(self.play()["well"])
        self.assertNotIn(key, self.v.bonds)
        self.assertGreater(a.relations[b.id], 20)
        self.assertGreater(b.relations[a.id], 20)
        self.assertEqual(gobetween.tally(self.v), (1, False))
        self.assertTrue(any("after a borrowed ladder" in line["text"] for line in self.v.chronicle))

    def test_it_doesnt_always_work(self):
        gobetween.start(self.v, 0)
        for turn in range(gobetween.ROUNDS):
            words = gobetween.page(self.v)["now"]["words"]
            self.assertTrue(gobetween.pass_on(self.v, turn, list(range(len(words)))))
        self.assertFalse(self.v.gobetween["now"]["well"])
        gobetween.stop(self.v)
        self.assertTrue(gobetween.page(self.v)["pairs"][0]["sulking"])
        self.assertRaises(ValueError, gobetween.start, self.v, 0)
        self.v.run(1440)
        self.assertFalse(any(one["sulking"] for one in gobetween.page(self.v)["pairs"]))

    def test_leaving_in_the_middle(self):
        gobetween.start(self.v, 0)
        gobetween.stop(self.v)
        self.assertFalse(gobetween.page(self.v)["pairs"][0]["sulking"])
        gobetween.start(self.v, 0)
        gobetween.pass_on(self.v, 0, self.keep(self.v.gobetween["now"]["messages"][0], 2))
        gobetween.stop(self.v)
        self.assertTrue(gobetween.page(self.v)["pairs"][0]["sulking"])

    def test_nonsense_doesnt_count(self):
        gobetween.start(self.v, 0)
        self.assertFalse(gobetween.pass_on(self.v, 0, [0, len(gobetween.page(self.v)["now"]["words"]) - 1]))
        self.assertEqual(gobetween.page(self.v)["now"]["turn"], 0)

    def test_everybody_hears_all_of_them_before_any_come_round_again(self):
        heard = []
        for _ in range(len(gobetween.MESSAGES) // gobetween.ROUNDS):
            gobetween.start(self.v, 0)
            heard += self.v.gobetween["now"]["messages"]
            gobetween.stop(self.v)
        self.assertEqual(sorted(heard), list(range(len(gobetween.MESSAGES))))

    def test_what_isnt_allowed(self):
        self.assertRaises(ValueError, gobetween.pass_on, self.v, 0, [0])
        for which in (9, -1, True, "0", None):
            self.assertRaises(ValueError, gobetween.start, self.v, which)
        gobetween.start(self.v, 0)
        for turn, keep in ((1, [0]), (False, [0]), (0, []), (0, None), (0, [1, 0]), (0, [0, 0]), (0, [-1]), (0, [99]), (0, [True]), (0, ["0"])):
            self.assertRaises(ValueError, gobetween.pass_on, self.v, turn, keep)

    def test_looking_doesnt_change_anything(self):
        before = self.v.dumps()
        gobetween.page(self.v)
        self.assertEqual(self.v.dumps(), before)

    def test_it_is_kept(self):
        gobetween.start(self.v, 0)
        gobetween.pass_on(self.v, 0, self.keep(self.v.gobetween["now"]["messages"][0], 2))
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(gobetween.page(again), gobetween.page(self.v))
        old = json.loads(self.v.dumps())
        del old["gobetween"]
        self.assertIsNone(gobetween.page(Village.from_dict(old))["now"])


class TheSnowGlobe(unittest.TestCase):
    def village(self, minutes=14 * 60):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(minutes)
        return v

    def test_nonsense(self):
        v = self.village()
        for place, stand, fall in ((None, "wood", "snow"), ("moon", "wood", "snow"), (["pub"], "wood", "snow"), ("pub", "cheese", "snow"), ("pub", ["wood"], "snow"), ("pub", "wood", "frogs"), ("pub", "wood", None)):
            with self.assertRaises(ValueError):
                snowglobe.choose(v, place, stand, fall)
        for which in (None, True, "0", 0, -1):
            with self.assertRaises(ValueError):
                snowglobe.take_down(v, which)
        self.assertIsNone(v.snowglobe)

    def test_looking_changes_nothing(self):
        v = self.village()
        snowglobe.page(v), snowglobe.tally(v)
        self.assertIsNone(v.snowglobe)

    def test_they_notice(self):
        v = self.village()
        before = v.rng.getstate()
        for place in ("green", "pub", "wood"):
            for fall in snowglobe.FALLS:
                snowglobe.choose(v, place, "tin", fall)
                for _ in range(8):
                    said = snowglobe.shake(v)
                    self.assertNotIn("{", said)
                    self.assertIn(said[-1], ".”")
        self.assertEqual(v.rng.getstate(), before)
        self.assertEqual(snowglobe.tally(v), (True, True))
        self.assertEqual(len(snowglobe.page(v)["said"]), snowglobe.REMEMBERED)
        told = [said for _, said, _ in v.snowglobe["said"]]
        self.assertEqual(len(set(told)), len(told))
        # It's only news the first time on any one day.
        lines = len(v.chronicle)
        snowglobe.shake(v)
        self.assertEqual(len(v.chronicle), lines)
        self.assertEqual(len([e for e in v.chronicle if e["t"] == v.minute and e["kind"] == "weather"]), 1)

    def test_in_the_middle_of_the_night(self):
        v = self.village(3 * 60)
        for person in v.living():
            person.activity = "asleep"
        self.assertIn("nobody noticed", snowglobe.shake(v))

    def test_the_mantelpiece(self):
        v = self.village()
        places = list(v.map.places)
        for place in places[:snowglobe.MOST]:
            snowglobe.choose(v, place, "brass", "ducks")
            snowglobe.keep(v)
            with self.assertRaises(ValueError):
                snowglobe.keep(v)                                                # there's one just like it
        snowglobe.choose(v, places[snowglobe.MOST], "brass", "ducks")
        with self.assertRaises(ValueError):
            snowglobe.keep(v)
        snowglobe.take_down(v, 0)
        snowglobe.keep(v)
        self.assertEqual(len(snowglobe.page(v)["shelf"]), snowglobe.MOST)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(snowglobe.page(again), snowglobe.page(v))
        self.assertEqual(snowglobe.shake(again), snowglobe.shake(v))

    def test_everything_can_be_drawn(self):
        script = Path(snowglobe.__file__).with_name("web").joinpath("snowglobe.js").read_text(encoding="utf-8")
        for fall in snowglobe.FALLS:
            self.assertRegex(script, rf"\n  {fall}: \(c, q\)")
        for stand in snowglobe.STANDS:
            self.assertRegex(script, rf"\n    {stand}\(\) {{")


class WhatThereIsToDoHere(unittest.TestCase):
    ANYWHERE = {"blanket", "you", "onfoot", "spy", "fog", "foxgeese", "wordsearch", "railway", "desk", "papercraft", "library", "visits", "scrapbook", "album", "map", "league", "annual"}

    def test_everything_is_somewhere(self):
        web = Path(gobetween.__file__).with_name("web")
        around = web.joinpath("around.js").read_text(encoding="utf-8").split("const AROUND = {", 1)[1].split("};", 1)[0]
        places = {place: re.findall(r'"(\w+)"', keys) for place, keys in re.findall(r"^  (\w+): \[(.*)\],$", around, re.M)}
        cards = set(re.findall(r'^    \["(\w+)", "', web.joinpath("board.js").read_text(encoding="utf-8"), re.M))
        for place, keys in places.items():
            self.assertGreater(len(keys), 3, place)
            self.assertEqual(len(set(keys)), len(keys), place)
            self.assertEqual(set(keys) - cards, set(), place)
        # A new card has to go in one of the places, or on the list of things that you can do anywhere.
        self.assertEqual(cards - {key for keys in places.values() for key in keys}, self.ANYWHERE)
        kinds = {place["kind"] for place in Village(8, date(2027, 6, 5), warm_up=0).map.places.values()}
        self.assertEqual(kinds - set(places), set())


class CopiesOfTheVillage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.keeper = Keeper(self.home / "village.json", seed=5, day=date(2027, 6, 5))
        self.other = Village(8, date(2027, 6, 5), warm_up=0)
        self.other.run(800)
        self.copy = keepsafe.wrap(self.other)

    def test_there_and_back(self):
        before = self.other.dumps()
        self.assertEqual((self.copy["name"], self.copy["on"]), (self.other.names["village"], "5 June 2027"))
        village = self.keeper.try_out(self.copy["text"])
        self.assertEqual(village.dumps(), before)                                # trying it out didn't change it
        mine = self.keeper.village
        self.keeper.take_in(village)
        self.assertEqual(self.keeper.village.seed, 8)
        away = self.keeper.put_away()
        self.assertEqual([about["name"] for _, about in away], [mine.names["village"]])
        again = Keeper(self.home / "village.json")
        self.assertEqual(again.village.seed, 8)
        again.go_back(away[0][0].name)
        self.assertEqual(again.village.seed, 5)

    def test_an_ordinary_save_will_do(self):
        self.keeper.save()
        self.assertEqual(self.keeper.try_out((self.home / "village.json").read_text(encoding="utf-8")).seed, 5)

    def test_spoilt_ones(self):
        good, mine = json.loads(self.copy["text"]), self.keeper.village.dumps()

        def but(**changed):
            return json.dumps(dict(good, village=dict(good["village"], **changed)))
        people = good["village"]["people"]
        for text in ["", "{", "[]", "null", "7", '{"village": 4}', '{"village": {}}', self.copy["text"][:-900], None, 7, "[" * 100000, but(minute=-1), but(minute=10 ** 30), but(minute=1.5), but(minute=float("nan")), but(seed="x"), but(seed=None), but(start="yesterday"),
                     but(people=[]), but(people=7), but(people=[dict(people[0], x="left")] + people[1:]), but(people=[dict(people[0], first=["a"])] + people[1:]), but(people=[{k: v for k, v in people[0].items() if k != "first"}] + people[1:]), but(names={}), but(rng=[3, [1], None]), but(chronicle=7), but(version=99)]:
            with self.assertRaises(ValueError, msg=str(text)[:60]):
                self.keeper.try_out(text)
        self.assertEqual(self.keeper.village.dumps(), mine)
        self.assertEqual(self.keeper.put_away(), [])
        newer = json.dumps(dict(good, made="99.1"))
        with self.assertRaisesRegex(ValueError, "up to date"):
            self.keeper.try_out(newer)
        self.assertEqual(self.keeper.try_out(json.dumps(dict(good, made="1.2"))).seed, 8)

    def test_only_pictures_are_pictures(self):
        inside = json.loads(self.copy["text"])
        real = "data:image/jpeg;base64," + "A" * 200
        key, second = list(slumber.camera.SUBJECTS)[:2]
        snap = dict(on="5 June 2027", at="noon", who=None, n=1, home=False)
        inside["village"]["snaps"] = {key: dict(snap, picture=real), second: dict(snap, picture="http://example.com/a.jpg"), "nonsense": dict(snap, picture=real)}
        self.assertEqual(list(self.keeper.try_out(json.dumps(inside)).snaps), [key])


class Bingo(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def test_the_tickets(self):
        for n in range(300):
            card = bingo.ticket(random.Random(n))
            self.assertEqual([sum(1 for q in row if q) for row in card], [5, 5, 5])
            for c in range(9):
                column = [row[c] for row in card if row[c]]
                self.assertTrue(column)
                self.assertEqual(column, sorted(set(column)))
                self.assertTrue(all(q == 90 and c == 8 or q // 10 == c for q in column))
        self.assertEqual((len(bingo.CALLS), len(set(bingo.CALLS))), (90, 90))
        self.assertEqual((bingo.CALLS[21], bingo.CALLS[87], bingo.CALLS[89][:15]), ("Two little ducks", "Two fat marrows", "Top of the shop"))

    def game(self, shouting):
        v, wins = self.village, []
        bingo.start(v)
        for _ in range(100):
            now = bingo.page(v)["now"]
            if now["over"]:
                return now
            if shouting and now["n"]:
                won, said = bingo.shout(v)
                self.assertEqual(won, not bingo._wants(now["ticket"], set(now["called"]), now["stage"]))
                if won:
                    continue
            bingo.call(v, now["n"])
        self.fail("it never finished")

    def test_playing(self):
        v, yours = self.village, 0
        for n in range(24):
            now = self.game(True)
            self.assertEqual(len(now["wins"]), 3)
            yours += now["wins"].count(None)
            self.assertEqual(bingo.page(v)["won"], yours)
            self.assertEqual(now["called"], sorted(set(now["called"]), key=now["called"].index))
        self.assertGreater(yours, 3)
        self.assertLess(yours, 40)
        quiet = self.game(False)
        self.assertNotIn(None, quiet["wins"])                                    # if you don't shout, you don't win
        self.assertEqual(bingo.tally(v)[0], 25)
        self.assertEqual(bingo.tally(v)[1], bingo.page(v)["houses"] > 0)
        self.assertLessEqual(len([e for e in v.chronicle if "won the bingo" in e["text"]]), 1)

    def test_marking_and_nonsense(self):
        v = self.village
        for does in (lambda: bingo.call(v, 0), lambda: bingo.shout(v), lambda: bingo.mark(v, 1)):
            with self.assertRaises(ValueError):
                does()
        bingo.start(v)
        now = bingo.page(v)["now"]
        number, other = next(q for q in now["ticket"][0] if q), next(q for q in range(1, 91) if not any(q in row for row in now["ticket"]))
        bingo.mark(v, number)
        self.assertEqual(bingo.page(v)["now"]["marks"], [number])
        for bad in (other, 0, True, "4", None, 91):
            with self.assertRaises(ValueError):
                bingo.mark(v, bad)
        bingo.call(v, 0)
        with self.assertRaises(ValueError):
            bingo.call(v, 0)                                                     # pressing it twice
        before = v.dumps()
        self.assertEqual(bingo.page(v), bingo.page(Village.from_dict(json.loads(before))))
        self.assertEqual(v.dumps(), before)
        bingo.mark(v, number)
        self.assertEqual(bingo.page(v)["now"]["marks"], [])
        for p in v.living():
            if p.id in v.bingo["now"]["who"] or p.id == v.bingo["now"]["caller"]:
                p.alive = False
        while not bingo.page(v)["now"]["over"]:
            bingo.call(v, bingo.page(v)["now"]["n"])


class PaperAeroplanes(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(840 - self.village.minute % 1440)

    def ends(self, nose="plain", wings="plain", tail="plain", way=90, power=10):
        went = aeroplane.fly(self.village, nose, wings, tail, way, power, random.Random(1))
        self.assertEqual((went[0][2], went[-1][2]), (aeroplane.HIGH, 0))
        self.assertLess(len(went), 100)
        return went[-1][:2]

    def test_how_it_is_folded(self):
        with mock.patch.object(aeroplane, "wind", lambda village: dict(way=0, pace=0)):
            x, y = aeroplane.tower(self.village)
            far = lambda **how: math.hypot(*(a - b for a, b in zip(self.ends(**how), (x, y))))
            self.assertLess(far(nose="blunt"), far())
            self.assertLess(far(), far(nose="sharp"))
            self.assertLess(far(wings="narrow"), far())
            self.assertLess(far(), far(wings="wide"))
            self.assertLess(far(power=3), far(power=4))
            self.assertAlmostEqual(far(), (aeroplane.SLOWEST + aeroplane.HARDER * 10) * aeroplane.HIGH, delta=1.5)            # which is where the arrow points
            self.assertLess(self.ends(tail="left")[1], y - 5)                 # thrown to the east, so left is north
            self.assertGreater(self.ends(tail="right")[1], y + 5)
        still = self.ends()
        with mock.patch.object(aeroplane, "wind", lambda village: dict(way=180, pace=.5)):
            down = {wings: self.ends(wings=wings)[1] for wings in aeroplane.WINGS}
        self.assertGreater(down["plain"], still[1])
        self.assertTrue(down["narrow"] < down["plain"] < down["wide"])

    def test_everything_can_be_landed_on(self):
        got, dice = set(), random.Random(3)
        for seed in (8, 21):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            v.run(840 - v.minute % 1440)
            for _ in range(5000):
                went = aeroplane.fly(v, dice.choice(list(aeroplane.NOSE)), dice.choice(list(aeroplane.WINGS)), dice.choice(list(aeroplane.TAIL)), dice.randrange(360), dice.randint(1, 20), dice)
                kind, _ = aeroplane.landed(v, *went[-1][:2])
                self.assertIn(kind, aeroplane.SAYS)
                got.add(kind)
        self.assertEqual(set(aeroplane.GOALS) - got, set())
        self.assertEqual(set(aeroplane.SAYS) - set(aeroplane.GOALS), {"field", "grass"})

    def test_throwing_them(self):
        v = self.village
        before = v.dumps()
        self.assertEqual(aeroplane.page(v), aeroplane.page(v))
        self.assertEqual(v.dumps(), before)
        stars = 0
        for n in range(400):
            got = aeroplane.throw(v, "plain", "plain", ("left", "plain", "right")[n % 3], n * 37 % 360, n % 20 + 1, "Hello?" if n % 2 else "Hello")
            stars += got["star"]
            self.assertEqual(bool(got["reply"]), bool(got["who"]))
            self.assertNotIn("{", got["says"])
        page = aeroplane.page(Village.from_dict(json.loads(v.dumps())))
        self.assertEqual((page["thrown"], page["star"], stars, len(page["notes"])), (400, True, 1, aeroplane.KEPT))
        self.assertTrue(all(n["said"] in aeroplane.ANSWERS for n in page["notes"] if n["note"] == "Hello?"))
        self.assertEqual(aeroplane.tally(v), (400, True))
        self.assertEqual(len([e for e in v.chronicle if "paper aeroplanes" in e["text"]]), 2)

    def test_nonsense(self):
        good = ["plain", "plain", "plain", 90, 5, ""]
        for n, bad in [(0, "bent"), (0, None), (1, []), (2, 4), (3, 360), (3, -1), (3, "9"), (3, float("nan")), (3, True), (4, 0), (4, 21), (4, 5.5), (4, True), (5, "a" * 61), (5, "a\nb"), (5, None)]:
            with self.assertRaises(ValueError):
                aeroplane.throw(self.village, *good[:n], bad, *good[n + 1:])
        self.assertIsNone(self.village.planes)


class Consequences(unittest.TestCase):
    def setUp(self):
        self.village = Village(8, date(2027, 6, 5), warm_up=0)
        self.village.run(20)

    def play(self, players):
        v = self.village
        foldedpaper.start(v, players)
        for line in range(8):
            for seat in range(players):
                now = foldedpaper.page(v)["now"]
                self.assertEqual((now["line"], now["turn"], now["finished"], now["papers"]), (line, seat, False, []))       # nobody can peep
                foldedpaper.write(v, f"in line {line} by {seat}")
        return foldedpaper.page(v)["now"]

    def test_passing_them_on(self):
        for players in (1, 2, 3, 4):
            now = self.play(players)
            self.assertTrue(now["finished"])
            self.assertEqual([len(p) for p in now["papers"]], [8] * 4)
            for n, paper in enumerate(now["papers"]):
                self.assertEqual([seat for seat, _ in paper], [(n - line) % 4 for line in range(8)])                        # everybody has written on every one, in turn
                for line, (seat, text) in enumerate(paper):
                    if seat < players:
                        self.assertIn(f"line {line} by {seat}", text)
            self.assertEqual(len({p["id"] for p in now["people"][players:]}), 4 - players)
            self.assertEqual(len(now["laughed"]), 4)
            self.assertEqual(any(now["laughed"]), players < 4)
            with self.assertRaises(ValueError):
                foldedpaper.write(self.village, "one more")
        self.assertEqual(foldedpaper.tally(self.village), (4, True))
        self.assertEqual(len([e for e in self.village.chronicle if "game of Consequences" in e["text"]]), 1)

    def test_however_it_was_put(self):
        for line, text, comes_out in [(1, "met a dog.", "a dog"), (2, "The bus stop", "at the bus stop"), (2, "In a shed", "in a shed"), (2, "Skegness", "at Skegness"), (4, "“Hello”", "Hello."), (5, "What?", "What?"), (6, "was  a fire", "a fire"), (0, "A damp vicar", "a damp vicar"), (0, "Kenneth", "Kenneth")]:
            self.assertEqual(foldedpaper._fits(line, text), comes_out)
        for line, texts in enumerate(foldedpaper.ORDINARY):
            self.assertEqual(len(set(texts)), len(texts))
            for text in texts + [t for own in foldedpaper.THEIRS.values() for n, t in own if n == line]:
                self.assertEqual(foldedpaper._fits(line, text) if line not in (4,) or text[-1] in ".!?" else text, text)
                self.assertLessEqual(len(text), foldedpaper.LONGEST)

    def test_nonsense(self):
        v = self.village
        for bad in (0, 5, True, "1", None):
            with self.assertRaises(ValueError):
                foldedpaper.start(v, bad)
        for does in (lambda: foldedpaper.write(v, "a"), lambda: foldedpaper.pin(v, 0), lambda: foldedpaper.unpin(v, 1)):
            with self.assertRaises(ValueError):
                does()
        foldedpaper.start(v, 2)
        before = v.dumps()
        for bad in ("", "  ", "...", "“”", "a" * 91, "a" * 9000, "a\nb", 4, None, ["a"]):
            with self.assertRaises(ValueError):
                foldedpaper.write(v, bad)
        with self.assertRaises(ValueError):
            foldedpaper.pin(v, 0)
        self.assertEqual(foldedpaper.page(v), foldedpaper.page(v))
        self.assertEqual(v.dumps(), before)

    def test_on_the_wall(self):
        v = self.village
        for game in range(2):
            self.play(1)
            for which in range(4):
                foldedpaper.pin(v, which)
                with self.assertRaises(ValueError):
                    foldedpaper.pin(v, which)
        self.play(3)
        with self.assertRaises(ValueError):
            foldedpaper.pin(v, 0)
        v = Village.from_dict(json.loads(v.dumps()))
        page = foldedpaper.page(v)
        self.assertEqual((len(page["pinned"]), page["room"], len({p["n"] for p in page["pinned"]})), (8, 0, 8))
        foldedpaper.unpin(v, page["pinned"][3]["n"])
        foldedpaper.pin(v, 2)
        foldedpaper.unpin(v, foldedpaper.page(v)["pinned"][0]["n"])
        foldedpaper.pin(v, 2)                                                 # it can go back up again
        self.assertEqual(foldedpaper.page(v)["room"], 0)

    def test_somebody_who_has_gone(self):
        v = self.village
        foldedpaper.start(v, 1)
        for p in [q for q in v.living() if q.id in v.folded["now"]["seats"]]:
            p.alive = False
        for _ in range(8):
            foldedpaper.write(v, "at a loss")
        self.assertTrue(foldedpaper.page(v)["now"]["finished"])


class StartingAndStopping(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.here = self.home / 'My "quiet" games' / "100% $lumber"
        (self.home / ".config").mkdir()
        (self.home / "Schreibtisch").mkdir()
        (self.home / ".config" / "user-dirs.dirs").write_text('# a comment\nXDG_DESKTOP_DIR="$HOME/Schreibtisch"\n', encoding="utf-8")
        for patch in (mock.patch.dict(os.environ, dict(HOME=str(self.home), XDG_CONFIG_HOME="", XDG_DATA_HOME="")), mock.patch.object(shortcut.Path, "home", lambda: self.home), mock.patch.object(shortcut.sys, "platform", "linux")):
            patch.start()
            self.addCleanup(patch.stop)

    def places(self, save=None):
        return shortcut.page(self.here, save, True)["places"]

    def test_putting_it_there_and_taking_it_away(self):
        self.assertEqual(self.places(), dict(menu="no", desktop="no"))
        self.assertEqual([p.name for p in self.home.iterdir() if p.name.startswith(".l")], [])            # only looking doesn't make anything
        for where, folder in (("menu", self.home / ".local/share/applications"), ("desktop", self.home / "Schreibtisch")):
            self.assertEqual(shortcut.put(where, self.here), folder / shortcut.NAME)
            self.assertEqual(self.places()[where], "yes")
            text = (folder / shortcut.NAME).read_text(encoding="utf-8")
            self.assertIn("Terminal=false", text)
            if os.name != "nt":
                self.assertTrue(os.access(folder / shortcut.NAME, os.X_OK))
        self.assertEqual(self.places(self.home / "other.json"), dict(menu="old", desktop="old"))          # that one's for a different village
        shortcut.put("menu", self.here, self.home / "other.json")
        self.assertEqual(self.places(self.home / "other.json"), dict(menu="yes", desktop="old"))
        for where in shortcut.PLACES:
            shortcut.take_away(where)
            with self.assertRaises(ValueError):
                shortcut.take_away(where)
        self.assertEqual(self.places(), dict(menu="no", desktop="no"))

    def test_awkward_names(self):
        line = next(q for q in shortcut.written(self.here, self.home / "a b.json").splitlines() if q.startswith("Exec="))[5:]
        text = line.replace("\\\\", "\\").replace("%%", "%")                    # what a desktop does to it first, and then it takes off the quotation marks
        words = [re.sub(r"\\(.)", r"\1", word) for word in re.findall(r'"((?:[^"\\]|\\.)*)"', text)]
        self.assertEqual(words, [sys.executable, str(self.here / "village.py"), "--save", str((self.home / "a b.json").resolve())])
        self.assertNotIn("--save", shortcut.written(self.here, self.here / "saves" / "village.json"))

    def test_where_it_cannot_go(self):
        for where in ("bin", None, [], "../menu", 1):
            with self.assertRaises(ValueError):
                shortcut.put(where, self.here)
        (self.home / "Schreibtisch").rmdir()
        self.assertEqual(self.places(), dict(menu="no"))
        with self.assertRaises(ValueError):
            shortcut.put("desktop", self.here)
        (self.home / ".local").write_text("in the way", encoding="utf-8")
        with self.assertRaises(ValueError):
            shortcut.put("menu", self.here)
        with mock.patch.object(shortcut.sys, "platform", "win32"):
            page = shortcut.page(self.here, None, False)
            self.assertEqual((page["able"], page["can_stop"], page["places"]), (False, False, {}))
            with self.assertRaises(ValueError):
                shortcut.put("menu", self.here)

    def test_stopping(self):
        keeper = Keeper(self.home / "village.json", seed=5, day=date(2027, 6, 5))
        with self.assertRaises(ValueError):
            keeper.stop()
        done = []
        keeper.close = lambda: done.append(True)
        keeper.updater.doing = "get"
        with self.assertRaises(ValueError):
            keeper.stop()
        keeper.updater.doing = ""
        keeper.stop()
        self.assertEqual(done, [True])

    def test_really_stopping(self):
        """The whole program, stopped from the inside, and it's saved on the way out."""
        root, save = Path(__file__).resolve().parent.parent, self.home / "village.json"
        running = subprocess.Popen([sys.executable, "-u", str(root / "village.py"), "--no-browser", "--port", "18651", "--save", str(save), "--seed", "5"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        try:
            address = next(line.split()[-1] for line in running.stdout if "http" in line)
            request = urllib.request.Request(address + "api/program", json.dumps(dict(do="stop")).encode(), {"Content-Type": "application/json"})
            for _ in range(50):
                try:
                    with urllib.request.urlopen(request, timeout=10) as reply:
                        self.assertEqual(json.load(reply), dict(ok=True, said=""))
                    break
                except (urllib.error.URLError, ConnectionError):
                    time.sleep(.1)
            said = running.communicate(timeout=60)[0]
        finally:
            running.kill()
            running.wait()
        self.assertEqual(running.returncode, 0, said)
        self.assertIn("Saved.", said)
        self.assertTrue(save.exists())


class TheWordSearch(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def finish(self, v):
        for i, (_, *at) in enumerate(v.hidden["now"]["words"]):
            got = wordsearch.mark(v, at if i % 2 else at[2:] + at[:2])
            self.assertTrue(got["hit"], got)
        return got["text"]

    def test_every_square(self):
        for seed in range(4):
            v = self.village(seed)
            self.assertEqual(len(wordsearch.themes(v)), 9)
            for theme in wordsearch.themes(v):
                for size, (across, least, ways, most) in wordsearch.SIZES.items():
                    wordsearch.start(v, theme, size)
                    now = v.hidden["now"]
                    rows, used = now["rows"], set()
                    self.assertEqual([len(r) for r in rows], [across] * across)
                    self.assertGreaterEqual(len(now["words"]), least)
                    for name, x, y, a, b in now["words"]:
                        word = wordsearch.letters_of(name)
                        far = max(abs(a - x), abs(b - y))
                        cells = [(x + (a - x) // far * i, y + (b - y) // far * i) for i in range(far + 1)]
                        self.assertEqual("".join(rows[q][p] for p, q in cells), word)
                        self.assertEqual(wordsearch._count(rows, word), 1, (word, rows))
                        if size == "small":
                            self.assertTrue(a >= x and b >= y)
                        used.update(cells)
                    left = "".join(rows[y][x] for y in range(across) for x in range(across) if (x, y) not in used)
                    self.assertEqual(left, wordsearch.letters_of(now["text"]))
                    self.assertLessEqual(len(left), most)

    def test_five_of_them(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((wordsearch.page(v)["now"], wordsearch.tally(v), v.dumps()), (None, (0, False), before))
        for go in range(5):
            wordsearch.start(v, ["neighbours", "houses", "pets", "teas", "teas"][go], "proper" if go % 2 else "small")
            page = wordsearch.page(v)
            self.assertEqual((page["now"]["text"], page["setter"], page["now"]["owns"]), ("", None, False))
            self.assertFalse(any(w["at"] for w in page["now"]["words"]))
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertIn("starts in the ring", wordsearch.ask(v))
            self.assertEqual(wordsearch.ask(v), wordsearch.ask(v))
            self.assertIsNotNone(wordsearch.page(v)["now"]["ring"])
            self.assertIn("all of them", self.finish(v))
            self.assertIsNone(wordsearch.page(v)["now"]["ring"])
            for go_on in (lambda: wordsearch.ask(v), lambda: wordsearch.mark(v, [0, 0, 1, 1])):
                with self.assertRaises(ValueError):
                    go_on()
        page = wordsearch.page(v)
        self.assertEqual(wordsearch.tally(v), (5, True))
        self.assertEqual({t["key"]: t["done"] for t in page["themes"]}["teas"], 2)
        self.assertIn(v.people[page["setter"]["id"]].first, page["secrets"][0])
        self.assertEqual((len(set(page["secrets"])), page["now"]["owns"]), (5, True))
        self.assertIn("word search", v.chronicle[-1]["text"])

    def test_the_wrong_thing(self):
        v = self.village()
        for go in (lambda: wordsearch.ask(v), lambda: wordsearch.mark(v, [0, 0, 1, 1]), lambda: wordsearch.start(v, "wasps", "small"), lambda: wordsearch.start(v, "teas", "enormous"), lambda: wordsearch.start(v, None, []), lambda: wordsearch.start(v, [], "small")):
            with self.assertRaises(ValueError):
                go()
        self.assertIsNone(v.hidden)
        wordsearch.start(v, "birds", "small")
        before = v.dumps()
        for line in (None, [], [0, 0, 1], [0, 0, 1, 9], [0, 0, 1, -1], [0, 0, 1, True], ["0", 0, 1, 1], [0, 0, 1, 1.0]):
            with self.assertRaises(ValueError):
                wordsearch.mark(v, line)
        self.assertEqual(wordsearch.mark(v, [0, 0, 3, 1])["text"], "They only go in straight lines.")
        self.assertFalse(wordsearch.mark(v, [4, 4, 4, 4])["hit"])
        name, x, y, a, b = v.hidden["now"]["words"][0]
        short = [x, y, a - (a > x), b - (b > y)]
        self.assertEqual(wordsearch.mark(v, short)["text"], f"{wordsearch.letters_of(name)[:-1]} isn’t in the list.")
        self.assertEqual(v.dumps(), before)
        wordsearch.mark(v, [x, y, a, b])
        self.assertEqual(wordsearch.mark(v, [x, y, a, b])["text"], "You’ve had that one.")
        for p in v.people.values():
            p.alive = False
        self.assertNotIn("neighbours", [t["key"] for t in wordsearch.page(v)["themes"]])
        with self.assertRaises(ValueError):
            wordsearch.start(v, "birds", "small")


class TheFlickBook(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def pages(self, n, step=40):
        return [[[1, 0, 0, 1, [10 + i * step, 50, 60 + i * step, 90]], [2, 0, 3, 1, [0, 500, 900, 500]]] for i in range(n)]

    def test_keeping_them(self):
        v = self.village()
        before = v.dumps()
        page = flickbook.page(v)
        self.assertEqual((page["books"], page["room"], flickbook.tally(v), v.dumps()), ([], 6, (0, False), before))
        self.assertEqual([t["key"] for t in page["theirs"]], ["jump", "marrow", "sun"])
        self.assertEqual(len({page["helper"]["id"], *[t["id"] for t in page["theirs"]]}), 4)
        one, two = flickbook.start(v, ""), flickbook.start(v, "  A   dog ", self.pages(4))
        flickbook.keep(v, one, "Over the hill", 2, self.pages(5))
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual([(b["n"], b["name"], b["speed"], len(b["pages"])) for b in flickbook.page(v)["books"]], [(one, "Over the hill", 2, 5), (two, "A dog", 1, 4)])
        self.assertIn("“A dog”", flickbook.lose(v, two))
        for _ in range(5):
            self.assertNotIn(flickbook.start(v, "Another"), (one, two))
        with self.assertRaises(ValueError):
            flickbook.start(v, "One too many")
        self.assertEqual(flickbook.page(v)["room"], 0)

    def test_what_people_say(self):
        v = self.village()
        n = flickbook.start(v, "A box")

        def shown(pages):
            flickbook.keep(v, n, "A box", 1, pages)
            return flickbook.show(v, n)
        for pages in ([[]], self.pages(2), [[]] * 5):
            flickbook.keep(v, n, "A box", 1, pages)
            with self.assertRaises(ValueError):
                flickbook.show(v, n)
        self.assertEqual(flickbook.tally(v), (0, False))
        self.assertIn(shown(self.pages(12, 0))["text"], flickbook.STILL)
        self.assertIn("five pages, and they wanted twelve", shown(self.pages(5))["text"])
        jumps = self.pages(12)
        jumps[7:] = [[[1, 0, 0, 1, [700, 400, 750, 440]], jumps[0][1]]] * 5
        self.assertIn("between page 7 and page 8", shown(jumps)["text"])
        empty = [page + [[3, 0, 0, 1, [0, 0, 9, 9]]] for page in self.pages(12)]
        empty[5] = []
        self.assertIn("nothing on page 6", shown(empty)["text"])
        stars = flickbook.tally(v)[0]
        got = shown(self.pages(12))
        self.assertTrue(got["star"] and any(got["text"].startswith(s) for s in flickbook.SMOOTH), got)
        self.assertIn(got["id"], v.people)
        self.assertEqual(flickbook.tally(v), (stars + 1, True))
        self.assertEqual(sum("flick book" in line["text"] for line in v.chronicle), 1)

    def test_nonsense(self):
        v = self.village()
        n = flickbook.start(v, "Sums", self.pages(3))
        before, line = v.dumps(), [1, 0, 0, 1, [1, 2, 3, 4]]
        bad = [None, [], {}, [[]] * 25, [None], [[None]], [[line[:4]]], [[line, line]], [[line] * 61], [[[0] + line[1:]]], [[[1, 0, 7, 1, [1, 2, 3, 4]]]], [[[1, 0, 0, 3, [1, 2, 3, 4]]]], [[[1, 0, True, 1, [1, 2, 3, 4]]]],
               [[[1, 0, 0, 1, [1, 2, 3]]]], [[[1, 0, 0, 1, [1, 2]]]], [[[1, 0, 0, 1, [1, 2, 3, "4"]]]], [[[1, 0, 0, 1, [1, 2, 3, 4.5]]]], [[[1, 0, 0, 1, [1, 2, 3, 99999]]]], [[[1, 0, 0, 1, [1] * 402]]], [[[i, 0, 0, 1, [1] * 400] for i in range(1, 32)]]]
        for pages in bad:
            with self.assertRaises(ValueError):
                flickbook.keep(v, n, "Sums", 1, pages)
        for number, name, speed in ((99, "Sums", 1), (True, "Sums", 1), (None, "Sums", 1), (n, None, 1), (n, "<b>", 1), (n, "x" * 31, 1), (n, "Sums", 3), (n, "Sums", None), (n, "Sums", True)):
            with self.assertRaises(ValueError):
                flickbook.keep(v, number, name, speed, self.pages(3))
        for go in (lambda: flickbook.lose(v, "1"), lambda: flickbook.show(v, None), lambda: flickbook.start(v, 7)):
            with self.assertRaises(ValueError):
                go()
        self.assertEqual(v.dumps(), before)
        most = [[[i, 0, 6, 2, [2999, -1999] * 125] for i in range(1, 3)] for _ in range(24)]          # as full as it can be, it still has to get through the letterbox
        flickbook.keep(v, n, "x" * 30, 2, most)
        self.assertLess(len(json.dumps(dict(do="keep", book=n, name="x" * 30, speed=2, pages=most))), 120000)
        for p in v.people.values():
            p.alive = False
        self.assertEqual((flickbook.page(v)["helper"], flickbook.page(v)["theirs"]), (None, []))
        with self.assertRaises(ValueError):
            flickbook.show(v, n)


class TheModelVillage(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def test_what_is_wrong_with_them(self):
        seen = collections.Counter()
        for seed in range(12):
            v = self.village(seed)
            for _ in range(3):
                modelvillage.start(v)
                now = v.miniature["now"]
                wrong = now["wrong"]
                seen.update(w["kind"] for w in wrong)
                self.assertEqual((len(wrong), len({w["kind"] for w in wrong})), (8, 8))
                self.assertEqual([modelvillage.MISTAKES[w["kind"]]["easy"] for w in wrong], sorted(modelvillage.MISTAKES[w["kind"]]["easy"] for w in wrong))
                self.assertNotIn(now["maker"], [f["id"] for f in now["folk"]])
                which = [w["which"] for w in wrong if w["which"]]
                self.assertEqual(len(which), len(set(which)))
                for n, w in enumerate(wrong):
                    x, y = w["x"], modelvillage._mid(w)
                    self.assertTrue(modelvillage.LEFT < x < modelvillage.LEFT + modelvillage.WIDE and modelvillage.TOP < y < modelvillage.TOP + modelvillage.HIGH)
                    left, top, wide, high = modelvillage.next_one(v)
                    self.assertFalse(left < x < left + wide and top < y < top + high)
                    said = modelvillage.look(v, n + 1, x, y)           # and nothing that was wrong before is in the way of it
                    self.assertEqual(v.miniature["now"]["found"], n + 1, (seed, w, said))
                    self.assertNotIn("{", said)
        self.assertEqual(set(seen), set(modelvillage.MISTAKES))

    def test_the_shape_of_it(self):
        sides = set()
        for seed in range(12):
            v = self.village(seed)
            rows, (x, y, w, h) = v.map.rows(), modelvillage.next_one(v)
            self.assertAlmostEqual(w / h, modelvillage.WIDE / modelvillage.HIGH)
            sides.add(x)
            self.assertTrue(all(rows[b][a] in ".g" for b in range(int(y), int(y + h) + 1) for a in range(x, x + w)))
        self.assertEqual(len(sides), 2)            # the pond isn't always on the same side

    def test_all_the_way_down(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((modelvillage.page(v)["game"], modelvillage.tally(v), v.dumps()), (None, (0, False), before))
        modelvillage.start(v)
        self.assertIn("nothing wrong with the first", modelvillage.look(v, 0, 20, 20))
        wrong = v.miniature["now"]["wrong"]
        for n, w in enumerate(wrong):
            v = Village.from_dict(json.loads(v.dumps()))
            page = modelvillage.page(v)["game"]
            self.assertEqual((page["found"], [one["kind"] for one in page["wrong"]]), (n, [one["kind"] for one in wrong[:n + 1]]))      # it doesn't give the others away
            with self.assertRaises(ValueError):
                modelvillage.look(v, n + 2, 20, 20)
            with self.assertRaises(ValueError):
                modelvillage.start(v)
            if n:
                self.assertIn("copied very faithfully", modelvillage.look(v, n + 1, wrong[0]["x"], modelvillage._mid(wrong[0])))
                self.assertIn("You’ve found that one", modelvillage.look(v, n, wrong[n - 1]["x"], modelvillage._mid(wrong[n - 1])))
            self.assertIn("doesn’t like to say", modelvillage.ask(v))
            self.assertIsNone(modelvillage.page(v)["game"]["ring"])
            self.assertIn("points at it", modelvillage.ask(v))
            self.assertEqual(modelvillage.page(v)["game"]["ring"], [w["x"], modelvillage._mid(w)])
            said = modelvillage.look(v, n + 1, w["x"], modelvillage._mid(w))
        self.assertIn("all eight", said)
        self.assertEqual(modelvillage.tally(v), (1, True))
        self.assertIn("model village", v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            modelvillage.ask(v)
        modelvillage.start(v)
        self.assertEqual((v.miniature["go"], v.miniature["now"]["found"], modelvillage.tally(v)), (2, 0, (1, True)))

    def test_nonsense(self):
        v = self.village()
        for go in (lambda: modelvillage.ask(v), lambda: modelvillage.look(v, 0, 20, 20)):
            with self.assertRaises(ValueError):
                go()
        self.assertIsNone(v.miniature)
        modelvillage.start(v)
        before = v.dumps()
        for level, x, y in ((None, 20, 20), (True, 20, 20), (-1, 20, 20), (9, 20, 20), ("1", 20, 20), (1, "20", 20), (1, None, 20), (1, 20, True), (1, 0, 20), (1, 20, 99), (1, float("nan"), 20)):
            with self.assertRaises(ValueError):
                modelvillage.look(v, level, x, y)
        self.assertEqual(v.dumps(), before)
        for p in v.people.values():                 # and it can still be looked at when everybody in it has gone
            p.alive = False
        self.assertEqual(modelvillage.page(v)["game"]["found"], 0)
        v.miniature = None
        self.assertIsNone(modelvillage.page(v)["maker"])
        with self.assertRaises(ValueError):
            modelvillage.start(v)


class TheClockmendersBench(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def board(self, some):
        return {f"{k}.{layer}": teeth for (k, layer), teeth in some.items()}

    def test_how_cogs_work(self):
        F = fractions.Fraction
        pegs = [(0, 0), (20, 0), (40, 0), (40, 20)]
        self.assertEqual(clocks.turn(pegs, {(0, 0): 10, (1, 0): 30}, F(1)), {0: 1, 1: F(-1, 3)})
        self.assertEqual(clocks.turn(pegs, {(0, 0): 10, (1, 0): 30, (2, 0): 10}, F(1)), {0: 1, 1: F(-1, 3), 2: 1})        # the one in the middle doesn't count
        self.assertEqual(clocks.turn(pegs, {(0, 0): 10, (1, 0): 30, (1, 1): 10, (2, 1): 30}, F(1))[2], F(1, 9))
        self.assertEqual(clocks.turn(pegs, {(0, 0): 10, (1, 0): 30, (2, 1): 10}, F(1)), {0: 1, 1: F(-1, 3)})            # they're in different layers
        self.assertEqual(clocks.turn(pegs, {(0, 0): 10, (1, 0): 20}, F(1)), {0: 1})                                     # it doesn't reach
        self.assertIsNone(clocks.turn([(0, 0), (20, 0), (10, 17)], {(0, 0): 20, (1, 0): 20, (2, 0): 20}, F(1)))         # three in a ring can't go round
        self.assertEqual([clocks.room(pegs, {(0, 0): 10}, (1, 0), n) for n in (30, 32, 40)], ["", "cog", "peg"])
        self.assertEqual(clocks.room(pegs, {(0, 0): 10}, (1, 1), 32), "")
        self.assertEqual([clocks.every(F(1, n)) for n in (1, 15, 60, 480, 90)] + [clocks.every(-F(5, 2)), clocks.every(F(3, 80))],
                         ["once a minute", "once in 15 minutes", "once an hour", "once in eight hours", "once in 90 minutes", "once in 24 seconds", "once in about 27 minutes"])

    def test_there_is_one_way_to_mend_each_of_them(self):
        def ways(n):
            level, slots, found = clocks.LEVELS[n], clocks.spaces(n), []
            wanted = {k: speed for k, (speed, _) in level["want"].items()}

            def go(i, on, left):
                if i == len(slots):
                    speeds = clocks.turn(level["pegs"], on, level["drive"])
                    if speeds and all(speeds.get(k) == speed for k, speed in wanted.items()):
                        found.append(on)
                    return
                go(i + 1, on, left)
                for teeth in sorted(set(left)):
                    if not clocks.room(level["pegs"], on, slots[i], teeth):
                        fewer = list(left)
                        fewer.remove(teeth)
                        go(i + 1, {**on, slots[i]: teeth}, fewer)
            go(0, dict(level["on"]), level["box"])
            return found
        for n in range(7):                       # the rest take too long to do every time, but they've been done
            level, found = clocks.LEVELS[n], ways(n)
            whole = {**level["on"], **level["answer"]}
            self.assertIn(whole, found)
            self.assertTrue(all(whole.items() <= on.items() for on in found), n)         # anything else is only that, with something extra on it

    def test_all_ten(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((clocks.page(v)["game"], clocks.tally(v), v.dumps()), (None, (0, False), before))
        self.assertEqual([l["open"] for l in clocks.page(v)["levels"]], [True] * 3 + [False] * 7)
        with self.assertRaises(ValueError):
            clocks.choose(v, 3)
        for n, level in enumerate(clocks.LEVELS):
            clocks.choose(v, n)
            self.assertIn("move. Nothing’s turning", clocks.wind(v)["said"])
            clocks.put(v, self.board(level["answer"]))
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual((clocks.wind(v)["well"], clocks.tally(v)), (True, (n + 1, n == 9)))
            self.assertEqual(clocks.page(v)["game"]["mine"], self.board(level["answer"]))
            said = len(v.chronicle)
            clocks.wind(v)
            self.assertEqual(len(v.chronicle), said)
        self.assertNotIn("answer", json.dumps(clocks.page(v)))

    def test_what_is_wrong_with_it(self):
        v = self.village()
        clocks.choose(v, 1)
        clocks.put(v, {"1.0": 50})
        self.assertIn("doesn’t move", clocks.wind(v)["said"])
        with self.assertRaisesRegex(ValueError, "too big"):
            clocks.put(v, {"1.0": 50, "2.0": 48})
        clocks.choose(v, 2)
        clocks.put(v, {"1.0": 40})
        self.assertEqual(clocks.wind(v)["told"], ["Peg A goes round once in 30 minutes, anticlockwise.", "Peg B goes round once in 100 minutes, clockwise."])

    def test_looking_it_up(self):
        v = self.village()
        for n, level in enumerate(clocks.LEVELS):
            clocks.choose(v, n)
            for _ in level["answer"]:
                self.assertIn("teeth goes on peg", clocks.ask(v))
                clocks.put(v, clocks.page(v)["game"]["mine"])           # it's always something that you could have done
            self.assertIn("Wind it up", clocks.ask(v))
            self.assertTrue(clocks.wind(v)["well"])

    def test_nonsense(self):
        v = self.village()
        for call in (lambda: clocks.put(v, {}), lambda: clocks.wind(v), lambda: clocks.ask(v), lambda: clocks.choose(v, 10), lambda: clocks.choose(v, -1), lambda: clocks.choose(v, True), lambda: clocks.choose(v, "0")):
            with self.assertRaises(ValueError):
                call()
        self.assertIsNone(v.clocks)
        clocks.choose(v, 0)
        for board in (None, [], "48", {"0.0": 48}, {"1.1": 48}, {"1.0": True}, {"1.0": "48"}, {"1.0": 16}, {"1.0": None}):
            with self.assertRaises(ValueError):
                clocks.put(v, board)
        self.assertEqual(clocks.page(v)["game"]["mine"], {})


class TheOldSchoolPhotograph(unittest.TestCase):
    def village(self, seed=8):
        v = Village(seed, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def answer(self, photo):
        order = schoolphoto._people(photo)
        return {str(spot): order.index(spot) for spot in range(len(order))}

    def test_there_is_only_ever_one_answer(self):
        for seed in (8, 1, 99):
            v = self.village(seed)
            for many in range(8):
                dice = random.Random(f"{seed} {many}")
                n = dice.choice((6, 8, 10))
                facts = schoolphoto._enough(dice, n, many == 0, set(range(n - 2)))
                self.assertTrue(all(schoolphoto._holds(fact, {i: i for i in range(n)}, n) for fact in facts))
                self.assertEqual(schoolphoto.ways(facts, n), 1)
                for fact in facts:                 # and nothing is said that didn't need to be
                    self.assertGreater(schoolphoto.ways([f for f in facts if f is not fact], n), 1)
            schoolphoto.start(v)
            kids = v.schoolphoto["now"]["kids"]
            self.assertEqual(len({k["first"] for k in kids}), len({k["thing"] for k in kids}))
            for k in kids:
                self.assertTrue(schoolphoto.SMALL <= k["age"] <= schoolphoto.BIG)
                if k["id"]:
                    self.assertEqual(v.schoolphoto["now"]["year"] - int(v.people[k["id"]].born[:4]), k["age"])
            self.assertTrue(all(one["id"] in v.people for one in v.schoolphoto["now"]["said"]))

    def test_counting_agrees_with_trying_everything(self):
        dice = random.Random(4)
        everything = schoolphoto._everything(6)
        self.assertEqual({fact[0] for fact in everything}, {"row", "end", "has", "by", "behindthat", "beforethat", "behind", "left", "next", "rows", "apart", "between"})
        for _ in range(12):
            facts = dice.sample(everything, 4)
            slowly = sum(all(schoolphoto._holds(f, dict(enumerate(at)), 6) for f in facts) for at in itertools.permutations(range(6)))
            self.assertEqual(schoolphoto.ways(facts, 6, most=999), slowly)

    def test_putting_the_names_to_them(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((schoolphoto.page(v)["now"], schoolphoto.page(v)["done"], v.dumps()), (None, [], before))
        for many in range(5):
            schoolphoto.start(v)
            with self.assertRaises(ValueError):
                schoolphoto.start(v)
            v = Village.from_dict(json.loads(v.dumps()))
            photo = v.schoolphoto["now"]
            right = self.answer(photo)
            self.assertEqual(len(right), (6, 8, 8, 10, 10)[many])
            self.assertEqual([one["name"] for one in schoolphoto.page(v)["now"]["people"]], sorted(k["name"] for k in photo["kids"]))
            with self.assertRaisesRegex(ValueError, "with no name on"):
                schoolphoto.check(v, {k: w for k, w in right.items() if k != "0"})
            with self.assertRaisesRegex(ValueError, "Two of them have got the wrong name"):
                schoolphoto.check(v, dict(right, **{"0": right["1"], "1": right["0"]}))
            self.assertEqual(schoolphoto.tally(v), (many, many >= 4))
            schoolphoto.check(v, right)
            self.assertIn(f"from {photo['year']}", v.chronicle[-1]["text"])
            self.assertEqual([k["first"] for k in schoolphoto.page(v)["done"][0]["kids"]], [k["first"] for k in photo["kids"]])
            with self.assertRaises(ValueError):
                schoolphoto.check(v, right)
        self.assertEqual(schoolphoto.tally(v), (5, True))
        for k in v.schoolphoto["done"][0]["kids"]:
            if k["id"]:
                v.people[k["id"]].alive = False
        self.assertTrue(all(k["today"].endswith(".") for k in schoolphoto.page(v)["done"][0]["kids"]))

    def test_asking_until_it_is_done(self):
        v = self.village()
        schoolphoto.start(v)
        right = self.answer(v.schoolphoto["now"])
        schoolphoto.keep(v, {"0": right["1"]})
        for _ in range(12):
            try:
                self.assertIn("You took it round", schoolphoto.ask(v))
            except ValueError:
                break
        self.assertEqual(v.schoolphoto["now"]["names"], right)

    def test_nonsense(self):
        v = self.village()
        for go in (lambda: schoolphoto.ask(v), lambda: schoolphoto.keep(v, {}), lambda: schoolphoto.check(v, {})):
            with self.assertRaises(ValueError):
                go()
        self.assertIsNone(v.schoolphoto)
        schoolphoto.start(v)
        for names in (None, [], {"0": "1"}, {"0": True}, {"0": 6}, {"0": -1}, {"6": 0}, {0: 0}, {"0": 1, "1": 1}, {"00": 1}):
            with self.assertRaises(ValueError):
                schoolphoto.keep(v, names)
        for p in v.people.values():
            p.alive = False
        v.schoolphoto = None
        with self.assertRaises(ValueError):
            schoolphoto.start(v)


class NotesInCode(unittest.TestCase):
    def village(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def words(self, n):
        return re.findall("[A-Z]+", owls.NOTES[n][2])

    def test_every_one_can_be_worked_out(self):
        self.assertEqual({len(owls.NOTES), len(owls.NAMES), len(owls.ABOUT)}, {12})
        v = self.village()
        for n, (kind, _, plain, after, hints) in enumerate(owls.NOTES):
            code = owls.coded(v, n)
            self.assertNotEqual(code, plain)
            self.assertTrue(after.endswith("."))
            self.assertEqual(bool(hints), kind != "letters")
            if n == 0:
                self.assertEqual(code[::-1], plain)
            elif n == 6:
                self.assertEqual("".join(w[0] for w in code).upper(), owls._only(plain))
            elif n == 9:
                self.assertTrue(all(int(q.split(".")[0]) < 10 for q in code))
                self.assertEqual([self.words(int(q.split(".")[0]) - 1)[int(q.split(".")[1]) - 1] for q in code], self.words(9))
            elif kind == "wheel":
                self.assertEqual(owls.shift(code, -owls.SHIFTS[n]), plain)
            elif kind == "key":
                self.assertEqual(owls.with_word(code, owls.WORD, -1), plain)
                self.assertIn(owls.WORD, self.words(7))
            elif kind == "rails":
                real = owls._only(plain)
                self.assertEqual(sorted(code), sorted(real))
                self.assertEqual(code[:3], real[0] + real[6] + real[12])
            else:
                back = {w: k for k, w in owls._code(v, n).items()}
                self.assertEqual((len(back), "".join(back.get(c, c) for c in code)), (26, plain))

    def test_reading_all_of_them(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((owls.page(v)["now"]["n"], owls.page(v)["read"], v.dumps()), (0, [], before))
        for n, note in enumerate(owls.NOTES):
            self.assertNotIn(note[2], json.dumps(owls.page(v), ensure_ascii=False))
            with self.assertRaises(ValueError):
                owls.read(v, n, "OWL")
            self.assertEqual(owls.read(v, n, note[2].lower()), note[3])
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(owls.tally(v), (n + 1, n == 11))
        self.assertIsNone(owls.page(v)["now"])
        self.assertIn("except for an owl", v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            owls.read(v, 12, "OWL")

    def test_asking_until_it_is_done(self):
        for n in (3, 4, 7, 8, 11):
            v = self.village()
            v.owls = dict(owls._book(v), read=[0] * n)
            if n in (4, 7):
                signs = owls.page(v)["now"]["signs"]
                self.assertEqual({owls.LETTERS[i] for i in signs.values()}, set(owls._only(owls.NOTES[n][2])))
            owls.keep(v, n, {c: k for c, k in zip("ABCDE", "VWXYZ")})
            with self.assertRaisesRegex(ValueError, "of the letters are wrong|doesn’t make sense"):
                owls.read(v, n, owls.coded(v, n))
            for _ in range(30):
                try:
                    owls.ask(v, n)
                except ValueError:
                    break
            letters = owls.page(v)["now"]["letters"]
            self.assertEqual(len(set(letters.values())), len(letters))
            owls.read(v, n, "".join(letters.get(c, c) for c in owls.coded(v, n)))
        v = self.village()
        self.assertEqual([owls.ask(v, 0) for _ in range(3)], owls.NOTES[0][4] + owls.NOTES[0][4][-1:])

    def test_nonsense(self):
        v = self.village()
        for n, text in ((1, "OWL"), (True, "OWL"), ("0", "OWL"), (-1, "OWL"), (0, None), (0, ""), (0, "?!"), (0, "A" * 601), (0, ["A"])):
            with self.assertRaises(ValueError):
                owls.read(v, n, text)
        with self.assertRaises(ValueError):
            owls.keep(v, 0, {})
        self.assertIsNone(v.owls)
        v.owls = dict(owls._book(v), read=[0] * 3)
        for letters in (None, [], {"A": "BB"}, {"AB": "C"}, {"a": "B"}, {"A": "é"}, {"A": 1}, {"A": "B", "C": "B"}):
            with self.assertRaises(ValueError):
                owls.keep(v, 3, letters)


class TheBirdTable(unittest.TestCase):
    def village(self, seed=8, day=date(2027, 1, 9)):
        v = Village(seed, day, warm_up=0)
        v.run(20)
        return v

    def test_the_bird_book_adds_up(self):
        self.assertEqual(len(birdtable.BIRDS), 22)
        for key, (name, months, often, likes, muddled, marks, fact) in birdtable.BIRDS.items():
            self.assertTrue(set(months) <= set(range(1, 13)) and often > 0 and marks.endswith(".") and fact.endswith("."), key)
            self.assertEqual(len({key, *muddled} & set(birdtable.BIRDS)), 3, key)
            for like in likes:
                place, food = like.split()
                self.assertIn(food, birdtable.PLACES[place][1], key)
        self.assertNotIn("peanuts", birdtable.PLACES["tray"][1] + birdtable.PLACES["ground"][1])
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "birdtable.js").read_text(encoding="utf-8")
        block = art[art.index("const PLUMAGE = {"):]
        self.assertEqual(set(re.findall(r"^  (\w+): \{ k", block[:block.index("\n};")], re.M)), set(birdtable.BIRDS))

    def test_somebody_comes_for_everything_all_year_round(self):
        v = self.village()
        for month in range(1, 13):
            v.today = lambda: date(2027, month, 9)
            v.weather["temp"] = 12
            for place, (_, foods) in birdtable.PLACES.items():
                for food in foods:
                    self.assertTrue([q for q in birdtable.about(v, dict(birdtable.USUAL, **{place: food})) if q[0] == place], (month, place, food))

    def test_they_come_for_what_they_eat(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((birdtable.page(v)["sitting"], v.dumps()), ([], before))
        for food in (birdtable.USUAL, dict(feeder="niger", tray="cheese", ground="worms"), dict(feeder="fat", tray="fat", ground="cheese")):
            birdtable.fill(v, food)
            birds = [q for q in birdtable.page(v)["sitting"] if q["kind"] == "bird"]
            self.assertEqual(len(birds), birdtable.VISITORS)
            for q in birds:
                self.assertIn(f"{q['place']} {food[q['place']]}", birdtable.BIRDS[q["bird"]][3])
                self.assertIn(v.today().month, birdtable.BIRDS[q["bird"]][1])
                self.assertIn(q["bird"], q["choices"])
                self.assertEqual(len(q["choices"]), 3)
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(birdtable.page(v)["times"], 3)

    def test_the_fieldfare_waits_for_a_frost(self):
        v = self.village()
        there = lambda: "fieldfare" in {b for _, b, _ in birdtable.about(v, birdtable.USUAL)}
        v.weather["temp"] = 1
        self.assertTrue(there())
        v.weather["temp"] = 9
        self.assertFalse(there())

    def test_looking_them_up(self):
        v = self.village()
        birdtable.fill(v, birdtable.USUAL)
        n, one = next((n, q) for n, q in enumerate(v.birdtable["sitting"]) if q["kind"] == "bird")
        wrong = next(k for k in one["choices"] if k != one["bird"])
        self.assertFalse(birdtable.name(v, n, wrong)["right"])
        self.assertEqual(birdtable.tally(v), (0, False))
        with self.assertRaises(ValueError):
            birdtable.name(v, n, one["bird"])
        for _ in range(400):
            v.weather["temp"] = 0
            birdtable.fill(v, {p: random.Random(f"{p}{_}").choice(f) for p, (_n, f) in birdtable.PLACES.items()})
            for n, q in enumerate(v.birdtable["sitting"]):
                if q["kind"] == "bird" and q["bird"] not in v.birdtable["known"]:
                    self.assertTrue(birdtable.name(v, n, q["bird"])["right"])
            if birdtable.tally(v)[1]:
                break
        self.assertEqual(birdtable.tally(v), (22, True))
        self.assertLess(v.birdtable["times"], 60)
        self.assertIn("bigger book", v.chronicle[-1]["text"])
        self.assertTrue(all(b["key"] and b["came"] for b in birdtable.page(v)["book"]))

    def test_nonsense(self):
        v = self.village()
        for food in (None, "seeds", {}, dict(birdtable.USUAL, tray="peanuts"), dict(birdtable.USUAL, tray=["seeds"]), dict(birdtable.USUAL, roof="seeds")):
            with self.assertRaises(ValueError):
                birdtable.fill(v, food)
        with self.assertRaises(ValueError):
            birdtable.name(v, 0, "robin")
        self.assertIsNone(v.birdtable)
        birdtable.fill(v, birdtable.USUAL)
        for n, guess in ((-1, "robin"), (True, "robin"), ("0", "robin"), (99, "robin"), (0, "ostrich"), (0, None), (0, ["robin"])):
            with self.assertRaises(ValueError):
                birdtable.name(v, n, guess)


class ABenchOfYourOwn(unittest.TestCase):
    PLAIN = dict(spot="pond", shape="slats", paint="green", words="Shove up")

    def village(self, seed=8):
        v = Village(seed, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def fine(self, v):
        v.weather.update(temp=18, snow=0)
        v.sky = lambda *a: "clear"

    def test_there_is_room_for_all_of_them(self):
        for seed in range(1, 25):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            spots = benches._spots(v)
            self.assertEqual((set(spots), len(set(spots.values()))), (set(benches.SPOTS), 8))
            for key, (x, y) in spots.items():
                place, (across, down) = v.map.places[benches.SPOTS[key][0]], benches.SPOTS[key][1]
                self.assertIn(v.map.get(x, y), ".g")
                self.assertLess(math.hypot(place["x"] + across - x, place["y"] + down - y), 7, (seed, key))

    def test_putting_one_up(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((benches.page(v)["benches"], benches.on_the_map(v), benches.tally(v), v.dumps()), ([], [], (0, False), before))
        self.assertIn("by the pond", benches.put(v, dict(self.PLAIN, words="  Shove   up ")))
        self.assertEqual({k: benches.page(v)["benches"][0][k] for k in self.PLAIN}, self.PLAIN)
        self.assertIn("“Shove up”", v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            benches.put(v, self.PLAIN)
        benches.put(v, dict(self.PLAIN, paint="red"))
        self.assertEqual([b["paint"] for b in benches.on_the_map(v)], ["red"])
        for spot in ("top", "river"):
            benches.put(v, dict(self.PLAIN, spot=spot))
        with self.assertRaises(ValueError):
            benches.put(v, dict(self.PLAIN, spot="wood"))
        v = Village.from_dict(json.loads(v.dumps()))
        for spot in ("pond", "top", "river"):
            benches.take_away(v, spot)
        self.assertIsNone(v.benches)

    def test_people_go_and_sit_on_it(self):
        v = self.village()
        for spot in ("pond", "churchyard", "allotments"):
            benches.put(v, dict(self.PLAIN, spot=spot))
        seen = 0
        for _ in range(12 * 1440):
            v.tick()
            for b in v.benches:
                seen += len(b["on"])
                self.assertLessEqual(len(b["on"]), 2)
        self.assertGreater(seen, 100)
        self.assertGreater(benches.tally(v)[0], 12)
        v = Village.from_dict(json.loads(v.dumps()))
        for b in benches.page(v)["benches"]:
            self.assertLessEqual(len(b["log"]), benches.KEEPS)
            self.assertFalse(any("{" in q["text"] for q in b["log"]))

    def test_two_people_on_one(self):
        v = self.village()
        benches.put(v, self.PLAIN)
        a, b = [p for p in v.living() if v.is_adult(p)][:2]
        for liking, less in ((60, benches.FRIENDS), (0, benches.NODDING), (-40, benches.THAWED + benches.FROSTY)):
            a.relations[b.id] = b.relations[a.id] = liking
            v.benches[0]["on"] = []
            for p in (a, b):
                p.activity, p.place, p.going = "", "", ""
            for p in (a, b):
                p.activity, p.place, (p.x, p.y) = benches._doing("pond"), "pond", benches._spots(v)["pond"]
                benches.watch(v)
            self.assertEqual(v.benches[0]["on"], [a.id, b.id])
            self.assertIn(v.benches[0]["log"][0]["text"], [t.format(a=b.first, b=a.first) for t in less])
            self.assertGreater(a.relations[b.id], liking)
        many = v.benches[0]["sat"]
        self.assertEqual(benches.tempting(v, a), [])               # once a day is plenty
        benches.watch(v)                            # they're still there, and it's still the same sit-down
        self.assertEqual(v.benches[0]["sat"], many)
        third = next(p for p in v.living() if v.is_adult(p) and p not in (a, b))
        self.fine(v)
        v.minute = v.minute // 1440 * 1440 + 720
        self.assertEqual(benches.tempting(v, third), [])
        b.activity = "asleep"
        self.assertEqual(len(benches.tempting(v, third)), 1)

    def test_nobody_goes_in_the_rain(self):
        v = self.village()
        benches.put(v, self.PLAIN)
        v.minute = v.minute // 1440 * 1440 + 720
        who = next(p for p in v.living() if v.is_adult(p))
        self.fine(v)
        self.assertTrue(benches.tempting(v, who))
        v.sky = lambda *a: "rain"
        self.assertEqual(benches.tempting(v, who), [])

    def test_nonsense(self):
        v = self.village()
        for change in (dict(spot="moon"), dict(spot=None), dict(shape=["log"]), dict(paint=3), dict(words=""), dict(words="   "), dict(words=None), dict(words="x" * 61), dict(words="<b>"), dict(words=" " * 500)):
            with self.assertRaises(ValueError):
                benches.put(v, dict(self.PLAIN, **change))
        for design in (None, "pond", [], {}):
            with self.assertRaises(ValueError):
                benches.put(v, design)
        for spot in ("pond", None, ["pond"], 1):
            with self.assertRaises(ValueError):
                benches.take_away(v, spot)
        self.assertIsNone(v.benches)

    def test_everything_can_be_drawn(self):
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "benches.js").read_text(encoding="utf-8")
        for name, choices in (("BENCH_CUTS", benches.SHAPES), ("BENCH_VIEWS", benches.SPOTS)):
            block = art[art.index(f"const {name} = {{"):]
            self.assertEqual(set(re.findall(r"^  (\w+)\(c", block[:block.index("\n};")], re.M)), set(choices))
        for paint in benches.PAINTS:
            self.assertRegex(art, rf"\b{paint}: \[\"#")
        self.assertTrue(all(len(words) <= benches.LONGEST and set(words) <= set(string.ascii_letters + benches.SPELLING) for words in benches.IDEAS))


class TheMarbleRun(unittest.TestCase):
    EMPTY = "." * 49

    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def board(self, **parts):
        return "".join(parts.get(f"p{i // 7}{i % 7}", ".") for i in range(49))

    def test_where_they_go(self):
        both = [(3, "b"), (3, "s"), (3, "b")]
        self.assertEqual(marbles.roll(self.EMPTY, both), [[3] * 8] * 3)
        self.assertEqual([p[-1] for p in marbles.roll(self.board(p03="r", p14="r"), both)], [5, 5, 5])
        self.assertEqual([p[-1] for p in marbles.roll(self.board(p03="L"), both)], [2, 4, 2])
        self.assertEqual([p[-1] for p in marbles.roll(self.board(p23=">"), both)], [4, 3, 4])
        self.assertEqual([p[-1] for p in marbles.roll(self.board(p23="o"), both)], [3, 3, 3])
        self.assertEqual(marbles.roll(self.board(p13="#"), both)[0], [3, 3, None])
        self.assertEqual(marbles.roll(self.board(p00="l"), [(0, "b")]), [[0, None]])

    def test_every_one_can_be_done(self):
        self.assertEqual(len(marbles.LEVELS), len(marbles.NAMES))
        for n, (fixed, drops, answer) in enumerate(marbles.LEVELS):
            self.assertEqual((len(fixed), len(answer)), (49, 49))
            self.assertFalse(any(a != "." and b != "." for a, b in zip(fixed, answer)))
            self.assertEqual(sum(map(sum, marbles.wanted(n))), len(drops.split()))      # none of them on the floor
            # Leave any one of them out, and it doesn't work any more.
            for i, letter in enumerate(answer):
                if letter != ".":
                    less = answer[:i] + "." + answer[i + 1:]
                    self.assertNotEqual(marbles._count(marbles.roll(marbles._both(fixed, less), marbles._drops(drops)), marbles._drops(drops)), marbles.wanted(n), n)

    def test_all_fifteen(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((marbles.page(v)["game"], marbles.tally(v), v.dumps()), (None, (0, False), before))
        self.assertEqual([l["open"] for l in marbles.page(v)["levels"]], [True] * 3 + [False] * 12)
        with self.assertRaises(ValueError):
            marbles.choose(v, 3)
        for n in range(15):
            marbles.choose(v, n)
            self.assertFalse(marbles.let_go(v)["well"])
            marbles.put(v, marbles.LEVELS[n][2])
            got = marbles.let_go(v)
            self.assertEqual((got["well"], marbles.tally(v)), (True, (n + 1, n == 14)))
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertIn("gold star", got["said"])
        self.assertEqual(sum("marble run" in line["text"] for line in v.chronicle), 1)
        moods = [p.mood for p in v.living()]
        self.assertNotIn("gold star", marbles.let_go(v)["said"])
        self.assertEqual([p.mood for p in v.living()], moods)
        self.assertNotIn("answer", json.dumps(marbles.page(v)))

    def test_asking(self):
        v = self.village()
        for n in range(15):
            marbles.choose(v, n)
            fixed, _, answer = marbles.LEVELS[n]
            # Everything's in the wrong place to begin with.
            wrong, box = list(self.EMPTY), [c for c in answer if c != "."]
            for i in range(49):
                if box and fixed[i] == "." and answer[i] == ".":
                    wrong[i] = box.pop()
            marbles.put(v, "".join(wrong))
            for _ in range(len(answer.replace(".", ""))):
                marbles.ask(v)
                marbles.put(v, marbles.page(v)["game"]["mine"])         # it's always something that you could have done
            self.assertIn("Just let them go", marbles.ask(v))
            self.assertTrue(marbles.let_go(v)["well"])

    def test_your_own(self):
        v = self.village()
        marbles.choose(v, 15)
        mine = "oooooooRRRRRRR" + "." * 35
        marbles.put(v, mine)
        v = Village.from_dict(json.loads(v.dumps()))
        d = marbles.page(v)["game"]
        self.assertEqual((d["own"], d["mine"], d["wanted"], d["supply"], len(marbles.let_go(v)["paths"])), (True, mine, None, None, len(d["drops"])))
        self.assertEqual(marbles.tally(v), (0, False))
        with self.assertRaises(ValueError):
            marbles.ask(v)

    def test_nonsense(self):
        v = self.village()
        for call in (lambda: marbles.put(v, self.EMPTY), lambda: marbles.let_go(v), lambda: marbles.ask(v), lambda: marbles.choose(v, 16), lambda: marbles.choose(v, -1), lambda: marbles.choose(v, True), lambda: marbles.choose(v, "0")):
            with self.assertRaises(ValueError):
                call()
        self.assertIsNone(v.marbles)
        marbles.choose(v, 0)
        hook = marbles.LEVELS[0][0].index("#")
        for board in (None, "", "." * 48, ["."] * 49, "#" + "." * 48, "x" + "." * 48, "R" + "." * 48, "o" + "." * 48, "rrr" + "." * 46, "." * hook + "r" + "." * (48 - hook)):
            with self.assertRaises(ValueError):
                marbles.put(v, board)
        self.assertEqual(marbles.page(v)["game"]["mine"], self.EMPTY)


class TheLibraryVan(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def finish(self, v, key):
        library.read(v, key)
        return [library.turn(v, key, n) for n in range(4)][-1]

    def test_the_books(self):
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "library.js").read_text(encoding="utf-8")
        block = art[art.index("const JACKETS = {"):]
        self.assertEqual(re.findall(r"^  (\w+): \[", block[:block.index("\n};")], re.M), list(library.BOOKS))
        for key, b in library.BOOKS.items():
            self.assertEqual(len(b["pages"]), 4, key)
            for text in b["pages"]:
                self.assertTrue(55 <= len(text.split()) <= 125, key)
                self.assertNotIn("'", text)
                self.assertEqual(text.count("“") - text.count("”"), 1 if text.endswith("“") else 0, key)
            for at, trait, text, reply in b["notes"]:
                self.assertTrue(0 <= at < 4 and trait in words.TRAITS and text and (reply is None or reply[0] in words.TRAITS and reply[0] != trait), key)
            self.assertTrue(set(b["likes"]) <= set(words.TRAITS))
        self.assertEqual({t for b in library.BOOKS.values() for t in b["likes"]}, set(words.TRAITS))

    def test_reading_one(self):
        v = self.village()
        before = v.dumps()
        d = library.page(v)
        self.assertEqual((len(d["books"]), d["book"], d["lent"], library.tally(v), library.page(v, "soup")["book"], v.dumps()), (12, None, None, (0, False, 0, False), None, before))
        with self.assertRaises(ValueError):
            library.turn(v, "soup", 1)              # it's still on the shelf
        library.read(v, "soup")
        b = library.page(v, "soup")["book"]
        self.assertEqual((b["at"], b["read"], b["borrowers"], b["pages"][0][0]), (0, False, [], "LEEK AND POTATO"))
        names = {p.name for p in v.living()}
        self.assertTrue(all(n["name"] in names and (not n["reply"] or n["reply"]["name"] in names - {n["name"]}) for n in b["notes"]))
        library.turn(v, "soup", 2)
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual((library.page(v, "soup")["book"]["at"], library.tally(v)[0]), (2, 0))
        for p in v.living():                        # they may all go, but what they wrote is still there
            p.alive = False
        self.assertEqual(library.page(v, "soup")["book"]["notes"], b["notes"])

    def test_all_twelve(self):
        v = self.village()
        said = [self.finish(v, key) for key in library.BOOKS]
        self.assertEqual((set(said[:-1]), "gold star" in said[-1], library.tally(v)), ({""}, True, (12, True, 0, False)))
        self.assertEqual(self.finish(v, "soup"), "")
        self.assertEqual(library.tally(v)[0], 12)

    def test_lending_one(self):
        v = self.village()
        with self.assertRaises(ValueError):
            library.lend(v, "ghost", v.living()[0].id)
        self.finish(v, "ghost")
        likely = library.page(v, "ghost")["book"]["borrowers"]
        self.assertEqual(len(likely), 6)
        fond = next(v.people[p["id"]] for p in likely if set(v.people[p["id"]].traits) & set(library.BOOKS["ghost"]["likes"]))
        self.assertIn(fond.name, library.lend(v, "ghost", fond.id))
        self.assertEqual(library.page(v)["lent"]["who"], fond.id)
        with self.assertRaises(ValueError):
            library.lend(v, "ghost", likely[0]["id"])
        library.watch(v)
        self.assertEqual(library.page(v)["back"], [])
        v = Village.from_dict(json.loads(v.dumps()))
        mood = v.people[fond.id].mood
        v.minute += 3 * 1440
        library.watch(v)
        back = library.page(v)["back"]
        self.assertEqual((len(back), back[0]["how"], back[0]["text"], library.tally(v)[2], library.page(v)["lent"]), (1, 2, library.BOOKS["ghost"]["loved"], 1, None))
        self.assertEqual(v.people[fond.id].mood, mood + 9)
        self.assertIn("has been reading “The Ghost at Number Nine”", v.chronicle[-1]["text"])
        self.assertNotIn(fond.id, [p["id"] for p in library.page(v, "ghost")["book"]["borrowers"]])

    def test_it_can_be_lent_until_somebody_loves_it(self):
        v = self.village()
        for key in library.BOOKS:
            self.finish(v, key)
            for _ in range(40):
                if library.page(v)["books"][list(library.BOOKS).index(key)]["well"]:
                    break
                library.lend(v, key, library.page(v, key)["book"]["borrowers"][0]["id"])
                v.minute += 3 * 1440
                library.watch(v)
            self.assertIn(key, v.library["well"])
        self.assertEqual(library.tally(v), (12, True, 12, True))
        self.assertIn("Read twelve library books, and found somebody to love twelve of them", [p["text"] for p in scrapbook.page(v)["pages"]])

    def test_somebody_who_goes_away_with_it(self):
        v = self.village()
        self.finish(v, "duck")
        who = library.page(v, "duck")["book"]["borrowers"][0]["id"]
        library.lend(v, "duck", who)
        v.people[who].alive = False
        v.minute += 3 * 1440
        library.watch(v)
        self.assertEqual((library.page(v)["lent"], library.page(v)["back"][0]["how"], library.tally(v)[2]), (None, 1, 0))

    def test_nonsense(self):
        v = self.village()
        for key in ("", "Soup", None, 3, ["soup"], {"soup": 1}):
            with self.assertRaises(ValueError):
                library.read(v, key)
        self.assertIsNone(v.library)
        self.finish(v, "soup")
        for n in (-1, 4, True, None, "1", 1.0):
            with self.assertRaises(ValueError):
                library.turn(v, "soup", n)
        for who in (None, -5, "1", True, [1]):
            with self.assertRaises(ValueError):
                library.lend(v, "soup", who)


class TheLongLostCousin(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def fill(self, v, n, answer):
        ancestors.choose(v, n)
        for name, box in answer.items():
            ancestors.put(v, box, name)

    def test_there_is_only_one_answer(self):
        for seed in range(4):
            for n in range(12):
                t = ancestors.tree(seed, n)
                self.assertEqual(ancestors._fits(t["boxes"], t["so"], t["names"], t["papers"]), [t["answer"]])
                for paper in t["papers"]:           # and there's nothing in the box that you don't need
                    self.assertEqual(len(ancestors._fits(t["boxes"], t["so"], t["names"], [p for p in t["papers"] if p != paper])), 2)
                self.assertEqual(len(t["boxes"]), (7, 10, 13)[ancestors.SIZES[n][1]])
                self.assertEqual({name: t["boxes"][i]["man"] for name, i in t["answer"].items()}, t["names"])
                self.assertFalse(any("{" in text for _, text in t["words"]))

    def test_what_is_so(self):
        """A family small enough to check by hand: an old couple, a son and his wife, their two children, and an aunt."""
        boxes = [dict(man=m, row=r, x=x, parents=p, spouse=s) for m, r, x, p, s in ((True, 0, 1, None, 1), (False, 0, 2, None, 0), (True, 1, .5, [0, 1], 3), (False, 1, 1.5, None, 2), (False, 1, 2.5, [0, 1], None), (True, 2, .5, [2, 3], None), (False, 2, 1.5, [2, 3], None))]
        so = ancestors._relations(boxes)
        self.assertEqual((so["older"], so["nibling"], so["inlaw"], so["joined"], so["cousin"], so["only"]), ({(2, 4), (5, 6)}, {(5, 4), (6, 4)}, {(3, 4)}, {(3,)}, set(), set()))
        self.assertEqual((so["single"], so["eldest"], so["youngest"], so["kids2"]), ({(4,), (5,), (6,)}, {(2,), (5,)}, {(4,), (6,)}, {(0,), (1,), (2,), (3,)}))
        self.assertEqual(so["grandchild"], {(5, 0), (5, 1), (6, 0), (6, 1)})
        self.assertEqual(so["child"], {(2, 0), (2, 1), (4, 0), (4, 1), (5, 2), (5, 3), (6, 2), (6, 3)})

    def test_answering_all_twelve(self):
        v = self.village()
        before = v.dumps()
        self.assertEqual((ancestors.page(v)["game"], ancestors.tally(v), v.dumps()), (None, (0, False), before))
        for n in range(12):
            self.fill(v, n, ancestors.tree(v.seed, n)["answer"])
            got = ancestors.finish(v)
            self.assertEqual((got["well"], ancestors.tally(v)), (True, (n + 1, n == 11)))
            self.assertIn("third cousin", got["said"])
            self.assertTrue(ancestors.page(v)["game"]["done"])
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(sum("has a third cousin in" in line["text"] for line in v.chronicle), 12)
        self.assertTrue(all(letter["kin"]["id"] in v.people for letter in ancestors.page(v)["letters"]))
        moods = [p.mood for p in v.living()]
        ancestors.choose(v, 3)
        self.assertIn("still all agrees", ancestors.finish(v)["said"])
        self.assertEqual([p.mood for p in v.living()], moods)
        ancestors.choose(v, 3, True)
        self.assertEqual(set(ancestors.page(v)["game"]["put"]), {""})

    def test_getting_it_wrong(self):
        v = self.village()
        for n in (0, 5, 10):
            t = ancestors.tree(v.seed, n)
            self.fill(v, n, t["answer"])
            a, b = [name for name, man in t["names"].items() if man][:2]
            ancestors.put(v, t["answer"][b], a)     # they change places
            self.assertEqual(sorted(ancestors.page(v)["game"]["put"]), t["tray"])
            got = ancestors.finish(v)
            self.assertEqual(got["well"], False)
            self.assertIn(t["words"][got["paper"]][1], got["said"])
            self.assertTrue({a, b} & set(t["papers"][got["paper"]][1:]))
            self.assertEqual(ancestors.tally(v)[0], 0)

    def test_the_verger(self):
        v = self.village()
        for n in (1, 11):
            ancestors.choose(v, n)
            with self.assertRaises(ValueError):
                ancestors.finish(v)
            for _ in range(14):
                said = ancestors.ask(v)
            self.assertIn("all right as it is", said)
            self.assertTrue(ancestors.finish(v)["well"])

    def test_nonsense(self):
        v = self.village()
        for call in (lambda: ancestors.put(v, 0, "Ada"), lambda: ancestors.finish(v), lambda: ancestors.ask(v), lambda: ancestors.cross(v, 0), lambda: ancestors.choose(v, 12), lambda: ancestors.choose(v, True), lambda: ancestors.choose(v, None)):
            with self.assertRaises(ValueError):
                call()
        self.assertIsNone(v.ancestors)
        ancestors.choose(v, 0)
        t = ancestors.tree(v.seed, 0)
        box, name = next((i, name) for name, man in t["names"].items() for i, b in enumerate(t["boxes"]) if b["man"] != man)
        for a, b in ((box, name), (7, ""), (-1, ""), ("0", ""), (True, ""), (0, None), (0, ["Ada"]), (0, "Nobody")):
            with self.assertRaises(ValueError):
                ancestors.put(v, a, b)
        for n in (-1, 99, "0", None, False):
            with self.assertRaises(ValueError):
                ancestors.cross(v, n)
        ancestors.cross(v, 1)
        self.assertEqual(v.ancestors["crossed"], [1])
        ancestors.cross(v, 1)
        self.assertEqual(v.ancestors["crossed"], [])


class SundayDinner(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def cook(self, v, n, way):
        roast.choose(v, n)
        for dish, start in way.items():
            roast.put(v, dish, start)
        return roast.serve(v)

    def test_every_dinner_can_be_cooked(self):
        for n, dinner in enumerate(roast.DINNERS):
            ways = roast.answers(n)
            self.assertTrue(1 <= len(ways) <= 3, dinner["name"])
            for way in ways:
                self.assertEqual((set(way), roast.wrong(dinner, way)), (set(dinner["dishes"]), []))

    def test_the_checker_and_the_answers_agree(self):
        """Move any one thing by ten minutes, and it's either another of the answers or it's wrong."""
        for n, dinner in enumerate(roast.DINNERS):
            for way in roast.answers(n):
                for dish in way:
                    for by in (-1, 1):
                        moved = dict(way, **{dish: way[dish] + by})
                        if 0 <= moved[dish] < roast.TENS:
                            self.assertEqual(not roast.wrong(dinner, moved), moved in roast.answers(n), (dinner["name"], dish, by))

    def test_what_goes_wrong(self):
        beef, right = roast.DINNERS[1], roast.answers(1)[0]
        sorts = lambda dinner, starts: {line[0] for line in roast.wrong(dinner, starts)}
        self.assertEqual(sorts(beef, dict.fromkeys(beef["dishes"], 0)), {"cold", "shelves", "rings", "hands", "shut", "after"})
        self.assertIn("late", sorts(beef, dict(right, beef=11)))
        self.assertIn("early", sorts(beef, dict(right, beef=6)))
        self.assertIn("slow", sorts(roast.DINNERS[4], dict(roast.answers(4)[0], rice=6)))
        self.assertEqual([roast.at(n) for n in (0, 5, 6, 11, 12, 17)], ["11.00", "11.50", "12.00", "12.50", "1.00", "1.50"])
        for sort in ("cold", "shelves", "rings", "hands", "shut", "after", "late", "early", "slow"):
            for line in roast.GRUMBLES[sort]:
                self.assertNotIn("{", line.format(it="the beef", It="The beef"))

    def test_cooking_all_eight(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        before = v.dumps()
        self.assertEqual((roast.page(v)["game"], roast.tally(v), v.dumps()), (None, (0, False), before))
        for n in range(len(roast.DINNERS)):
            got = self.cook(v, n, roast.answers(n)[-1])
            self.assertEqual((got["well"], len(got["said"]), roast.tally(v)), (True, 2, (n + 1, n == 7)))
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(sum("cooked a Sunday dinner for" in line["text"] for line in v.chronicle), 2)
        moods = [p.mood for p in v.living()]
        self.assertTrue(self.cook(v, 0, roast.answers(0)[0])["well"])
        self.assertEqual([p.mood for p in v.living()], moods)
        self.assertTrue(all(d["done"] for d in roast.page(v)["dinners"]))

    def test_serving_it_wrong(self):
        v = self.village()
        for n in range(len(roast.DINNERS)):
            got = self.cook(v, n, {})
            self.assertEqual((got["well"], roast.tally(v)[0]), (False, 0))
            self.assertTrue(1 <= len(got["said"]) <= 3)
        roast.put(v, "beef", 2)
        self.assertIn("half planned", unfinished._roast(v))

    def test_asking_always_gets_there(self):
        v = self.village()
        for n, dinner in enumerate(roast.DINNERS):
            roast.choose(v, n)
            for _ in range(len(dinner["dishes"]) + 1):
                said = roast.ask(v)
                if "hurry up" in said:
                    break
                dish = next(k for k in dinner["dishes"] if roast.DISHES[k]["name"] + " ought" in said)
                roast.put(v, dish, next(t for t in range(roast.TENS) if f"at {roast.at(t)}." in said))
            self.assertTrue(roast.serve(v)["well"], dinner["name"])

    def test_nonsense(self):
        v = self.village()
        for call in (lambda: roast.put(v, "beef", 1), lambda: roast.serve(v), lambda: roast.ask(v), lambda: roast.choose(v, 8), lambda: roast.choose(v, True), lambda: roast.choose(v, "0")):
            with self.assertRaises(ValueError):
                call()
        self.assertIsNone(v.roast)
        roast.choose(v, 1)
        for dish, start in (("lamb", 1), (None, 1), (["beef"], 1), ("beef", 12), ("beef", -1), ("beef", "1"), ("beef", True), ("beef", 1.0), ("beef", None)):
            with self.assertRaises(ValueError):
                roast.put(v, dish, start)

    def test_everything_has_a_picture(self):
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "roast.js").read_text(encoding="utf-8")
        for dish in roast.DISHES:
            self.assertIn(f'{dish}: ["', art)
            self.assertTrue(any(dish in d["dishes"] for d in roast.DINNERS), dish)


class TheTravelPoster(unittest.TestCase):
    PLAIN = dict(view="pond", light="summer", sky="clouds", front="ducks", style="lines", words="Come for the ducks", foot="Teas")

    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def test_putting_one_up(self):
        v = self.village()
        before = v.dumps()
        d = poster.page(v)
        self.assertEqual((d["up"], d["said"], d["came"], poster.tally(v), v.dumps()), (None, [], "", (0, False), before))
        self.assertIn("It’s up", poster.put_up(v, dict(self.PLAIN, words="  Come   for the ducks ", price="free")))
        d = poster.page(v)
        self.assertEqual((d["up"], len(d["said"]), d["since"], poster.tally(v)), (self.PLAIN, 3, "5 June 2027", (1, True)))
        self.assertEqual(sum("travel poster" in line["text"] for line in v.chronicle), 1)
        with self.assertRaises(ValueError):
            poster.put_up(v, self.PLAIN)
        self.assertEqual(poster.page(Village.from_dict(json.loads(v.dumps()))), d)
        self.assertEqual((poster.on_the_map(v), poster.on_the_map(self.V)), (dict(self.PLAIN, came=d["came"]), None))

    def test_people_come_because_of_it(self):
        v, said = self.village(), []
        poster.put_up(v, self.PLAIN)
        for _ in range(70):
            if poster.page(v)["came"] not in said:
                said.append(poster.page(v)["came"])
            v.minute += 1440
        self.assertIn("Nobody has come", said[0])
        self.assertEqual(said[1:], [text for _, text in poster.CAME])

    def test_the_old_ones_are_kept(self):
        v = self.village()
        for n in range(11):
            poster.put_up(v, dict(self.PLAIN, words=f"Number {n}"))
        self.assertEqual([one["words"] for one in poster.page(v)["old"]], [f"Number {n}" for n in range(9, 1, -1)])
        self.assertEqual(sum("travel poster" in line["text"] for line in v.chronicle), 1)

    def test_everything_can_be_drawn(self):
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "poster.js").read_text(encoding="utf-8")
        for name, choices, how in (("VIEWS", poster.VIEWS, r"^  (\w+)\(c"), ("FRONTS", poster.FRONTS, r"^  (\w+)\("), ("ALOFTS", poster.SKIES, r"^  (\w+)\("), ("LIGHTS", poster.LIGHTS, r"^  (\w+): \{ sky")):
            block = art[art.index(f"const {name} = {{"):]
            self.assertEqual(set(re.findall(how, block[:block.index("\n};")], re.M)), set(choices), name)
        for style in poster.STYLES:
            self.assertIn(f'"{style}"', art)
        for words in poster.WORDS:
            self.assertEqual(poster._tidy(dict(self.PLAIN, words=words))["words"], words)
        for view in poster.VIEWS:
            for front in poster.FRONTS:
                self.assertIn(poster._remarks(self.V, dict(self.PLAIN, view=view, front=front), 1)[0][2], (poster.VIEWS[view][1], poster.FRONTS[front][1]))

    @classmethod
    def setUpClass(cls):
        cls.V = Village(5, date(2027, 6, 5), warm_up=0)

    def test_nonsense(self):
        v = self.village()
        for wrong in (None, [], "poster", {}, dict(view="moon"), dict(light=["summer"]), dict(sky=None), dict(front="constructor"), dict(style=1), dict(foot="Beer"), dict(words=None), dict(words="x" * 35), dict(words="<b>"), dict(words="x" * 999)):
            with self.assertRaises(ValueError):
                poster.put_up(v, dict(self.PLAIN, **wrong) if type(wrong) is dict and wrong else wrong)
        self.assertIsNone(v.poster)


class TheBarnDance(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def test_the_figures_only_move_people_about(self):
        for key, (_, what, to) in barndance.FIGURES.items():
            self.assertEqual(sorted(to), list(range(8)), key)
            self.assertNotEqual(to, barndance.HOME)
            self.assertTrue(what.endswith("."))
        self.assertEqual([spot for spot, to in enumerate(barndance.FIGURES["star"][2]) if spot != to], [1, 3, 5, 7])

    def test_how_far_from_home(self):
        far = barndance.how_far()
        self.assertEqual((len(far), max(far.values()), far[barndance.HOME]), (384, 7, 0))
        for spots, calls in far.items():                                          # there's always one that helps, and none that helps by two
            self.assertTrue(calls == 0 or min(far[barndance.after(spots, f)] for f in barndance.FIGURES) == calls - 1)

    def test_every_first_page(self):
        self.assertEqual(len({name for name, _, _ in barndance.DANCES}), 10)
        for number, (name, first, least) in enumerate(barndance.DANCES):
            self.assertEqual(barndance.how_far()[barndance._first_page(number)], least, name)
            self.assertLessEqual(set(first), set(barndance.FIGURES))
        self.assertEqual(len({barndance._first_page(number) for number in range(10)}), 10)

    def test_the_fiddler_gets_everybody_home(self):
        v = self.village()
        for number, (_, first, least) in enumerate(barndance.DANCES):
            barndance.choose(v, number)
            got = dict(done=False)
            while not got["done"]:
                hint = barndance.ask(v)
                self.assertNotRegex(hint["said"], "[{}]|None")
                got = barndance.call(v, hint["figure"])
            self.assertEqual(v.barndance["best"][str(number)], least)
            game = barndance.page(v)["game"]
            self.assertEqual((game["done"], game["first"]), (True, list(first)))
            with self.assertRaises(ValueError):
                barndance.call(v, "circle")
        self.assertEqual(barndance.tally(v), (10, True))
        self.assertIn("gold star", got["said"])
        self.assertTrue(any("all ten of the dances" in line["text"] for line in v.chronicle))

    def test_leaving_it_and_coming_back(self):
        v = self.village()
        before = v.dumps()
        self.assertIsNone(barndance.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        barndance.choose(v, 9)
        barndance.call(v, "circle")
        self.assertTrue(any(page == "barndance" for page, _ in unfinished.everything(v)))
        self.assertEqual(barndance.page(v)["game"]["first"], [])
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(barndance.page(again), barndance.page(v))
        barndance.undo(v)
        self.assertEqual(barndance.current(v)[1], barndance._first_page(9))

    def test_who_dances_with_whom(self):
        v = self.village()
        people = barndance._able(v)
        for n in range(8):
            barndance.stand(v, n, people[n].id)
        self.assertEqual([p.id for p in barndance.dancers(v, 0)], [p.id for p in people[:8]])
        barndance.stand(v, 0, people[7].id)                                        # they change over
        self.assertEqual([barndance.dancers(v, 0)[n].id for n in (0, 7)], [people[7].id, people[0].id])
        barndance.stand(v, 0, people[9].id)
        self.assertEqual(len({p.id for p in barndance.dancers(v, 0)}), 8)
        people[9].alive = False                                                   # somebody else takes their place
        self.assertEqual(len({p.id for p in barndance.dancers(v, 0) if p.alive}), 8)
        self.assertEqual(barndance.dancers(v, 0)[1].id, people[1].id)
        for place, who in ((8, people[1].id), (-1, people[1].id), (True, people[1].id), ("0", people[1].id), (0, "p999999"), (0, None), (0, 3), (0, people[9].id)):
            with self.assertRaises(ValueError):
                barndance.stand(v, place, who)
        barndance.anybody(v)
        self.assertEqual(v.barndance["who"], [])

    def test_dancing_ends_a_feud_in_the_end(self):
        v = self.village()
        a, b = next((p, q) for p in barndance._able(v) for q in barndance._able(v) if p is not q and not v.related(p, q) and p.partner != q.id)
        key = "|".join(sorted((a.id, b.id)))
        a.relations[b.id] = b.relations[a.id] = -55
        v.bonds[key] = dict(kind="feud", since=v.minute, cause="a ladder")
        barndance.stand(v, 0, a.id)
        barndance.stand(v, 1, b.id)
        self.assertIn("because of a ladder", barndance.page(v)["pairs"][0]["how"])
        self.assertIn([key.split("|")[0], key.split("|")[1]], [f[:2] for f in barndance.page(v)["feuds"]])
        evenings = 0
        while key in v.bonds and evenings < 9:
            for _ in range(2):                                                    # the second one doesn't count
                barndance.choose(v, 0)
                self.assertTrue(barndance.call(v, barndance.ask(v)["figure"])["done"])
            evenings += 1
            self.assertEqual(a.relations[b.id], -55 + 24 * evenings)
            self.assertEqual(len(v.barndance["after"]["lines"]), 4)
            v.minute += barndance.REST * 1440
        self.assertEqual(evenings, 2)
        self.assertTrue(any(line["kind"] == "friendship" and a.name in line["text"] and b.name in line["text"] for line in v.chronicle))

    def test_dancing_makes_friends_but_not_if_it_is_called_badly(self):
        for well, kind in ((True, "friends"), (False, "")):
            v = self.village()
            a, b = next((p, q) for p in barndance._able(v) for q in barndance._able(v) if p is not q and not v.related(p, q) and p.partner != q.id and not barndance._bond(v, p, q))
            a.relations[b.id] = b.relations[a.id] = 52
            barndance.stand(v, 0, a.id)
            barndance.stand(v, 1, b.id)
            barndance.choose(v, 0)
            if not well:
                barndance.call(v, "corner")
                barndance.call(v, "corner")
            barndance.call(v, barndance.ask(v)["figure"])
            self.assertEqual((barndance._bond(v, a, b) or dict(kind=""))["kind"], kind)
            self.assertEqual(barndance.page(Village.from_dict(json.loads(v.dumps()))), barndance.page(v))

    def test_a_book_from_before_there_was_a_choice(self):
        v = self.village()
        v.barndance = dict(at=0, calls=[], best={}, told=-99)
        self.assertIsNone(barndance.page(v)["after"])
        self.assertTrue(barndance.call(v, barndance.ask(v)["figure"])["done"])

    def test_every_line_can_be_filled_in(self):
        for lines in (barndance.MADE_UP, barndance.THAWING, barndance.FRIENDS, barndance.WARMER, barndance.ALREADY, barndance.SWEET, barndance.FAMILY, barndance.BROOM):
            for line in lines:
                self.assertNotRegex(line.format(a="A", b="B", dance="C"), "[{}]")

    def test_one_of_your_own(self):
        v = self.village()
        barndance.choose(v, barndance.OWN)
        self.assertEqual(barndance.current(v)[1], barndance.HOME)
        said = [barndance.call(v, figure)["said"] for figure in ("cross", "sides", "swing", "swing", "sides", "cross")]
        self.assertEqual(said[:5], [""] * 5)
        self.assertIn("proper dance", said[5])
        for _ in range(barndance.LONGEST - 6):
            barndance.call(v, "circle")
        with self.assertRaises(ValueError):
            barndance.call(v, "circle")
        self.assertEqual(barndance.tally(v), (0, False))

    def test_not_enough_people(self):
        v = self.village()
        who = barndance.dancers(v, 3)
        self.assertEqual(len({p.id for p in who}), 8)
        for p in who[2:]:
            p.alive = False
        v.living = lambda: who[:2]
        self.assertEqual(barndance.dancers(v, 3)[2:], [None] * 6)
        barndance.choose(v, 3)
        self.assertTrue(barndance.ask(v)["said"])
        self.assertEqual(barndance.page(v)["game"]["who"][2:], [None] * 6)

    def test_nonsense(self):
        v = self.village()
        for number in (-1, 11, True, "1", None):
            with self.assertRaises(ValueError):
                barndance.choose(v, number)
        for nothing_yet in (lambda: barndance.ask(v), lambda: barndance.call(v, "circle"), lambda: barndance.undo(v)):
            with self.assertRaises(ValueError):
                nothing_yet()
        barndance.choose(v, 0)
        for figure in ("", "waltz", 1, None, ["circle"], {}):
            with self.assertRaises(ValueError):
                barndance.call(v, figure)


class TheLocks(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def test_every_one_can_be_done_and_the_water_is_right(self):
        for number, (name, start, least) in enumerate(locks.FLIGHTS):
            water, path = locks.best(locks.begin(start), locks._going(number))
            self.assertEqual(water, least, name)
            self.assertLess(len(path), 40)
            for place in (2, 4):                                                  # nobody starts on the mud, or in a crowd
                afloat = [at for at, _ in start[2]].count(place)
                self.assertLessEqual(afloat, locks.ROOM)
                self.assertTrue(not afloat or int(start[1][place // 2 - 1]))
        self.assertEqual(len({name for name, _, _ in locks.FLIGHTS}), 10)

    def test_water_goes_downhill(self):
        state, going = ((0, 0, 0), (2, 2), (0,)), (6,)
        state, cost = locks.step(state, going, "f1")
        self.assertEqual((state[0], state[1], cost), ((1, 0, 0), (1, 2), 0))
        state, cost = locks.step(state, going, "f3")
        self.assertEqual((state[0], state[1], cost), ((1, 0, 1), (1, 2), 1))
        state, cost = locks.step(state, going, "e3")
        self.assertEqual((state[1], cost), ((1, 3), 0))
        for _ in range(2):                                                        # over the weir
            state = locks.step(locks.step(state, going, "f3")[0], going, "e3")[0]
        self.assertEqual(state[1], (1, 3))

    def test_what_will_not_work(self):
        for state, way, why in ((((0, 0, 0), (2, 2), (0,)), "e1", "empty already"), (((1, 0, 0), (2, 2), (0,)), "u0", "until lock 1 is empty"), (((0, 0, 0), (0, 2), (0,)), "f1", "no water above"),
                                (((0, 0, 0), (1, 2), (2,)), "f1", "last of the water"), (((1, 0, 0), (0, 2), (1,)), "u0", "no water there to float in"), (((0, 0, 0), (2, 2), (0,)), "d0", "any more canal"),
                                (((0, 0, 0), (2, 2), (0, 1)), "u0", "a boat in lock 1"), (((1, 0, 0), (2, 2), (1, 2, 2)), "u0", "won’t take a third"), (((0, 0, 0), (2, 2), (9,)), "u0", "isn’t here"), (((0, 0, 0), (2, 2), (0,)), "u3", "isn’t here")):
            with self.assertRaises(ValueError) as caught:
                locks.step(state, (6,) * len(state[2]), way)
            self.assertIn(why, str(caught.exception))

    def test_the_advice_gets_everybody_through(self):
        v = self.village()
        for number, (_, _, least) in enumerate(locks.FLIGHTS):
            locks.choose(v, number)
            got = dict(done=False)
            while not got["done"]:
                hint = locks.ask(v)
                self.assertNotRegex(hint["said"], "[{}]")
                self.assertNotIn("altogether", hint["said"])
                self.assertEqual(locks.page(v)["game"]["ways"][hint["way"]], "")
                got = locks.move(v, hint["way"])
            self.assertIn("with less", got["said"])
            self.assertEqual(v.canal["best"][str(number)], least)
        self.assertEqual(locks.tally(v), (10, True))
        self.assertIn("gold star", got["said"])
        self.assertTrue(any("all ten flights" in line["text"] for line in v.chronicle))

    def test_wasting_some_and_taking_it_back(self):
        v = self.village()
        before = v.dumps()
        self.assertIsNone(locks.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        locks.choose(v, 0)
        for way in ("f3", "e3"):
            locks.move(v, way)
        self.assertIn("could have been one", locks.ask(v)["said"])
        self.assertTrue(any(page == "locks" for page, _ in unfinished.everything(v)))
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(locks.page(again), locks.page(v))
        locks.undo(v)
        locks.undo(v)
        self.assertEqual(locks.current(v)[2], 0)
        with self.assertRaises(ValueError):
            locks.undo(v)

    def test_nonsense(self):
        v = self.village()
        for number in (-1, 10, True, "1", None):
            with self.assertRaises(ValueError):
                locks.choose(v, number)
        for nothing_yet in (lambda: locks.ask(v), lambda: locks.move(v, "f1")):
            with self.assertRaises(ValueError):
                nothing_yet()
        locks.choose(v, 0)
        for way in ("", "x1", "f4", "u1", 1, None, ["f1"], {}):
            with self.assertRaises(ValueError):
                locks.move(v, way)


class TheSampler(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def test_every_picture_can_be_worked_out(self):
        self.assertEqual(len({name for name, _ in sampler.PICTURES}), 16)
        for number, (name, art) in enumerate(sampler.PICTURES):
            rows = sampler.rows_of(number)
            self.assertTrue(all(len(row) == len(rows) for row in rows), name)
            self.assertLessEqual(set(art) - {"/", "."}, set(sampler.THREADS))
            done = sampler.finish(number)
            self.assertNotIn(0, done, name)                                       # without ever guessing, so there's only one answer
            self.assertEqual([int(v == 1) for v in done], sampler.answer(number), name)

    def test_every_way_of_doing_a_line(self):
        for size in (5, 6):
            for line in itertools.product((1, 2), repeat=size):
                clue = sampler.lots(line)
                self.assertEqual(sorted(sampler.ways(clue, [0] * size)), sorted(list(other) for other in itertools.product((1, 2), repeat=size) if sampler.lots(other) == clue))

    def test_the_advice_finishes_every_one_of_them(self):
        v, reasons = self.village(), set()
        for number in range(16):
            sampler.choose(v, number)
            right, got = sampler.answer(number), dict(done=False)
            while not got["done"]:
                hint, (_, now) = sampler.ask(v), sampler.current(v)
                self.assertTrue(hint["cells"])
                self.assertNotRegex(hint["said"], "[{}]")
                for place, what in hint["cells"]:
                    self.assertEqual((now[place], what == 1), (0, bool(right[place])))
                    now[place] = what
                reasons.add(next(why for why in ("nought", "all of its stitches", "which is all of it", "only one way to do it", "only one way left", "every time", "can get as far") if why in hint["said"]))
                got = sampler.sew(v, number, now)
            self.assertEqual(sampler.page(v)["pieces"][number]["name"], sampler.PICTURES[number][0])
        self.assertEqual(len(reasons), 7 if "nought" in reasons else 6)
        self.assertEqual(sampler.tally(v), (16, True))
        self.assertIn("gold star", got["said"])
        self.assertTrue(any("all sixteen" in line["text"] for line in v.chronicle))

    def test_leaving_one_and_coming_back(self):
        v = self.village()
        before = v.dumps()
        self.assertIsNone(sampler.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        sampler.choose(v, 2)
        now = [0] * 100
        now[3] = 1
        self.assertFalse(sampler.sew(v, 2, now)["done"])
        self.assertTrue(any(page == "sampler" for page, _ in unfinished.everything(v)))
        self.assertNotIn(sampler.PICTURES[2][1], json.dumps(sampler.page(v)))
        sampler.choose(v, 0)
        sampler.choose(v, 2)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(sampler.page(again), sampler.page(v))
        self.assertEqual(sampler.page(again)["game"]["now"], now)

    def test_a_wrong_stitch(self):
        v = self.village()
        sampler.choose(v, 0)
        for place, what, said in ((0, 1, "come out"), (1, 2, "stitch to go in")):
            now = [0] * 25
            now[place] = what
            sampler.sew(v, 0, now)
            hint = sampler.ask(v)
            self.assertIn(said, hint["said"])
            self.assertEqual(hint["cells"], [[place, 0]])

    def test_nonsense(self):
        v = self.village()
        for number in (-1, 16, True, "1", None, 1.0):
            with self.assertRaises(ValueError):
                sampler.choose(v, number)
        with self.assertRaises(ValueError):
            sampler.ask(v)
        sampler.choose(v, 1)
        for number, now in ((0, [0] * 25), (True, [0] * 25), (1, [0] * 24), (1, [3] + [0] * 24), (1, [True] + [0] * 24), (1, "0" * 25), (1, None)):
            with self.assertRaises(ValueError):
                sampler.sew(v, number, now)
        sampler.sew(v, 1, sampler.answer(1))
        with self.assertRaises(ValueError):
            sampler.choose(v, 1)


class TheProblemPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(6, date(2027, 6, 5), warm_up=3)
        cls.v.run((9 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def letter(self, v, kind, traits):
        """Put one on the desk from somebody who really has got that trouble, if anybody has."""
        for p in v.living():
            if problems._able(v, p):
                for trouble in problems._troubles(v, p, random.Random(1)):
                    if trouble[0] == kind:
                        p.traits = list(traits)
                        v.problems["letters"] = [dict(n=900, kind=kind, who=p.id, other=trouble[1], thing=trouble[2], also=trouble[3], line=0, tells=["", ""], age=p.age(v.today()), since=v.minute // DAY, way=-1, due=-1)]
                        return p, v.people.get(trouble[1])
        return None, None

    def quarrel(self, v):
        a, b = [p for p in v.living() if v.is_adult(p) and problems._able(v, p) and not p.partner][:2]
        for one, two in ((a, b), (b, a)):
            one.relations[two.id] = -60
        v.bonds["|".join(sorted((a.id, b.id)))] = dict(kind="feud", since=v.minute, cause="a borrowed ladder")

    def test_the_letters(self):
        v = self.copy()
        before = v.dumps()
        d = problems.page(v)
        self.assertEqual(v.dumps(), before)
        self.assertGreaterEqual(len(d["letters"]), 2)
        for l in d["letters"]:
            person = v.people[next(x["who"] for x in v.problems["letters"] if x["n"] == l["n"])]
            self.assertNotIn(person.name, json.dumps(l, ensure_ascii=False))                 # nobody signs them
            self.assertNotRegex(l["text"] + l["pen"] + " ".join(l["say"]), "[{}]")
            self.assertTrue(all(any(t in l["text"] for t in problems.TELLS[trait]) for trait in person.traits))

    def test_something_suits_everybody(self):
        self.assertEqual(set(problems.SUITS), set(words.TRAITS))
        self.assertEqual(set(problems.TELLS), set(words.TRAITS))
        self.assertEqual(set(problems.WHY), set(words.TRAITS))
        p, best = self.v.living()[0], collections.Counter()
        was = p.traits
        try:
            for pair in itertools.combinations(words.TRAITS, 2):
                p.traits = list(pair)
                got = problems.suits(p)
                self.assertIn(2, got)
                best.update(way for way, how in enumerate(got) if how == 2)
        finally:
            p.traits = was
        self.assertGreater(min(best[way] for way in range(3)), 12)                          # and none of them is always right

    def test_what_comes_of_it(self):
        tried = set()
        for kind in problems.TROUBLES:
            for way in range(3):
                for how, traits in ((2, [("daring", "chatty"), ("kind", "dreamy"), ("proud", "nightowl")][way]), (0, [("shy", "dreamy"), ("grumpy", "honest"), ("chatty", "tidy")][way])):
                    v = self.copy()
                    if kind == "feud":
                        self.quarrel(v)
                    person, other = self.letter(v, kind, traits)
                    if not person:
                        continue
                    tried.add(kind)
                    hobby, hat, lines = person.hobby, person.hat, len(v.chronicle)
                    problems.answer(v, 900, way)
                    with self.assertRaises(ValueError):
                        problems.answer(v, 900, way)
                    problems._carried_out(v, v.problems, v.problems["letters"][0])
                    done = problems.page(v)["done"][0]
                    self.assertEqual(done["how"], how, (kind, way))
                    self.assertTrue(done["why"])
                    self.assertNotRegex(done["news"], "[{}]")
                    self.assertIn(done["news"], [line["text"] for line in v.chronicle[lines:]])
                    if kind == "feud":
                        self.assertEqual(hopes._feud(v, person) is None, how == 2)
                    if kind == "hobby":
                        self.assertEqual(person.hobby != hobby, how == 2 and way < 2)
                    if kind == "hat":
                        self.assertEqual(person.hat != hat, how == 2 and way == 1)
                    if kind == "lonely" and how == 2:
                        self.assertGreaterEqual(person.relations[other.id], 48)
        self.assertGreaterEqual(tried, {"feud", "hobby", "hat", "home"})

    def test_a_few_weeks_of_it(self):
        v = self.copy()
        for day in range(24):
            for l in problems.page(v)["letters"]:
                if l["way"] < 0:
                    person = v.people[next(x["who"] for x in v.problems["letters"] if x["n"] == l["n"])]
                    self.assertTrue(problems.answer(v, l["n"], problems.suits(person).index(2))["said"])
            v.run(DAY)
        d = problems.page(v)
        self.assertGreaterEqual(d["many"], 10)
        self.assertEqual(d["many"], d["well"])
        self.assertTrue(problems.tally(v)[1])
        self.assertGreaterEqual(len({l["kind"] for l in v.problems["done"]}), 4)
        self.assertTrue(v.papers[-1]["problems"])
        self.assertTrue(all("We say: " in line for line in v.papers[-1]["problems"]))
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(problems.page(again), d)

    def test_nothing_happens_if_nobody_answers(self):
        v = self.copy()
        v.run(14 * DAY)
        self.assertEqual((v.problems["many"], v.problems["done"], v.papers[-1]["problems"]), (0, [], []))
        self.assertTrue(all(v.minute // DAY - l["since"] <= problems.KEPT for l in v.problems["letters"]))

    def test_nonsense(self):
        v = self.copy()
        n = v.problems["letters"][0]["n"]
        for number, way in ((n, 3), (n, -1), (n, True), (n, "1"), (n, None), (0, 1), (str(n), 1), (None, 1), (float(n), 1)):
            with self.assertRaises(ValueError):
                problems.answer(v, number, way)
        self.assertTrue(all(l["way"] == -1 for l in v.problems["letters"]))


class TheHandbells(unittest.TestCase):
    def test_the_tunes(self):
        for key, (name, _, _) in handbells.TUNES.items():
            pieces = handbells.pieces(key)
            for piece in pieces:
                self.assertTrue(2 <= len(piece) <= 7, name)                      # as many as anybody can remember
                for note, beats in piece:
                    self.assertTrue(1 <= note <= 8 and beats > 0, name)
            self.assertIn(pieces[-1][-1][0], (1, 3, 8), name)                      # they all come home at the end
        beats = {key: sum(beats for piece in handbells.pieces(key) for _, beats in piece) for key in handbells.TUNES}
        self.assertEqual({key: beats[key] for key in ("lamb", "twinkle", "joy", "boat", "weasel")}, dict(lamb=32, twinkle=48, joy=32, boat=24, weasel=24))

    def test_teaching_them_everything(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        resident.move_in(v, MovingIn.FORM)
        before = v.dumps()
        d = handbells.page(v)
        self.assertEqual(v.dumps(), before)
        self.assertEqual((len(d["ringers"]), d["star"], d["still"]), (4, False, 7))
        self.assertEqual({t["key"] for t in d["tunes"] if t["shut"]}, {"jingle", "world", "nowell"})
        with self.assertRaises(ValueError):
            handbells.learn(v, "jingle", 0, 0)
        for n, key in enumerate(handbells.STAR):
            got = handbells.learn(v, key, n % 3, n * 2)
            self.assertTrue(got["new"])
            self.assertEqual(got["star"], n == 6)
        self.assertEqual(handbells.tally(v), (7, True))
        self.assertFalse(handbells.learn(v, "lamb", 0, 0)["new"])
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual({t["key"]: t["learnt"] for t in handbells.page(again)["tunes"]}["lamb"], 1)      # the best way that you have done it
        self.assertEqual(sum("“Oranges and Lemons”" in line["text"] for line in v.chronicle), 1)
        for day, shut in ((date(2027, 12, 1), False), (date(2028, 1, 6), False), (date(2028, 1, 7), True), (date(2027, 11, 30), True)):
            self.assertEqual(bool(handbells._shut(Village(5, day, warm_up=0), "world")), shut)

    def test_nonsense(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        for tune, way, slips in (("tune", 0, 0), (None, 0, 0), (["lamb"], 0, 0), ("lamb", 3, 0), ("lamb", True, 0), ("lamb", 0, -1), ("lamb", 0, 1000), ("lamb", 0, 1.5)):
            with self.assertRaises(ValueError):
                handbells.learn(v, tune, way, slips)
        self.assertIsNone(v.handbells)


class TheConcert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 7, 4), warm_up=2)
        cls.v.run((15 * 60 + 30 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_only_on_summer_sundays(self):
        day = date(2027, 1, 1)
        while day.year == 2027:
            self.assertEqual(any(e["key"] == "concert" for e in almanac.events_on(day)), concert.is_day(day), day)
            day += timedelta(days=1)

    def test_everybody_is_in_their_place(self):
        for seed in (1, 2, 3, 4):
            v = self.v if seed == 4 else Village(seed, date(2027, 7, 4), warm_up=1)
            v.run((15 * 60 + 30 - v.minute) % DAY)
            self.assertTrue(concert.is_on(v))
            self.assertEqual([(v.people[i].x, v.people[i].y) for i in concert.going(v)], concert.stage(v))
            self.assertGreater(concert.page(v)["there"], 2)

    def test_judging(self):
        for how, gaps in (("steady", [400] * 17), ("faster", [600 - 20 * n for n in range(17)]), ("slower", [300 + 20 * n for n in range(17)]), ("stopped", [400] * 9 + [5000] + [400] * 7), ("nearly", [400, 450] * 8 + [400]), ("wobbly", [300, 500] * 8 + [300])):
            self.assertEqual(concert.judge(gaps), how)
        self.assertEqual(set(concert.VERDICTS), set(concert.REPORTS))

    def test_a_go_with_the_baton(self):
        v = self.copy()
        self.assertTrue(any(s["page"] == "concert" for _, s in today.everything(v)))
        band.choose(v, band.TUNES["Ode to Joy"], 2, "The Late Bus")
        tunes = concert.programme(v)
        self.assertEqual((tunes[0]["name"], tunes[0]["own"], len({t["tune"] for t in tunes})), ("The Late Bus", True, 4))
        self.assertEqual(concert.conduct(v, 0, [500] * 17)["beats"], 120)
        self.assertFalse(any(s["page"] == "concert" for _, s in today.everything(v)))
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(70)
        self.assertTrue(any("picked up the baton for \u201cThe Late Bus\u201d" in c["text"] for c in v.chronicle))
        with self.assertRaises(ValueError):
            concert.conduct(v, 0, [500] * 17)

    def test_things_that_the_band_cannot_follow(self):
        v = self.copy()
        for n, gaps in ((9, [500] * 17), (True, [500] * 17), ("0", [500] * 17), (-1, [500] * 17), (0, [500] * 16), (0, [500] * 16 + ["500"]), (0, [500] * 16 + [500.5]), (0, [500] * 16 + [0]), (0, [500] * 16 + [10 ** 9]), (0, None)):
            with self.assertRaises(ValueError):
                concert.conduct(v, n, gaps)
        self.assertIsNone(v.concert)

    def test_every_report_can_be_read(self):
        v = self.copy()
        for text in concert.WET + concert.DRY:
            self.assertNotIn("{", text.format(n="six", a="A", b="B", p="P", tune="T"))
        for how, lines in concert.VERDICTS.items():
            for text in lines:
                self.assertNotIn("{", text.format(p="P"), how)
        self.assertTrue(concert.result(v)[0])


class TheDrawingClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 6, 14), warm_up=2)
        cls.v.run((19 * 60 + 40 - cls.v.minute) % DAY)

    def copy(self, later=0):
        v = Village.from_dict(json.loads(self.v.dumps()))
        v.run(later)
        return v

    def test_the_hall_is_free(self):
        day = date(2026, 1, 1)
        while day.year < 2030:
            evening = [e for e in almanac.events_on(day) if e["place"] == "hall" and e["end"] > 18 * 60]
            self.assertLessEqual(len(evening), 1, day)
            if any(e["key"] == "drawing" for e in evening):
                self.assertFalse(any(e["grand"] and e["end"] > 18 * 60 for e in almanac.events_on(day)), day)
            day += timedelta(days=1)

    def test_everybody_draws_like_themselves(self):
        self.assertEqual((set(drawing.PICTURES), set(drawing.SITTERS)), (set(words.TRAITS), set(words.TRAITS)))
        for seed in range(1, 6):
            v = Village(seed, date(2027, 6, 14), warm_up=1)
            five = [v.people[p["who"]] for p in v.drawing["pictures"]]
            self.assertEqual(len({p.id for p in five}), drawing.ARTISTS)
            for p in v.drawing["pictures"]:
                self.assertEqual([q.id for q in five if p["way"] in q.traits], [p["who"]])

    def test_they_all_go(self):
        self.assertTrue(all(self.v.people[i].place == "hall" for i in drawing.going(self.v)))
        page = drawing.page(self.v)
        self.assertEqual((page["stage"], page["pictures"], page["artists"]), ("drawing", [], []))
        self.assertNotIn("way", page["sitter"])

    def test_who_drew_which(self):
        v = self.copy(60)
        self.assertTrue(any(s["page"] == "drawing" for _, s in today.everything(v)))
        page, right = drawing.page(v), [p["who"] for p in v.drawing["pictures"]]
        self.assertEqual((page["stage"], [p["who"] for p in page["pictures"]]), ("wall", [None] * 5))
        nearly = [right[1], right[0]] + right[2:]
        drawing.name_them(v, nearly)
        self.assertEqual([bool(p["who"]) for p in drawing.page(v)["pictures"]], [False, False, True, True, True])
        with self.assertRaises(ValueError):
            drawing.name_them(v, right[::-1])
        drawing.name_them(v, right)
        self.assertEqual((drawing.page(v)["stage"], drawing.page(v)["right"]), ("done", 5))
        with self.assertRaises(ValueError):
            drawing.name_them(v, right)
        v = self.copy(60)
        for bad in (None, [], right[:4], [right[0]] * 5, right[:4] + ["nobody"], right[:4] + [None]):
            with self.assertRaises(ValueError):
                drawing.name_them(v, bad)

    def test_yours(self):
        v = self.copy()
        for coat, lines, remark in (("red", [[0, 0, [10, 10]]], "brief"), ("red", [[1, 0, [10, 10, 60, 60] * 10]], "corner"), ("blue", [[1, 0, [10, 10, 290, 350] * 5]], "coat"), ("red", [[1, 0, [10, 10, 290, 350] * 5]], "good"),
                                    ("red", [[1, 0, [10, 10, 290, 350] * 50]], "full"), ("red", [[n, 1, [10, 10, 290, 350]] for n in range(10)], "every")):
            self.assertEqual(drawing._look_at(drawing._checked(lines), coat), remark)
        for n in range(9):
            drawing.pin_up(v, [[0, 0, [n, 10, 200, 300]]])
        self.assertEqual((len(v.gallery), v.gallery[0]["lines"][0][2][0]), (1, 8))
        self.assertEqual(sum("There is a new picture of" in c["text"] for c in v.chronicle), 1)
        v = Village.from_dict(json.loads(v.dumps()))
        v.gallery = [dict(v.gallery[0], day=n) for n in range(100, 106)]
        drawing.pin_up(v, [[0, 0, [5, 10, 200, 300]]])
        self.assertEqual([g["day"] for g in v.gallery], [101, 102, 103, 104, 105, v.drawing["day"]])
        drawing.take_down(v, 103)
        self.assertEqual(len(drawing.page(v)["gallery"]), 5)
        for bad in (103, None, "101"):
            with self.assertRaises(ValueError):
                drawing.take_down(v, bad)

    def test_things_that_are_not_drawings(self):
        for bad in (None, [], "x", [[0, 0]], [[0, 0, []]], [[0, 0, [1]]], [[0, 0, [1, 2, 3]]], [[10, 0, [1, 2]]], [[True, 0, [1, 2]]], [[0, 3, [1, 2]]], [[0, 0, [301, 2]]], [[0, 0, [1, 361]]], [[0, 0, [-1, 2]]],
                    [[0, 0, [1.5, 2]]], [[0, 0, [1, 2]]] * 401, [[0, 0, [1, 2] * 6001]]):
            with self.assertRaises(ValueError):
                drawing._checked(bad)
        early = Village(3, date(2027, 6, 14), warm_up=1)
        early.drawing = None
        with self.assertRaises(ValueError):
            drawing.pin_up(early, [[0, 0, [1, 2]]])


class Cribbage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2027, 3, 4), warm_up=2)
        cls.v.run((19 * 60 + 45 - cls.v.minute) % DAY)

    def sit(self, *traits, hobby="fishing", seed=5):
        v = Village.from_dict(json.loads(self.v.dumps()))
        v.seed = seed
        person = next(p for p in v.living() if v.is_adult(p))
        person.place, person.activity, person.traits, person.hobby = "pub", "having a quiet half", list(traits) or ["tidy", "shy"], hobby
        crib.start(v, person.id)
        return v, person

    def cards(self, text):
        return [("A23456789TJQK".index(c[0])) + 13 * "cdhs".index(c[1]) for c in text.split()]

    def go(self, v):
        game = crib.current(v)
        if game["stage"] == "shown":
            return crib.deal_again(v, game["turn"])
        got = crib.advise(v, game["turn"])["cards"]
        return crib.throw(v, game["turn"], got) if game["stage"] == "throw" else crib.play(v, game["turn"], got[0])

    def test_hands_that_everybody_knows(self):
        for hand, up, n in (("5c 5d 5h Js", "5s", 29), ("5c 5d 5h 5s", "Jc", 28), ("7c 8d 8h 9s", "6c", 16), ("4c 5d 6h 6s", "5s", 24), ("2c 4c 6c 8c", "Td", 4), ("2c 4c 6c 8c", "Tc", 5), ("Ac 2d 3h 4s", "5c", 7), ("Kc Qd 9h 2s", "7c", 0), ("Jc 2d 6h 8s", "Kc", 1)):
            four, (starter,) = self.cards(hand), self.cards(up)
            self.assertEqual(crib.points(crib.count_hand(four, starter)), n, hand)
        self.assertEqual(crib.points(crib.count_hand(self.cards("2c 4c 6c 8c"), 48, crib=True)), 0)

    def test_the_counting_another_way(self):
        """Counted again, the slow way, by somebody who has never met the first person."""
        dice, seen = random.Random(1), set()
        for _ in range(3000):
            five = dice.sample(range(52), 5)
            four, up = five[:4], five[4]
            groups = [g for n in range(2, 6) for g in itertools.combinations(five, n)]
            n = sum(2 for g in groups if sum(min(c % 13 + 1, 10) for c in g) == 15) + sum(2 for g in groups if len(g) == 2 and g[0] % 13 == g[1] % 13)
            runs = [g for g in groups if len(g) > 2 and max(c % 13 for c in g) - min(c % 13 for c in g) == len(g) - 1 and len({c % 13 for c in g}) == len(g)]
            n += sum(len(g) for g in runs if len(g) == max(map(len, runs)))
            n += (4 + (up // 13 == four[0] // 13)) * (len({c // 13 for c in four}) == 1) + any(c % 13 == 10 and c // 13 == up // 13 for c in four)
            self.assertEqual(crib.points(crib.count_hand(four, up)), n, five)
            seen.add(n)
        self.assertFalse(seen & {19, 25, 26, 27})

    def test_pegging(self):
        for pile, n in (("7c 8c", 2), ("4c 6c 5d", 5), ("Kc Kd Ah", 0), ("Kc Kd", 2), ("3c 3d 3h", 6), ("3c 3d 3h 3s", 12), ("Kc Qd Ah Ts", 2), ("2c 3d 5h 4s", 4), ("2c 2d 3h 4s", 3), ("2c 3d 3h 4s", 0)):
            self.assertEqual(crib.points(crib.pegged(self.cards(pile))), n, pile)

    def test_numbers(self):
        self.assertEqual([crib.number(n) for n in (0, 1, 12, 13, 19, 20, 21, 31, 40, 61)], ["nothing", "one", "twelve", "thirteen", "nineteen", "twenty", "twenty-one", "thirty-one", "forty", "sixty-one"])
        self.assertEqual((set(crib.QUIPS), len(crib.RANKS), len(crib.SUITS)), (set(words.TRAITS), 13, 4))

    def test_whole_games(self):
        won = []
        for n, (traits, hobby) in enumerate(((("chatty", "kind"), "darts"), (("grumpy", "tidy"), "cribbage"), (("dreamy", "daring"), "poetry"), (("shy", "proud"), "baking"), (("honest", "early"), "fishing"), (("nosy", "nightowl"), "cribbage"))):
            v, person = self.sit(*traits, hobby=hobby, seed=100 + n)
            dice, news = v.rng.getstate(), len(v.chronicle)
            for _ in range(300):
                game = crib.current(v)
                if game["done"]:
                    break
                laid = [c for c, _ in game["laid"]]
                everything = game["yours"] + game["theirs"] + game["crib"] + laid
                self.assertEqual((len(everything), len(set(everything))), (12, 12))
                if game["stage"] == "play":
                    self.assertTrue(any(c["ok"] for c in crib.page(v)["game"]["yours"]))
                for step in self.go(v)["steps"]:
                    self.assertLessEqual(step["count"], 31)
                    self.assertLessEqual(max(step["score"]), crib.TARGET)
                    self.assertNotIn("{", step["said"])
                v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual((game["done"], max(game["score"]), len(v.chronicle)), (True, crib.TARGET, news + 1))
            self.assertEqual(v.rng.getstate(), dice)
            self.assertEqual(v.crib["slate"], {person.id: [1, 0] if game["won"] == "you" else [0, 1]})
            won.append(game["won"])
            with self.assertRaises(ValueError):
                crib.deal_again(v, game["turn"])

    def test_you_cannot_see_theirs(self):
        v, _ = self.sit()
        for _ in range(12):
            game = crib.current(v)
            if game["done"] or game["stage"] == "shown":
                break
            page = json.dumps(crib.page(v)["game"])
            self.assertEqual(crib.page(v)["game"]["theirs"], len(game["theirs"]))
            self.assertFalse({"kept", "spare", "laid"} & set(json.loads(page)))
            self.go(v)

    def test_things_that_are_not_allowed(self):
        v, person = self.sit()
        game = crib.current(v)
        mine, turn = game["yours"], game["turn"]
        for two in (None, [], mine[:1], mine[:3], [mine[0], mine[0]], [mine[0], game["theirs"][0]], [mine[0], "3"], [True, False]):
            with self.assertRaises(ValueError):
                crib.throw(v, turn, two)
        for bad in (lambda: crib.play(v, turn, mine[0]), lambda: crib.throw(v, turn + 1, mine[:2]), lambda: crib.throw(v, None, mine[:2]), lambda: crib.start(v, person.id), lambda: crib.deal_again(v, turn)):
            with self.assertRaises(ValueError):
                bad()
        crib.throw(v, turn, mine[:2])
        with self.assertRaises(ValueError):
            crib.play(v, game["turn"], game["theirs"][0] if game["theirs"] else 99)
        self.assertTrue(any(s["page"] == "crib" for _, s in today.everything(v)))
        crib.stop(v)
        self.assertIsNone(crib.page(v)["game"])
        for who in ("nobody", None, ["p1"]):
            with self.assertRaises(ValueError):
                crib.start(v, who)


class TheWeddingBreakfast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 6, 16), warm_up=5)
        cls.v.run(9 * 60)
        cls.promised = breakfast.promise(cls.v)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def seat_everybody(self, v):
        plan = breakfast.current(v)
        for who in plan["guests"]:
            if who not in plan["seats"]:
                breakfast.sit(v, who, plan["seats"].index(None))

    def test_a_wedding_was_promised(self):
        self.assertTrue(self.promised)
        plan, page = breakfast.current(self.v), breakfast.page(self.v)["plan"]
        self.assertEqual((date.fromisoformat(plan["day"]).weekday(), page["ahead"]), (5, 3))
        self.assertEqual((len(set(plan["guests"])), plan["guests"][:2], [plan["seats"][n] for n in breakfast.SEATED]), (10, plan["pair"], plan["pair"]))
        self.assertTrue(all(w["who"] not in plan["pair"] for w in plan["wishes"]))
        self.assertTrue(supper._answers(plan["guests"], plan["wishes"], 1, dict(zip(plan["pair"], breakfast.SEATED))), "it can't be done")
        self.assertEqual(len(set(plan["likes"] + plan["hates"][1:])), 3)
        self.assertTrue(any("getting married" in s["text"] for _, s in today.everything(self.v)))
        before = self.v.dumps()
        breakfast.page(self.v), breakfast.in_brief(self.v)
        self.assertEqual(self.v.dumps(), before)

    def test_the_lines(self):
        self.assertEqual((set(breakfast.ABOUT_TRAIT), set(breakfast.ABOUT_HOBBY)), (set(words.TRAITS), set(words.HOBBIES)))
        self.assertEqual(set(breakfast.LAUGHS + breakfast.WEEPS + breakfast.STERN), set(words.TRAITS))
        plan = breakfast.current(self.v)
        self.assertGreaterEqual(len(plan["lines"]), 5)
        for text, kind, _ in plan["lines"]:
            self.assertIn(kind, ("sweet", "funny", "risky", "dull"))
            self.assertTrue(text[0] == "\u201c" and text[-2:] in (".\u201d", "?\u201d") and "{" not in text, text)
        marks = [breakfast.perform(self.v, dict(plan, speech=list(some)))[1] for some in itertools.permutations(range(len(plan["lines"])), 3)]
        self.assertGreater(max(marks) - min(marks), .3)
        self.assertGreater(min(marks), -.001)

    def test_a_whole_wedding(self):
        for planned in (True, False):
            v = self.copy()
            plan = breakfast.current(v)
            if planned:
                self.seat_everybody(v)
                breakfast.bake(v, dict(tiers=["fruit"] + plan["likes"] + ["sponge"], icing="pink", trim="bees", topper="ducks"))
                breakfast.write(v, [2, 0, 1])
                self.assertTrue(breakfast.finished(breakfast.current(v)))
                self.assertFalse(any("getting married" in s["text"] for _, s in today.everything(v)))
            v.run(3 * DAY + 16 * 60 + 30 - v.minute % DAY)
            self.assertTrue(breakfast.begun(v))
            inside = {p.id for p in v.living() if p.place == "hall"}
            self.assertGreaterEqual(len(inside & set(plan["guests"])), 8)
            self.assertTrue(set(plan["pair"]) <= inside)
            for late in (lambda: breakfast.clear(v), lambda: breakfast.bake(v, breakfast.PLAIN), lambda: breakfast.write(v, []), lambda: breakfast.sit(v, plan["guests"][4], 0)):
                with self.assertRaises(ValueError):
                    late()
            v = Village.from_dict(json.loads(v.dumps()))
            v.run(120)
            past = breakfast.page(v)["past"]
            self.assertEqual((len(past), past[0]["planned"], past[0]["fell"], len(past[0]["heard"])), (1, planned, False, 3 if planned else 0))
            self.assertIsNone(breakfast.page(v)["plan"])
            told = [line["text"] for line in v.chronicle if line["text"].startswith("The wedding breakfast for")]
            self.assertEqual(len(told), 1)
            self.assertNotIn("{", told[0] + json.dumps([past[0]["about"], past[0]["notes"]]))
            self.assertNotIn("evening", " ".join(past[0]["notes"]))
            a, b = (v.people[i] for i in plan["pair"])
            self.assertEqual((a.partner, b.partner), (b.id, a.id))

    def test_cakes_that_fall_down(self):
        self.assertTrue(breakfast.falls(dict(tiers=["lemon", "fruit", "fruit", "fruit"])))
        self.assertFalse(breakfast.falls(dict(tiers=["fruit", "lemon", "lemon", "lemon"])))
        self.assertFalse(breakfast.falls(dict(tiers=["lemon"] * 3)))
        plan = breakfast.current(self.v)
        good = breakfast.taste(self.v, dict(plan, cake=dict(breakfast.PLAIN, tiers=plan["likes"])))[1]
        self.assertGreater(good, breakfast.taste(self.v, dict(plan, cake=dict(breakfast.PLAIN)))[1])

    def test_things_that_are_not_allowed(self):
        v = self.copy()
        plan, cake = breakfast.current(v), dict(breakfast.PLAIN)
        guest = plan["guests"][5]
        for bad in (None, [], {}, dict(cake, tiers=[]), dict(cake, tiers=["fruit"] * 5), dict(cake, tiers=["brick"]), dict(cake, tiers=[["fruit"]]), dict(cake, tiers="fruit"), dict(cake, icing="mud"), dict(cake, topper=None), dict(cake, candles=3)):
            with self.assertRaises(ValueError):
                breakfast.bake(v, bad)
        for bad in (None, "012", [0, 0], [99], [-1], [True], ["0"], [0, 1, 2, 3, 4]):
            with self.assertRaises(ValueError):
                breakfast.write(v, bad)
        for who, where in ((plan["pair"][0], 0), (guest, 2), (guest, 10), (guest, True), (guest, "1"), ("nobody", 1)):
            with self.assertRaises(ValueError):
                breakfast.sit(v, who, where)
        breakfast.sit(v, guest, 0)
        breakfast.sit(v, guest, 9)
        self.assertEqual((plan["seats"][0], plan["seats"][9]), (None, guest))
        breakfast.clear(v)
        self.assertEqual([s for s in plan["seats"] if s], plan["pair"])

    def test_somebody_cannot_come(self):
        v = self.copy()
        plan = breakfast.current(v)
        breakfast.bake(v, dict(breakfast.PLAIN, icing="blue"))
        v.people[plan["guests"][6]].alive = False
        breakfast.watch(v)
        again = breakfast.current(v)
        self.assertNotIn(plan["guests"][6], again["guests"])
        self.assertEqual((again["cake"]["icing"], again["pair"]), ("blue", plan["pair"]))
        v.people[plan["pair"][1]].alive = False
        self.assertIsNone(breakfast.current(v))
        breakfast.watch(v)
        self.assertIsNone(breakfast.page(v)["plan"])

    def test_a_cake_for_the_window(self):
        v = Village(3, date(2027, 1, 12), warm_up=1)
        self.assertIsNone(breakfast.page(v)["plan"])
        breakfast.bake(v, dict(breakfast.PLAIN, topper="cat"))
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).breakfast["window"]["topper"], "cat")
        for nothing in (lambda: breakfast.write(v, []), lambda: breakfast.clear(v)):
            with self.assertRaises(ValueError):
                nothing()


class TheBestKeptVillage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, date(2027, 5, 31), warm_up=3)
        cls.v.run(8 * 60)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def until(self, v, day, hour):
        v.run((day - v.today()).days * DAY + int(hour * 60) - v.minute % DAY)

    def test_the_calendar(self):
        for year in range(2024, 2060):
            day = bestkept.judging(year)
            self.assertEqual((day.weekday(), day.month, 8 <= day.day <= 14), (2, 6, True))

    def test_it_has_begun(self):
        show = bestkept.current(self.v)
        self.assertEqual((show["day"] - self.v.minute // DAY, len(show["mess"]), len(show["jobs"])), (9, bestkept.FIRST, len(bestkept.JOBS)))
        self.assertTrue(set(m["what"] for m in show["mess"]) <= set(bestkept.MESS))
        self.assertGreaterEqual(sum(m["what"] == show["bother"] for m in show["mess"]), 2)
        for m in show["mess"]:
            if m["what"] != "trolley":
                self.assertIn(self.v.map.get(int(m["x"]), int(m["y"])), (".", "g", "#", ",", "="))
        asked = [i for j in show["jobs"] for i in j["asked"]]
        self.assertEqual(len(asked), len(set(asked)))
        before = self.v.dumps()
        page = bestkept.page(self.v)
        self.assertEqual(sum(n for _, n in page["near"]), page["left"])
        self.assertEqual(self.v.dumps(), before)
        self.assertTrue(any(s["page"] == "bestkept" for _, s in today.everything(self.v)))

    def test_words(self):
        self.assertEqual(set(bestkept.BOTHERS), set(bestkept.LITTER))
        for _, hobbies, good, bad, how in bestkept.JOBS.values():
            self.assertTrue(set(hobbies) <= set(words.HOBBIES) and set(good + bad) <= set(words.TRAITS) and not set(good) & set(bad))
            self.assertEqual((len(how), ["{a}" in line for line in how]), (4, [True] * 3 + [False]))
        drawn = (Path(__file__).parent.parent / "slumber/web/bestkept.js").read_text(encoding="utf-8")
        for kind in bestkept.MESS:
            self.assertIn(f"  {kind}(c)", drawn)

    def test_a_tidy_village_wins(self):
        v = self.copy()
        show, day = bestkept.current(v), bestkept.judging(2027)
        for job in show["jobs"]:
            bestkept.ask(v, job["key"], min(job["asked"], key=lambda i: bestkept.quality(v.people[i], job["key"])))
        self.until(v, day, 9.5)
        self.assertTrue(show["raided"])
        self.assertIn("gnome", [m["what"] for m in show["mess"]])
        for n, m in enumerate(show["mess"]):
            if not m["gone"]:
                said = bestkept.tidy(v, n)
        self.assertEqual(said["left"], 0)
        self.until(v, day, 11)
        self.assertTrue(bestkept.judge_about(v))
        x, y, _, _, trail = bestkept.on_the_map(v)["judge"]
        self.assertEqual(trail[-1], [x, y])
        self.assertTrue(all(v.map.get(*at) in "#=,.g^aT" for at in trail))
        self.assertTrue(all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(trail, trail[1:])))
        self.until(v, day, 18)
        past = bestkept.page(v)["past"][0]
        self.assertEqual((past["tidiness"], past["seen"], past["place"], bestkept.page(v)["plaque"]), (40, [], 1, "2027"))
        self.assertGreaterEqual(past["score"], 85)
        self.assertNotIn("{", json.dumps(past, ensure_ascii=False).replace("{\"", ""))
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(DAY)
        self.assertIsNone(bestkept.current(v))
        self.assertEqual(bestkept.on_the_map(v)["plaque"], "2027")

    def test_the_judge_only_sees_what_is_there(self):
        v = self.copy()
        show, day = bestkept.current(v), bestkept.judging(2027)
        self.until(v, day, 11.5)
        seen = [n for n, m in enumerate(show["mess"]) if m["seen"]]
        self.assertTrue(0 < len(seen) < len(show["mess"]))
        for n, m in enumerate(show["mess"]):
            if not m["gone"]:
                self.assertEqual("already written" in bestkept.tidy(v, n)["note"], m["seen"])
        with self.assertRaises(ValueError):
            bestkept.ask(v, "bench", show["jobs"][0]["asked"][0])
        self.until(v, day, 18)
        self.assertEqual(seen, [n for n, m in enumerate(show["mess"]) if m["seen"]])
        self.assertEqual(sum(n for _, n in bestkept.page(v)["past"][0]["seen"]), len(seen))

    def test_things_that_are_not_allowed(self):
        v = self.copy()
        for n in (None, -1, 99, "0", True, [0]):
            with self.assertRaises(ValueError):
                bestkept.tidy(v, n)
        bestkept.tidy(v, 0)
        with self.assertRaises(ValueError):
            bestkept.tidy(v, 0)
        jobs = bestkept.current(v)["jobs"]
        for key, who in (("bench", "nobody"), ("bench", jobs[1]["asked"][0]), ("roof", jobs[0]["asked"][0]), ("bench", [1]), (None, None)):
            with self.assertRaises(ValueError):
                bestkept.ask(v, key, who)
        bestkept.ask(v, "bench", jobs[0]["asked"][0])
        bestkept.ask(v, "bench", "")
        self.assertEqual(jobs[0]["who"], "")
        winter = Village(3, date(2027, 1, 12), warm_up=1)
        self.assertFalse(bestkept.page(winter)["on"])
        with self.assertRaises(ValueError):
            bestkept.tidy(winter, 0)


class ThePowerCut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, powercut.night(5, 2027), warm_up=3)
        cls.v.run(19 * 60 + 25)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def solve(self, tiles):
        """Which way round every square ought to go, one square at a time, and back again if it does not fit."""
        size, at = powercut.SIZE, []

        def fits(n, tile):
            x, y = n % size, n // size
            return (bool(tile & 1) == (y > 0 and bool(at[n - size] & 4)) and bool(tile & 8) == (x > 0 and bool(at[n - 1] & 2))
                    and not (x == size - 1 and tile & 2) and not (y == size - 1 and tile & 4))

        def go(n):
            if n == size * size:
                return len(powercut.live(at)) == n
            for times in range(4):
                if fits(n, powercut.turned(tiles[n], times)):
                    at.append(powercut.turned(tiles[n], times))
                    if go(n + 1):
                        return True
                    at.pop()
            return False

        self.assertTrue(go(0))
        return at

    def test_the_night(self):
        nights = set()
        for seed in range(6):
            for year in range(2024, 2032):
                day = powercut.night(seed, year)
                nights.add((day.month, day.day))
                self.assertTrue(date(year, 1, 8) <= day < date(year, 3, 15) and day.weekday() < 5)
                self.assertFalse([e for e in almanac.events_on(day) if e["end"] > 17 * 60])
        self.assertGreater(len(nights), 20)

    def test_the_wires_can_always_be_mended(self):
        for seed in range(150):
            tiles, goes = powercut.lay_the_wires(self.v, random.Random(seed))
            self.assertEqual(sum(bin(t).count("1") for t in tiles), 2 * (len(tiles) - 1))
            self.assertLess(len(powercut.live(tiles)), 5)
            self.solve(tiles)
            places = [k for keys in goes.values() for k in keys]
            self.assertEqual(sorted(places), sorted(k for k, p in self.v.map.places.items() if not p["outdoors"]))
            self.assertTrue(all(goes.values()))

    def test_every_story_can_be_told(self):
        self.assertEqual(set(powercut.SUITS), set(powercut.MOODS))
        for words_ in powercut.SUITS.values():
            self.assertTrue(set(words_) <= set(words.TRAITS) | set(words.HOBBIES))
        for n, part in enumerate(powercut.PARTS):
            self.assertEqual(sorted(part), sorted(powercut.MOODS))
            for mood in part:
                for line in range(len(part[mood])):
                    for hero, thing in (("lamplighter", "old dog"), ("admiral", "pig")):
                        said = powercut._words(dict(hero=hero, thing=thing), n, mood, line)
                        self.assertTrue(said[0].isupper() or said[0] == "“", said)
                        self.assertNotIn("{", said)
        drawn = (Path(__file__).parent.parent / "slumber/web/powercut.js").read_text(encoding="utf-8")
        for thing, _ in sum(powercut.WHAT.values(), []):
            self.assertTrue(f"  {thing}(c)" in drawn or f'  "{thing}"(c)' in drawn, thing)

    def test_mending_it_lights_the_village(self):
        v = self.copy()
        self.assertTrue(powercut.on_the_map(v)["out"])
        self.assertEqual(today.suggestions(v)[0]["page"], "powercut")
        for n, right in enumerate(self.solve(list(powercut.current(v)["tiles"]))):
            while powercut.is_out(v) and powercut.current(v)["tiles"][n] != right:
                got = powercut.turn(v, n)
        self.assertTrue(got["fixed"])
        self.assertEqual(got["lit"], powercut.page(v)["places"])
        self.assertFalse(powercut.on_the_map(v)["out"])
        with self.assertRaises(ValueError):
            powercut.turn(v, 0)
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(3 * 60)
        kept = powercut.page(v)["past"][0]
        self.assertEqual((kept["yours"], kept["fixed"], len(kept["story"])), (True, "7.25pm", 6))
        self.assertFalse([line for line in v.chronicle if "by themselves" in line["text"]])

    def test_a_story_goes_round(self):
        v = self.copy()
        self.assertGreaterEqual(len([p for p in v.living() if p.place == "pub"]), 6)
        before = v.dumps()
        for part in range(6):
            page = powercut.page(v)
            self.assertEqual((page["part"], len({o["id"] for o in page["offers"]})), (part, 3))
            self.assertTrue(part == 0 or page["story"][-1]["id"] not in [o["id"] for o in page["offers"]])
            if part == 0:
                self.assertEqual(v.dumps(), before)
            moods = [o["mood"] for o in powercut.current(v)["offers"]]
            powercut.choose(v, part, moods.index("eerie"))
        page = powercut.page(v)
        self.assertEqual((page["done"], page["offers"], page["sort"]), (True, [], "eerie"))
        self.assertTrue(page["out"])
        with self.assertRaises(ValueError):
            powercut.choose(v, 6, 0)
        v.run(4 * 60)
        self.assertEqual([s["text"] for s in powercut.page(v)["past"][0]["story"]], [s["text"] for s in page["story"]])
        self.assertTrue([line for line in v.chronicle if "by themselves at ten" in line["text"]])

    def test_nobody_watching(self):
        v = self.copy()
        v.run(DAY)
        page = powercut.page(v)
        self.assertEqual((page["on"], len(page["past"]), len(page["past"][0]["story"]), page["past"][0]["yours"]), (False, 1, 6, False))
        v.run(DAY * 20)
        self.assertEqual(len(powercut.page(v)["past"]), 1)

    def test_things_that_are_not_allowed(self):
        v = self.copy()
        for n in (None, -1, 25, "0", True, 1.0, [1]):
            with self.assertRaises(ValueError):
                powercut.turn(v, n)
        for part, n in ((1, 0), (0, 3), (0, -1), (None, 0), (False, 0), (0, True), ("0", 0), (0, None)):
            with self.assertRaises(ValueError):
                powercut.choose(v, part, n)
        summer = Village(3, date(2027, 7, 12), warm_up=1)
        self.assertEqual(powercut.page(summer), dict(on=False, past=[]))
        for wrong in (lambda: powercut.turn(summer, 0), lambda: powercut.choose(summer, 0, 0)):
            with self.assertRaises(ValueError):
                wrong()

    def test_founding_a_village_on_the_night(self):
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", new=True, seed=3, day=date(2027, 6, 1))
            server.new_village(keeper, dict(date="2027-02-01", hour=18.75, dark=True))
            self.assertFalse(powercut.is_out(keeper.village))
            keeper.village.run(20)
            self.assertTrue(powercut.is_out(keeper.village))


class Topiary(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def test_every_shape(self):
        """They're all joined to the ground, nothing looks too much like anything else, and people know what each of them is."""
        for key in topiary.SHAPES:
            cells = topiary.drawn(key)
            self.assertEqual(topiary.standing(cells), cells, key)
            likes = topiary.alike(cells)
            self.assertAlmostEqual(likes[key], 1)
            self.assertLess(max(how for other, how in likes.items() if other != key), topiary.SURE, key)
            turned = {(topiary.WIDE - 1 - x, y) for x, y in cells}
            self.assertGreater(topiary.alike(turned)[key], .85, key)
            topiary.start_again(self.v)
            topiary.cut(self.v, topiary._rows(cells))
            got = topiary.ask(self.v)
            self.assertEqual((got["is_it"], got["new"]), (key, True))
            self.assertEqual(len({one["id"] for one in got["said"]}), 3)
            self.assertFalse(any("{" in one["text"] for one in got["said"]))
        self.assertEqual(topiary.tally(self.v), (16, True))
        self.assertEqual(sum("hedge" in line["text"] for line in self.v.chronicle), 1)       # it's only news once every few days
        self.assertFalse(topiary.ask(self.v)["new"])

    def test_what_falls_off(self):
        rows = list(topiary.FULL)
        rows[20] = "0" * topiary.DIGITS
        got = topiary.cut(self.v, rows)
        self.assertEqual(got["rows"], ["0" * topiary.DIGITS] * 21 + topiary.FULL[21:])
        with self.assertRaises(ValueError):
            topiary.cut(self.v, topiary.FULL)                       # it doesn't go back on
        topiary.water(self.v)
        self.assertEqual(topiary.page(self.v)["rows"][20:], topiary.FULL[20:])
        self.assertTrue(topiary.undo(self.v)["back"])
        self.assertEqual(topiary.undo(self.v), dict(rows=topiary.FULL, said=[], back=False))
        with self.assertRaises(ValueError):
            topiary.undo(self.v)
        for _ in range(30):
            topiary.cut(self.v, rows)
            topiary.start_again(self.v)
        self.assertEqual(len(self.v.topiary["before"]), topiary.STEPS)

    def test_when_nobody_can_tell(self):
        self.assertIsNone(topiary.ask(self.v)["is_it"])             # it's still square
        topiary.cut(self.v, ["0" * topiary.DIGITS] * topiary.HIGH)
        self.assertTrue(all("nothing there" in one["text"] for one in topiary.ask(self.v)["said"]))
        with self.assertRaises(ValueError):
            topiary.water(self.v)
        for bad in (None, [], ["f" * 11] * 39, ["g" * 11] * 40, ["F" * 11] * 40, [1] * 40, ["f" * 12] * 40):
            with self.assertRaises(ValueError):
                topiary.cut(self.v, bad)

    def test_it_stays_there(self):
        self.assertIsNone(topiary.on_the_map(self.v))
        before = self.v.dumps()
        topiary.page(self.v)
        self.assertEqual(self.v.dumps(), before)
        topiary.cut(self.v, topiary._rows(topiary.drawn("cat")))
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(topiary.on_the_map(again), topiary.on_the_map(self.v))
        for seed in range(12):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            x, y = topiary.spot(v)
            self.assertEqual(v.map.get(x, y), ".")
            hall = v.map.places["hall"]["door"]
            self.assertLess(abs(x - hall[0]) + abs(y - hall[1]), 7)
            self.assertGreater(y, hall[1])


class Limericks(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(19 * 60)

    def test_there_are_enough_words(self):
        self.assertEqual(set(limericks.ABOUT), set(words.TRAITS))
        self.assertEqual(set(limericks.LIKES), set(words.TRAITS))
        self.assertEqual(set(limericks.MIDDLES), set(words.HOBBIES))
        self.assertTrue(all(len(twos) == len(lasts) == 3 for _, twos, lasts in limericks.ABOUT.values()))
        self.assertTrue(all(len(pairs) == 3 and all(len(pair) == 2 for pair in pairs) for pairs in limericks.MIDDLES.values()))

    def test_every_verse(self):
        """For everybody, whether they're she, he or they: five lines, with nothing left to fill in, and no two ending in the same word."""
        person = limericks.here(self.v)[0]
        for she, plural in ((True, False), (False, False), (True, True)):
            person.she, person.plural = she, plural
            for trait in words.TRAITS:
                for hobby in words.HOBBIES:
                    person.hobby = hobby
                    for n in range(9):
                        lines = limericks.verse(person, trait, n // 3, n % 3, limericks.TONES[n % 3])
                        self.assertEqual(len(lines), 5)
                        self.assertFalse(any("{" in line or "  " in line or "they has" in line.lower() or "they’s" in line.lower() for line in lines), lines)
                        ends = [re.sub("[^a-z]", "", line.lower().split()[-1]) for line in lines]
                        self.assertEqual(len({ends[0], ends[1], ends[4]}), 3, lines)
                        self.assertEqual(len(limericks.verse(person, trait, 0, 0, "My own.")), 5)

    def test_names(self):
        self.assertEqual([limericks._who(name) for name in ("Grace", "Gareth", "Rosemary", "Amina", "Yvonne")],
                         ["Now Grace here is", "Our Gareth is", "Our Rosemary’s", "Amina is", "Yvonne here is"])

    def test_somebody_would_like_something(self):
        """Everybody has a sort that they'd like, and nobody likes all three."""
        for traits in itertools.combinations(words.TRAITS, 2):
            person = SimpleNamespace(traits=traits)
            went = [limericks._went(person, tone) for tone in limericks.TONES]
            self.assertIn("loved", went)
            self.assertLess(went.count("loved"), 3, traits)

    def test_three_an_evening(self):
        limericks.page(self.v), limericks.tally(self.v)
        self.assertIsNone(self.v.limericks)
        people = limericks.here(self.v)
        self.assertEqual(len({p.id for p in people}), limericks.SEATS)
        for n, person in enumerate(people[:3]):
            likes = limericks.taste(person)
            got = limericks.recite(self.v, person.id, person.traits[0], n, 0, max(likes, key=likes.get))
            self.assertEqual(got["how"], "loved")
            self.assertNotIn("{", got["spoke"])
        with self.assertRaises(ValueError):
            limericks.recite(self.v, people[3].id, people[3].traits[0], 0, 0, "kind")
        self.assertEqual(len([e for e in self.v.chronicle if "recited a limerick" in e["text"]]), 1)
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.v.run(1440)
        self.assertEqual((limericks.page(self.v)["left"], limericks.page(self.v)["pleased"], len(limericks.page(self.v)["book"])), (3, 3, 3))

    def test_they_get_their_own_back(self):
        resident.move_in(self.v, MovingIn.FORM)
        for _ in range(30):
            person = next((p for p in limericks.here(self.v) if min(limericks.taste(p).values()) < 0), None)
            if person:
                break
            self.v.run(1440)
        likes = limericks.taste(person)
        me = resident.you(self.v).id
        before = person.relations.get(me, 0)
        self.assertEqual(limericks.recite(self.v, person.id, person.traits[1], 0, 0, min(likes, key=likes.get))["how"], "cross")
        self.assertLess(person.relations.get(me, 0), before)
        self.assertEqual(limericks.page(self.v)["back"], [])
        self.v.run(1440)
        back = limericks.page(self.v)["back"]
        self.assertEqual([b["who"] for b in back], [person.id])
        self.assertIn(resident.you(self.v).first, back[0]["lines"][0])

    def test_a_line_of_your_own_and_nonsense(self):
        person = limericks.here(self.v)[0]
        good = (person.id, person.traits[0], 0, 0, "own", "  And a   goose. ")
        away = next(p for p in self.v.living() if p not in limericks.here(self.v))
        for n, bad in ((0, away.id), (0, None), (0, ["p1"]), (1, "clever"), (1, None), (2, 3), (2, -1), (2, True), (2, "0"), (3, 1.0), (4, "rude"), (4, None), (4, ["kind"]), (5, None), (5, "  "), (5, "x" * 61), (5, "a\nb"), (5, 7)):
            with self.assertRaises(ValueError):
                limericks.recite(self.v, *good[:n], bad, *good[n + 1:])
        self.assertIsNone(self.v.limericks)
        self.assertEqual(limericks.recite(self.v, *good)["lines"][4], "And a goose.")


class Draughts(unittest.TestCase):
    def board(self, **pieces):
        """A board with only these on it, as in m=[21, 25]."""
        return "".join(next((kind for kind, places in pieces.items() if n in places), ".") for n in range(32))

    def test_the_rules(self):
        """How many games there are, one move at a time, which everybody who has counted them agrees about."""
        def count(board, up, deep):
            return 1 if not deep else sum(count(draughts.after(board, path), not up, deep - 1) for path in draughts.moves(board, up))
        self.assertEqual([count(draughts.START, True, deep) for deep in range(1, 6)], [7, 49, 302, 1469, 7361])

    def test_you_have_to_take_it(self):
        board = self.board(m=[21, 28], t=[17, 10])                               # 21 can jump 17, and then 10 from there
        self.assertEqual(draughts.moves(board, True), [[21, 14, 7]])
        self.assertEqual(draughts.after(board, [21, 14, 7]), self.board(m=[7, 28]))

    def test_being_crowned_is_the_end_of_it(self):
        board = self.board(m=[9], t=[5, 6])                                      # there's another to take, but not until next time
        for path in draughts.moves(board, True):
            self.assertEqual(len(path), 2)
            self.assertIn("M", draughts.after(board, path))

    def test_a_king_can_go_round_in_a_ring(self):
        ring = self.board(M=[22], t=[17, 9, 10, 18])
        self.assertTrue(any(path[0] == path[-1] == 22 and len(path) == 5 for path in draughts.moves(ring, True)))
        for path in draughts.moves(ring, True):
            self.assertEqual(draughts.after(ring, path).count("M"), 1)

    def test_some_of_them_are_better(self):
        for good, bad in ((3, 1), (2, 1)):
            won = 0
            for n in range(6):
                dice, how, game = random.Random(n), "", dict(board=draughts.START, up=True, turn=0, idle=0)
                while not how:
                    best = game["up"] == bool(n % 2)
                    how = draughts._put(game, draughts.choose(game["board"], game["up"], good if best else bad, dice), [])
                won += how == ("bottom" if n % 2 else "top")
            self.assertGreaterEqual(won, 5, (good, bad))

    def test_against_the_village(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(12 * 60)
        draughts.page(v), draughts.tally(v)
        self.assertIsNone(v.draughts)
        beaten = 0
        for n, one in enumerate(draughts.page(v)["here"][:4]):
            got = draughts.start(v, one["id"], bool(n % 2))
            self.assertEqual(len(got["steps"]), 1 - n % 2)
            v.draughts["game"]["level"] = 1
            for go in range(200):
                game = draughts.page(v)["game"]
                self.assertNotIn("{", game["said"])
                if game["over"]:
                    break
                self.assertTrue(game["up"])
                draughts.play(v, game["turn"], draughts.choose(game["board"], True, 3, random.Random(go)))
                v = Village.from_dict(json.loads(v.dumps()))
            beaten += game["over"] == "bottom"
            self.assertEqual(sum(v.draughts["slate"][one["id"]]), 1)
            draughts.stop(v)
        self.assertGreaterEqual(beaten, 3)
        self.assertEqual(draughts.tally(v), (beaten, True))
        self.assertEqual(len([e for e in v.chronicle if "at draughts" in e["text"]]), 1)

    def test_nonsense(self):
        v = Village(8, date(2027, 6, 5), warm_up=0)
        v.run(12 * 60)
        for who, first in (("friend", 1), ("friend", None), ("p999", True), (None, True), (["friend"], True)):
            with self.assertRaises(ValueError):
                draughts.start(v, who, first)
        with self.assertRaises(ValueError):
            draughts.play(v, 0, [21, 17])
        draughts.start(v, "friend", True)
        for turn, path in ((1, [21, 17]), (True, [21, 17]), (0, None), (0, []), (0, [21]), (0, [21, 13]), (0, [21, "17"]), (0, [21, 17.0]), (0, [8, 12])):
            with self.assertRaises(ValueError):
                draughts.play(v, turn, path)
        with self.assertRaises(ValueError):
            draughts.take_back(v, 0)
        draughts.play(v, 0, draughts.page(v)["game"]["moves"][0])
        self.assertFalse(draughts.page(v)["game"]["up"])
        draughts.take_back(v, 1)
        self.assertEqual(draughts.page(v)["game"]["board"], draughts.START)


class TheSurpriseParty(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(20)

    def test_how_it_goes_round(self):
        tells = [[], [2], [3], [0], []]                                          # 1 tells 2, who tells 3, who can't be trusted
        self.assertEqual(surprise.spread(tells, [1], set(), 2), ({1, 2, 3}, [[[1, 2]], [[2, 3]]]))
        self.assertIn(0, surprise.spread(tells, [1], set(), 3)[0])               # one evening more, and it's out
        self.assertEqual(surprise.spread(tells, [1], {1}, 3), ({1}, []))
        self.assertEqual(surprise.fewest(tells, 2), [([1, 4], []), ([1, 4], [4])])
        self.assertEqual({len(told) for told, _ in surprise.fewest(tells, 3)}, {3})

    def test_every_party_can_be_done(self):
        for seed in (1, 2, 5, 8):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            v.run(20)
            for n in range(9):
                surprise.start(v)
                now = v.surprise["now"]
                self.assertEqual(len(now["guests"]), surprise.SIZES[min(n, 7)])
                self.assertNotIn(now["x"], now["guests"])
                told, promised = now["way"]
                self.assertTrue(2 <= len(told) == now["best"] <= 4, now)
                got = surprise.tell(v, told, promised)
                self.assertTrue(got["well"])
                self.assertNotIn("{", got["said"])
                surprise.stop(v)
            self.assertEqual(surprise.tally(v), (9, True))
            self.assertEqual(len(set(v.surprise["last"])), 9)                    # nobody gets two while somebody hasn't had one

    def test_getting_it_wrong(self):
        surprise.start(self.v)
        now = self.v.surprise["now"]
        everybody = list(range(1, len(now["guests"]) + 1))
        got = surprise.tell(self.v, everybody, [])
        self.assertFalse(got["well"])
        self.assertIn(0, now["tells"][got["by"]])
        got = surprise.tell(self.v, everybody[:1], everybody[:1])
        self.assertEqual((got["well"], got["missed"]), (False, everybody[1:]))
        self.assertTrue(surprise.tell(self.v, everybody, everybody)["well"])     # it's one way of doing it
        self.assertEqual(surprise.tally(self.v), (1, False))
        self.assertEqual(self.v.surprise["neat"], 0)
        with self.assertRaises(ValueError):
            surprise.tell(self.v, [1], [])                                       # it's been

    def test_nonsense(self):
        for told in ([1], None):
            with self.assertRaises(ValueError):
                surprise.tell(self.v, told, [])
        surprise.start(self.v)
        for told, promised in ((None, []), ([], []), ([0], []), ([1, 1], []), ([True], []), ([99], []), (["1"], []), ([1], [2]), ([1], None), ([[1]], [])):
            with self.assertRaises(ValueError):
                surprise.tell(self.v, told, promised)
        self.assertEqual(self.v.surprise["now"]["tries"], 0)

    def test_advice_does_not_count(self):
        surprise.start(self.v)
        self.assertIn("conversation", surprise.ask(self.v))
        surprise.tell(self.v, *self.v.surprise["now"]["way"])
        self.assertEqual((self.v.surprise["parties"], self.v.surprise["neat"]), (1, 0))

    def test_looking_and_keeping(self):
        surprise.page(self.v), surprise.tally(self.v)
        self.assertIsNone(self.v.surprise)
        surprise.start(self.v)
        before = json.loads(self.v.dumps())
        again = Village.from_dict(before)
        self.assertEqual(surprise.page(again), surprise.page(self.v))
        again.people[again.surprise["now"]["guests"][0]].alive = False           # if somebody's gone, so has the party
        self.assertIsNone(surprise.page(again)["now"])
        surprise.start(again)
        self.assertIsNotNone(surprise.page(again)["now"])


class ThePigAtHome(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 6, 5), warm_up=0)
        self.v.run(9 * 60)

    def find(self):
        for y in range(pig.HIGH):
            for x in range(pig.LONG):
                got = pig.scratch(self.v, x, y)
                if got["done"]:
                    return got
        self.fail("she hasn't got an itch")

    def test_nonsense(self):
        for x, y in ((None, 0), (True, 0), ("1", 0), (-1, 0), (pig.LONG, 0), (0, pig.HIGH), (1.0, 1)):
            with self.assertRaises(ValueError):
                pig.scratch(self.v, x, y)
        for food in (None, "brick", ["apple"], 3):
            with self.assertRaises(ValueError):
                pig.feed(self.v, food)
        self.assertIsNone(self.v.sty)

    def test_getting_warmer(self):
        itch = pig._itch(self.v)
        self.assertIn(itch, pig.ITCHES)
        for y in range(pig.HIGH):
            for x in range(pig.LONG):
                if (x, y) != itch:
                    near = abs(x - itch[0]) + abs(y - itch[1]) == 1
                    self.assertEqual(pig.scratch(self.v, x, y)["heat"] == "warm", near)
        self.assertTrue(pig.scratch(self.v, *itch)["done"])

    def test_every_day_until_she_knows_you(self):
        for n in range(pig.KNOWS):
            self.assertFalse(pig.page(self.v)["sty"]["done"])
            self.assertEqual(pig.page(self.v)["sty"]["knows"], False)
            self.find()
            self.assertTrue(pig.page(self.v)["sty"]["done"])
            pig.scratch(self.v, 1, 1)
            self.assertEqual(self.v.sty["times"], n + 1)                         # only once a day
            self.v = Village.from_dict(json.loads(self.v.dumps()))
            self.v.run(24 * 60)
        self.assertTrue(pig.page(self.v)["sty"]["knows"])
        self.assertEqual(len([e for e in self.v.chronicle if "made a friend" in e["text"]]), 1)

    def test_her_opinions(self):
        likes = pig._likes(self.v)
        self.assertEqual((sorted(likes.values())[0], sorted(likes.values())[1], sorted(likes.values())[-1]), (0, 1, 4))
        self.assertTrue(set(likes.values()) <= set(range(len(pig.EATS))))
        for food in list(pig.FOOD)[:pig.FULL]:
            self.assertNotIn("{", pig.feed(self.v, food)["note"])
        with self.assertRaises(ValueError):
            pig.feed(self.v, "apple")
        self.v.run(24 * 60)
        pig.feed(self.v, "hat")
        self.assertEqual(len(self.v.sty["liked"]), pig.FULL + 1)

    def test_not_when_she_is_out(self):
        v = Village(3, pig.first(3, 2027), warm_up=1)
        v.run(7 * 60 + 1)
        with self.assertRaises(ValueError):
            pig.scratch(v, 1, 1)
        with self.assertRaises(ValueError):
            pig.feed(v, "apple")

    def test_every_other_village_has_been_played(self):
        self.assertEqual(set(sport.ABOUT), set(words.RIVALS))


class ThePrizePig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(3, pig.first(3, 2027), warm_up=3)
        cls.v.run(7 * 60 + 1)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_twice_a_year(self):
        for seed in range(20):
            spring, autumn = pig.escapes(seed, 2027)
            self.assertTrue(date(2027, 4, 6) <= spring <= date(2027, 5, 18) and date(2027, 9, 8) <= autumn <= date(2027, 10, 8))

    def test_the_trail(self):
        for seed in range(1, 9):
            v = Village(seed, date(2027, 4, 20), warm_up=0)
            pig._go(v)
            now, seen = pig.current(v), pig.on_the_map(v)
            self.assertEqual(tuple(now["trail"][0]), tuple(v.map.places["farm"]["door"]))
            self.assertTrue(all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(now["trail"], now["trail"][1:])))
            self.assertTrue(all(v.map.get(*at) in pig.COST for at in now["trail"]))
            self.assertGreater(len(seen["trail"]), 15)
            self.assertFalse([1 for x, y, _, _ in seen["trail"] if v.map.get(x, y) in "#="])
            self.assertEqual(len(pig._hiding_places(v, random.Random(1))), len(pig.SPOTS))

    def test_every_field_can_be_done(self):
        for seed in range(30):
            dice = random.Random(seed)
            for _, low, high in pig.FIELDS:
                field = pig.make_field(dice, low, high)
                ways, at, eaten = pig.shortest(field), field["start"], []
                self.assertTrue(low <= len(ways) == field["best"] <= high)
                for way in ways:
                    path, why = pig.run(field, at, eaten, way)
                    at = path[-1]
                    eaten = eaten + [at] if why == "cabbage" else eaten
                self.assertEqual((why, at), ("gate", field["gate"]))

    def test_getting_her_home(self):
        v = self.copy()
        before = v.dumps()
        page = pig.page(v)
        self.assertEqual((page["found"], page["field"], len(page["clues"])), (False, None, 3))
        self.assertTrue([s for _, s in today.everything(v) if s["page"] == "pig"])
        self.assertEqual(v.dumps(), before)
        right = pig.current(v)["spot"]
        wrong = next(s for s in pig.SPOTS if s != right)
        self.assertFalse(pig.look(v, wrong)["found"])
        self.assertTrue(next(s for s in pig.page(v)["spots"] if s["key"] == wrong)["looked"])
        with self.assertRaises(ValueError):
            pig.shoo(v, "left")
        self.assertTrue(pig.look(v, right)["found"])
        v = Village.from_dict(json.loads(v.dumps()))
        for _ in range(60):
            advice = pig.ask(v)["note"]
            got = pig.shoo(v, next(w for w in pig.WAYS if f"her {w}”" in advice))
            if got["home"]:
                break
        past = pig.page(v)["past"][0]
        self.assertEqual((pig.current(v), past["yours"], past["shoos"]), (None, True, past["best"]))
        v.run(DAY)
        self.assertEqual(len(pig.page(v)["past"]), 1)

    def test_the_farmer_remembers(self):
        v = self.copy()
        now = pig.current(v)
        pig.look(v, now["spot"])
        now["field"], now["at"] = 2, now["fields"][2]["start"]
        you = next(p for p in v.living() if p.job != "farmer" and v.is_adult(p))
        v.you = dict(id=you.id)
        for way in pig.shortest(now["fields"][2]):
            pig.shoo(v, way)
        farmer = next(p for p in v.living() if p.job == "farmer")
        self.assertIn("brought the pig home", json.dumps(v.dumps()))
        self.assertGreater(farmer.relations[you.id], self.v.people[farmer.id].relations.get(you.id, 0))

    def test_she_comes_home_for_tea(self):
        v = self.copy()
        v.run(10 * 60)
        self.assertFalse(pig.on_the_map(v)["out"])
        self.assertFalse(pig.page(v)["past"][0]["yours"])

    def test_wandering_about_a_field(self):
        v = self.copy()
        now = pig.current(v)
        pig.look(v, now["spot"])
        dice, field = random.Random(1), now["fields"][0]
        for _ in range(200):
            if now["field"]:
                break
            pig.shoo(v, dice.choice(list(pig.WAYS)))
            if not now["field"]:
                x, y = now["at"]
                self.assertNotEqual(field["rows"][y][x], "T")
                if pig.shortest(field, now["at"], now["eaten"]) is None:
                    self.assertIn("points back", pig.ask(v)["note"])
                    pig.again(v)
                    self.assertEqual((now["at"], now["eaten"]), (field["start"], []))

    def test_things_that_are_not_allowed(self):
        v = self.copy()
        for spot in (None, "", "moon", 3, ["wood"]):
            with self.assertRaises(ValueError):
                pig.look(v, spot)
        pig.look(v, pig.current(v)["spot"])
        with self.assertRaises(ValueError):
            pig.look(v, pig.current(v)["spot"])
        for way in (None, "sideways", 1, ["left"]):
            with self.assertRaises(ValueError):
                pig.shoo(v, way)
        quiet = Village(3, date(2027, 7, 12), warm_up=1)
        for wrong in (lambda: pig.look(quiet, "wood"), lambda: pig.shoo(quiet, "left"), lambda: pig.again(quiet), lambda: pig.ask(quiet)):
            with self.assertRaises(ValueError):
                wrong()

    def test_founding_a_village_on_the_day(self):
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", new=True, seed=3, day=date(2027, 6, 1))
            server.new_village(keeper, dict(date="2027-04-01", hour=7.1, pig=True))
            self.assertTrue(pig.on_the_map(keeper.village)["out"])


class TheBakeOff(unittest.TestCase):
    """A recipe with something spilt on it, and six people's idea of what it said."""

    def setUp(self):
        self.v = Village(3, date(2027, 10, 4), warm_up=1)
        self.v.run(8 * 60)
        self.now = bakeoff.current(self.v)

    def ids(self, *palates):
        return [next(t["who"] for t in self.now["tasters"] if t["palate"] == p) for p in palates]

    def test_it_is_once_a_year_and_never_clashes(self):
        for year in range(2025, 2045):
            days = [d for d in (date(year, 1, 1) + timedelta(days=n) for n in range(365)) if almanac.is_baking_day(d)]
            self.assertEqual(len(days), 1)
            self.assertEqual([e["key"] for e in almanac.events_on(days[0]) if e["place"] == "hall"], ["bakeoff"])

    def test_the_stain_gives_nothing_away(self):
        page = bakeoff.page(self.v)
        self.assertEqual(sorted(c["state"] for c in page["card"]), ["clear", "clear", "gone", "gone", "gone", "smudged"])
        self.assertNotIn("right", page)
        for c in page["card"]:
            if c["state"] == "gone":
                self.assertFalse(any(ch.isdigit() for ch in c["text"]))
        self.assertIn(self.now["right"][self.now["maybe"][0]], self.now["maybe"][1])

    def test_the_bowl_never_starts_out_right(self):
        for seed in range(150):
            self.v.seed, self.v.baking = seed, None
            bakeoff._begin(self.v, date(2027, 10, 9))
            self.assertNotEqual(bakeoff.page(self.v)["start"], bakeoff.current(self.v)["right"])
            low, high = bakeoff.current(self.v)["maybe"][1]
            self.assertTrue(1 <= low < high <= 5)

    def test_nobody_tells_a_lie(self):
        right, dice = self.now["right"], random.Random(1)
        for _ in range(300):
            mix = {k: dice.randint(1, 5) for k in bakeoff.KEYS}
            good = [k for k in bakeoff.KEYS if mix[k] == right[k]]
            if len(good) == 6:
                continue
            count = bakeoff._says(self.now, mix, "count", dice)
            self.assertTrue(count.lower().startswith(words.NUMBERS[len(good)] + " of" if good else "not one"), count)
            nice = bakeoff._says(self.now, mix, "right", dice)
            self.assertTrue(any(bakeoff._thing(self.now, k) in nice for k in good) if good else nice == bakeoff.KIND, nice)
            self.assertEqual({x["key"] for x in bakeoff.looks(self.now, mix)}, {k for k in mix if abs(mix[k] - right[k]) > 1})
            for palate in bakeoff.PALATES:
                self.assertNotRegex(bakeoff._says(self.now, mix, palate, dice), "[{}]|the (eggs|caraway seeds) is |much (eggs|caraway)" if palate in ("wrong", "right") else "[{}]")
        for palate in bakeoff.PALATES:
            self.assertEqual(bakeoff._says(self.now, right, palate, dice), bakeoff.PERFECT)

    def test_four_practice_cakes_and_no_more(self):
        two = self.ids("count", "wrong")
        for _ in range(bakeoff.PRACTICE):
            bakeoff.bake(self.v, dict(self.now["right"]), two)
        with self.assertRaises(ValueError):
            bakeoff.bake(self.v, dict(self.now["right"]), two)
        json.dumps(bakeoff.page(self.v))

    def test_nonsense_does_not_go_in_the_oven(self):
        good, two = dict(self.now["right"]), self.ids("count", "wrong")
        for mix in (None, [], {}, dict(good, eggs=0), dict(good, eggs=6), dict(good, eggs=True), dict(good, eggs="2"), dict(good, gravel=1)):
            with self.assertRaises(ValueError):
                bakeoff.enter(self.v, mix)
        for who in (None, [], two[:1], [two[0], two[0]], two + two, [two[0], "nobody"], [two[0], [1]]):
            with self.assertRaises(ValueError):
                bakeoff.bake(self.v, good, who)
        self.assertEqual((self.now["tries"], self.now["entry"]), ([], None))

    def test_the_right_cake_wins(self):
        bakeoff.enter(self.v, dict(self.now["right"]))
        self.v = Village.from_dict(json.loads(json.dumps(self.v.to_dict())))
        self.v.run(bakeoff.current(self.v)["day"] * DAY + 14 * 60 + 30 - self.v.minute)
        self.assertFalse(bakeoff.is_open(self.v))
        with self.assertRaises(ValueError):
            bakeoff.enter(self.v, dict(self.now["right"]))
        self.v.run(DAY)
        page = bakeoff.page(self.v)
        self.assertEqual((page["on"], page["past"][0]["place"], page["past"][0]["table"][0]["score"]), (False, 1, 30))
        self.assertEqual(page["day"], "Saturday 14 October 2028")
        self.assertTrue(all(c["state"] == "clear" for c in page["past"][0]["card"]))

    def test_it_goes_on_without_you(self):
        self.v.run(6 * DAY)
        past = bakeoff.page(self.v)["past"][0]
        self.assertEqual((past["place"], len(past["table"])), (0, 5))


class TheTreasureMap(unittest.TestCase):
    """Five strips of paper, a door, some paces and a spade."""
    WHOLE = [[i, False] for i in range(5)]

    def setUp(self):
        self.v = Village(3, date(2027, 6, 3), warm_up=3)
        self.now = treasure.current(self.v)

    def follow(self, now):
        """Do what the map says, from the words alone."""
        start = next(d for d, text in treasure.DOORS.items() if text in now["text"])
        x, y = self.v.map.places[start]["door"]
        size = 0.5 if "two of my paces" in now["text"] else 2 if "is two of anybody" in now["text"] else 1
        ways = {text: way for way, both in treasure.SAID.items() for text in both}
        found = re.findall(r"(\w+) paces? (" + "|".join(sorted(ways, key=len, reverse=True)) + ")", now["text"])
        self.assertEqual(len(found), 4, now["text"])
        for many, text in found:
            n = (int(many) if many.isdigit() else words.NUMBERS.index(many)) * size
            self.assertEqual(n, int(n))
            x, y = x + treasure.WAYS[ways[text]][0] * int(n), y + treasure.WAYS[ways[text]][1] * int(n)
        return [x, y]

    def test_the_words_always_lead_to_the_treasure(self):
        for seed in range(25):
            self.v.seed, self.v.treasure = seed, None
            for _ in range(4):
                treasure._find(self.v)
                now = treasure.current(self.v)
                self.assertEqual(self.follow(now), now["spot"])
                self.assertTrue(treasure._land(self.v, *now["spot"]))
                self.assertNotEqual(now["strips"], self.WHOLE)

    def test_the_page_does_not_give_it_away(self):
        page = treasure.page(self.v)
        self.assertFalse({"spot", "start", "item"} & set(page))
        self.assertNotIn("spot", treasure.on_the_map(self.v))

    def test_it_has_to_be_mended_first(self):
        with self.assertRaises(ValueError):
            treasure.dig(self.v, *self.now["spot"])
        for strips in (None, [], self.WHOLE[:4], self.WHOLE[::-1], [[i, True] for i in range(5)], [[i, 0] for i in range(5)], [[float(i), False] for i in range(5)]):
            with self.assertRaises(ValueError):
                treasure.mend(self.v, strips)
        self.assertFalse(self.now["mended"])

    def test_digging_it_up(self):
        treasure.mend(self.v, self.WHOLE)
        self.v = Village.from_dict(json.loads(json.dumps(self.v.to_dict())))
        found, said = treasure.dig(self.v, *treasure.current(self.v)["spot"])
        self.assertTrue(found, said)
        self.assertIsNone(treasure.current(self.v))
        self.assertEqual(self.v.museum["shelf"][-1]["name"], treasure.page(self.v)["past"][0]["name"])
        self.v.run((treasure.AGAIN + 1) * DAY)
        self.assertEqual(treasure.current(self.v)["n"], 1)
        self.assertRegex(treasure.current(self.v)["text"], "legs|small")

    def test_four_holes_a_day_and_none_in_the_road(self):
        treasure.mend(self.v, self.WHOLE)
        for x, y in ((None, 3), (3, "4"), (True, 3), (3.0, 3), (-1, 3), (900, 3)):
            with self.assertRaises(ValueError):
                treasure.dig(self.v, x, y)
        seen = set()
        for y, row in enumerate(self.v.map.rows()):
            for x, ground in enumerate(row):
                if ground != "." and ground not in seen:
                    seen.add(ground)
                    with self.assertRaises(ValueError):
                        treasure.dig(self.v, x, y)
        self.assertEqual(seen, set(treasure.REFUSED))
        grass = [(x, y) for y, row in enumerate(self.v.map.rows()) for x, g in enumerate(row) if g == "." and [x, y] != self.now["spot"]]
        for x, y in grass[:treasure.HOLES]:
            self.assertFalse(treasure.dig(self.v, x, y)[0])
        with self.assertRaises(ValueError):
            treasure.dig(self.v, *grass[50])
        self.v.run(DAY)
        with self.assertRaises(ValueError):
            treasure.dig(self.v, *grass[0])
        self.assertFalse(treasure.dig(self.v, *grass[50])[0])


class TheFlood(unittest.TestCase):
    """Three lanes, and exactly enough sandbags."""

    def setUp(self):
        self.v = Village(3, flood.day_for(3, 2027), warm_up=0)
        self.v.run(9 * 60)
        self.lanes = flood.current(self.v)["lanes"]

    def test_it_is_a_weekday_in_november(self):
        for seed in range(60):
            day = flood.day_for(seed, 2025 + seed % 9)
            self.assertEqual((day.month, day.weekday() < 5), (11, True))

    def test_every_lane_can_be_saved_and_not_with_fewer(self):
        for seed in range(25):
            for bags in flood.BAGS:
                rows, answer = flood.lane(random.Random(f"{seed} {bags}"), bags)
                self.assertEqual(len(answer), bags)
                self.assertTrue(all(rows[y][x] == "." for x, y in answer))
                homes = {(x, y) for y, row in enumerate(rows) for x, k in enumerate(row) if k == "H"}
                self.assertEqual(len(homes), flood.HOMES)
                self.assertFalse(homes & set(flood.spread(rows, {tuple(a) for a in answer})))
                self.assertLessEqual(homes, set(flood.spread(rows, set())))
                if bags == 3 and seed < 6:                      # the slow way, to be sure of the quick one
                    grass = [(x, y) for y, row in enumerate(rows) for x, k in enumerate(row) if k == "."]
                    self.assertTrue(all(homes & set(flood.spread(rows, set(two))) for two in itertools.combinations(grass, 2)))

    def test_a_bucket_is_only_a_bucket(self):
        got = flood.lay(self.v, 0, [])
        self.assertEqual((got["held"], got["wet"]), (False, 3))
        self.assertTrue(flood.lay(self.v, 0, self.lanes[0]["answer"])["held"])
        with self.assertRaises(ValueError):
            flood.lay(self.v, 0, [])

    def test_doing_as_you_are_told_works(self):
        bags = []
        for _ in range(self.lanes[2]["bags"]):
            bags.append(flood.ask(self.v, 2, bags))
        with self.assertRaises(ValueError):
            flood.ask(self.v, 2, bags)
        self.assertTrue(flood.lay(self.v, 2, bags)["held"])

    def test_sandbags_that_are_not_sandbags(self):
        x, y = self.lanes[0]["answer"][0]
        house = next([a, b] for b, row in enumerate(self.lanes[0]["rows"]) for a, k in enumerate(row) if k == "H")
        for bags in (None, "bags", [[x]], [[x, y], [x, y]], [[x, y, 1]], [[True, y]], [[float(x), y]], [[-1, 0]], [[99, 0]], [house], [[x, y]] * 9):
            with self.assertRaises(ValueError):
                flood.lay(self.v, 0, bags)
        for n in (None, -1, 3, True, "0"):
            with self.assertRaises(ValueError):
                flood.lay(self.v, n, [])

    def test_the_water_comes_and_goes(self):
        flood.lay(self.v, 1, self.lanes[1]["answer"])
        self.v = Village.from_dict(json.loads(json.dumps(self.v.to_dict())))
        before = flood.level(self.v)
        self.v.run(8 * 60)
        self.assertFalse(flood.is_open(self.v))
        self.assertGreater(flood.level(self.v), before)
        with self.assertRaises(ValueError):
            flood.lay(self.v, 0, [])
        page = flood.page(self.v)
        self.assertEqual((page["past"][0]["dry"], page["past"][0]["wet"]), (3, 6))
        self.assertNotIn("answer", page["lanes"][0])
        self.v.run(DAY)
        self.assertEqual((flood.level(self.v), flood.page(self.v)["on"]), (0, False))


class SportsDay(unittest.TestCase):
    """Three races, a tape, and somebody with a thumb on an egg."""

    def setUp(self):
        self.v = Village(8, date(2027, 6, 10), warm_up=0)
        self.v.run(14 * 60 - self.v.minute % DAY)
        self.races = sportsday.current(self.v)["races"]

    def test_it_is_one_school_day_a_year(self):
        for year in range(2025, 2040):
            days = [d for d in (date(year, 5, 25) + timedelta(days=n) for n in range(40)) if any(e["key"] == "sportsday" for e in almanac.events_on(d))]
            self.assertEqual([(d.month, d.weekday()) for d in days], [(6, 3)])
            self.assertTrue(self.v._school_is_open(days[0]))

    def test_everybody_who_is_running_is_there(self):
        for race in self.races:
            self.assertEqual(len(set(race["order"])), 5)
            for i in race["order"]:
                self.assertEqual(self.v.people[i].place, "green")

    def test_the_races_make_sense_in_any_village(self):
        for seed in range(12):
            v = Village(seed, date(2027, 6, 10), warm_up=0)
            v.run(14 * 60 - v.minute % DAY)
            for race in sportsday.current(v)["races"]:
                times = sorted(r["time"] for r in race["runners"])
                self.assertEqual([r["id"] for r in sorted(race["runners"], key=lambda r: r["time"])], race["order"])
                self.assertTrue(all(b - a > 0.1 for a, b in zip(times, times[1:])))
                self.assertIn(race["cheat"], race["order"] + [""])
            self.assertFalse({r["id"] for r in sportsday.current(v)["races"][2]["runners"]} & {r["id"] for r in sportsday.current(v)["races"][0]["runners"]})

    def test_one_of_the_crowd_can_be_trusted(self):
        for n, race in enumerate(self.races):
            fair = sportsday.page(self.v)["races"][n]["crowd"][0]
            for i in race["order"][:2]:
                self.assertIn(self.v.people[i].first, fair["text"])
            self.assertEqual("somebody" in fair["text"], bool(race["cheat"]))

    def test_marks(self):
        for n, race in enumerate(self.races):
            wrong = next(i for i in race["order"] if i != race["cheat"])
            sportsday.call(self.v, n, race["order"][0], race["cheat"] if n else wrong)
        self.assertEqual([r["called"]["marks"] for r in self.races], [1, 2, 2])
        self.v = Village.from_dict(json.loads(json.dumps(self.v.to_dict())))
        self.v.run(2 * 60)
        past = sportsday.page(self.v)["past"][0]
        self.assertEqual((past["marks"], past["called"]), (5, 3))
        self.assertNotIn(self.races[2]["cheat"], [past["table"][2]["id"]])

    def test_things_that_nobody_could_have_seen(self):
        a, cheat = self.races[0]["order"][0], self.races[0]["cheat"]
        for n, first, who in ((1, a, cheat), (-1, a, cheat), (True, a, cheat), (0, "nobody", cheat), (0, None, cheat), (0, a, "p999"), (0, a, None), (0, [a], cheat)):
            with self.assertRaises(ValueError):
                sportsday.call(self.v, n, first, who)
        sportsday.call(self.v, 0, a, cheat)
        with self.assertRaises(ValueError):
            sportsday.call(self.v, 0, a, cheat)

    def test_it_goes_on_without_you(self):
        self.v.run(2 * 60)
        self.assertEqual(sportsday.page(self.v)["past"][0]["called"], 0)
        with self.assertRaises(ValueError):
            sportsday.call(self.v, 0, self.races[0]["order"][0], "")


class TheJumbleSale(unittest.TestCase):
    """A table, a tin, and everything that anybody was ever given."""

    def sale(self, seed=5):
        v = Village(seed, date(2027, 4, 24), warm_up=0)
        v.run(14 * 60 + 5 - v.minute % DAY)
        return v, jumble.current(v)

    def through(self, v, now, careful=True, sell=False):
        while now["turn"] < len(now["queue"]):
            if now["asking"] == "vase":
                jumble.vase(v, sell)
                continue
            who = now["queue"][now["turn"]]
            jumble.serve(v, [t["id"] for t in now["things"] if careful and t["giver"] == who["who"] and not t["gone"]])
            if now["asking"] not in (None, "vase"):
                jumble.price(v, who["most"])

    def test_it_is_the_last_saturday_in_april(self):
        for year in range(2025, 2040):
            days = [d for d in (date(year, 4, 1) + timedelta(days=n) for n in range(40)) if any(e["key"] == "jumble" for e in almanac.events_on(d))]
            self.assertEqual([(d.month, d.weekday()) for d in days], [(4, 5)])
            self.assertEqual((days[0] + timedelta(days=7)).month, 5)

    def test_every_present_can_be_worked_out(self):
        for seed in range(10):
            v, now = self.sale(seed)
            coming = [q["who"] for q in now["queue"] if q["who"]]
            self.assertEqual(len({v.people[i].hobby for i in coming}), len(coming))
            for t in now["things"]:
                if t["giver"]:
                    self.assertIn(t["giver"], coming)
                    self.assertNotEqual(t["giver"], t["owner"])
                    self.assertIn(t["name"], [name for name, _ in jumble.GIVEN[v.people[t["giver"]].hobby]])
            for i in coming:
                self.assertLessEqual(sum(t["giver"] == i for t in now["things"]), jumble.UNDER)

    def test_the_browser_is_not_told_who_gave_what(self):
        v, now = self.sale()
        for t in jumble.page(v)["things"]:
            self.assertEqual(set(t), {"id", "name", "drawing", "label", "gone"})

    def test_a_careful_afternoon_hurts_nobody(self):
        for seed in range(6):
            v, now = self.sale(seed)
            self.through(v, now)
            self.assertEqual(now["hurt"], [])
            self.assertEqual(now["raised"], sum(q["most"] for q in now["queue"] if q["who"]))

    def test_a_careless_one_does(self):
        v, now = self.sale()
        self.through(v, now, careful=False)
        self.assertTrue(now["hurt"])
        for i in now["hurt"]:
            self.assertTrue([t for t in now["things"] if t["giver"] == i and t["gone"] == "seen"])

    def test_asking_too_much(self):
        v, now = self.sale(11)
        while now["queue"][now["turn"]]["most"] == 250 or now["asking"] == "vase":
            if now["asking"] == "vase":
                jumble.vase(v, True)
                continue
            jumble.serve(v, [t["id"] for t in now["things"] if t["giver"] == now["queue"][now["turn"]]["who"] and not t["gone"]])
            jumble.price(v, 250)
        turn, raised = now["turn"], now["raised"]
        jumble.serve(v, [t["id"] for t in now["things"] if t["giver"] == now["queue"][turn]["who"] and not t["gone"]])
        jumble.price(v, 250)
        self.assertEqual((now["turn"], now["raised"]), (turn + 1, raised))

    def test_the_vase(self):
        for fortune in (True, False):
            for sell in (True, False):
                v, now = self.sale()
                now["fortune"] = fortune
                about = jumble.page(v)
                self.assertNotIn("fortune", about)
                self.through(v, now, sell=sell)
                v = Village.from_dict(json.loads(json.dumps(v.to_dict())))
                v.run(2 * 60)
                past = jumble.page(v)["past"][0]
                self.assertEqual((past["vase"], past["fortune"]), ("sold" if sell else "kept", fortune))
                line = next(l["text"] for l in v.chronicle if l["text"].startswith("The jumble sale raised"))
                self.assertEqual("museum" in line, fortune and not sell)
                self.assertEqual("shop window" in line, fortune and sell)

    def test_things_that_are_not_done_at_a_jumble_sale(self):
        v, now = self.sale()
        for bad in (None, "1", [99], [True], [0, 0], [0, 1, 2], [[0]], {}):
            with self.assertRaises(ValueError):
                jumble.serve(v, bad)
        for wrong in (lambda: jumble.price(v, 100), lambda: jumble.vase(v, True)):
            with self.assertRaises(ValueError):
                wrong()
        self.assertEqual(now["turn"], 0)
        jumble.serve(v, [t["id"] for t in now["things"] if t["giver"] == now["queue"][0]["who"]])
        for bad in (None, 0, -100, 86000, "100", True, 100.0):
            with self.assertRaises(ValueError):
                jumble.price(v, bad)
        with self.assertRaises(ValueError):
            jumble.serve(v, [])

    def test_it_goes_on_without_you(self):
        v, now = self.sale()
        v.run(2 * 60)
        self.assertFalse(jumble.page(v)["past"][0]["minded"])
        with self.assertRaises(ValueError):
            jumble.serve(v, [])


class TheBounds(unittest.TestCase):
    """The edge of the parish, which is only written down in the fields."""

    def morning(self, seed=5):
        v = Village(seed, date(2027, 5, 6), warm_up=0)
        v.run(10 * 60 + 5 - v.minute % DAY)
        return v, bounds.current(v)

    def test_it_is_on_ascension_day(self):
        for year in range(2025, 2040):
            days = [d for d in (date(year, 4, 1) + timedelta(days=n) for n in range(90)) if any(e["key"] == "bounds" for e in almanac.events_on(d))]
            self.assertEqual([(d - almanac.easter(year)).days for d in days], [39])
            self.assertEqual(days[0].weekday(), 3)

    def test_there_is_always_exactly_one_answer(self):
        for seed in range(60):
            made = bounds.make(random.Random(seed))
            ours = set(made["ours"])
            self.assertTrue(bounds.whole(ours))
            self.assertIn(made["church"], ours)
            self.assertNotIn(made["cow"], ours)
            self.assertEqual(bounds.answers(made["known"], {made["church"]: 1, made["cow"]: 0}), [ours])
            for i, known in enumerate(made["known"]):
                if known is not None:
                    self.assertEqual(bounds.sides(ours, i), known)

    def test_what_counts_as_a_parish(self):
        self.assertFalse(bounds.whole(set()))
        self.assertTrue(bounds.whole({0}))
        self.assertTrue(bounds.whole(set(range(36))))
        self.assertFalse(bounds.whole({0, 35}))
        self.assertFalse(bounds.whole({0, 7}))                                  # only touching at a corner
        self.assertFalse(bounds.whole({7, 8, 9, 13, 15, 19, 20, 21}))           # a hole in the middle

    def test_the_answer_is_a_secret_until_you_have_it(self):
        v, now = self.morning()
        self.assertIsNone(bounds.page(v)["ours"])
        bounds.walk(v, now["ours"])
        self.assertEqual(bounds.page(v)["ours"], now["ours"])

    def test_walking_the_wrong_way(self):
        v, now = self.morning()
        for wrong in ([], [now["cow"]], list(range(36)), [i for i in now["ours"] if i != now["church"]], [now["church"]], [36], [-1], [True], [0, 0], None, "0", [[0]], [0.0]):
            with self.assertRaises(ValueError):
                bounds.walk(v, wrong)
        with self.assertRaises(ValueError):
            bounds.ditch(v, "keep")
        self.assertFalse(now["done"])

    def test_old_people_are_always_right(self):
        v, now = self.morning()
        mine = {now["church"]}
        for n in range(bounds.HELP):
            bounds.ask(v, sorted(mine))
            told = now["told"][-1]
            self.assertEqual(told["ours"], told["field"] in now["ours"])
            self.assertNotEqual(told["field"] in mine, told["ours"])
            mine ^= {told["field"]}
            self.assertTrue(all(1900 < int(year) < 2027 for year in re.findall(r"[0-9]{4}", told["text"])))
        with self.assertRaises(ValueError):
            bounds.ask(v, sorted(mine))
        v, now = self.morning()
        with self.assertRaises(ValueError):
            bounds.ask(v, now["ours"])

    def test_the_ditch(self):
        for answer in bounds.DITCH:
            v, now = self.morning()
            bounds.walk(v, now["ours"])
            for bad in ("", "sell", None, ["keep"]):
                with self.assertRaises(ValueError):
                    bounds.ditch(v, bad)
            bounds.ditch(v, answer)
            with self.assertRaises(ValueError):
                bounds.ditch(v, answer)
            v = Village.from_dict(json.loads(json.dumps(v.to_dict())))
            v.run(3 * 60)
            line = next(l["text"] for l in v.chronicle if l["text"].startswith("The bounds of the parish"))
            self.assertIn("ditch", line)
            self.assertNotRegex(line, "[{}]")
            self.assertTrue(bounds.page(v)["past"][0]["done"])

    def test_it_goes_on_without_you(self):
        v, now = self.morning()
        v.run(60)
        self.assertTrue(all(v.people[i].place == "field" for i in now["walkers"]))
        v.run(3 * 60)
        self.assertFalse(bounds.page(v)["past"][0]["done"])


class ScarecrowWeek(unittest.TestCase):
    """Six scarecrows, and somebody who is not one."""

    def week(self, seed=5, day=date(2027, 8, 9)):
        v = Village(seed, day, warm_up=0)
        v.run(9 * 60 - v.minute % DAY)
        return v, straw.current(v)

    def test_which_week_it_is(self):
        for year in range(2025, 2040):
            days = [d for d in (date(year, 7, 20) + timedelta(days=n) for n in range(50)) if straw.is_week(d)]
            self.assertEqual([d.weekday() for d in days], [0, 1, 2, 3, 4, 5])
            self.assertTrue(8 <= days[0].day <= 14 and days[0].month == 8)

    def test_everybody_can_be_recognised(self):
        for seed in range(10):
            v, now = self.week(seed)
            self.assertEqual(sum(not f["like"] for f in now["figures"]), 1)
            self.assertEqual(len({tuple(f["at"]) for f in now["figures"]}), 7)
            for f in now["figures"]:
                self.assertEqual(len(set(f["choices"])), straw.CHOICES)
                fits = [i for i in f["choices"] if straw._looks(v.people[i]) == (f["coat"], f["hat"], f["holds"])]
                self.assertEqual(fits, [f["like"]] if f["like"] else [])
                self.assertNotEqual(f["like"], f["maker"] or None)

    def test_the_crows_know(self):
        v, now = self.week()
        for f, shown in zip(now["figures"], straw.page(v)["figures"]):
            self.assertEqual(shown["roost"], bool(f["like"]))
            self.assertNotIn("like", shown)
            self.assertNotIn("maker", shown)

    def test_guessing(self):
        v, now = self.week()
        for n, f in enumerate(now["figures"]):
            straw.guess(v, n, f["choices"][0])
            self.assertTrue(now["said"])
            with self.assertRaises(ValueError):
                straw.guess(v, n, f["choices"][1])
        right = sum(f["guess"] == f["like"] for f in now["figures"])
        v = Village.from_dict(json.loads(json.dumps(v.to_dict())))
        v.run(6 * DAY)
        self.assertEqual((straw.page(v)["past"][0]["right"], straw.page(v)["past"][0]["found"]), (right, False))
        self.assertIn("walked home", straw.page(v)["past"][0]["text"])

    def test_saying_good_morning(self):
        v, now = self.week()
        stranger = next(n for n, f in enumerate(now["figures"]) if not f["like"])
        for n in range(7):
            straw.speak(v, n)
            self.assertEqual(now["rival"] in now["said"], n == stranger)
        self.assertEqual(len(straw.on_the_map(v)), 6)
        with self.assertRaises(ValueError):
            straw.speak(v, 0)
        v.run(6 * DAY)
        self.assertTrue(straw.page(v)["past"][0]["found"])

    def test_a_good_likeness_wins(self):
        v, now = self.week()
        p = next(p for p in v.living() if v.is_adult(p) and p.hobby in straw.HOLDING)
        straw.build(v, "turnip", p.coat, p.hat, p.hobby, straw.TITLES[0])
        self.assertEqual(now["mine"]["score"], 3)
        with self.assertRaises(ValueError):
            straw.build(v, "turnip", p.coat, p.hat, p.hobby, straw.TITLES[0])
        self.assertEqual(len(straw.on_the_map(v)), 8)
        v.run(6 * DAY)
        self.assertTrue(straw.page(v)["past"][0]["won"])
        self.assertEqual(straw.on_the_map(v), [])

    def test_things_that_you_cannot_do_with_straw(self):
        v, now = self.week()
        good = ["turnip", "red", "a flat cap", "fishing", straw.TITLES[0]]
        for n in range(5):
            for bad in ("", "a crown", None, ["red"], 3):
                with self.assertRaises(ValueError):
                    straw.build(v, *(good[:n] + [bad] + good[n + 1:]))
        for bad in (-1, 7, True, "0", None):
            with self.assertRaises(ValueError):
                straw.guess(v, bad, now["figures"][0]["choices"][0])
            with self.assertRaises(ValueError):
                straw.speak(v, bad)
        for bad in ("", "p999", None, ["p1"]):
            with self.assertRaises(ValueError):
                straw.guess(v, 0, bad)

    def test_they_come_once_a_year_and_go_away_again(self):
        v, now = self.week(day=date(2027, 8, 12))
        self.assertTrue(now)
        v.run(2 * DAY + 4 * 60)
        self.assertIsNone(straw.current(v))
        v.run(2 * DAY)
        self.assertIsNone(straw.current(v))
        self.assertEqual(len(straw.page(v)["past"]), 1)


class TheYearAhead(unittest.TestCase):
    """The cards on the noticeboard for whatever only happens once a year."""

    def test_everything_is_coming_round_again(self):
        v = Village(3, date(2026, 11, 18), warm_up=0)
        coming = yearahead.coming(v)
        self.assertEqual({c["key"] for c in coming}, set(yearahead.DAYS) | set(yearahead.VAGUE) | {"bestkept", "scarecrows", "lambs", "valentines", "resolutions"})
        self.assertEqual([c["away"] for c in coming], sorted(c["away"] for c in coming))
        dates = {c["key"]: c["date"] for c in coming}
        self.assertEqual(dates["football"], "Saturday 26 December")
        self.assertEqual(dates["scarecrows"], "Monday 9 August")
        self.assertEqual(dates["flood"], "One day in November")

    def test_today_and_tomorrow(self):
        for day, minute, said in ((date(2026, 12, 28), 600, "Tomorrow"), (date(2026, 12, 29), 600, "Today"), (date(2026, 12, 29), 22 * 60, "29 December 2027")):
            v = Village(3, day, warm_up=0)
            v.run(minute - v.minute % DAY)
            self.assertEqual(next(c["date"] for c in yearahead.coming(v) if c["key"] == "panto"), said)
        v = Village(3, date(2027, 8, 11), warm_up=0)
        self.assertEqual(yearahead.coming(v)[0]["date"], "This week")

    def test_every_card_is_on_the_board_and_every_page_exists(self):
        with open(os.path.join(os.path.dirname(slumber.__file__), "web", "board.js"), encoding="utf-8") as file:
            board = file.read()
        annual = board[board.index("const ANNUALS"):board.index("const noticed")]
        for card in yearahead.coming(Village(3, date(2026, 11, 18), warm_up=0)):
            self.assertIn(f'["{card["key"]}", ', annual)


    def test_a_wasted_journey(self):
        v = Village(3, date(2026, 11, 17), warm_up=2)       # a Tuesday
        seen = set()
        for _ in range(24 * 3):
            before = v.dumps()
            shut = yearahead.shut(v)
            self.assertEqual(before, v.dumps())
            for key, look in dict(marsh=marsh.page, walling=walling.page, sheep=sheep.page, dominoes=dominoes.page, darts=darts.page).items():
                self.assertEqual(key in shut, bool(look(v)["why"]), (key, v.minute % DAY))
            self.assertEqual("desk" in shut, not desk.page(v)["open"])
            seen |= {(key, key in shut) for key in ("hideseek", "marsh", "walling", "sheep", "dominoes", "darts", "stars", "counter", "bells", "desk", "crib")}
            v.run(60)
        self.assertEqual(len(seen), 22)                     # each of them is open at some time, and shut at another
        with open(os.path.join(os.path.dirname(slumber.__file__), "web", "board.js"), encoding="utf-8") as file:
            board = file.read()
        first = json.loads(re.search(r"const FIRST = (\[.*?\]);", board).group(1))
        for key in {key for key, _ in seen} | set(first):
            self.assertIn(f'    ["{key}", ', board)


class WhatPeopleSay(unittest.TestCase):
    """The second half of the line in the news."""

    def test_every_remark_can_be_said(self):
        lines = remarks.BAD + remarks.GOOD + remarks.SEEN_BAD + remarks.SEEN_GOOD + [line for pair in remarks.OWN.values() for line in pair]
        self.assertEqual(len(set(lines)), len(lines))
        for line in lines:
            said = line.format(a="Mabel", b="Norris")
            self.assertNotRegex(said, "[{}]")
            self.assertRegex(said, "[.!?”]$")
        for line in remarks.BAD + remarks.GOOD + [line for pair in remarks.OWN.values() for line in pair]:
            self.assertNotIn("{b}", line)

    def test_they_take_turns(self):
        v = Village(3, date(2026, 11, 18), warm_up=0)
        for lines in (remarks.BAD, remarks.GOOD, remarks.SEEN_BAD, remarks.SEEN_GOOD):
            self.assertEqual({remarks._turn(v, "test", lines, n) for n in range(100, 100 + len(lines))}, set(lines))

    def test_the_truth_still_comes_first(self):
        v = Village(3, date(2026, 11, 18))
        lines = [l for l in v.chronicle if l["kind"] == "incident"]
        self.assertTrue(any(l["text"].count(".") > 1 for l in lines))
        texts = [gossip.wording(v.people, s["versions"][0]) + "." for s in v.stories]
        for text in texts:
            text = text[0].upper() + text[1:]
            self.assertTrue(any(l["text"].startswith(text) for l in lines) or len(v.chronicle) >= 60)


class AskingTheWay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2026, 11, 18), warm_up=1)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    def test_everybody_can_be_got_there(self):
        for seed in range(1, 9):
            v = Village(seed, date(2026, 9, 1), warm_up=0)
            net = asking.lanes(v)
            self.assertEqual(set(net.places), {k for k, p in v.map.places.items() if p["kind"] in asking.KINDS})
            for day in range(12):
                three = asking.drivers(v, day)
                self.assertEqual((len(three), len({d["target"] for d in three}), three[0]["quirk"], three[0]["hole"]), (3, 3, "none", None))
                for d in three:
                    self.assertTrue(2 <= len(d["way"]) <= 3)
                    self.assertTrue(all(1 <= n <= asking.FURTHEST for n, _ in d["way"]))
                    went = asking.drive(net, d["start"], d["way"], d["quirk"], d["target"], d["hole"])
                    self.assertEqual((went["what"], went["where"]), ("there", d["target"]))
                    squares = went["path"]
                    for a, b in zip(squares, squares[1:]):
                        self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
                    self.assertTrue(all(v.map.get(*s) in ("#", "=", ",") for s in squares))
                    self.assertNotIn([*net.squares(*d["hole"], 1)[-1]] if d["hole"] else None, squares)

    def test_left_is_the_drivers_left(self):
        self.assertEqual([asking._side(road, way, "left") for road in ("high", "west") for way in (1, -1)], [-1, 1, 1, -1])
        program = [(2, "left"), (1, "right")]
        self.assertEqual(asking._as_heard(program, "none"), program)
        self.assertEqual(asking._as_heard(program, "mirror"), [(2, "right"), (1, "left")])
        self.assertEqual(asking._as_heard(program, "late"), [(3, "left"), (2, "right")])
        self.assertEqual(asking._as_heard(program, "backwards"), [(1, "right"), (2, "left")])
        for quirk in asking.QUIRKS:
            self.assertEqual(asking._as_heard(asking._as_said([(3, "left"), (2, "right")], quirk), quirk), [(3, "left"), (2, "right")])

    def test_a_good_day(self):
        v = self.copy()
        before = v.dumps()
        self.assertEqual(asking.page(v), asking.page(self.copy()))
        self.assertTrue(asking.on_the_map(v) and today.suggestions(v))
        self.assertEqual(v.dumps(), before)
        self.assertNotIn("way", asking.page(v)["driver"])
        for d in asking.drivers(v):
            self.assertEqual(asking.page(v)["driver"]["memory"], len(d["way"]))
            self.assertEqual(asking.tell(v, [list(step) for step in d["way"]])["went"]["what"], "there")
        page = asking.page(v)
        self.assertEqual((page["found"], page["first"], page["lost"], page["ended"], "driver" in page), (3, 3, 0, [1, 1, 1], False))
        self.assertIn("all three of them got there first time", v.chronicle[-1]["text"])
        self.assertIsNone(asking.on_the_map(v))
        with self.assertRaises(ValueError):
            asking.tell(v, [[1, "left"]])
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(DAY)
        page = asking.page(v)
        self.assertEqual((page["n"], page["found"], page["driver"]["memory"]), (0, 3, 2))

    def test_a_bad_day(self):
        v = self.copy()
        for n in range(asking.DRIVERS):
            d, net = asking.drivers(v)[n], asking.lanes(v)
            wrong = next([[a, b]] for a in range(1, 9) for b in ("left", "right") if asking.drive(net, d["start"], [(a, b)], d["quirk"], d["target"], d["hole"])["what"] != "there")
            for go in range(asking.GOES):
                self.assertEqual(asking.page(v)["goes"], asking.GOES - go)
                self.assertNotEqual(asking.tell(v, wrong)["went"]["what"], "there")
        self.assertEqual((asking.page(v)["found"], asking.page(v)["lost"]), (0, 3))
        self.assertIn("formed a club", v.chronicle[-1]["text"])

    def test_every_ending_can_be_said(self):
        d = dict(asking.drivers(self.v)[0])
        ends = [(what, where) for what in ("there", "wrong") for where in asking.lanes(self.v).places] + [("hole", "")] + [("end", road + way) for road in ("high", "west", "east", "back") for way in "+-"]
        for what, where in ends:
            for squares in range(6):
                self.assertNotRegex(asking._ending(self.v, d, dict(what=what, where=where, path=[0] * squares)), "[{}]")

    def test_nonsense(self):
        v = self.copy()
        for bad in (None, [], {}, "left", [["1", "left"]], [[True, "left"]], [[1.0, "left"]], [[0, "left"]], [[9, "left"]], [[1, "up"]], [[1, None]], [[1]], [1], [[1, "left"]] * 4):
            with self.assertRaises(ValueError):
                asking.tell(v, bad)
        v.run(8 * 60)
        self.assertNotIn("driver", asking.page(v))
        with self.assertRaises(ValueError):
            asking.tell(v, [[1, "left"]])


class TheGapInTheWall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(5, date(2026, 11, 18), warm_up=1)
        cls.v.run((10 * 60 - cls.v.minute) % DAY)

    def copy(self):
        return Village.from_dict(json.loads(self.v.dumps()))

    @staticmethod
    def solution(v):
        """The stones go back in the order that they came out, which is known to whoever took them out."""
        stones, tops, layers = walling._tiling(random.Random(f"wall {v.seed} {v.minute // DAY}")), [0] * walling.WIDE, []
        heap, used = walling.heap(v), set()
        for w, h in stones:
            low = min(tops)
            x = tops.index(low)
            which = next(i for i, s in enumerate(heap) if s == [w, h] and i not in used)
            used.add(which)
            layers.append([which, x])
            for i in range(x, x + w):
                tops[i] += h
        return layers

    @staticmethod
    def rough(v):
        """Whatever fits, as far to the left as it will go."""
        heap, tops, layers = walling.heap(v), [0] * walling.WIDE, []
        for i, (w, h) in enumerate(heap):
            x = next((x for x in range(walling.WIDE - w + 1) if len(set(tops[x:x + w])) == 1 and tops[x] + h <= walling.HIGH), None)
            if x is not None:
                layers.append([i, x])
                tops[x:x + w] = [tops[x] + h] * w
        return layers

    def test_every_heap_goes_back(self):
        for day in range(40):
            v = self.copy()
            v.minute += day * DAY
            grid = walling.lay(walling.heap(v), self.solution(v))
            self.assertEqual((sum(row.count(-1) for row in grid), walling.cracks(grid)), (0, []))
            self.assertLessEqual(len(walling.heap(v)), walling.MOST)

    def test_a_crack(self):
        wide, high = walling.WIDE, walling.HIGH
        self.assertEqual(walling.cracks([[x // 6 for x in range(wide)] for _ in range(high)]), [[6, 0, high]])
        bonded = [[y * 100 + (x + 2 * (y % 2)) // 4 for x in range(wide)] for y in range(high)]
        self.assertEqual(walling.cracks(bonded), [])
        empty = [[-1] * wide for _ in range(high)]
        self.assertEqual(walling.cracks(empty), [])

    def test_a_good_wall(self):
        v = self.copy()
        before = v.dumps()
        page = walling.page(v)
        self.assertTrue(walling.is_open(v) and not page["done"] and not page["why"])
        self.assertEqual(v.dumps(), before)
        walling.build(v, self.solution(v))
        page = walling.page(v)
        self.assertEqual((page["result"]["how"], page["result"]["cracks"], page["result"]["rubble"], page["standing"], page["perfect"]), ("perfect", 0, 0, 1, 1))
        with self.assertRaises(ValueError):
            walling.build(v, self.solution(v))
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(DAY)
        self.assertEqual((walling.on_the_map(v), walling.page(v)["fell"], walling.page(v)["done"]), (1, 0, False))
        self.assertTrue(any("Far Field" in l["text"] and l["text"] in walling.STOOD for l in v.chronicle))

    def test_a_bad_wall_comes_down(self):
        v = self.copy()
        while True:
            layers = self.rough(v)
            grid = walling.lay(walling.heap(v), layers)
            if len(walling.cracks(grid)) > walling.SOUND or sum(row.count(-1) for row in grid) > walling.LOOSE:
                break
            v.minute += DAY
        walling.build(v, layers)
        self.assertEqual((walling.page(v)["result"]["how"], walling.on_the_map(v)), ("poor", 1))
        v.run(DAY)
        self.assertEqual((walling.on_the_map(v), walling.page(v)["fell"], walling.page(v)["built"]), (0, 1, 1))
        self.assertTrue(any("sheep" in l["text"] and l["kind"] == "village" for l in v.chronicle))
        v.run(DAY)
        self.assertEqual(walling.page(v)["fell"], 1)

    def test_nonsense(self):
        v = self.copy()
        for bad in (None, [], {}, "wall", [None], [[0]], [["0", 0]], [[True, 0]], [[0, 1.0]], [[-1, 0]], [[99, 0]], [[0, -1]], [[0, walling.WIDE]], [[0, 0], [0, 4]], [[0, 0], [1, 1]], [[0, 0]]):
            with self.assertRaises(ValueError):
                walling.build(v, bad)
        self.assertIsNone(v.walling)
        v.run(12 * 60)
        self.assertTrue(walling.page(v)["why"])
        with self.assertRaises(ValueError):
            walling.build(v, self.solution(v))


class TheEditorsDesk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(3, date(2026, 9, 7))
        while v.today().weekday() != 3 or v.minute % DAY < 10 * 60:
            v.run(60)
        cls.saved = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def picks(self, places=(0, 1, 2), head="Goose at large"):
        return [[desk._week(self.v)[i]["id"], f"{head} {i}"] for i in places]

    def test_when_it_is_open(self):
        v = self.v
        self.assertTrue(desk.is_open(v))
        self.assertIn("desk", [t["page"] for _, t in today.everything(v)])
        before = v.dumps()
        page = desk.page(v)
        self.assertEqual(before, v.dumps())
        self.assertTrue(3 <= len(page["stories"]) <= desk.MOST)
        for story in page["stories"]:
            self.assertTrue(story["heads"] and all(0 < len(h) <= desk.LONGEST for h in story["heads"]))
        v.run(2 * DAY)
        self.assertEqual(v.today().weekday(), 5)
        self.assertFalse(desk.is_open(v))
        self.assertNotIn("stories", desk.page(v))
        self.assertIsNone(v.papers[-1]["sales"])             # nobody sat at the desk
        with self.assertRaises(ValueError):
            desk.send(v, [], "green")

    def test_it_is_what_comes_out(self):
        v = self.v
        chosen = [l["text"] for l in (desk._week(v)[i] for i in (2, 0, 1))]
        desk.send(v, self.picks((0, 1, 2)), "green")
        desk.send(v, self.picks((2, 0, 1), "  the   goose "), "pond")       # and a change of mind
        self.assertTrue(desk.page(v)["sent"])
        self.assertNotIn("desk", [t["page"] for _, t in today.everything(v)])
        self.v = v = Village.from_dict(json.loads(v.dumps()))
        v.run(2 * DAY)
        paper = v.papers[-1]
        self.assertEqual([a["text"] for a in paper["articles"][:3]], chosen)
        self.assertEqual([a["head"] for a in paper["articles"][:3]], ["THE GOOSE 2", "THE GOOSE 0", "THE GOOSE 1"])
        self.assertEqual(len({a["text"] for a in paper["articles"]}), len(paper["articles"]))
        self.assertEqual(paper["photo"], "pond")
        sales, page = paper["sales"], desk.page(v)
        self.assertTrue(0 <= sales["cat"] <= sales["most"] and 0 <= sales["sold"] <= sales["most"])
        self.assertEqual((page["issues"], page["best"], page["beaten"]), (1, sales["sold"], int(sales["sold"] > sales["cat"])))
        self.assertTrue(sales["said"])
        v.run(7 * DAY)
        self.assertIsNone(v.papers[-1]["sales"])             # the next one is not theirs

    def test_people_buy_three_if_they_are_in_it(self):
        v = self.v
        reader = desk._readers(v)[0]
        line = dict(id=0, t=v.minute, kind="tea", text="Tea.", weight=4, who=[reader.id])
        sold = dict(zip([p.id for p in desk._readers(v)], desk.sales(v, [line], 1)([0])))
        self.assertEqual(sold[reader.id], desk.OWN_COPIES)

    def test_a_front_page_that_makes_no_sense(self):
        v, good = self.v, self.picks()
        first = good[0][0]
        for bad in (None, {}, "front", [], good[:2], good + [good[0]], [good[0], good[0], good[1]], good[:2] + [None], good[:2] + [[first + 0.5, "A"]], good[:2] + [[True, "A"]], good[:2] + [[-1, "A"]], good[:2] + [["1", "A"]],
                    good[:2] + [[good[2][0], ""]], good[:2] + [[good[2][0], "   "]], good[:2] + [[good[2][0], 7]], good[:2] + [[good[2][0], "A\nB"]], good[:2] + [[good[2][0], "A" * (desk.LONGEST + 1)]]):
            with self.assertRaises(ValueError, msg=bad):
                desk.send(v, bad, "green")
        for bad in (None, 3, [], "moon", "__class__"):
            with self.assertRaises(ValueError, msg=bad):
                desk.send(v, good, bad)
        self.assertIsNone(v.desk)


class TheSheepdog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = Village(4, date(2026, 6, 3), warm_up=2).dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))
        self.v.run((11 * 60 - self.v.minute) % DAY)

    def test_the_field(self):
        v = self.v
        before = v.dumps()
        self.assertEqual(len(set(sheep.flock(v))), sheep.FLOCK)
        names, fields = sheep.flock(v), []
        for _ in range(12):
            f = sheep.field(v)
            fields.append(f)
            self.assertEqual(f, sheep.field(v))
            self.assertEqual((len(f["flock"]), len(f["trees"])), (sheep.FLOCK, 3))
            for x, y in f["flock"]:
                self.assertTrue(all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b, r in f["trees"]))
            v.minute += DAY
        v.minute -= 12 * DAY
        self.assertGreater(len({f["pen"] for f in fields}), 4)
        self.assertEqual(names, sheep.flock(v))
        page = sheep.page(v)
        self.assertEqual(page["why"], "")
        self.assertEqual(before, v.dumps())
        script = (Path(server.__file__).parent / "web" / "sheepdog.js").read_text(encoding="utf-8")
        self.assertIn(f"wide: {sheep.WIDE}, high: {sheep.HIGH}", script)          # they have to agree about the size of the field

    def test_how_you_got_on(self):
        v = self.v
        self.assertIn("sheep", [t["page"] for _, t in today.everything(v)])
        self.assertEqual(sheep.finish(v, 0, 120)["rosette"], "")
        self.assertNotIn("sheep", [t["page"] for _, t in today.everything(v)])
        sheep.finish(v, 5, 120)
        self.assertEqual(sheep.finish(v, 7, 100)["rosette"], "yellow")
        self.assertEqual(sheep.page(v)["rosettes"], dict(yellow=1))
        self.assertTrue(sheep.finish(v, 7, 40)["record"])
        self.assertFalse(sheep.finish(v, 7, 90)["record"])
        sheep.finish(v, 2, 120)
        page = sheep.page(v)
        self.assertEqual((page["best"], page["seconds"], page["record"], page["goes"], page["days"]), (7, 40, 40, 6, 1))
        self.assertEqual({k: n for k, n in page["rosettes"].items() if n}, dict(red=1))        # one a day
        self.assertEqual(len([l for l in v.chronicle if "seconds" in l["text"] and "sheep" in l["text"]]), 1)
        self.v = v = Village.from_dict(json.loads(v.dumps()))
        v.run(DAY)
        page = sheep.page(v)
        self.assertEqual((page["best"], page["goes"], page["record"]), (0, 0, 40))

    def test_everything_they_say(self):
        for penned in range(sheep.FLOCK + 1):
            for _ in range(12):
                said = sheep.finish(self.v, penned, 60)["said"]
                self.assertRegex(said, r"^[A-Z][^{}]*[.]$")

    def test_what_does_not_count(self):
        v = self.v
        for penned, seconds in ((8, 50), (-1, 50), (7, 0), (7, 121), (7.0, 50), (True, 50), ("7", 50), (None, None), (7, [50])):
            with self.assertRaises(ValueError, msg=(penned, seconds)):
                sheep.finish(v, penned, seconds)
        self.assertIsNone(v.sheep)
        v.run(12 * 60)
        self.assertTrue(sheep.page(v)["why"])
        with self.assertRaises(ValueError):
            sheep.finish(v, 7, 50)


class TheDartboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(3, date(2026, 9, 8), warm_up=2)
        while not dominoes.here(v) or darts._stolen(v) or v.minute % DAY < 19 * 60:
            v.run(10)
        cls.saved = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def test_what_a_dart_is_worth(self):
        self.assertEqual(sorted(darts.ROUND), list(range(1, 21)))
        for (x, y), found in {(0, 0): (50, "the bull"), (0, -14): (25, "25"), (0, -103): (60, "treble 20"), (0, -165): (40, "double top"), (0, -135): (20, "20"), (135, 0): (6, "6"), (0, 135): (3, "3"), (-135, 0): (11, "11"),
                              (0, -172): (0, "nothing"), (30, -130): (1, "1"), (-30, -130): (5, "5")}.items():
            self.assertEqual(darts.score(x, y), found, (x, y))
        for number in darts.ROUND:
            self.assertEqual(darts.score(*darts.spot(number, 165))[0], number * 2)

    def play(self, v, wide, seed):
        """A whole game, by somebody who knows what to aim for."""
        dice, somebody = random.Random(seed), next(p for p in v.living() if v.is_adult(p) and p.hobby != "darts" and not {"dreamy", "daring", "tidy"} & set(p.traits))
        darts.start(v)
        while True:
            game = darts.page(v)["game"]
            if game["done"]:
                return game
            x, y = darts._aim(somebody, game["left"][0] - sum(d[3] for d in game["hand"]))
            said = darts.throw(v, game["n"], round(dice.gauss(x, wide)), round(dice.gauss(y, wide)))["said"]
            self.assertRegex(said, r"^[A-Z0-9\u201c][^{}]*[.!?\u201d]$")
            self.assertTrue(all(0 <= n <= darts.START for n in darts.page(v)["game"]["left"]))

    def test_whole_games(self):
        v, won = self.v, []
        for seed in range(24):
            game = self.play(v, 8 if seed % 2 else 45, seed)
            won.append(game["won"])
            if game["won"]:
                self.assertEqual(game["left"][0 if game["won"] == "you" else 1], 0)
        page = darts.page(v)
        self.assertIn("you", won)
        self.assertIn("them", won)
        self.assertEqual((page["won"], page["lost"]), (won.count("you"), won.count("them")))
        self.assertTrue(page["best"] >= 6)
        self.assertLessEqual(len([l for l in v.chronicle if "at darts, " in l["text"] or "darts to beat" in l["text"]]), 1)

    def test_going_bust(self):
        v = self.v
        darts.start(v)
        v.darts["game"]["left"][0] = 10
        said = darts.throw(v, 0, 0, -135)
        game = darts.page(v)["game"]
        self.assertEqual((game["left"][0], game["bust"][0], game["hand"], len(game["last"])), (10, True, [], 1))
        self.assertIn("10", said["yours"])
        self.assertTrue(game["theirs"])

    def test_it_keeps(self):
        v = self.v
        before = v.dumps()
        self.assertTrue(darts.page(v)["there"])
        self.assertEqual(before, v.dumps())
        darts.start(v)
        darts.throw(v, 0, 0, -135)
        self.assertEqual(darts.half(v)["said"], darts.HALVES[0])
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(DAY)
        game = darts.page(v)["game"]
        self.assertEqual((game["hand"][0][3], game["n"], game["halves"]), (20, 1, 1))
        for _ in range(4):
            darts.half(v)
        with self.assertRaises(ValueError):
            darts.half(v)
        with self.assertRaises(ValueError):
            darts.start(v)
        darts.stop(v)
        self.assertIsNone(darts.page(v)["game"])

    def test_no_dartboard(self):
        v = self.v
        darts.start(v)
        v.cases.append(dict(status="open", item="the pub's dartboard"))
        self.assertTrue(darts._stolen(v))
        with self.assertRaises(ValueError):
            darts.throw(v, 0, 0, 0)

    def test_what_does_not_count(self):
        v = self.v
        with self.assertRaises(ValueError):
            darts.throw(v, 0, 0, 0)
        with self.assertRaises(ValueError):
            darts.start(v, "nobody")
        darts.start(v)
        for bad in ((1, 0, 0), (None, 0, 0), (False, 0, 0), (0, 0.5, 0), (0, "0", 0), (0, None, 0), (0, True, 0), (0, 10 ** 6, 0), (0, [0], 0)):
            with self.assertRaises(ValueError, msg=bad):
                darts.throw(v, *bad)
        self.assertEqual(darts.page(v)["game"]["n"], 0)


class TheBeast(unittest.TestCase):
    """What was seen in the dark, and what was really there."""

    def village(self, days=6, seed=5):
        v = Village(seed, date(2026, 9, 20), warm_up=0)
        while not beast.current(v):
            v.run(10)
        v.run(days * DAY)
        return v

    def test_there_really_was_a_cat(self):
        v = Village(3, date(2026, 9, 20), warm_up=0)
        seen = 0
        for _ in range(24 * 144):
            v.run(10)
            now = beast.current(v)
            if now and len(now["seen"]) > seen:
                seen = len(now["seen"])
                last, cat = now["seen"][-1], v.cats[now["cat"]]
                self.assertTrue(v.is_dark())
                self.assertEqual(last["t"], v.minute)
                # It may have moved on by a few steps since then, in the same minute.
                self.assertLessEqual(abs(last["at"][0] - cat["x"]) + abs(last["at"][1] - cat["y"]), 4)
                who = v.people[last["who"]]
                self.assertLessEqual(abs(who.x - cat["x"]) + abs(who.y - cat["y"]), 13)
                self.assertEqual(last["mark"], beast.marks(v)[now["cat"]][last["part"]])
        self.assertGreaterEqual(seen, 4)
        self.assertIsNone(beast.current(v))
        self.assertEqual([p["year"] for p in v.beast["past"]], [2026])

    def test_no_two_cats_are_marked_the_same(self):
        for seed in range(20):
            v = Village(seed, date(2026, 6, 1), warm_up=0)
            found = beast.marks(v)
            self.assertEqual(len({tuple(m.values()) for m in found}), len(v.cats))
            self.assertEqual(found, beast.marks(v))

    def test_it_can_be_worked_out(self):
        v = self.village()
        shown = beast.page(v)
        self.assertIsNone(shown["cat"])
        fits = [n for n, c in enumerate(shown["cats"]) if all(c["marks"][s["part"]] == s["mark"] for s in shown["seen"])]
        self.assertEqual(fits, [v.beast["now"]["cat"]])
        self.assertGreater(shown["seen"][-1]["tall"], shown["seen"][0]["tall"])

    def test_every_mark_can_be_described(self):
        for answers in beast.MARKS.values():
            for mark in answers:
                self.assertEqual(len(beast.SAID[mark]), 3)
                self.assertIn(mark, beast.PLAIN)

    def test_one_cat_a_day(self):
        v = self.village()
        real = v.beast["now"]["cat"]
        wrong = [n for n in range(5) if n != real]
        for bad in (True, "0", 5, -1, None, 1.0):
            self.assertRaises(ValueError, beast.accuse, v, bad)
        self.assertIn("isn’t", beast.accuse(v, wrong[0]))
        self.assertRaises(ValueError, beast.accuse, v, real)
        self.assertRaises(ValueError, beast.decide, v, True)
        v.run(DAY)
        self.assertRaises(ValueError, beast.accuse, v, wrong[0])
        self.assertIn(v.cats[real]["name"], beast.accuse(v, real))
        self.assertRaises(ValueError, beast.accuse, v, real)
        self.assertEqual(beast.page(v)["cat"], real)

    def test_telling_and_not_telling(self):
        for tell, how in ((True, "told"), (False, "quiet")):
            v = self.village()
            name = v.cats[v.beast["now"]["cat"]]["name"]
            beast.accuse(v, v.beast["now"]["cat"])
            self.assertRaises(ValueError, beast.decide, v, "yes")
            beast.decide(v, tell)
            if tell:
                self.assertIsNone(beast.current(v))
                self.assertIn(name, v.chronicle[-1]["text"])
            else:
                self.assertRaises(ValueError, beast.decide, v, False)
                v.run(8 * DAY)
                self.assertFalse([l for l in v.chronicle if l["kind"] == "beast" and "turns out" in l["text"]])
            self.assertEqual(v.beast["past"][-1]["how"], how)
            self.assertEqual(Village.from_dict(json.loads(v.dumps())).beast, v.beast)

    def test_the_watch(self):
        said = []
        for seed in (3, 5, 8, 21):
            v = self.village(5, seed)
            said += [l["text"] for l in v.chronicle if l["kind"] == "beast" and "Beast Watch" in l["text"] or "sat out" in l["text"]]
            self.assertIn(v.beast["now"]["watch"]["place"], beast.WHERE)
        self.assertEqual(len(said), 4)

    def test_only_once_a_year_and_only_in_the_autumn(self):
        v = Village(5, date(2026, 6, 1), warm_up=0)
        v.run(3 * DAY)
        self.assertIsNone(v.beast)
        self.assertFalse(beast.page(v)["on"])
        self.assertIsNone(beast.on_the_map(v))
        v = self.village(11)
        v.run(20 * DAY)
        self.assertEqual(len(v.beast["past"]), 1)
        self.assertIsNone(beast.current(v))


class TheRaftRace(unittest.TestCase):
    """Whether it floats, and whether it gets there."""

    def village(self, seed=5):
        v = Village(seed, date(2027, 7, 27), warm_up=0)
        v.run(DAY)
        self.assertTrue(raft.is_open(v))
        return v

    def something(self, v):
        """A raft that will get there, from what is in the heap."""
        now, dice = raft.current(v), random.Random(1)
        two = now["hands"][:2]
        for _ in range(50):
            layout, seats = raft._throw_together(dice, now["pile"], [(0, *h[1:]) for h in two], 14)
            if raft.sail(layout, [(seats[i], *two[i][1:]) for i in (0, 1)])["time"]:
                return [list(one) for one in layout], [[two[i][0], seats[i]] for i in (0, 1)]
        self.fail("nothing in the heap floats")

    def test_the_water_holds_up_what_it_weighs(self):
        eight = [("bottles", at) for at in range(8)]                    # not that you could have eight of them
        crew = [(1, 60), (6, 60)]
        depth, lean = raft.settle(eight, crew)
        self.assertAlmostEqual(lean, 0, places=2)
        self.assertAlmostEqual(depth, (raft.DECK + 8 + 120) / (8 * 27), places=2)
        barrels = [("barrel", at) for at in range(8)]
        self.assertGreater(raft.settle(barrels, [(6, 60), (4, 60)])[1], .02)    # both at one end
        self.assertLess(raft.settle(barrels, [(1, 60), (3, 60)])[1], -.02)
        self.assertIsNone(raft.settle(eight, [(6, 60), (7, 60)]))               # and that turns over
        self.assertIsNone(raft.settle(eight[:4], crew))

    def test_some_things_let_the_water_in(self):
        crew = [(1, 60), (6, 60)]
        for kind, sinks in (("chest", True), ("barrel", False), ("bale", True)):
            made = [(kind, at) for at in range(8)]
            before, after = raft.settle(made, crew, 0), raft.settle(made, crew, 30)
            self.assertEqual(after is None or after[0] > before[0] + .01, sinks, kind)

    def test_somebody_falls_off(self):
        went = raft.sail([("pool", 0), ("pool", 3)], [(0, 80, 1.0), (7, 85, 1.0)])
        self.assertTrue(went["fell"])
        self.assertEqual(went, raft.sail([("pool", 0), ("pool", 3)], [(0, 80, 1.0), (7, 85, 1.0)]))

    def test_the_heap_can_always_be_done(self):
        for seed in range(8):
            v = self.village(seed)
            now = raft.current(v)
            self.assertEqual(len(set(now["pile"])), 8)
            everybody = [c[0] for r in now["rafts"] for c in r["crew"]] + [h[0] for h in now["hands"]]
            self.assertEqual(len(set(everybody)), 10)
            self.something(v)

    def test_what_is_not_a_raft(self):
        v = self.village()
        layout, crew = self.something(v)
        a, b = crew
        for bad_layout, bad_crew in ((None, crew), ("x", crew), ([["piano", 0]], crew), ([[layout[0][0], True]], crew), ([[layout[0][0], 9]], crew), ([[layout[0][0], -1]], crew), (layout + [layout[0]], crew),
                                     ([[k, 0] for k in raft.current(v)["pile"][:2]], crew), (layout, [a]), (layout, [a, a]), (layout, [a, [b[0], a[1]]]), (layout, [a, [b[0], 8]]), (layout, [a, ["nobody", 3]]), (layout, [a, [b[0], 2.0]]), ({}, {})):
            self.assertRaises(ValueError, raft.try_out, v, bad_layout, bad_crew)
        before = v.dumps()
        got = raft.try_out(v, layout, crew)
        self.assertEqual(before, v.dumps())
        self.assertLessEqual(len(got["log"]), 31)
        for name in (True, "0", 99, None):
            self.assertRaises(ValueError, raft.enter, v, layout, crew, name)
        self.assertIn("goes straight to the bottom", raft.try_out(v, [], crew)["said"])
        said = set()
        for kind in raft.JUNK:                       # nothing under one end, and everybody on it
            raft.current(v)["pile"] = list(raft.JUNK)
            said.add(raft.try_out(v, [["bath", 0], ["barrel", 2], [kind if kind not in ("bath", "barrel") else "tube", 3]], [[a[0], 7], [b[0], 6]])["said"][:13])
        self.assertIn("It turns over", said)

    def test_the_day(self):
        v = self.village()
        layout, crew = self.something(v)
        raft.enter(v, layout, crew, raft.current(v)["names"][1])
        self.assertIsNone(raft.on_the_map(v))
        while not raft.current(v)["result"]:
            v.run(10)
        self.assertEqual(v.today(), date(2027, 7, 31))
        self.assertEqual(len(raft.on_the_map(v)), 4)
        self.assertRaises(ValueError, raft.enter, v, layout, crew, raft.current(v)["names"][1])
        shown = raft.page(v)
        self.assertEqual(sorted(shown["race"]["order"]), [0, 1, 2, 3])
        self.assertIsNotNone(shown["race"]["rafts"][3]["time"])
        self.assertEqual(json.loads(json.dumps(shown)), json.loads(json.dumps(raft.page(Village.from_dict(json.loads(v.dumps()))))))
        v.run(100)
        self.assertEqual(len([l for l in v.chronicle if "raft race" in l["text"] and l["kind"] == "event"]), 1)
        self.assertIsNone(raft.on_the_map(v))
        self.assertEqual([p["year"] for p in v.raft["past"]], [2027])
        self.assertIn(v.raft["past"][0]["mine"], (1, 2, 3, 4))
        v.run(4 * DAY)
        self.assertIsNone(raft.current(v))
        self.assertFalse(raft.page(v)["on"])

    def test_it_is_not_the_cricket(self):
        for year in range(2026, 2036):
            days = [date(year, 7, n) for n in range(1, 32) if almanac.is_raft_day(date(year, 7, n))]
            self.assertEqual(days, [raft.race_day(year)])
            self.assertNotIn("sport", [e["key"] for e in almanac.events_on(days[0])])


class TheTune(unittest.TestCase):
    """It goes round, it goes wrong, and it can be followed back."""

    @classmethod
    def setUpClass(cls):
        v = Village(4, date(2027, 2, 28), warm_up=0)
        while not tune.current(v):
            v.run(60)
        v.run(5 * DAY)
        cls.saved = v.dumps()

    def village(self):
        return Village.from_dict(json.loads(self.saved))

    def test_it_only_goes_from_one_person_to_another(self):
        v = self.village()
        now = tune.current(v)
        self.assertGreater(len(now["sung"]), 5)
        for i, had in now["sung"].items():
            self.assertTrue(v.is_adult(v.people[i]))
            if i == now["first"]:
                self.assertEqual((had["source"], had["words"]), ("", [0] * 5))
                continue
            source = now["sung"][had["source"]]
            self.assertLess(source["t"], had["t"])
            self.assertLessEqual(tune.apart(source, had), 1)
            self.assertTrue(all(0 <= n <= tune.HIGHEST for n in had["notes"]) and len(had["notes"]) == tune.NOTES)
            while had["source"]:
                had = now["sung"][had["source"]]
            self.assertIs(had, now["sung"][now["first"]])

    def test_every_word_is_there(self):
        for song in tune.SONGS:
            self.assertEqual([len(set(slot)) for slot in song["slots"]], [5] * 5)
            for place in (3, 4):                    # commas stay in the same place, however it is misheard
                self.assertEqual(len({w.endswith(",") for w in song["slots"][place]}), 1)

    def test_asking(self):
        v = self.village()
        now = tune.current(v)
        for wrong in (None, 3, "nobody", [], {}, True):
            self.assertRaises(ValueError, tune.ask, v, wrong)
        before = v.dumps()
        shown = tune.page(v)
        self.assertEqual(before, v.dumps())
        self.assertIsNone(shown["tree"])
        self.assertNotIn("source", json.dumps(shown))       # that would be giving it away
        kinds = {}
        for i in sorted(now["sung"]):
            if i != now["first"]:
                self.assertEqual(tune.ask(v, i), "")
        for answer in tune.page(v)["answers"]:
            kinds[answer["kind"]] = kinds.get(answer["kind"], 0) + 1
            if answer["kind"] == "from":
                self.assertEqual(answer["source"], now["sung"][answer["who"]]["source"])
        self.assertEqual(set(kinds), {"from", "forgot"})
        self.assertIn("You have found out", tune.ask(v, now["first"]))
        self.assertRaises(ValueError, tune.ask, v, now["first"])
        self.assertEqual(len(tune.page(v)["tree"]), len(now["sung"]))
        self.assertEqual(sum("who started the tune" in l["text"] for l in v.chronicle), 1)

    def test_it_wears_off_and_comes_back_next_year(self):
        v = self.village()
        many = len(tune.current(v)["sung"])
        v.run(8 * DAY)
        self.assertIsNone(tune.current(v))
        self.assertEqual(tune.on_the_map(v), [])
        self.assertRaises(ValueError, tune.ask, v, "p1")
        self.assertEqual([p["year"] for p in v.tune["past"]], [2027])
        self.assertGreaterEqual(v.tune["past"][0]["many"], many)
        self.assertEqual(sum("worn off" in l["text"] for l in v.chronicle), 1)
        v.run(DAY)
        self.assertIsNone(tune.current(v))

    def test_a_village_that_never_had_one_gets_one(self):
        for year in (2026, 2028):
            v = Village(9, date(year, 3, 1), warm_up=0)
            v.run(9 * DAY)
            self.assertEqual(v.tune["year"], year)


class TheSeaside(unittest.TestCase):
    """Everybody goes, everybody comes back, and six of them are hard to find."""

    @classmethod
    def setUpClass(cls):
        v = Village(4, date(2026, 8, 31), warm_up=0)
        v.run(12 * 60 - v.minute % DAY)
        cls.saved = v.dumps()

    def village(self):
        return Village.from_dict(json.loads(self.saved))

    def test_the_day(self):
        for year in range(2026, 2036):
            days = [date(year, 8, n) for n in range(1, 32) if seaside.is_the_day(date(year, 8, n))]
            self.assertEqual(days, [seaside.the_day(year)])
            self.assertIn("seaside", [e["key"] for e in almanac.events_on(days[0])])

    def test_who_goes(self):
        v = self.village()
        today, out = v.today(), seaside.away(v)
        self.assertGreater(len(out), 10)
        for i in out:
            p = v.people[i]
            self.assertFalse(p.job == "farmer" or p.guest or p.you)
            if p.age(today) < 16:                                   # nobody small goes alone
                self.assertTrue(any(parent in out for parent in p.parents))
        for p in v.living():                                        # and nobody small is left behind
            if p.age(today) < 16 and any(parent in out for parent in p.parents):
                self.assertIn(p.id, out)

    def test_they_are_not_in_the_village(self):
        v = self.village()
        out = seaside.away(v)
        for _ in range(12):
            v.run(10)
            for t, a, b in v.chats[-6:]:
                if v.minute - t < 5:
                    self.assertEqual(a in out, b in out)
        self.assertEqual(seaside.on_the_map(v)["away"], sorted(out))
        v.run(7 * 60)
        self.assertEqual(seaside.away(v), frozenset())
        self.assertIsNotNone(seaside.current(v))

    def test_the_beach(self):
        for seed in range(6):
            dice = random.Random(seed)
            hobbies = dice.sample(list(seaside.DOING), 6)
            missing = [(dice.choice(list(words.COATS)), dice.choice(words.HATS), "tall", 40, n, seaside.DOING[h][0]) for n, h in enumerate(hobbies)]
            crowd, where = seaside._beach(dice, missing)
            self.assertGreaterEqual(len(crowd), seaside.SAND + seaside.SEA)
            for one, at in zip(missing, where):
                alike = [n for n, c in enumerate(crowd) if (c[2], c[3], c[7]) == (one[0], one[1], one[5])]
                self.assertEqual(alike, [at])                       # so that it is fair
                self.assertEqual(crowd[at][6], one[4])
            for x, y, *_, doing, _ in crowd:
                self.assertTrue(20 < x < seaside.WIDE - 20 and 180 < y < seaside.HIGH)
                self.assertEqual(y > seaside.SHORE, doing in seaside.IN_THE_SEA)
                self.assertFalse(any(abs(x - tx) < w / 2 and ty - h < y < ty for _, tx, ty, w, h in seaside.THINGS))

    def test_finding_them(self):
        v = self.village()
        now = seaside.current(v)
        self.assertEqual(set(seaside.DOING), set(words.HOBBIES))
        for wrong in (None, True, -1, 9999, "3", 1.0, [], {}):
            self.assertRaises(ValueError, seaside.find, v, wrong)
        before = v.dumps()
        self.assertTrue(all(m["at"] is None for m in seaside.page(v)["missing"]))
        self.assertEqual(before, v.dumps())
        stranger_at = next(n for n in range(len(now["crowd"])) if n not in [m["at"] for m in now["missing"]])
        self.assertIn(seaside.find(v, stranger_at), seaside.STRANGERS)
        for m in now["missing"]:
            said = seaside.find(v, m["at"])
            if m is not now["missing"][-1]:
                self.assertRaises(ValueError, seaside.find, v, m["at"])
        self.assertIn("that’s everybody", said)
        self.assertEqual(now["tries"], 7)
        self.assertRaises(ValueError, seaside.find, v, 0)
        v.run(7 * 60)
        self.assertEqual(sum("with everybody on it" in l["text"] for l in v.chronicle), 1)
        self.assertEqual((v.seaside["past"][0]["year"], v.seaside["past"][0]["lost"]), (2026, 0))
        v.run(3 * DAY)
        self.assertIsNone(seaside.current(v))
        self.assertRaises(ValueError, seaside.find, v, 0)

    def test_nobody_looked(self):
        v = self.village()
        v.run(7 * 60)
        self.assertEqual(sum("It had to wait for" in l["text"] for l in v.chronicle), 1)
        self.assertTrue(seaside.page(v)["home"])

    def test_everything_can_be_drawn(self):
        script = (Path(__file__).parent.parent / "slumber" / "web" / "seaside.js").read_text(encoding="utf-8")
        for doing in {d for d, _ in seaside.DOING.values()} | set(seaside.IDLE) | {t[0] for t in seaside.THINGS}:
            self.assertRegex(script, rf"\n    {doing}(\(\) {{|: me)")


class TheBigDays(unittest.TestCase):
    def test_none_of_them_has_been_forgotten(self):
        """Everything that happens once a year can be gone to straight away, and has a date."""
        web = Path(server.__file__).parent / "web"
        board = (web / "board.js").read_text(encoding="utf-8")
        cards = set(re.findall(r'\n  \["(\w+)", "', board[board.index("const ANNUALS"):board.index("const noticed")]))
        days = set(re.findall(r', "(\w+)"(?:, "\w+")?\],\n', (web / "bigdays.js").read_text(encoding="utf-8")))
        self.assertGreater(len(cards), 20)
        self.assertEqual(cards - days, set())
        self.assertEqual(cards, {one["key"] for one in yearahead.coming(Village(3, date(2027, 3, 1), warm_up=0))})


class TheyRememberYou(unittest.TestCase):
    """If you live here, people have opinions about what you did to them."""

    def live(self, seed, day, warm=1):
        v = Village(seed, day, warm_up=warm)
        return v, resident.move_in(v, MovingIn.FORM)

    def about(self, person, me):
        return [m[3] for m in person.memories if m[1] == me.id]

    def test_nobody_likes_being_accused(self):
        for lives_here in (True, False):
            v = Village(5, date(2027, 6, 14), warm_up=6)
            me = resident.move_in(v, MovingIn.FORM) if lives_here else None
            while not mystery.open_case(v):
                v.run(DAY)
            case = mystery.open_case(v)
            person = next(p for p in v.living() if v.is_adult(p) and p.id != case["culprit"] and not p.you and not p.guest)
            before = person.relations.get(me.id, 0) if me else 0
            count = len(person.memories)
            self.assertIs(mystery.accuse(v, person), False)
            if me:
                self.assertEqual(self.about(person, me)[-1:], [f"the time {me.first} accused {person.first} of taking {case['item']}"])
                self.assertLess(person.relations[me.id], before)
            else:
                self.assertEqual(len(person.memories), count)

    def test_they_have_only_noticed_once(self):
        v, me = self.live(5, date(2027, 6, 14))
        other = next(p for p in v.living() if v.is_adult(p) and not p.you)
        for _ in range(3):
            resident.noticed(v, other, 5, "{me} held the door for somebody")
        self.assertEqual(self.about(other, me), [f"the time {me.first} held the door for somebody"])
        before = len(me.memories)
        resident.noticed(v, me, 5, "{me} looked in the mirror")
        self.assertEqual(len(me.memories), before)

    def test_they_bring_it_up_and_only_once(self):
        v, me = self.live(5, date(2027, 6, 14))
        other = next(p for p in v.living() if v.is_adult(p) and not p.you)
        resident.noticed(v, other, 8, "{me} found the other glove")
        resident.noticed(v, other, -8, "{me} laughed at the hedge")
        self.assertEqual(resident._brought_up(v, me, other, 1), "")
        good, bad = resident._brought_up(v, me, other, 2), resident._brought_up(v, me, other, 0)
        self.assertIn("found the other glove", good)
        self.assertIn("laughed at the hedge", bad)
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(resident._brought_up(v, resident.you(v), v.people[other.id], 2), "")
        for line in words.FONDLY + words.DARKLY:
            self.assertRegex(line.format(first="Olive", what="the time it rained"), r"^[A-Z].*the time it rained.*\.$")

    def test_somebody_who_was_nearly_left_at_the_seaside(self):
        v, me = self.live(3, date(2027, 8, 30))
        v.run(12 * 60 - v.minute % DAY)
        now = seaside.current(v)
        lost = now["missing"][0]
        seaside.find(v, lost["at"])
        if lost["who"] != me.id:
            self.assertIn("on the beach", self.about(v.people[lost["who"]], me)[-1])

    def test_a_part_in_the_pantomime(self):
        v, me = self.live(4, date(2027, 12, 20), warm=25)
        show = v.show
        slot, old = next((s, v.people[i]) for s, i in show["cast"].items() if i != me.id)
        new = next(p for p in theatre._could_act(v) if p.id not in show["cast"].values() and not p.you)
        theatre.recast(v, slot, new)
        self.assertEqual(self.about(new, me), [])                     # you might still change your mind
        v.run(10 * DAY)
        self.assertTrue(show["done"])
        self.assertTrue(any("the part of" in m for m in self.about(new, me)) or show["cast"][slot] != new.id)
        self.assertTrue(any("gave away" in m for m in self.about(old, me)) or not old.alive)


class SmallFavours(unittest.TestCase):
    """People come to your door, and it matters to them what you do about it."""

    @classmethod
    def setUpClass(cls):
        cls.found, seed = {}, 1
        while len(cls.found) < len(favours.KINDS):
            v = Village(seed, date(2027, 5, 3), warm_up=1)
            resident.move_in(v, MovingIn.FORM)
            while not favours.current(v):
                v.run(20)
            cls.found.setdefault(favours.current(v)["kind"], v.dumps())
            seed += 1

    def asked(self, kind, yes=True):
        v = Village.from_dict(json.loads(self.found[kind]))
        now = favours.current(v)
        if yes:
            favours.answer(v, True)
        return v, now, resident.you(v), v.people[now["from"]]

    def about(self, person, me):
        return [m[3] for m in person.memories if m[1] == me.id]

    def until(self, v, ready, most=3 * DAY):
        for _ in range(most // 10):
            if ready():
                return
            v.run(10)
        self.fail("it never happened")

    def test_only_if_you_live_here(self):
        v = Village(3, date(2027, 5, 3), warm_up=6)
        self.assertIsNone(v.favours)
        before = v.dumps()
        self.assertFalse(favours.page(v)["here"])
        self.assertEqual(v.dumps(), before)
        self.assertRaises(ValueError, favours.answer, v, True)

    def test_saying_no(self):
        for kind in favours.KINDS:
            v, now, me, asker = self.asked(kind, yes=False)
            self.assertEqual(favours.waiting(v), asker.first)
            before = v.dumps()
            self.assertFalse(favours.page(v)["yes"])
            today.everything(v)
            self.assertEqual(v.dumps(), before)
            for bad in (None, 1, "yes"):
                self.assertRaises(ValueError, favours.answer, v, bad)
            for early in (lambda: favours.feed(v), lambda: favours.peek(v), lambda: favours.take(v, asker.id), lambda: favours.reply(v, "tell")):
                self.assertRaises(ValueError, early)
            favours.answer(v, False)
            self.assertIsNone(favours.current(v))
            self.assertGreater(v.favours["due"], v.minute // DAY)
            self.assertEqual(v.favours["shelf"], [])

    def test_a_dish_has_only_one_owner(self):
        for seed in range(12):
            v = Village(seed, date(2027, 5, 3), warm_up=0)
            others = [p for p in v.living() if v.is_adult(p)]
            for n in range(20):
                owner, crowd, clues = favours._whose(random.Random(n), others)
                self.assertEqual((len(crowd), len(set(p.id for p in crowd)), len(clues)), (6, 6, 3))
                for p in crowd:
                    known = {f"had a {p.coat} coat on", f"was wearing {p.hat}", f"went on for some time about {p.hobby}"} | {favours.SEEMED[t] for t in p.traits}
                    known.add({"short": "was on the short side", "tall": "had to duck to come in"}.get(p.height, "was neither tall nor short"))
                    self.assertEqual(set(clues) <= known, p is owner)

    def test_a_dish_goes_home(self):
        v, now, me, asker = self.asked("dish")
        self.assertRaises(ValueError, favours.take, v, asker.id)
        self.assertRaises(ValueError, favours.take, v, ["p1"])
        owner = v.people[now["to"]]

        def go():
            if favours.current(v) and not v.you["errand"] and owner.activity != "asleep":
                favours.take(v, owner.id)
            return not favours.current(v)
        self.until(v, go)
        self.assertEqual(len(v.favours["shelf"]), 1)
        self.assertTrue(any("found out whose" in m for m in self.about(asker, me)))
        self.assertTrue(any("brought back" in m for m in self.about(owner, me)))
        self.assertIn("mantelpiece", favours.page(v)["ended"])
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).favours, v.favours)

    def test_a_dish_that_goes_to_the_wrong_house(self):
        v, now, me, asker = self.asked("dish")
        wrong = [v.people[i] for i in now["crowd"] if i != now["to"]]
        self.assertIn("isn’t mine", favours.hand_over(v, wrong[0]))
        self.assertRaises(ValueError, favours.take, v, wrong[0].id)
        favours.hand_over(v, wrong[1])
        self.assertIsNone(favours.current(v))
        self.assertEqual(v.favours["shelf"], [])
        self.assertTrue(any("wrong person" in m for m in self.about(asker, me)))

    def test_you_could_always_read_it(self):
        for traits, noticed in ((["shy", "dreamy"], False), (["nosy", "shy"], True)):
            v, now, me, asker = self.asked("note")
            to = v.people[now["to"]]
            to.traits = traits
            self.assertEqual(favours.page(v)["text"], "")
            favours.peek(v)
            self.assertIn(favours.page(v)["text"], favours.NOTES)
            favours.hand_over(v, to)
            self.assertEqual(len(v.favours["shelf"]), 0 if noticed else 1)
            self.assertEqual(any("read a note" in m for m in self.about(to, me)), noticed)

    def test_a_secret(self):
        for answers, kept in ((["nothing", "lie", "nothing"], True), (["nothing", "tell"], False)):
            v, now, me, asker = self.asked("secret")
            self.assertRaises(ValueError, favours.reply, v, "nothing")
            for how in answers:
                self.until(v, lambda: now["asking"])
                self.assertEqual(favours.waiting(v), v.people[now["asking"]].first)
                self.assertRaises(ValueError, favours.reply, v, "perhaps")
                favours.reply(v, how)
            self.assertIsNone(favours.current(v))
            self.assertEqual(len(v.favours["shelf"]), int(kept))
            self.assertTrue(any(("never told" if kept else " told ") in m for m in self.about(asker, me)))

    def test_the_hens(self):
        v, now, me, asker = self.asked("hens")

        def go():
            if favours.current(v) and v.minute // DAY not in now["days"] and me.activity != "seeing to the hens" and 8 <= v.minute % DAY / 60 < 20:
                favours.feed(v)
            return not favours.current(v)
        self.until(v, go)
        self.assertEqual(len(set(now["days"])), 2)
        self.assertEqual(len(v.favours["shelf"]), 1)
        self.assertEqual(self.about(asker, me)[-1], f"the time {me.first} saw to {asker.first}’s hens")

    def test_forgetting_all_about_it(self):
        for kind in ("dish", "note", "hens"):
            v, now, me, asker = self.asked(kind)
            v.run(3 * DAY + 20)
            self.assertIsNot(favours.current(v), now)
            self.assertEqual(v.favours["shelf"], [])
            self.assertTrue(any("forgot" in m or "never delivered" in m for m in self.about(asker, me)) or not asker.alive)

    def test_they_owe_you_one(self):
        v = Village(4, date(2027, 5, 3), warm_up=1)
        me = resident.move_in(v, MovingIn.FORM)
        while not (mystery.open_case(v) and stranger.current(v) and 9 <= v.minute % DAY / 60 < 15 and not allotments.current(v)["done"]):
            v.run(60)
        book, case, visit = favours._book(v), mystery.open_case(v), stranger.current(v)
        self.assertEqual(favours.owing(v), [])
        up = [p for p in v.living() if v.is_adult(p) and not p.you and not p.guest and p.activity != "asleep" and p.id != case["culprit"]][:5]
        book["owed"] = [p.id for p in up]
        before = v.dumps()
        page = favours.page(v)
        self.assertEqual(([p["id"] for p in page["owed"]], page["wants"]), (book["owed"], dict(case=True, stranger=True, plot=True, tale=True)))
        self.assertEqual(v.dumps(), before)
        for who, what in ((me.id, "case"), (None, "case"), ([], "tale"), (up[0].id, "money"), (up[0].id, None), (up[0].id, ["case"])):
            self.assertRaises(ValueError, favours.call_in, v, who, what)
        cleared = set()
        for p in up[:2]:
            said = favours.call_in(v, p.id, "case")
            out = book["heard"][-1]["out"]
            self.assertEqual(len(out), favours.CLEARS)
            self.assertFalse(cleared & set(out) or case["culprit"] in out or p.id in out)
            cleared |= set(out)
            self.assertTrue(all(v.people[i].name in said for i in out))
            self.assertRaises(ValueError, favours.call_in, v, p.id, "tale")
        self.assertEqual(len(favours.heard(v, "case", case["id"])), 2)
        self.assertEqual(favours.heard(v, "case", case["id"] + 1), [])
        favours.call_in(v, up[2].id, "stranger")
        self.assertNotIn(visit["secret"], book["heard"][-1]["out"])
        self.assertEqual(len(favours.heard(v, "stranger", visit["id"])), 1)
        mine = allotments.current(v)["plots"][allotments.YOURS]
        mine["pests"], grown, may = True, mine["grown"], allotments.may_act(v)
        favours.call_in(v, up[3].id, "plot")
        self.assertTrue(mine["grown"] > grown and not mine["pests"])
        self.assertEqual(allotments.may_act(v), may)
        self.assertIn(up[4].first, favours.call_in(v, up[4].id, "tale"))
        self.assertEqual((book["owed"], len(book["heard"])), ([], favours.REMEMBERS))
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).favours, v.favours)
        # Whoever did it would rather not, and still owes you one.
        thief = v.people[case["culprit"]]
        thief.activity, book["owed"] = "reading", [thief.id]
        self.assertIn("oven", favours.call_in(v, thief.id, "case"))
        self.assertEqual(book["owed"], [thief.id])
        thief.activity = "asleep"
        self.assertRaises(ValueError, favours.call_in, v, thief.id, "tale")

    def test_helping_somebody_is_what_does_it(self):
        v, now, me, asker = self.asked("note")
        del v.people[now["to"]].traits[:]
        favours.hand_over(v, v.people[now["to"]])
        self.assertEqual(favours.owing(v), [asker])
        old = v.to_dict()
        del old["favours"]["owed"]
        older = Village.from_dict(json.loads(json.dumps(old)))
        self.assertEqual((favours.owing(older), favours.page(older)["heard"]), ([], []))
        for kind in favours.KINDS:
            self.assertEqual(len(favours.NEWS[kind]), 3)

    def test_every_present_can_be_drawn_and_nobody_inherits_them(self):
        art = (Path(server.__file__).parent / "web" / "favours.js").read_text(encoding="utf-8")
        for key, name in favours.GIFTS:
            self.assertRegex(art, rf"\n  {key}\(c")
        self.assertEqual(len(favours.GIFTS), favours.SPACES)
        self.assertEqual(set(favours.SEEMED), set(words.TRAITS))
        v, now, me, asker = self.asked("hens")
        v.favours["shelf"].append(dict(gift="jar", name="a jar", by="Olive", why="x", date="y"))
        resident.move_out(v)
        v.run(30)
        resident.move_in(v, dict(MovingIn.FORM, first="Olwen"))
        v.run(20)
        self.assertEqual(v.favours["shelf"], [])


class TheKite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(4, date(2027, 4, 14), warm_up=2)
        v.run((11 * 60 - v.minute) % DAY)
        v.weather.update(am="wind", pm="wind")
        cls.saved = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def test_the_weather_for_it(self):
        v, days = self.v, set()
        for sky, may in (("wind", True), ("clear", True), ("cloud", True), ("rain", False), ("drizzle", False), ("snow", False), ("fog", False), ("storm", False)):
            v.weather.update(am=sky, pm=sky)
            before = v.dumps()
            page = kite.page(v)
            self.assertEqual((kite.is_open(v), page["why"] == ""), (may, may), sky)
            self.assertEqual("kite" in [t["page"] for _, t in today.everything(v)], may)
            self.assertEqual("kite" in yearahead.shut(v), not may)
            self.assertEqual(v.dumps(), before)
            if not may:
                self.assertRaises(ValueError, kite.finish, v, 3, False)
            elif sky != "wind":
                for _ in range(12):
                    days.add(kite.wind(v))
                    v.minute += DAY
                v.minute -= 12 * DAY
        self.assertEqual(days, {"gentle", "breezy"})
        v.weather.update(am="wind", pm="wind")
        self.assertEqual(kite.wind(v), "windy")
        v.run(12 * 60)
        self.assertFalse(kite.is_open(v))

    def test_how_you_got_on(self):
        v = self.v
        for clouds, snapped in ((8, False), (-1, False), (True, False), ("3", False), (3, 0), (7, True), (None, None)):
            self.assertRaises(ValueError, kite.finish, v, clouds, snapped)
        self.assertFalse(kite.finish(v, 2, False)["record"])
        self.assertTrue(kite.finish(v, 7, False)["record"])
        self.assertFalse(kite.finish(v, 5, False)["record"])
        page = kite.page(v)
        self.assertEqual((page["goes"], page["flown"], page["best"], page["record"]), (3, 3, 7, 7))
        self.assertTrue(any("clouds" in c["text"] for c in v.chronicle[-3:]))
        self.assertNotIn("kite", [t["page"] for _, t in today.everything(v)])
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).kite, v.kite)

    def test_on_somebody_s_roof(self):
        v, me = self.v, None
        me = resident.move_in(v, MovingIn.FORM)
        said = kite.finish(v, 1, True)["said"]
        gone = kite.lost(v)
        self.assertNotEqual(gone["place"], me.home)
        self.assertIn(v.place_name(gone["place"]), said)
        self.assertEqual(kite.on_the_map(v)["roof"], gone["place"])
        self.assertRaises(ValueError, kite.finish, v, 1, False)
        self.assertEqual(yearahead.shut(v)["kite"], "On a roof")
        v.run(DAY)
        self.assertIsNone(kite.lost(v))
        self.assertIn(v.people[gone["who"]].name, kite.page(v)["found"])
        self.assertEqual(kite.on_the_map(v)["roof"], "")

    def test_other_people_have_them_too(self):
        v = self.v
        for p in v.living():
            p.place = "green"
        self.assertEqual(len(kite.on_the_map(v)["flying"]), kite.FLYERS)
        v.weather.update(am="clear", pm="clear")
        self.assertEqual(kite.on_the_map(v)["flying"], [])

    def test_what_it_looks_like(self):
        v = self.v
        for bad in (None, [0, 1], [3, 0, 0], [0, 6, 0], [0, 0, -1], [0, 0, True], [0.0, 1, 1], "abc"):
            self.assertRaises(ValueError, kite.paint, v, bad)
        kite.paint(v, [2, 5, 1])
        self.assertEqual((kite.page(v)["look"], kite.page(v)["flown"]), ([2, 5, 1], 0))
        art = (Path(server.__file__).parent / "web" / "kite.js").read_text(encoding="utf-8")
        self.assertEqual(len(re.search(r"DYES = \[(.*?)\]", art)[1].split(",")), kite.COLOURS)
        self.assertEqual(len(re.search(r"MAKES = \[(.*?)\]", art)[1].split(",")), kite.SHAPES)


class TheHallRoof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(4, date(2027, 4, 14), warm_up=2)
        v.run((11 * 60 - v.minute) % DAY)
        cls.saved = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))
        self.v.weather.update(am="rain", pm="rain")

    def test_the_tunes(self):
        for name, line in leaks.TUNES.values():
            self.assertEqual(len(line), leaks.BEATS, name)
            self.assertIn(len(set(line) - {"."}), (4, 5, 6), name)
            self.assertLess(max(int(n) for n in line if n != "."), len(leaks.POTS))
        art = (Path(server.__file__).parent / "web" / "leaks.js").read_text(encoding="utf-8")
        self.assertEqual(len(re.search(r"PLINK = \[(.*?)\]", art)[1].split(",")), len(leaks.POTS))
        self.assertEqual(len(re.search(r"rim: \[(.*?)\]", art)[1].split(",")), len(leaks.POTS))

    def test_only_when_it_rains(self):
        v = self.v
        for sky, wet in (("rain", True), ("storm", True), ("drizzle", True), ("clear", False), ("snow", False), ("fog", False)):
            v.weather.update(am=sky, pm=sky)
            before = v.dumps()
            self.assertEqual((leaks.page(v)["why"] == "", "leaks" in [t["page"] for _, t in today.everything(v)], "leaks" not in yearahead.shut(v)), (wet, wet, wet), sky)
            self.assertEqual(v.dumps(), before)
            if not wet:
                self.assertRaises(ValueError, leaks.put, v, 1, 0)
                self.assertRaises(ValueError, leaks.ask, v)
        v.weather.update(am="rain", pm="rain")
        v.minute += 12 * 60
        self.assertFalse(leaks.is_open(v))

    def test_getting_it_right(self):
        v, page = self.v, leaks.page(self.v)
        right = [page["line"][beats[0]] for beats in page["drips"]]
        self.assertEqual(sorted(b for beats in page["drips"] for b in beats), [n for n, p in enumerate(page["line"]) if p >= 0])
        for pot, at in ((8, 0), (-2, 0), (True, 0), ("1", 0), (1, len(right)), (1, -1), (1, None)):
            self.assertRaises(ValueError, leaks.put, v, pot, at)
        self.assertIsNone(v.roof)
        self.assertNotIn("{", leaks.ask(v))
        leaks.put(v, right[0], 1)
        self.assertIn(leaks.POTS[right[0]], leaks.ask(v))
        leaks.put(v, 0, 0)
        leaks.put(v, 0, 1)
        self.assertEqual(leaks.page(v)["under"][:2], [right[0], 0])
        leaks.put(v, -1, 1)
        self.assertEqual(leaks.page(v)["under"][1], -1)
        for at, pot in enumerate(right):
            self.assertFalse(leaks.page(v)["done"])
            said = leaks.put(v, pot, at)
        self.assertIn(page["tune"], said)
        self.assertEqual((leaks.page(v)["done"], leaks.page(v)["heard"]), (True, [page["tune"]]))
        self.assertIn(page["tune"], v.chronicle[-1]["text"])
        self.assertRaises(ValueError, leaks.put, v, -1, 0)
        self.assertRaises(ValueError, leaks.ask, v)
        self.assertNotIn("leaks", [t["page"] for _, t in today.everything(v)])
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).roof, v.roof)

    def test_a_different_one_every_time(self):
        def soak(v, days):
            heard = []
            for _ in range(days):
                page = leaks.page(v)
                heard.append(page["tune"])
                for at, beats in enumerate(page["drips"]):
                    leaks.put(v, page["line"][beats[0]], at)
                v.minute += DAY
            return heard
        plain, carols = {t for k, (t, _) in leaks.TUNES.items() if k not in leaks.CAROLS}, {leaks.TUNES[k][0] for k in leaks.CAROLS}
        self.assertEqual(set(soak(self.v, len(plain))), plain)
        self.assertEqual(len(soak(self.v, 3)), 3)
        self.v.minute += ((date(2027, 12, 4) - self.v.today()).days) * DAY
        self.assertEqual(set(soak(self.v, len(carols))), carols)


class NotInTheSameWords(unittest.TestCase):
    def test_what_can_wait_is_said_differently_tomorrow(self):
        v = Village(21, date(2026, 12, 26), warm_up=2)
        v.run((11 * 60 - v.minute) % DAY)
        allotments.current(v)["plots"][allotments.YOURS]["pests"] = True
        v.weather.update(am="rain", pm="rain")
        said = {}
        for _ in range(4):
            for _, thing in today.everything(v):
                self.assertIs(type(thing["text"]), str)
                said.setdefault(thing["page"], set()).add(thing["text"])
            v.minute += DAY
        self.assertEqual((len(said["allotments"]), len(said["leaks"])), (4, 3))
        self.assertTrue(all(t[0] == t[0].upper() and t[-1] in ".?!”" for texts in said.values() for t in texts))


class TheLambs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.early = Village(4, date(2027, 3, 3), warm_up=1)
        cls.v = Village(4, date(2027, 4, 6), warm_up=1)
        cls.v.run(2 * DAY - cls.v.minute % DAY - 14 * 60)                       # ten in the morning, on the day

    def copy(self, v=None):
        return Village.from_dict(json.loads((v or self.v).dumps()))

    def test_there_is_only_one_answer(self):
        for seed in range(60):
            v = Village(seed, date(2027, 1, 1), warm_up=0) if seed < 3 else type("Valley", (), dict(seed=seed))()
            mothers = lambs.ewes(v)
            self.assertEqual(len({tuple(look) for look in mothers}), 7)
            for year in (2027, 2028):
                born = lambs._born(v, year)
                self.assertEqual((len(born), len({lamb["ewe"] for lamb in born}), len({lamb["spare"] for lamb in born})), (6, 6, 6))
                self.assertEqual(lambs._ways([lamb["look"] for lamb in born], mothers), 1)
                for lamb in born:
                    self.assertTrue(lambs._fits(lamb["look"], mothers[lamb["ewe"]]))
                    self.assertTrue(date(year, 3, 5) <= date.fromordinal(lamb["born"]) <= date(year, 3, 28))

    def test_the_day(self):
        for year in range(2026, 2050):
            day = lambs.muddle(year)
            self.assertEqual((day.weekday(), day.month, day.day < 8), (2, 4, True))

    def test_they_are_born_one_at_a_time(self):
        v, seen = self.copy(self.early), []
        self.assertFalse(lambs.page(v)["on"])
        for _ in range(30):
            v.run(DAY)
            seen.append(len(lambs.on_the_map(v)))
        self.assertEqual((seen[0], seen[-1], seen), (0, 6, sorted(seen)))
        self.assertEqual(sum("lamb" in line["text"] for line in v.chronicle if line["kind"] == "nature" and line["weight"] == 5), 1)
        self.assertFalse(lambs.is_open(v))
        self.assertEqual({lamb["mother"] for lamb in lambs.page(v)["lambs"]}, {""})
        with self.assertRaises(ValueError):
            lambs.guess(v, 0, 0)

    def test_sorting_them_out(self):
        v = self.copy()
        before, d = v.dumps(), lambs.page(v)
        self.assertEqual((v.dumps(), d["open"], len(d["lambs"])), (before, True, 6))
        self.assertEqual({(lamb["ewe"], lamb["mother"]) for lamb in d["lambs"]}, {(-1, "")})                # it doesn't give them away
        self.assertEqual({lamb[1] for lamb in lambs.on_the_map(v)}, {""})
        self.assertTrue(any(s["page"] == "lambs" for _, s in today.everything(v)))
        truth = [lamb["ewe"] for lamb in lambs.current(v)["lambs"]]
        for wrong in ((9, 0), (0, 7), (-1, 0), (True, 0), (0, True), ("0", 0), (0, None)):
            with self.assertRaises(ValueError):
                lambs.guess(v, *wrong)
        with self.assertRaises(ValueError):
            lambs.christen(v, 0, "Bob")                                          # not until you know whose it is
        for n, ewe in enumerate(truth):
            self.assertTrue(lambs.guess(v, n, ewe)["right"])
            self.assertEqual(lambs.christen(v, n, f"  lamb {'abcdef'[n]} ")["said"], f"Lamb {'abcdef'[n]} it is. Lamb {'abcdef'[n]} has fallen over.")
        self.assertFalse(lambs.is_open(v))
        self.assertIn("lambs", v.chronicle[-1]["text"])
        self.assertEqual(lambs.tally(v), (6, True))
        self.assertEqual(lambs.page(self.copy(v)), lambs.page(v))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "lambs")
        self.assertEqual((entry["text"], entry["star"]), ("Gave six lambs back", True))

    def test_mistakes_and_names(self):
        v = self.copy()
        first = lambs.current(v)["lambs"][0]
        other = next(n for n in range(7) if n != first["ewe"])
        self.assertFalse(lambs.guess(v, 0, other)["right"])
        with self.assertRaises(ValueError):
            lambs.guess(v, 0, other)                                             # it hasn't changed
        lambs.guess(v, 0, first["ewe"])
        for wrong in ("", "   ", "x" * 17, "<b>", "Bob1", "...", 3, None, sheep.flock(v)[0], "Bob\n"):
            with self.assertRaises(ValueError):
                lambs.christen(v, 0, wrong)
        lambs.christen(v, 0, "zoë-may O’Hare")
        self.assertEqual(lambs.page(v)["lambs"][0]["name"], "Zoë-may O’Hare")
        with self.assertRaises(ValueError):
            lambs.christen(v, 0, "Bob")
        self.assertEqual(lambs.tally(v), (1, False))

    def test_the_farmer_always_helps(self):
        v = self.copy()
        while lambs.is_open(v):
            n = lambs.ask(v)["lamb"]
            lambs.guess(v, n, lambs.current(v)["lambs"][n]["ewe"])
        self.assertEqual(lambs.tally(v), (6, False))                             # but there is no star for it

    def test_if_nobody_comes(self):
        v = self.copy()
        v.run(11 * DAY)
        d = lambs.page(v)
        self.assertEqual((d["open"], d["done"], d["mine"]), (False, True, 0))
        self.assertTrue(all(lamb["name"] and lamb["mother"] for lamb in d["lambs"]))
        v.lambs["now"]["year"] = 2026                                            # and by the next year they are sheep
        v.run(10)
        self.assertEqual((v.lambs["now"]["year"], len(v.lambs["past"])), (2027, 1))
        self.assertTrue(lambs.page(v)["past"][0]["text"])


class ValentinesDay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = Village(4, date(2027, 2, 13), warm_up=1)
        cls.v.run(2 * DAY - cls.v.minute % DAY - 14 * 60)                       # ten in the morning, on the day

    def copy(self, v=None):
        return Village.from_dict(json.loads((v or self.v).dumps()))

    def test_every_verse(self):
        self.assertEqual((set(valentines.HOBBY), set(valentines.TRAIT), set(valentines.HAT), set(valentines.COAT), set(valentines.HEIGHT)),
                         (set(words.HOBBIES), set(words.TRAITS), set(words.HATS), set(words.COATS), set(words.HEIGHTS)))
        self.assertEqual((set(valentines.KNOWN), set(valentines.ANSWERS)), (set(words.TRAITS), set(words.TRAITS)))

    def test_there_is_only_one_answer(self):
        for seed in range(6):
            v = Village(seed, date(2027, 2, 14), warm_up=0)
            now = valentines._post(v)
            street = [valentines._said(v.people[who]) for who in now["street"]]
            self.assertEqual(valentines._ways([card["clues"] for card in now["cards"]], street), 1)
            self.assertEqual((len({card["to"] for card in now["cards"]}), len({card["sender"] for card in now["cards"]}), len({card["design"] for card in now["cards"]})), (6, 6, 6))
            for card in now["cards"]:
                a, b = v.people[card["to"]], v.people[card["sender"]]
                self.assertTrue(valentines._fits(card["clues"], valentines._said(a)))
                self.assertTrue(a.partner == b.id if a.partner else v._might_court(a, b))
                self.assertGreaterEqual(min(a.age(v.today()), b.age(v.today())), 18)

    def test_delivering_them(self):
        v = self.copy()
        before, d = v.dumps(), valentines.page(v)
        self.assertEqual((v.dumps(), d["open"], len(d["cards"]), len(d["street"])), (before, True, 6, 8))
        self.assertTrue(all(set(card) == {"design", "verse"} and len(card["verse"]) == 4 for card in d["cards"]))        # it doesn't give them away
        self.assertTrue(any(s["page"] == "valentines" for _, s in today.everything(v)))
        truth = [card["to"] for card in v.valentines["now"]["cards"]]
        for wrong in (None, truth[:5], truth[:5] + [truth[0]], truth[:5] + [3], truth[:5] + ["nobody"], truth[:5] + [None], "abcdef"):
            with self.assertRaises(ValueError):
                valentines.deliver(v, wrong)
        first = v.valentines["now"]["cards"][0]
        fond = v.people[first["to"]].relations.get(first["sender"], 0)
        self.assertEqual(valentines.deliver(v, truth)["right"], 6)
        self.assertGreaterEqual(v.people[first["to"]].relations[first["sender"]], min(100, fond))
        self.assertTrue(any("valentine" in m[3] for m in v.people[first["to"]].memories))
        with self.assertRaises(ValueError):
            valentines.deliver(v, truth)
        d = valentines.page(self.copy(v))
        self.assertEqual((d, all(card["right"] and card["said"] for card in d["cards"])), (valentines.page(v), True))
        self.assertEqual(valentines.tally(v), (6, True))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "valentines")
        self.assertEqual((entry["text"], entry["star"]), ("Delivered six valentines to the right person", True))
        v.run(DAY)
        self.assertEqual((v.valentines["now"], v.valentines["past"], valentines.tally(v)), (None, [dict(year=2027, right=6)], (6, True)))

    def test_every_way_of_getting_it_wrong(self):
        v = self.copy()
        street, senders = v.valentines["now"]["street"], [card["sender"] for card in v.valentines["now"]["cards"]]
        for turn in range(8):
            w = self.copy()
            where = [street[(n + turn) % 8] for n in range(6)]
            valentines.deliver(w, where)
            for card, sender in zip(valentines.page(w)["cards"], senders):
                self.assertNotIn("{", card["said"])
                self.assertIn(w.people[sender].first, card["said"])
            self.assertNotIn("{", w.chronicle[-1]["text"])

    def test_if_nobody_comes(self):
        v = self.copy()
        v.run(DAY)
        d = valentines.page(v)
        self.assertEqual((d["today"], d["open"], valentines.tally(v)), (False, False, (0, False)))
        self.assertTrue(d["past"][0]["text"])
        with self.assertRaises(ValueError):
            valentines.send(v, v.living()[0].id, [0, 0, 0, 0], False)

    def test_one_of_your_own(self):
        v = self.copy()
        who = valentines.page(v)["neighbours"][0][0]
        for wrong in ((None, [0] * 4, False), ("nobody", [0] * 4, False), (who, [0] * 3, False), (who, [0, 0, 0, 7], False), (who, [0, 0, 0, True], False), (who, "0000", False), (who, [0] * 4, 1), (who, [0] * 4, True)):
            with self.assertRaises(ValueError):                                  # the last is signing it when you don't live here
                valentines.send(v, *wrong)
        self.assertIn(v.people[who].first, valentines.send(v, who, [1, 2, 3, 4], False)["said"])
        with self.assertRaises(ValueError):
            valentines.send(v, who, [0] * 4, False)
        sent = valentines.page(self.copy(v))["sent"]
        self.assertEqual(sent["verse"], ["Turnips are round,", "and I’ve got the flu.", "I’m not very good at it,", "and I thought about you."])
        self.assertTrue(valentines.is_open(v))                                   # the other six are still to do


class OnFoot(unittest.TestCase):
    def test_gnomes_can_all_be_walked_to(self):
        for seed in range(12):
            v = Village(seed, date(2027, 6, 1), warm_up=0)
            seen, rows = onfoot._reach(v)
            spots = [(int(g["x"]), int(g["y"])) for g in onfoot.where(v)]
            self.assertEqual(len(set(spots)), len(onfoot.GNOMES))
            for x, y in spots:
                self.assertIn((x, y), seen)
                self.assertNotIn(rows[y][x], "~TB")
            again = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(onfoot.where(again), onfoot.where(v))
            x, y = spots[7]
            self.assertEqual(rows[y][x], "f")
            x, y = spots[5]
            self.assertIn("~", rows[y][x - 1] + rows[y][x + 1] + rows[y - 1][x] + rows[y + 1][x])

    def test_finding_them(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        saved = v.dumps()
        page = onfoot.page(v)
        self.assertEqual(v.dumps(), saved)
        self.assertFalse(any(g["found"] or g["name"] or g["says"] for g in page["gnomes"]))
        for n in range(9):
            onfoot.find(v, n)
            self.assertEqual(onfoot.find(v, n)["left"], 8 - n)
        self.assertEqual(sum("missing gnomes" in line["text"] for line in v.chronicle), 1)
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(onfoot.tally(v), (9, True))
        self.assertTrue(all(g["found"] and g["name"] for g in onfoot.page(v)["gnomes"]))
        for n in (9, -1, True, "1", None, 1.0, [1]):
            with self.assertRaises(ValueError):
                onfoot.find(v, n)


class TheBicycle(unittest.TestCase):
    TRAIL = [500, 500, 520, 500]

    def test_the_course_goes_all_the_way_round(self):
        for seed in range(1, 25):
            v = Village(seed, date(2027, 6, 5), warm_up=0)
            lap, rows = bicycle.course(v), v.map.rows()
            points = lap["points"]
            self.assertEqual(len(lap["gates"]), bicycle.GATES)
            self.assertEqual(lap["gates"], sorted(lap["gates"]))
            self.assertTrue(80 < lap["long"] < 125)
            for n, (x, y) in enumerate(points):
                self.assertNotIn(rows[int(y)][int(x)], "~BT")
                self.assertLess(math.dist((x, y), points[n - 1]), 1.5)
                self.assertFalse(any(not p.get("outdoors") and p["x"] - .2 < x < p["x"] + p["w"] + .2 and p["y"] - .2 < y < p["y"] + p["h"] + .2 for p in v.map.places.values()))
            self.assertEqual(lap, bicycle.course(Village(seed, date(2027, 6, 5), warm_up=0)))

    def test_racing(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        saved = v.dumps()
        page = bicycle.page(v)
        self.assertEqual(v.dumps(), saved)
        self.assertEqual([r["n"] for r in page["rivals"]], [0, 1, 2, 3, 4])
        self.assertEqual(len({r["id"] for r in page["rivals"]}), 5)
        times = [r["took"] for r in page["rivals"]]
        self.assertEqual(times, sorted(times, reverse=True))
        got = bicycle.finish(v, 0, times[0] + 1, self.TRAIL)
        self.assertEqual((got["won"], got["record"], got["beaten"]), (False, True, 0))
        for n in (0, 1, 2):
            v = Village.from_dict(json.loads(v.dumps()))
            got = bicycle.finish(v, n, times[n] - 10, self.TRAIL)
            self.assertEqual((got["won"], got["first"], got["star"], got["beaten"]), (True, True, n == 2, n + 1))
        self.assertFalse(bicycle.finish(v, 2, times[2] - 5, self.TRAIL)["star"])
        self.assertEqual(bicycle.tally(v), (3, True))
        got = bicycle.finish(v, -1, times[2] - 11, [500, 500, 540, 500])
        self.assertTrue(got["won"] and got["record"])
        self.assertEqual(bicycle.page(v)["trail"], [500, 500, 540, 500])
        self.assertFalse(bicycle.finish(v, -1, times[2], self.TRAIL)["won"])
        self.assertEqual(bicycle.page(v)["best"], times[2] - 11)
        bicycle.finish(v, 4, times[4] - 1, self.TRAIL)
        bicycle.finish(v, 4, times[4] - 2, self.TRAIL)
        self.assertEqual(sum("on a bicycle" in line["text"] for line in v.chronicle), 1)

    def test_nobody_goes_that_fast(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        for rival, took, trail in ((0, 5000, self.TRAIL), (0, "40000", self.TRAIL), (0, 40000.5, self.TRAIL), (0, True, self.TRAIL), (0, 10 ** 9, self.TRAIL), (-1, 40000, self.TRAIL), (9, 40000, self.TRAIL), (None, 40000, self.TRAIL), (True, 40000, self.TRAIL),
                                   (0, 40000, None), (0, 40000, []), (0, 40000, [1, 2, 3]), (0, 40000, [1, "2"]), (0, 40000, [-1, 5]), (0, 40000, [5, 5] * 900)):
            with self.assertRaises(ValueError):
                bicycle.finish(v, rival, took, trail)
        self.assertIsNone(v.bicycle)


class TheCameraClub(unittest.TestCase):
    PICTURE = "data:image/jpeg;base64," + "A" * 4000

    def village(self, day=date(2027, 6, 5), minute=720):
        v = Village(5, day, warm_up=0)
        v.run(20)
        v.run((minute - v.minute) % 1440)
        return v

    def test_sticking_one_in(self):
        v = self.village()
        saved = v.dumps()
        page = camera.page(v)
        self.assertEqual(v.dumps(), saved)
        self.assertEqual((page["many"], len(page["pages"])), (0, 24))
        self.assertTrue(all("picture" not in one and one["hint"] for one in page["pages"]))
        somebody = next(p for p in v.living() if not p.guest)
        got = camera.take(v, "bench", self.PICTURE, somebody.id)
        self.assertEqual((got["many"], got["all"], got["star"]), (1, 24, False))
        self.assertEqual(got["by"], page["secretary"]["first"])
        v = Village.from_dict(json.loads(v.dumps()))
        one = next(p for p in camera.page(v)["pages"] if p["key"] == "bench")
        self.assertEqual((one["picture"], one["who"], one["on"], one["says"]), (self.PICTURE, somebody.name, "5 June 2027", got["says"]))
        with self.assertRaises(ValueError):
            camera.take(v, "bench", self.PICTURE)
        again = camera.take(v, "bench", self.PICTURE + "BB", again=True)
        self.assertEqual(again["many"], 1)
        self.assertNotEqual(again["says"], got["says"])

    def test_what_isn_t_a_picture(self):
        v = self.village()
        for key, picture, who in (("teapot", self.PICTURE, None), (None, self.PICTURE, None), (["sign"], self.PICTURE, None), ("sign", "", None), ("sign", 7, None), ("sign", "https://example.com/duck.jpg", None),
                                  ("sign", self.PICTURE + '" onload="', None), ("sign", self.PICTURE + "\n", None), ("sign", self.PICTURE + "A" * camera.SMALL, None), ("sign", self.PICTURE, "nobody"), ("sign", self.PICTURE, 4)):
            with self.assertRaises(ValueError):
                camera.take(v, key, picture, who)
        self.assertIsNone(v.snaps)

    def test_it_has_to_have_been_there(self):
        v = self.village()
        for key in ("moon", "stars", "stick", "raft", "band", "tree", "rocket", "snowman", "rainbow"):
            with self.assertRaises(ValueError, msg=key):
                camera.take(v, key, self.PICTURE)
        for key in ("sign", "duck", "clock", "sheep", "cat", "bench", "gnome", "marrow", "pub", "crowd", "asleep", "above"):
            got = camera.take(v, key, self.PICTURE)
        self.assertTrue(got["star"])
        self.assertEqual(camera.tally(v), (12, True))
        v = self.village(date(2027, 12, 10), 1200)
        camera.take(v, "tree", self.PICTURE)

    def test_filling_it(self):
        v = self.village()
        with mock.patch.object(camera, "_wrong", lambda *_: False):
            v.wild = [dict(id="creature1", kind="fox", x=5, y=5)]
            for key in camera.SUBJECTS:
                camera.take(v, key, self.PICTURE, "fox" if key == "wild" else None)
            camera.take(v, "duck", self.PICTURE, again=True)
        self.assertEqual(sum("camera club" in line["text"] for line in v.chronicle), 1)
        said = [one["heard"]["said"] for one in camera.page(v)["pages"]]
        self.assertTrue(all(a != b for a, b in zip(said, said[1:])))
        self.assertEqual(next(one["who"] for one in camera.page(v)["pages"] if one["key"] == "wild"), "A fox")

    def test_a_butterfly_isn_t_wild(self):
        v = self.village()
        v.wild = [dict(id="creature1", kind="butterfly", x=5, y=5)]
        for who in ("butterfly", "fox", None, 3):
            with self.assertRaises(ValueError):
                camera.take(v, "wild", self.PICTURE, who)
        v.wild.append(dict(id="creature2", kind="heron", x=5, y=5))
        with self.assertRaises(ValueError):
            camera.take(v, "wild", self.PICTURE, "butterfly")
        camera.take(v, "wild", self.PICTURE, "heron")

    def test_hanging_them_up(self):
        v = self.village()
        camera.take(v, "sign", self.PICTURE)
        with self.assertRaises(ValueError):
            camera.hang(v, "sign")
        resident.move_in(v, MovingIn.FORM)
        camera.take(v, "duck", self.PICTURE)
        for key in ("clock", "teapot", None, ["sign"]):
            with self.assertRaises(ValueError):
                camera.hang(v, key)
        at_home = lambda: [one["key"] for one in camera.page(v)["pages"] if one.get("home")]
        for key, there in (("sign", ["sign"]), ("duck", ["duck"]), ("duck", []), ("sign", ["sign"])):
            camera.hang(v, key)
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(at_home(), there)
        camera.take(v, "sign", self.PICTURE, again=True)
        self.assertEqual(at_home(), ["sign"])


class TheQuilt(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        return v

    def answers(self, grid, shape, most=2):
        """How many ways there are to finish it, by trying everything, and not by reasoning."""
        left = quilt.could_be(grid, shape)
        gaps = [p for p in range(len(grid)) if not grid[p]]
        if not gaps:
            return 1
        place, many = min(gaps, key=lambda p: bin(left[p]).count("1")), 0
        for cloth in range(1, shape[0] + 1):
            if left[place] >> cloth - 1 & 1 and many < most:
                many += self.answers(grid[:place] + [cloth] + grid[place + 1:], shape, most)
        return many

    def test_there_is_only_one_way_to_finish_each_of_them(self):
        cunning = 0
        for sort, (_, n, wide, tall, least, hard) in enumerate(quilt.SORTS):
            for seed in range(6):
                grid, answer = quilt.make(random.Random(f"{sort} {seed}"), sort)
                shape = (n, wide, tall)
                for _, _, places in quilt.lines(*shape):
                    self.assertEqual(sorted(answer[p] for p in places), list(range(1, n + 1)))
                self.assertEqual(self.answers(grid, shape), 1)
                self.assertGreaterEqual(n * n - grid.count(0), least)
                done, times = quilt.finish_off(grid, shape, hard)
                self.assertEqual(done, answer)
                cunning += times
                self.assertTrue(hard or not times)
        self.assertGreater(cunning, 3)

    def test_the_advice_is_always_right(self):
        v, reasons = self.village(), set()
        for sort in range(len(quilt.SORTS)):
            quilt.start(v, sort)
            game = quilt.current(v)
            while not game["done"]:
                got = quilt.ask(v)
                self.assertEqual(game["now"][got["place"]], 0)
                self.assertEqual(got["cloth"], game["answer"][got["place"]])
                self.assertIn(quilt.CLOTHS[got["cloth"] - 1], got["said"])
                self.assertNotIn("{", got["said"])
                reasons.add((got["said"].startswith(("“In ", "“Two ")), "only place" in got["said"] or "only one place" in got["said"]))
                now = list(game["now"])
                now[got["place"]] = got["cloth"]
                said = quilt.sew(v, game["number"], now, [0] * len(now))
            self.assertIn("last patch", said["said"])
            self.assertTrue(any(page == "quilt" for page, _ in unfinished.everything(v)))
            with self.assertRaises(ValueError):
                quilt.start(v, 0)
            who = quilt.page(v)["game"]["people"][sort]["id"]
            quilt.give(v, who)
            self.assertEqual(quilt.page(v)["made"][0]["who"]["id"], who)
        self.assertGreaterEqual(len(reasons), 3)
        self.assertEqual(quilt.tally(v), (4, True))
        self.assertTrue(any("cushion" in line["text"] for line in v.chronicle))

    def test_you_can_see_it_in_their_house(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        self.assertEqual(quilt.on_show(v), {})
        me = resident.you(v)
        friend = next(p for p in v.living() if p.home and p.home != me.home)
        for sort, who in ((0, friend), (1, friend), (0, me)):
            quilt.start(v, sort)
            game = quilt.current(v)
            quilt.sew(v, game["number"], game["answer"], [0] * len(game["answer"]))
            self.assertEqual(quilt.page(v)["game"]["people"][0], dict(id=me.id, name="You could keep it"))
            self.assertNotIn("{", quilt.give(v, who.id)["said"])
        shown = quilt.on_show(v)
        self.assertEqual({home: {what: len(cloth) for what, cloth in things.items()} for home, things in shown.items()}, {friend.home: dict(cushion=36, quilt=81), me.home: dict(cushion=36)})
        self.assertEqual([m["house"] for m in quilt.page(v)["made"]], [me.home, friend.home, friend.home])

    def test_a_wrong_one_has_to_come_out(self):
        v = self.village()
        quilt.start(v, 1)
        game = quilt.current(v)
        gap = game["now"].index(0)
        now = list(game["now"])
        now[gap] = game["answer"][gap] % 9 + 1
        self.assertFalse(quilt.sew(v, game["number"], now, [0] * 81)["done"])
        got = quilt.ask(v)
        self.assertEqual((got["place"], got["cloth"]), (gap, 0))
        self.assertIn("come out", got["said"])

    def test_it_is_still_on_the_frame_when_you_come_back(self):
        v = self.village()
        self.assertIsNone(quilt.page(v)["game"])
        self.assertIsNone(v.quilts)                                               # looking doesn't start one
        quilt.start(v, 2)
        pins = [0] * 81
        pins[quilt.current(v)["now"].index(0)] = 5
        quilt.sew(v, 1, list(quilt.current(v)["now"]), pins)
        again = Village.from_dict(json.loads(json.dumps(v.to_dict())))
        self.assertEqual(quilt.page(again)["game"], quilt.page(v)["game"])
        self.assertNotIn("answer", quilt.page(v)["game"])
        quilt.put_away(again)
        self.assertIsNone(quilt.current(again))
        self.assertEqual(quilt.tally(again), (0, False))

    def test_nonsense(self):
        v = self.village()
        for sort in (-1, 4, True, "1", None):
            with self.assertRaises(ValueError):
                quilt.start(v, sort)
        with self.assertRaises(ValueError):
            quilt.ask(v)
        quilt.start(v, 0)
        game = quilt.current(v)
        now, none, first = list(game["now"]), [0] * 36, next(p for p, c in enumerate(game["given"]) if c)
        undone, silly = list(now), list(now)
        undone[first], silly[now.index(0)] = 0, 7
        for number, grid, pins in ((2, now, none), (True, now, none), (1, now[:-1], none), (1, undone, none), (1, silly, none), (1, now, [64] + none[1:]), (1, now, [-1] + none[1:]), (1, "0" * 36, none), (1, now, None), (1, [1.0] * 36, none)):
            with self.assertRaises(ValueError):
                quilt.sew(v, number, grid, pins)
        for who in (None, 3, "nobody", quilt.helper(v).id):
            with self.assertRaises(ValueError):
                quilt.give(v, who)


class WhatIsTheTrick(unittest.TestCase):
    """The pages give away how things work, so it had better be how they work."""

    def test_the_pages_that_tell_you(self):
        for page in "allotments patience railway golf detector skating sweeping onfoot".split():
            self.assertIn("theTrick(", (Path(server.WEB) / f"{page}.js").read_text(encoding="utf-8"), page)

    def test_the_allotments(self):
        def grown(job, sky="clear", fed=-9, pests=False):
            v = Village(5, date(2027, 6, 5), warm_up=0)
            v.run(20)
            v.sky = lambda *_: sky
            now = allotments.current(v)
            mine, today = now["plots"][allotments.YOURS], v.minute // allotments.DAY
            mine.update(grown=100, pests=pests)
            now.update(extra=0, fed=today + fed)
            allotments.act(v, job, {})
            return mine["grown"] - 100
        self.assertGreater(grown("feed", fed=-4), grown("water"))
        self.assertLess(grown("feed", fed=-3), 0)
        self.assertGreater(grown("water"), grown("talk"))
        self.assertGreater(grown("talk"), grown("water", "rain"))
        self.assertLessEqual(allotments.LAST_LAP, 56)

    def test_the_skating(self):
        marks = {k: v[1] for k, v in words.SKATE_FIGURES.items()}
        self.assertGreater(min(marks[k] for k in skating.HARD), marks["circle"])


class TheFlyingMarrow(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 5), warm_up=0)
        v.run(20)
        v.sky = lambda *_: "clear"
        return v

    def test_up_and_down(self):
        v = self.village()
        self.assertEqual(balloon.page(v), dict(why="", flights=0, best=None, star=False))
        for go, (off, paces, best, record) in enumerate((((3, 4), 10, 10, True), ((6, 8), 20, 10, False), ((0, 1), 2, 2, True))):
            x, y = balloon.up(v)["cross"]
            got = balloon.down(v, x + off[0], y + off[1])
            self.assertEqual((got["paces"], got["best"], got["record"], got["hit"], got["flights"]), (paces, best, record, paces < 5, go + 1))
            with self.assertRaises(ValueError):
                balloon.down(v, x, y)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual((balloon.page(again)["best"], balloon.page(again)["star"], balloon.tally(again)), (2, True, (3, True)))

    def test_you_can_get_anywhere(self):
        """Whichever way the cross is, there's always a wind that goes more or less towards it."""
        v = self.village()
        for _ in range(60):
            winds = balloon.up(v)["winds"]
            self.assertEqual([w["low"] for w in winds], list(balloon.HEIGHTS[:3]))
            for way in range(0, 360, 5):
                self.assertLess(min(abs((w["way"] - way + 180) % 360 - 180) for w in winds), 80)

    def test_what_you_land_on(self):
        v = self.village()
        river = v.map.rows()[5].index("~")
        for x, y, about in [(p["x"] + 1, p["y"] + 1, p["name"]) for p in v.map.places.values() if p["kind"] == "home"] + [(-9, 3, ""), (river + .5, 5.5, "water"), (3.5, 2.5, "tree"), (4.5, 40.5, "")]:
            balloon.up(v)
            v.balloon["cross"] = [40.5, 27.5]
            says = balloon.down(v, x, y)["says"]
            self.assertTrue(says[-1] in ".?!" and about in says, says)

    def test_when_you_cannot(self):
        v = self.village()
        for x, y in ((None, 1), (1, "2"), (True, 1), (float("nan"), 1), (1, float("inf")), (999, 1), ([], {})):
            balloon.up(v)
            with self.assertRaises(ValueError):
                balloon.down(v, x, y)
        for sky in ("storm", "wind", "fog"):
            v.sky = lambda *_: sky
            self.assertTrue(balloon.page(v)["why"])
            with self.assertRaises(ValueError):
                balloon.up(v)


class HideAndSeek(unittest.TestCase):
    def village(self, hour=12, day=5):
        v = Village(5, date(2027, 6, day), warm_up=0)
        v.run(20)
        v.run((hour * 60 - v.minute) % 1440)
        return v

    def test_a_whole_game(self):
        v = self.village()
        seen, trees, how = onfoot._reach(v)[0], v.map.rows(), set()
        self.assertEqual(hideseek.page(v), dict(why="", games=0, best=None, playing=5))
        for game, took in enumerate((90, 200, 40)):
            hid = hideseek.start(v)["hid"]
            self.assertTrue(3 <= len(hid) <= 5)
            self.assertEqual(len({h["id"] for h in hid}), len(hid))
            for n, h in enumerate(hid):
                how.add(h["how"])
                if h["how"] == "tree":
                    self.assertEqual(trees[h["y"]][h["x"]], "T")
                else:
                    self.assertIn((h["x"], h["y"]), seen)
                got = hideseek.find(v, h["id"], took if n == len(hid) - 1 else 5)
                self.assertTrue(got["says"][-1] in ".?!")
                self.assertEqual(got["left"], len(hid) - n - 1)
                with self.assertRaises(ValueError):
                    hideseek.find(v, h["id"], 5)
            self.assertEqual((got["best"], got["record"], got["games"]), ((90, True, 1), (90, False, 2), (40, True, 3))[game])
        self.assertTrue({"tree", "back"} <= how)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(hideseek.page(again)["best"], 40)

    def test_everybody_has_somewhere_different(self):
        v = self.village()
        for _ in range(40):
            hid = hideseek.start(v)["hid"]
            self.assertEqual(len({(h["x"], h["y"]) for h in hid}), len(hid))

    def test_nobody_plays_in_lessons(self):
        self.assertEqual(hideseek.page(self.village(11, 1))["why"], "the children are all at school")

    def test_nobody_plays_in_the_night(self):
        v = self.village(23)
        self.assertTrue(hideseek.page(v)["why"])
        with self.assertRaises(ValueError):
            hideseek.start(v)
        self.assertIsNone(v.seek)

    def test_nonsense(self):
        v = self.village()
        with self.assertRaises(ValueError):
            hideseek.find(v, "p1", 5)
        one = hideseek.start(v)["hid"][0]["id"]
        for who, took in ((None, 5), ([], 5), ("nobody", 5), (one, None), (one, 0), (one, 2.5), (one, True), (one, "5"), (one, 10 ** 9)):
            with self.assertRaises(ValueError):
                hideseek.find(v, who, took)
        self.assertEqual(v.seek["found"], [])


class SayingHello(unittest.TestCase):
    def village(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        v.run(20)
        resident.move_in(v, MovingIn.FORM)
        v.run(1440 * 2 + 12 * 60)
        return v

    def test_what_they_say(self):
        v = self.village()
        me, gossiped = v.people[v.you["id"]], 0
        for turn in range(30):
            for p in v.living():
                if p is me or p.activity == "asleep":
                    continue
                before = {s["id"]: s["heard"].get(me.id) for s in v.stories}
                says = onfoot.hello(v, p.id)["says"]
                self.assertTrue(says and says[-1] in ".?!", says)
                self.assertNotIn("{", says)
                for s in v.stories:
                    if before[s["id"]] is None and me.id in s["heard"]:
                        self.assertEqual(s["heard"][me.id], s["heard"][p.id])
                        self.assertNotEqual(s["who"], p.id)
                        gossiped += 1
            v.run(20)
        self.assertTrue(gossiped)
        page = onfoot.page(v)
        self.assertTrue(0 < page["met"] <= page["folk"])
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(onfoot.page(again), page)

    def test_going_in(self):
        v = self.village()
        doors = [key for key, place in v.map.places.items() if not place.get("outdoors")]
        for n, door in enumerate(doors + doors):
            got = onfoot.indoors(v, door)
            self.assertTrue(got["says"][-1] in ".”", got["says"])
            self.assertEqual(got["been"], min(n + 1, len(doors)))
        self.assertIn(onfoot.indoors(v, v.people[v.you["id"]].home)["says"], onfoot.YOURS)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(onfoot.page(again)["been"], doors)
        for where in ("green", "pond", "nowhere", None, 4, [], {}):
            with self.assertRaises(ValueError):
                onfoot.indoors(v, where)

    def test_something_lying_about_for_everybody(self):
        drawn = (Path(__file__).parent.parent / "slumber" / "web" / "indoors.js").read_text(encoding="utf-8")
        v = self.village()
        hobbies = {p.hobby for p in v.living() if p.hobby} | set(onfoot.AT_HOME)
        self.assertEqual(hobbies, set(onfoot.AT_HOME))
        for hobby in hobbies:
            self.assertRegex(drawn, f'(?m)^  "?{hobby}"?: \\[')
        for home, things in onfoot.page(v)["hobbies"].items():
            self.assertTrue(0 < len(things) <= 2 and home in v.map.places)

    def test_who_cannot_be_greeted(self):
        v = self.village()
        for who in (v.you["id"], "p99999", None, 3, ["p1"], {}):
            with self.assertRaises(ValueError):
                onfoot.hello(v, who)
        somebody = next(p for p in v.living() if not p.you)
        somebody.activity = "asleep"
        with self.assertRaises(ValueError):
            onfoot.hello(v, somebody.id)

    def test_every_sort_of_line(self):
        self.assertEqual(set(onfoot.MANNER), set(words.TRAITS))
        for lines in [*onfoot.MANNER.values(), *onfoot.SKIES.values(), onfoot.SMALL]:
            self.assertGreaterEqual(len(set(lines)), 2)


class ThePaperVillage(unittest.TestCase):
    def test_who_stands_outside(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        v.run(600)
        resident.move_in(v, MovingIn.FORM)
        saved = v.dumps()
        page = papercraft.page(v)
        self.assertEqual(v.dumps(), saved)
        self.assertEqual(page["mine"], v.people[v.you["id"]].home)
        by_place = {one["id"]: [f["id"] for f in one["folk"]] for one in page["buildings"]}
        self.assertEqual(set(by_place), {place["id"] for place in v.map.places.values() if not place["outdoors"]})
        for place, folk in by_place.items():
            self.assertLessEqual(len(folk), papercraft.MOST)
            if place.startswith("home"):
                self.assertTrue(all(v.people[who].home == place for who in folk))
        self.assertIn(v.you["id"], by_place[page["mine"]])
        self.assertTrue(by_place["shop"] and by_place["school"])

    def test_making_them(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        for n, place in enumerate(("home0", "church", "pub")):
            papercraft.mark(v, place, True)
            papercraft.mark(v, place, True)
            self.assertEqual(papercraft.tally(v), (n + 1, n == 2))
        v = Village.from_dict(json.loads(v.dumps()))
        papercraft.mark(v, "church", False)
        self.assertEqual(papercraft.page(v)["made"], ["home0", "pub"])
        for place, made in (("pond", True), ("home999", True), (None, True), ([], True), ("pub", 1), ("pub", None)):
            with self.assertRaises(ValueError):
                papercraft.mark(v, place, made)
        papercraft.mark(v, "home0", False)
        papercraft.mark(v, "pub", False)
        self.assertEqual(papercraft.tally(v), (0, False))


class SideTwo(unittest.TestCase):
    MENDED = {"hello": '10 FOR N = 1 TO 10\n20 PRINT "HELLO"\n30 NEXT N', "table": basic.MAGAZINE["table"]["text"].replace("N + 7", "N * 7"), "picture": basic.MAGAZINE["picture"]["text"] + "80 CIRCLE 108, 14, 8, 6",
              "guess": basic.MAGAZINE["guess"]["text"].replace("G > S", "?").replace("G < S", "G > S").replace("?", "G < S"), "tune": basic.MAGAZINE["tune"]["text"].replace("12, 11", "11, 12")}

    def says(self, text, *answers):
        got = basic.run(text, "LITTLE HOPING", ["ANN", "BOB"], 3, answers)
        self.assertIn(got.state, ("done", "input"), f"{text}: {got.said}")
        return got.text

    def test_what_it_understands(self):
        for text, said in {
            '10 PRINT 1 / 4; " "; 2 ^ 10; " "; -2 ^ 2; " "; 7 MOD 4; " "; 2 + 3 * 4; " "; (2 + 3) * 4': "0.25 1024 -4 3 14 20\n",
            '10 LET A$ = "HELLO" : PRINT LEFT$(A$, 2) + MID$(A$, 2, 3); RIGHT$(A$, 1); LEN(A$); ASC("A"); CHR$(66)': "HEELLO565B\n",
            '10 PRINT VAL("12 EGGS") + 1; STR$(4) + "2"; INT(-1.5); ABS(-3); SQR(9)': "1342-233\n",
            '10 FOR I = 3 TO 1\n20 PRINT "NEVER"\n30 NEXT I\n40 FOR J = 10 TO 0 STEP -5 : PRINT J; : NEXT J : PRINT "!"': "1050!\n",
            '10 FOR X = 0 TO 1 STEP .1 : PRINT X; " "; : NEXT': "0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1 ",
            '10 FOR A = 1 TO 2 : FOR B = 1 TO 2 : PRINT A * B; : NEXT B : NEXT A': "1224",
            '20 PRINT "B"\n10 PRINT "A"': "A\nB\n",
            '10 GOSUB 40 : PRINT "BACK"\n20 END\n40 PRINT PERSON$(3); " OF "; VILLAGE$ : RETURN': "ANN OF LITTLE HOPING\nBACK\n",
            '10 IF 1 = 2 THEN PRINT "A" : PRINT "B" ELSE PRINT "C"\n20 IF 1 = 1 THEN IF 1 = 2 THEN PRINT 1 ELSE PRINT 2\n30 IF NOT 1 = 2 AND 2 > 1 THEN 50\n40 PRINT "NEVER"\n50 PRINT "D"': "C\n2\nD\n",
            '10 READ A, B$ : PRINT B$; A : RESTORE : READ C : PRINT C\n20 DATA -3, "X"': "X-3\n-3\n",
            '10 PRINT "A", "B"\n20 REM PRINT "NEVER" : PRINT % ~': "A       B\n",
        }.items():
            self.assertEqual(self.says(text), said, text)

    def test_what_it_says_when_there_is_a_mistake(self):
        for text, line, said in (("HELLO", None, "needs a number"), ("10 PRNT 3", 10, "PRNT"), ('10 PRINT "A', 10, "missing"), ("10 GOTO 99", 10, "99"), ("10 REM\n20 PRINT A", 20, "what A is"), ("10 A$ = 3", 10, "words"), ("10 PRINT 1 / 0", 10, "divide"),
                                 ("10 NEXT", 10, "FOR"), ("10 RETURN", 10, "GOSUB"), ("10 READ A", 10, "DATA"), ("10 PRINT 9 ^ 9 ^ 9 ^ 9", 10, "too big"), ("10 PRINT (-8) ^ .5", 10, "number"), ("10 PRINT " + "(" * 90 + "1", 10, "complicated"), ("10 GOSUB 10", 10, "GOSUB"),
                                 ("10 PLOT 1, 1, 9", 10, "0 to 7"), ("10 IF 1", 10, "THEN"), ("10 PRINT 1\n10 PRINT 2", 10, "two lines"), ("10 PRINT 1 2", 10, ";"), ("10 LET PRINT = 3", 10, "a word that I use"), ("10 BEEP 900, 1", 10, "BEEP")):
            got = basic.run(text)
            self.assertEqual((got.state, got.line), ("mistake", line), text)
            self.assertIn(said, got.said)

    def test_nothing_goes_on_for_ever(self):
        for text in ("10 GOTO 10", '10 PRINT "HA"; : GOTO 10', "10 BOX -500, -500, 1000, 1000, 2 : GOTO 10", "10 CIRCLE 60, 30, 900, 2 : GOTO 10", "10 FOR N = 1 TO 2 STEP 0.0000000001 : NEXT", '10 LET A$ = "AB"\n20 LET A$ = A$ + A$ : GOTO 20', "10 BEEP 1, 1 : GOTO 10"):
            got = basic.run(text)
            self.assertEqual(got.state, "endless", text)
            self.assertLessEqual(len(got.events), basic.EVENTS)

    def test_no_program_can_break_it(self):
        words = basic.COMMANDS + sorted(basic.RESERVED) + ["A", "B$", "N", "1", "0", "10", "20", '"HI"'] + list("(),;:=<>+-*/^") + ["99999", ".5"]
        for seed in range(6000):
            dice = random.Random(seed)
            text = "\n".join(f"{n * 10} {dice.choice(basic.COMMANDS)} " + " ".join(dice.choice(words) for _ in range(dice.randint(0, 7))) for n in range(1, dice.randint(2, 6)))
            got = basic.run(text, "V", ["A"], seed, ["1", "x", "inf", ""])
            self.assertEqual(got.state == "mistake", bool(got.said) and got.state != "endless")

    def test_answers(self):
        text = '10 INPUT "AGE"; A\n20 PRINT RND(1000) * 0 + A * 2\n30 INPUT B$\n40 PRINT B$'
        first, second, third = (basic.run(text, luck=5, answers=some) for some in ([], ["ten", "10"], ["ten", "10", "HI"]))
        self.assertEqual([got.state for got in (first, second, third)], ["input", "input", "done"])
        self.assertEqual(third.events[:len(second.events)], second.events)      # so that it can carry on from where it was
        self.assertIn("20\n", second.text)
        self.assertIn("HI\n", third.text)

    def test_the_magazine(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        v.run(600)
        saved = v.dumps()
        basic.page(v)
        self.assertEqual(v.dumps(), saved)
        for n, (tape, one) in enumerate(basic.MAGAZINE.items()):
            self.assertFalse(basic.go(v, tape, one["text"], 1, [])["mended"], tape)
            self.assertEqual(basic.tally(v), (n, False))
            self.assertTrue(basic.go(v, tape, self.MENDED[tape], 1, [])["mended"], tape)
            self.assertFalse(basic.go(v, tape, self.MENDED[tape], 1, [])["mended"], tape)
            compile(one["python"], tape, "exec")
        self.assertEqual(basic.tally(v), (5, True))
        self.assertTrue(any("magazine" in line["text"] for line in v.chronicle))
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(basic.page(v)["tapes"][0]["text"], self.MENDED["hello"])
        basic.keep(v, "hello", basic.MAGAZINE["hello"]["text"])
        self.assertNotIn("hello", v.basic["typed"])

    def test_the_python_says_the_same_thing(self):
        for tape in ("hello", "table"):
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                exec(basic.MAGAZINE[tape]["python"], {})
            self.assertEqual(said.getvalue(), self.says(self.MENDED[tape]))

    def test_the_blank_tapes(self):
        for tape, text in basic.BLANK.items():
            self.assertEqual(basic.run(text, "V", ["A"]).state, "done", tape)

    def test_what_it_will_not_take(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        for tape, text, luck, answers in (("tape9", "", 1, []), (None, "", 1, []), ([], "", 1, []), ("tape1", None, 1, []), ("tape1", "A" * 6001, 1, []), ("tape1", "10 PRINT\0", 1, []), ("tape1", "", True, []), ("tape1", "", -1, []), ("tape1", "", 1, None), ("tape1", "", 1, [1]), ("tape1", "", 1, ["a"] * 201), ("tape1", "", 1, ["a" * 61])):
            with self.assertRaises(ValueError):
                basic.go(v, tape, text, luck, answers)
        self.assertFalse(v.basic and v.basic["done"])


class TheOldComputer(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(600)
        return v

    def type(self, v, *lines):
        for line in lines:
            adventure.enter(v, adventure.page(v)["game"]["number"], line)
        return adventure.page(v)["game"]

    def follow(self, game):
        """Do whatever the hints say, and nothing else."""
        there = dict(CRATE="yard", GOOSE="gate", MACHINE="street", BENCH="shelter", KEY="pond", DOOR="churchyard", MITTEN="tower", CLOCK="tower", STAND="church", SCARECROW="allotments")
        for _ in range(60):
            if game["over"]:
                return
            does = re.findall(r"[A-Z]{2,}(?: [A-Z]+)*(?=[.,])", adventure.hint(game))[-1]
            what = does.split()[1].lower()
            place = game["where"].get(what)
            to = place if does.split()[0] in ("TAKE", "OPEN") and place in adventure.ROOMS else None if does.startswith("OPEN") else there.get(does.split()[-1])
            if to:
                found, edge = {game["room"]: []}, [game["room"]]
                while edge:
                    room = edge.pop(0)
                    for way, beyond in adventure.ROOMS[room][2].items():
                        if beyond not in found:
                            found[beyond] = found[room] + [way]
                            edge.append(beyond)
                for way in found[to]:
                    adventure._obey(game, adventure.CALLED[way])
                self.assertEqual(game["room"], to, does)
            adventure._obey(game, does)
        self.fail(f"the hints go round in circles: {adventure.hint(game)}")

    def test_the_hints_are_enough(self):
        game = adventure._new()
        self.follow(game)
        self.assertEqual((adventure.score(game), sum(adventure.POINTS.values())), (100, 100))

    def test_nobody_can_get_stuck(self):
        verbs, nouns = sorted(adventure.VERB) + sorted(adventure.WAY) * 3 + ["pick up", "put down", "look under"], sorted(adventure.NOUNS) + ["", "", "all", "sideways"]
        for seed in range(120):
            dice, game = random.Random(seed), adventure._new()
            for _ in range(dice.randint(20, 700)):
                typed = f"{dice.choice(verbs)} {dice.choice(nouns)} {dice.choice(['', 'in', 'to', 'with'])} {dice.choice(nouns)}"
                said = adventure._obey(game, typed)
                self.assertTrue(said and all(line and "{" not in line and "None" not in line for line in said), typed)
                if game["over"]:
                    break
            self.follow(game)
            self.assertTrue(game["over"])

    def test_playing_it(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        saved = v.dumps()
        self.assertIsNone(adventure.page(v)["game"])
        self.assertEqual(v.dumps(), saved)
        adventure.load(v)
        game = self.type(v, "Take the radio", "open it?", "OPEN RADIO", "look under the bench", "score", "e")
        self.assertEqual((game["room"], game["score"], game["moves"]), ("green", 5, 5))
        self.assertIn(["place", "On the village green"], game["log"])
        self.assertTrue(any(page == "adventure" for page, _ in unfinished.everything(v)))
        v = Village.from_dict(json.loads(v.dumps()))
        game = self.type(v, "e", "put 10p in machine", "e", "search crate", "turn on the torch", "w", "s", "in", "take all", "out", "n", "w", "n", "feed goose", "s", "s", "get key with net", "n", "n", "n", "unlock door", "n", "x stand", "climb ladder", "take red mitten",
                         "oil clock", "d", "s", "s", "s", "e", "s", "give mitten to scarecrow", "n", "w", "n", "n", "n", "u", "wind clock")
        self.assertEqual((game["over"], game["score"]), (True, 100))
        self.assertEqual(adventure.tally(v), (1, True))
        self.assertTrue(any("The Last Bus" in line["text"] for line in v.chronicle))
        game = self.type(v, "north")
        self.assertIn("RESTART", game["log"][-1][1])
        game = self.type(v, "restart")
        self.assertEqual((game["over"], game["score"], game["moves"]), (False, 0, 0))
        for _ in range(60):
            game = self.type(v, "again", "look")
        self.assertLessEqual(len(game["log"]), adventure.KEEP)

    def test_who_wrote_it(self):
        for seed in range(6):
            page = adventure.page(self.village(seed))
            self.assertTrue(adventure.FIRST <= page["year"] <= adventure.LAST)
        v = self.village()
        for person in v.people.values():
            person.born = "1950-01-01"
        self.assertEqual((adventure.page(v)["author"], adventure.page(v)["year"]), (None, adventure.FALLBACK))

    def test_what_it_will_not_listen_to(self):
        v = self.village()
        with self.assertRaises(ValueError):
            adventure.enter(v, 0, "look")
        adventure.load(v)
        saved, number = v.dumps(), adventure.page(v)["game"]["number"]
        for n, words in ((number + 1, "look"), (True, "look"), (None, "look"), (number, ""), (number, "   "), (number, None), (number, ["look"]), (number, "a" * 61), (number, "look\nlook")):
            with self.assertRaises(ValueError):
                adventure.enter(v, n, words)
        self.assertEqual(v.dumps(), saved)
        for words in ("<b>hello</b>", "???", "……", "the", "éàü 你好", "take", "put", "give", "open", "examine", "go", "'", "10 PRINT HELLO"):
            self.type(v, words)


class FoxAndGeese(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(19 * 60)
        return v

    def test_the_rules(self):
        at = foxgeese.AT
        self.assertEqual((len(foxgeese.SPOTS), foxgeese.SPOTS[foxgeese.FLOCK - 1]), (33, (6, 2)))
        start = frozenset(range(foxgeese.FLOCK))
        self.assertTrue(all(foxgeese.SPOTS[to][1] >= foxgeese.SPOTS[was][1] for was, to in foxgeese.goose_moves(start, foxgeese.DEN)))
        self.assertEqual(sorted(to for _, to in foxgeese.fox_moves(start, foxgeese.DEN)), sorted([at[2, 3], at[4, 3], at[3, 4]]))
        # Two geese with gaps behind them, one after the other, and round a corner. It may stop after the first.
        geese = frozenset([at[3, 4], at[4, 5], at[0, 2], at[1, 2], at[2, 2]])
        found = foxgeese.fox_moves(geese, at[3, 3])
        self.assertIn([at[3, 3], at[3, 5]], found)
        self.assertNotIn([at[3, 3], at[1, 3]], found)
        geese = frozenset([at[3, 4], at[2, 5], at[0, 2], at[1, 2], at[4, 2]])
        self.assertEqual(foxgeese.leap(geese, [at[3, 3], at[3, 5]]), geese - {at[3, 4]})
        geese = frozenset([at[3, 1], at[4, 2], at[0, 2]])
        self.assertIn([at[3, 2], at[5, 2]], foxgeese.fox_moves(geese, at[3, 2]))
        geese = frozenset([at[3, 3], at[4, 4], at[0, 2]])
        self.assertIn([at[3, 2], at[3, 4], at[5, 4]], foxgeese.fox_moves(geese, at[3, 2]))
        self.assertEqual(foxgeese.leap(geese, [at[3, 2], at[3, 4], at[5, 4]]), frozenset([at[0, 2]]))

    def test_whoever_thinks_harder_wins(self):
        for geese, fox, ends in ((3, 1, {"trapped"}), (1, 3, {"eaten", "away"})):
            for seed in range(4):
                game, dice, how = dict(geese=list(range(foxgeese.FLOCK)), fox=foxgeese.DEN, foxs=False, idle=0, turn=0), random.Random(seed), ""
                while not how:
                    how = foxgeese._put(game, foxgeese.choose(frozenset(game["geese"]), game["fox"], game["foxs"], fox if game["foxs"] else geese, dice, game["idle"]), [])
                    self.assertLess(game["turn"], 600)
                self.assertIn(how, ends)

    def test_beating_somebody_from_both_sides(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        for n, side in enumerate(("fox", "geese")):
            for go in range(12):
                who = foxgeese.page(v)["here"][0]["id"]                         # the easiest, because they're in order
                foxgeese.start(v, who, side)
                foxgeese.current(v)["level"] = 1
                while not foxgeese.current(v)["over"]:
                    game = foxgeese.current(v)
                    self.assertEqual(game["foxs"], side == "fox")
                    path = foxgeese.choose(frozenset(game["geese"]), game["fox"], game["foxs"], 3, random.Random(go), game["idle"])
                    foxgeese.play(v, game["turn"], path)
                    if game["turn"] == 6:
                        v = Village.from_dict(json.loads(v.dumps()))
                won = foxgeese.current(v)["over"] == side
                self.assertNotIn("{", foxgeese.current(v)["said"])
                foxgeese.stop(v)
                if won:
                    break
            self.assertTrue(won)
            self.assertEqual(foxgeese.tally(v), (n + 1, n == 1))
        self.assertTrue(any("thirteen geese" in line["text"] for line in v.chronicle))

    def test_two_of_you(self):
        v = self.village()
        saved = v.dumps()
        foxgeese.page(v)
        self.assertEqual(v.dumps(), saved)
        foxgeese.start(v, "friend", "geese")
        dice = random.Random(3)
        for turn in range(5):
            game = foxgeese.page(v)["game"]
            self.assertEqual((game["foxs"], game["said"], game["who"]), (turn % 2 == 1, "", None))
            self.assertEqual(len(foxgeese.play(v, game["turn"], dice.choice(game["moves"]))["steps"]), 1)
        was = foxgeese.page(v)["game"]
        for _ in range(3):                                                    # as often as the two of you can agree on
            foxgeese.play(v, foxgeese.page(v)["game"]["turn"], foxgeese.page(v)["game"]["moves"][0])
            foxgeese.take_back(v, foxgeese.page(v)["game"]["turn"])
        self.assertEqual({key: was[key] for key in foxgeese.KEPT if key in was}, {key: foxgeese.page(v)["game"][key] for key in foxgeese.KEPT if key in was})
        self.assertTrue(any(page == "foxgeese" for page, _ in unfinished.everything(v)))
        while not foxgeese.page(v)["game"]["over"]:
            game = foxgeese.page(v)["game"]
            foxgeese.play(v, game["turn"], dice.choice(game["moves"]))
        self.assertIn(foxgeese.page(v)["game"]["said"], foxgeese.ENDS.values())
        self.assertEqual(foxgeese.tally(v), (0, False))                        # that's between yourselves
        foxgeese.stop(v)

    def test_what_is_against_the_rules(self):
        v = self.village()
        for who, side in (("nobody", "fox"), ("friend", "duck"), ("friend", None), (None, "fox"), ([], "fox")):
            with self.assertRaises(ValueError):
                foxgeese.start(v, who, side)
        with self.assertRaises(ValueError):
            foxgeese.play(v, 0, [0, 1])
        foxgeese.start(v, "friend", "fox")
        saved = v.dumps()
        for turn, path in ((0, [0, 1]), (0, [12, 12]), (1, [12, 19]), (True, [12, 19]), (0, "ab"), (0, None), (0, [12.0, 19]), (0, [[12], 19]), (0, []), (0, [16, 23])):
            with self.assertRaises(ValueError):
                foxgeese.play(v, turn, path)
        with self.assertRaises(ValueError):
            foxgeese.take_back(v, 0)
        with self.assertRaises(ValueError):
            foxgeese.start(v, "friend", "fox")
        self.assertEqual(v.dumps(), saved)


class NoTwoTheSame(unittest.TestCase):
    """The tin on the green once had a function with the same name as the treasure map's, and so nobody could dig up any treasure."""

    def test_nothing_has_the_same_name_as_anything_else(self):
        for file in [*Path(server.__file__).parent.glob("*.py"), Path(__file__)]:
            tree = ast.parse(file.read_text(encoding="utf-8"))
            for scope in [tree] + [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]:
                names = [node.name for node in scope.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
                self.assertEqual([name for name in set(names) if names.count(name) > 1], [], file.name)
        for table in (server.GET, server.POST):
            self.assertEqual(len(set(table.values())), len(table))

    def test_the_spade_goes_to_the_right_place(self):
        class Keeper:
            village = Village(8781, date(2026, 11, 18), warm_up=3)
        v = Keeper.village
        while not treasure.current(v):
            v.run(DAY)
        got = server.POST["/api/treasure"](Keeper, dict(do="mend", strips=[[i, False] for i in range(treasure.STRIPS)]))
        self.assertTrue(got["ok"] and treasure.current(v)["mended"])
        x, y = treasure.current(v)["spot"]
        got = server.POST["/api/treasure"](Keeper, dict(do="dig", x=x, y=y))
        self.assertTrue(got["ok"] and got["found"], got)


class Bowls(unittest.TestCase):
    def village(self, day=date(2027, 6, 7)):
        return Village(5, day, warm_up=3)

    def test_it_goes_where_it_was_meant_to(self):
        for x, y in ((45, 105), (85, 158), (65, 130)):
            for side in (-1, 1):
                aim, far = bowls.way_to(x, y, side)
                woods, jack, film, hit, moved = bowls.roll([], [10, 10], aim, far, side)
                self.assertLess(math.hypot(woods[0][0] - x, woods[0][1] - y), .5)
                self.assertEqual((jack, hit, moved, film[-1]), ([10, 10], False, False, [woods[0], jack]))
        left, right = (bowls.roll([], [10, 10], 0, 130, side)[0][0] for side in (-1, 1))
        self.assertAlmostEqual(left[0] + right[0], bowls.WIDE, delta=.3)
        self.assertGreater(right[0] - 65, 15)                                    # and it does curl
        self.assertEqual(bowls.roll([], [10, 10], 0, 400, 1)[0], [None])         # in the ditch

    def test_knocking_things_about(self):
        dice = random.Random(3)
        woods, jack, _, hit, _ = bowls.roll([[65, 100]], [10, 10], *bowls.way_to(65, 118, 1), 1)
        self.assertTrue(hit and woods[0][1] > 100)
        self.assertTrue(bowls.roll([], [65, 100], *bowls.way_to(65, 112, 1), 1)[4])
        for _ in range(40):
            woods, jack = [], [65, 130]
            for _ in range(6):
                woods, jack, _, _, _ = bowls.roll(woods, jack, dice.gauss(0, .15), dice.uniform(100, 190), dice.choice((-1, 1)), film=False)
            there = [w for w in woods if w]
            self.assertTrue(all(0 <= p[0] <= bowls.WIDE and 0 <= p[1] <= bowls.LONG for p in there + [jack]))
            self.assertTrue(all(math.dist(a, b) > 2 * bowls.WOOD - .6 for a, b in itertools.combinations(there, 2)))

    def test_what_it_is_worth(self):
        jack = [65, 130]
        self.assertEqual(bowls.worth([[65, 120], [65, 145], [75, 130], [65, 100]], [0, 1, 0, 1], jack), (0, 2, 10))
        self.assertEqual(bowls.worth([None, [65, 145]], [0, 1], jack), (1, 1, 15))
        self.assertEqual(bowls.worth([None, None], [0, 1], jack), (None, 0, None))

    def play(self, v, wide, seed=1):
        """A whole game, by somebody who isn't bad at it."""
        dice = random.Random(seed)
        while not v.bowls["game"]["done"]:
            game = v.bowls["game"]
            if game["measured"]:
                bowls.onwards(v, game["n"])
                continue
            side = dice.choice((-1, 1))
            aim, far = bowls.way_to(*game["jack"], side)
            aim, hard = math.degrees(aim + dice.gauss(0, wide)) * 10, (far + dice.gauss(0, wide * 200) - bowls.NEAREST) / (bowls.FURTHEST - bowls.NEAREST) * bowls.HARDEST
            got = bowls.bowl(v, game["n"], round(max(-400, min(400, aim))), round(max(0, min(1000, hard))), side)
            self.assertIn(len(got["films"]), (1, 2))
        return bowls.page(v)

    def test_a_whole_game(self):
        v = self.village()
        saved = v.dumps()
        self.assertEqual((bowls.page(v)["game"], bowls.page(v)["inside"], v.dumps()), (None, False, saved))
        for n in range(12):
            bowls.start(v)
            with self.assertRaises(ValueError):
                bowls.start(v)
            game = self.play(v, .01, n)["game"]
            self.assertTrue(4 <= len(game["card"]) <= bowls.MOST_ENDS)
            self.assertTrue(all(0 in end and max(end) <= bowls.WOODS for end in game["card"]))
        d = bowls.page(v)
        self.assertEqual(d["played"], 12)
        self.assertGreater(d["won"], 6)
        self.assertEqual(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "bowls")["star"], True)
        self.assertEqual(sum("bowls" in line["text"] for line in v.chronicle), 1)       # it's only news once
        self.assertEqual(bowls.page(Village.from_dict(json.loads(v.dumps()))), d)

    def test_nonsense(self):
        v = self.village()
        for wrong in (lambda: bowls.stop(v), lambda: bowls.bowl(v, 0, 0, 500, 1), lambda: bowls.onwards(v, 0)):
            with self.assertRaises(ValueError):
                wrong()
        bowls.start(v)
        before = v.dumps()
        for n, aim, hard, side in ((1, 0, 500, 1), (0, 401, 500, 1), (0, 0, 1001, 1), (0, 0, -1, 1), (0, 0, 500, 0), (0, .5, 500, 1), (0, 0, None, 1), (False, 0, 500, 1), (0, 0, 500, True), (0, "0", 500, 1)):
            with self.assertRaises(ValueError):
                bowls.bowl(v, n, aim, hard, side)
        with self.assertRaises(ValueError):
            bowls.onwards(v, 0)
        self.assertEqual(v.dumps(), before)
        again = Village.from_dict(json.loads(before))
        self.assertEqual(bowls.bowl(v, 0, 0, 500, 1), bowls.bowl(again, 0, 0, 500, 1))
        self.assertIn("bowls with", dict(unfinished.everything(v))["bowls"])
        bowls.stop(v)
        self.assertEqual(unfinished.everything(v), [])

    def test_in_the_winter(self):
        v = self.village(date(2027, 1, 12))
        self.assertIn("carpet", bowls.start(v)["said"])
        self.assertTrue(bowls.page(v)["game"]["inside"])
        v.people[v.bowls["game"]["who"]].alive = False
        self.assertIsNone(bowls.page(v)["game"])
        self.assertTrue(bowls.start(v)["said"])


class TheCarPark(unittest.TestCase):
    def test_everybody_can_get_out(self):
        self.assertEqual((len(carpark.MUDDLES), carpark.EACH), (60, 20))
        self.assertEqual(len({str(vehicles) for _, _, vehicles in carpark.MUDDLES}), 60)
        for field, least, vehicles in carpark.MUDDLES:
            squares = [square for vehicle in vehicles for square in carpark._squares(vehicle, vehicle[3])]
            self.assertEqual(len(squares), len(set(squares)))
            self.assertEqual(vehicles[0][:3], [True, carpark.GATE, 2])
            where = [vehicle[3] for vehicle in vehicles]
            way = carpark.quickest(vehicles, where)
            self.assertEqual(len(way), least)
            for which, to in way:
                self.assertIn((which, to), set(carpark._slides(vehicles, where)))
                where[which] = to
            self.assertTrue(carpark.out(vehicles, where))
        for field in range(3):
            lots = [least for f, least, _ in carpark.MUDDLES if f == field]
            self.assertEqual(lots, sorted(lots))

    def way(self, n):
        return [list(move) for move in carpark.quickest(carpark.MUDDLES[n][2], [vehicle[3] for vehicle in carpark.MUDDLES[n][2]])]

    def test_twelve_of_them(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        v.run(10 * 60)
        me = resident.move_in(v, MovingIn.FORM)
        saved = v.dumps()
        self.assertEqual((carpark.page(v)["done"], carpark.muddle(v, 0)["n"]), (0, 0))
        self.assertEqual(v.dumps(), saved)
        self.assertEqual(carpark.muddle(v, 20), carpark.muddle(Village.from_dict(json.loads(v.dumps())), 20))
        stars = []
        for n in [*range(11), 20, 40]:
            stars.append(carpark.leave(v, n, self.way(n), False)["star"])
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual((stars.count(True), stars[-1], carpark.tally(v)), (1, True, (13, True)))
        self.assertTrue(any("Steward" in line["text"] and me.name in line["text"] for line in v.chronicle))
        self.assertEqual([field["next"] for field in carpark.page(v)["fields"]], [11, 21, 41])

    def test_the_steward(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        moves = []
        for left in range(carpark.MUDDLES[0][1], 0, -1):
            says = carpark.hint(v, 0, moves)
            self.assertEqual(says["left"], left)
            moves.append([says["which"], says["to"]])
        with self.assertRaises(ValueError):
            carpark.hint(v, 0, moves)
        carpark.leave(v, 0, moves, True)
        self.assertEqual(carpark.page(v)["fields"][0]["muddles"][0]["took"], 0)
        slow = [[1, to] for to in [to for which, to in carpark._slides(carpark.MUDDLES[0][2], [q[3] for q in carpark.MUDDLES[0][2]]) if which == 1][:1]]
        slow = slow + [[1, carpark.MUDDLES[0][2][1][3]]] if slow else []
        for extra, best in ((slow, len(moves) + len(slow)), ([], len(moves)), (slow, len(moves))):
            carpark.leave(v, 0, extra + moves, False)
            self.assertEqual(carpark.page(v)["fields"][0]["muddles"][0]["took"], best)

    def test_what_is_not_allowed(self):
        v = Village(5, date(2027, 6, 1), warm_up=0)
        saved, way = v.dumps(), self.way(0)
        for n, moves, helped in ((0, [], False), (0, way[:-1], False), (1, self.way(1), False), (60, [], False), (-1, [], False), ("0", way, False), (True, way, False), (0, way, 1), (0, way, None), (0, None, False), (0, [[0, 4]], False),
                                 (0, [[0, 99]], False), (0, [[99, 0]], False), (0, [["0", 1]], False), (0, [[0, True]], False), (0, [[0]], False), (0, ["ab"], False), (0, way * 200, False)):
            with self.assertRaises(ValueError):
                carpark.leave(v, n, moves, helped)
        self.assertEqual(v.dumps(), saved)

    def test_there_is_a_picture_of_each(self):
        script = (Path(server.__file__).parent / "web" / "carpark.js").read_text(encoding="utf-8")
        for sort in [*carpark.CALLED, *(key for key, *_ in carpark.LEAVING)]:
            self.assertIn(f" {sort}: () => ", script)


class OnTheRoadOnFoot(unittest.TestCase):
    def test_everything_that_goes_past_is_solid(self):
        web = Path(server.__file__).parent / "web"
        script = (web / "vehicles.js").read_text(encoding="utf-8")
        shapes, names = script.split("ROAD_SIZE")[0], script.split("MINDED = ")[1].split("}")[0]
        for kind in [*traffic.THINGS, "car"]:
            self.assertIn(f"\n  {kind}: [[", shapes)
            self.assertIn(f"{kind}: \"", names)
        self.assertNotIn("cardFor(`road", (web / "onfoot.js").read_text(encoding="utf-8"))


class TheDetector(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(10 * 60)
        return v

    def test_where_it_all_is(self):
        for seed in range(1, 13):
            v = self.village(seed)
            seen, rows = onfoot._reach(v)
            spots = detector.buried(v)
            self.assertEqual(len(spots), detector.BURIED)
            for spot in spots:
                x, y = int(spot["x"]), int(spot["y"])
                self.assertIn(rows[y][x], ".g")
                self.assertLessEqual(seen[x, y], detector.TOO_FAR)
                self.assertFalse(any(other is not spot and abs(other["x"] - spot["x"]) + abs(other["y"] - spot["y"]) <= detector.APART for other in spots))
            self.assertEqual(spots, detector.buried(Village.from_dict(json.loads(v.dumps()))))

    def test_filling_the_tray(self):
        v = self.village()
        me = resident.move_in(v, MovingIn.FORM)
        saved = v.dumps()
        self.assertEqual((detector.page(v)["many"], detector.page(v)["left"], len(detector.page(v)["things"])), (0, detector.BURIED, len(detector.FINDS)))
        self.assertEqual(v.dumps(), saved)
        came_up, stars = [], 0
        while len(came_up) < len(detector.FINDS):
            before = detector.buried(v)
            for n in range(detector.BURIED):
                got = detector.dig(v, v.minute // DAY, n)
                self.assertTrue(got["name"])
                self.assertFalse(got["key"] and n >= detector.GOOD)
                if got["key"]:
                    came_up.append(got["key"])
                    stars += got["star"]
                    self.assertEqual(got["many"], len(came_up))
                    self.assertEqual(bool(got["back"]), bool(detector.FINDS[got["key"]][2]))
            self.assertEqual(detector.page(v)["left"], 0)
            v = Village.from_dict(json.loads(v.dumps()))
            v.run(DAY)
            self.assertEqual(detector.page(v)["left"], detector.BURIED)
            self.assertNotEqual(before, detector.buried(v))
        self.assertEqual((len(set(came_up)), stars, detector.tally(v)), (len(detector.FINDS), 1, (len(detector.FINDS), True)))
        self.assertEqual(detector.dig(v, v.minute // DAY, 0)["key"], "")           # there's only one of each
        self.assertTrue(any("lost years ago" in line["text"] and me.name in line["text"] for line in v.chronicle))

    def test_what_is_not_allowed(self):
        v = self.village()
        today, saved = v.minute // DAY, v.dumps()
        for day, n in ((today, 8), (today, -1), (today, True), (today, "1"), (today, None), (today, 1.0), (today, [1]), (today - 1, 1), (None, 1), (str(today), 1), (True, 1)):
            with self.assertRaises(ValueError):
                detector.dig(v, day, n)
        self.assertEqual(v.dumps(), saved)
        detector.dig(v, today, 1)
        with self.assertRaises(ValueError):
            detector.dig(v, today, 1)

    def test_there_is_a_picture_of_each(self):
        script = (Path(server.__file__).parent / "web" / "detector.js").read_text(encoding="utf-8")
        for key in [*detector.FINDS, "junk"]:
            self.assertIn(f"\n  {key}(c) ", script)


class Snowballs(unittest.TestCase):
    def village(self, snow=9):
        v = Village(5, date(2027, 1, 10), warm_up=0)
        v.run(12 * 60)
        v.weather["snow"] = snow
        return v

    def test_getting_ten_people(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        saved = v.dumps()
        self.assertEqual(snowballs.page(v), dict(lying=True, hit=0, enough=snowballs.STAR, star=False))
        self.assertEqual(v.dumps(), saved)
        awake = [p for p in v.living() if p.activity != "asleep" and not p.you]
        vicar = next(p for p in awake if p.job == "vicar")
        others = [p for p in awake if p is not vicar][:snowballs.STAR - 1]
        for n, person in enumerate([vicar] + others):
            got = snowballs.hit(v, person.id)
            self.assertEqual((got["first"], got["hit"], got["star"]), (True, n + 1, n + 1 == snowballs.STAR))
            self.assertFalse(snowballs.hit(v, person.id)["first"])
            if person.age(v.today()) < 5:
                self.assertFalse(got["back"])
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(snowballs.tally(v), (snowballs.STAR, True))
        self.assertEqual(sum("hit the vicar" in line["text"] for line in v.chronicle), 1)

    def test_everybody_has_something_to_say(self):
        self.assertEqual(set(snowballs.WAYS), set(words.TRAITS))
        for line in sum(snowballs.WAYS.values(), snowballs.CHILD + snowballs.TINY + snowballs.OLD + snowballs.VICAR + snowballs.ANYBODY):
            self.assertRegex(line, r"[.!?]$")

    def test_what_is_not_allowed(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        somebody = next(p for p in v.living() if p.activity != "asleep" and not p.you)
        saved = v.dumps()
        for who in ("nobody", None, 3, [], {}, True, v.you["id"]):
            with self.assertRaises(ValueError):
                snowballs.hit(v, who)
        self.assertEqual(v.dumps(), saved)
        v.weather["snow"] = 0
        self.assertFalse(snowballs.page(v)["lying"])
        with self.assertRaises(ValueError):
            snowballs.hit(v, somebody.id)


class Fences(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(12 * 60)
        return v

    def test_the_board(self):
        self.assertEqual((fences.PLOTS % 2, fences.FENCES), (1, 60))
        self.assertEqual({len(set(around)) for around in fences.ROUND}, {4})
        self.assertEqual(sorted(len(beside) for beside in fences.BESIDE), [1] * 20 + [2] * 40)
        up = set(fences.ROUND[0]) - {fences.ROUND[0][1]}
        self.assertEqual(fences.closes(up, fences.ROUND[0][1]), [0])
        self.assertEqual(fences.ROUND[0][1], fences.ROUND[5][0])

    def test_giving_two_away(self):
        """A row of three plots along the top, with one end shut: take one, and then leave two, but only when it's worth it."""
        way = [fences.ROUND[n][3] for n in range(4)]                            # the gaps between the plots along the top row
        up = set(range(fences.FENCES)) - {way[0], way[1], way[2]} - {fences.ROUND[n][3] for n in (20, 21, 22)}
        up |= {fences.ROUND[0][2]}
        self.assertEqual(len(fences._left(up)), 6)
        self.assertEqual(fences._safe(up), [])
        first = fences.choose(up, 3, random.Random(1))
        self.assertTrue(fences.closes(up, first))
        self.assertEqual(fences.choose(up, 2, random.Random(1)), min(f for f in fences._left(up) if fences.closes(up, f)))

    def test_whoever_is_better_wins(self):
        for good, bad in ((3, 2), (2, 1)):
            won = 0
            for seed in range(20):
                dice, game = random.Random(seed), dict(up=[], plots=[-1] * fences.PLOTS, turn=seed % 2, over=False)
                while not game["over"]:
                    fences._put(game, fences.choose(set(game["up"]), (good, bad)[game["turn"]], dice), [])
                self.assertNotIn(-1, game["plots"])
                won += game["plots"].count(0) > game["plots"].count(1)
            self.assertGreaterEqual(won, 16)

    def test_beating_three_different_people(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        for n in range(fences.STAR):
            for go in range(8):
                who = fences.page(v)["here"][n]["id"]
                fences.start(v, who, 3)
                fences.current(v)["level"] = 1
                while not fences.current(v)["over"]:
                    game = fences.current(v)
                    self.assertEqual(game["turn"], 0)
                    fences.play(v, game["moves"], fences.choose(set(game["up"]), 3, random.Random(go)))
                    if game["moves"] == 5:
                        v = Village.from_dict(json.loads(v.dumps()))
                self.assertNotIn("{", fences.current(v)["said"])
                won, _ = fences.current(v)["plots"].count(0) > 12, fences.stop(v)
                if won:
                    break
            self.assertEqual(fences.tally(v), (n + 1, n + 1 == fences.STAR))
        self.assertTrue(any("at fences" in line["text"] or "have fenced" in line["text"] for line in v.chronicle))

    def test_two_of_you(self):
        v, dice = self.village(), random.Random(3)
        saved = v.dumps()
        fences.page(v)
        self.assertEqual(v.dumps(), saved)
        fences.start(v, "friend", 0)
        fences.play(v, 0, 0)
        self.assertEqual(fences.page(v)["game"]["turn"], 1)
        fences.take_back(v, 1)
        self.assertEqual((fences.page(v)["game"]["up"], fences.page(v)["game"]["turn"]), ([], 0))
        self.assertTrue(any(page == "fences" for page, _ in unfinished.everything(v)))
        while not fences.page(v)["game"]["over"]:
            game = fences.page(v)["game"]
            self.assertEqual(len(fences.play(v, game["moves"], dice.choice(fences._left(game["up"])))["steps"]), 1)
        self.assertEqual(sum(fences.page(v)["game"]["score"]), fences.PLOTS)
        self.assertEqual(fences.tally(v), (0, False))                          # that's between yourselves
        fences.stop(v)

    def test_what_is_against_the_rules(self):
        v = self.village()
        for who, crop in (("nobody", 0), ("friend", 6), ("friend", -1), ("friend", True), ("friend", "leek"), (None, 0), ([], 0)):
            with self.assertRaises(ValueError):
                fences.start(v, who, crop)
        with self.assertRaises(ValueError):
            fences.play(v, 0, 0)
        fences.start(v, "friend", 0)
        saved = v.dumps()
        for moves, fence in ((0, 60), (0, -1), (1, 3), (False, 3), (0, True), (0, "3"), (0, None), (0, 3.0), (0, [3])):
            with self.assertRaises(ValueError):
                fences.play(v, moves, fence)
        for wrong in (lambda: fences.take_back(v, 0), lambda: fences.start(v, "friend", 0)):
            with self.assertRaises(ValueError):
                wrong()
        self.assertEqual(v.dumps(), saved)
        fences.play(v, 0, 7)
        with self.assertRaises(ValueError):
            fences.play(v, 1, 7)


class TheConjuror(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(12 * 60)
        return v

    def test_every_trick_works_every_time(self):
        v, dice = self.village(), random.Random(7)
        saved = v.dumps()
        for number in range(1, conjuror.TOP + 1):
            self.assertEqual(conjuror.show(v, "six", [int(number in card) for card in conjuror.CARDS]), dict(answer=number))
        pack = [card for row in zip(*conjuror.page(v)["piles"]) for card in row]
        for card in pack:
            told, piles = [], conjuror.page(v)["piles"]
            for _ in range(3):
                told.append(next(n for n in range(3) if card in piles[n]))
                got = conjuror.show(v, "piles", told)
                piles = got.get("piles")
            self.assertEqual(got, dict(answer=card))
        for _ in range(500):
            figures = [dice.randint(0, 9) for _ in range(4)]
            one, other = (int("".join(map(str, some))) for some in (figures, dice.sample(figures, 4)))
            left = [figure for figure in str(abs(one - other))]
            if len(left) > 1:
                gone = dice.choice([figure for figure in left if figure != "0"])
                left.remove(gone)
                self.assertEqual(conjuror.show(v, "nines", "".join(left)), dict(answer=int(gone)))
            cards = dice.sample(range(52), 5)
            got = conjuror.show(v, "five", cards)
            self.assertTrue(got["right"])
            self.assertEqual(sorted(got["shown"] + [got["answer"]]), sorted(cards))
            tiles, turned = conjuror.show(v, "tiles", [dice.randint(0, 1) for _ in range(25)])["tiles"], dice.randrange(36)
            tiles[turned] ^= 1
            self.assertEqual(conjuror.show(v, "tiles", tiles), dict(answer=turned))
        self.assertEqual(conjuror.work_out([34, 1, 25, 4]), 36)                 # the one in the explanation: the jack of hearts
        self.assertEqual(v.dumps(), saved)

    def right(self, v, trick):
        """Do it as the explanation says, from nothing but what's on the page."""
        turn = conjuror.page(v)["turn"]
        if trick == "six":
            return sum(card[0] for card, yes in zip(conjuror.CARDS, turn["told"]) if yes)
        if trick == "piles":
            for _ in range(3):
                conjuror.gather(v, conjuror.page(v)["turn"]["pile"])
            self.assertIsNone(conjuror.page(v)["turn"]["told"])
            return 10
        if trick == "nines":
            return next(n for n in range(1, 10) if (sum(turn["told"]) + n) % 9 == 0)
        return conjuror.work_out(turn["told"]) if trick == "five" else conjuror.odd_one(turn["told"])

    def test_doing_them_yourself(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        for n, trick in enumerate(conjuror.TRICKS):
            for go in range(6):
                conjuror.begin(v, trick)
                self.assertNotIn("answer", conjuror.page(v)["turn"])
                v = Village.from_dict(json.loads(v.dumps()))
                got = conjuror.answer(v, trick, self.right(v, trick))
                self.assertTrue(got["won"], (trick, got))
                self.assertNotIn("{", got["said"])
            self.assertEqual(conjuror.tally(v), (n + 1, n == 4))
            conjuror.begin(v, trick)
            said = self.right(v, trick)
            self.assertFalse(conjuror.answer(v, trick, said - 1 if said > 1 else said + 1)["won"])
        self.assertEqual(sum("conjuring tricks" in line["text"] for line in v.chronicle), 1)
        self.assertTrue(any("wouldn’t say how" in m[3] for p in v.living() for m in p.memories))

    def test_what_cannot_be_done(self):
        v = self.village()
        for trick, told in (("six", [0] * 6), ("six", [1] * 6), ("six", [True] * 6), ("six", [1] * 5), ("six", None), ("piles", [3]), ("piles", [0] * 4), ("piles", "012"), ("nines", ""), ("nines", "12345"), ("nines", "1a"), ("nines", "²"), ("nines", 375), ("five", [1, 1, 2, 3, 4]), ("five", [1, 2, 3, 4]), ("five", [1, 2, 3, 4, 52]),
                            ("tiles", [0] * 36), ("tiles", [0] * 24), ("tiles", [2] * 25), ("sawing", []), (None, [])):
            with self.assertRaises(ValueError):
                conjuror.show(v, trick, told)
        for trick in ("six", "piles"):
            with self.assertRaises(ValueError):
                conjuror.answer(v, trick, 5)
        with self.assertRaises(ValueError):
            conjuror.begin(v, "sawing")
        conjuror.begin(v, "piles")
        saved = v.dumps()
        for middle in (3, -1, True, None):
            with self.assertRaises(ValueError):
                conjuror.gather(v, middle)
        with self.assertRaises(ValueError):
            conjuror.answer(v, "piles", 10)                                   # not until they've been picked up three times
        with self.assertRaises(ValueError):
            conjuror.answer(v, "six", 10)
        self.assertEqual(v.dumps(), saved)


class ThePaperRound(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_the_shortest_way_is_the_shortest(self):
        dice = random.Random(4)
        doors = ["a", "b", "c", "d", "e", "f", "g"]
        for n in range(6):
            far = {}
            for one in ["shop"] + doors:
                for other in ["shop"] + doors:
                    far[one, other] = far.get((other, one), dice.randint(3, 30))
            asks = [dict(how=how, a=a, b=b) for how, (a, b) in zip(dice.sample(sorted(paperround.ASKS), n % 4), (("a", "b"), ("c", "d"), ("e", "f")))]
            order, total = paperround.shortest(far, doors, asks)
            lengths = [sum(far[x, y] for x, y in zip(("shop",) + way, way + ("shop",))) for way in itertools.permutations(doors) if all(paperround.suits(one, way) for one in asks)]
            self.assertEqual(total, min(lengths))
            self.assertTrue(all(paperround.suits(one, order) for one in asks))
        self.assertEqual(paperround.shortest(far, doors, [dict(how="early", a="a", b=""), dict(how="late", a="a", b="")])[0], None)

    def test_every_round_can_be_done(self):
        for seed in (1, 5, 8):
            v = self.village(seed)
            saved = v.dumps()
            for day in range(6):
                game = paperround._set_out(v, day, paperround._houses(v))
                self.assertEqual((len(game["doors"]), len(game["asks"])), (8, 3))
                for one in game["asks"]:                                       # everything that's asked for makes a difference
                    self.assertLess(paperround.shortest(game["far"], game["doors"], [other for other in game["asks"] if other is not one])[1], game["best"])
                for (a, b), way in game["ways"].items():
                    self.assertTrue(all(abs(x - p) + abs(y - q) == 1 and v.map.get(p, q) in "#=," for (x, y), (p, q) in zip(way, way[1:])))
            paperround.page(v)
            self.assertEqual(v.dumps(), saved)

    def test_a_week_on_the_bicycle(self):
        v = self.village()
        resident.move_in(v, MovingIn.FORM)
        for n in range(5):
            game, _ = paperround.todays(v)
            self.assertFalse(paperround.is_done(v))
            order = paperround.shortest(game["far"], game["doors"], game["asks"])[0]
            wrong = next(way for way in itertools.permutations(game["doors"]) if not all(paperround.suits(one, way) for one in game["asks"]))
            self.assertFalse(paperround.go(v, list(wrong), game["day"])["won"])
            self.assertEqual(paperround.tally(v)[0], n)
            longer = next(list(way) for way in itertools.permutations(game["doors"]) if all(paperround.suits(one, way) for one in game["asks"])
                          and sum(game["far"][x, y] for x, y in zip(("shop",) + way, way + ("shop",))) > game["best"])
            got = paperround.go(v, longer, game["day"])
            self.assertEqual((got["won"], got["perfect"], paperround.is_done(v)), (True, False, False))
            for _ in range(2):                                                # doing it again is no use to anybody
                self.assertTrue(paperround.go(v, order, game["day"])["perfect"])
            self.assertTrue(paperround.go(v, longer, game["day"])["won"])
            self.assertTrue(paperround.is_done(v))
            self.assertEqual(paperround.tally(v), (n + 1, n == 4))
            v = Village.from_dict(json.loads(v.dumps()))
            v.run(DAY)
        self.assertEqual(sum("paper round" in line["text"] for line in v.chronicle), 2)
        self.assertTrue(any("brought the paper" in m[3] for p in v.living() for m in p.memories))
        with self.assertRaises(ValueError):
            paperround.go(v, order, game["day"])                              # yesterday's

    def test_what_cannot_be_delivered(self):
        v = self.village()
        d = paperround.page(v)
        doors = [one["id"] for one in d["doors"]]
        for order, day in ((doors[:7], d["day"]), (doors + doors[:1], d["day"]), (doors[:7] + ["pub"], d["day"]), (doors, d["day"] + 1), (doors, True), (doors, None), (None, d["day"]), ("home1", d["day"]), ([1] * 8, d["day"]), ([[]], d["day"]), ([], d["day"])):
            with self.assertRaises(ValueError):
                paperround.go(v, order, day)
        self.assertIsNone(v.paperround)


class TheDrawingRobot(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_every_picture(self):
        v = self.village()
        saved, known = v.dumps(), set()
        d = robot.page(v)
        self.assertEqual((len(d["pictures"]), d["wall"], v.dumps()), (13, [], saved))
        films = [robot.draw(one["answer"])[0] for one in robot.PICTURES]
        for n, one in enumerate(robot.PICTURES):
            known |= set(one["new"])
            for word in list(robot.WORDS) + ["for", "while", "if", "else", "def"]:
                if re.search(rf"\\b{word}\\b", one["answer"]):
                    self.assertIn(word, known, one["name"])                   # nobody is asked for what they haven't been told
            self.assertEqual([m for m, film in enumerate(films) if robot.alike(films[n], film)], [n])
            got = robot.go(v, n, one["answer"])
            self.assertTrue(got["won"], one["name"])
            self.assertGreaterEqual(robot.draw(one["answer"])[2], one["best"])
            self.assertEqual(robot.tally(v), (n + 1, n == 11))
            v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(sum("drawing robot can now" in line["text"] for line in v.chronicle), 1)

    def test_a_copy_can_be_done_any_way_you_like(self):
        square = robot.PICTURES[2]["answer"]
        other = "penup()\nforward(37)\npendown()\ncolor('red')\nleft(90)\nfor n in range(4):\n    for bit in range(10):\n        forward(100 / 10)\n    right(90)"
        self.assertTrue(robot.alike(robot.draw(other)[0], robot.draw(square)[0]))
        for wrong in ("for n in range(3):\n    forward(100)\n    left(90)", "for n in range(4):\n    forward(90)\n    left(90)", square + "\nleft(45)\nforward(50)"):
            self.assertFalse(robot.alike(robot.draw(wrong)[0], robot.draw(square)[0]), wrong)

    def test_what_it_says_when_it_goes_wrong(self):
        for code, words, line in (("forward", "needs its brackets", 1), ("forward()", "how far", 1), ('forward("a")', "a word", 1), ("color(red)", 'like this: "red"', 1), ('color("mauve")', "hasn’t got that one", 1), ("while True:\n    left(1)", "gone flat", 2),
                                  ("forward(9999)", "out of the door", 1), ("for n in range(3):\n    forword(10)", "Did you mean forward?", 2), ("import os", "doesn’t know about", 1), ("x = 1 / 0", "between nobody", 1), ("width(0)", "brush", 1), ("randint(6, 1)", "goes first", 1),
                                  ("for n in range(9 / 3):\n    left(1)", "whole number of times", 1), ('forward(1)\nif "a" < 3:\n    pass', "bigger than a number", 2), ("penup()\nforward(3)", "nothing on the paper", None), ("open('x')", "doesn’t know how to", 1), ("().__class__", "can’t work that out", 1)):
            trouble = robot.draw(code)[1]
            self.assertIn(words, trouble.said, code)
            self.assertEqual(trouble.line, line, code)
            self.assertNotIn("float", trouble.said)

    def test_the_wall(self):
        v = self.village()
        got = robot.go(v, 12, robot.FREE, 7)
        self.assertEqual((got["won"], got["drawn"], robot.tally(v)), (False, True, (0, False)))
        compile(got["real"], "drawing.py", "exec")
        self.assertNotIn("randint", got["real"])
        lucky = "for n in range(9):\n    forward(randint(10, 90))\n    left(100)"
        self.assertIn("from random import randint", robot.real(lucky))
        for n in range(10):
            self.assertIn("on the wall", robot.hang(v, lucky, n, f"  Number   {n} "))
        v = Village.from_dict(json.loads(v.dumps()))
        wall = robot.page(v)["wall"]
        self.assertEqual([one["name"] for one in wall], [f"Number {n}" for n in range(9, 1, -1)])
        self.assertNotEqual(wall[0]["lines"], wall[1]["lines"])
        self.assertEqual(robot.page(v)["wall"], wall)                         # the same numbers come out of the hat every time
        robot.take_down(v, wall[0]["n"])
        self.assertEqual(len(robot.page(v)["wall"]), 7)
        saved = v.dumps()
        for wrong in ((lucky, 5, "again"), (lucky, -1, ""), (lucky, True, ""), ("", 1, ""), (None, 1, ""), ("left(", 1, ""), (lucky, 50, "<b>"), (lucky, 50, None), (lucky, 50, "x" * 31), ("x" * 2001, 1, "")):
            with self.assertRaises(ValueError):
                robot.hang(v, *wrong)
        for wrong in ((13, "left(1)", 0), (True, "left(1)", 0), (0, "  ", 0), (0, None, 0), (0, "left(1)", "3")):
            with self.assertRaises(ValueError):
                robot.go(v, *wrong)
        with self.assertRaises(ValueError):
            robot.take_down(v, 99)
        self.assertEqual(v.dumps(), saved)


class TheHedgeMaze(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_the_hedges(self):
        for seed in (3, 8):
            v = self.village(seed)
            for n in range(1, 60):
                ways, lost, corners, _, there = maze._maze(v, n)
                far = maze.steps_from(ways, maze.DOOR)
                self.assertEqual(len(far), maze.SIZE ** 2)                    # there's nowhere that you can't get to
                self.assertGreaterEqual(far[maze.MIDDLE], maze.SHORTEST)
                self.assertEqual(len({at for _, at in lost} | set(corners) | {maze.DOOR, maze.MIDDLE}), 7)
                for y in range(maze.SIZE):
                    for x in range(maze.SIZE):
                        for way, (dx, dy) in enumerate(maze.WAYS):
                            if ways[y][x] >> way & 1:
                                self.assertTrue(0 <= x + dx < maze.SIZE and 0 <= y + dy < maze.SIZE and ways[y + dy][x + dx] >> (way + 2) % 4 & 1)

    def test_finding_everything(self):
        v = self.village()
        saved = v.dumps()
        d = maze.page(v)
        self.assertEqual((d["number"], d["done"], [one["found"] for one in d["lost"]], sum(p["knows"] for p in d["people"]), v.dumps()), (1, 0, [False] * 3, 1, saved))
        self.assertEqual(maze.page(v), d)
        least = maze.steps_from(d["ways"], maze.DOOR)[maze.MIDDLE]
        for wrong in ((1, least - 1), (2, 50), (True, 50), (1, "50"), (1, None), (1, 50.0), (1, 10 ** 9)):
            with self.assertRaises(ValueError):
                maze.middle(v, *wrong)
        for wrong in ((1, 3), (1, -1), (1, True), (2, 0), (1, None), ("1", 0)):
            with self.assertRaises(ValueError):
                maze.find(v, *wrong)
        self.assertEqual(v.dumps(), saved)
        maze.find(v, 1, 0)
        with self.assertRaises(ValueError):
            maze.find(v, 1, 0)
        self.assertIn("in the middle", maze.middle(v, 1, least + 9))
        with self.assertRaises(ValueError):
            maze.middle(v, 1, least + 9)
        v = Village.from_dict(json.loads(v.dumps()))
        maze.find(v, 1, 2)
        self.assertEqual(maze.tally(v), (1, False))
        self.assertIn("that’s everything", maze.find(v, 1, 1))
        self.assertEqual((maze.tally(v), sum("middle of the maze" in line["text"] for line in v.chronicle)), ((1, True), 1))
        maze.another(v)
        new = maze.page(v)
        self.assertEqual((new["number"], new["done"], new["star"], any(one["found"] for one in new["lost"]), new["ways"] == d["ways"]), (2, 0, True, False, False))


class Swapping(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def way(self, game):
        """The shortest way through, as a list of people."""
        ways, seen = [([], swaps.START)], {swaps.START}
        while ways:
            trail, thing = ways.pop(0)
            for who, has, want in game["offers"]:
                if swaps.suits(thing, want) and has not in seen:
                    if has in swaps.GRAND:
                        return trail + [who]
                    seen.add(has)
                    ways.append((trail + [who], has))

    def test_it_can_always_be_done(self):
        for seed in (3, 8):
            v = self.village(seed)
            for n in range(60):
                game = swaps._set_out(v, n, [])
                self.assertTrue(swaps.SHORTEST <= game["fewest"] <= swaps.LONGEST)
                self.assertEqual(len(self.way(game)), game["fewest"])
                self.assertEqual((len({one[0] for one in game["offers"]}), len({one[1] for one in game["offers"]}), sum(one[1] in swaps.GRAND for one in game["offers"])), (12, 12, 1))
                self.assertFalse(any(swaps.suits(has, want) for _, has, want in game["offers"]))      # nobody wants what they've got
        self.assertEqual({want for sorts in swaps.THINGS.values() for want in sorts}, set(swaps.WANTS))

    def test_going_the_shortest_way(self):
        v = self.village()
        saved = v.dumps()
        self.assertEqual((swaps.page(v)["game"], swaps.tally(v), v.dumps()), (None, (0, False), saved))
        with self.assertRaises(ValueError):
            swaps.offer(v, "home0")
        swaps.start(v)
        for who in self.way(v.swaps["game"]):
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertIn("button" if len(v.swaps["game"]["held"]) == 1 else v.swaps["game"]["held"][-1], unfinished.LOOK["swaps"](v))
            said = swaps.offer(v, who)
            self.assertIn("and you’ve got", said)
        d = swaps.page(v)
        self.assertEqual((d["star"], d["game"]["done"], d["game"]["star"], len(d["shed"]), unfinished.LOOK["swaps"](v)), (True, True, True, 1, ""))
        self.assertEqual(sum("began with a button" in line["text"] for line in v.chronicle), 1)
        swaps.start(v)
        self.assertNotIn(d["shed"][0]["name"], [o["has"] for o in swaps.page(v)["game"]["offers"]])

    def test_saying_no_and_giving_it_back(self):
        v = self.village()
        swaps.start(v)
        with self.assertRaises(ValueError):
            swaps.back(v)
        game, way = v.swaps["game"], self.way(v.swaps["game"])
        no = next(who for who, _, want in game["offers"] if not swaps.suits(swaps.START, want))
        self.assertIn("looks at the button", swaps.offer(v, no))
        self.assertEqual((game["held"], swaps.page(v)["game"]["fewest"]), ([swaps.START], 0))         # and it doesn't say how few it could be yet
        swaps.offer(v, way[0])
        with self.assertRaises(ValueError):
            swaps.offer(v, way[0])
        self.assertIn("a button again", swaps.back(v))
        for who in way:
            swaps.offer(v, who)
        self.assertEqual((swaps.page(v)["game"]["done"], swaps.tally(v)), (True, (1, False)))
        for wrong in (None, 3, ["x"], "nobody"):
            swaps.start(v)
            with self.assertRaises(ValueError):
                swaps.offer(v, wrong)


class ThePottersWheel(unittest.TestCase):
    LUMP = [34] * 17 + [31, 28, 25]
    PAINT = dict(one="blue", two="white", way="dipped", extra="none")

    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def shapes(self):
        return {
            "plate": ([50] * 20, "none"), "bowl": ([25 + n * 1.5 // 1 for n in range(20)], "none"), "beaker": ([25] * 20, "none"), "flowerpot": ([20 + n * 10 // 19 for n in range(20)], "none"),
            "vase": ([33] * 12 + [28, 24, 20, 20, 20, 22, 25, 28], "none"), "bottle": ([27] * 11 + [22, 17, 13] + [12] * 6, "none"), "mug": (self.LUMP, "handle"), "jug": ([24] * 20, "handle"), "teapot": (self.LUMP, "spout"), "trophy": (self.LUMP, "ears"),
        }

    def test_one_of_each(self):
        v = self.village()
        saved = v.dumps()
        d = pottery.page(v)
        self.assertEqual((d["shelf"], d["given"], sum(k["made"] for k in d["kinds"]), v.dumps()), ([], [], 0, saved))
        for n, (kind, (rings, extra)) in enumerate(self.shapes().items(), 1):
            rings = [int(r) for r in rings]
            self.assertEqual(pottery.kind(rings, extra), kind, (rings, pottery.height(rings)))
            said = pottery.fire(v, dict(self.PAINT, rings=rings, extra=extra))
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual((pottery.page(v)["shelf"][0]["kind"], pottery.tally(v)), (kind, (n, n == 10)))
        self.assertIn("one of everything", said)
        self.assertEqual(sum("everything that a pot can be" in line["text"] for line in v.chronicle), 1)
        self.assertEqual(set(pottery.USES), set(pottery.KINDS))

    def test_a_full_shelf_and_giving_one_away(self):
        v = self.village()
        for _ in range(pottery.SHELF):
            pottery.fire(v, dict(self.PAINT, rings=self.LUMP))
        with self.assertRaises(ValueError):
            pottery.fire(v, dict(self.PAINT, rings=self.LUMP))
        who = pottery.page(v)["people"][3][0]
        self.assertIn("just what they wanted", pottery.give(v, 7, who))
        d = pottery.page(v)
        self.assertEqual((len(d["shelf"]), d["given"][0]["id"], d["given"][0]["here"], d["full"]), (11, who, True, False))
        home = v.people[who].home
        self.assertEqual({place: len(pots) for place, pots in pottery.on_show(v).items()}, {home: 1})
        for n in (1, 2, 3):
            pottery.give(v, n, who)
        self.assertEqual(len(pottery.on_show(v)[home]), 3)                     # there isn't room for four
        self.assertEqual(pottery.page(v)["given"][0]["house"], {"id": home})
        for wrong in ((7, who), (True, who), ("8", who), (8, "nobody"), (8, None), (8, ["x"])):
            with self.assertRaises(ValueError):
                pottery.give(v, *wrong)

    def test_somebody_wants_one(self):
        v = self.village()
        saved, want = v.dumps(), pottery.wanted(v)
        self.assertEqual((set(pottery.WANTS), pottery.page(v)["want"], v.dumps()), (set(pottery.KINDS), want, saved))
        rings, extra = self.shapes()[want["kind"]]
        right, wrong = dict(self.PAINT, rings=[int(r) for r in rings], extra=extra, one=want["one"]), next(g for g in pottery.GLAZES if g != want["one"])
        pottery.fire(v, dict(right, one=wrong))
        pottery.fire(v, right)
        self.assertEqual([p["wanted"] for p in pottery.page(v)["shelf"]], [True, False])
        self.assertIn("just what they wanted", pottery.give(v, 1, want["id"]))             # it's polite, but it isn't what they asked for
        self.assertEqual(pottery.page(v)["orders"], 0)
        want = pottery.wanted(v)                                                           # so somebody else is asking now
        rings, extra = self.shapes()[want["kind"]]
        self.assertIn("exactly what they meant", pottery.give(v, 2, want["id"]))
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual((pottery.page(v)["orders"], pottery.wanted(v)), (1, None))
        v.run(pottery.WAITS * DAY)
        asked = set()
        for _ in range(6):
            want = pottery.wanted(v)
            self.assertNotIn(want["id"], [p["id"] for p in pottery.page(v)["given"]])
            asked.add(want["id"])
            v.minute += pottery.WAITS * DAY
        self.assertGreater(len(asked), 3)

    def test_what_will_not_go_in_the_kiln(self):
        v = self.village()
        saved = v.dumps()
        for wrong in (None, [], {}, dict(rings=None), dict(rings=self.LUMP[:-1]), dict(rings=[34.0] * 20), dict(rings=[True] * 20), dict(rings=[63] * 20), dict(rings=[7] * 20), dict(rings=[10] * 20), dict(rings=[30, 50] * 10), dict(extra="wings"), dict(one=["blue"]), dict(two="#fff"), dict(way=None)):
            with self.assertRaises(ValueError):
                pottery.fire(v, dict(dict(self.PAINT, rings=self.LUMP), **wrong) if type(wrong) is dict and wrong else wrong)
        self.assertEqual(v.dumps(), saved)
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "pottery.js").read_text(encoding="utf-8")
        for key, (_, glaze) in pottery.GLAZES.items():
            self.assertIn(f'{key}: "{glaze}"', art)
        self.assertIn(f"rings: {pottery.RINGS}, clay: {pottery.CLAY}, thin: {pottery.THIN}, wide: {pottery.WIDE}, step: {pottery.STEP}, tallest: {pottery.TALLEST},", art)


class CrazyGolf(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_going_round(self):
        v = self.village()
        saved = v.dumps()
        self.assertEqual((golf.page(v)["game"], len(golf.page(v)["holes"]), golf.tally(v), v.dumps()), (None, 9, (0, False), saved))
        with self.assertRaises(ValueError):
            golf.hole(v, 0, 2)
        golf.start(v)
        self.assertIn("hole 1 ", unfinished.LOOK["golf"](v))
        with self.assertRaises(ValueError):
            golf.start(v)
        for n in range(9):
            v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(len(golf.page(v)["game"]["theirs"]), n)          # nobody is told what is coming
            for wrong in ((n + 1, 2), (n - 1, 2), (True, 2), ("0", 2), (n, 0), (n, 9), (n, 2.0), (n, None), (n, True)):
                with self.assertRaises(ValueError):
                    golf.hole(v, *wrong)
            said = golf.hole(v, n, 1)
            self.assertNotIn("{", said)
        d = golf.page(v)
        self.assertEqual((d["best"], d["rounds"], d["won"], d["star"], d["game"]["done"], unfinished.LOOK["golf"](v)), (9, 1, 1, True, True, ""))
        self.assertEqual(sum("crazy golf in 9" in line["text"] for line in v.chronicle), 1)

    def test_a_poor_round_and_giving_up(self):
        v = self.village()
        golf.start(v)
        for n in range(9):
            said = golf.hole(v, n, golf.MOST)
        d = golf.page(v)
        self.assertEqual((d["best"], d["won"], d["star"]), (72, 0, False))
        self.assertIn("72", said)
        golf.start(v)
        golf.stop(v)
        self.assertEqual((golf.page(v)["game"], golf.page(v)["rounds"], golf.page(v)["best"]), (None, 1, 72))
        with self.assertRaises(ValueError):
            golf.stop(v)

    def test_the_other_player(self):
        v, rounds = self.village(), []
        for _ in range(60):
            golf.start(v)
            game = v.golf["game"]
            self.assertFalse(v.people[game["id"]].you or v.people[game["id"]].guest)
            self.assertTrue(all(1 <= n <= golf.MOST for n in game["theirs"]))
            rounds.append(sum(game["theirs"]))
            golf.stop(v)
        self.assertTrue(golf.PAR < sum(rounds) / len(rounds) < golf.PAR + 9, sum(rounds) / len(rounds))
        course = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "golf.js").read_text(encoding="utf-8")
        self.assertEqual(course.count("{ edge: "), len(golf.HOLES))


class TheVillageSign(unittest.TestCase):
    PLAIN = dict(shape="shield", pattern="hills", one="sky", two="green", things=["duck", "oak"], words="Mind the ducks")

    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_putting_one_up(self):
        v = self.village()
        saved = v.dumps()
        d = villagesign.page(v)
        self.assertEqual((d["up"], d["shed"], d["said"], villagesign.on_the_map(v), v.dumps()), (None, [], [], None, saved))
        self.assertIn("It’s up", villagesign.put_up(v, dict(self.PLAIN, words="  Mind   the ducks ", colour="tartan")))
        v = Village.from_dict(json.loads(v.dumps()))
        d = villagesign.page(v)
        self.assertEqual((d["up"], len(d["said"]), d["since"], villagesign.on_the_map(v)), (self.PLAIN, 3, "1 June 2027", self.PLAIN))
        self.assertEqual(len({p["id"] for p in d["said"]}), 3)
        with self.assertRaises(ValueError):
            villagesign.put_up(v, self.PLAIN)
        self.assertIn("Slower than a tortoise", villagesign.put_up(v, dict(self.PLAIN, words="Tardius quam testudo")))
        self.assertEqual(sum("new village sign" in line["text"] for line in v.chronicle), 1)       # once a day is enough
        v.run(1440)
        villagesign.put_up(v, dict(self.PLAIN, things=[], words=""))
        self.assertEqual(sum("new village sign" in line["text"] for line in v.chronicle), 2)

    def test_the_old_ones(self):
        v = self.village()
        for n in range(12):
            villagesign.put_up(v, dict(self.PLAIN, words=f"Number {n}"))
        self.assertEqual([s["words"] for s in villagesign.page(v)["shed"]], [f"Number {n}" for n in range(10, 2, -1)])
        villagesign.put_up(v, dict(self.PLAIN, words="Number 8"))
        d = villagesign.page(v)
        self.assertEqual((d["up"]["words"], [s["words"] for s in d["shed"]].count("Number 8"), len(d["shed"])), ("Number 8", 0, 8))

    def test_everything_in_the_shed(self):
        v = self.village()
        art = (Path(__file__).resolve().parent.parent / "slumber" / "web" / "villagesign.js").read_text(encoding="utf-8")
        for thing in villagesign.EMBLEMS:
            self.assertIn(f"\n  {thing}(b, l) {{", art)
            villagesign.put_up(v, dict(self.PLAIN, things=[thing] * 3))
            self.assertEqual(villagesign.page(v)["said"][0]["text"].count("“") > 0, True)
        for key, (_, paint) in villagesign.COLOURS.items():
            self.assertIn(f'{key}: "{paint}"', art)
        for words in villagesign.MOTTOES:
            self.assertLessEqual(len(words), villagesign.LONGEST)
            self.assertEqual(villagesign._tidy(dict(self.PLAIN, words=words))["words"], words)

    def test_what_will_not_go_up(self):
        v = self.village()
        saved = v.dumps()
        for wrong in (None, [], {}, dict(shape="blob"), dict(shape=["shield"]), dict(pattern="plaid"), dict(one="#fff"), dict(two=None), dict(things="duck"), dict(things=["duck"] * 4), dict(things=["goose"]), dict(things=[["duck"]]), dict(words=None), dict(words="x" * 33), dict(words="<b>hello</b>"), dict(words="a\u0000b")):
            with self.assertRaises(ValueError):
                villagesign.put_up(v, dict(self.PLAIN, **wrong) if type(wrong) is dict and wrong else wrong)
        self.assertEqual(v.dumps(), saved)


class TeachingADog(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def teach(self, v, word, action, most=80):
        """Give it a biscuit for one thing, whatever that has to do with the word, until it's certain."""
        for n in range(most):
            dog = training._look(v)[1]
            if training._chance(dog, word, action) >= training.SURE:
                return n
            training.say(v, word)
            dog = training._look(v)[1]
            training.answer(v, "no" if dog["last"]["did"] != action else "biscuit" if dog["eaten"] < training.BISCUITS else "good")
        self.fail(f"It never got the hang of {word}.")

    def test_six_tricks(self):
        said = []
        for seed in range(1, 9):
            v = self.village(seed)
            owner, dog = training._look(v)
            self.assertIn(dog["name"], [p.dog for p in v.living()])
            with self.assertRaises(ValueError):
                training.show(v)
            said.append(sum(self.teach(v, word, word) for word in training.WORDS))
            v = Village.from_dict(json.loads(v.dumps()))
            d = training.page(v)
            self.assertEqual((d["knows"], d["star"], d["ready"], training.tally(v)), (list(training.WORDS), True, True, (6, True)))
            self.assertIn("six tricks", training.show(v))
            self.assertEqual(v.chronicle[-1]["text"], [line for line in v.chronicle if "six tricks" in line["text"]][-1]["text"])
            self.assertFalse(training.page(v)["ready"])
            with self.assertRaises(ValueError):
                training.show(v)
        self.assertTrue(25 < sum(said) / len(said) < 75, said)

    def test_teaching_it_wrong(self):
        v = self.village()
        self.teach(v, "sit", "roll")
        thinks = training.page(v)["thinks"]
        self.assertIn("It means rolling over", thinks["sit"]["text"])
        self.assertEqual((training.page(v)["knows"], thinks["lie"]["sure"]), ([], 0))
        self.teach(v, "sit", "sit")                      # and it can be put right again
        self.assertEqual(training.page(v)["knows"], ["sit"])

    def test_biscuits_run_out(self):
        v = self.village()
        for _ in range(training.BISCUITS):
            training.say(v, "paw")
            training.answer(v, "biscuit")
        training.say(v, "paw")
        saved = v.dumps()
        with self.assertRaises(ValueError) as full:
            training.answer(v, "biscuit")
        self.assertIn("aren’t any more biscuits", str(full.exception))
        self.assertEqual((v.dumps(), training.page(v)["left"]), (saved, 0))
        training.answer(v, "good")
        v.run(1440)
        self.assertEqual(training.page(v)["left"], training.BISCUITS)

    def test_your_own_dog(self):
        v = self.village()
        saved = v.dumps()
        self.assertFalse(training.page(v)["yours"])
        self.assertEqual(v.dumps(), saved)
        for bad in (lambda: training.say(v, "beg"), lambda: training.say(v, ["sit"]), lambda: training.say(v, None), lambda: training.answer(v, "good"), lambda: training.answer(v, 1)):
            with self.assertRaises(ValueError):
                bad()
        training.say(v, "sit")
        borrowed = training.page(v)["dog"]
        resident.move_in(v, MovingIn.FORM)
        self.assertEqual(training.page(v)["dog"], borrowed)
        resident.get_a_dog(v, "Biscuit")
        d = training.page(v)
        self.assertEqual((d["dog"], d["yours"], d["waiting"], d["last"]), ("Biscuit", True, False, None))
        for word in training.WORDS:
            self.teach(v, word, word)
        self.assertIn("Biscuit did six tricks", training.show(v))
        for p in v.living():
            p.dog = ""
        self.assertIsNone(training.page(v)["dog"])
        with self.assertRaises(ValueError):
            training.say(v, "sit")


class Patience(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def follow(self, v):
        """Do whatever they say, until it comes out."""
        for _ in range(2000):
            got = patience.ask(v)
            if got["card"] is None:
                patience.turn(v)
            else:
                said = patience.move(v, got["card"], got["to"])
                if not patience.current(v):
                    return said
        self.fail("It never came out.")

    def test_every_pack_comes_out(self):
        v = self.village()
        for number in range(1, 31):
            patience.start(v)
            self.assertEqual(sorted(v.patience["game"]["deck"]), list(range(52)))
            self.assertIn("come out", self.follow(v))
            self.assertEqual(patience.tally(v), (number, number >= 3))
        self.assertEqual(sum("asked not to go on about it" in line["text"] for line in v.chronicle), 1)

    def test_playing_badly(self):
        v, dice, lost, put = self.village(), random.Random(3), 0, 0
        for number in range(25):
            patience.start(v)
            for _ in range(90):
                g = patience.page(v)["game"]
                choices = [(int(card), to) for card, places in g["places"].items() for to in places]
                if g["done"]:
                    break
                patience.move(v, *dice.choice(choices)) if choices and dice.random() < .7 else patience.turn(v) if g["pack"] or g["under"] else None
                now = patience.table(v.patience["game"])
                self.assertEqual(sorted(now.pack + now.waste + sum(now.down, []) + sum(now.up, []) + [s * 13 + r for s in range(4) for r in range(now.home[s])]), list(range(52)))
                for down, up in zip(now.down, now.up):
                    self.assertTrue(up or not down)
                    self.assertTrue(all(patience._goes(b, a) for a, b in zip(up, up[1:])))
            v = Village.from_dict(json.loads(v.dumps()))
            if not patience.current(v):
                continue
            got = patience.ask(v)
            if got.get("back"):
                lost += 1
                before = len(v.patience["game"]["moves"])
                patience.back(v, True)
                self.assertEqual(before - len(v.patience["game"]["moves"]), got["back"])
                self.assertNotIn("back", patience.ask(v))
            while not patience.page(v)["game"]["certain"] and patience.current(v):
                got = patience.ask(v)
                patience.turn(v) if got["card"] is None else patience.move(v, got["card"], got["to"])
            if patience.current(v):
                said, seen = patience.finish(v)
                put += 1
                self.assertEqual(sum(seen[-1]["home"]), 52)
            self.assertTrue(patience.page(v)["game"]["done"])
        self.assertGreater(lost, 3)
        self.assertGreater(put, 5)

    def test_what_you_cannot_do(self):
        v = self.village()
        saved = v.dumps()
        self.assertIsNone(patience.page(v)["game"])
        for bad in (lambda: patience.turn(v), lambda: patience.move(v, 0, 0), lambda: patience.ask(v), lambda: patience.back(v), lambda: patience.finish(v)):
            with self.assertRaises(ValueError):
                bad()
        self.assertEqual(v.dumps(), saved)
        patience.start(v)
        self.assertIn("none of the fifty-two", dict(unfinished.everything(v))["patience"])
        saved = v.dumps()
        g, deck = patience.page(v)["game"], v.patience["game"]["deck"]
        seen = [c for pile in g["up"] for c in pile]
        self.assertNotIn("deck", json.dumps(g))
        self.assertEqual((len(seen), g["pack"], g["down"], g["waste"]), (7, 24, list(range(7)), []))
        hidden = next(c for c in deck if c not in seen)
        for card, to in ((hidden, 7), (hidden, 0), (seen[0], 0), (seen[0], 8), (seen[0], -1), (True, 1), ("3", 1), (52, 1), (None, None), (3.0, 1)):
            with self.assertRaises(ValueError):
                patience.move(v, card, to)
        for bad in (lambda: patience.back(v), lambda: patience.finish(v)):
            with self.assertRaises(ValueError):
                bad()
        self.assertEqual(v.dumps(), saved)
        for _ in range(25):
            patience.turn(v)
        self.assertEqual((patience.page(v)["game"]["pack"], patience.page(v)["game"]["under"]), (24, 0))
        for _ in range(25):
            patience.back(v)
        self.assertEqual(patience.page(v)["game"], g)


class TheDresser(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_lots_of_photographs(self):
        v, kinds, gone = self.village(), set(), 0
        before = v.dumps()
        self.assertIsNone(dresser.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        for number in range(250):
            dresser.start(v)
            game = v.dresser["game"]
            different = {n for n in range(dresser.SLOTS) if game["before"][n] != game["after"][n]}
            self.assertEqual({str(n) for n in different}, set(game["said"]))
            self.assertEqual(len(different), dresser.CHANGES)
            self.assertNotIn("{", json.dumps(list(game["said"].values())))
            nothing = game["before"].count(None) + game["after"].count(None)
            self.assertLessEqual(nothing, 1)
            gone += nothing
            for a, b in zip(game["before"], game["after"]):
                for thing in filter(None, (a, b)):
                    it, turns, coloured, many = dresser.THINGS[thing[0]]
                    self.assertTrue(0 <= thing[1] < 6 and thing[2] in (-1, 1) and 1 <= thing[3] <= many)
                    self.assertTrue((turns or thing[2] == 1) and (coloured or thing[1] == 0))
                if a and b and a != b:
                    self.assertEqual((a[0], sum(x != y for x, y in zip(a, b))), (b[0], 1))       # one thing about it, and no more
                    kinds.add((a[0], [x != y for x, y in zip(a, b)].index(True)))
                    self.assertTrue(a[1] == b[1] or (a[1] in dresser.LIGHT) != (b[1] in dresser.LIGHT))
            v.dresser["game"]["done"] = True
        self.assertEqual({kind for kind, _ in kinds}, set(dresser.THINGS))
        self.assertTrue(100 < gone < 240)

    def test_looking_at_them(self):
        v = self.village()
        for number in range(1, 5):
            dresser.start(v)
            with self.assertRaises(ValueError):
                dresser.start(v)
            self.assertIn("none of the five", dict(unfinished.everything(v))["dresser"])
            different = [int(n) for n in v.dresser["game"]["said"]]
            same = [n for n in range(dresser.SLOTS) if n not in different]
            for n in same[:dresser.SPARE - 1]:
                self.assertIn(dresser.point(v, n), dresser.NOTHING)
            self.assertEqual(dresser.page(v)["game"]["missed"], [])
            for n in different:
                v = Village.from_dict(json.loads(v.dumps()))
                self.assertIn(v.dresser["game"]["said"][str(n)], dresser.point(v, n))
            d = dresser.page(v)
            self.assertEqual((d["won"], d["star"], d["game"]["won"], d["game"]["missed"], len(d["game"]["told"])), (number, number >= 3, True, [], 5))
            self.assertIsNone(dresser.current(v))
        self.assertEqual(sum("not being asked round so often" in line["text"] for line in v.chronicle), 1)
        dresser.start(v)
        different = [int(n) for n in v.dresser["game"]["said"]]
        dresser.point(v, different[0])
        for n in [n for n in range(dresser.SLOTS) if n not in different][:dresser.SPARE]:
            said = dresser.point(v, n)
        d = dresser.page(v)
        self.assertIn("put the photographs away", said)
        self.assertEqual((d["lost"], d["won"], d["game"]["won"], sorted(d["game"]["missed"])), (1, 4, False, sorted(different[1:])))

    def test_pointing_at_nothing(self):
        v = self.village()
        for bad in (lambda: dresser.point(v, 0), lambda: dresser.stop(v)):
            with self.assertRaises(ValueError):
                bad()
        dresser.start(v)
        dresser.point(v, 3)
        saved = v.dumps()
        for slot in (3, -1, 14, 2.0, True, "2", None, [2]):
            with self.assertRaises(ValueError):
                dresser.point(v, slot)
        self.assertEqual(v.dumps(), saved)
        dresser.stop(v)
        self.assertIsNone(dresser.page(v)["game"])


class TheMissingWord(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 6, 1), warm_up=0)
        v.run(9 * 60)
        return v

    def test_the_notices(self):
        self.assertEqual(len(pulpit.WORDS), len(pulpit.NOTICES))
        for word, text in pulpit.NOTICES:
            self.assertRegex(word, "^[A-Z]{5}$")
            self.assertEqual(text.count("{}"), 1, text)
            self.assertNotIn(word, text.upper())                                # it would rather give it away
            self.assertIn(text[-1], ".?", text)
            self.assertTrue(set(word) & set("AEIOUY"))

    def test_the_marks(self):
        for word, tried, found in (("BREAD", "BREAD", "22222"), ("BREAD", "ADDED", "10012"), ("SHEEP", "EERIE", "11000"), ("GRACE", "CAROL", "11100"), ("HAPPY", "PUPPY", "00222"), ("CLOCK", "CCCCC", "20020")):
            self.assertEqual("".join(map(str, pulpit.marks(word, tried))), found, (word, tried))

    def test_a_fortnight_of_them(self):
        v, seen = self.village(), []
        for morning in range(14):
            before = v.dumps()
            d = pulpit.page(v)
            self.assertEqual((v.dumps(), d["goes"], d["done"], d["word"], d["before"]), (before, [], False, "", ""))
            word = pulpit._book(v)["word"]
            seen.append(word)
            wins = morning % 7                                                  # the last of them is never got
            for n in range(6):
                self.assertNotIn(word, json.dumps(pulpit.page(v)))
                self.assertEqual(pulpit.page(v)["shown"], n >= pulpit.HELP)
                said = pulpit.guess(v, n, word.lower() if n == wins else "AAAA" + "BCDFGH"[n])
                self.assertEqual(bool(pulpit.current(v)), n < min(wins, 5))
                self.assertIn(said, pulpit.GOT + [pulpit.MISSED, ""])
                if n == wins:
                    break
            d = pulpit.page(v)
            self.assertEqual((d["done"], d["got"], d["word"]), (True, wins < 6, word))
            with self.assertRaises(ValueError):
                pulpit.guess(v, len(d["goes"]), "OTHER")
            v = Village.from_dict(json.loads(v.dumps()))
            v.run(DAY)
        self.assertEqual(len(set(seen)), 14)
        d = pulpit.page(v)
        self.assertEqual((d["won"], d["lost"], d["counts"], d["number"], d["star"]), (12, 2, [2] * 6, 15, True))
        self.assertEqual(sum("bought a dictionary" in line["text"] for line in v.chronicle), 1)

    def test_it_waits_for_you(self):
        v = self.village()
        pulpit.guess(v, 0, "CRANE")
        word = v.pulpit["word"]
        self.assertIn("5 goes left", dict(unfinished.everything(v))["pulpit"])
        self.assertTrue(any(s["page"] == "pulpit" for _, s in today.everything(v)))
        v.run(5 * DAY)
        self.assertEqual((v.pulpit["word"], len(pulpit.page(v)["goes"])), (word, 1))
        saved = v.dumps()
        for n, said in ((0, "BREAD"), (2, "BREAD"), (True, "BREAD"), (1.0, "BREAD"), (1, "CRANE"), (1, "BRRRR"), (1, "BREADS"), (1, "BRED"), (1, "BR3AD"), (1, "ÉCLAT"), (1, "Bread "[:4] + " "), (1, None), (1, list("BREAD")), (1, "ıaaaa")):
            with self.assertRaises(ValueError):
                pulpit.guess(v, n, said)
        self.assertEqual(v.dumps(), saved)


class HowTimePasses(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.save, self.at = Path(self.folder.name) / "village.json", 100.0

    def hours(self):
        return hours.Hours(self.save, lambda: self.at)

    def test_who_is_looking(self):
        h = self.hours()
        self.assertAlmostEqual(h.pace(2) * 3600, DAY)                             # nobody is, so it is a day in an hour, whatever is pressed
        self.assertEqual(h.pace(90), h.pace(2))
        self.assertEqual(h.pace(0), 0)
        h.heard_from("a")
        self.assertEqual([h.pace(speed) for speed in (0, 2, 12, 90)], [0, 2, 12, 90])
        h.heard_from("b", busy=True)
        self.assertEqual((h.waiting(), h.pace(90)), (True, 0))
        h.heard_from("a")
        self.assertTrue(h.waiting())                                              # one of them is still busy
        h.heard_from("b", looking=False)
        self.assertEqual((h.waiting(), h.pace(2)), (False, 2))
        self.at += hours.GONE + 1
        self.assertFalse(h.anybody())
        for n in range(500):
            h.heard_from(f"{n}" * 50)
        self.assertLessEqual(len(h.lookers), hours.MOST)

    def test_choosing(self):
        self.hours().choose(48, "never", False)
        h = self.hours()
        self.assertEqual((h.chosen, h.pace(2), h.days_away(1000)), (dict(stroll=48, away="never", waits=False), 0, 0))
        h.heard_from("a", busy=True)
        self.assertEqual((h.waiting(), h.pace(2), h.pace(12)), (False, .5, 12))
        for bad in ((13, "hour", True), (12.0, "hour", True), (True, "hour", True), ("12", "hour", True), (12, "week", True), (12, None, True), (12, ["hour"], True), (12, "hour", 1), ([], {}, "")):
            with self.assertRaises(ValueError):
                h.choose(*bad)
        self.assertEqual(self.hours().chosen["away"], "never")
        for spoilt in ("", "[]", "{", "null", '{"stroll": 12}', '{"stroll": 0, "away": "hour", "waits": true}', "[" * 5000):
            h.file.write_text(spoilt, encoding="utf-8")
            self.assertEqual(self.hours().chosen, hours.USUAL)

    def test_being_away(self):
        """The same thing happens whether it was the browser that was closed, or the whole program."""
        Keeper(self.save, new=True, seed=5, day=date(2026, 5, 11)).save()
        data = json.loads(self.save.read_text(encoding="utf-8"))
        data["saved_at"] = time.time() - 12 * 3600
        for away, days in (("hour", 12), ("quarter", 2), ("day", .5), ("never", 0)):
            self.save.write_text(json.dumps(data), encoding="utf-8")
            self.hours().choose(12, away, True)
            keeper = Keeper(self.save)
            self.assertAlmostEqual((keeper.village.minute - data["village"]["minute"]) / DAY, days, delta=.01)
            self.assertEqual(bool(keeper.away), days > 0)

    def test_the_page_is_told(self):
        keeper = Keeper(self.save, new=True, seed=5, day=date(2026, 5, 11))
        keeper.away = None
        ask = lambda **query: server.state(keeper, {key: [value] for key, value in query.items()})
        s = ask(since="5", who="a", busy="1")
        self.assertEqual((s["speed"], s["pressed"], s["waits"], s["rate"]), (0, 2, True, 0))
        s = ask(since="5", who="a")
        self.assertEqual((s["speed"], s["pressed"], s["waits"], s["rate"]), (2, 2, False, 2))
        keeper.speed = 0
        self.assertFalse(ask(since="5", who="a", busy="1")["waits"])              # it has been paused, which is different
        keeper.left = (keeper.village.minute, keeper.village.counters.get("line", 0))
        keeper.village.run(DAY)
        ask(since="5", who="a", away="1")
        self.assertTrue(keeper.left)
        ask(since="0", who="b")
        self.assertEqual((keeper.away["days"], keeper.left), (1, None))           # and there is something to tell them
        self.assertTrue(server.set_the_clock(keeper, dict(stroll=24, away="day", waits=True))["ok"])
        self.assertFalse(server.set_the_clock(keeper, dict(stroll=25, away="day", waits=True))["ok"])
        self.assertEqual(server.how_time_passes(keeper, {}), dict(stroll=24, away="day", waits=True))

    def test_the_pages_that_wait_are_pages(self):
        web = Path(__file__).resolve().parent.parent / "slumber" / "web"
        named = re.findall(r'"(\w+)"', re.search(r"TAKE_YOUR_TIME = new Set\(\[(.*?)\]", (web / "hours.js").read_text(encoding="utf-8"))[1])
        pages = set(re.findall(r'\btab = "(\w+)"', "".join(f.read_text(encoding="utf-8") for f in web.glob("*.js"))))
        self.assertEqual((set(named) - pages, len(named)), (set(), len(set(named))))
        self.assertFalse({"stars", "spy", "rainbow", "nap", "news"} & set(named))


class AtTheWicket(unittest.TestCase):
    WHERE = [1, 2, 3]

    def village(self, seed=5, day=date(2027, 6, 1)):
        v = Village(seed, day, warm_up=0)
        v.run(20)
        return v

    def many(self, ball, stroke, late, times=400):
        dice = random.Random(1)
        return collections.Counter(batting.result(dict(length=ball[0], ends=ball[1]), self.WHERE, stroke, late, dice) for _ in range(times))

    def test_what_comes_of_it(self):
        self.assertEqual(set(self.many(("full", 1), None, 0)), {("bowled", 0)})
        self.assertEqual(set(self.many(("short", 1), None, 0)) | set(self.many(("full", 0), None, 0)), {("left", 0)})
        self.assertEqual({how for how, _ in self.many(("good", 1), "block", 60)}, {"blocked", "ran"})
        self.assertEqual(set(self.many(("full", 1), "drive", 500)), {("bowled", 0)})     # much too late
        self.assertEqual(set(self.many(("full", 0), "drive", -500)), {("missed", 0)})    # much too early, but it was going wide
        runs = lambda got: sum(n * times for (_, n), times in got.items()) / 400
        outs = lambda got: sum(times for (how, _), times in got.items() if how in ("bowled", "caught", "edged")) / 400
        for ball, right, wrong in ((("full", 0), "drive", "pull"), (("short", 0), "cut", "drive"), (("short", 2), "pull", "cut")):
            self.assertGreater(runs(self.many(ball, right, 0)), 1.5)
            self.assertLess(runs(self.many(ball, wrong, 0)), 1)
            self.assertGreater(runs(self.many(ball, right, 20)), runs(self.many(ball, right, 150)))
            self.assertEqual(self.many(ball, right, 150), self.many(ball, right, -150))
        self.assertEqual(outs(self.many(("full", 1), "drive", 0)), 0)
        self.assertGreater(outs(self.many(("full", 1), "drive", 170)), .1)

    def test_a_game(self):
        v, won, inside = self.village(), 0, set()
        before = v.dumps()
        self.assertIsNone(batting.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        for number in range(12):
            if number == 6:
                v = self.village(6, date(2027, 1, 10))
                won = 0
            batting.start(v)
            with self.assertRaises(ValueError):
                batting.start(v)
            game = batting.current(v)
            inside.add(game["inside"])
            self.assertEqual(len(set(game["bowlers"] + game["fielders"])), 9)
            while batting.current(v):
                page = batting.page(v)["game"]
                self.assertEqual(sorted(page["field"]), [1, 2, 3])
                self.assertTrue(700 < page["ball"]["takes"] < 1600)
                good = max(batting.WHERE, key=lambda s: batting.SUITS[s][page["ball"]["length"]][page["ball"]["ends"]])
                stroke = (good if batting.SUITS[good][page["ball"]["length"]][page["ball"]["ends"]] > .7 else "block") if number % 3 else None
                again = Village.from_dict(json.loads(v.dumps()))
                got = batting.play(v, page["n"], stroke, 25)
                self.assertEqual(batting.play(again, page["n"], stroke, 25), got)
                self.assertNotIn("{", got["said"])
            self.assertEqual((sum(int(b) for b in game["log"] if b != "W"), game["log"].count("W"), len(game["log"])), (game["runs"], game["out"], game["n"]))
            self.assertEqual(game["won"], game["runs"] >= game["need"])
            self.assertTrue(game["won"] or game["out"] == 3 or game["n"] == 18)
            self.assertNotIn("{", game["end"])
            won += game["won"]
            self.assertEqual(batting.tally(v), (won, won >= 3))
            self.assertIsNone(batting.page(v)["game"]["ball"])
            self.assertTrue(number % 3 or not game["won"])                      # standing there won't do it
        self.assertGreater(won, 1)
        self.assertEqual(inside, {True, False})

    def test_that_is_not_cricket(self):
        v = self.village()
        for bad in (lambda: batting.play(v, 0, "drive", 0), lambda: batting.stop(v)):
            with self.assertRaises(ValueError):
                bad()
        batting.start(v)
        saved = v.dumps()
        for n, stroke, late in ((1, "drive", 0), (0, "swipe", 0), (0, ["drive"], 0), (0, "", 0), (0, "drive", 601), (0, "drive", 1.5), (0, "drive", None), (False, "drive", 0), (0, "drive", True)):
            with self.assertRaises(ValueError):
                batting.play(v, n, stroke, late)
        self.assertEqual(v.dumps(), saved)
        self.assertIn("more to win", dict(unfinished.everything(v))["batting"])
        self.assertTrue(any(s["page"] == "batting" for _, s in today.everything(v)))
        batting.stop(v)
        self.assertIsNone(batting.current(v))


class WhereYouLeftOff(unittest.TestCase):
    def test_nothing_until_you_start(self):
        v = Village(5, date(2027, 3, 5), warm_up=0)
        v.run(20 * 60 - v.minute % DAY)
        before = v.dumps()
        self.assertEqual(unfinished.everything(v), [])
        for name in ("page", "knitting", "railway", "milk", "crossword"):        # only having looked at them doesn't count
            module = dict(page=passage, knitting=knitting, railway=railway, milk=milk, crossword=crossword)[name]
            module.page(v)
        self.assertEqual(unfinished.everything(v), [])
        v = Village.from_dict(json.loads(before))
        passage.begin(v)
        window.begin(v)
        flags.begin(v)
        there = dominoes.here(v)
        for one in (skittles, hapenny, dominoes, crib, darts):
            one.start(v, there[0].id)
        crossword.current(v)
        at = min(crossword._answers(v.crossword))
        v.crossword["letters"] = v.crossword["letters"][:at] + "A" + v.crossword["letters"][at + 1:]
        saved = v.dumps()
        found = dict(unfinished.everything(v))
        self.assertEqual(set(found), {"passage", "window", "flags", "skittles", "hapenny", "dominoes", "crib", "darts", "crossword"})
        self.assertEqual(v.dumps(), saved)                                       # it only looks
        self.assertIn(there[0].first, found["skittles"])
        self.assertIn("the pub cellar", found["passage"])
        self.assertTrue(all(text.endswith((".", "”")) and "{" not in text for text in found.values()))
        self.assertEqual(dict(unfinished.everything(Village.from_dict(json.loads(saved)))), found)
        for one in (skittles, hapenny, darts):
            one.stop(v)
        v.people[there[0].id].alive = False                                      # nobody can finish these now
        v.minute += 7 * DAY                                                      # and it's a new crossword
        self.assertEqual({page for page, _ in unfinished.everything(v)}, {"passage", "window", "flags"})

    def test_work(self):
        """Things that last for a day or a week, and that somebody might wander off from."""
        v = Village(5, date(2027, 3, 1), warm_up=1)
        v.run((11 * 60 - v.minute) % DAY)
        self.assertEqual(unfinished.everything(v), [])
        v.exchange["calls"][0]["tries"] = [v.exchange["calls"][0]["wants"]]
        v.marking["books"][0]["marked"] = True
        counter.current(v)["at"] = 1
        v.milk = dict(done={}, code={"0": "drive()"}, told=-99)
        v.needles = dict(knitting._now(v), grid="1" + "0" * 24)
        v.trains = dict(railway._now(v), moves=2)
        found = dict(unfinished.everything(v))
        self.assertEqual(set(found), {"exchange", "marking", "counter", "milk", "knitting", "railway"})
        self.assertIn(f"{len(v.exchange['calls']) - 1} more callers", found["exchange"])
        v.run(DAY)
        self.assertEqual({"exchange", "counter"} & set(dict(unfinished.everything(v))), set())

    def test_every_one_is_a_card(self):
        script = (Path(__file__).parent.parent / "slumber" / "web" / "board.js").read_text(encoding="utf-8")
        for page in unfinished.LOOK:
            self.assertIn(f'    ["{page}", ', script)

    def test_a_game_with_somebody_half_played(self):
        """Nine men's morris once stopped "The year ahead" from opening for as long as a game was going on."""
        for name, game in dict(skittles=skittles, morris=morris, hapenny=hapenny, dominoes=dominoes, crib=crib, darts=darts).items():
            v = Village(5, date(2027, 6, 7), warm_up=3)
            v.run((20 * 60 - v.minute) % DAY)
            somebody = next(p for p in (morris.here(v) if name == "morris" else v.living()) if v.is_adult(p))
            if name != "morris":
                somebody.place, somebody.activity = "pub", "having a quiet half"
            game.start(v, somebody.id)

            class Keeper:
                village = v
            self.assertEqual(server.GET["/api/yearahead"](Keeper, {})["begun"].get(name), f"Your game is still going on, against {somebody.first}.")
        v = Village(5, date(2027, 6, 7), warm_up=3)
        v.morris = dict(game=dict(who="", over="won"))
        self.assertEqual(unfinished.everything(v), [])


class BehindTheBarrels(unittest.TestCase):
    def village(self, seed=5):
        v = Village(seed, date(2027, 3, 1), warm_up=0)
        v.run(20)
        return v

    def follow(self, v, until="", most=80):
        """Do whatever the hints say, until it's finished, or until something in particular has been done."""
        said = []
        for _ in range(most):
            now = passage.current(v)
            if now["done"] or until and until in now["did"]:
                return said
            _, room, (do, *what) = passage.next_step(now)
            said.append(getattr(passage, do)(v, *what) if now["room"] == room else passage.go(v, passage._towards(now, room)))
        self.fail(f"never got there: {now}")

    def test_every_one_can_be_finished(self):
        seen = collections.defaultdict(set)
        for seed in range(1, 7):
            v = self.village(seed)
            for number in range(8):
                passage.begin(v)
                plan = passage.current(v)["plan"]
                self.assertEqual(plan, passage.make(v, number)["plan"])
                for key in ("hollow", "rule", "find"):
                    seen[key].add(plan[key])
                self.assertEqual(sorted(plan["ways"]), ["cold", "shed", "well"])
                # Only one of the four rules gives the right answer, so it's worth reading the floor.
                self.assertEqual(len({tuple(passage.order_of(dict(plan, rule=rule))) for rule in passage.RULES}), 4)
                self.follow(v)
                self.assertNotIn("{", passage.page(v)["now"]["ledger"] + v.chronicle[-1]["text"])
            self.assertEqual(passage.tally(v), (8, True))
        self.assertEqual({key: len(all_of) for key, all_of in seen.items()}, dict(hollow=5, rule=4, find=6))

    def test_from_anywhere(self):
        """However somebody has wandered about, the hints still get them to the end."""
        for seed in range(12):
            v, dice = self.village(3), random.Random(seed)
            passage.begin(v)
            for _ in range(150):
                now, page = passage.current(v), passage.page(v)["now"]
                self.assertTrue(page["things"] or page["ways"])
                if page["ways"] and dice.random() < .5:
                    said = passage.go(v, dice.choice(page["ways"])["to"])
                else:
                    item = dice.choice([""] + now["has"])
                    here = [t["key"] for t in page["things"]] + (now["has"] if item else [])
                    said = passage.use(v, dice.choice(here), item) if here else ""
                self.assertEqual(type(said), str)
                self.assertNotIn("{", said)
                self.assertEqual(len(set(now["has"])), len(now["has"]))
                self.assertEqual(len(set(now["did"])), len(now["did"]))
                if dice.random() < .05:
                    v = Village.from_dict(json.loads(v.dumps()))
            self.follow(v)

    def test_nothing_out_of_turn(self):
        v = self.village()
        before = v.dumps()
        self.assertIsNone(passage.page(v)["now"])
        self.assertEqual(v.dumps(), before)
        for bad in (lambda: passage.go(v, "tunnel"), lambda: passage.use(v, "barrel0"), lambda: passage.think(v), lambda: passage.unlock(v, [1, 2, 3])):
            with self.assertRaises(ValueError):
                bad()
        passage.begin(v)
        for bad in (lambda: passage.begin(v), lambda: passage.go(v, "last"), lambda: passage.go(v, ["tunnel"]), lambda: passage.go(v, None), lambda: passage.use(v, "barrel9"), lambda: passage.use(v, "key"), lambda: passage.use(v, "barrel0", "key"),
                    lambda: passage.use(v, 3), lambda: passage.use(v, "barrel0", None), lambda: passage.unlock(v, [1, 2, 3])):
            with self.assertRaises(ValueError):
                bad()
        self.follow(v, "barrel")
        passage.go(v, "tunnel")
        self.assertIn("light", passage.go(v, "crossroads"))                      # not in the dark
        self.assertEqual(passage.current(v)["room"], "tunnel")
        self.follow(v, "door")
        now, order = passage.current(v), passage.order_of(passage.current(v)["plan"])
        passage.go(v, "crypt")
        for n in reversed(order):
            said = passage.use(v, f"tomb{n}")
        self.assertIn("wasn’t the right order", said)
        self.assertEqual((now["woken"], "awake" in now["did"]), ([], False))
        self.follow(v, "awake")
        passage.go(v, "last")
        right = [now["plan"]["counts"][what] for what in now["plan"]["lock"]]
        for bad in ([1, 2], [1, 2, 10], [1, 2, True], "123", None, [1.0, 2, 3]):
            with self.assertRaises(ValueError):
                passage.unlock(v, bad)
        self.assertIn("two of the wheels", passage.unlock(v, right[:2] + [(right[2] + 1) % 10]))
        told = len(v.chronicle)
        self.assertIn("It opens", passage.unlock(v, right))
        self.assertGreater(len(v.chronicle), told)
        self.assertIn(now["plan"]["last"], v.chronicle[-1]["text"])
        self.assertEqual(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "passage")["star"], True)
        with self.assertRaises(ValueError):
            passage.unlock(v, right)


class Skittles(unittest.TestCase):
    ALL = [True] * 9

    def evening(self):
        v = Village(5, date(2027, 3, 5), warm_up=0)
        v.run(20 * 60 - v.minute % DAY)
        return v

    def test_what_falls_over(self):
        self.assertEqual(len(set(skittles.PINS)), 9)
        after, film = skittles.roll(self.ALL, 50, 4, 500)                        # nowhere near them, up the side
        self.assertLess(9 - sum(after), 4)
        self.assertIsNone(film[-1][0])
        good = [9 - sum(skittles.roll(self.ALL, 50, 54, hard)[0]) for hard in range(200, 1001, 100)]
        self.assertTrue(all(2 <= n <= 9 for n in good), good)
        self.assertGreater(sum(good) / len(good), sum(9 - sum(skittles.roll(self.ALL, 50, 72, hard)[0]) for hard in range(200, 1001, 100)) / len(good))
        dice = random.Random(3)
        for _ in range(60):                                                      # whatever anybody does, it stops, and nothing gets up again
            up = [dice.random() < .6 for _ in range(9)]
            after, film = skittles.roll(up, dice.choice(skittles.STANCES), dice.randint(0, 100), dice.randint(0, 1000), dice.uniform(-24, 24), dice.gauss(0, 3))
            self.assertTrue(all(was or not now for was, now in zip(up, after)))
            self.assertLess(len(film), 300)
            self.assertEqual([bool(pin and not pin[2]) for pin in film[-1][1]], after)
            for ball, pins in film:
                self.assertTrue(ball is None or 5 <= ball[0] <= 95)
                self.assertTrue(all(pin is None or 0 <= pin[0] <= 100 and 0 <= pin[2] <= 1 for pin in pins))

    def test_the_floor(self):
        self.assertEqual({15 <= abs(skittles.lean(SimpleNamespace(seed=seed))) <= 24 for seed in range(50)}, {True})
        self.assertGreater(skittles.drift(20, 50, 50, 0), 4 * skittles.drift(20, 50, 50, 1000))
        _, film = skittles.roll([False] * 9, 50, 50, 400, 20)
        there = next(ball for ball, _ in film if ball and ball[1] >= 350)
        self.assertAlmostEqual(there[0] - 50, skittles.drift(20, 50, 50, 400), delta=1)

    def test_by_yourself(self):
        v = Village(5, date(2027, 3, 1), warm_up=0)
        v.run(20)
        before = v.dumps()
        self.assertIsNone(skittles.page(v)["game"])
        self.assertEqual(v.dumps(), before)
        for bad in (lambda: skittles.throw(v, 0, 1, 50, 500), lambda: skittles.stop(v), lambda: skittles.start(v, None), lambda: skittles.start(v, ["p1"]), lambda: skittles.start(v, "p999")):
            with self.assertRaises(ValueError):
                bad()
        skittles.start(v)
        for n, stance, aim, hard in ((1, 1, 50, 500), (0, 3, 50, 500), (0, -1, 50, 500), (0, 1, 101, 500), (0, 1, 50, 1001), (0, 1, 50.0, 500), (0, True, 50, 500), (None, 1, 50, 500), (0, 1, "50", 500), (False, 1, 50, 500)):
            with self.assertRaises(ValueError):
                skittles.throw(v, n, stance, aim, hard)
        total = 0
        for n in range(15):
            again = Village.from_dict(json.loads(v.dumps()))
            got = skittles.throw(v, n, 1, 54, 500)
            self.assertEqual(skittles.throw(again, n, 1, 54, 500), got)
            total += got["down"]
            self.assertEqual(got["over"], n % 3 == 2)
        game = skittles.page(v)["game"]
        self.assertEqual((game["done"], game["won"], sum(game["scores"][0]), game["scores"][1], v.skittles["most"]), (True, "", total, [], total))
        self.assertEqual(skittles.tally(v), (0, False))                          # there is nobody to beat

    def test_against_somebody(self):
        v = self.evening()
        there = skittles.page(v)["there"]
        self.assertTrue(there, skittles.page(v)["why"])
        slope, ends = skittles.lean(v), collections.Counter()
        for game in range(12):
            skittles.start(v, there[game % len(there)]["id"])
            with self.assertRaises(ValueError):
                skittles.start(v)
            for n in range(15):
                standing = v.skittles["game"]["standing"]
                aim = round(skittles._best_aim(standing, 50, 450, slope)) if game < 8 else 5
                skittles.throw(v, n, 1, min(100, max(0, aim)), 450)
                if n % 3 == 2:
                    films = skittles.page(v)["game"]["theirs"]
                    self.assertEqual((len(films), sum(film["down"] for film in films)), (3, v.skittles["game"]["scores"][1][-1]))
            now = v.skittles["game"]
            ends[now["won"]] += 1
            self.assertNotIn("{", now["said"])
            self.assertTrue(all(0 <= score <= 27 for side in now["scores"] for score in side))
            self.assertTrue(now["done"])
        self.assertGreater(ends["you"], 3, ends)
        self.assertGreater(ends["them"], 3, ends)
        self.assertEqual(skittles.tally(v), (ends["you"], True))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "skittles")["star"])
        skittles.start(v, there[0]["id"])
        self.assertTrue(any(s["page"] == "skittles" for _, s in today.everything(v)))
        v.people[there[0]["id"]].alive = False
        self.assertIsNone(skittles.page(v)["game"])


class FlagsOnTheTower(unittest.TestCase):
    def test_the_alphabet(self):
        self.assertEqual("".join(sorted(flags.ARMS)), "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        self.assertEqual(len({frozenset(arms) for arms in flags.ARMS.values()}), 26)
        self.assertTrue(all(0 <= arm < 8 and a != b for a, b in flags.ARMS.values() for arm in (a, b)))
        # It is taught in circles. One arm stays where it is, and the other goes on round from there. J came late, and had to go in a gap.
        letters = iter("ABCDEFG" "HIKLMN" "OPQRS" "TUY-" "#JV" "WX" "Z")
        self.assertEqual({letter: {still, moving} for still in range(7) for moving, letter in zip(range(still + 1, 8), letters) if letter.isalpha()}, {letter: set(arms) for letter, arms in flags.ARMS.items()})
        # Some that anybody who was in the Scouts would know: both out sideways, both up, both low, and one straight up
        self.assertEqual([set(flags.ARMS[letter]) for letter in "RUND"], [{2, 6}, {3, 5}, {1, 7}, {4, 0}])

    def test_what_they_say(self):
        for seed in range(1, 9):
            v = Village(seed, date(2027, 3, 1), warm_up=0)
            seen = set()
            for number in range(25):
                now = flags.make(v, number)
                self.assertEqual(now, flags.make(v, number))
                self.assertRegex(now["words"], "^[A-Z]+( [A-Z]+)*$")
                self.assertNotIn("{", now["after"])
                self.assertEqual(len(set(now["lost"])), flags.SMUDGED[min(number, 5)])
                self.assertNotEqual(now["who"], now["far"])
                if number < len(flags.NEWS):
                    seen.add(now["after"])
            self.assertEqual(len(seen), len(flags.NEWS))

    def test_reading_and_waving_back(self):
        v = Village(5, date(2027, 3, 1), warm_up=0)
        v.run(20)
        before = v.dumps()
        self.assertIsNone(flags.page(v)["now"])
        self.assertEqual(v.dumps(), before)
        for early in (lambda: flags.read(v, 0, "A"), lambda: flags.send(v, "HELLO")):
            with self.assertRaises(ValueError):
                early()
        for count in range(1, 7):
            flags.begin(v)
            with self.assertRaises(ValueError):
                flags.begin(v)
            with self.assertRaises(ValueError):
                flags.send(v, "HELLO")
            now, page = v.flags["now"], flags.page(v)
            self.assertFalse(set(page["now"]["lost"]) & set(page["arms"]))
            self.assertEqual((page["now"]["words"], len(page["arms"])), ("", 26 - len(now["lost"])))
            right = now["words"].replace(" ", "")
            for number, letters in ((count, right), (count - 1, right[1:]), (count - 1, right.lower()), (count - 1, list(right)), (count - 1, None), (float(count - 1), right), (count - 1, "1" * len(right))):
                with self.assertRaises(ValueError):
                    flags.read(v, number, letters)
            wrong = ("B" if right[0] == "A" else "A") + right[1:]
            self.assertEqual(flags.read(v, count - 1, wrong)["wrong"], [0])
            self.assertEqual(flags.read(v, count - 1, right)["wrong"], [])
            self.assertEqual(flags.tally(v), (count, count >= 5))
            with self.assertRaises(ValueError):
                flags.begin(v)
            v = Village.from_dict(json.loads(v.dumps()))
            v.run(DAY)
            self.assertTrue(any(s["page"] == "flags" for _, s in today.everything(v)))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "flags")["star"])
        for odd in ("", "   ", "NO. 12", "é", None, 4, ["A"], "A" * 25):
            with self.assertRaises(ValueError):
                flags.send(v, odd)
        self.assertEqual(flags.send(v, " more   cake ")["text"], "MORE CAKE")
        somebody = next(p for p in v.living() if flags._plain(p.first))
        self.assertIn(somebody.first, flags.send(v, somebody.first)["said"])
        for n in range(9):
            flags.send(v, "ABCDEFGHI"[n])
        self.assertEqual([one["text"] for one in flags.page(v)["sent"]], ["I", "H", "G", "F", "E"])


class TheChurchWindow(unittest.TestCase):
    def test_there_is_only_one_way(self):
        for seed in range(1, 9):
            v = Village(seed, date(2027, 3, 1), warm_up=0)
            for number in range(7):
                now = window.make(v, number)
                self.assertEqual(now, window.make(v, number))
                pairs, centre = window.SIZES[min(number, 5)]
                self.assertEqual({len(now[key]) for key in ("panes", "touch", "answer", "fixed", "glass")}, {2 * pairs + centre})
                self.assertEqual(window._answers(now["touch"], now["glass"][:], 2), [now["answer"]])
                self.assertGreater(now["glass"].count(0), 4)
                if number < 2:
                    self.assertTrue(window._plain(now["touch"], now["glass"]))
                for n, near in enumerate(now["touch"]):
                    for m in near:
                        self.assertIn(n, now["touch"][m])
                        self.assertNotEqual(now["answer"][n], now["answer"][m])
                area = sum(abs(sum(a * d - c * b for (a, b), (c, d) in zip(pane, pane[1:] + pane[:1]))) / 2 for pane in now["panes"])
                whole = [(x, y) for x, y in window.outline()]
                self.assertAlmostEqual(area, abs(sum(a * d - c * b for (a, b), (c, d) in zip(whole, whole[1:] + whole[:1]))) / 2, delta=80)
                self.assertNotIn("{", now["broke"] + now["about"])

    def test_mending_them(self):
        v = Village(5, date(2027, 3, 1), warm_up=0)
        v.run(20)
        before = v.dumps()
        self.assertIsNone(window.page(v)["now"])
        self.assertEqual(v.dumps(), before)
        with self.assertRaises(ValueError):
            window.put(v, 0, 0, 1)
        window.begin(v)
        with self.assertRaises(ValueError):
            window.begin(v)
        now = v.window["now"]
        self.assertNotIn("answer", window.page(v)["now"])
        empty, still = now["glass"].index(0), now["fixed"].index(True)
        for number, pane, glass in ((1, empty, 1), (0, still, 1), (0, still, 0), (0, -1, 1), (0, 99, 1), (0, empty, 5), (0, empty, -1), (0, True, 1), (0, empty, True), (0, "1", 1), (None, empty, 1), (0, empty, 1.0)):
            with self.assertRaises(ValueError):
                window.put(v, number, pane, glass)
        window.put(v, 0, empty, now["answer"][empty] % 4 + 1)
        self.assertIn("wasn’t right", window.help_me(v))
        self.assertEqual(v.window["now"]["glass"][empty], 0)
        self.assertIn("one of the empty ones", window.help_me(v))
        window.clear(v)
        self.assertEqual([bool(colour) for colour in now["glass"]], now["fixed"])
        self.assertTrue(any(s["page"] == "window" for _, s in today.everything(v)))
        for count in range(1, 9):
            v = Village.from_dict(json.loads(v.dumps()))
            now = v.window["now"]
            for n, colour in enumerate(now["answer"]):
                if not now["fixed"][n]:
                    said = window.put(v, now["number"], n, colour)
            self.assertIn("the last one", said)
            self.assertEqual(window.mended(v), (count, count >= 3))
            page = window.page(v)
            self.assertEqual((page["now"]["done"], page["broken"], len(page["kept"])), (True, False, min(count, 6) - 1))
            with self.assertRaises(ValueError):
                window.put(v, now["number"], 0, 1)
            with self.assertRaises(ValueError):                                  # not until tomorrow
                window.begin(v)
            v.run(DAY)
            window.begin(v)
        self.assertTrue(any("three church windows" in line["text"] for line in v.chronicle))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "window")["star"])

    def test_the_vicar_can_do_all_of_it(self):
        v = Village(6, date(2027, 3, 1), warm_up=0)
        window.begin(v)
        for _ in range(40):
            if v.window["now"]["day"]:
                break
            window.help_me(v)
        self.assertEqual(window.mended(v), (1, False))


class FirstFooting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(8, date(2027, 12, 31), warm_up=0)
        v.run(20 * 60 - v.minute % DAY)
        cls.start = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.start))

    def answer(self, v):
        now = v.footing["now"]
        return next([w["id"] for w in order] for order in itertools.permutations(now["walkers"]) if all(firstfoot._pleases(door, w) for door, w in zip(now["doors"], order)))

    def test_there_is_one_way_of_doing_it(self):
        kinds = set()
        for seed in range(1, 41):
            v = Village(seed, date(2027, 12, 31), warm_up=0)
            now = firstfoot._plan(v, 2028)
            if not now:
                continue
            self.assertEqual(firstfoot._ways(now["doors"], now["walkers"]), 1, seed)
            self.assertEqual((len({d["host"] for d in now["doors"]}), len({w["id"] for w in now["walkers"]}), len({w["brings"] for w in now["walkers"]})), (6, 6, 6))
            self.assertFalse({d["host"] for d in now["doors"]} & {w["id"] for w in now["walkers"]})
            for door in now["doors"]:
                said = firstfoot._said(v, door)
                self.assertTrue(said[0].isupper() and said[-1] == "." and "{" not in said and "None" not in said, said)
                kinds |= {kind for kind, _ in door["wishes"]}
        self.assertEqual(kinds, set(firstfoot.WISHES))

    def test_at_midnight(self):
        v = self.v
        before = v.dumps()
        page = firstfoot.page(v)
        self.assertEqual((v.dumps(), page["open"], page["midnight"], len(page["doors"]), len(page["walkers"])), (before, True, 240, 6, 6))
        self.assertTrue(any(s["page"] == "firstfoot" for _, s in today.everything(v)))
        self.assertIn(dict(key="firstfoot", date="Now", away=0), yearahead.coming(v))
        right = self.answer(v)
        for wrong in (right[:5], right[:5] + right[:1], [None] * 6, "p1", None, right + right[:1], [[]] * 6, {}):
            with self.assertRaises(ValueError):
                firstfoot.send(v, wrong)
        with self.assertRaises(ValueError):
            firstfoot.wait(v)
        self.assertTrue(firstfoot.send(v, right[::-1]))
        with self.assertRaises(ValueError):
            firstfoot.send(v, right)
        firstfoot.wait(v)                                                        # you can change your mind until they go
        firstfoot.send(v, right)
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(3 * 60)
        self.assertTrue(firstfoot.page(v)["waiting"])
        v.run(70)
        page = firstfoot.page(v)
        self.assertEqual((page["over"], page["right"], page["open"], [d["pleased"] for d in page["doors"]]), (True, 6, False, [True] * 6))
        self.assertTrue(all(d["came"] and "{" not in d["came"] for d in page["doors"]))
        self.assertEqual(firstfoot.tally(v), (6, True))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "firstfoot")["star"])
        self.assertTrue(any("all six doors" in line["text"] for line in v.chronicle))
        v.run(3 * DAY)
        self.assertFalse(firstfoot.page(v)["up"])
        self.assertEqual(firstfoot.page(v)["past"], [dict(year=2028, right=6)])
        with self.assertRaises(ValueError):
            firstfoot.send(v, right)

    def test_better_late(self):
        v = self.v
        v.run(10 * 60)
        self.assertTrue(firstfoot.is_open(v))
        self.assertNotIn("firstfoot", nap.choices(v))
        right = self.answer(v)
        self.assertEqual(firstfoot.send(v, right[1:] + right[:1]), "")
        page = firstfoot.page(v)
        self.assertLess(page["right"], 6)
        self.assertEqual(page["right"], sum(d["pleased"] for d in page["doors"]))
        self.assertEqual(firstfoot.tally(v), (page["right"], False))

    def test_nobody_was_sent(self):
        v = self.v
        v.run(17 * 60)
        page = firstfoot.page(v)
        self.assertEqual((page["open"], page["over"], page["right"], firstfoot.tally(v)), (False, True, None, (0, False)))
        self.assertIn(page["luck"], missed.LINES["firstfoot"])
        v.run(368 * DAY)                                                         # there is a leap year in it
        self.assertEqual([p["year"] for p in v.footing["past"]], [2029, 2028][:len(v.footing["past"])])

    def test_somebody_has_gone_by_then(self):
        v = self.v
        firstfoot.send(v, self.answer(v))
        for pid in (v.footing["now"]["walkers"][0]["id"], v.footing["now"]["doors"][0]["host"]):
            v.people[pid].alive = False
        v.run(5 * 60)
        self.assertEqual(firstfoot.page(v)["right"], 6)


class NineMensMorris(unittest.TestCase):
    def village(self, hour=14):
        v = Village(8, date(2027, 5, 4), warm_up=0)
        v.run((hour * 60 - v.minute) % DAY)
        return v

    def lay(self, yours, theirs):
        return [1 if n in yours else -1 if n in theirs else 0 for n in range(24)]

    def game(self, v, yours, theirs, hand=(0, 0), **more):
        """A game against somebody easy, with the pebbles where they are wanted."""
        morris.start(v, morris.here(v)[0].id)
        v.morris["game"].update(board=morris._write(self.lay(yours, theirs)), hand=list(hand), **more)
        return v.morris["game"]

    def test_the_board(self):
        self.assertEqual((len(morris.MILLS), len({tuple(sorted(mill)) for mill in morris.MILLS})), (16, 16))
        self.assertEqual({len(through) for through in morris.THROUGH}, {2})
        self.assertEqual(sum(len(near) for near in morris.NEXT), 64)
        self.assertTrue(all(a in morris.NEXT[b] for a in range(24) for b in morris.NEXT[a]))
        self.assertTrue(all(b in morris.NEXT[a] for a, b, _ in morris.MILLS))

    def test_the_rules(self):
        self.assertEqual(len(morris.moves(self.lay([], []), 1, 9)), 24)
        # Closing a mill takes one, and not out of a mill, unless they are all in one
        found = morris.moves(self.lay([0, 1], [16, 17, 18, 22]), 1, 5)
        self.assertEqual([m for m in found if m[1] == 2], [(-1, 2, 22)])
        self.assertEqual({m[2] for m in morris.moves(self.lay([0, 1], [16, 17, 18]), 1, 5) if m[1] == 2}, {16, 17, 18})
        # Along the lines, and no further
        self.assertEqual(set(morris.moves(self.lay([0, 9, 12, 20], [8]), 1, 0)), {(0, 1, -1), (0, 7, -1), (9, 1, -1), (9, 10, -1), (9, 17, -1), (12, 11, -1), (12, 13, -1), (20, 19, -1), (20, 21, -1)})
        # Three of them can go anywhere, but sliding along your own mill isn't a new one
        self.assertEqual(len(morris.moves(self.lay([0, 9, 12], [8, 5, 6, 22]), 1, 0)), 3 * 17)
        self.assertEqual({m[2] for m in morris.moves(self.lay([0, 1, 2, 12], [20]), 1, 0) if m[0] == 2}, {-1})

    def test_moves_can_be_undone(self):
        dice, board, hand, side = random.Random(4), [0] * 24, [9, 9], 1
        for _ in range(120):
            mine = 0 if side == 1 else 1
            found = morris.moves(board, side, hand[mine])
            if not found or not hand[mine] and board.count(side) < 3:
                break
            for move in found:
                was = board[:]
                morris._do(board, side, move)
                self.assertEqual(board.count(-side), was.count(-side) - (move[2] >= 0))
                morris._undo(board, side, move)
                self.assertEqual(board, was)
            morris._do(board, side, dice.choice(found))
            hand[mine] -= hand[mine] > 0
            side = -side

    def test_they_see_what_is_in_front_of_them(self):
        for level in (2, 3, 4):
            for seed in range(4):
                move = morris.choose(self.lay([16, 5, 9], [0, 1, 3, 12]), -1, 0, 0, level, random.Random(seed))
                self.assertEqual(move[:2], (3, 2), level)                          # it wins the game
        for level in (3, 4):                                                     # and what is about to happen to them
            self.assertEqual(morris.choose(self.lay([0, 1, 13], [16, 12]), -1, 5, 5, level, random.Random(1))[1], 2)

    def test_some_are_better_than_others(self):
        def match(levels, seed):
            dice, board, hand, side = random.Random(seed), [0] * 24, [9, 9], 1
            for _ in range(160):
                mine = 0 if side == 1 else 1
                if not morris.moves(board, side, hand[mine]) or not hand[mine] and board.count(side) < 3:
                    return -side
                morris._do(board, side, morris.choose(board, side, hand[mine], hand[1 - mine], levels[mine], dice))
                hand[mine] -= hand[mine] > 0
                side = -side
            return 0
        self.assertGreater(sum(match((2, 1), n) for n in range(6)), 1)
        self.assertGreater(sum(match((3, 1), n) for n in range(4)), 1)

    def test_there_is_always_somebody(self):
        for hour in range(24):
            v = self.village(hour)
            before = v.dumps()
            page = morris.page(v)
            self.assertEqual(v.dumps(), before)
            self.assertTrue(page["here"], hour)
            self.assertEqual(page["here"][0]["id"] == morris.NOBODY, hour >= 22 or hour < 5)
            self.assertEqual(sorted(p["level"] for p in page["here"] if p["level"] < 4), [p["level"] for p in page["here"] if p["level"] < 4])
        with self.assertRaises(ValueError):
            morris.start(self.village(), morris.NOBODY)

    def test_whole_games(self):
        dice, ends = random.Random(7), collections.Counter()
        for hour in (14, 23):
            v = self.village(hour)
            for n in range(8):
                who = morris.NOBODY if hour == 23 and n < 1 else morris.here(v)[n % len(morris.here(v))].id
                rng = v.rng.getstate()
                morris.start(v, who)
                game = morris.current(v)
                for _ in range(300):
                    seen = morris.page(v)["game"]
                    if seen["over"]:
                        break
                    self.assertTrue(seen["said"][0].isupper() or seen["said"][0] in "“", seen["said"])
                    self.assertNotIn("{", seen["said"])
                    self.assertEqual(seen["board"].count("y") <= 9 - seen["hand"][0], True)
                    good = [m for m in seen["moves"] if m[2] >= 0]
                    steps = morris.play(v, seen["turn"], *dice.choice(good or seen["moves"]))["steps"]
                    self.assertEqual(steps[-1]["board"], game["board"])
                ends[game["over"]] += 1
                self.assertTrue(game["over"])
                self.assertEqual(v.rng.getstate(), rng)
                with self.assertRaises(ValueError):
                    morris.play(v, game["turn"], -1, 0, -1)
                morris.stop(v)
                v = Village.from_dict(json.loads(v.dumps()))
            self.assertEqual(sum(map(sum, v.morris["slate"].values())), 8)
        self.assertGreater(ends["won"], 0)
        self.assertGreater(ends["lost"], 0)

    def test_how_it_ends(self):
        v = self.village()
        game = self.game(v, [0, 1, 11, 20], [16, 18, 22])
        self.assertIn((11, 3, -1), morris.moves(morris._board(game), 1, 0))
        game["board"] = morris._write(self.lay([0, 1, 3, 20], [16, 18, 22]))
        morris.play(v, game["turn"], 3, 2, 18)
        self.assertEqual((game["over"], morris.tally(v)), ("won", (1, False)))
        morris.stop(v)
        game = self.game(v, [1, 7, 9, 15, 12, 5], [0, 8, 6, 14])                # nowhere to go, once the door is shut
        morris.play(v, game["turn"], 12, 13, -1)
        self.assertEqual((game["over"], morris.moves(morris._board(game), -1, 0)), ("won", []))
        morris.stop(v)
        game = self.game(v, [0, 2, 12, 20], [16, 4, 22, 14], still=morris.LONG - 1)
        morris.play(v, game["turn"], 0, 7, -1)
        self.assertEqual(game["over"], "draw")
        morris.stop(v)
        with self.assertRaises(ValueError):
            morris.stop(v)

    def test_second_thoughts(self):
        v = self.village()
        morris.start(v, morris.here(v)[0].id)
        game = morris.current(v)
        with self.assertRaises(ValueError):
            morris.take_back(v, 0)
        morris.play(v, 0, -1, 4, -1)
        self.assertTrue(morris.page(v)["game"]["back"])
        morris.take_back(v, 1)
        self.assertEqual((game["board"], game["hand"]), (" " * 24, [9, 9]))
        morris.play(v, 2, -1, 9, -1)
        self.assertFalse(morris.page(v)["game"]["back"])
        with self.assertRaises(ValueError):
            morris.take_back(v, 3)
        for left in (2, 1, 0):
            self.assertIn(tuple(morris.ask(v, 3)["hint"]), morris.moves(morris._board(game), 1, game["hand"][0]))
            self.assertEqual(game["hints"], left)
        for wrong in (lambda: morris.ask(v, 3), lambda: morris.play(v, 2, -1, 0, -1), lambda: morris.play(v, 3, -1, 9, -1), lambda: morris.play(v, 3, -1, True, -1), lambda: morris.play(v, 3, "a", None, []), lambda: morris.play(v, 3, -1, 99, -1), lambda: morris.start(v, morris.here(v)[1].id)):
            with self.assertRaises(ValueError):
                wrong()
        morris.stop(v)
        for wrong in ("p99", None, 3, []):
            with self.assertRaises(ValueError):
                morris.start(v, wrong)

    def test_the_star(self):
        v = self.village()
        for person in morris.here(v)[:3]:
            self.assertFalse(morris.tally(v)[1])
            morris.start(v, person.id)
            morris._finish(v, morris.current(v), "won")
            morris.stop(v)
        self.assertEqual(morris.tally(v), (3, True))
        self.assertEqual(sum("three different people" in line["text"] for line in v.chronicle), 1)
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "morris")["star"])
        v = self.village(23)
        morris.start(v, morris.NOBODY)
        morris._finish(v, morris.current(v), "stuck")
        self.assertIn("nobody lost", v.chronicle[-1]["text"])


class ANewerVersion(unittest.TestCase):
    """village.py --update. It is allowed to change the program, and nothing else."""
    NEW = {"village.py": "print('new')\n", "slumber/sim.py": "NEW = 1\n", "slumber/server.py": "", "slumber/web/index.html": "<p>New", "my_village.py": "THEIRS = 1\n", "docs/a.jpg": "x"}

    def zipped(self, files=None, top="little-slumber-main/"):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as box:
            for name, text in (self.NEW if files is None else files).items():
                box.writestr(top + name, text)
        return data.getvalue()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.here = Path(folder.name)
        for name, text in {"village.py": "print('old')\n", "slumber/sim.py": "OLD = 1\n", "slumber/gone.py": "", "my_village.py": "MINE = 1\n", "saves/village.json": "{}", "shopping.txt": "eggs"}.items():
            (self.here / name).parent.mkdir(exist_ok=True)
            (self.here / name).write_bytes(text.encode())

    def everything(self):
        return {path.relative_to(self.here).as_posix(): path.read_text() for path in self.here.rglob("*") if path.is_file()}

    def test_it_changes_the_program_and_nothing_else(self):
        self.assertTrue(update.install(self.here, self.zipped()))
        now = self.everything()
        self.assertEqual((now["village.py"], now["slumber/sim.py"], now["docs/a.jpg"]), ("print('new')\n", "NEW = 1\n", "x"))
        self.assertEqual((now["my_village.py"], now["saves/village.json"], now["shopping.txt"]), ("MINE = 1\n", "{}", "eggs"))
        self.assertNotIn("slumber/gone.py", now)
        self.assertEqual(now["old-version/village.py"], "print('old')\n")
        self.assertIn("old-version/slumber/gone.py", now)
        self.assertFalse((self.here / "new-version").exists())
        self.assertFalse(update.install(self.here, self.zipped()))               # nothing newer, so what was kept is still kept
        self.assertEqual(self.everything(), now)
        self.assertTrue(update.install(self.here, self.zipped({**self.NEW, "village.py": "print('newer')\n"})))
        self.assertEqual(self.everything()["old-version/village.py"], "print('new')\n")

    def test_nothing_changes_if_it_is_no_good(self):
        before = self.everything()
        for data in (b"", b"<html>Not found", self.zipped()[:-40], self.zipped({"hello.txt": "hello"}), self.zipped({**self.NEW, "../../outside.py": ""}), self.zipped(top="/etc/"), self.zipped({**self.NEW, "C:/x.py": ""}), self.zipped({**self.NEW, "slumber/sim.py": "match = = 1"})):
            with self.assertRaises(update.NoGood):
                update.install(self.here, data)
            self.assertEqual(self.everything(), before)
        (self.here / ".git").mkdir()
        with self.assertRaisesRegex(update.NoGood, "git pull"):
            update.install(self.here, self.zipped())
        self.assertEqual(self.everything(), before)

    def test_it_goes_back_if_it_gets_stuck(self):
        before, rename = self.everything(), Path.rename
        for stuck in range(1, 8):
            tries = itertools.count(1)

            def sticky(path, to, stuck=stuck, tries=tries):
                if next(tries) == stuck:
                    raise PermissionError("somebody is using it")
                return rename(path, to)
            with mock.patch.object(update, "TRIES", 1), mock.patch.object(Path, "rename", sticky):
                try:
                    update.install(self.here, self.zipped())
                except update.NoGood:
                    pass
                else:
                    break
            self.assertEqual(self.everything(), before, stuck)
        self.assertGreater(stuck, 4)

    def test_it_waits_for_the_virus_checker(self):
        """Every one of them is refused twice, and then allowed, which is what Windows is like."""
        rename, asked, waits = Path.rename, collections.Counter(), []

        def busy(path, to):
            asked[path, to] += 1
            if asked[path, to] < 3:
                raise PermissionError("somebody is looking at it")
            return rename(path, to)
        with mock.patch.object(update, "TRIES", 9), mock.patch.object(update.time, "sleep", waits.append), mock.patch.object(Path, "rename", busy):
            self.assertTrue(update.install(self.here, self.zipped()))
            self.assertEqual(len(waits), 2 * len(asked))
            with self.assertRaises(PermissionError):
                update.patiently(mock.Mock(side_effect=PermissionError))
        self.assertTrue(5 < sum(waits[-8:]) < 10)
        with mock.patch.object(update, "TRIES", 1), self.assertRaises(PermissionError):
            update.patiently(mock.Mock(side_effect=[PermissionError, "well"]))

    def github(self, order, good=None, files=None):
        """Something that answers like GitHub. The newest is first."""
        def fetch(address=update.NEWEST):
            if address == update.CHANGES:
                return json.dumps([dict(sha=sha, commit=dict(message=f"Change {sha[0]}\n\nMore about it")) for sha in order]).encode()
            if address == update.PASSED:
                if good is None:
                    raise update.NoGood("too many questions")
                return json.dumps(dict(workflow_runs=[dict(head_sha=good)])).encode()
            if address.startswith("https://raw."):
                return b'"""Words."""\n\nVERSION = "1.7"      # words\n'
            self.asked = address
            return self.zipped(files)
        return mock.patch.object(update, "fetch", fetch)

    def is_now(self, sha):
        (self.here / "slumber" / "version.txt").write_text(f"{sha} 2026-12-01\n")

    def test_looking(self):
        a, b, c, d = (letter * 40 for letter in "abcd")
        before = self.everything()
        with self.github([a, b, c]):
            found = update.look(self.here)                                       # nobody knows how old this one is
            self.assertEqual((found["version"], found["known"], found["news"]), (a, False, ["Change a", "Change b", "Change c"]))
            self.assertEqual(self.everything(), before)
            self.is_now(c)
            self.assertEqual(update.look(self.here), dict(version=a, number="1.7", known=True, news=["Change a", "Change b"], more=0))
            self.is_now(a)
            self.assertEqual(update.look(self.here)["version"], "")
        with self.github([a, b, c, d], good=b):                                  # the newest hasn't been tested yet
            self.assertEqual(update.look(self.here)["version"], "")
            self.is_now(b)
            self.assertEqual(update.look(self.here)["version"], "")
            self.is_now(d)
            self.assertEqual((update.look(self.here)["version"], update.look(self.here)["news"]), (b, ["Change b", "Change c"]))
        for odd in (b"[]", b"{}", b"<html>", b'[{"sha": "../../x", "commit": {"message": "x"}}]', b'[{"sha": 4}]'):
            with mock.patch.object(update, "fetch", lambda address, odd=odd: odd), self.assertRaises(update.NoGood):
                update.look(self.here)
        self.assertEqual(update.version(Path(update.__file__).parent.parent)[0][:1] in "0123456789abcdef", True)

    def test_the_number(self):
        root = Path(update.__file__).resolve().parent.parent
        self.assertEqual(update.number((root / "slumber" / "__init__.py").read_text(encoding="utf-8")), slumber.VERSION)
        numbers = re.findall(r"^## (\d+\.\d+(?:\.\d+)?) \(\d+ \w+ \d{4}\)$", (root / "CHANGES.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(numbers[0], slumber.VERSION, "CHANGES.md has to say what is in this version")
        self.assertEqual(numbers, sorted(set(numbers), key=lambda one: [int(part) for part in one.split(".")], reverse=True))
        self.assertEqual(update.number("nothing"), "")
        self.assertTrue(update.whats_in(root))
        self.assertTrue(all(line[-1] == "." and "*" not in line and "\n" not in line for line in update.whats_in(root)))
        self.assertEqual(update.whats_in(self.here), [])
        said = update.about(self.here)
        self.assertTrue(said.startswith(f"Little Slumber {slumber.VERSION}, from the ZIP. Python 3."), said)
        self.is_now("abcdef0" + "1" * 33)
        self.assertIn("(abcdef0, 2026-12-01)", update.about(self.here))
        self.assertNotIn(str(self.here), update.about(self.here))

    def test_there_and_back(self):
        before, a = self.everything(), "a" * 40
        self.assertFalse(update.can_go_back(self.here))
        with self.assertRaises(update.NoGood):
            update.go_back(self.here)
        (self.here / "slumber" / "server.py").write_text("")
        (self.here / "slumber" / "web").mkdir()
        (self.here / "slumber" / "web" / "index.html").write_text("<p>Old")
        before = self.everything()

        def doesnt_work():
            raise update.NoGood("no")
        with self.github([a]):
            with self.assertRaises(update.NoGood):
                update.get(self.here, a, doesnt_work)
            left = self.everything()
            self.assertEqual({name: text for name, text in left.items() if name in before}, before)
            self.assertFalse((self.here / "old-version").exists())
            self.assertTrue(update.get(self.here, a))
        self.assertIn(a, self.asked)
        after = self.everything()
        self.assertTrue(update.can_go_back(self.here))
        with self.assertRaises(update.NoGood):
            update.go_back(self.here, doesnt_work)
        self.assertEqual(self.everything(), after)
        update.go_back(self.here)
        now = self.everything()
        self.assertEqual({name: now[name] for name in before}, before)
        self.assertEqual(now["old-version/village.py"], "print('new')\n")
        update.go_back(self.here)
        self.assertEqual(self.everything(), after)

    def test_going_back_gets_stuck(self):
        with self.github(["a" * 40]):
            update.get(self.here, "a" * 40)
        for name in update.NEEDED:
            (self.here / "old-version" / name).parent.mkdir(parents=True, exist_ok=True)
            (self.here / "old-version" / name).write_text("old")
        before, rename = self.everything(), Path.rename
        for stuck in range(1, 20):
            tries = itertools.count(1)

            def sticky(path, to, stuck=stuck, tries=tries):
                if next(tries) == stuck:
                    raise PermissionError("somebody is using it")
                return rename(path, to)
            with mock.patch.object(update, "TRIES", 1), mock.patch.object(Path, "rename", sticky):
                try:
                    update.go_back(self.here)
                except update.NoGood:
                    pass
                else:
                    break
            shutil.rmtree(self.here / "new-version", ignore_errors=True)
            self.assertEqual(self.everything(), before, stuck)
        self.assertGreater(stuck, 4)

    def test_nothing_happens_without_asking(self):
        saved, started = [], []
        one = update.Updater(self.here, self.here / "saves" / "village.json", lambda: saved.append(1))
        a = "a" * 40
        with mock.patch.object(update, "fetch", side_effect=AssertionError("nobody asked")):
            self.assertEqual((one.page()["found"], one.page()["doing"], one.page()["able"]), (None, "", False))
            for do, which in (("get", a), ("get", ""), ("back", "")):
                with self.assertRaises(ValueError):                              # it can't start itself again yet
                    one.begin(do, which)
            one.restart = lambda: started.append(1)
            for which in (a, "", None, 3, ["x"]):
                with self.assertRaises(ValueError):                              # and nobody has looked
                    one.begin("get", which)
            with self.assertRaises(KeyError):
                one.begin("everything")
        before = self.everything()
        with self.github([a]):
            one.begin("look").join()
            self.assertEqual((one.page()["found"]["version"], one.page()["doing"], self.everything()), (a, "", before))
            with self.assertRaises(ValueError):
                one.begin("get", "b" * 40)
            one.begin("get", a).join()                                           # the new one here is only pretending, so it can't open a village
        self.assertIn("couldn't open", one.page()["said"])
        self.assertEqual((one.page()["doing"], started, saved, self.everything()["village.py"]), ("", [], [1], before["village.py"]))
        self.assertIsNone(one.page()["found"])                                   # so it has to look again, in case there is a better one
        with self.github([a]), mock.patch.object(update, "trial", lambda *_: None):
            one.begin("look").join()
            one.begin("get", a).join()
        self.assertEqual((one.page()["doing"], started, self.everything()["village.py"]), ("restart", [1], "print('new')\n"))
        with self.assertRaises(ValueError):
            one.begin("look")                                                    # it's busy

    def test_it_only_looks_by_itself_if_it_may(self):
        one, a = update.Updater(self.here, self.here / "saves" / "village.json", lambda: None), "a" * 40
        with mock.patch.object(update, "look", side_effect=AssertionError("nobody said that it could")):
            self.assertFalse(one.page()["by_itself"])
            self.assertIsNone(one.look_if_it_is_time())
            for odd in (1, "yes", None):
                with self.assertRaises(ValueError):
                    one.let_it(odd)
            one.let_it(False)
        looked = []
        with mock.patch.object(update, "look", lambda here: looked.append(1) or dict(version=a, number="9.9", known=True, news=[], more=0)), mock.patch.object(update, "get", side_effect=AssertionError("it may only look")):
            before = {name: text for name, text in self.everything().items()}
            one.let_it(True)
            until = time.monotonic() + 10
            while one.doing and time.monotonic() < until:
                time.sleep(0.01)
            self.assertEqual((looked, one.page()["by_itself"], one.found["version"]), ([1], True, a))
            self.assertIsNone(one.look_if_it_is_time())                          # not twice in a day
            two = update.Updater(self.here, self.here / "saves" / "village.json", lambda: None)
            self.assertTrue(two.may_look())                                      # it remembers
            two.look_if_it_is_time().join()                                      # but not what it found, so it has to look when it starts
            self.assertIsNone(two.look_if_it_is_time())
            with mock.patch.object(update.time, "monotonic", lambda now=time.monotonic(): now + update.EVERY + 5):
                two.look_if_it_is_time().join()
            self.assertEqual(len(looked), 3)
            after = self.everything()
            after.pop("saves/looking.txt")
            self.assertEqual(after, before)
        one.looked = None
        with mock.patch.object(update, "look", side_effect=update.NoGood("not online")):
            one.look_if_it_is_time().join()
        self.assertEqual((one.said, one.doing), ("", ""))                        # it doesn't make a fuss
        one.let_it(False)
        self.assertFalse(one.page()["by_itself"])
        self.assertFalse(one.note.exists())

    def test_the_trial(self):
        here, save = Path(update.__file__).resolve().parent.parent, self.here / "saves" / "village.json"
        save.write_text(json.dumps(dict(saved_at=0, village=Village(3, date(2027, 3, 1), warm_up=0).to_dict())))
        before = save.read_bytes()
        update.trial(here, save)
        self.assertEqual(save.read_bytes(), before)
        save.write_text(json.dumps(dict(saved_at=0, village=dict(version=-1))))
        with self.assertRaises(update.NoGood):
            update.trial(here, save)

    def test_it_really_starts_again(self):
        """Run a real one, change it over while it is running, and wait for it to come back. Windows does this differently from everybody else."""
        real, home = Path(update.__file__).resolve().parent.parent, self.here / "home"
        for where in (home, home / "old-version"):
            shutil.copytree(real / "slumber", where / "slumber", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy(real / "village.py", where / "village.py")
        (home / "old-version" / "slumber" / "web" / "which.txt").write_text("the other one")
        save = home / "saves" / "village.json"
        save.parent.mkdir()
        save.write_text(json.dumps(dict(saved_at=time.time(), village=Village(3, date(2027, 3, 1), warm_up=0).to_dict())))
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            address = f"http://127.0.0.1:{free.getsockname()[1]}"

        def ask(path, body=None):
            question = urllib.request.Request(address + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(question, timeout=10) as reply:
                return json.loads(reply.read())

        def once(ready, give_up=90):
            """What the page says, as soon as it says what is wanted."""
            until = time.monotonic() + give_up
            while time.monotonic() < until:
                try:
                    page = ask("/api/update")
                    if ready(page):
                        return page
                except (OSError, ValueError):
                    pass
                time.sleep(0.2)
            log.seek(0)
            self.fail("It never came back. It said: " + log.read().decode("utf-8", "replace"))
        pids = set()
        with tempfile.TemporaryFile() as log:
            process = subprocess.Popen([sys.executable, str(home / "village.py"), "--no-browser", "--port", address.rsplit(":", 1)[1], "--save", str(save)], cwd=str(home), stdin=subprocess.DEVNULL, stdout=log, stderr=log)
            try:
                first = once(lambda page: page["able"])
                pids.add(int(first["started"].split()[0]))
                name = ask("/api/world")["names"]["village"]
                self.assertTrue(ask("/api/update", dict(do="back"))["ok"])
                second = once(lambda page: page["said"] or page["started"] != first["started"] and page["able"])
                pids.add(int(second["started"].split()[0]))
                self.assertEqual(second["said"], "")
                self.assertNotEqual(second["started"], first["started"])
                with urllib.request.urlopen(address + "/which.txt", timeout=10) as reply:
                    self.assertEqual(reply.read(), b"the other one")
                self.assertEqual(ask("/api/world")["names"]["village"], name)
                self.assertTrue(second["back"])
            finally:
                for pid in pids | {process.pid}:                                 # on Windows the new one isn't the same program as the old one
                    with contextlib.suppress(OSError):
                        os.kill(pid, signal.SIGTERM)
                process.wait(30)
                time.sleep(0.5)

    @unittest.skipUnless(shutil.which("git"), "there is no git here")
    def test_git_waits_for_the_tests(self):
        def git(where, *words):
            return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false", *words], cwd=where, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
        far, near, made = self.here / "far", self.here / "near", []
        far.mkdir()
        git(far, "init", "-q")
        for name in ("First", "Second", "Third", "Fourth"):
            git(far, "commit", "-q", "--allow-empty", "-m", name)
            made.append(git(far, "rev-parse", "HEAD"))
        git(self.here, "clone", "-q", str(far), str(near))
        git(near, "reset", "-q", "--hard", made[1])
        for good, version, news in ((made[3], made[3], ["Fourth", "Third"]), (made[2], made[2], ["Third"]), (made[1], "", []), (made[0], "", []), (None, made[3], ["Fourth", "Third"]), ("f" * 40, made[3], ["Fourth", "Third"]), ("--output=x", made[3], ["Fourth", "Third"])):
            with self.github(["a" * 40], good=good):
                found = update.look(near)
            self.assertEqual((found["version"], found["news"]), (version, news), good)

    @unittest.skipUnless(shutil.which("git"), "there is no git here")
    @mock.patch.object(update, "_passed", lambda: "")
    def test_a_copy_from_git(self):
        def git(where, *words):
            return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false", *words], cwd=where, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        far, near = self.here / "far", self.here / "near"
        far.mkdir()
        git(far, "init", "-q")
        (far / "village.py").write_text("old")
        git(far, "add", ".")
        git(far, "commit", "-q", "-m", "First")
        git(self.here, "clone", "-q", str(far), str(near))
        self.assertEqual(update.look(near)["version"], "")
        (far / "village.py").write_text("new")
        git(far, "commit", "-q", "-a", "-m", "A snail\n\nIt is slow")
        found = update.look(near)
        self.assertIn("from git", update.about(near))
        self.assertEqual(len(update.version(near)[0]), 40)
        self.assertEqual((found["news"], (near / "village.py").read_text()), (["A snail"], "old"))

        def doesnt_work():
            raise update.NoGood("no")
        with self.assertRaises(update.NoGood):
            update.get(near, found["version"], doesnt_work)
        self.assertEqual((near / "village.py").read_text(), "old")
        (near / "village.py").write_text("mine")                                 # it won't tread on what somebody has written
        with self.assertRaises(update.NoGood):
            update.get(near, found["version"])
        self.assertEqual((near / "village.py").read_text(), "mine")
        (near / "village.py").write_text("old")
        self.assertTrue(update.get(near, found["version"]))
        self.assertEqual(((near / "village.py").read_text(), update.can_go_back(near)), ("new", False))

    def test_no_answer(self):
        with self.assertRaisesRegex(update.NoGood, "online"):
            update.fetch("http://127.0.0.1:9/")

    def test_the_new_things_are_on_the_board(self):
        board = (Path(update.__file__).parent / "web" / "board.js").read_text(encoding="utf-8")
        newest = json.loads(re.search(r"const NEWEST = (\[.*?\]);", board).group(1))
        for key in newest:
            self.assertIn(f'["{key}", "', board)
        self.assertEqual(len(set(newest)), len(newest))


class TheMilkFloat(unittest.TestCase):
    def said(self, code, n=0, morning=0):
        """What it says about these instructions, and the line."""
        try:
            tree = milk._read(code)
        except milk.Trouble as trouble:
            return trouble.said, trouble.line
        trouble = milk.drive(milk.ROUNDS[n]["mornings"][morning], tree)[1]
        return (trouble.said, trouble.line) if trouble else ("", None)

    def test_every_round_can_be_done(self):
        known = set()
        for n, one in enumerate(milk.ROUNDS):
            tree = milk._read(one["answer"])
            self.assertLessEqual(one["best"], milk.count(tree), one["name"])
            self.assertLessEqual(milk.count(tree), one["best"] + 1, one["name"])
            known |= set(one["new"])
            for morning in one["mornings"]:
                self.assertEqual(len({len(row) for row in morning}), 1, one["name"])
                self.assertEqual(len(morning), len(one["mornings"][0]))
                film, trouble = milk.drive(morning, tree)
                self.assertIsNone(trouble, one["name"])
                self.assertEqual(sum(step[0] == "bottle" for step in film), milk.Driver(morning).bottles())
            # Nothing in the answer that hasn't been explained by then
            used = {word for word in list(milk.WORDS) + list(milk.MEANS) if re.search(rf"\\b{word}\\b", one["answer"])}
            self.assertLessEqual(used - {"else"}, known, one["name"])
        self.assertEqual(known, set(milk.WORDS) | set(milk.MEANS))
        for n, one in enumerate(milk.ROUNDS):                                    # one answer won't do for all the mornings unless it looks
            if len(one["mornings"]) > 1:
                self.assertNotEqual(self.said("while clear():\n    forward()\n    deliver()", n), ("", None))

    def test_it_says_what_is_wrong(self):
        for code, wanted, line in (("forward", "needs its brackets", 1), ("forwad()", "Did you mean forward?", 1), ("for n in range(3)\n    forward()", "a colon", 1), ("for n in range(3):\nforward()", "pushed in underneath", 2),
                                   ("forward()\n  forward()", "spaces at the beginning", 2), ("forward(", "bracket missing", 1), ("if wanted() = 1:\n    left()", "it takes two: ==", 1), ("forward()\nforward()\nforward()\nforward()\nforward()", "hedge", 4),
                                   ("deliver()", "nobody wanted one", 1), ("while True:\n    left()", "gone flat", 2), ("forward()", "still on it", None), ("forward(3)", "nothing to put in the brackets", 1), ("import os", "real Python, but", 1), ("x = 'a'", "whole numbers", 1),
                                   ("x += 1", "doesn’t know what “x” is", 1), ("forward = 1", "already means something", 1), ("break", "inside a “for”", 1), ("def go():\n    go()\ngo()", "never have come back", 2), ("x = 1 // 0", "between nobody", 1), ("x = 2 ** 9", "draws the line", 1),
                                   ("x = 1000000\nx = x * x", "too big", 2), ("for n in [1]:\n    left()", "one sort of “for”", 1), ("for n in range(0, 5, 0):\n    left()", "steps of nothing", 1), ("def go(a):\n    left()\ngo()", "wants 1 in its brackets, and it got nothing", 3),
                                   ("__import__('os')", "doesn’t know how to", 1), ("(1).real", "can’t work that out", 1), ("left().x()", "doesn’t understand that", 1), ("lambda: 1", "can’t work that out", 1)):
            said, at = self.said(code)
            self.assertIn(wanted, said, code)
            self.assertEqual(at, line, code)

    def test_a_small_corner_of_python(self):
        """What it does know, it does as Python would."""
        code = "# a note\n'another'\ntotal = 0\nfor n in range(1, 6, 2):\n    if n == 3:\n        continue\n    total += n\ndef on(many):\n    for i in range(many):\n        forward()\nwhile not total < 6 and True:\n    total -= 1\n    if total % 5 == 0 or total // 5 > 7:\n        break\non(total - 2)\ndeliver()"
        self.assertEqual(self.said(code), ("", None))

    def test_rubbish(self):
        """Whatever is typed, it's only ever a remark."""
        v, dice = Village(8, date(2027, 5, 5), warm_up=0), random.Random(5)
        for code in ("(" * 1900, "-" * 1900 + "1", "not " * 480 + "1", "[" * 300 + "]" * 300, "x=" * 900 + "1", "\0", "\ud800", "é()", "if 1:\n" * 200, "1+" * 900 + "1", "while clear" + "()" * 900 + ": left()"):
            got = milk.go(v, 0, code)
            self.assertTrue(got["said"] and not got["won"], code[:20])
        bits = ["for n in range(9):", "while clear():", "if wanted():", "else:", "def go():", "go()", "forward()", "left()", "right()", "deliver()", "n = n + 1", "break", "(", ")", ":", "clear_left() and", "not", "pass", "while True:", "@", "'"]
        for _ in range(300):
            code = "\n".join("    " * dice.randrange(4) + dice.choice(bits) for _ in range(dice.randrange(1, 12)))
            got = milk.go(v, dice.randrange(12), code)
            self.assertTrue(got["said"])
            self.assertLessEqual(max((len(film) for film in got["films"]), default=0), milk.BATTERY)
        json.dumps(server.off_it_goes(SimpleNamespace(village=v), dict(round=0, code="forward()")))

    def test_the_village_hears(self):
        v = Village(8, date(2027, 5, 5), warm_up=0)
        saved, page = v.dumps(), milk.page(v)
        self.assertEqual((v.dumps(), [one["done"] for one in page["rounds"]]), (saved, [None] * 12))
        for wrong in ((12, "left()"), (-1, "left()"), (True, "left()"), ("0", "left()"), (0, ""), (0, "  \n"), (0, None), (0, "#" * 2001)):
            with self.assertRaises(ValueError):
                milk.go(v, *wrong)
        self.assertEqual(v.dumps(), saved)
        for _ in range(3):
            self.assertFalse(milk.go(v, 0, "left()\nforward()")["won"])
        self.assertEqual(sum("in a hedge" in line["text"] for line in v.chronicle), 1)
        for n, one in enumerate(milk.ROUNDS):
            self.assertEqual(milk.tally(v), (n, False))
            got = milk.go(v, n, one["answer"] + "\npass")
            self.assertTrue(got["won"], got["said"])
            self.assertTrue(milk.go(v, n, one["answer"])["won"])
        v = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(milk.tally(v), (12, True))
        self.assertEqual([one["code"] for one in milk.page(v)["rounds"]], [one["answer"] for one in milk.ROUNDS])
        self.assertEqual(milk.page(v)["rounds"][0]["done"], 4)
        self.assertEqual(sum("every round in the parish" in line["text"] for line in v.chronicle), 1)
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "milk")["star"])


class Conkers(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 10, 4), warm_up=0)
        self.v.run((10 * 60 - self.v.minute) % DAY)

    def test_looks_are_a_clue(self):
        """Small dull flat ones are harder than big shiny round ones, but not always."""
        good, bad = [], []
        for seed in range(400):
            for one in conkers._under_the_tree(SimpleNamespace(seed=seed), 1):
                self.assertIn(one["hard"], range(1, 6))
                if (one["size"], one["hole"]) == (0, False) and one["shine"] < 2 and one["shape"] == "flat":
                    good.append(one["hard"])
                if one["size"] == 2 and one["shine"] == 2:
                    bad.append(one["hard"])
        self.assertGreater(sum(good) / len(good), sum(bad) / len(bad) + 1.5)
        self.assertGreater(max(bad), min(good))

    def test_names(self):
        self.assertEqual([conkers.called(n) for n in (0, 1, 8, 11, 18, 20, 21, 80, 100)], ["a none-er", "a one-er", "an eight-er", "an eleven-er", "an eighteen-er", "a twenty-er", "a 21-er", "an 80-er", "a 100-er"])

    def test_a_match(self):
        v = self.v
        saved, page = v.dumps(), conkers.page(v)
        self.assertEqual((v.dumps(), conkers.page(Village.from_dict(json.loads(saved)))), (saved, page))
        self.assertEqual((page["up"], page["mine"], len(page["found"]), len(page["others"]), page["dips"]), (True, None, 5, 3, 2))
        self.assertNotIn("hard", json.dumps(page["found"] + page["others"]))
        who = page["others"][0]["id"]
        for wrong in (lambda: conkers.take(v, 5), lambda: conkers.take(v, True), lambda: conkers.take(v, "0"), lambda: conkers.dip(v, -1), lambda: conkers.soak(v), lambda: conkers.challenge(v, who), lambda: conkers.hit(v, 50)):
            with self.assertRaises(ValueError):
                wrong()
        self.assertEqual(v.dumps(), saved)
        conkers.dip(v, 0)
        conkers.dip(v, 1)
        for n in (0, 2):
            with self.assertRaises(ValueError):
                conkers.dip(v, n)
        self.assertEqual([one["sinks"] is None for one in conkers.page(v)["found"]], [False, False, True, True, True])
        conkers.take(v, 0)
        v.conkers["mine"]["hard"] = 5
        for wrong in ("nobody", None, 7, [who]):
            with self.assertRaises(ValueError):
                conkers.challenge(v, wrong)
        conkers.challenge(v, who)
        for wrong in (-1, 101, 50.0, True, "50", None):
            with self.assertRaises(ValueError):
                conkers.hit(v, wrong)
        for wrong in (lambda: conkers.take(v, 1), lambda: conkers.soak(v), lambda: conkers.challenge(v, page["others"][1]["id"])):
            with self.assertRaises(ValueError):
                wrong()
        got = conkers.hit(v, 100)
        v = Village.from_dict(json.loads(v.dumps()))
        for _ in range(conkers.ROUNDS):
            if got["over"]:
                break
            self.assertEqual(got["blows"][-1]["theirs"], conkers.page(v)["match"]["whole"])
            got = conkers.hit(v, 100)
        self.assertEqual((got["over"], v.conkers["mine"]["score"], conkers.page(v)["match"]), ("won", 1 + page["others"][0]["score"], None))
        with self.assertRaises(ValueError):                                      # they have gone in
            conkers.challenge(v, who)

    def test_the_end_of_it(self):
        """It breaks in the end, or it's time for tea."""
        ends = collections.Counter()
        for seed in range(12):
            v = Village(seed, date(2027, 10, 4), warm_up=0)
            v.run((10 * 60 - v.minute) % DAY)
            conkers.take(v, 0)
            v.conkers["mine"].update(score=7, hard=1 if seed % 2 else 6)
            conkers.challenge(v, conkers.page(v)["others"][2 if seed % 2 else 0]["id"])
            for n in range(conkers.ROUNDS):
                got = conkers.hit(v, 0)
                if got["over"]:
                    break
            ends[got["over"]] += 1
            self.assertTrue(got["said"])
            if got["over"] == "lost":
                self.assertIsNone(conkers.page(v)["mine"])
                self.assertIn("a piece of string", " ".join(line["text"] for line in v.chronicle))
        self.assertGreater(ends["lost"], 0)
        self.assertEqual(ends["won"], 0)

    def test_vinegar(self):
        """It works, and about one person in four can smell it."""
        caught = tries = 0
        for seed in range(14):
            v = Village(seed, date(2027, 10, 4), warm_up=0)
            v.run((10 * 60 - v.minute) % DAY)
            for one in conkers.page(v)["others"]:
                v.conkers.update(match=None, mine=dict(size=1, shine=1, shape="flat", hard=3, score=0, whole=100, soaked=False, old=False))
                conkers.soak(v)
                self.assertEqual(v.conkers["mine"]["hard"], 4)
                with self.assertRaises(ValueError):
                    conkers.soak(v)
                conkers.challenge(v, one["id"])
                tries, caught = tries + 1, caught + (v.conkers["mine"] is None)
        self.assertTrue(.08 < caught / tries < .5, (caught, tries))

    def test_the_drawer(self):
        v = self.v
        conkers.take(v, 0)
        v.conkers["mine"].update(hard=4, score=10)
        v.conkers["best"] = 10
        v.run(50 * DAY)
        page = conkers.page(v)
        self.assertEqual((page["up"], page["season"], page["mine"]["score"]), (False, False, 10))
        with self.assertRaises(ValueError):
            conkers.take(v, 1)
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "conkers")["star"])
        v.run(320 * DAY)
        self.assertEqual((v.conkers["mine"]["hard"], conkers.page(v)["mine"]["old"], conkers.is_open(v)), (5, True, True))
        self.assertIn("first conker of the year", " ".join(line["text"] for line in v.chronicle))


class YourFrontGarden(unittest.TestCase):
    ALL_YEAR = ["rose", "dahlia", "nerine", "hellebore", "crocus", "tulip"]

    def setUp(self):
        self.v = Village(77, date(2027, 3, 1), warm_up=0)

    def test_nobody_home(self):
        v = self.v
        self.assertEqual((garden.page(v), garden.on_the_map(v), garden.tally(v)), (dict(here=False, away=False), None, (0, False)))
        with self.assertRaises((ValueError, KeyError)):
            garden.plant(v, 0, "rose")

    def test_it_can_be_done(self):
        """There is more than one way of having something out all year, and there aren't many."""
        ways = [six for six in itertools.combinations(garden.PLANTS, garden.BEDS) if len({m for key in six for m in garden.PLANTS[key][1]}) == 12]
        self.assertGreaterEqual(len(ways), 3)
        self.assertLess(len(ways), 924 / 8)
        self.assertIn(set(self.ALL_YEAR), [set(way) for way in ways])

    def test_a_year_of_it(self):
        v = self.v
        me = resident.move_in(v, MovingIn.FORM)
        before, page = v.dumps(), garden.page(v)
        self.assertEqual((v.dumps(), page["place"], page["beds"], garden.on_the_map(v)), (before, me.home, [None] * 6, None))
        for wrong in ((6, "rose"), (-1, "rose"), (True, "rose"), ("0", "rose"), (0, "triffid"), (0, ["rose"]), (0, None)):
            with self.assertRaises(ValueError):
                garden.plant(v, *wrong)
        for n, key in enumerate(self.ALL_YEAR):
            garden.plant(v, n, key)
        with self.assertRaises(ValueError):
            garden.plant(v, 0, "rose")
        self.assertEqual({bed["stage"] for bed in garden.page(v)["beds"]}, {"new"})
        self.assertTrue(all(garden.page(v)["months"]))
        p = next(p for p in v.living() if p is not me and v.is_adult(p) and not p.visiting)
        with self.assertRaises(ValueError):                                      # it's only leaves
            garden.cut(v, 5, p.id)
        v.run(45 * DAY)                                                          # the middle of April
        page = garden.page(Village.from_dict(json.loads(v.dumps())))
        self.assertEqual(([bed["stage"] for bed in page["beds"]], page["cut"]), (["green"] * 5 + ["out"], [5]))
        self.assertIn(["tulip", "out"], garden.on_the_map(v)["beds"])
        self.assertIn("tulips are out", " ".join(line["text"] for line in v.chronicle))
        for wrong in (me.id, "nobody", None, 3):
            with self.assertRaises(ValueError):
                garden.cut(v, 5, wrong)
        before = p.relations.get(me.id, 0)
        self.assertIn(p.name, garden.cut(v, 5, p.id))
        self.assertGreater(p.relations.get(me.id, 0), before)
        with self.assertRaises(ValueError):                                      # leave some for the garden
            garden.cut(v, 5, p.id)
        v.run(360 * DAY)
        if v.you and me.alive:
            self.assertEqual(garden.tally(v), (14, True))
            self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "garden")["star"])
            self.assertIn("dug up the tulips", garden.plant(v, 5, None))

    def test_pictures(self):
        script = (Path(__file__).parent.parent / "slumber" / "web" / "garden.js").read_text(encoding="utf-8")
        for key in garden.PLANTS:
            self.assertEqual(len(re.findall(rf"^  {key}: \{{ stems", script, re.M)), 1)
        self.assertEqual(set(garden.LIKED), set(words.TRAITS))


class TheGuessingGame(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 5, 5), warm_up=0)

    def play(self, v, who):
        """Always ask whatever divides them up best."""
        guessing.start(v, who)
        game = guessing.current(v)
        guessing.choose(v, game["cards"][0]["id"])
        while not game["done"]:
            up = [card for card in game["cards"] if card["up"]]
            self.assertIn(game["secret"], [card["id"] for card in up])
            self.assertIn(game["mine"], [card["id"] for card in game["cards"] if card["theirs"]])
            key = max(guessing.QUESTIONS, key=lambda one: guessing.useful(up, one))
            if len(up) == 1 or not guessing.useful(up, key):
                guessing.guess(v, up[0]["id"])
            else:
                guessing.ask(v, key)
        return game

    def test_it_is_a_fair_game(self):
        """Somebody who thinks about it wins more often than not, and not every time."""
        won = 0
        for seed in range(12):
            v = Village(seed, date(2027, 5, 5), warm_up=0)
            for _ in range(10):
                game = self.play(v, guessing.there(v)[_ % 3].id)
                self.assertLess(game["n"], 14)
                won += game["won"]
        self.assertGreater(won, 55)
        self.assertLess(won, 105)

    def test_a_game(self):
        v = self.v
        saved, page = v.dumps(), guessing.page(v)
        self.assertEqual((v.dumps(), page["game"], len(page["there"])), (saved, None, 3))
        for wrong in (None, 1, "p999", ["p1"]):
            with self.assertRaises(ValueError):
                guessing.start(v, wrong)
        for early in (lambda: guessing.ask(v, "dog"), lambda: guessing.choose(v, "p1"), lambda: guessing.guess(v, "p1"), lambda: guessing.stop(v)):
            with self.assertRaises(ValueError):
                early()
        guessing.start(v, page["there"][0]["id"])
        game = guessing.current(v)
        with self.assertRaises(ValueError):
            guessing.start(v, page["there"][1]["id"])
        with self.assertRaises(ValueError):
            guessing.ask(v, "dog")
        guessing.choose(v, game["cards"][3]["id"])
        for wrong in (lambda: guessing.choose(v, game["cards"][4]["id"]), lambda: guessing.ask(v, "moon"), lambda: guessing.ask(v, None), lambda: guessing.ask(v, ["dog"]), lambda: guessing.guess(v, 3), lambda: guessing.guess(v, "p999")):
            with self.assertRaises(ValueError):
                wrong()
        seen = guessing.page(v)["game"]
        self.assertEqual(seen["secret"], "")                                     # it isn't in what the browser is told
        self.assertNotIn("theirs", seen["cards"][0])
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(3 * DAY)                                                           # they will wait
        game = guessing.current(v)
        key = next(k for k in guessing.QUESTIONS if guessing.useful(game["cards"], k))
        guessing.ask(v, key)
        with self.assertRaises(ValueError):                                      # you know that already
            guessing.ask(v, key)
        guessing.guess(v, game["secret"])
        page = guessing.page(v)
        self.assertEqual((page["game"]["won"], page["won"], page["game"]["secret"]), (True, 1, game["secret"]))
        self.assertIn("guessing game", v.chronicle[-1]["text"])
        v.guessing["won"] = guessing.STAR
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "guessing")["star"])
        self.assertLessEqual(set(guessing.SHARP), set(words.TRAITS))
        self.assertEqual((set(guessing.COATS), set(guessing.HATS.values())), (set(words.COATS), set(words.HATS)))


class TheISpyBook(unittest.TestCase):
    def test_a_page_can_be_filled(self):
        """Look at everything that is about, for a few days, and most of it turns up."""
        filled, kinds = 0, set()
        for seed in range(6):
            v = Village(seed, date(2027, 5, 3), warm_up=0)
            v.run(20)
            for one in v.spying["page"]:
                kinds.add(one["kind"])
                if one["kind"] == "home":
                    self.assertIn(one["place"], v.map.places)
            for _ in range(6 * 48):
                v.run(30)
                things = [("person", p.id) for p in v.living()] + [("creature", w["id"]) for w in v.wild] + [("wheels", ""), ("cat", "")] + [("place", key) for key in sorted(v.map.places)]
                for what, which in things:
                    try:
                        spy.look(v, what, which)
                    except ValueError:
                        pass
            self.assertGreaterEqual(sum(bool(one["got"]) for one in v.spying["page"]), 4, v.spying["page"])
            filled += v.spying["full"]
        self.assertGreaterEqual(filled, 3)
        self.assertGreaterEqual(len(kinds), 6)

    def test_what_counts(self):
        v = Village(8, date(2027, 5, 5), warm_up=0)
        v.run((13 * 60 - v.minute) % DAY)
        saved, page = v.dumps(), spy.page(v)
        self.assertEqual((v.dumps(), spy.page(Village.from_dict(json.loads(saved)))), (saved, page))
        out = [p for p in v.living() if spy._out(v, p)]
        indoors = next(p for p in v.living() if not spy._out(v, p))
        p = out[0]
        v.spying["page"] = [dict(kind="wearing", coat=p.coat, hat=p.hat, got=""), dict(kind="riddle", place="pub", got="")]
        self.assertTrue(spy.is_open(v))
        for wrong in (("person", indoors.id), ("person", None), ("person", ["p1"]), ("place", "pond"), ("place", "shop"), ("place", 3), ("creature", "robin"), ("creature", -1), ("", ""), (None, None), ("moon", "")):
            with self.assertRaises(ValueError):
                spy.look(v, *wrong)
        self.assertIn(p.first, spy.look(v, "person", p.id))
        with self.assertRaises(ValueError):                                      # it doesn't count twice
            spy.look(v, "person", p.id)
        self.assertIn("whole page", spy.look(v, "place", "pub"))
        self.assertEqual((spy.is_open(v), v.spying["points"], v.spying["spied"], v.spying["full"]), (False, 15, 2, 1))
        self.assertIn("I-Spy", v.chronicle[-1]["text"])
        v.run(7 * DAY)
        self.assertEqual((spy.is_open(v), v.spying["points"], len(v.spying["page"])), (True, 15, 6))
        v.spying["full"] = spy.STAR
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "spy")["star"])

    def test_there_is_a_picture_of_everything(self):
        script = (Path(__file__).parent.parent / "slumber" / "web" / "spy.js").read_text(encoding="utf-8")
        for kind in (set(spy.POINTS) | set(spy.WILD)) - {"wearing"}:
            self.assertIn(f"\n  {kind}(c) {{", script)
        for kind in set(spy.POINTS) | set(spy.WILD):
            self.assertTrue(spy._words(dict(kind=kind, coat="red", hat="a flat cap", who="Ann", place="pond" if kind == "at" else "pub")))


class TheSnailRace(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 5, 5), warm_up=0)
        self.v.run((10 * 60 - self.v.minute) % DAY)

    def test_nobody_is_a_certainty(self):
        """Whichever it is, it has a chance if there is a leaf in front of it, and nobody always wins."""
        habits, wins = list(snails.HABITS), collections.Counter()
        for seed in range(150):
            v = SimpleNamespace(seed=seed)
            stable, lanes = snails._stable(v, 2027), snails._lanes(v, 2027, 1)
            for n in range(6):
                film, order = snails.race(v, 2027, 1, seed % 2, lanes[n])
                self.assertEqual(sorted(order), list(range(6)))
                self.assertLessEqual(len(film), snails.LONGEST / snails.STEP + 1)
                wins[stable[n]["habit"]] += order[0] == n
        for habit in habits:
            self.assertGreater(wins[habit], 150 * .12, habit)
            self.assertLess(wins[habit], 150 * .65, habit)

    def test_a_race(self):
        v = self.v
        saved, page = v.dumps(), snails.page(v)
        self.assertEqual((v.dumps(), snails.page(Village.from_dict(json.loads(saved)))), (saved, page))
        self.assertEqual((page["up"], page["open"], page["film"], len(page["snails"])), (True, True, None, 6))
        for wrong in ((None, 1), (6, 1), (-1, 1), (True, 1), ("0", 1), (0, 12), (0, "1"), (0, True), (0, 1.0)):
            with self.assertRaises(ValueError):
                snails.back(v, *wrong)
        self.assertEqual(v.dumps(), saved)
        got = snails.back(v, 2, 5)
        with self.assertRaises(ValueError):
            snails.back(v, 2, 5)
        page = snails.page(Village.from_dict(json.loads(v.dumps())))
        self.assertEqual((page["film"], page["order"], page["said"], page["open"]), (got["film"], got["order"], got["said"], False))
        v.run(DAY)
        self.assertTrue(snails.is_open(v))
        for _ in range(40):                                                      # somebody who can see the future
            if snails.tally(v)[1]:
                break
            book = v.snails
            snails.back(v, snails.race(v, book["year"], book["day"], book["wet"], None)[1][0], None)
            v.run(DAY)
        self.assertGreaterEqual(snails.tally(v)[0], snails.WINS)
        self.assertIn("snail racing", " ".join(line["text"] for line in v.chronicle))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "snails")["star"])

    def test_the_winter(self):
        v = Village(3, date(2027, 10, 1), warm_up=0)
        v.run((10 * 60 - v.minute) % DAY + 32 * DAY)
        self.assertEqual((snails.page(v)["up"], snails.page(v)["asleep"], snails.is_open(v)), (False, True, False))
        self.assertIn("this year’s champion", " ".join(line["text"] for line in v.chronicle))
        with self.assertRaises(ValueError):
            snails.back(v, 0, 0)
        v = Village(3, date(2027, 3, 14), warm_up=0)
        v.run((10 * 60 - v.minute) % DAY)
        self.assertFalse(snails.page(v)["up"])
        v.run(DAY)
        self.assertTrue(snails.is_open(v))
        self.assertIn("The snails have woken up", " ".join(line["text"] for line in v.chronicle))


class WillItRain(unittest.TestCase):
    def setUp(self):
        self.v = Village(8, date(2027, 4, 5), warm_up=0)
        self.v.run((19 * 60 - self.v.minute) % DAY)

    def test_the_signs_are_what_they_are(self):
        """Over a long time each is right as often as it should be, and the one that always says rain always does."""
        for seed in (1, 2, 3):
            v = types.SimpleNamespace(seed=seed)
            nature, dice = forecast._nature(v, 2027), random.Random(seed)
            self.assertEqual(sorted(nature.values(), key=str), sorted(forecast.SORTS, key=str))
            tries = [(wet, forecast._says(v, 2027, wet, dice)) for wet in [True, False] * 1500]
            for sign, sort in nature.items():
                if sort is None:
                    self.assertTrue(all(says[sign] for _, says in tries))
                else:
                    self.assertAlmostEqual(sum(says[sign] == wet for wet, says in tries) / 30, sort, delta=4)

    def test_a_week_of_it(self):
        v = self.v
        saved, page = v.dumps(), forecast.page(v)
        self.assertEqual((v.dumps(), forecast.page(Village.from_dict(json.loads(saved)))), (saved, page))
        self.assertNotIn("sort", json.dumps(page))
        self.assertEqual((page["open"], len(page["rows"]), {len(r["marks"]) for r in page["rows"]}), (True, 6, {forecast.KEPT}))
        for day in range(forecast.GOOD):
            will = forecast._is_wet(v.tomorrow)
            self.assertTrue(forecast.say(v, will))
            with self.assertRaises(ValueError):
                forecast.say(v, will)
            v.run(DAY)
            page = forecast.page(v)
            self.assertEqual((page["was"][-1], page["yours"][-1], page["run"]), (will, True, day + 1))
            self.assertTrue(page["last"])
        self.assertIn("days running", " ".join(line["text"] for line in v.chronicle))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "forecast")
        self.assertEqual((entry["text"], entry["star"]), ("Was right about the weather seven times", True))
        forecast.say(v, not forecast._is_wet(v.tomorrow))
        v.run(DAY)
        page = forecast.page(v)
        self.assertEqual((page["run"], page["best"], page["right"], page["wrong"]), (0, 7, 7, 1))
        v.run(3 * DAY)                                                           # and if you say nothing, nothing is held against you
        self.assertEqual((forecast.page(v)["right"], forecast.page(v)["wrong"], forecast.page(v)["yours"][-1]), (7, 1, None))

    def test_nonsense(self):
        for wrong in (None, 1, 0, "wet", [True]):
            with self.assertRaises(ValueError):
                forecast.say(self.v, wrong)
        self.v.run(20 * 60)                                                     # too early in the day
        with self.assertRaises(ValueError):
            forecast.say(self.v, True)

    def test_a_new_year(self):
        v = Village(8, date(2027, 12, 30), warm_up=0)
        v.run((19 * 60 - v.minute) % DAY)
        self.assertEqual(forecast.page(v)["old"], [])
        v.run(DAY)
        v.run(DAY)
        self.assertEqual((len(forecast.page(v)["old"]), v.signs["year"], len(v.signs["log"])), (6, 2028, forecast.KEPT))
        self.assertEqual(set(forecast.TRUSTS), set(forecast.SORTS))
        script = (Path(__file__).parent.parent / "slumber" / "web" / "forecast.js").read_text(encoding="utf-8")
        for sign in forecast.SIGNS:
            self.assertEqual(len(re.findall(rf"^  {sign}\(c, wet, s\)", script, re.M)), 1)


class NewYearsResolutions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(12, date(2027, 1, 1), warm_up=0)
        v.run(9 * 60 - v.minute % DAY)
        cls.start = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.start))

    def test_it_can_be_worked_out(self):
        """Just one of them goes against the grain, and just one goes with it, in every village."""
        for seed in range(25):
            v = Village(seed, date(2027, 1, 1), warm_up=0)
            v.run(9 * 60 - v.minute % DAY)
            cards = v.resolve["now"]["cards"]
            self.assertEqual((len(cards), len({c["who"] for c in cards}), len({c["key"] for c in cards})), (6, 6, 6))
            hard, easy = ([c["who"] for c in cards if set(v.people[c["who"]].traits) & set(resolutions.VOWS[c["key"]][n])] for n in (1, 2))
            self.assertEqual((hard, easy), tuple([who] for who in resolutions._truth(v.resolve["now"])))

    def test_january(self):
        v = self.v
        page = resolutions.page(v)
        self.assertEqual((v.dumps(), page["open"], page["up"], len(page["cards"])), (Village.from_dict(json.loads(self.start)).dumps(), True, True, 6))
        self.assertTrue(any(s["page"] == "resolutions" for _, s in today.everything(v)))
        first, last = resolutions._truth(v.resolve["now"])
        for wrong in ((first, first), ("nobody", last), (None, last), (first, 3), ([first], last)):
            with self.assertRaises(ValueError):
                resolutions.guess(v, *wrong)
        resolutions.guess(v, last, first)
        resolutions.guess(v, first, last)                                        # you can change your mind
        resolutions.promise(v, "pub")
        with self.assertRaises(ValueError):
            resolutions.promise(v, "stars")
        self.assertIn("darts", resolutions.waiting_for(v))
        v.run(4 * DAY)
        page = resolutions.page(v)
        self.assertEqual((page["open"], page["right"], [c["id"] for c in page["cards"] if c["broke"]]), (False, [True, None], [first]))
        with self.assertRaises(ValueError):
            resolutions.guess(v, first, last)
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(27 * DAY)
        self.assertEqual(v.resolve["past"], [dict(year=2027, guessed=True, right=2, vow=resolutions.MINE["pub"][0], kept=True)])
        self.assertEqual((resolutions.tally(v), resolutions.waiting_for(v)), ((3, True), []))
        self.assertEqual(sum(card["broke"] for card in v.resolve["now"]["cards"]), 5)
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "resolutions")
        self.assertEqual((entry["text"], entry["star"]), ("Got three things right about New Year’s resolutions", True))

    def test_yours(self):
        v = self.v
        with self.assertRaises(ValueError):
            resolutions.broke(v, "diaries")
        for wrong in (None, 1, "gin", ["pub"]):
            with self.assertRaises(ValueError):
                resolutions.promise(v, wrong)
        resolutions.promise(v, "diaries")
        for wrong in ("darts", None, ["diaries"]):
            with self.assertRaises(ValueError):
                resolutions.broke(v, wrong)
        v.run(DAY)
        self.assertTrue(resolutions.broke(v, "diaries"))
        self.assertIn("until the 2nd of January", v.chronicle[-1]["text"])
        self.assertEqual((resolutions.waiting_for(v), resolutions.page(v)["vow"]["broke"]), ([], "2 January"))
        script = (Path(__file__).parent.parent / "slumber" / "web" / "board.js").read_text(encoding="utf-8")
        for _, pages, _ in resolutions.MINE.values():
            for page in pages:
                self.assertIn(f'["{page}", ', script)

    def test_words(self):
        self.assertEqual({t for _, hard, _, _ in resolutions.VOWS.values() for t in hard}, set(words.TRAITS))
        self.assertEqual([resolutions._nth(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 31)], ["1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd", "23rd", "31st"])


class WhatMoodAreYouIn(unittest.TestCase):
    def test_everything_suits_somebody(self):
        """Every card for any day is under one of the moods, and there is nothing under any of them that isn't a card."""
        script = (Path(__file__).parent.parent / "slumber" / "web" / "board.js").read_text(encoding="utf-8")
        cards = script[script.index("const NOTICES"):script.index("const ANNUALS")]
        cards = re.findall(r'^    \["(\w+)", ', cards, re.M)
        lists = re.findall(r'^  \["[^"]+", "[^"]+", \[([^\]]+)\]\],$', script[script.index("const MOODS"):script.index("const ALSO_KNOWN_AS")], re.M)
        self.assertEqual(len(lists), 7)
        found = [re.findall(r'"(\w+)"', one) for one in lists]
        self.assertEqual({key for one in found for key in one}, set(cards))
        for one in found:
            self.assertEqual(len(one), len(set(one)))

    def test_not_until_you_live_here(self):
        village = Village(5, date(2027, 6, 2), warm_up=0)
        self.assertLessEqual({"cottage", "company", "favours"}, set(yearahead.shut(village)))
        resident.move_in(village, MovingIn.FORM)
        self.assertFalse({"cottage", "company", "favours"} & set(yearahead.shut(village)))


class TellingTheBees(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 3), warm_up=6)
        self.v.run((8 * 60 - self.v.minute) % DAY)

    def test_one_of_them_is_true(self):
        """And the truth can be found in the news, and the other two can't."""
        v, days = self.v, 0
        for day in range(20):
            if bees.is_open(v):
                days += 1
                news = v.bees["news"]
                self.assertEqual([one["true"] for one in news].count(True), 1)
                self.assertEqual(len({one["text"] for one in news}), 3)
                for one in news:
                    self.assertEqual(any(line["text"].startswith(one["text"]) for line in v.chronicle), one["true"], one)
                    self.assertTrue(one["true"] or one["blamed"] in one["text"] and any(line["text"].startswith(one["real"]) for line in v.chronicle))
                self.assertNotIn("true", json.dumps(bees.page(v)["news"]))      # not until you have said something
                bees.tell(v, 0)
            v.run(DAY)
        self.assertGreater(days, 14)

    def test_a_jar_of_honey(self):
        v = self.v
        saved = v.dumps()
        self.assertEqual(bees.page(v), bees.page(Village.from_dict(json.loads(saved))))
        self.assertEqual(v.dumps(), saved)
        told = []
        for day in range(30):
            if bees.is_open(v):
                told.append(v.bees["line"])
                n = [one["true"] for one in v.bees["news"]].index(True)
                self.assertTrue(bees.tell(v, n))
                self.assertTrue(bees.page(v)["sort"])
                with self.assertRaises(ValueError):
                    bees.tell(v, n)
            if v.bees["made"]:
                break
            v.run(DAY)
        page = bees.page(v)
        self.assertEqual((page["made"], page["spoons"], len(page["jars"]), v.bees["star"], page["filled"]), (1, [], 1, True, True))
        self.assertEqual(len(told), len(set(told)))                              # nobody tells them the same thing twice
        self.assertEqual(len(page["jars"][0]["spoons"]), bees.JAR)

    def test_a_lie(self):
        v = self.v
        n = [one["true"] for one in v.bees["news"]].index(False)
        self.assertIn(v.bees["news"][n]["blamed"], bees.tell(v, n))
        page = bees.page(v)
        self.assertEqual((page["wrong"], page["right"], page["spoons"], page["sort"], page["open"], v.bees["clean"]), (1, 0, [], "", False, False))

    def test_nonsense(self):
        v = self.v
        for wrong in (None, "0", True, -1, 3, 1.0, [0]):
            with self.assertRaises(ValueError):
                bees.tell(v, wrong)
        v.run(15 * 60)
        self.assertTrue(bees.page(v)["asleep"])
        with self.assertRaises(ValueError):
            bees.tell(v, 0)

    def test_labels(self):
        self.assertEqual(bees.label(["love"] * 5), "rose honey")
        self.assertEqual(bees.label(["sad", "daft", "daft", "sad", "daft"]), "clover honey, with a little heather in it")
        self.assertEqual(set(bees.SORTS.values()), set(bees.TASTES))
        script = (Path(__file__).parent.parent / "slumber" / "web" / "bees.js").read_text(encoding="utf-8")
        for sort in bees.TASTES:
            self.assertEqual(len(re.findall(rf"^  {sort}: ", script, re.M)), 1)


class SomebodyToTea(unittest.TestCase):
    def setUp(self):
        self.v = Village(77, date(2027, 5, 3), warm_up=1)
        self.v.run((11 * 60 - self.v.minute) % DAY)

    def asked(self):
        """You, with whoever comes first on the list in the chair opposite."""
        me = resident.move_in(self.v, MovingIn.FORM)
        guest = company.about(self.v)[0]
        company.invite(self.v, guest.id)
        return self.v, me, guest

    def test_nobody_home(self):
        v = self.v
        self.assertEqual((company.page(v), company.wanted(v)), (dict(here=False, away=False), False))
        for wrong in (lambda: company.invite(v, "p1"), lambda: company.do(v, "cake")):
            with self.assertRaises(ValueError):
                wrong()

    def test_eyes(self):
        """They look at one thing three times, and at nothing else as often, and never twice running, even going round again."""
        v, me, guest = self.asked()
        for day in range(150):
            game = dict(v.company, day=day)
            for want in company.THINGS:
                game["wants"] = [want]
                looks = company.glances(v, game)
                self.assertEqual([thing for thing in company.THINGS if looks.count(thing) >= 3], [want])
                self.assertEqual(len(looks), 7)
                self.assertTrue(all(a != b for a, b in zip(looks, looks[1:] + looks[:1])))

    def test_perfect_manners(self):
        v, me, guest = self.asked()
        before, saved = guest.relations.get(me.id, 0), v.dumps()
        page = company.page(v)
        self.assertEqual(v.dumps(), saved)                                       # looking changes nothing
        self.assertNotIn("wants", json.dumps(page))
        self.assertEqual(company.page(Village.from_dict(json.loads(saved))), page)
        self.assertEqual({guest.activity, me.activity}, {"having a cup of tea"})
        with self.assertRaises(ValueError):
            company.invite(v, company.about(v)[0].id)                            # there is only the one chair
        turns = 0
        while company.page(v)["on"]:
            looks = company.page(v)["game"]["looks"]
            self.assertTrue(company.do(v, max(looks, key=looks.count)))
            turns += 1
        done = company.page(v)
        self.assertTrue(company.SHORTEST <= turns <= company.LONGEST)
        self.assertEqual((done["over"], done["right"], done["wrong"], done["came"], done["well"], v.company["best"]), ("left", turns, 0, 1, 1, True))
        self.assertTrue(done["tale"]["text"])
        if done["tale"]["about"]:
            self.assertGreaterEqual(abs(guest.relations[done["tale"]["about"]]), 25)
        self.assertEqual(guest.relations[me.id], min(100, before + 14))
        with self.assertRaises(ValueError):
            company.invite(v, guest.id)
        v.run(DAY)
        self.assertEqual((company.page(v)["on"], company.page(v)["over"]), (False, ""))
        self.assertNotEqual(company.about(v)[0].id, guest.id)                    # it is somebody else's turn

    def test_showing_them_the_door(self):
        v, me, guest = self.asked()
        company.do(v, company.HOME)
        page = company.page(v)
        self.assertEqual((page["over"], page["tale"], page["well"], page["came"]), ("pushed", None, 0, 1))
        with self.assertRaises(ValueError):
            company.do(v, "cake")

    def test_they_cannot_get_away(self):
        v, me, guest = self.asked()
        while v.company["wants"][0] != company.HOME:
            company.do(v, v.company["wants"][0])
        for i in range(company.PATIENCE):
            self.assertTrue(company.page(v)["on"])
            company.do(v, "cake")
        self.assertEqual(company.page(v)["over"], "gave up")

    def test_not_at_midnight(self):
        v = self.v
        resident.move_in(v, MovingIn.FORM)
        for wrong in (None, 3, "nobody", ["p1"], v.you["id"], next(p.id for p in v.living() if not v.is_adult(p))):
            with self.assertRaises(ValueError):
                company.invite(v, wrong)
        guest = company.about(v)[0]
        v.run(14 * 60)
        self.assertTrue(company.page(v)["why"])
        with self.assertRaises(ValueError):
            company.invite(v, guest.id)
        self.assertIsNone(v.company)

    def test_everything_has_its_words(self):
        some = set(company.THINGS) - {company.HOME}
        self.assertEqual((set(company.POLITE), set(company.BLUNT), set(company.RIGHT), set(company.WRONG)), (set(company.THINGS), set(company.THINGS), some, some))
        script = (Path(__file__).parent.parent / "slumber" / "web" / "company.js").read_text(encoding="utf-8")
        where = re.search(r"LOOKED_AT = \{(.*?)\};", script).group(1)
        self.assertEqual(set(re.findall(r"(\w+): \[", where)), set(company.THINGS))
        self.v = Village(5, date(2027, 6, 2), warm_up=1)
        self.v.run((11 * 60 - self.v.minute) % DAY)
        v, me, guest = self.asked()
        for wrong in (None, 1, ["cake"], "scone"):
            with self.assertRaises(ValueError):
                company.do(v, wrong)


class YourCottage(unittest.TestCase):
    def setUp(self):
        self.v = Village(77, date(2027, 5, 3), warm_up=1)

    def test_nobody_home(self):
        v = self.v
        self.assertEqual((cottage.page(v), cottage.on_the_map(v)), (dict(here=False, away=False), None))
        with self.assertRaises(ValueError):
            cottage.change(v, "paper", "mint")

    def test_decorating(self):
        v = self.v
        me = resident.move_in(v, MovingIn.FORM)
        before = v.dumps()
        d = cottage.page(v)
        self.assertEqual((d["room"], d["place"], cottage.on_the_map(v)["gifts"], v.dumps()), (cottage.BEFORE, me.home, [], before))
        for what, names in cottage.CHOICES.items():
            self.assertIn(cottage.BEFORE[what], names)
            for key in names:
                self.assertTrue(cottage.change(v, what, key))
                self.assertEqual(cottage.page(v)["room"][what], key)
        self.assertEqual(cottage.change(v, "corner", "ladder"), "It is like that already.")
        told = [line for line in v.chronicle if line["kind"] == "resident"]
        self.assertEqual(len(told), 1)                                           # once a day is plenty
        self.assertEqual(told[0]["who"][0], me.id)
        self.assertEqual(cottage.page(Village.from_dict(json.loads(v.dumps()))), cottage.page(v))
        v.run(DAY)
        cottage.change(v, "rug", "moss")
        self.assertIn("rug", [line for line in v.chronicle if line["kind"] == "resident"][-1]["text"])
        for wrong in (("paper", "none"), ("roof", "tea"), (None, "tea"), ("paper", ["tea"]), (["paper"], "tea"), ("paper", 1)):
            with self.assertRaises(ValueError):
                cottage.change(v, *wrong)
        resident.move_out(v)
        self.assertIsNone(cottage.on_the_map(v))

    def test_everybody_has_a_view(self):
        self.assertEqual(set(cottage.THINKS), set(words.TRAITS))
        self.assertEqual(set(cottage.DONE), set(cottage.CHOICES))
        # The browser has to have heard of all of it
        script = (Path(__file__).parent.parent / "slumber" / "web" / "cottage.js").read_text(encoding="utf-8")
        for names in cottage.CHOICES.values():
            for key in names:
                self.assertRegex(script, rf"\b{key}\b")


class SettlingIn(unittest.TestCase):
    def setUp(self):
        self.v = Village(77, date(2027, 5, 3), warm_up=1)
        self.v.run(10 * 60 - self.v.minute % DAY + DAY)
        self.assertFalse(settling.is_open(self.v))
        settling.watch(self.v)                                                   # nobody to do it for yet
        self.me = resident.move_in(self.v, MovingIn.FORM)
        self.v.stories, self.v.events = [], []

    def test_ticking(self):
        v, me = self.v, self.me
        self.assertEqual((settling.ticked(v), len(settling.page(v)["rows"]), settling.is_open(v)), ([], 10, True))
        other = next(p for p in v.living() if v.is_adult(p) and p is not me)
        v.you["spoken"] = {p.id: 0 for p in v.living()[:2]}
        self.assertIn("(2 so far.)", settling.page(v)["rows"][0]["text"])
        v.you["spoken"] = {p.id: 0 for p in v.living()[:3]}
        me.place, me.dog = "pub", "Rex"
        before = v.dumps()
        self.assertEqual(settling.ticked(v), ["hello", "pub", "dog"])
        self.assertEqual((settling.page(v)["done"], settling.page(v)["sooner"], v.dumps()), (3, 6, before))
        settling.watch(v)
        me.place, me.dog = "green", ""
        self.assertEqual(settling.ticked(v), ["hello", "pub", "dog"])            # what's done is done
        v.bonds["|".join(sorted((me.id, other.id)))] = dict(kind="feud", since=0, cause="a hedge")
        self.assertNotIn("friend", settling.ticked(v))
        v.bonds["|".join(sorted((me.id, other.id)))] = dict(kind="friends", since=0, cause="")
        v.events = [dict(key="tea", name="a tea", place="green", start=0, end=DAY, going=[])]
        self.assertEqual(settling.ticked(v)[3:], ["event", "friend"])
        self.assertEqual(settling.ticked(Village.from_dict(json.loads(v.dumps())))[:3], ["hello", "pub", "dog"])

    def test_settled(self):
        v, me = self.v, self.me
        keys = list(settling.THINGS)
        v.you["ticks"] = keys[:7]
        settling.watch(v)
        self.assertNotIn("settled", v.you)
        v.you["ticks"] = keys[:8]
        settling.watch(v)
        told = [line for line in v.chronicle if "has settled in" in line["text"]]
        self.assertEqual((len(told), settling.is_open(v)), (1, False))
        self.assertIn(settling.page(v)["settled"]["present"], told[0]["text"])
        settling.watch(v)
        self.assertEqual(len([line for line in v.chronicle if "has settled in" in line["text"]]), 1)
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "you")
        self.assertEqual((entry["text"], entry["star"]), ("Settled in, and did eight of the ten things on the list", False))
        v.you["ticks"] = keys
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "you")["star"])
        resident.move_out(v)
        self.assertFalse(settling.is_open(v))
        settling.watch(v)

    def test_who_is_about(self):
        v = self.v
        near = settling.about(v)
        self.assertTrue(near)
        for one in near:
            p = v.people[one["id"]]
            self.assertTrue(p.activity != "asleep" and p is not self.me and p.age(v.today()) >= 5)
        v.you["spoken"][near[0]["id"]] = v.minute // DAY
        self.assertNotIn(near[0]["id"], [one["id"] for one in settling.about(v)])
        for p in v.living():
            p.activity = "asleep"
        self.assertEqual(settling.about(v), [])

    def test_everywhere_on_the_list_is_somewhere(self):
        for text, see, goes, after in settling.THINGS.values():
            self.assertEqual(bool(see), bool(goes))
            if goes.startswith("go "):
                self.assertIn(goes[3:], resident.OUTINGS)
            else:
                self.assertIn(goes, ("", "people", "favours", "letters", "company"))


class TheExchange(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 3), warm_up=1)
        self.v.run(3 * DAY + 10 * 60 - self.v.minute % DAY)

    def test_a_new_list_every_morning(self):
        v = self.v
        before, d = v.dumps(), exchange.page(v)
        self.assertEqual((v.dumps(), d["at"], len(d["calls"]), exchange.is_open(v)), (before, 0, 1, True))
        self.assertEqual((d["calls"][0]["wanted"], d["calls"][0]["heard"]), ("", []))
        self.assertNotIn("wants", json.dumps(d))
        calls = v.exchange["calls"]
        v.run(20 * 60)                                                           # six the next morning
        self.assertEqual(v.exchange["calls"], calls)
        v.run(2 * 60)
        self.assertNotEqual(v.exchange["calls"], calls)
        self.assertEqual(exchange.page(Village.from_dict(json.loads(v.dumps()))), exchange.page(v))

    def test_they_only_ever_mean_one_person(self):
        for seed in range(1, 9):
            v = Village(seed, date(2027, 3, 1), warm_up=1)
            for _ in range(3):
                v.run(DAY)
                book, board = v.exchange, [v.people[i] for i in v.exchange["board"]]
                self.assertEqual(len(board), len(set(book["board"])))
                self.assertLessEqual(len(board), exchange.HOLES)
                for call in book["calls"]:
                    self.assertNotEqual(call["who"], call["wants"])
                    self.assertTrue({call["who"], call["wants"]} <= set(book["board"]))
                    self.assertNotIn("{", " ".join([call["hello"], call["asks"], call["hint"], *call["lines"]]))
                self.assertEqual(len({c["wants"] for c in book["calls"]}), len(book["calls"]))
                for a in board:
                    ways = exchange._ways(v, a, board)
                    self.assertEqual(len({(kind, word) for kind, word, _ in ways}), len(ways))
                    for kind, word, b in ways:
                        same = [p for p in board if p is not a and (kind == "dog" and p.dog == word or kind == "hobby" and p.hobby == word or kind == "coat" and f"{p.coat}|{p.hat}" == word)]
                        self.assertIn(same, ([], [b]))

    def test_a_whole_morning(self):
        v = self.v
        calls = v.exchange["calls"]
        for n, call in enumerate(calls):
            got = exchange.connect(v, n, call["wants"])
            self.assertTrue(got["right"] and got["over"])
            if n + 1 < len(calls):
                self.assertEqual(exchange.page(v)["calls"][n]["wanted"], call["wants"])
        d = exchange.page(v)
        self.assertEqual((d["score"], d["best"], d["shifts"], d["put"], exchange.is_open(v)), (d["most"], d["most"], 1, len(calls), False))
        self.assertIn("minding the telephone exchange", v.chronicle[-1]["text"])
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "exchange")["star"])
        with self.assertRaises(ValueError):
            exchange.connect(v, len(calls), calls[0]["who"])
        v.run(DAY)
        self.assertEqual((exchange.page(v)["shifts"], exchange.page(v)["at"]), (1, 0))

    def test_wrong_numbers(self):
        v = self.v
        call = v.exchange["calls"][0]
        others = [i for i in v.exchange["board"] if i not in (call["who"], call["wants"])]
        a, b = v.people[call["who"]], v.people[others[0]]
        a.relations[b.id] = b.relations[a.id] = 10
        got = exchange.connect(v, 0, b.id)
        self.assertEqual((got["right"], got["over"], a.relations[b.id], b.relations[a.id]), (False, False, 16, 16))
        self.assertIn(call["hint"], got["said"])
        self.assertEqual(exchange.page(v)["calls"][0]["wanted"], "")
        c = v.people[others[1]]
        a.relations[c.id] = c.relations[a.id] = -50
        got = exchange.connect(v, 0, c.id)
        self.assertEqual((got["over"], a.relations[c.id], exchange.page(v)["at"], exchange.page(v)["score"]), (True, -54, 1, 0))
        call = v.exchange["calls"][1]
        exchange.connect(v, 1, next(i for i in v.exchange["board"] if i not in (call["who"], call["wants"])))
        exchange.connect(v, 1, call["wants"])
        self.assertEqual(exchange.page(v)["score"], 1)

    def test_nonsense(self):
        v = self.v
        who, before = v.exchange["calls"][0]["who"], v.dumps()
        for wrong in ((1, who), (-1, who), ("0", who), (False, who), (None, who), (0, who), (0, "p99999"), (0, None), (0, [who]), (0, 3)):
            with self.assertRaises(ValueError):
                exchange.connect(v, *wrong)
        self.assertEqual(v.dumps(), before)

    def test_the_thief_is_careful(self):
        v = self.v
        a, b = (v.people[i] for i in v.exchange["board"][:2])
        v.cases = [dict(id=1, item="the hall tea urn", culprit=a.id, status="open", where={})]
        self.assertIn(exchange._talk(v, a, b, "job", "vicar", "", [], random.Random(1)), exchange.LOOT)
        self.assertNotIn(exchange._talk(v, b, a, "job", "vicar", "", [], random.Random(1)), exchange.LOOT)

    def test_hardly_anybody_here(self):
        v = self.v
        for p in [p for p in v.living() if v.is_adult(p)][5:]:
            v._departs(p, "to sea")
        v.exchange = None
        exchange.watch(v)
        self.assertEqual((exchange.page(v)["calls"], exchange.is_open(v)), ([], False))


class TheNewsBooks(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 3), warm_up=1)                         # a Monday
        self.v.run(7 * DAY + 10 * 60 - self.v.minute % DAY)

    def test_a_new_pile_every_monday(self):
        v = self.v
        self.assertEqual(v.today().weekday(), 0)
        before, books = v.dumps(), marking.page(v)["books"]
        self.assertEqual((v.dumps(), len(books), marking.is_open(v)), (before, 3, True))
        self.assertEqual(len({b["who"] for b in books}), 3)
        v.run(5 * DAY)
        self.assertEqual(marking.page(v)["books"], books)
        v.run(DAY + 21 * 60)                                                     # Monday, but the bell hasn't gone
        self.assertEqual((v.today().weekday(), marking.page(v)["books"]), (0, books))
        v.run(3 * 60)
        self.assertNotEqual(marking.page(v)["books"], books)
        self.assertEqual(marking.page(Village.from_dict(json.loads(v.dumps()))), marking.page(v))

    def test_the_spelling(self):
        for word, wrong in marking.SPELT.items():
            self.assertNotEqual(word, wrong)
            self.assertNotIn(wrong, marking.SPELT)
        for seed in range(1, 12):
            v = Village(seed, date(2027, 3, 1), warm_up=1)
            v.run(9 * DAY)
            shown = marking.page(v)["books"]
            for book, page in zip(v.marking["books"], shown):
                self.assertTrue(marking.YOUNGEST <= book["age"] <= marking.OLDEST)
                self.assertTrue(1 <= len(book["wrong"]) <= 5, book["written"])
                self.assertEqual((page["wrong"], page["many"]), ([], len(book["wrong"])))
                self.assertNotIn("{", " ".join(book["written"]))
                self.assertNotIn("My  ", " ".join(book["written"]))
                self.assertEqual(book["home"][0]["who"], "me")
                for at, right in book["wrong"]:
                    written = re.sub("[^A-Za-z]", "", book["written"][at])
                    self.assertEqual(written.lower(), marking.SPELT[right.lower()])
                    self.assertEqual(written[0].isupper(), right[0].isupper())
                # nobody has their own name spelt wrong
                self.assertFalse({p.first.lower() for p in v.people.values()} & set(marking.SPELT))

    def test_they_know_about_the_thief(self):
        v = self.v
        child = next(p for p in marking._writers(v) if p.parents)
        v.cases = [dict(id=1, item="the hall tea urn", culprit=child.parents[0], status="open", where={})]
        home = [p for p in v.living() if p.home == child.home and p is not child]
        self.assertIn(marking._secrets(v, child, home, random.Random(1))[0], marking.HIDDEN)
        v.cases[0]["status"] = "solved"
        self.assertNotIn(marking._secrets(v, child, home, random.Random(1))[0], marking.HIDDEN)

    def test_what_happened_at_home(self):
        v = self.v
        child = next(p for p in marking._writers(v) if p.parents)
        parent = v.people[child.parents[0]]
        v.chronicle = []
        v.tell(f"{parent.name} dropped a glove in the river. {parent.first} would rather not talk about it.", "incident", 4, [parent])
        v.tell(f"{child.name} lost a sock.", "incident", 4, [child])
        found = marking._happened(v, child, [parent], random.Random(1))
        self.assertEqual(set(found), {f"My {'mum' if parent.she else 'dad'} dropped a glove in the river.", "I lost a sock."})

    def test_marking(self):
        v = self.v
        many = len(v.marking["books"][0]["written"])
        before = v.dumps()
        for wrong in ((3, [], "star"), (-1, [], "star"), ("0", [], "star"), (True, [], "star"), (0, [many], "star"), (0, [-1], "star"), (0, [1, 1], "star"), (0, ["1"], "star"), (0, [True], "star"), (0, None, "star"), (0, [], "hat"), (0, [], None), (0, [], ["star"])):
            with self.assertRaises(ValueError):
                marking.mark(v, *wrong)
        self.assertEqual(v.dumps(), before)
        for n, book in enumerate(v.marking["books"]):
            self.assertTrue(marking.is_open(v))
            got = marking.mark(v, n, [at for at, _ in book["wrong"]], list(marking.STICKERS)[n])
            self.assertIn("You found every one of them.", got["said"])
            self.assertEqual(marking.page(v)["books"][n]["wrong"], book["wrong"])
            with self.assertRaises(ValueError):
                marking.mark(v, n, [], "star")
        d = marking.page(v)
        self.assertEqual((d["marked"], d["perfect"], d["star"], marking.is_open(v)), (3, 3, True, False))
        self.assertIn("news books", v.chronicle[-1]["text"])
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "marking")
        self.assertEqual((entry["text"], entry["star"]), ("Marked three news books", True))

    def test_marking_badly(self):
        v = self.v
        book = v.marking["books"][0]
        right = next(n for n in range(len(book["written"])) if n not in {at for at, _ in book["wrong"]})
        said = marking.mark(v, 0, [right], "true")["said"]
        self.assertIn("You found none of the", said)
        self.assertIn("One of your rings is round a word that was perfectly all right.", said)
        self.assertEqual((marking.page(v)["marked"], marking.page(v)["perfect"]), (1, 0))

    def test_no_children(self):
        v = self.v
        for p in marking._writers(v):
            v._departs(p, "to sea")
        v.marking = None
        marking.watch(v)
        self.assertEqual((marking.page(v)["books"], marking.is_open(v)), ([], False))


class ShoveHapenny(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 12), warm_up=1)
        self.v.run(DAY + 19 * 60 + 35 - self.v.minute % DAY)
        self.assertTrue(dominoes.here(self.v))

    def middle(self, bed):
        """How hard to shove it, for the middle of a bed."""
        return round((hapenny.FIRST + (bed + .5) * hapenny.BED) * hapenny.HARDEST / hapenny.FURTHEST)

    def test_which_bed(self):
        self.assertEqual([hapenny.bed_of(y) for y in (99, 111, 112, 119, 126, 127, 138, 150, 353, 354, 366, 400)], [None, None, 0, 0, 0, None, None, 1, 6, 6, None, None])

    def test_sliding(self):
        for far in (100, 200.5, 340):
            coins, film, touched = hapenny.slide([], 80, far)
            self.assertAlmostEqual(coins[0][1], far, delta=3)
            self.assertEqual((coins[0][0], touched, film[-1][0]), (80, False, [80, round(coins[0][1])]))
        self.assertEqual(hapenny.slide([], 80, 560)[0], [None])                  # on the floor
        coins, _, touched = hapenny.slide([[80, 200]], 80, 300)                  # one on to another
        self.assertTrue(touched)
        self.assertGreater(coins[0][1], 220)
        self.assertLess(coins[1][1], coins[0][1])
        coins, _, _ = hapenny.slide([[88, 200]], 80, 420)                        # and off to one side
        self.assertGreater(coins[0][0], 90)
        self.assertLess(coins[1][0], 80)
        dice = random.Random(3)
        for _ in range(60):
            coins = []
            for _ in range(5):
                coins, _, _ = hapenny.slide(coins, dice.randint(12, 288), dice.randint(112, 470))
            here = [c for c in coins if c]
            self.assertTrue(all(12 <= x <= 288 and y <= hapenny.END + 12 for x, y in here))
            self.assertTrue(all(math.dist(a, b) > 23 for a, b in itertools.combinations(here, 2)))

    def test_chalking_up(self):
        first = [50, hapenny.FIRST + 19]
        chalks = [[0] * 7, [0] * 7]
        self.assertEqual(hapenny._chalk(chalks, 0, [first, [90, 119], [130, 119], None, [170, 138]]), (2, 1))
        self.assertEqual((chalks[0][0], chalks[1][0]), (2, 1))
        chalks = [[2] * 7, [1] + [2] * 6]
        self.assertEqual(hapenny._chalk(chalks, 0, [first]), (0, 0))             # nobody is given the one that wins
        self.assertEqual(chalks[1][0], 1)

    def test_what_you_cannot_do(self):
        v = self.v
        before = v.dumps()
        self.assertEqual((hapenny.page(v)["game"], v.dumps()), (None, before))
        for wrong in (lambda: hapenny.shove(v, 0, 100, 300), lambda: hapenny.stop(v), lambda: hapenny.start(v, "p999"), lambda: hapenny.start(v, ["p1"])):
            with self.assertRaises(ValueError):
                wrong()
        hapenny.start(v)
        before = v.dumps()
        for n, x, hard in ((1, 100, 300), (0, 11, 300), (0, 289, 300), (0, 100, 1001), (0, 100, -1), (0, "100", 300), (0, 100, 3.5), (False, 100, 300), (0, True, 300), (0, None, None)):
            with self.assertRaises(ValueError):
                hapenny.shove(v, n, x, hard)
        with self.assertRaises(ValueError):
            hapenny.start(v)
        self.assertEqual(v.dumps(), before)

    def test_a_go(self):
        v = self.v
        hapenny.start(v)
        got = hapenny.shove(v, 0, 100, 60)                                       # not as far as the line
        self.assertEqual((got["back"], hapenny.page(v)["game"]["coins"]), (True, []))
        self.assertIsNone(hapenny.shove(v, 1, 100, 1000)["film"][-1][0])         # and much too far
        for n in range(3):
            self.assertNotIn("yours", hapenny.shove(v, 2 + n, 40 + 50 * n, self.middle(n)))
        again = Village.from_dict(json.loads(v.dumps()))
        got = hapenny.shove(v, 5, 250, self.middle(3))
        self.assertEqual(hapenny.shove(again, 5, 250, self.middle(3)), got)      # and it would have been the same tomorrow
        game = hapenny.page(v)["game"]
        self.assertEqual((got["yours"], got["chalks"][0], game["coins"], len(game["last"])), ("You get four. " + got["yours"].split(". ", 1)[1], [1, 1, 1, 1, 0, 0, 0], [], 5))
        self.assertEqual(got["chalks"][1], [0] * 7)
        self.assertEqual(len(game["theirs"]), 5)
        self.assertEqual(game["theirs"][-1][-1], [[round(c[0]), round(c[1])] if c else None for c in game["their_coins"]])
        self.assertEqual(sum(sum(side) for side in game["chalks"]) - 4, sum(1 for c in game["their_coins"] if c and hapenny.bed_of(c[1]) is not None))

    def play(self, v, aim):
        n = 0
        while not hapenny.page(v)["game"]["done"]:
            game = hapenny.page(v)["game"]
            hapenny.shove(v, n, 30 + 55 * len(game["coins"]), aim(game))
            n += 1
        return hapenny.page(v)

    def test_winning_and_losing(self):
        v = self.v
        hapenny.start(v)
        d = self.play(v, lambda game: self.middle(next((bed for bed in range(7) if game["chalks"][0][bed] + sum(hapenny.bed_of(c[1]) == bed for c in game["coins"] if c) < 2), 0)))
        self.assertEqual((d["won"], d["lost"], d["best"], d["game"]["won"], d["game"]["chalks"][0]), (1, 0, 3, "you", [2] * 7))
        self.assertIn("shove ha’penny", v.chronicle[-1]["text"])
        self.assertTrue(d["there"])
        self.assertEqual(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "hapenny")["text"], "Won one game of shove ha’penny")
        hapenny.start(v)
        d = self.play(v, lambda game: 1000)
        self.assertEqual((d["won"], d["lost"], d["game"]["won"]), (1, 1, "them"))
        hapenny.start(v)
        hapenny.stop(v)
        self.assertIsNone(hapenny.page(v)["game"])


class TheTin(unittest.TestCase):
    ALL = ["photo", "guess", "names", "paper"]

    def setUp(self):
        self.v = Village(4, date(2027, 5, 12), warm_up=1)
        self.v.run(600 - self.v.minute % DAY)

    def wait(self, v):
        """The years go by without anybody having to live through them."""
        v.minute = tin.due(v)

    def test_what_will_not_go_in(self):
        v = self.v
        before, d = v.dumps(), tin.page(v)
        self.assertEqual((v.dumps(), d["down"], d["opened"], tin.on_the_map(v), tin.due(v)), (before, None, [], None, None))
        for things, years, guess, note in ((["photo"], 1, "", ""), (self.ALL + ["bun"], 1, "more", ""), (["bun"] * 4, 1, "", ""), ("bun", 1, "", ""), ([["bun"]] * 4, 1, "", ""), (None, 1, "", ""),
                                           (["bun", "lid", "key", "dog"], 1, "", ""), (self.ALL, 2, "more", ""), (self.ALL, True, "more", ""), (self.ALL, "5", "more", ""), (self.ALL, 1, "", ""),
                                           (self.ALL, 1, ["more"], ""), (self.ALL, 1, "moon", ""), (self.ALL, 1, "more", "x" * 201), (self.ALL, 1, "more", "a\x07b"), (self.ALL, 1, "more", None)):
            with self.assertRaises(ValueError):
                tin.bury(v, things, years, guess, note)
        with self.assertRaises(ValueError):
            tin.dig(v)
        self.assertEqual(v.dumps(), before)
        v.minute += 13 * 60
        with self.assertRaises(ValueError):                                      # in the dark
            tin.bury(v, self.ALL, 1, "more")

    def test_five_years(self):
        v = self.v
        tin.bury(v, self.ALL, 5, "more", " Hello. ")
        self.assertIn("2032", v.chronicle[-1]["text"])
        self.assertEqual(nap.choices(v)["tin"], tin.due(v))
        self.assertIn("tin", {one["key"] for one in nap.page(v)["choices"]})
        for wrong in (lambda: tin.dig(v), lambda: tin.bury(v, self.ALL, 5, "more")):
            with self.assertRaises(ValueError):
                wrong()
        v = Village.from_dict(json.loads(v.dumps()))
        taken = v.tin["now"]["photo"]
        self.assertEqual(len(taken), 8)
        people = [v.people[one["id"]] for one in taken]
        grown = [p for p in people if p.age(v.today()) >= 18]
        v._departs(grown[0], "to Norfolk, which is flatter")
        v._farewell(grown[1], 80)
        self.assertFalse(tin.is_ready(v))
        self.wait(v)
        self.assertEqual((v.today(), tin.is_ready(v), tin.due(v)), (date(2032, 5, 12), True, None))
        self.assertNotIn("tin", nap.choices(v))
        tin.watch(v)
        tin.watch(v)
        self.assertEqual(sum(line["text"] in tin.DUE for line in v.chronicle), 1)
        self.assertIn("tin", {one["page"] for _, one in today.everything(v)})
        tin.dig(v)
        opened = tin.page(v)["opened"][0]
        self.assertEqual((opened["buried"], opened["opened"], opened["note"]), ("12 May 2027", "12 May 2032", "Hello."))
        photo, guess, names, paper = opened["found"]
        became = {one["id"]: one for one in photo["photo"]}
        self.assertEqual(became[grown[0].id]["text"], "In 2027, went to Norfolk, which is flatter.")
        self.assertIn("Died in 2027", became[grown[1].id]["text"])
        self.assertEqual(photo["text"], "Six people out of eight came to look at it.")
        self.assertFalse(guess["right"])                                         # there are two fewer
        self.assertIn("2 of them have gone, and there is nobody here now who isn’t on it", names["text"])
        self.assertTrue(paper["text"])
        self.assertIsNone(v.tin["now"])
        self.assertEqual(tin.page(v)["dug"], 1)
        kept = v.dumps()
        self.assertEqual(tin.page(Village.from_dict(json.loads(kept))), tin.page(v))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "tin")
        self.assertEqual((entry["text"], entry["star"]), ("Dug up one tin", False))

    def test_every_guess_can_be_right(self):
        v = self.v
        people = [p for p in v.living() if p.age(v.today()) >= 18 and not p.partner]
        a, b, c, d = people[:4]
        v.bonds = {"|".join(sorted((a.id, b.id))): dict(kind="courting", since=0), "|".join(sorted((c.id, d.id))): dict(kind="feud", since=0, cause="a hedge")}
        found = tin._guesses(v)
        self.assertEqual(set(found), {"more", "fewer", "oldest", "married", "speaking", "stays"})
        before = len(tin._locals(v))
        ask = {kind: dict(kind=kind, about=about) for kind, (_, about) in found.items()}
        self.assertEqual({kind for kind in ask if tin._was_right(v, ask[kind], before)}, {"oldest", "speaking", "stays"})
        self.assertTrue(tin._was_right(v, ask["more"], before - 1))
        self.assertTrue(tin._was_right(v, ask["fewer"], before + 1))
        a.partner, b.partner = b.id, a.id
        self.assertTrue(tin._was_right(v, ask["married"], before))
        v.bonds = {}
        self.assertFalse(tin._was_right(v, ask["speaking"], before))
        v._departs(v.people[ask["stays"]["about"][0]], "to sea")
        self.assertFalse(tin._was_right(v, ask["stays"], before))

    def test_the_others_and_the_trees(self):
        v, rows = self.v, self.v.map.rows()
        for n, years in enumerate((1, 5, 10)):
            tin.bury(v, ["conker", "bun", "clock", "lid"], years)
            x, y = tin.on_the_map(v)["stick"]
            self.assertEqual(rows[y][x], "g")
            self.wait(v)
            tin.dig(v)
            for one in tin.page(v)["opened"][0]["found"]:
                self.assertNotIn("{", one["text"])
            here = tin.on_the_map(v)
            self.assertEqual((here["stick"], len(here["trees"])), (None, n + 1))
            self.assertEqual([x, y], here["trees"][-1][:2])
        self.assertEqual([round(age) for _, _, age in here["trees"]], [16, 15, 10])
        self.assertEqual(len({(x, y) for x, y, _ in here["trees"]}), 3)
        self.assertFalse(set(tin.taken(v)) & set(mole._spots(v)))
        self.assertTrue(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "tin")["star"])

    def test_leap_days(self):
        self.assertEqual(tin._later(date(2028, 2, 29), 1), date(2029, 3, 1))
        self.assertEqual(tin._later(date(2028, 2, 28), 5), date(2033, 2, 28))


class FamilyTrees(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 2, 10), warm_up=1)

    def grown_up_and_gone(self, age=28):
        """Somebody's child, who went away some years ago and is now this old."""
        v = self.v
        child = next(p for p in v.living() if p.parents and all(v.people[i].alive for i in p.parents))
        child.born = date(v.today().year - age, 1, 1).isoformat()
        for i in child.parents:
            v.people[i].born = date(v.today().year - age - 25, 1, 1).isoformat()
        v._departs(child, "to join a band")
        return child

    def test_everybody_with_a_family_is_in_one(self):
        v = self.v
        before = v.dumps()
        trees = families.page(v)
        self.assertEqual(v.dumps(), before)
        self.assertTrue(trees)
        shown = [q["id"] for t in trees for q in families._everyone(t["tree"])]
        for p in v.living():
            self.assertEqual(p.id in shown, families.has_one(p, v), p.name)
            self.assertTrue(set(p.parents) <= set(shown))
        self.assertEqual(len(shown), len(set(shown)))                            # nobody has married into a second one yet
        for t in trees:
            self.assertGreaterEqual(t["depth"], 2)
            self.assertGreaterEqual(t["people"], 2)

    def test_three_generations(self):
        v, child = self.v, self.grown_up_and_gone()
        empty = v.map and next(iter(v.homes()))
        for p in [p for p in v.living() if p.home == empty and p.id not in child.parents]:
            v._departs(p, "to Norfolk, which is flatter")
        seen = set()
        for go in range(60):
            w = Village.from_dict(json.loads(v.dumps()))
            w.rng.seed(go)
            w._homecoming(w.people[child.id], empty, w.today())
            back, text = w.people[child.id], w.chronicle[-1]["text"]
            self.assertTrue(back.alive)
            if not back.partner:
                seen.add("alone")
                continue
            other = w.people[back.partner]
            self.assertEqual((other.partner, other.home, other.alive, other.last), (back.id, empty, True, back.last))
            self.assertIn(other.first + " has come too", text)
            self.assertGreaterEqual(other.age(w.today()), 21)
            small = [p for p in w.living() if back.id in p.parents]
            mine = next(t for t in families.page(w) if back.id in [q["id"] for q in families._everyone(t["tree"])])
            if not small:
                seen.add("two")
                self.assertEqual(mine["depth"], 2)
                self.assertIn(other.id, [q["id"] for q in families._everyone(mine["tree"])])
                continue
            seen.add("three")
            self.assertIn("grandparents", text)
            self.assertEqual(mine["depth"], 3)
            self.assertLessEqual(small[0].age(w.today()), 4)
            self.assertGreaterEqual(min(back.age(w.today()), other.age(w.today())) - small[0].age(w.today()), 21)
            self.assertEqual(len({p.id for p in w.people.values()}), len(w.people))
            w.run(2 * DAY)                                                       # and life goes on
        self.assertEqual(seen, {"alone", "two", "three"})

    def test_what_became_of_them(self):
        v, child = self.v, self.grown_up_and_gone()
        line = next(q for t in families.page(v) for q in families._everyone(t["tree"]) if q["id"] == child.id)
        self.assertEqual((line["here"], line["text"]), (False, "2027: went to join a band"))
        parent = v.people[child.parents[0]]
        v._farewell(parent, parent.age(v.today()))
        line = next(q for t in families.page(v) for q in families._everyone(t["tree"]) if q["id"] == parent.id)
        self.assertEqual((line["here"], line["text"]), (False, f"{parent.born[:4]} to 2027"))
        for p in v.living():
            v._departs(p, "to Norfolk, which is flatter")
        self.assertEqual(families.page(v), [])                                   # and there is nobody left to look

    def test_who_takes_an_empty_cottage(self):
        v = self.v
        for p in v.living():
            p.born = "1990-01-01"                                                # no children, and nobody old
        sorts = collections.Counter(v._sort_wanted(v.today()) for _ in range(400))
        self.assertGreater(sorts["family"], 130)
        self.assertGreater(sorts["elders"] + sorts["elder"], 60)
        for p in v.living():
            p.born = "1950-01-01"
        self.assertFalse({"elders", "elder"} & {v._sort_wanted(v.today()) for _ in range(200)})


class TheMole(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 2, 10), warm_up=1)
        self.v.weather.update(am="clear", pm="clear", snow=0, frozen=False, temp=8)

    def where(self, v):
        return mole._path(v, v.minute // DAY)

    def test_when_he_is_about(self):
        about = []
        for n in range(365):
            v = types.SimpleNamespace(today=lambda n=n: date(2027, 1, 1) + timedelta(days=n))
            if mole.season(v):
                about.append(v.today())
        self.assertEqual((about[0], about[-1]), (date(2027, 1, 20), date(2027, 4, 30)))
        self.assertTrue(mole.is_open(self.v))
        for hard in (dict(frozen=True), dict(snow=2, frozen=False)):
            self.v.weather.update(hard)
            self.assertFalse(mole.is_open(self.v))
            with self.assertRaises(ValueError):
                mole.listen(self.v, 0, 0)

    def test_the_way_he_goes(self):
        for day in range(200):
            path = mole._path(self.v, day)
            self.assertEqual((len(path), len(set(path))), (4, 4))
            self.assertTrue(all(mole._far(a, b) == 1 for a, b in zip(path, path[1:])))
            self.assertTrue(all(0 <= x < 7 and 0 <= y < 7 for x, y in path))

    def test_listening(self):
        v, path = self.v, self.where(self.v)
        before, d = v.dumps(), mole.page(v)
        self.assertEqual((v.dumps(), d["open"], d["over"], d["hills"], d["at"]), (before, True, False, [], None))
        for wrong in ((7, 0), (-1, 0), (True, 0), ("1", 0), (None, None), (1.0, 2)):
            with self.assertRaises(ValueError):
                mole.listen(v, *wrong)
        with self.assertRaises(ValueError):
            mole.ask(v)
        away = next((x, y) for x in range(7) for y in range(7) if (x, y) not in path)
        for n in range(8):
            mole.listen(v, *away)
            d = mole.page(Village.from_dict(json.loads(v.dumps())))
            self.assertEqual(d, mole.page(v))
            self.assertEqual(d["sticks"][-1], [*away, mole._far(path[n // 2], away)])
            self.assertEqual(d["hills"], [list(p) for p in path[:(n + 1) // 2]])     # you only ever see where he was
            if n == 2:
                mole.ask(v)
            if 2 <= n < 7:
                self.assertIn(path[(n + 1) // 2], mole.page(v)["might"])
        self.assertEqual((d["over"], d["found"], d["at"]), (True, False, list(path[3])))
        with self.assertRaises(ValueError):
            mole.listen(v, 0, 0)
        v.run(DAY)
        self.assertEqual(mole.page(v)["sticks"], [])                             # there is another one in the morning

    def test_finding_him(self):
        v = self.v
        self.assertEqual(len(mole.on_the_map(v)), 6)
        self.assertIn("Far Field", mole.listen(v, *self.where(v)[0])["said"])
        d = mole.page(v)
        self.assertEqual((d["found"], d["over"], d["caught"], d["best"], d["star"], d["met"]), (True, True, 1, 1, True, [d["name"]]))
        self.assertIn("mole", v.chronicle[-1]["text"])
        self.assertEqual(mole.on_the_map(v), [])                                 # they have been raked flat
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "mole")
        self.assertEqual((entry["text"], entry["star"]), ("Found one mole", True))
        v.run(DAY)
        v.weather.update(snow=0, frozen=False)
        self.assertEqual(len(mole.on_the_map(v)), 1)
        elsewhere = next((x, y) for x in range(7) for y in range(7) if (x, y) not in self.where(v))
        mole.listen(v, *elsewhere)
        mole.ask(v)
        mole.listen(v, *self.where(v)[0])
        self.assertEqual((mole.page(v)["caught"], mole.page(v)["best"]), (2, 1))

    def test_no_star_with_help(self):
        v, path = self.v, self.where(self.v)
        mole.listen(v, *next((x, y) for x in range(7) for y in range(7) if (x, y) not in path))
        mole.ask(v)
        mole.listen(v, *path[0])
        self.assertEqual((mole.page(v)["caught"], mole.page(v)["star"]), (1, False))

    def test_the_molehills_are_on_the_green(self):
        for seed in range(1, 30):
            v = Village(seed, date(2027, 2, 10), warm_up=0)
            v.weather.update(snow=0)
            spots, rows = mole.on_the_map(v), v.map.rows()
            self.assertEqual(len(spots), 6)
            self.assertTrue(all(rows[y][x] == "g" for x, y in spots))
            for x, y in spots:                                                   # and none of them is in the pond, or nearly
                self.assertNotIn("~", rows[y - 1][x - 1:x + 2] + rows[y][x - 1:x + 2] + rows[y + 1][x - 1:x + 2])


class Dreams(unittest.TestCase):
    def test_every_sort_comes_round_once(self):
        v = Village(4, date(2027, 5, 12), warm_up=1)
        for n in range(len(dreams.SCENES) + 4):
            before, dream = v.dumps(), dreams.begin(v)
            self.assertEqual((v.dumps(), dream), (before, dreams.begin(v)))      # having one changes nothing, until you wake up
            self.assertNotIn("{", dream["text"])
            for face in dream["who"]:
                self.assertIn(v.people[face["id"]].name, dream["text"])
            dreams.remember(v, dream)
            self.assertEqual(len(v.dreams["seen"]), min(n + 1, len(dreams.SCENES)))
            v.minute += 7
        book = dreams.page(Village.from_dict(json.loads(v.dumps())))
        self.assertEqual((book["had"], book["seen"], len(book["past"])), (20, 16, dreams.MOST_KEPT))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "dreams")
        self.assertEqual((entry["text"], entry["star"]), ("Had 20 dreams", True))

    def test_every_sort_is_drawn(self):
        drawn = (Path(__file__).parent.parent / "slumber" / "web" / "dreams.js").read_text(encoding="utf-8")
        for key in [*dreams.SCENES, *(key for sorts in dreams.NIGHTS.values() for key, _ in sorts)]:
            self.assertIn(f"    {key}() {{", drawn)
        self.assertEqual(set(dreams.TOLD), set(words.TRAITS))

    def test_telling_somebody(self):
        v = Village(4, date(2027, 5, 12), warm_up=1)
        with self.assertRaises(ValueError):
            dreams.tell(v, 1)
        while not v.dreams or not v.dreams["past"][0]["who"]:
            dreams.remember(v, dreams.begin(v))
        one = v.dreams["past"][0]
        for wrong in (None, "1", True, 99, 1.0, [1]):
            with self.assertRaises(ValueError):
                dreams.tell(v, wrong)
        self.assertTrue(dreams.page(v)["past"][0]["tell"])
        self.assertIn(one["who"][0]["first"], dreams.tell(v, one["n"])["said"])
        self.assertFalse(dreams.page(v)["past"][0]["tell"])
        with self.assertRaises(ValueError):
            dreams.tell(v, one["n"])                                             # they were there the first time

    def test_what_everybody_else_dreamt(self):
        v = Village(4, date(2027, 5, 12), warm_up=3)
        for do in (lambda: dreams.whose(v, ["p1", "p2", "p3"]), lambda: dreams.pass_on(v, 0)):
            with self.assertRaises(ValueError):
                do()
        for n in range(4):
            dreams.ask(v)
            with self.assertRaises(ValueError):
                dreams.ask(v)
            night = v.dreams["night"]
            shown = dreams.page(v)["night"]
            for dream, one in zip(shown["dreams"], night["dreams"]):
                about = v.people[one["who"][0]["id"]]
                self.assertFalse({"by", "about", "told", "tell"} & set(dream))
                self.assertNotIn(about.first, json.dumps([dream["text"], dream["who"]]))
                self.assertEqual(next(p["on"] for p in night["people"] if p["id"] == one["by"]), about.id)
            self.assertEqual(len({(d["key"], d["who"][0]["id"]) for d in night["dreams"]}), 3)
            self.assertEqual(len({p["on"] for p in night["people"]}), 4)
            right, other = [d["by"] for d in night["dreams"]], next(p["id"] for p in night["people"] if p["id"] not in {d["by"] for d in night["dreams"]})
            for wrong in (None, right[:2], [right[0]] * 3, [*right[:2], "p9999"], [*right[:2], [right[2]]], "p1"):
                with self.assertRaises(ValueError):
                    dreams.whose(v, wrong)
            v = Village.from_dict(json.loads(v.dumps()))
            dreams.whose(v, right if n else [other, *right[1:]])
            with self.assertRaises(ValueError):
                dreams.whose(v, right)
            page = dreams.page(v)
            self.assertEqual((page["nights"], page["right"], page["had"]), (n + 1, n, 0))
            can = next(i for i, d in enumerate(page["night"]["dreams"]) if d["tell"])
            by, about = v.people[page["night"]["dreams"][can]["by"]], v.people[page["night"]["dreams"][can]["about"]["id"]]
            before = about.relations.get(by.id, 0)
            self.assertIn(about.first, dreams.pass_on(v, can)["said"])
            self.assertNotEqual(about.relations[by.id], before)
            for wrong in (can, 3, -1, True, None, "0"):
                with self.assertRaises(ValueError):
                    dreams.pass_on(v, wrong)
            v.run(DAY)
            self.assertIsNone(dreams.page(v)["night"])
        dreams.remember(v, dreams.begin(v))
        self.assertEqual((dreams.page(v)["nights"], dreams.page(v)["had"]), (4, 1))         # one of your own doesn't rub out theirs
        v.dreams = {k: v.dreams[k] for k in ("seen", "past", "had")}                         # a book from before anybody else had any
        self.assertEqual((dreams.page(v)["night"], dreams.page(v)["had"]), (None, 1))

    def test_getting_up_before_it_starts(self):
        v = Village(4, date(2027, 5, 12), warm_up=1)
        asleep = nap.begin(v, "fete")
        self.assertIsNone(nap.on_the_page(v, asleep)["dream"])
        self.assertIsNone(nap.woken(v, asleep, True)["dream"])                   # that was only the sheep
        self.assertIsNone(v.dreams)
        v.minute += (asleep["until"] - asleep["began"]) // 2
        self.assertTrue(nap.on_the_page(v, asleep)["dream"])
        self.assertTrue(nap.woken(v, asleep, True)["dream"])
        self.assertEqual(v.dreams["had"], 1)


class HavingANap(unittest.TestCase):
    def test_there_is_something_to_wake_up_for(self):
        self.assertEqual(set(nap.WAKE) | set(nap.SECRET), set(yearahead.DAYS) | set(yearahead.VAGUE) | {"bestkept", "scarecrows", "lambs", "valentines", "resolutions"})
        self.assertEqual(set(nap.WOKE), set(nap.WAKE) | set(nap.SECRET) | set(nap.WAITS) | {"morning", "evening", "tin", ""})
        v = Village(4, date(2027, 5, 12), warm_up=1)
        for day in range(0, 365, 9):
            v.minute = day * DAY + 700
            found = nap.choices(v)
            self.assertLessEqual({"morning", "evening"}, set(found))
            for key, until in found.items():
                self.assertTrue(until is None and key in nap.SECRET or v.minute < until < v.minute + 380 * DAY, (day, key))
            times = [until for until in found.values() if until is not None]
            self.assertEqual(times, sorted(times))

    def sleep(self, v, key):
        asleep = nap.begin(v, key)
        while not nap.over(v, asleep):
            v.run(1)
        self.assertEqual(nap.woken(v, asleep, False)["why"], nap.WOKE[key])

    def test_you_wake_up_in_time(self):
        v = Village(4, date(2027, 6, 20), warm_up=1)
        self.sleep(v, "fete")
        self.assertEqual((v.today(), v.minute % DAY), (date(2027, 7, 10), 720))
        self.sleep(v, "raft")                                                    # with five days to build it in
        self.assertTrue(raft.is_open(v))
        self.sleep(v, "scarecrows")
        self.assertTrue(straw.on_the_map(v))
        self.sleep(v, "beast")
        self.assertEqual(len(beast.current(v)["seen"]), 1)
        self.sleep(v, "flood")
        self.assertTrue(flood.is_open(v))
        self.assertNotIn("flood", nap.choices(v))                                # there is something to do there already
        self.sleep(v, "evening")
        self.assertEqual(v.minute % DAY, 19 * 60 + 30)

    def test_there_is_something_to_do_when_you_get_there(self):
        open_now = {"jumble": jumble.is_open, "bounds": bounds.is_open, "sportsday": sportsday.is_open, "seaside": lambda v: seaside.page(v)["on"], "callers": callers.here, "bonfire": bonfire.on_the_map,
                    "bakeoff": bakeoff.is_open, "raft": raft.is_open, "pancakes": lambda v: any(e["key"] == "pancake" for e in v.events), "eggs": eggs.on_the_map, "maypole": maypole.is_today, "fete": fete.current}
        v = Village(4, date(2027, 5, 12), warm_up=1)
        for key, is_open in open_now.items():
            again, until = Village.from_dict(json.loads(v.dumps())), nap.choices(v)[key]
            if until > v.minute + DAY:                                           # begin the day before, because only the end of it matters here
                again = Village(4, v.date_of(until) - timedelta(days=1), warm_up=1)
            self.sleep(again, key)
            self.assertTrue(is_open(again), key)

    def test_everything_that_comes_and_goes(self):
        """Whatever it is, you can sleep until there is some of it, and it isn't the middle of the night."""
        self.assertLessEqual(set(nap.WAITS), set(yearahead.SHUT))
        script = (Path(__file__).parent.parent / "slumber" / "web" / "nap.js").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'"(\w+)"', re.search(r"COME_AND_GO = \[(.*?)\]", script)[1]), list(nap.WAITS))
        near = {"conkers": date(2027, 9, 18), "snails": date(2027, 3, 13), "sweeping": date(2027, 9, 25), "mole": date(2027, 1, 18)}
        for key in nap.WAITS:
            v = Village(4, near.get(key, date(2027, 4, 14)), warm_up=0)
            v.run((3 * 60 - v.minute) % DAY)
            v.run(8 * 60)
            for book, rows, done in ((v.spying, "page", "got"), (v.marking, "books", "marked")):
                for one in book[rows]:
                    one[done] = True                                             # these are only shut when you have done them
            v.exchange["calls"] = []
            for _ in range(DAY * 12 // 10):                                      # until it is shut, which most of them are sooner or later
                if key in nap.still_shut(v):
                    break
                v.run(10)
            self.assertIn(key, nap.still_shut(v))
            self.sleep(v, key)
            self.assertNotIn(key, yearahead.shut(v))
            self.assertTrue(key == "stars" or 8 * 60 <= v.minute % DAY < 21 * 60, key)
            with self.assertRaises(ValueError):                                  # because it's here
                nap.begin(v, key)

    def test_something_that_never_comes(self):
        """There are no news books without any children, and nobody wants to sleep for a year because of that."""
        v = Village(4, date(2027, 5, 12), warm_up=0)
        v.marking = None
        asleep = nap.begin(v, "marking")
        self.assertEqual(asleep["until"], v.minute + 28 * DAY)
        self.assertEqual(nap.begin(v, "conkers")["until"], v.minute + nap.LONGEST * DAY)
        v.minute = asleep["until"]
        self.assertTrue(nap.over(v, asleep))
        self.assertEqual(nap.woken(v, asleep, False)["why"], nap.WOKE[""])

    def test_looking_at_the_page_changes_nothing(self):
        v = Village(4, date(2027, 5, 12), warm_up=1)
        v.run(120)
        before, d = v.dumps(), nap.page(v)
        self.assertEqual(v.dumps(), before)
        night = dict(hideseek="morning", marsh="morning", walling="morning", sheep="morning", darts="evening", dominoes="evening", crib="evening", hapenny="evening", forecast="evening")
        self.assertEqual(d["waiting"], {**{row["key"]: row["key"] for row in d["shut"]}, **night})
        self.assertIn(dict(key="conkers", when="In September"), d["shut"])
        self.assertFalse({"cottage", "darts"} & {row["key"] for row in d["shut"]})
        for wrong in ("christmas", "", None, 3, ["fete"], {}):
            with self.assertRaises(ValueError):
                nap.begin(v, wrong)

    def test_the_keeper(self):
        with tempfile.TemporaryDirectory() as folder:
            keeper = Keeper(Path(folder) / "village.json", new=True, seed=4, day=date(2027, 5, 11))
            straight = Village.from_dict(json.loads(keeper.village.dumps()))
            keeper.speed, began = 0, keeper.village.minute
            self.assertFalse(server.forty_winks(keeper, dict(do="sleep", until="christmas"))["ok"])
            self.assertTrue(server.forty_winks(keeper, dict(do="sleep", until="bestkept"))["ok"])
            self.assertEqual(server.state(keeper, {})["nap"]["key"], "bestkept")
            while keeper.nap:
                keeper._sleep_on()
            v = keeper.village
            self.assertEqual((v.today(), v.minute % DAY, keeper.speed), (date(2027, 5, 31), 540, 2))
            straight.run(v.minute - began)
            self.assertEqual((v.dreams["had"], v.dreams["past"][0]["date"]), (1, "31 May 2027"))
            straight.dreams = v.dreams
            self.assertEqual(straight.dumps(), v.dumps())                        # apart from that, it makes no difference to anybody
            away = server.welcome(keeper, {})
            self.assertEqual((away["nap"]["key"], away["since"]), ("bestkept", "Tuesday 11 May"))
            self.assertTrue(away["lines"])
            self.assertIsNone(server.state(keeper, {})["nap"])
            server.forty_winks(keeper, dict(do="sleep", until="fete"))
            keeper._sleep_on()
            server.forty_winks(keeper, dict(do="wake"))
            self.assertEqual((keeper.nap, server.welcome(keeper, {})["nap"]["why"]), (None, nap.WOKE[""]))
            server.forty_winks(keeper, dict(do="wake"))                          # twice does no harm
            self.assertIsNone(server.welcome(keeper, {}))


class TheDawnChorus(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 12), warm_up=1)
        self.day = self.v.minute // DAY

    def tape(self, day=None):
        return [bird for bird, _ in chorus._tape(self.v, self.day if day is None else day)]

    def test_everybody_can_sing(self):
        for bird in chorus.BIRDS:
            for n in range(40):
                notes = chorus._sing(bird, random.Random(n))
                self.assertGreater(len(notes), 5)
                for at, long, start, end, loud in notes:
                    self.assertTrue(at >= 0 and long > .02 and 380 < start < 8400 and 380 < end < 8400 and 0 < loud <= 1, (bird, at, long, start, end, loud))
                self.assertTrue(2 < max(at + long for at, long, *_ in notes) < 11, bird)

    def test_the_songs_go_as_the_guide_says(self):
        cuckoo = chorus._sing("cuckoo", random.Random(1))
        self.assertTrue(all(a[2] > b[2] for a, b in zip(cuckoo[::2], cuckoo[1::2])))
        self.assertEqual(len(chorus._sing("woodpigeon", random.Random(1))) % 5, 1)    # it stops in the middle
        self.assertEqual(len(chorus._sing("dove", random.Random(1))) % 3, 0)
        yellowhammer = chorus._sing("yellowhammer", random.Random(1))
        self.assertEqual(max(yellowhammer[:11], key=lambda n: n[1]), yellowhammer[10])

    def test_who_is_about(self):
        months = {chorus.BIRDS[b][0]: sorted({self.v.date_of(d * DAY).month for d in range(self.day, self.day + 365) if b in chorus.singing(self.v, d)}) for b in ("cuckoo", "robin")}
        self.assertEqual(months, {"cuckoo": [4, 5, 6], "robin": list(range(1, 13))})
        for day in range(self.day, self.day + 365):
            tape, about = self.tape(day), chorus.singing(self.v, day)
            self.assertEqual(len(tape), 5)
            self.assertLessEqual(set(tape), set(about))
            self.assertEqual(len(set(tape)), min(5, len(about)))

    def test_a_tape(self):
        v = self.v
        before = v.dumps()
        d = chorus.page(v)
        self.assertEqual((v.dumps(), d["known"]), (before, 0))
        self.assertEqual({(c["bird"], c["guess"]) for c in d["calls"]}, {("", "")})     # it doesn't give them away
        self.assertFalse(any(b["notes"] for b in d["guide"]))
        tape = self.tape()
        for wrong in ((self.day, 1, tape[1]), (self.day, 0, "tawny"), (self.day, 0, "penguin"), (True, 0, tape[0]), (self.day, 0, None), (self.day, "0", tape[0]), (self.day + 1, 0, tape[0]), (-1, 0, tape[0])):
            with self.assertRaises(ValueError):
                chorus.guess(v, *wrong)
        for n, bird in enumerate(tape):
            got = chorus.guess(v, self.day, n, bird)
            self.assertTrue(got["right"] and got["new"])
            self.assertEqual([c["bird"] for c in chorus.page(v)["calls"]], tape[:n + 1] + [""] * (4 - n))
        d = chorus.page(v)
        self.assertEqual((d["tapes"], d["right"], d["full"], d["known"]), (1, 5, 1, 5))
        with self.assertRaises(ValueError):
            chorus.guess(v, self.day, 5, tape[0])
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(chorus.page(again), d)
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "chorus")
        self.assertEqual((entry["text"], entry["star"]), ("Knew five birds by ear", True))

    def test_the_tape_stays_in_the_machine_at_a_gallop(self):
        v, tape = self.v, self.tape()
        v.minute += 3 * DAY
        chorus.guess(v, self.day, 0, tape[0])                                    # it was already playing
        self.assertEqual(chorus.page(v)["day"], self.day)
        v.minute += 3 * DAY
        for n in range(1, 5):
            chorus.guess(v, self.day, n, tape[n])
        self.assertEqual((chorus.page(v)["day"], chorus.page(v)["full"]), (self.day + 6, 1))
        with self.assertRaises(ValueError):
            chorus.guess(v, self.day, 0, tape[0])                                # and it can't be done again


class TheLeaves(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 11, 3), warm_up=1)                        # a Wednesday
        self.v.weather.update(am="clear", pm="clear", snow=0, frozen=False, temp=10)

    def test_the_season(self):
        found = {}
        for n in range(365):
            v = types.SimpleNamespace(today=lambda n=n: date(2027, 1, 1) + timedelta(days=n))
            found[v.today()] = sweeping.season(v)
        falling = [day for day in found if found[day]]
        self.assertEqual((falling[0], falling[-1]), (date(2027, 10, 4), date(2027, 12, 8)))
        self.assertEqual(max(found, key=found.get), date(2027, 11, 4))
        self.assertEqual(found[date(2027, 11, 4)], 1)

    def test_the_heaps(self):
        v = self.v
        v.minute = v.minute // DAY * DAY + 15 * 60
        found = sweeping.on_the_map(v)
        self.assertEqual(len(found["heaps"]), 3)
        rows = v.map.rows()
        for x, y, size in found["heaps"]:
            self.assertEqual(rows[y][x], "g")
            self.assertTrue(0 < size <= 1)
        v.weather["pm"] = "wind"
        self.assertEqual(sweeping.on_the_map(v)["heaps"], [])
        summer = Village(4, date(2027, 7, 1), warm_up=0)
        self.assertIsNone(sweeping.on_the_map(summer))

    def test_jumping_in_them(self):
        v, most = Village(4, date(2027, 10, 23), warm_up=0), 0                   # a Saturday, so there is no school
        for _ in range(2 * DAY // 5):
            v.weather.update(am="clear", pm="clear", snow=0, frozen=False, temp=11)
            v.run(5)
            most = max(most, sum(p.activity == sweeping.JUMPING for p in v.living()))
        self.assertGreater(most, 1)

    def test_a_go_with_the_broom(self):
        v = self.v
        before = v.dumps()
        d = sweeping.page(v)
        self.assertEqual((v.dumps(), d["open"], d["goes"], d["heap"]), (before, True, 0, None))
        for wrong in (-1, 101, True, "50", None, 50.0):
            with self.assertRaises(ValueError):
                sweeping.finish(v, wrong)
        for what in ("look", "jump"):
            with self.assertRaises(ValueError):
                sweeping.heap(v, what)
        self.assertIsNone(sweeping.finish(v, 12)["heap"])                        # that isn't a heap
        got = sweeping.finish(v, 96)
        self.assertEqual((got["best"], got["star"], got["record"], got["heap"]), (96, False, True, dict(swept=96, looked=False)))
        self.assertTrue(sweeping.heap(v, "look")["star"])
        with self.assertRaises(ValueError):
            sweeping.heap(v, "look")
        self.assertFalse(sweeping.heap(v, "jump")["hedgehog"])                   # because it has been looked in
        self.assertIsNone(sweeping.page(v)["heap"])
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(sweeping.page(again), sweeping.page(v))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "sweeping")
        self.assertEqual((entry["text"], entry["star"]), ("Swept up 96 leaves in every hundred", True))
        july = Village(4, date(2027, 7, 1), warm_up=0)
        with self.assertRaises(ValueError):
            sweeping.finish(july, 50)

    def test_sometimes_there_is_a_hedgehog(self):
        met = 0
        for n in range(60):
            sweeping.finish(self.v, 60)
            self.assertNotIn("hog", sweeping.page(self.v)["heap"])               # you have to look
            met += sweeping.heap(self.v, ("look", "jump")[n % 2])["hedgehog"]
        self.assertTrue(12 < met < 36, met)
        self.assertEqual(sweeping.page(self.v)["met"], met)


class TheNumberTwelve(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 6, 2), warm_up=1)
        self.day = self.v.minute // DAY

    def test_the_rides_make_sense(self):
        for day in range(150):
            for go, stops in enumerate(busride.STOPS):
                ride = busride.make(self.v, day, go)
                people, events, aboard, seen = ride["people"], ride["events"], [], []
                self.assertEqual(len({e["place"] for e in events}), stops)
                self.assertEqual(len({(p["coat"], p["hat"]) for p in people}), len(people))
                things = [p["thing"] for p in people if p["thing"]]
                self.assertEqual(len(set(things)), len(things))
                for e in events:
                    for n in e["off"]:
                        aboard.remove(n)                                         # nobody gets off who isn't on
                    aboard += e["on"]
                    seen += e["on"]
                    self.assertTrue(e["on"] or e["off"])
                self.assertEqual(sorted(seen), list(range(len(people))))
                asked = busride.questions(self.v, day, go)
                self.assertEqual(len(asked), 3)
                self.assertEqual(asked[0][1][asked[0][2]], str(len(aboard)))
                for text, options, best in asked:
                    self.assertTrue(3 <= len(options) == len(set(options)) <= 4, (text, options))
                    self.assertIn(best, range(len(options)))

    def test_only_one_answer_is_right(self):
        for day in range(60):
            ride = busride.make(self.v, day, 2)
            people, off = ride["people"], {n for e in ride["events"] for n in e["off"]}
            for text, options, best in busride.questions(self.v, day, 2):
                if text.startswith("Which of these"):
                    there = [any(busride.THINGS.get(p["thing"]) == o and n not in off for n, p in enumerate(people)) for o in options]
                    self.assertEqual([n for n, yes in enumerate(there) if yes], [best])
                elif text.startswith("Who had"):
                    owner = next(p for p in people if p["thing"] and busride._the(p["thing"]) in text)
                    self.assertEqual(options[best], busride._looks(owner))

    def test_three_buses(self):
        v = self.v
        before = v.dumps()
        first = busride.page(v)
        self.assertEqual((v.dumps(), first["go"], first["asking"]), (before, 0, False))
        self.assertNotIn("questions", first)                                     # it would be a pity to know them beforehand
        for go in range(3):
            for wrong in ((self.day, go + 1), (self.day - 1, go), (True, go), (self.day, None)):
                with self.assertRaises(ValueError):
                    busride.arrive(v, *wrong)
            with self.assertRaises(ValueError):
                busride.answer(v, self.day, go, [0, 0, 0])
            with self.assertRaises(ValueError):
                busride.arrive(v, self.day, go)
            self.assertEqual(busride.board(v, self.day, go)["events"], busride.make(v, self.day, go)["events"])
            back = busride.arrive(v, self.day, go)
            self.assertNotIn("events", back)                                     # and there is no going round again
            self.assertEqual(len(back["questions"]), 3)
            for wrong in ([0, 0], [0, 0, 9], [0, 0, True], "000", None, [0, -1, 0]):
                with self.assertRaises(ValueError):
                    busride.answer(v, self.day, go, wrong)
            got = busride.answer(v, self.day, go, [best for _, _, best in busride.questions(v, self.day, go)])
            self.assertTrue(all(r["right"] for r in got["result"]))
        self.assertTrue(got["done"])
        self.assertEqual((got["marks"], got["rides"], got["right"], got["full"]), ([3, 3, 3], 3, 9, 1))
        self.assertIn(v.chronicle[-1]["text"], [line.format(you="Somebody") for line in busride.NEWS])
        with self.assertRaises(ValueError):
            busride.arrive(v, self.day, 2)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(busride.page(again), busride.page(v))
        entry = next(p for p in scrapbook.page(v)["pages"] if p["page"] == "ride")
        self.assertEqual((entry["text"], entry["star"]), ("Rode round on three buses, and told the conductor nine things", True))
        v.minute += DAY
        self.assertEqual((busride.page(v)["go"], busride.page(v)["marks"], busride.page(v)["rides"]), (0, [], 3))

    def test_the_bus_waits_for_you_at_a_gallop(self):
        v = self.v
        busride.board(v, self.day, 0)
        v.minute += 5 * DAY
        self.assertEqual(busride.page(v)["day"], self.day)
        busride.arrive(v, self.day, 0)
        v.minute += 5 * DAY
        got = busride.answer(v, self.day, 0, [0, 0, 0])
        self.assertEqual((got["day"], got["go"], got["marks"], got["rides"]), (self.day + 10, 0, [], 1))

    def test_not_in_the_timetable(self):
        found = {}
        for _ in range(7):
            found[self.v.today().weekday()] = busride.page(self.v)["extra"]
            self.v.minute += DAY
        self.assertEqual([day for day in found if found[day]], [6])


class AfterTheRain(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 6, 21), warm_up=1)
        self.sky("clear", "rain", "clear")

    def sky(self, before, am, pm, **other):
        self.v.weather.update(dict(am=am, pm=pm, snow=0, frozen=False, temp=15), **other)
        self.v.almanac_log[-1].update(pm=before)

    def at(self, minute):
        self.v.minute = self.v.minute // DAY * DAY + minute

    def lucky(self, village=None):
        """A day on which there is one, if the weather allows."""
        v = village or self.v
        while not rainbow.when(v):
            v.minute += DAY
        return rainbow.when(v)

    def test_puddles_fill_and_dry(self):
        self.at(12 * 60)
        full = rainbow.wetness(self.v)
        self.assertGreater(full, .8)
        self.assertGreater(len(rainbow.puddles(self.v)), 15)
        self.at(15 * 60)
        self.assertTrue(0 < rainbow.wetness(self.v) < full)
        self.at(20 * 60)
        self.assertEqual((rainbow.wetness(self.v), rainbow.puddles(self.v)), (0, []))
        self.sky("storm", "clear", "clear")
        self.at(30)
        self.assertGreater(rainbow.wetness(self.v), .8)                          # it rained in the night
        self.sky("rain", "rain", "rain", frozen=True)
        self.assertEqual(rainbow.wetness(self.v), 0)

    def test_there_is_never_one_at_noon_in_june(self):
        start, end = self.lucky()
        self.assertTrue(15 * 60 < start < end)
        self.assertLess(rainbow._height(self.v, start), 42)
        self.assertGreater(rainbow._height(self.v, start - 3), 42)
        self.assertAlmostEqual(rainbow._height(self.v, 13 * 60 + 6), 90 - 52.6 + 23.4, delta=1)
        winter = Village(4, date(2027, 11, 21), warm_up=1)
        winter.weather.update(am="rain", pm="clear", snow=0, frozen=False)
        self.assertEqual(self.lucky(winter)[0], 13 * 60 + 5)

    def test_it_needs_rain_and_then_none(self):
        for before, am, pm in (("clear", "clear", "clear"), ("clear", "rain", "rain"), ("rain", "rain", "storm"), ("rain", "fog", "clear")):
            self.sky(before, am, pm)
            for _ in range(12):
                self.v.minute += DAY
                self.assertIsNone(rainbow.when(self.v))

    def test_going_to_the_end(self):
        v = self.v
        start, end = self.lucky()
        self.at(start - 1)
        with self.assertRaises(ValueError):
            rainbow.look(v, v.minute // DAY, 0)
        self.at(start + 5)
        before = v.dumps()
        d = rainbow.page(v)
        self.assertEqual((v.dumps(), d["out"], d["goes"]), (before, True, 0))
        places = [rainbow.on_the_map(v)["at"]]
        for wrong in ((d["day"], 1), (d["day"] - 1, 0), (True, 0), ("x", None)):
            with self.assertRaises(ValueError):
                rainbow.look(v, *wrong)
        for goes in range(rainbow.MOVES):
            self.assertEqual(rainbow.look(v, d["day"], goes)["found"], "")
            places.append(rainbow.on_the_map(v)["at"])
        self.assertEqual(len({tuple(p) for p in places}), rainbow.MOVES + 1)
        got = rainbow.look(v, d["day"], rainbow.MOVES)
        self.assertIn(got["found"], rainbow.POT)
        self.assertIn(got["found"], v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            rainbow.look(v, d["day"], rainbow.MOVES)
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(rainbow.page(again), rainbow.page(v))
        self.assertEqual(next(p for p in scrapbook.page(v)["pages"] if p["page"] == "rainbow")["text"], "Went to the end of one rainbow")
        v.minute += DAY
        self.assertEqual((rainbow.page(v)["found"], rainbow.page(v)["total"]), ("", 1))

    def test_jumping_in_them(self):
        v, most = Village(4, date(2027, 4, 3), warm_up=0), 0                    # the Easter holidays
        for _ in range(4 * DAY // 5):
            v.weather.update(am="rain", pm="cloud", snow=0, frozen=False, temp=11)
            v.run(5)
            jumping = [p for p in v.living() if p.activity == rainbow.JUMPING and p.place == "green"]
            most = max(most, len(jumping))
            for p in jumping:
                self.assertGreaterEqual(p.age(v.today()), 4)
        self.assertGreater(most, 2)


class WhatGoesPast(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 8, 2), warm_up=0)                         # a Monday
        self.day = self.v.minute // DAY
        self.fine()

    def fine(self, **other):
        self.v.weather.update(dict(am="clear", pm="clear", snow=0, temp=22), **other)

    def at(self, day, minute):
        self.v.minute = (self.day + day) * DAY + minute
        return traffic.on_the_road(self.v)

    def test_a_week_of_it(self):
        seen = collections.defaultdict(set)
        for day in range(7):
            for minute in range(0, DAY, 3):
                for thing in self.at(day, minute):
                    self.assertTrue(0 <= thing["along"] <= 1, thing)
                    seen[thing["kind"]].add(day)
        everyday = {0, 1, 2, 3, 4, 5}
        self.assertEqual(seen, {"milk": everyday, "bus": everyday, "bins": {3}, "library": {2}, "ices": everyday | {6}, "tractor": {1, 4}})

    def test_it_goes_along_and_stops_and_goes_off_the_other_end(self):
        where = [t for minute in range(10 * 60 + 25, 12 * 60 + 30) for t in self.at(2, minute) if t["kind"] == "library"]
        alongs = [t["along"] for t in where]
        self.assertEqual(alongs, sorted(alongs))
        self.assertEqual(alongs[0], 0)
        self.assertGreater(alongs[-1], .95)
        self.assertTrue(74 <= sum(t["pace"] == 0 for t in where) <= 76)

    def test_the_bus_is_usually_late(self):
        late = [traffic._late(self.v, day, 490, 17) for day in range(400)]
        self.assertEqual((min(late), max(late)), (0, 16))
        self.assertGreater(sum(n > 0 for n in late), 200)

    def test_weather_and_holidays(self):
        self.assertTrue(self.at(0, 15 * 60 + 10))
        self.fine(temp=9)
        self.assertEqual(self.at(0, 15 * 60 + 10), [])                           # nobody wants an ice cream
        self.fine(snow=4, temp=-1)
        self.assertEqual([t["kind"] for t in self.at(6, 18 * 60 + 40)], ["gritter"])
        christmas = Village(4, date(2027, 12, 25), warm_up=0)
        for minute in range(0, DAY, 5):
            christmas.minute = christmas.minute // DAY * DAY + minute
            self.assertEqual(traffic.on_the_road(christmas), [])
        self.assertIn("holiday", traffic.page(christmas)["closed"])

    def test_nothing_gets_through_a_flood(self):
        self.v.flood = dict(now=dict(), past=[])
        self.assertTrue(self.at(2, 11 * 60))
        self.v.flood["now"] = dict(day=1)
        self.assertEqual(self.at(2, 11 * 60), [])
        self.assertIn("river", traffic.page(self.v)["closed"])

    def test_bin_night(self):
        self.at(2, 12 * 60)
        self.assertEqual(traffic.bins(self.v), {})
        self.at(2, 23 * 60)
        out = traffic.bins(self.v)
        self.assertEqual(set(out), {p.home for p in self.v.living()})
        self.assertLessEqual(set(out.values()), {"green", "grey"})
        self.at(3, 6 * 60)
        self.assertEqual(traffic.bins(self.v), out)                              # the same ones are there in the morning
        self.at(3, 9 * 60)
        self.assertEqual(traffic.bins(self.v), {})

    def test_a_day_in_town(self):
        gone = queued = cones = missed = 0
        for seed in (4, 21):
            v = Village(seed, date(2027, 6, 21), warm_up=0)
            for _ in range(14 * DAY):
                v.run(1)
                now, town = v.minute % DAY, traffic.in_town(v)
                gone += now == 10 * 60 and len(town)
                doing = [p.activity for p in v.living()]
                missed += doing.count(traffic.MISSED)
                queued, cones = max(queued, doing.count(traffic.QUEUES["ices"])), max(cones, doing.count(traffic.CONE))
                if town:
                    self.assertTrue(8 * 60 < now < 18 * 60 + 30, v.clock(v.minute))
                    self.assertTrue(all(v.is_adult(v.people[i]) and not v.people[i].you for i in town))
                if now == 11 * 60 and town:
                    again = Village.from_dict(json.loads(v.dumps()))
                    self.assertEqual(traffic.in_town(again), town)               # they are still there when it is opened again
        self.assertGreater(gone, 5)
        self.assertGreater(queued, 2)
        self.assertGreater(cones, 2)
        self.assertGreater(missed, 0)

    def test_it_isnt_always_put_the_same_way(self):
        for ways in (traffic.MISSING_IT, traffic.SHOPPING):
            for seed in (4, 21):
                v = Village(seed, date(2027, 6, 21), warm_up=0)
                said = [traffic._turn(v, ways, day).format(a="Bob", x="a mop", y="a cactus") for day in range(300, 300 + len(ways))]
                self.assertEqual(len(set(said)), len(ways))
                self.assertTrue(all("Bob" in line and "{" not in line for line in said))

    def test_the_bus_stop_is_on_the_road(self):
        for seed in range(1, 30):
            v = Village(seed, date(2027, 6, 21), warm_up=0)
            rows = v.map.rows()
            x, y = traffic.bus_stop(v)
            self.assertIn(rows[y][x], "#=")

    def test_nobody_goes_to_town_in_a_flood(self):
        self.v.minute = (self.day + 1) * DAY + 7 * 60 + 30
        days = [day for day in range(40) if self.shoppers_on(day)]
        self.assertTrue(days)
        self.v.flood = dict(now=dict(day=1), past=[])
        self.assertFalse(any(self.shoppers_on(day) for day in days))

    def shoppers_on(self, day):
        self.v.minute = (self.day + day) * DAY + 7 * 60 + 30
        return traffic.shoppers(self.v)

    def test_the_timetable(self):
        before = self.v.dumps()
        rows = {row["kind"]: row for row in traffic.page(self.v)["rows"]}
        self.assertEqual(self.v.dumps(), before)
        self.assertEqual((rows["bus"]["days"], rows["bus"]["times"]), ("Monday to Saturday", ["8.10am", "12.40pm", "5.20pm"]))
        self.assertEqual(rows["bins"]["days"], "Thursdays")
        late = next(day for day in range(60) if (self.day + day + 0) % 7 == self.day % 7 and traffic._late(self.v, self.day + day, 490, 17) > 5)
        self.at(late, 490 + 3)
        self.assertIn("no sign of it", next(row for row in traffic.page(self.v)["rows"] if row["kind"] == "bus")["note"])


class TheWashing(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 17), warm_up=1)
        self.day = self.v.minute // DAY

    def right(self):
        return [lot["home"] for lot in washing._now(self.v)["lots"]]

    def test_there_is_only_ever_one_way(self):
        for seed in (1, 4, 9):
            v = Village(seed, date(2027, 5, 17), warm_up=1)
            for day in range(25):
                made = washing._make(v, day)
                owned = {d["home"]: collections.Counter(t for i in d["people"] for t in washing._things(v, v.people[i])) for d in made["doors"]}
                lots, homes = [[tuple(t) for t in lot["things"]] for lot in made["lots"]], [lot["home"] for lot in made["lots"]]
                self.assertEqual(len(set(homes)), washing.LOTS)
                # Worked out again here, the long way round.
                fits = [way for way in itertools.permutations(owned) if all(all(owned[h][t] >= n for t, n in collections.Counter(lot).items()) for lot, h in zip(lots, way))]
                self.assertEqual(fits, [tuple(homes)])

    def test_looking_changes_nothing_and_gives_nothing_away(self):
        before = self.v.dumps()
        page = washing.page(self.v)
        self.assertEqual(self.v.dumps(), before)
        self.assertEqual({lot["home"] for lot in page["lots"]}, {""})
        self.assertEqual(len(page["doors"]), washing.LOTS)
        json.dumps(page)

    def test_taking_it_home(self):
        homes = self.right()
        wrong = [homes[1], homes[0]] + homes[2:]
        got = washing.take(self.v, self.day, wrong)
        self.assertTrue(got["said"].startswith("Three "), got)
        self.assertFalse(got["done"])
        self.assertTrue(washing.take(self.v, self.day, homes)["done"])
        self.assertEqual([self.v.washing[k] for k in ("total", "first", "goes")], [1, 0, 2])
        self.assertIn("ashing", self.v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            washing.take(self.v, self.day, homes)
        self.v.run(DAY)
        self.assertFalse(washing.page(self.v)["done"])                           # and it has all blown down again
        self.day += 1
        washing.take(self.v, self.day, self.right())
        self.assertEqual([self.v.washing[k] for k in ("total", "first")], [2, 1])

    def test_over_the_hedge(self):
        homes = self.right()
        got = washing.ask(self.v, self.day, [homes[0], "", "", "", homes[1]])
        self.assertEqual((got["lot"], got["home"]), (1, homes[1]))
        self.assertIsNone(washing.ask(self.v, self.day, homes)["lot"])
        washing.take(self.v, self.day, homes)
        self.assertEqual(self.v.washing["first"], 0)                             # because you were told one of them

    def test_nonsense(self):
        homes = self.right()
        for bad in (None, [], homes[:4], homes + [homes[0]], [homes[0]] * 5, ["pub"] + homes[1:], [1] + homes[1:], [None] + homes[1:], [[]] + homes[1:], [""] + homes[1:], "homes"):
            with self.assertRaises(ValueError):
                washing.take(self.v, self.day, bad)
        for day in (self.day + 1, str(self.day), None, True):
            with self.assertRaises(ValueError):
                washing.take(self.v, day, homes)
        self.assertIsNone(self.v.washing)

    def test_washday(self):
        v = Village(4, date(2027, 5, 17), warm_up=0)                             # a Monday
        v.run((12 * 60 - v.minute) % DAY)
        v.weather.update(am="clear", pm="clear", snow=0)
        before = v.dumps()
        out = washing.on_the_map(v)
        self.assertEqual(v.dumps(), before)
        self.assertEqual(set(out), {p.home for p in v.living()})
        self.assertTrue(all(1 <= len(line) <= 4 and coat in words.COATS for line in out.values() for coat, _ in line))
        for wet in ("rain", "drizzle", "storm", "fog", "snow"):
            v.weather.update(am=wet, pm=wet)
            self.assertEqual(washing.on_the_map(v), {})
        v.weather.update(am="clear", pm="clear")
        v.minute += 9 * 60                                                       # nine at night
        self.assertEqual(washing.on_the_map(v), {})
        v.minute += DAY - 9 * 60
        self.assertLess(len(washing.on_the_map(v)), len(out) // 2 + 2)
        v.minute += 5 * DAY
        self.assertEqual((v.today().weekday(), washing.on_the_map(v)), (6, {}))

    def test_an_empty_village(self):
        for p in list(self.v.living())[3:]:
            p.alive = False
        self.assertEqual(washing.page(self.v)["lots"], [])
        with self.assertRaises(ValueError):
            washing.take(self.v, self.day, [])

    def test_it_is_kept(self):
        washing.ask(self.v, self.day, [""] * 5)
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(washing.page(again), washing.page(self.v))
        self.assertTrue(washing.take(again, self.day, self.right())["done"])


class WhenYouWereNotThere(unittest.TestCase):
    def test_nothing_is_said_twice_running(self):
        for seed in range(30):
            v = types.SimpleNamespace(seed=seed)
            for key, lines in missed.LINES.items():
                self.assertEqual(len(set(lines)), len(lines))
                said = [missed.line(v, key, year) for year in range(2027, 2027 + len(lines))]
                self.assertEqual(sorted(said), sorted(lines))
                for text in lines:
                    self.assertRegex(text, r"^[A-Z].*\.$")
                    self.assertNotIn("{", text)

    def test_the_histories(self):
        v = Village(4, date(2027, 6, 1), warm_up=1)
        v.pig = dict(now=None, past=[dict(day=day, spot="in a hedge", yours=yours, shoos=3, best=2, at="5.00pm", said="As it was.") for day, yours in (("14 May 2027", False), ("2 October 2027", False), ("9 April 2028", True))])
        v.edge = dict(now=None, past=[dict(year=y, ours=[], done=y == 2028, told=0, text="As it was.") for y in (2026, 2027, 2028)])
        v.stall = dict(now=None, past=[dict(year=y, raised=140, sold=0, hurt=0, minded=y == 2028, vase="here", fortune=False) for y in (2027, 2028)])
        v.maypole = dict(year=2028, past=[dict(year=2027, best=None), dict(year=2028, best=80)])
        before = v.dumps()
        mine, second, first = [p["said"] for p in pig.page(v)["past"]]
        self.assertEqual(mine, "As it was.")
        self.assertNotIn("As it was.", (first, second))
        self.assertNotEqual(first, second)
        yours, late, early = [p["text"] for p in bounds.page(v)["past"]]
        self.assertEqual(yours, "As it was.")
        self.assertNotEqual(late, early)
        self.assertEqual(["missed" in p for p in jumble.page(v)["past"]], [False, True])
        self.assertEqual(v.dumps(), before)                                      # what is written down stays as it was


class PoohSticks(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 17), warm_up=1)
        self.v.run((11 * 60 - self.v.minute) % 1440)
        self.v.weather["frozen"] = False

    def best(self, worst=False):
        now = sticks._now(self.v)
        times, _ = sticks.currents(self.v.seed, now["number"], now["turn"])
        return now["number"], now["turn"], times.index((max if worst else min)(times))

    def test_the_river(self):
        for n in range(200):
            times, out = sticks.currents(n, 3, 1)
            self.assertEqual(sorted(out), list(range(sticks.LANES)))
            ordered = sorted(times)
            self.assertTrue(all(b - a > .4 for a, b in zip(ordered, ordered[1:])))         # far enough apart to be seen
            self.assertEqual((times, out), sticks.currents(n, 3, 1))
        self.assertNotEqual(sticks.currents(4, 0, 0), sticks.currents(4, 0, 1))

    def test_looking_changes_nothing(self):
        before = self.v.dumps()
        page = sticks.page(self.v)
        self.assertEqual((page["why"], page["score"], self.v.dumps()), ("", [0, 0], before))
        json.dumps(page)

    def test_watching_the_leaves_always_wins(self):
        for turn in range(sticks.BEST_OF):
            got = sticks.drop(self.v, *self.best())
            self.assertTrue(got["mine"])
            self.assertNotIn("{", got["said"])
            self.assertEqual(got["done"], turn == sticks.BEST_OF - 1)
        self.assertEqual([self.v.sticks[k] for k in ("won", "lost", "clean")], [1, 0, 1])
        self.assertIn("Pooh sticks", self.v.chronicle[-1]["text"])
        with self.assertRaises(ValueError):
            sticks.drop(self.v, *self.best())
        who = self.v.sticks["who"]
        sticks.again(self.v, self.v.sticks["number"])
        self.assertNotEqual(self.v.sticks["who"], who)
        self.assertEqual((self.v.sticks["score"], self.v.sticks["won"]), ([0, 0], 1))

    def test_the_slowest_place_always_loses(self):
        for _ in range(sticks.BEST_OF):
            got = sticks.drop(self.v, *self.best(worst=True))
            self.assertFalse(got["mine"])
        self.assertEqual((self.v.sticks["lost"], got["score"]), (1, [0, sticks.BEST_OF]))

    def test_nonsense(self):
        n, t, lane = self.best()
        for bad in ((n, t, 6), (n, t, -1), (n, t, "1"), (n, t, True), (n, t + 1, lane), (n + 1, t, lane), (None, t, lane), (n, t, 1.0)):
            with self.assertRaises(ValueError):
                sticks.drop(self.v, *bad)
        with self.assertRaises(ValueError):
            sticks.again(self.v, n)
        self.assertIsNone(self.v.sticks)

    def test_ice_and_the_dark(self):
        self.v.weather["frozen"] = True
        self.assertIn("lid", sticks.page(self.v)["why"])
        with self.assertRaises(ValueError):
            sticks.drop(self.v, 0, 0, 0)
        self.v.weather["frozen"] = False
        self.v.run(12 * 60)
        self.assertFalse(sticks.is_open(self.v))

    def test_it_is_kept(self):
        sticks.drop(self.v, *self.best())
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(sticks.page(again), sticks.page(self.v))


class TheScrapbook(unittest.TestCase):
    def setUp(self):
        self.v = Village(4, date(2027, 5, 17), warm_up=1)

    def has(self, key):
        return next(p for p in scrapbook.page(self.v)["pages"] if p["page"] == key)

    def test_it_starts_empty(self):
        before = self.v.dumps()
        book = scrapbook.page(self.v)
        self.assertEqual((book["stuck"], book["stars"], book["whose"], self.v.dumps()), (0, 0, "", before))
        self.assertEqual({p["text"] for p in book["pages"]}, {""})
        self.assertEqual(len({p["page"] for p in book["pages"]}), len(book["pages"]))

    def test_there_is_a_picture_of_each_and_somewhere_to_go(self):
        web = Path(server.__file__).parent / "web"
        art, board = (web / "scrapbook.js").read_text(encoding="utf-8"), (web / "board.js").read_text(encoding="utf-8")
        for page in scrapbook.page(self.v)["pages"]:
            self.assertIn(f"\n  {page['page']}(c", art)
            self.assertTrue(page["page"] in ("case", "stranger") or f'["{page["page"]}", ' in board, page["page"])

    def test_things_get_stuck_in(self):
        v = self.v
        for n in range(3):
            while not railway._now(v)["done"]:
                railway.move(v, n, *railway._solve(railway._now(v))[0])
            railway.send(v, n)
            self.assertEqual((self.has("railway")["text"], self.has("railway")["star"]), (("Sent out one train", "Sent out two trains", "Sent out three trains")[n], n == 2))
        knitting.knit(v, 0, "".join(knitting.rows_of("heart")).replace("#", "1").replace(".", "0"))
        self.assertEqual(self.has("knitting")["text"], "")                       # it isn't finished until somebody is wearing it
        knitting.give(v, next(p.id for p in v.living()))
        self.assertEqual((self.has("knitting")["text"], self.has("knitting")["star"]), ("Knitted one jumper", False))
        kite.finish(v, kite.CLOUDS, False) if kite.is_open(v) else None
        self.assertGreaterEqual(scrapbook.page(v)["stuck"], 2)

    def test_the_older_books(self):
        v = self.v
        v.sheep = dict(day=-1, goes=0, best=0, seconds=0, record=40, days=2, rosettes=dict(red=0, blue=2, yellow=1), told=-99)
        self.assertEqual((self.has("sheep")["text"], self.has("sheep")["star"]), ("Won two blue rosettes and one yellow rosette with the sheepdog", False))
        v.sheep["rosettes"]["red"] = 1
        self.assertTrue(self.has("sheep")["star"])
        v.baking = dict(past=[dict(place=0), dict(place=4), dict(place=2)], now=None)
        self.assertEqual((self.has("bakeoff")["text"], self.has("bakeoff")["star"]), ("Second in the bake-off", False))
        v.baking["past"] = [dict(place=0)]
        self.assertEqual(self.has("bakeoff")["text"], "")
        v.crib = dict(number=4, day=-1, slate={"p1": [0, 3], "p2": [2, 0]}, game=None)
        self.assertEqual((self.has("crib")["text"], self.has("crib")["star"]), ("Won two games of cribbage", False))
        v.bells = dict(best=dict(rounds=44, hunt=300), times=2, told=-1)
        self.assertEqual((self.has("bells")["text"], self.has("bells")["star"]), ("Rang the church bells, to within 0.04 of a second", True))

    def test_being_right_about_the_stranger(self):
        v = self.v
        stranger.arrive(v)
        visit = stranger.current(v)
        stranger.guess(v, visit["secret"])
        self.assertEqual(self.has("stranger")["text"], "")                       # and it isn't given away beforehand
        visit["status"] = "known"
        self.assertEqual(self.has("stranger")["text"], "Knew who one stranger at the pub really was")
        visit["guess"] = next(k for k in words.SECRETS if k != visit["secret"])
        self.assertEqual(self.has("stranger")["text"], "")


class TheModelRailway(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = Village(4, date(2027, 5, 17), warm_up=1).dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def wagons(self):
        page = railway.page(self.v)
        return sorted(page["engine"] + sum(page["sidings"], []))

    def follow(self):
        """One step of the best way of doing it."""
        now = railway._now(self.v)
        return railway.move(self.v, now["number"], *railway._solve(now)[0])

    def test_every_train_can_be_made_up(self):
        for seed in range(6):
            for number in range(8):
                size = railway.size_of(number)
                order, sidings = railway._laid_out(seed, number)
                self.assertEqual([len(s) <= room for s, room in zip(sidings, size["sidings"])], [True] * 3)
                self.assertEqual((len(set(sum(sidings, ()))), len(order)), (size["wagons"], size["sidings"][0]))
                path = railway.shortest((), sidings, order, railway.SIZES.index(size))
                self.assertGreaterEqual(len(path), 4)
                self.assertLessEqual(len(path), 20)
                engine = ()
                for step in path:
                    engine, sidings = next((e, s) for m, e, s in railway.moves_from(engine, sidings, size) if m == step)
                self.assertEqual(sidings[0], order)

    def test_there_is_no_shorter_way(self):
        """The search from both ends agrees with trying everything in turn."""
        size = railway.SIZES[0]
        for seed in range(8):
            order, sidings = railway._laid_out(seed, 0)
            seen, edge, steps = {((), sidings)}, [((), sidings)], 0
            while not any(s[0] == order for _, s in edge):
                edge = [(e, s) for engine, now in edge for _, e, s in railway.moves_from(engine, now, size)]
                edge = [one for one in dict.fromkeys(edge) if one not in seen]
                seen.update(edge)
                steps += 1
            self.assertEqual(steps, len(railway.shortest((), sidings, order, 0)))

    def test_it_stays_on_the_rails(self):
        v = self.v
        before = v.dumps()
        page = railway.page(v)
        self.assertEqual((v.dumps(), page["moves"], page["done"]), (before, 0, False))
        for step in ((0, 0, 3, True), (0, 0, 0, True), (0, 0, 1, False), (0, 3, 1, True), (0, -1, 1, True), (1, 0, 1, True), (0, True, 1, True), (0, 0, "1", True), (0, 0, 1, 1), (None, 0, 1, True)):
            self.assertRaises(ValueError, railway.move, v, *step)
        self.assertRaises(ValueError, railway.send, v, 0)
        self.assertIsNone(v.trains)
        wagons, first = self.wagons(), page["sidings"][0]
        railway.move(v, 0, 0, 2, True)
        self.assertEqual((railway.page(v)["engine"], railway.page(v)["sidings"][0]), (first[:2], first[2:]))
        railway.move(v, 0, 0, 1, False)
        self.assertEqual((railway.page(v)["engine"], railway.page(v)["sidings"][0]), (first[:1], first[1:]))
        self.assertEqual((self.wagons(), railway.page(v)["moves"]), (wagons, 2))
        railway.again(v, 0)
        self.assertEqual((railway.page(v)["sidings"], railway.page(v)["moves"]), (page["sidings"], 0))

    def test_sending_it_out(self):
        v = self.v
        for number in range(6):
            wagons = self.wagons()
            while not railway.page(v)["done"]:
                self.assertNotIn("{", railway.ask(v, number))
                self.assertEqual(self.wagons(), wagons)
                said = self.follow()
            page = railway.page(v)
            self.assertEqual((page["moves"], page["sent"], page["neat"], page["sidings"][0]), (page["least"], number + 1, number + 1, page["order"]))
            self.assertIn(str(page["least"]), said)
            for wrong in (lambda: railway.ask(v, number), lambda: railway.again(v, number), lambda: railway.move(v, number, 0, 1, True)):
                self.assertRaises(ValueError, wrong)
            self.assertEqual(Village.from_dict(json.loads(v.dumps())).trains, v.trains)
            railway.send(v, number)
            self.assertRaises(ValueError, railway.send, v, number)
            v.minute += 6 * DAY
            told = v.chronicle[-1]["text"]
            self.assertIn(railway._owner(v).name, told)
            self.assertNotIn("{", told)

    def test_the_wagons_can_all_be_drawn(self):
        art = (Path(server.__file__).parent / "web" / "railway.js").read_text(encoding="utf-8")
        loads = art[art.index("const LOADS"):art.index("\n];")]
        self.assertEqual(loads.count("\n  (c, b) =>"), len(railway.GOODS))
        self.assertEqual(len(railway.CALLED), len(railway.GOODS))


class TheKnitting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = Village(4, date(2027, 5, 17), warm_up=1).dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))

    def finish(self):
        now = knitting.page(self.v)
        return knitting.knit(self.v, now["number"], "".join(knitting.rows_of(knitting._now(self.v)["key"])).replace("#", "1").replace(".", "0"))

    def test_nobody_has_to_guess(self):
        """Every pattern can be worked out from its numbers, one line at a time."""
        for key in knitting.PATTERNS:
            rows, wide = knitting.rows_of(key), len(knitting.rows_of(key)[0])
            self.assertEqual({len(r) for r in rows}, {wide}, key)
            self.assertEqual(len(rows), wide, key)
            across, down = knitting.edges(key)
            known, before = ["?" * wide] * wide, None
            while known != before:
                before = known
                known = [knitting.certain(n, line) for n, line in zip(across, known)]
                turned = [knitting.certain(n, "".join(c)) for n, c in zip(down, zip(*known))]
                known = ["".join(c) for c in zip(*turned)]
            self.assertEqual(known, rows, key)
        self.assertEqual(len({art for _, art in knitting.PATTERNS.values()}), len(knitting.PATTERNS))

    def test_help_is_always_right(self):
        """Do whatever you are told, and nothing else, and it gets finished."""
        v = self.v
        for _ in range(3):
            for _ in range(60):
                now = knitting._now(v)
                if now["done"]:
                    break
                said = knitting.ask(v)
                kind, n = re.search(r"look at (row|column) (\d+),", said).groups()
                wide, grid = knitting._across(now), list(now["grid"])
                places = [(int(n) - 1) * wide + i if kind == "row" else i * wide + int(n) - 1 for i in range(wide)]
                line = "".join({"0": "?", "1": "#", "2": "."}[grid[i]] for i in places)
                sure = knitting.certain(knitting.edges(now["key"])[kind == "column"][int(n) - 1], line)
                self.assertNotEqual(sure, line)
                for i, c in zip(places, sure):
                    grid[i] = {"?": "0", "#": "1", ".": "2"}[c]
                knitting.knit(v, now["number"], "".join(grid))
            self.assertTrue(knitting.page(v)["done"])
            knitting.give(v, next(p.id for p in v.living()))

    def test_a_mistake(self):
        v = self.v
        before = v.dumps()
        page = knitting.page(v)
        self.assertEqual((v.dumps(), page["done"], page["what"], page["made"]), (before, False, "", []))
        for number, grid in ((0, "1" * 24), (0, "3" * 25), (0, None), (0, ["1"] * 25), (1, "0" * 25), (True, "0" * 25), ("0", "0" * 25)):
            self.assertRaises(ValueError, knitting.knit, v, number, grid)
        self.assertRaises(ValueError, knitting.give, v, "p1")
        self.assertIsNone(v.needles)
        knitting.knit(v, 0, "0" * 5 + "11211" + "0" * 15)
        self.assertIn("row 2,", knitting.ask(v))
        self.assertIn("Column 3", knitting.ask(v))

    def test_giving_it_to_somebody(self):
        v = self.v
        self.assertIn("a heart", self.finish())
        self.assertRaises(ValueError, knitting.knit, v, 0, "0" * 25)
        self.assertRaises(ValueError, knitting.ask, v)
        for who in ("nobody", None, 3, []):
            self.assertRaises(ValueError, knitting.give, v, who)
        who = next(p for p in v.living() if v.is_adult(p))
        said = knitting.give(v, who.id)
        self.assertNotIn("{", said)
        self.assertIn("a heart", v.chronicle[-1]["text"])
        self.assertEqual(list(knitting.worn(v)), [who.id])
        self.assertEqual(knitting.page(v)["made"][0]["who"]["id"], who.id)
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).needles, v.needles)
        v.minute += 7 * DAY
        self.assertEqual(knitting.worn(v), {})

    def test_every_pattern_comes_round(self):
        v, seen = self.v, []
        folk = [p.id for p in v.living()]
        for n in range(len(knitting.PATTERNS)):
            seen.append(knitting._now(v)["key"])
            self.finish()
            self.assertNotIn("{", knitting.give(v, folk[n % len(folk)]))
        self.assertEqual(set(seen), set(knitting.PATTERNS))
        for month in (1, 7, 8, 10):
            v.minute += (date(2028, month, 9) - v.today()).days * DAY
            for who in folk[:12]:
                self.finish()
                said = knitting.give(v, who)
                self.assertFalse(re.search(r"[{}]", said), said)
        self.assertEqual(len(knitting.page(v)["made"]), knitting.KEPT)

    def test_they_know_who_it_was(self):
        v = self.v
        me, who = resident.move_in(v, MovingIn.FORM), next(p for p in v.living() if v.is_adult(p) and not p.you)
        self.finish()
        self.assertRaises(ValueError, knitting.give, v, me.id)
        knitting.give(v, who.id)
        self.assertTrue(any("a jumper with a heart on it" in m[3] for m in who.memories))


class HouseByHouse(unittest.TestCase):
    def test_everybody_has_a_front_door(self):
        v = Village(4, date(2027, 5, 17), warm_up=1)
        keeper = type("Keeper", (), dict(village=v))
        houses = server.households(keeper, {})
        found = [p["id"] for h in houses for p in h["people"]]
        self.assertEqual(len(found), len(set(found)))
        self.assertEqual(set(found), {p.id for p in v.living() if p.home.startswith("home") and not p.guest})
        self.assertEqual([h["before"] for h in houses if h["before"]], [])

    def test_and_so_did_everybody_before_them(self):
        v = Village(4, date(2027, 5, 17), warm_up=1)
        home = next(p.home for p in v.living() if p.partner)
        them = [p for p in v.living() if p.home == home]
        for p in them:
            v._departs(p, "to keep bees")
        before = v.dumps()
        house = next(h for h in server.households(type("Keeper", (), dict(village=v)), {}) if h["id"] == home)
        self.assertEqual(v.dumps(), before)                                      # looking changes nothing
        self.assertEqual(house["people"], [])
        self.assertEqual([(g["moved"], g["year"], len(g["people"])) for g in house["before"]], [("to keep bees", 2027, len(them))])


class NothingToSeeHere(unittest.TestCase):
    def test_a_closed_page_says_what_else_there_is(self):
        web = Path(server.__file__).parent / "web"
        app = (web / "app.js").read_text(encoding="utf-8")
        filling = next(line for line in app.split("\n") if line.startswith("function fill("))
        self.assertIn("meanwhile()", filling)
        self.assertEqual(app.count(".map(suggestionLine)"), 2)
        self.assertEqual(app.count("openSuggestion(t)"), 1)
        style = (web / "style.css").read_text(encoding="utf-8")
        for name in ("meanwhile", "headstone", "catshow", "diary"):
            self.assertIn(f".{name} ", style)


class LostInTheFog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Village(4, date(2027, 4, 14), warm_up=2)
        v.run((11 * 60 - v.minute) % DAY)
        cls.saved = v.dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))
        self.v.weather.update(am="fog", pm="fog")

    def test_only_when_it_is_foggy(self):
        v = self.v
        for sky in ("fog", "clear", "rain", "snow"):
            v.weather.update(am=sky, pm=sky)
            before = v.dumps()
            foggy = sky == "fog"
            self.assertEqual((fog.page(v)["why"] == "", "fog" in [t["page"] for _, t in today.everything(v)], "fog" not in yearahead.shut(v)), (foggy, foggy, foggy))
            self.assertEqual(v.dumps(), before)
            if not foggy:
                self.assertRaises(ValueError, fog.knock, v, "pub", 30)
        v.weather.update(am="fog", pm="fog")
        v.minute += 12 * 60
        self.assertFalse(fog.is_open(v))

    def test_everybody_can_be_found(self):
        for seed in (4, 11):
            v = self.v if seed == 4 else Village(seed, date(2027, 11, 3), warm_up=1)
            v.weather.update(am="fog", pm="fog")
            v.run((11 * 60 - v.minute) % DAY)
            for day in range(12):
                for found in range(fog.LOST):
                    lost = fog._lost(v, found)
                    self.assertIn(v.map.get(*lost["at"]), mapmaker.WALK_COST)
                    self.assertTrue(fog.NEAR <= lost["steps"] <= fog.FAR)
                    self.assertEqual(fog._steps_from(v, lost["at"])[tuple(v.map.places[lost["want"]]["door"])], lost["steps"])
                v.minute += DAY

    def test_knocking(self):
        v, me = self.v, resident.move_in(self.v, MovingIn.FORM)
        page, steps = fog.page(v), fog._lost(v, 0)["steps"]
        for place, n in (("green", 9), ("nowhere", 9), (None, 9), ([], 9), (page["want"], 3), (page["want"], True), (page["want"], "40"), (page["want"], -1), ("pub", 10 ** 9)):
            self.assertRaises(ValueError, fog.knock, v, place, n)
        self.assertIsNone(v.fog)
        wrong = "pub" if page["want"] != "pub" else "shop"
        got = fog.knock(v, wrong, 12)
        self.assertFalse(got["right"])
        self.assertIn(v.place_name(wrong), got["said"])
        self.assertEqual((fog.page(v)["knocks"], fog.page(v)["found"]), ([wrong], 0))
        got = fog.knock(v, page["want"], steps + 5)
        self.assertTrue(got["right"])
        self.assertIn("one other door first", got["said"])
        self.assertIn(me.name, v.chronicle[-1]["text"])
        for _ in range(2):
            page = fog.page(v)
            self.assertNotEqual(page["want"], me.home)
            self.assertIn("fewer", fog.knock(v, page["want"], fog._lost(v, page["found"])["steps"])["said"])
        self.assertEqual((fog.page(v)["total"], fog.page(v)["clean"], fog.is_open(v)), (3, 2, False))
        self.assertRaises(ValueError, fog.knock, v, "pub", 30)
        self.assertEqual(Village.from_dict(json.loads(v.dumps())).fog, v.fog)
        v.minute += DAY
        self.assertEqual((fog.page(v)["found"], fog.page(v)["total"]), (0, 3))

    def test_what_you_can_hear(self):
        art = (Path(server.__file__).parent / "web" / "fog.js").read_text(encoding="utf-8")
        heard = {k: int(n) for k, n in re.findall(r'^  \["(\w+)", (\d+),', art, re.M)}
        self.assertEqual({k: heard[k] for k in fog.NOISY}, fog.NOISY)
        self.assertLessEqual(set(heard) - {"river"}, set(self.v.map.places))
        ground = re.search(r"UNDERFOOT = \{(.*?)\};", art)[1]
        self.assertEqual(set(re.findall(r'"(.)": "', ground)), set(mapmaker.WALK_COST))
        self.assertEqual(len(fog.WHO), len({w[0] for w in fog.WHO}))
        for _, coat, hat, says in fog.WHO:
            self.assertIn(coat, words.COATS)
            self.assertEqual(len(says), 2)


class ThePost(unittest.TestCase):
    def setUp(self):
        self.v = Village(5, date(2026, 3, 2), warm_up=20)

    def anybody(self, small=False):
        return next(p for p in self.v.living() if (5 <= p.age(self.v.today()) < 11) == small and p.age(self.v.today()) >= 5)

    def test_there_and_back(self):
        p = self.anybody()
        letters.write(self.v, p, "how")
        with self.assertRaises(ValueError):
            letters.write(self.v, p, "advice")
        self.v = Village.from_dict(json.loads(self.v.dumps()))
        self.v.run(3 * DAY)
        self.assertEqual(letters.unread(self.v), 1)
        letter = letters.pile(self.v)["letters"][0]
        self.assertTrue(letter["answer"]["lines"][0])
        letters.opened(self.v, letter["id"])
        self.assertEqual(letters.unread(self.v), 0)
        letters.write(self.v, p, "admire")

    def test_everybody_can_answer_everything(self):
        other = self.v.living()[0]
        for topic in words.POST_TOPICS:
            for p in self.v.living():
                if p.age(self.v.today()) < 5 or p is other:
                    continue
                for before in (0, 1, 5):
                    letter = dict(id=before, to=p.id, topic=topic, about=other.id if topic == "neighbour" else "")
                    answer = letters._compose(self.v, letter, p, before)
                    for text in (answer["dear"], *answer["lines"], answer["close"], answer["ps"]):
                        self.assertNotRegex(text, r"[{}]|None|  |\bI me\b")

    def test_every_hobby_and_trait_has_something_to_say(self):
        self.assertEqual(set(words.LETTER_HOBBY), set(words.HOBBIES))
        for said in (words.LETTER_ADVICE, words.LETTER_PS):
            self.assertEqual(set(said), set(words.TRAITS))
        self.assertLessEqual(set(words.LETTER_JOB), set(JOBS))
        for part in (words.LETTER_CHILD,):
            self.assertEqual(set(part), set(words.POST_TOPICS))

    def test_somebody_writes_first(self):
        v = self.v
        v.run(12 * DAY)
        self.assertIsNone(v.post)                        # nobody has any reason to
        letters.write(v, self.anybody(), "how")
        seen = {}
        for _ in range(60):
            v.run(DAY)
            first = [l for l in letters.pile(v)["letters"] if l["replies"] and not l["read"]]
            self.assertLessEqual(len(first), 1)
            for l in first:
                self.assertEqual(len(l["replies"]), 3)
                self.assertEqual(l["mine"], "")
                with self.assertRaises(ValueError):
                    letters.reply(v, l["id"], "poem")
                self.assertFalse(l["replies"][0]["key"] == "sorry" and l["replies"][-1]["key"] == "better")
                key = l["replies"][len(seen) % 3]["key"]
                letters.reply(v, l["id"], key)
                seen[l["id"]] = key
                with self.assertRaises(ValueError):
                    letters.reply(v, l["id"], key)
        self.assertGreater(len(seen), 5)
        v = Village.from_dict(json.loads(v.dumps()))
        v.run(3 * DAY)
        for l in letters.pile(v)["letters"]:
            self.assertNotRegex(" ".join(filter(None, [l["asked"], l["mine"], *l["answer"]["lines"]])), r"[{}]|None|  |\bI me\b")
        with self.assertRaises(ValueError):
            letters.reply(v, 9999, "joke")
        self.assertEqual(sum(l["topic"] == "reply" and bool(l["answer"]) for l in v.post["letters"]), len(seen))

    def test_only_one_of_them_while_you_are_away(self):
        letters.write(self.v, self.anybody(), "how")
        self.v.run(50 * DAY)
        self.assertEqual(sum(l["topic"] == "first" for l in self.v.post["letters"]), 1)

    def test_how_it_goes_down(self):
        v = self.v
        me = resident.move_in(v, MovingIn.FORM) or resident.you(v)
        for traits, key, better in ((["proud"], "joke", False), (["chatty"], "joke", True), (["grumpy"], "pleased", True), (["shy"], "advise", False)):
            p = next(p for p in v.living() if v.is_adult(p) and not (p.you or p.guest) and p.id != resident.you(v).id)
            p.traits, before = traits, p.relations.get(resident.you(v).id, 0)
            letters._answer(v, dict(id=1, to=p.id, topic="reply", about=key))
            self.assertEqual(p.relations[resident.you(v).id] > before, better, key)
        self.assertEqual(set(penfriends.MINE), set(words.POST_TOPICS))
        for key, one in penfriends.REPLIES.items():
            self.assertTrue(penfriends.BACK[key][True])
            self.assertEqual(bool(penfriends.BACK[key][False]), one["likes"] is not None)
            self.assertLessEqual(one["likes"] or set(), set(words.TRAITS))

    def test_no_post_on_sundays_or_at_christmas(self):
        for day in range(300):
            self.v.minute = day * DAY + 600
            due = self.v.date_of(letters.next_post(self.v))
            self.assertNotEqual(due.weekday(), 6)
            self.assertNotEqual((due.month, due.day), (12, 25))
            self.assertGreater(letters.next_post(self.v), self.v.minute)

    def test_stamps_run_out_and_people_go_away(self):
        some = [p for p in self.v.living() if p.age(self.v.today()) > 20][:4]
        for p in some[:3]:
            letters.write(self.v, p, "advice")
        with self.assertRaises(ValueError):
            letters.write(self.v, some[3], "advice")
        some[0].alive, some[0].moved = False, "to live by the sea"
        self.v.run(3 * DAY)
        answers = {l["to"]["id"]: l["answer"] for l in letters.pile(self.v)["letters"]}
        self.assertTrue(answers[some[0].id]["returned"])
        for wrong in ("poem", "", None):
            with self.assertRaises(ValueError):
                letters.write(self.v, some[1], wrong)

    def test_in_their_own_words(self):
        percy = self.anybody()
        name = percy.first
        for theirs, mine_ in ((f"the time Zed laughed when {name} fell off a bicycle", "the time Zed laughed when I fell off a bicycle"),
                              (f"the time Zed beat {name} at the pub quiz", "the time Zed beat me at the pub quiz"),
                              (f"the time Zed sat on {name}'s hat", "the time Zed sat on my hat")):
            self.assertEqual(letters.in_my_words(percy, theirs), mine_)


class ChristmasDinner(unittest.TestCase):
    def setUp(self):
        self.v = Village(5, date(2026, 12, 25))
        self.v.run(13 * 60 + 25 - self.v.minute % DAY)

    def test_nobody_eats_alone(self):
        tables = dinner.current(self.v)["tables"]
        seated = sorted(sum(tables.values(), []))
        self.assertEqual(seated, sorted(p.id for p in self.v.living()))
        for home, who in tables.items():
            self.assertGreater(len(who), 1)
            self.assertLessEqual(len(who), max(dinner.SEATS, sum(p.home == home for p in self.v.living())))
            self.assertEqual(len(dinner.at_table(self.v, home)), len(who), "somebody is late")

    def test_crackers_run_out(self):
        heard = []
        for home in dinner.serving(self.v):
            while dinner.crackers_left(self.v, home):
                got = dinner.pull(self.v, home)
                self.assertNotIn("{", got["said"])
                heard.append(got["ask"])
            with self.assertRaises(ValueError):
                dinner.pull(self.v, home)
        self.assertEqual(len(heard), len(set(heard)))
        for wrong in ("pub", "", "nowhere"):
            with self.assertRaises(ValueError):
                dinner.pull(self.v, wrong)

    def test_it_survives_being_saved_and_then_ends(self):
        v = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(dinner.serving(v), dinner.serving(self.v))
        v.run(90)
        self.assertEqual(dinner.serving(v), [])
        self.assertFalse([p for p in v.living() if p.activity == "at Christmas dinner"])
        self.assertTrue(v.presents is None or v.presents["opened"])

    def test_every_other_day_is_left_alone(self):
        v = Village(5, date(2026, 6, 1), warm_up=2)
        self.assertIsNone(v.dinner)


class Weddings(unittest.TestCase):
    def test_both_of_them_turn_up(self):
        """The landlord once missed the whole thing, because somebody had to mind the bar."""
        for seed in (3, 5, 9, 14):
            v = Village(seed, date(2027, 1, 14))
            landlord = next(p for p in v.living() if p.job == "landlord")
            other = next(p for p in v.living() if p.job and p is not landlord and v.is_adult(p))
            v.weddings = [dict(date="2027-01-16", pair=[landlord.id, other.id])]
            while not (v.today() == date(2027, 1, 16) and v.minute % DAY == 14 * 60):
                v.run(1)
            self.assertEqual({landlord.place, other.place}, {"church"}, v.names["village"])
            self.assertIn("wedding", landlord.activity)


class ParishCouncil(unittest.TestCase):
    def setUp(self):
        self.v = Village(5, date(2026, 6, 10))       # the next meeting is on Monday 6 July

    def test_everybody_has_a_reason(self):
        for seed, day in ((5, date(2026, 6, 30)), (8, date(2027, 6, 2)), (3, date(2026, 11, 28))):
            v = Village(seed, day)
            now = council.current(v)
            for key in words.PROJECTS:
                for remove in (False, True):
                    now["motion"] = None
                    somebody = [p for p in council._adults(v) if not p.you][2]
                    motion = council._table(v, key, remove, somebody.id, somebody.id if key == "statue" else "")
                    before = v.dumps()
                    page = council.board(v)["motion"]
                    self.assertEqual(v.dumps(), before)
                    for voter in page["voters"]:
                        self.assertRegex(voter["why"], r"^(can|likes|would|doesn’t|thought) .*[^. ]$")
                        self.assertEqual(voter["leans"] > 0, council.opinion(v, v.people[voter["id"]], motion) > 0)
                    self.assertGreater(page["outlook"]["coming"], 0)
                    self.assertEqual((page["key"], page["remove"]), (key, remove))
                    sides = {voter["id"]: voter["side"] for voter in page["voters"]}
                    for said in page["said"]:
                        self.assertEqual(sides[said["id"]], "for" if said["way"] > 0 else "against")
                        self.assertIn(said["text"], words.PROJECTS[key]["for" if (said["way"] > 0) != remove else "against"])
        self.assertEqual(set(council.KINDS), set(words.TRAITS))

    def test_from_motion_to_gnome(self):
        v = self.v
        self.assertEqual(council.next_meeting(v), date(2026, 7, 6))
        council.current(v)["motion"] = None
        council.propose(v, "gnome")
        with self.assertRaises(ValueError):
            council.propose(v, "swing")
        for p in v.living():                          # everybody has been got at
            v.council["motion"]["words"][p.id] = 9
        v.run(28 * DAY)
        minutes = v.council["minutes"][-1]
        self.assertTrue(minutes["passed"])
        self.assertEqual((len(minutes["hands"]["ayes"]), len(minutes["hands"]["noes"])), (minutes["ayes"], minutes["noes"]))
        self.assertNotIn(minutes["hands"]["chair"], minutes["hands"]["ayes"] + minutes["hands"]["noes"])
        self.assertLess(minutes["noes"], minutes["ayes"] / 2)     # newcomers have not been got at
        v.run(12 * DAY)
        self.assertIn(["gnome", "a six-foot gnome"], council.on_the_map(v))
        again = Village.from_dict(json.loads(v.dumps()))
        self.assertEqual(council.on_the_map(again), council.on_the_map(v))
        self.assertIn(("gnome", True), council.possible(v))
        json.dumps(council.board(v))

    def test_a_word_in_the_right_ear(self):
        v = self.v
        council.current(v)["motion"] = None
        council.propose(v, "well")
        person = next(p for p in council._adults(v) if "dreamy" in p.traits and not {"nosy", "daring"} & set(p.traits))
        before = council.opinion(v, person, v.council["motion"])
        council.speak(v, person.id, "feeling", 1)
        self.assertAlmostEqual(council.opinion(v, person, v.council["motion"]), before + 1.5)
        other = next(p for p in council._adults(v) if p is not person)
        for wrong in ((other.id, "feeling", 1), (person.id, "feeling", 1), (other.id, "feeling", -1), (other.id, "bribe", 1), ("p999", "money", 1), (other.id, "money", 7)):
            with self.assertRaises(ValueError):
                council.speak(v, *wrong)

    def test_nobody_comes(self):
        council.current(self.v)["motion"] = None
        council.propose(self.v, "lamps")
        council.meet(self.v, [])
        self.assertIsNotNone(self.v.council["motion"])

    def test_it_runs_itself(self):
        self.v.run(200 * DAY)
        self.assertGreaterEqual(len(self.v.council["minutes"]), 5)
        for key, thing in words.PROJECTS.items():
            self.assertEqual({"label", "likes", "hates", "paid", "for", "against", "seen"}, set(thing))
            self.assertLessEqual(set(thing["likes"] + thing["hates"]), set(words.TRAITS))


class Fishing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = Village(5, date(2026, 12, 20), warm_up=2).dumps()

    def setUp(self):
        self.v = Village.from_dict(json.loads(self.saved))
        fishing.dice.seed(4)

    def catch(self, kind, ounces=0):
        self.v.line = dict(kind=kind, ounces=ounces, due=time.monotonic() - 1)
        return fishing.pull(self.v)

    def test_timing(self):
        with self.assertRaises(ValueError):
            fishing.pull(self.v)
        with self.assertRaises(ValueError):
            fishing.cast(self.v, "dynamite")
        told = fishing.cast(self.v, "worm")
        self.assertTrue(all(n < told["wait"] for n in told["nibbles"]))
        self.assertIsNone(fishing.pull(self.v)["got"])                    # much too soon
        self.v.line = dict(kind="roach", ounces=9, due=time.monotonic() - 60)
        self.assertIsNone(fishing.pull(self.v)["got"])                    # much too late
        self.assertEqual(self.catch("roach", 9)["got"], "roach")

    def test_everything_in_the_river(self):
        for kind in words.FISH:
            self.assertEqual(self.catch(kind, words.FISH[kind]["ounces"][1])["got"], kind)
        for thing in words.RIVERBED:
            self.assertNotIn("{", self.catch(thing)["said"])
        board = json.loads(json.dumps(fishing.board(self.v)))
        self.assertEqual([one["key"] for one in board["bed"]], list(words.RIVERBED))
        self.assertTrue(all(p["caught"] and p["record"]["name"] == "You" for p in board["pages"] if p["kind"] != "bishop"))
        self.assertTrue(any("the Bishop" in l["text"] for l in self.v.chronicle))
        again = Village.from_dict(json.loads(self.v.dumps()))
        self.assertEqual(fishing.board(again), fishing.board(self.v))

    def test_the_right_bait(self):
        for kind, fish in words.FISH.items():
            self.assertLessEqual(set(fish["bait"]), set(words.BAIT))
            wrong = next(b for b in words.BAIT if b not in fish["bait"])
            self.assertGreater(fishing.chances(self.v, fish["bait"][0])[kind], 3 * fishing.chances(self.v, wrong)[kind])

    def test_what_somebody_who_knew_would_say(self):
        """The bait that they tell you is one that the fish really does like, and it's the fish that's there."""
        for kind, fish in words.FISH.items():
            self.assertTrue(any({"bread": "bread", "worm": "worm", "maggots": "maggots", "cheese": "cheese"}[b] in fishing.TIPS[kind].lower() for b in fish["bait"]), kind)
        before = self.v.dumps()
        for day in range(2):
            for _ in range(8):
                self.v.run(180)
                seen, said = fishing.about(self.v), fishing.tip(self.v)
                self.assertEqual(len([k for k in seen if k != "bishop"]), fishing.SHADOWS)
                self.assertIn(said["says"], [fishing.TIPS[k] for k in seen])
                self.assertEqual(said["here"], self.v.people[said["id"]].place == "bridge")
        self.assertNotEqual(self.v.dumps(), before)
        self.v = Village.from_dict(json.loads(before))
        self.v.run((21 * 60 - self.v.minute) % DAY)
        self.assertEqual(fishing.tip(self.v)["says"], fishing.TIPS["bishop"])          # it's December, and it's dark
        self.catch("bishop", 500)
        self.assertNotEqual(fishing.tip(self.v)["says"], fishing.TIPS["bishop"])

    def test_it_changes_nothing_else(self):
        state = self.v.rng.getstate()
        for bait in words.BAIT:
            fishing.cast(self.v, bait)
        self.catch("boot")
        self.assertEqual(self.v.rng.getstate(), state)


class WorthDoing(unittest.TestCase):
    def pages(self, v):
        found = today.suggestions(v)
        self.assertLessEqual(len(found), today.ENOUGH)
        for thing in found:
            self.assertTrue(thing["text"].endswith("."), thing)
            self.assertNotIn("{", thing["text"])
        return [thing["page"] for thing in found]

    def test_all_the_year_round(self):
        v = Village(5, date(2026, 10, 25))
        seen = set()
        for _ in range(75 * 4):
            seen |= set(self.pages(v))
            v.run(DAY // 4)
        self.assertLessEqual({"churchyard", "council", "allotments", "presents", "panto"}, seen)

    def test_something_different_tomorrow(self):
        v, lately = Village(5, date(2026, 6, 10), warm_up=2), []
        web = Path(server.__file__).parent / "web"
        opens = next(line for line in (web / "app.js").read_text(encoding="utf-8").split("\n") if line.startswith("const suggestedPages = () => ({"))
        board = (web / "board.js").read_text(encoding="utf-8")
        for _, _, page in today.ANY_DAY:
            self.assertTrue(re.search(rf"[ ,]{page}: ", opens) or f'["{page}", ' in board, page)        # each of them has to lead somewhere
        for _ in range(8):
            found = self.pages(v)
            self.assertEqual(len(set(found)), len(found))
            lately.append(found[-1])
            v.run(DAY)
        self.assertGreaterEqual(len(set(lately)), 6)

    def test_looking_changes_nothing(self):
        v = Village(5, date(2026, 12, 20), warm_up=2)
        before = v.dumps()
        self.pages(v)
        self.assertEqual(v.dumps(), before)

    def test_what_is_done_drops_off(self):
        v = Village(5, date(2026, 6, 10), warm_up=2)
        v.plots["plots"][allotments.YOURS]["pests"] = True
        self.assertIn("allotments", self.pages(v))
        allotments.act(v, "pests", {})
        self.assertNotIn("allotments", self.pages(v))


class TheWeatherBlanket(unittest.TestCase):
    def test_a_row_a_day(self):
        v = Village(5, date(2026, 12, 20))
        v.run(14 * DAY)
        before = v.dumps()
        shown = annual.blankets(v)
        self.assertEqual(v.dumps(), before)
        self.assertEqual([one["year"] for one in shown["years"]], [2027, 2026])
        new, old = shown["years"]
        self.assertEqual([row["n"] for row in new["rows"]], [1, 2])
        self.assertEqual([row["n"] for row in old["rows"]], list(range(339, 366)))        # from the 5th of December
        self.assertEqual(sum(row["sky"] == "s" for row in old["rows"]), v.annuals[0]["snow"])
        self.assertEqual(max(row["t"] for row in old["rows"]), v.annuals[0]["hot"][0])
        self.assertTrue(any(row["head"] for row in old["rows"]))
        self.assertTrue(all(row["sky"] in ("", "r", "s", "f") for row in old["rows"]))
        self.assertEqual(annual.blankets(Village.from_dict(json.loads(before))), shown)
        self.assertEqual(annual._short("Mr. Bun fell in. He was dry by six. " + "And so on. " * 20).count("And so on."), 8)
        self.assertEqual(annual._short("One. Two."), "One. Two.")
        if shown["knitter"]:
            self.assertEqual(v.people[shown["knitter"]["id"]].hobby, "knitting")

    def test_a_village_from_before_there_was_one(self):
        v = Village(5, date(2026, 12, 20), warm_up=3)
        del v.year["rows"]
        self.assertEqual(annual.blankets(v)["years"], [dict(year=2026, rows=[])])
        annual.review(v)
        v.run(2 * DAY)
        self.assertEqual(len(annual.blankets(v)["years"][0]["rows"]), 2)
        v.annuals.append({"year": 2025})
        self.assertEqual(len(annual.blankets(v)["years"]), 1)


class ReviewOfTheYear(unittest.TestCase):
    def test_new_year(self):
        v = Village(5, date(2026, 12, 20))
        self.assertEqual(annual.shelf(v)["now"]["days"], 15)
        v.run(14 * DAY)
        shelf = json.loads(json.dumps(annual.shelf(v)))
        self.assertEqual([r["year"] for r in shelf["old"]], [2026])
        old, new = shelf["old"][0], shelf["now"]
        self.assertEqual((old["since"], old["until"], new["since"], new["days"]), ("5 December", "31 December", "1 January", 2))
        self.assertLessEqual(old["cold"][0], old["hot"][0])
        self.assertTrue(any("out of five" in h for h in old["honours"]))
        winners = [p["id"] for p in old["prizes"]]
        self.assertEqual(len(winners), len(set(winners)))
        self.assertGreater(len(winners), 3)
        self.assertEqual(sum(l["kind"] == "annual" for l in v.chronicle), 1)

    def test_where_it_all_happened(self):
        v = Village(8, date(2026, 12, 1), warm_up=2)
        v.run(40 * DAY)
        old, now = v.annuals[-1], annual.review(v)
        for review in (old, now):
            for f in review["figures"]:
                self.assertTrue(0 < len(f["lines"]) <= min(f["n"], annual.OLD if review is old else annual.MOST))
                if f["kind"] != "wedding":
                    self.assertLessEqual(len(f["spots"]) // 2, f["n"])
                for x, y in zip(f["spots"][::2], f["spots"][1::2]):
                    self.assertIsNotNone(v.map.get(x, y))
        mishaps = next(f for f in old["figures"] if f["kind"] == "incident")
        self.assertEqual(len(mishaps["spots"]) // 2, mishaps["n"])
        self.assertTrue(mishaps["place"][1] > 1 and mishaps["who"][1])
        before = v.dumps()
        annual.shelf(v)
        self.assertEqual(v.dumps(), before)
        for key in ("lines", "spots", "places", "whose"):                       # a village from before there was a map
            del v.year[key]
        v = Village.from_dict(json.loads(v.dumps()))
        for f in annual.review(v)["figures"]:
            self.assertEqual((f["spots"], f["place"], f["who"]), ([], None, None))
        v.run(3 * DAY)
        self.assertTrue(any(f["spots"] for f in annual.review(v)["figures"]))

    def test_nobody_wins_for_being_at_work(self):
        v = Village(5, date(2026, 6, 1), warm_up=8)
        landlord = next(p for p in v.living() if p.job == "landlord")
        shopkeeper = next(p for p in v.living() if p.job == "shopkeeper")
        self.assertNotIn(landlord.id, v.year["hours"].get("pub", {}))
        self.assertNotIn(shopkeeper.id, v.year["hours"].get("shop", {}))

    def test_a_very_new_village(self):
        v = Village(5, date(2027, 1, 1), warm_up=2)
        self.assertEqual(v.annuals, [])
        self.assertEqual(annual.review(v)["year"], 2027)


class ListeningIn(unittest.TestCase):
    def test_everything_said_makes_sense(self):
        for seed, day in ((5, date(2026, 12, 21)), (6, date(2026, 6, 1))):
            v, slips, kinds = Village(seed, day), 0, set()
            for _ in range(72):
                v.run(20)
                if not v.overheard:
                    continue
                for c in v.overheard[-6:]:
                    chat = chatter.repeat(v, c)
                    self.assertEqual(chat, chatter.repeat(v, c))          # it is the same however often you listen
                    self.assertGreaterEqual(len(chat["lines"]), 2)
                    for who, line in chat["lines"]:
                        self.assertIn(who, (c["a"], c["b"]))
                        self.assertNotRegex(line, r"[{}]")
                    slips += len(chat["slips"])
                    kinds |= {bool(c["told"])}
            self.assertEqual(kinds, {True, False})
            self.assertGreater(slips, 0)

    def test_listening_changes_nothing(self):
        saved = Village(5, WINTER, 3).dumps()
        a, b = (Village.from_dict(json.loads(saved)) for _ in range(2))
        for _ in range(40):
            a.run(30)
            b.run(30)
            chatter.listen(a)
        self.assertEqual(a.dumps(), b.dumps())

    def test_nobody_is_talking(self):
        v = Village(5, WINTER, 1)
        v.overheard = []
        self.assertEqual(chatter.listen(v), dict(chat=None, others=[]))


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.save = Path(cls.folder.name) / "village.json"
        cls.keeper = Keeper(cls.save, seed=5, day=date(2026, 5, 11))   # a Monday in May: on Christmas Day nobody is at work
        cls.server = open_server(cls.keeper, 18642)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.folder.cleanup()

    def ask(self, path, body=None, **headers):
        if body is not None:
            headers.setdefault("Content-Type", "application/json")
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{self.server.server_port}{path}", data, headers)
        try:
            with urllib.request.urlopen(request) as reply:
                return reply.status, reply.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read()

    def test_every_page_answers(self):
        for path in ["/", "/app.js", "/api/world", "/api/state", "/api/people", "/api/person?id=p1",
                     "/api/gossip", "/api/paper", "/api/case", "/api/welcome",
                     "/api/program", "/api/keepsafe", "/api/catwatch", "/api/haircut", "/api/waitingroom", "/api/babysitting", "/api/tug", "/api/footprints", "/api/hopscotch", "/api/charades", "/api/rumour", "/api/winking", "/api/nextdoor", "/api/bedtime", "/api/stroll", "/api/crossed", "/api/shoes", "/api/napkins", "/api/pinball", "/api/birthdays", "/api/teamsheet", "/api/above", "/api/comic", "/api/comic?id=p7", "/api/comic?id=nobody", "/api/between?a=p1&b=p2", "/api/between", "/api/snakes", "/api/introduce", "/api/alike", "/api/alike?answers=0123012301", "/api/alike?answers=zz", "/api/theircard?id=p1", "/api/theircard?id=nobody&go=x", "/api/beetle", "/api/neighbour", "/api/lives", "/api/lives?id=p1", "/api/lives?id=nobody", "/api/thoughts", "/api/thought?id=p1", "/api/thought?id=nobody", "/api/topiary", "/api/blanket", "/api/limericks", "/api/draughts", "/api/surprise", "/api/snowglobe", "/api/gobetween", "/api/lostproperty", "/api/lardycake", "/api/nicknames", "/api/ferry", "/api/tangram", "/api/auction", "/api/kaleidoscope", "/api/ghostwalk", "/api/bingo", "/api/aeroplane", "/api/foldedpaper", "/api/wordsearch", "/api/flickbook", "/api/modelvillage", "/api/clocks", "/api/hideseek", "/api/schoolphoto", "/api/owls", "/api/birdtable", "/api/benches", "/api/marbles", "/api/library", "/api/library?key=soup", "/api/ancestors", "/api/roast", "/api/poster", "/api/barndance", "/api/locks", "/api/sampler", "/api/problems", "/api/handbells", "/api/quilt", "/api/balloon", "/api/bowls", "/api/carpark", "/api/detector", "/api/fences", "/api/camera", "/api/onfoot", "/api/papercraft", "/api/basic", "/api/adventure", "/api/foxgeese", "/api/conjuror", "/api/paperround", "/api/robot", "/api/maze", "/api/swaps", "/api/pottery", "/api/golf", "/api/villagesign", "/api/training", "/api/patience", "/api/dresser", "/api/pulpit", "/api/hours", "/api/batting", "/api/passage", "/api/skittles", "/api/flags", "/api/window", "/api/update", "/api/firstfoot", "/api/morris", "/api/milk", "/api/conkers", "/api/garden", "/api/guessing", "/api/spy", "/api/snails", "/api/forecast", "/api/resolutions", "/api/bees", "/api/company", "/api/cottage", "/api/exchange", "/api/marking", "/api/hapenny", "/api/tin", "/api/families", "/api/mole", "/api/dreams", "/api/valentines", "/api/lambs", "/api/nap", "/api/chorus", "/api/sweeping", "/api/ride", "/api/rainbow", "/api/traffic", "/api/washing", "/api/sticks", "/api/scrapbook", "/api/railway", "/api/knitting", "/api/households", "/api/fog", "/api/leaks", "/api/kite", "/api/favours", "/api/seaside", "/api/tune", "/api/raft", "/api/beast", "/api/darts", "/api/sheep", "/api/desk", "/api/walling", "/api/asking", "/api/yearahead", "/api/straw", "/api/bounds", "/api/jumble", "/api/sportsday", "/api/flood", "/api/treasure", "/api/bakeoff", "/api/pig", "/api/powercut", "/api/bestkept", "/api/breakfast", "/api/crib", "/api/drawing", "/api/concert", "/api/callers", "/api/band", "/api/horoscope", "/api/supper", "/api/stars", "/api/chart", "/api/register", "/api/bonds", "/api/league", "/api/notebook", "/api/stranger", "/api/presents", "/api/churchyard", "/api/others", "/api/you", "/api/quiz", "/api/sayable?id=p1", "/api/why?id=p1", "/api/visits", "/api/panto", "/api/allotments", "/api/listen", "/api/cats", "/api/council", "/api/fishing", "/api/wireless", "/api/wireless?tape=0", "/api/today", "/api/dominoes", "/api/letters", "/api/snowman", "/api/skating", "/api/fete", "/api/eggs", "/api/pancakes", "/api/diaries", "/api/jigsaw", "/api/museum", "/api/bells", "/api/football", "/api/wassail", "/api/counter", "/api/marsh", "/api/hopes", "/api/album", "/api/bonfire", "/api/maypole", "/api/crossword", "/api/annual", "/api/listen?place=pub"]:
            self.assertEqual(self.ask(path)[0], 200, path)

    def test_a_copy_of_the_village(self):
        status, reply = self.ask("/api/keepsafe", dict(do="copy"))
        copied = json.loads(reply)
        self.assertEqual((status, copied["ok"]), (200, True))
        got = json.loads(self.ask("/api/keepsafe", dict(do="look", text=copied["text"]))[1])
        self.assertEqual((got["ok"], got["about"]["name"]), (True, self.keeper.village.names["village"]))
        self.assertFalse(json.loads(self.ask("/api/keepsafe", dict(do="open", text="{}"))[1])["ok"])
        self.assertEqual(self.ask("/api/keepsafe", dict(do="burn"))[0], 400)

    def test_nothing_comes_from_outside(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.server.server_port}/") as reply:
            self.assertIn("default-src 'self'", reply.headers["Content-Security-Policy"])

    def test_nonsense_is_refused_politely(self):
        self.assertEqual(self.ask("/api/person?id=nobody")[0], 400)
        self.assertEqual(self.ask("/api/teapot")[0], 404)
        self.assertEqual(self.ask("/../server.py")[0], 404)
        self.assertEqual(self.ask("/api/state", Host="evil.example")[0], 403)
        self.assertEqual(self.ask("/api/speed", {"speed": 2}, **{"Content-Type": "text/plain"})[0], 403)

    def test_everybody_has_a_reason(self):
        village = self.keeper.village
        village.run(DAY)
        rules = set()
        for hour in (3, 11, 16):
            village.run((hour * 60 - village.minute) % DAY)
            for p in village.living():
                why = json.loads(self.ask(f"/api/why?id={p.id}")[1])
                rules.add(why["rule"])
                if why["options"]:
                    self.assertAlmostEqual(sum(n for _, n in why["options"]), 100, delta=2)
        self.assertTrue({"bed", "work", "free"} <= rules, rules)

    def test_travelling_by_post(self):
        self.assertFalse(json.loads(self.ask("/api/travel", {"code": "[slumber:oops]"})[1])["ok"])
        self.assertEqual(self.ask("/api/travel", {"id": "nobody"})[0], 400)
        who = json.loads(self.ask("/api/visits")[1])["travellers"][0]["id"]
        self.assertTrue(json.loads(self.ask("/api/travel", {"id": who})[1])["ok"])
        away = json.loads(self.ask("/api/visits")[1])["sent"][0]
        self.assertTrue(json.loads(self.ask("/api/travel", {"home": away["key"]})[1])["ok"])

    def test_the_culprit_is_not_given_away(self):
        while not mystery.open_case(self.keeper.village):
            self.keeper.village.run(DAY)
        self.assertNotIn(b"culprit", self.ask("/api/case")[1])

    def test_the_village_catches_up_after_a_night_away(self):
        self.keeper.save()
        data = json.loads(self.save.read_text(encoding="utf-8"))
        data["saved_at"] = time.time() - 8 * 3600
        other = Path(self.folder.name) / "slept.json"
        other.write_text(json.dumps(data), encoding="utf-8")
        keeper = Keeper(other)
        gone = keeper.village.minute - data["village"]["minute"]
        self.assertAlmostEqual(gone / DAY, 8, delta=0.1)
        self.assertTrue(keeper.away["lines"])

    def test_a_spoilt_save_is_put_aside(self):
        spoilt = Path(self.folder.name) / "spoilt.json"
        spoilt.write_text("{not json")
        self.assertTrue(Keeper(spoilt, seed=5, day=date(2026, 5, 11)).village.living())
        self.assertTrue(list(Path(self.folder.name).glob("spoilt.*.old.json")))

    def test_saving_from_two_places_at_once(self):
        """The clock saves every so often, and so does anything important. They mustn't trip over each other."""
        with tempfile.TemporaryDirectory() as folder:
            keeper, wrong = Keeper(Path(folder) / "village.json", seed=5, day=date(2026, 5, 11)), []

            def often():
                try:
                    for _ in range(12):
                        keeper.save()
                except OSError as problem:
                    wrong.append(problem)
            busy = [threading.Thread(target=often) for _ in range(4)]
            for thread in busy:
                thread.start()
            for thread in busy:
                thread.join()
            self.assertEqual(wrong, [])
            self.assertEqual(json.loads((Path(folder) / "village.json").read_text(encoding="utf-8"))["village"]["seed"], 5)

    def test_a_spare_is_kept_and_used(self):
        with tempfile.TemporaryDirectory() as folder:
            save, spares = Path(folder) / "village.json", [Path(folder) / f"village-spare-{n}.json" for n in (1, 2, 3)]
            keeper = Keeper(save, seed=5, day=date(2026, 5, 11))
            self.assertEqual(spares[0].read_bytes(), save.read_bytes())
            for n in range(4):                                                   # one a day, and three at most
                keeper.village.run(60)
                keeper.save()
                self.assertNotEqual(spares[0].read_bytes(), save.read_bytes())
                os.utime(spares[0], (time.time() - 90000,) * 2)
                keeper.save()
                self.assertEqual(spares[0].read_bytes(), save.read_bytes())
            self.assertTrue(all(spare.exists() for spare in spares))
            self.assertEqual(len(list(Path(folder).iterdir())), 4)
            minute, name = keeper.village.minute, keeper.village.names["village"]
            for spoilt, wrong in enumerate(("", "[]", json.dumps(dict(saved_at=1, village=[])), "{" * 5000, "\0" * 500)):
                save.write_text(wrong)
                if spoilt == 1:
                    spares[0].write_text(wrong)                                  # and then it's the turn of the one before
                with contextlib.redirect_stdout(io.StringIO()) as said:
                    again = Keeper(save)
                self.assertEqual(again.village.names["village"], name)
                self.assertLessEqual(abs(again.village.minute - minute), 65)
                self.assertTrue(again.away["mended"])
                self.assertIn("spare copy", said.getvalue())
                if spoilt == 1:
                    os.utime(spares[0], (time.time() - 90000,) * 2)
                again.save()
            again.found_village(seed=9, day=date(2026, 5, 11))                   # the spares are never of somewhere else
            self.assertEqual([spare.exists() for spare in spares], [True, False, False])
            again.go_back("put-away-1.json")
            self.assertEqual(json.loads(spares[0].read_text())["village"]["names"]["village"], name)
            for file in (save, *spares):
                file.write_text("nonsense")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(Keeper(save, seed=5, day=date(2026, 5, 11)).away["fresh"])
            self.assertEqual(sum(file.read_text() == "nonsense" for file in Path(folder).glob("*.old.json")), 4)

    def test_a_full_disk(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as said:
            keeper = Keeper(Path(folder) / "village.json", seed=5, day=date(2026, 5, 11))
            before = keeper.save_file.read_bytes()
            with mock.patch("os.fsync", side_effect=OSError("no space left")):
                keeper._try_to_save()
                keeper._try_to_save()
            self.assertEqual(said.getvalue().count("no space left"), 1)
            self.assertEqual(keeper.save_file.read_bytes(), before)
            self.assertTrue(server.state(keeper, {})["unsaved"])
            keeper._try_to_save()
            self.assertFalse(server.state(keeper, {})["unsaved"])


if __name__ == "__main__":
    unittest.main()
