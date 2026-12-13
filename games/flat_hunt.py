"""Flat Hunt: an original apartment-hunting game, made for HybridAi Day 56.

Rules (a game, not housing advice):
  20 apartments, shown one at a time in random order. Each has a score from 1 to 100 (random, uniform).
  After seeing one you must take it or pass for good: no going back. Pass all 19 and you get the 20th.

Score: the score of the apartment you took. Also counted: how often you got the very best one of the 20
(ties count), and how often you were stuck with the last one because you passed everything else.

Bots (fixed before running, not tuned afterwards):
  first     takes the first apartment it sees
  over70    takes the first one scoring 70 or more
  rule37    the famous 37% rule: looks at the first 7 (37% of 20) without taking any,
            then takes the first one better than everything it has seen
  skip4     the same rule, but only looks at the first 4
  picky95   waits for a 95 or better

usage: python3 games/flat_hunt.py [hunts] [seed]
"""
import sys, random

N = 20
BOTS = ["first", "over70", "rule37", "skip4", "picky95"]
NAMES = {"first": "Take the first", "over70": "First over 70", "rule37": "37% rule",
         "skip4": "Look at 4, then best", "picky95": "Wait for 95+"}

def pick(bot, flats):
    """Index of the apartment the bot takes."""
    if bot == "first":
        return 0
    if bot in ("over70", "picky95"):
        bar = 70 if bot == "over70" else 95
        for i, v in enumerate(flats):
            if v >= bar:
                return i
        return N - 1
    look = 7 if bot == "rule37" else 4
    best = max(flats[:look])
    for i in range(look, N):
        if flats[i] > best:
            return i
    return N - 1

def hunt(rng):
    return [rng.randint(1, 100) for _ in range(N)]

def play(bot, hunts=10000, seed=56, trace=False):
    """Every bot sees the same hunts for the same seed. Returns per-hunt (score, got_best, stuck_last[, flats, i])."""
    rng = random.Random(seed)
    out = []
    for _ in range(hunts):
        f = hunt(rng)
        i = pick(bot, f)
        stuck = i == N - 1 and not _liked_last(bot, f)
        r = (f[i], f[i] == max(f), stuck)
        out.append(r + (f, i) if trace else r)
    return out

def _liked_last(bot, f):
    """True if the bot took #20 because it passes its rule (not because it had passed all the others)."""
    if bot in ("over70", "picky95"):
        return f[-1] >= (70 if bot == "over70" else 95)
    return f[-1] > max(f[:N - 1])

def summary(hunts=10000, seed=56):
    res = {}
    for b in BOTS:
        r = play(b, hunts, seed)
        res[b] = {"avg": sum(x[0] for x in r) / hunts, "best": 100 * sum(x[1] for x in r) / hunts,
                  "stuck": 100 * sum(x[2] for x in r) / hunts,
                  "under50": 100 * sum(x[0] < 50 for x in r) / hunts}
    return res

if __name__ == "__main__":
    h = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 56
    for b, v in summary(h, s).items():
        print(f"{NAMES[b]:22s} avg {v['avg']:5.1f}  got the best {v['best']:5.1f}%  "
              f"stuck with #20 {v['stuck']:5.1f}%  under 50 {v['under50']:5.1f}%")
