"""Sub Hunt: an original hidden-fleet hunting game, made for HybridAi Day 62.

Rules:
  A 10 x 10 sea. 5 subs hide in it, lengths 5, 4, 3, 3 and 2, each lying in a straight line across or
  down. They never overlap (they may touch). The bot fires one shot a turn at a cell it hasn't tried
  and hears "miss", "hit", or "sunk" (when every cell of that sub is hit; it is told the sub's length).
  The game ends when all 5 subs are sunk (17 hit cells). Score = shots used (fewer is better, 17 is
  perfect, 100 is the worst possible).

The fleet comes from the seed, so every bot hunts the very same 1,000 fleets. A bot's own coin flips
come from a separate generator.

Bots (fixed before running, not tuned afterwards):
  random    fires at a random untried cell, every shot, and never reacts to a hit
  sweep     fires at every cell in reading order (row by row), never reacts to a hit
  hunter    fires at random until it hits, then tries the cells next to its unsunk hits
            (in the hit's line first once it has two hits in a row)
  checker   the same as hunter, but while searching it only fires at every other cell, like the dark
            squares of a checkerboard (every sub is at least 2 long, so it must cover one)
  heatmap   counts every way each sub that is still afloat could fit the sea, given every miss and
            sunk cell; with unsunk hits it only counts placements that cover them (weighted by how
            many). Fires at the cell with the highest count (ties at random)

usage: python3 games/sub_hunt.py [games] [seed]
"""
import sys, random

N = 10
FLEET = [5, 4, 3, 3, 2]
BOTS = ["random", "sweep", "hunter", "checker", "heatmap"]
NAMES = {"random": "Random shots", "sweep": "Row by row", "hunter": "Hunter",
         "checker": "Checkerboard", "heatmap": "Heat map"}


def make_fleet(rng):
    """List of subs, each a list of (r, c) cells."""
    while True:
        taken, subs = set(), []
        ok = True
        for L in FLEET:
            for _try in range(200):
                if rng.random() < 0.5:
                    r, c = rng.randrange(N), rng.randrange(N - L + 1)
                    cells = [(r, c + i) for i in range(L)]
                else:
                    r, c = rng.randrange(N - L + 1), rng.randrange(N)
                    cells = [(r + i, c) for i in range(L)]
                if not taken.intersection(cells):
                    taken.update(cells); subs.append(cells)
                    break
            else:
                ok = False
                break
        if ok:
            return subs


def neighbours(r, c):
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if 0 <= r + dr < N and 0 <= c + dc < N:
            yield (r + dr, c + dc)


class Bot:
    def __init__(self, kind, rng):
        self.kind, self.rng = kind, rng
        self.tried = set()
        self.misses = set()
        self.hits = set()          # hits on subs not yet sunk
        self.sunk_cells = set()
        self.afloat = list(FLEET)
        self.order = [(r, c) for r in range(N) for c in range(N)]

    def untried(self):
        return [x for x in self.order if x not in self.tried]

    def pick(self):
        k = self.kind
        if k == "random":
            return self.rng.choice(self.untried())
        if k == "sweep":
            return self.untried()[0]
        if k in ("hunter", "checker"):
            t = self.target()
            if t:
                return t
            pool = self.untried()
            if k == "checker":
                even = [x for x in pool if (x[0] + x[1]) % 2 == 0]
                pool = even or pool
            return self.rng.choice(pool)
        if k == "heatmap":
            return self.heat_pick()
        raise ValueError(k)

    def target(self):
        """Cells next to unsunk hits; prefer extending a line of 2+ hits."""
        if not self.hits:
            return None
        line = []
        for (r, c) in self.hits:
            for dr, dc in ((0, 1), (1, 0)):
                if (r + dr, c + dc) in self.hits:
                    # extend this run both ways
                    rr, cc = r, c
                    while (rr - dr, cc - dc) in self.hits:
                        rr, cc = rr - dr, cc - dc
                    a = (rr - dr, cc - dc)
                    rr, cc = r, c
                    while (rr + dr, cc + dc) in self.hits:
                        rr, cc = rr + dr, cc + dc
                    b = (rr + dr, cc + dc)
                    for x in (a, b):
                        if 0 <= x[0] < N and 0 <= x[1] < N and x not in self.tried:
                            line.append(x)
        if line:
            return self.rng.choice(sorted(set(line)))
        adj = sorted({x for h in self.hits for x in neighbours(*h) if x not in self.tried})
        return self.rng.choice(adj) if adj else None

    def heat(self):
        blocked = self.misses | self.sunk_cells
        score = {}
        for L in self.afloat:
            for r in range(N):
                for c in range(N):
                    for horiz in (True, False):
                        if horiz and c + L > N: continue
                        if not horiz and r + L > N: continue
                        cells = [(r, c + i) if horiz else (r + i, c) for i in range(L)]
                        if any(x in blocked for x in cells):
                            continue
                        h = sum(1 for x in cells if x in self.hits)
                        if self.hits and h == 0:
                            continue
                        w = 1 + 20 * h if self.hits else 1
                        for x in cells:
                            if x not in self.tried:
                                score[x] = score.get(x, 0) + w
        return score

    def heat_pick(self):
        score = self.heat()
        if not score:
            return self.rng.choice(self.untried())
        best = max(score.values())
        return self.rng.choice(sorted(x for x, v in score.items() if v == best))

    def hear(self, cell, result, sub=None):
        self.tried.add(cell)
        if result == "miss":
            self.misses.add(cell)
        elif result == "hit":
            self.hits.add(cell)
        else:  # sunk: sub = its cells
            self.hits.add(cell)
            for x in sub:
                self.hits.discard(x); self.sunk_cells.add(x)
            self.afloat.remove(len(sub))


def play(kind, seed, trace=False):
    """Returns shots used (and the shot log [(cell, result)] and the fleet if trace)."""
    fleet = make_fleet(random.Random(seed))
    bot = Bot(kind, random.Random(seed * 7919 + 13))
    where = {x: i for i, s in enumerate(fleet) for x in s}
    left = [len(s) for s in fleet]
    log, shots, sunk = [], 0, 0
    while sunk < len(fleet):
        cell = bot.pick()
        shots += 1
        if cell in where:
            i = where[cell]
            left[i] -= 1
            if left[i] == 0:
                sunk += 1
                bot.hear(cell, "sunk", fleet[i]); log.append((cell, "sunk"))
            else:
                bot.hear(cell, "hit"); log.append((cell, "hit"))
        else:
            bot.hear(cell, "miss"); log.append((cell, "miss"))
    return (shots, log, fleet) if trace else shots


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 62
    res = {b: [play(b, seed * 100000 + g) for g in range(games)] for b in BOTS}
    print(f"{games} fleets per bot, seed {seed}")
    for b in BOTS:
        s = sorted(res[b])
        avg = sum(s) / games
        print(f"{NAMES[b]:14s} avg {avg:6.2f}  best {s[0]:3d}  median {s[games // 2]:3d}  worst {s[-1]:3d}"
              f"  <=50: {sum(1 for x in s if x <= 50):4d}  100: {sum(1 for x in s if x == 100):4d}")
    for a in BOTS:
        for b in BOTS:
            if a < b:
                w = sum(1 for x, y in zip(res[a], res[b]) if x < y)
                l = sum(1 for x, y in zip(res[a], res[b]) if x > y)
                print(f"  {NAMES[a]} vs {NAMES[b]}: {w}-{l} ({games - w - l} ties)")
    return res


if __name__ == "__main__":
    main()
