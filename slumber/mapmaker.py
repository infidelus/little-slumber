"""
Draws the village map: river, roads, green, buildings, trees and footpaths.

The map is a grid of single characters, so you can print it and read it:

    .  grass        #  road         ,  footpath      ~  water
    =  bridge       g  the green    T  trees         f  ploughed field
    a  allotments   B  building     ^  flower garden
"""
import heapq
import math

WIDTH, HEIGHT = 76, 46

# How tiring each sort of ground is to walk on. Anything missing cannot be walked on.
WALK_COST = {"#": 1.0, "=": 1.0, ",": 1.05, "g": 1.7, ".": 2.0, "^": 4.0, "a": 2.2, "f": 2.8, "T": 3.6}

NEIGHBOURS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


# Walking directions depend on nothing but the ground, so a village that is opened again can use
# the ones worked out last time. Only the last few villages are remembered.
_KNOWN = {}
REMEMBER = 4


class VillageMap:
    def __init__(self, rng, names):
        self.rng = rng
        self.grid = [["."] * WIDTH for _ in range(HEIGHT)]
        self.places = {}          # id -> dictionary describing the place
        self._fields = {}         # remembered walking directions, one set per destination
        self._to_road = None
        self._build(names)
        self._ways = {}           # what it costs to step off each square, on to each of the squares next to it
        for y in range(HEIGHT):
            for x in range(WIDTH):
                near = [(x + dx, y + dy) for dx, dy in NEIGHBOURS]
                self._ways[x, y] = [(there, WALK_COST[self.get(*there)]) for there in near if self.get(*there) in WALK_COST]
        ground = "".join(self.rows())
        while len(_KNOWN) >= REMEMBER and ground not in _KNOWN:
            del _KNOWN[next(iter(_KNOWN))]
        self._fields = _KNOWN.setdefault(ground, self._fields)

    # -- small helpers ------------------------------------------------------
    def get(self, x, y):
        return self.grid[y][x] if 0 <= x < WIDTH and 0 <= y < HEIGHT else None

    def put(self, x, y, char):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            self.grid[y][x] = char

    def rows(self):
        return ["".join(row) for row in self.grid]

    # -- building the village -----------------------------------------------
    def _build(self, names):
        rng = self.rng
        phase = rng.uniform(0, 6)
        self.road_y = [round(22 + 1.8 * math.sin(x / 11 + phase)) for x in range(WIDTH)]
        self.river_x = [round(56 + 3.2 * math.sin(y / 8 + phase * 2)) for y in range(HEIGHT)]
        west, east = 13 + rng.randint(-1, 1), 40 + rng.randint(-1, 1)
        self.lanes = [west, east]

        for y in range(HEIGHT):
            for dx in range(3):
                self.put(self.river_x[y] + dx, y, "~")
        for x in range(WIDTH):
            self._road(x, self.road_y[x])
            if x and self.road_y[x] != self.road_y[x - 1]:
                self._road(x, self.road_y[x - 1])
        for lane in (west, east):
            for y in range(5, HEIGHT - 4):
                self._road(lane, y)
        # A back lane joins the two at the bottom of the village.
        self.back_y = 37
        for x in range(west, east + 1):
            self._road(x, self.back_y)

        # The green, with its pond.
        cx, cy = 27, 28
        for y in range(HEIGHT):
            for x in range(WIDTH):
                if ((x - cx) / 9.5) ** 2 + ((y - cy) / 4.6) ** 2 < 1 and self.get(x, y) == ".":
                    self.put(x, y, "g")
        px, py = cx + rng.choice([-4, 4]), cy + 1
        for y in range(py - 3, py + 4):
            for x in range(px - 4, px + 5):
                if ((x - px) / 3.2) ** 2 + ((y - py) / 1.7) ** 2 < 1:
                    self.put(x, y, "~")
        self._outdoor("green", "the green", cx + (2 if px < cx else -2), cy - 1, 4)
        self._outdoor("pond", "the duck pond", px, py + 2, 2)

        # Fields and allotments. The farm lies across the river.
        for x0, y0, w, h, char in [(64, 4, 10, 11, "f"), (64, 30, 10, 11, "f"), (2, 36, 9, 7, "f"),
                                   (43, 32, 8, 7, "a")]:
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    if self.get(x, y) == ".":
                        self.put(x, y, char)
        self._outdoor("field", "Far Field", 66, 32, 3)
        self._outdoor("allotments", "the allotments", 46, 35, 3)

        # Woods, thickest in the corners.
        for y in range(HEIGHT):
            for x in range(WIDTH):
                near = min(math.hypot(x - 3, y - 3), math.hypot(x - 22, y - HEIGHT - 2) * 1.0,
                           math.hypot(x - 50, y - 1) * 1.15)
                wobble = math.sin(x * 1.3 + phase) + math.cos(y * 1.7 - phase)
                if self.get(x, y) == "." and near < 8.5 + wobble:
                    self.put(x, y, "T")
        self._outdoor("wood", "Snoring Wood", 6, 8, 3)
        for x in range(WIDTH):
            y = self.road_y[x]
            if self.get(x, y) == "=":
                self._outdoor("bridge", "the bridge", x, y, 1)
                break

        # The important buildings first, then as many cottages as will fit.
        for kind, name, w, h, wx, wy in [
            ("church", names["church"], 7, 4, 27, 13), ("pub", names["pub"], 5, 3, 35, 18),
            ("shop", "the village shop", 4, 3, 19, 18), ("bakery", "the bakery", 4, 3, 44, 18),
            ("school", "the school", 6, 3, 18, 12), ("hall", "the village hall", 6, 3, 34, 12),
            ("surgery", "the surgery", 4, 3, 9, 18), ("farm", "Hollow Farm", 6, 4, 67, 18),
        ]:
            self._building(kind, kind, name, w, h, wx, wy)
        self._outdoor("churchyard", "the churchyard", self.places["church"]["x"] - 2,
                      self.places["church"]["y"] + 2, 1)
        cottage_names = names["cottages"]
        for i, name in enumerate(cottage_names):
            if not self._building(f"home{i}", "home", name, 3, 3, None, None):
                break
        self._outlying_trees()

    def _road(self, x, y):
        self.put(x, y, "=" if self.get(x, y) in ("~", "=") else "#")

    def _outdoor(self, key, name, x, y, radius):
        self.places[key] = dict(id=key, kind=key, name=name, x=x, y=y, w=0, h=0,
                                door=[x, y], radius=radius, outdoors=True)

    def _building(self, key, kind, name, w, h, wx, wy):
        """Find the best free plot for a building, put it up, and lay a path to its door."""
        best, best_score, rows = None, 1e9, self.rows()
        if self._to_road is None:
            self._to_road = self._distances_to_road()      # the roads are all laid before anything is built
        for y in range(3, HEIGHT - h - 3):
            for x in range(2, WIDTH - w - 2):
                if not self._plot_is_free(rows, x, y, w, h):
                    continue
                door_x, door_y = x + w // 2, y + h
                road = self._to_road.get((door_x, door_y), 9)
                if wx is None:
                    if road > 5 or x > 53:
                        continue
                    score = road + abs(x - 27) * 0.05 + self.rng.random() * 7
                else:
                    score = math.hypot(x + w / 2 - wx, y + h / 2 - wy) + road * 0.4
                if score < best_score:
                    best, best_score = (x, y), score
        if best is None:
            return False
        x, y = best
        for by in range(y, y + h):
            for bx in range(x, x + w):
                self.put(bx, by, "B")
        door = [x + w // 2, y + h]
        for gx in range(x, x + w):
            if kind == "home" and gx != door[0] and self.get(gx, y + h) == ".":
                self.put(gx, y + h, "^")
        self.places[key] = dict(id=key, kind=kind, name=name, x=x, y=y, w=w, h=h, door=door,
                                radius=0, outdoors=False, style=self.rng.randrange(1000))
        self._lay_path(door)
        return True

    @staticmethod
    def _plot_is_free(rows, x, y, w, h):
        """Whether there is room for a building, with a little to spare. The strip in front of the door may touch a road or a path."""
        for cy in range(y + h + 1, y - 3, -1):
            if rows[cy][x - 1:x + w + 1].strip(".T#," if cy >= y + h else ".T"):
                return False
        return True

    def _distances_to_road(self):
        """How far every square is from a road, up to nine, found by spreading outwards from all of the roads at once."""
        far = {(x, y): 0 for y in range(HEIGHT) for x in range(WIDTH) if self.grid[y][x] == "#"}
        edge = list(far)
        for steps in range(1, 9):
            beyond = []
            for x, y in edge:
                for there in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if there not in far and 0 <= there[0] < WIDTH and 0 <= there[1] < HEIGHT:
                        far[there] = steps
                        beyond.append(there)
            edge = beyond
        return far

    def _lay_path(self, start):
        """Search outwards from a door until we meet a road, then pave the way back."""
        start = tuple(start)
        queue, came, cost = [(0, start)], {start: None}, {start: 0}
        while queue:
            spent, here = heapq.heappop(queue)
            if self.get(*here) == "#":
                while here:
                    if self.get(*here) in (".", "T", "^", "g"):
                        self.put(here[0], here[1], ",")
                    here = came[here]
                return
            for dx, dy in NEIGHBOURS:
                there = (here[0] + dx, here[1] + dy)
                step = WALK_COST.get(self.get(*there))
                if step and spent + step < cost.get(there, 1e9):
                    cost[there] = spent + step
                    came[there] = here
                    heapq.heappush(queue, (spent + step, there))

    def _outlying_trees(self):
        for _ in range(90):
            x, y = self.rng.randrange(WIDTH), self.rng.randrange(HEIGHT)
            around = [self.get(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
            yard = self.places["churchyard"]
            clear = abs(x - yard["x"]) > 4 or abs(y - yard["y"]) > 4      # no trees among the graves
            if clear and all(c in (".", "T", None) for c in around):
                self.put(x, y, "T")

    # -- finding the way ----------------------------------------------------
    def directions_to(self, target):
        """
        Work out the next step towards `target` from everywhere on the map.

        We search outwards from the destination once and remember the answer, so
        forty villagers walking to the pub cost no more than one.
        """
        target = tuple(target)
        if target not in self._fields:
            next_step, cost = {target: target}, {target: 0}
            queue = [(0, target)]
            while queue:
                spent, here = heapq.heappop(queue)
                if spent > cost[here]:
                    continue
                for there, step in self._ways[here]:
                    so_far = spent + step
                    if so_far < cost.get(there, 1e9):
                        cost[there] = so_far
                        next_step[there] = here
                        heapq.heappush(queue, (so_far, there))
            self._fields[target] = next_step
        return self._fields[target]

    def spot_in(self, place, rng):
        """A sensible place to stand: the door of a building, or somewhere on the grass."""
        if not place["outdoors"]:
            return tuple(place["door"])
        door = tuple(place["door"])
        reachable = self.directions_to(self.places["pub"]["door"])
        for _ in range(30):
            r = place["radius"]
            spot = (door[0] + rng.randint(-r, r), door[1] + rng.randint(-r, r))
            if spot in reachable:
                return spot
        return min(reachable, key=lambda c: abs(c[0] - door[0]) + abs(c[1] - door[1]))
