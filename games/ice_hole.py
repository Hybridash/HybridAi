"""Ice Hole: an original ice fishing game, made for HybridAi Day 60.

Rules (a game, not fishing advice):
  A frozen lake 100 m x 60 m with 12 holes drilled on a 4 x 3 grid. A fishing day is 240 minutes.
  3 schools of fish wander under the ice. Each one swims at its own speed (0.3-1.0 m a minute) and
  slowly turns (bouncing off the shore).
  Every minute you fish, the chance of a bite at your hole is 1 - exp(-sum over schools of
  0.3 * exp(-d^2 / (2 * 9^2))), d = metres from the hole to the school. Right on top of a school
  that is about 26% a minute; 20 m away it is about 3%.
  A bite = one fish caught (landing it takes 1 minute).
  Moving to another hole costs 3 minutes (pack up, re-set the line) plus the walk at 30 m a minute.

The lake (holes, schools, their paths, every bite roll) is made from the seed, so every bot fishes the
very same 1,000 lakes. A bot's own coin flips (which hole to try) come from a separate generator.

Bots (fixed before running, not tuned afterwards):
  sitter     picks one hole at random and fishes it all day
  lucky      tries a random hole; no bite in 10 minutes -> another random hole; after its first fish it
             never moves again ("my lucky hole")
  rule15     the common angler's rule: no bite in 15 minutes -> move to a random other hole
  hopper     moves to a random other hole every 5 minutes, bite or not
  memory     keeps score of every hole (fish per minute fished there, untried holes count as best);
             no bite in 15 minutes -> moves to the hole with the best record
  nextdoor   no bite in 15 minutes -> moves to a random neighbouring hole (one step on the grid)

usage: python3 games/ice_hole.py [days] [seed]
"""
import sys, math, random

LAKE_W, LAKE_H = 100.0, 60.0
COLS, ROWS = 4, 3
HOLES = [(12.5 + 25.0 * c, 10.0 + 20.0 * r) for r in range(ROWS) for c in range(COLS)]
DAY = 240
SCHOOLS = 3
RATE, SPREAD = 0.3, 9.0
MOVE_FIXED, WALK = 3.0, 30.0
BOTS = ["sitter", "lucky", "rule15", "hopper", "memory", "nextdoor"]
NAMES = {"sitter": "Sit all day", "lucky": "Lucky hole", "rule15": "15-minute rule",
         "hopper": "Hop every 5 min", "memory": "Remembers holes", "nextdoor": "Next hole over"}


def make_lake(rng):
    """Paths of the schools for every minute, and one bite roll per minute."""
    sch = []
    for _ in range(SCHOOLS):
        x, y = rng.uniform(0, LAKE_W), rng.uniform(0, LAKE_H)
        sp, hd = rng.uniform(0.3, 1.0), rng.uniform(0, 2 * math.pi)
        path = []
        for _m in range(DAY + 1):
            path.append((x, y))
            hd += rng.gauss(0, 0.25)
            x += sp * math.cos(hd); y += sp * math.sin(hd)
            if x < 0 or x > LAKE_W:
                hd = math.pi - hd; x = min(max(x, 0), LAKE_W)
            if y < 0 or y > LAKE_H:
                hd = -hd; y = min(max(y, 0), LAKE_H)
        sch.append(path)
    rolls = [rng.random() for _ in range(DAY + 1)]
    return sch, rolls


def bite_chance(sch, m, h):
    hx, hy = HOLES[h]
    s = 0.0
    for path in sch:
        x, y = path[min(m, DAY)]
        s += RATE * math.exp(-((x - hx) ** 2 + (y - hy) ** 2) / (2 * SPREAD ** 2))
    return 1 - math.exp(-s)


def neighbours(h):
    c, r = h % COLS, h // COLS
    out = []
    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= c + dc < COLS and 0 <= r + dr < ROWS:
            out.append((r + dr) * COLS + c + dc)
    return out


def play(bot, lake_seed, bot_seed=None, trace=False):
    """One day. Returns (fish, moves, minutes_fished, log). log: per minute (minute, hole or None, event)."""
    sch, rolls = make_lake(random.Random(lake_seed))
    rng = random.Random(bot_seed if bot_seed is not None else lake_seed * 7919 + BOTS.index(bot))
    h = rng.randrange(len(HOLES))
    fish = moves = fished = 0
    since = 0                     # minutes at this hole since the last bite (or since arriving)
    stats = [[0, 0] for _ in HOLES]   # fish, minutes fished
    found = False
    log = []
    t = 0.0
    while t < DAY:
        m = int(t)
        # decide whether to move
        target = None
        if bot == "lucky" and not found and since >= 10:
            target = rng.choice([k for k in range(len(HOLES)) if k != h])
        elif bot in ("rule15", "memory", "nextdoor") and since >= 15:
            if bot == "rule15":
                target = rng.choice([k for k in range(len(HOLES)) if k != h])
            elif bot == "nextdoor":
                target = rng.choice(neighbours(h))
            else:
                def score(k):
                    f, mins = stats[k]
                    return float("inf") if mins == 0 else f / mins
                best = max(score(k) for k in range(len(HOLES)) if k != h)
                target = rng.choice([k for k in range(len(HOLES)) if k != h and score(k) == best])
        elif bot == "hopper" and since >= 5:
            target = rng.choice([k for k in range(len(HOLES)) if k != h])
        if target is not None:
            dist = math.dist(HOLES[h], HOLES[target])
            cost = MOVE_FIXED + dist / WALK
            if trace:
                log.append((t, None, ("walk", h, target, cost)))
            t += cost
            h = target
            since = 0
            moves += 1
            continue
        # fish one minute
        p = bite_chance(sch, m, h)
        stats[h][1] += 1
        fished += 1
        if rolls[m] < p:
            fish += 1
            stats[h][0] += 1
            found = True
            since = 0
            if trace:
                log.append((t, h, "fish"))
            t += 2            # this minute + 1 to land it
        else:
            since += 1
            if trace:
                log.append((t, h, "wait"))
            t += 1
    return fish, moves, fished, log


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    res = {b: [] for b in BOTS}
    for i in range(days):
        ls = seed * 100000 + i
        for b in BOTS:
            res[b].append(play(b, ls)[:3])
    print(f"Ice Hole, {days} days per bot, seed {seed}")
    wins = {b: 0 for b in BOTS}
    for i in range(days):
        top = max(res[b][i][0] for b in BOTS)
        for b in BOTS:
            if res[b][i][0] == top:
                wins[b] += 1
    for b in sorted(BOTS, key=lambda b: -sum(r[0] for r in res[b])):
        f = [r[0] for r in res[b]]
        mv = [r[1] for r in res[b]]
        fm = [r[2] for r in res[b]]
        zero = sum(1 for x in f if x == 0)
        print(f"{NAMES[b]:16s} fish/day {sum(f)/days:5.2f}  total {sum(f):6d}  moves/day {sum(mv)/days:5.1f}"
              f"  minutes fishing {sum(fm)/days:5.1f}  zero-fish days {zero:4d}  most fish (ties count) {wins[b]:4d}")


if __name__ == "__main__":
    main()
