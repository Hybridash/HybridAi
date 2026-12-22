"""Snow Roll: an original snowball-rolling game, made for HybridAi Day 64.

Rules (a game, not a physics paper):
  A yard of 20 x 12 squares, each 50 cm across. Every square starts with loose snow: 3-6 cm everywhere,
  plus 3 wind drifts that pile up to about +14 cm more, and about 15% of squares melted bare by the sun.
  1 cm of snow on a square = 0.4 kg (0.25 m2 x 1 cm x 160 kg/m3).
  You start in the middle of the left edge with a 2 kg snowball and have 8 minutes (480 s).
  Each move rolls the ball one square (up, down, left or right) and it picks up ALL the snow on that
  square. Once the ball is 50 cm wide or more (packed snow 400 kg/m3, about 26 kg) it also picks up the
  two squares beside its path, and from 100 cm (about 209 kg) the next two out as well.
  A heavy ball is slow to push: a move takes 2 s x (1 + kg / 40).
  When the next move would run past 8 minutes, the game ends. Score = kg of snow in the ball.

The yard is made from the seed, so every bot rolls the very same 1,000 yards. A bot's own coin flips
come from a separate generator.

Bots (fixed before running, not tuned afterwards):
  random    rolls to a random square next to it
  rows      mows the yard like a lawn: across, down one row, back
  greedy    rolls to whichever next square would pick up the most snow right now (ties: random)
  deepest   heads for the single deepest square left in the yard, then the next deepest, and so on
  wide      mows like rows, but moves down as many rows as the ball is wide (1, 3 or 5)

usage: python3 games/snow_roll.py [yards] [seed]
"""
import sys, math, random

COLS, ROWS = 20, 12
KG_PER_CM = 0.4
START_KG, LIMIT = 2.0, 480.0
BOTS = ["random", "rows", "greedy", "deepest", "wide"]
NAMES = {"random": "Random", "rows": "Rows", "greedy": "Greedy", "deepest": "Deepest first", "wide": "Wide rows"}


def make_yard(rng):
    depth = [[rng.uniform(3, 6) for _ in range(COLS)] for _ in range(ROWS)]
    for _ in range(3):
        cx, cy = rng.uniform(0, COLS - 1), rng.uniform(0, ROWS - 1)
        sx, sy, h = rng.uniform(1.5, 4), rng.uniform(1, 2.5), rng.uniform(8, 14)
        for r in range(ROWS):
            for c in range(COLS):
                depth[r][c] += h * math.exp(-((c - cx) ** 2 / (2 * sx * sx) + (r - cy) ** 2 / (2 * sy * sy)))
    for r in range(ROWS):
        for c in range(COLS):
            if rng.random() < 0.15:
                depth[r][c] = 0.0
    return depth


def width(kg):
    """Squares the ball picks up across its path: 1, 3 or 5."""
    diam = (6 * (kg / 400.0) / math.pi) ** (1 / 3)
    return 1 if diam < 0.5 else (3 if diam < 1.0 else 5)


def diameter_cm(kg):
    return 100 * (6 * (kg / 400.0) / math.pi) ** (1 / 3)


def strip(pos, nxt, w):
    """Squares picked up when rolling from pos onto nxt with a ball w squares wide."""
    (r, c), (nr, nc) = pos, nxt
    half = w // 2
    out = []
    for k in range(-half, half + 1):
        rr, cc = (nr + k, nc) if nr == r else (nr, nc + k)
        if 0 <= rr < ROWS and 0 <= cc < COLS:
            out.append((rr, cc))
    return out


def moves(pos):
    r, c = pos
    return [(r + dr, c + dc) for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)) if 0 <= r + dr < ROWS and 0 <= c + dc < COLS]


def toward(pos, goal):
    r, c = pos
    if c != goal[1]:
        return (r, c + (1 if goal[1] > c else -1))
    return (r + (1 if goal[0] > r else -1), c)


class Mower:
    def __init__(self, wide):
        self.wide, self.dirc, self.dirr, self.left = wide, 1, 1, 0

    def step(self, pos, kg):
        r, c = pos
        if self.left > 0:  # still moving down to the next lane
            nr = r + self.dirr
            if 0 <= nr < ROWS:
                self.left -= 1
                return (nr, c)
            self.left = 0
        nc = c + self.dirc
        if 0 <= nc < COLS:
            return (r, nc)
        self.dirc = -self.dirc
        jump = width(kg) if self.wide else 1
        if not (0 <= r + self.dirr < ROWS):
            self.dirr = -self.dirr
        self.left = jump - 1
        return (r + self.dirr, c)


def play(bot, yard_seed, bot_seed=None, trace=False):
    yrng = random.Random(yard_seed)
    depth = make_yard(yrng)
    start_snow = sum(map(sum, depth))
    brng = random.Random(bot_seed if bot_seed is not None else yard_seed * 7 + 1)
    pos, kg, t = (ROWS // 2, 0), START_KG, 0.0
    depth[pos[0]][pos[1]] = 0.0
    mower = Mower(bot == "wide") if bot in ("rows", "wide") else None
    goal = None
    log = [(0.0, pos, kg, [])]
    while True:
        dt = 2.0 * (1 + kg / 40.0)
        if t + dt > LIMIT:
            break
        w = width(kg)
        if bot == "random":
            nxt = brng.choice(moves(pos))
        elif mower:
            nxt = mower.step(pos, kg)
        elif bot == "greedy":
            opts = [(sum(depth[a][b] for a, b in strip(pos, m, w)), brng.random(), m) for m in moves(pos)]
            nxt = max(opts)[2]
        elif bot == "deepest":
            if goal is None or depth[goal[0]][goal[1]] == 0:
                goal = max(((depth[r][c], -abs(r - pos[0]) - abs(c - pos[1]), (r, c)) for r in range(ROWS) for c in range(COLS)))[2]
            nxt = toward(pos, goal)
        got = []
        for a, b in strip(pos, nxt, w):
            if depth[a][b] > 0:
                got.append((a, b))
                kg += depth[a][b] * KG_PER_CM
                depth[a][b] = 0.0
        t += dt
        pos = nxt
        if trace:
            log.append((t, pos, kg, got))
    if trace:
        return kg, t, log, make_yard(random.Random(yard_seed)), start_snow
    return kg


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    res = {b: [play(b, seed * 100000 + i) for i in range(n)] for b in BOTS}
    for b in BOTS:
        v = sorted(res[b])
        print(f"{NAMES[b]:14s} avg {sum(v)/n:7.1f} kg  median {v[n//2]:6.1f}  min {v[0]:6.1f}  max {v[-1]:6.1f}  diam {diameter_cm(sum(v)/n):5.1f} cm")
    for a in BOTS:
        row = []
        for b in BOTS:
            if a != b:
                row.append(f"{b}:{sum(x > y for x, y in zip(res[a], res[b]))}")
        print(a, "beats", " ".join(row))
