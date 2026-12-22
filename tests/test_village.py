"""
Checks that the village behaves itself. Run them with:

    python3 -m unittest
"""
import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

from slumber import almanac, gossip, mystery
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


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.save = Path(cls.folder.name) / "village.json"
        cls.keeper = Keeper(cls.save, seed=5)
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
                     "/api/gossip", "/api/paper", "/api/case", "/api/welcome"]:
            self.assertEqual(self.ask(path)[0], 200, path)

    def test_nonsense_is_refused_politely(self):
        self.assertEqual(self.ask("/api/person?id=nobody")[0], 400)
        self.assertEqual(self.ask("/api/teapot")[0], 404)
        self.assertEqual(self.ask("/../server.py")[0], 404)
        self.assertEqual(self.ask("/api/state", Host="evil.example")[0], 403)
        self.assertEqual(self.ask("/api/speed", {"speed": 2}, **{"Content-Type": "text/plain"})[0], 403)

    def test_the_culprit_is_not_given_away(self):
        while not mystery.open_case(self.keeper.village):
            self.keeper.village.run(DAY)
        self.assertNotIn(b"culprit", self.ask("/api/case")[1])

    def test_the_village_catches_up_after_a_night_away(self):
        self.keeper.save()
        data = json.loads(self.save.read_text())
        data["saved_at"] = time.time() - 8 * 3600
        other = Path(self.folder.name) / "slept.json"
        other.write_text(json.dumps(data))
        keeper = Keeper(other)
        gone = keeper.village.minute - data["village"]["minute"]
        self.assertAlmostEqual(gone / DAY, 8, delta=0.1)
        self.assertTrue(keeper.away["lines"])

    def test_a_spoilt_save_is_put_aside(self):
        spoilt = Path(self.folder.name) / "spoilt.json"
        spoilt.write_text("{not json")
        self.assertTrue(Keeper(spoilt, seed=5).village.living())
        self.assertTrue(list(Path(self.folder.name).glob("spoilt.*.old.json")))


if __name__ == "__main__":
    unittest.main()
