"""Couple Hat: a Secret Santa draw with couples, made for HybridAi Day 68 (follow-up to Day 66's Name Hat).

Rules: 8 friends, 4 couples (Ava+Ben, Cal+Dee, Eli+Fay, Gus+Ivy). Each puts their name in a hat and, in a
fixed order (seat 1 first), draws one name. Nobody may end up with their own name OR their partner's.
Draw order is couple by couple: Ava, Ben, Cal, Dee, Eli, Fay, Gus, Ivy.

Bots (how the group handles a bad pull, i.e. your own or your partner's name):
  redo     any bad pull: everybody puts their name back and the whole draw starts over
  putback  bad pull: put it back and draw again; if only bad names are left in the hat for you,
           the whole draw starts over
  skip     like putback, but bad names are taken out before you draw (you only ever pull allowed names);
           if none are left for you, the whole draw starts over
  circle   shuffle all 8 names into a circle; everyone gives to the next name round the circle;
           if anyone would give to their partner, shuffle again

Fair = every allowed way to pair everyone up is equally likely. Allowed pairings are counted by brute force.

usage: python3 games/couple_hat.py [draws] [seed]
"""
import random, sys, itertools
from collections import Counter

N = 8
NAMES = ["Ava", "Ben", "Cal", "Dee", "Eli", "Fay", "Gus", "Ivy"]
PART = [1, 0, 3, 2, 5, 4, 7, 6]
BOTS = ["redo", "putback", "skip", "circle"]

def bad(s, g):
    return g == s or g == PART[s]

def play(bot, rng, trace=False):
    pulls = restarts = 0
    log = []
    if bot == "circle":
        while True:
            order = list(range(N)); rng.shuffle(order)
            gives = [None] * N
            for k in range(N):
                gives[order[k]] = order[(k + 1) % N]
            pulls += N
            if all(not bad(i, gives[i]) for i in range(N)):
                if trace:
                    for s in range(N): log.append(("pull", s, gives[s]))
                    log.append(("done",))
                return {"gives": gives, "pulls": pulls, "restarts": restarts, "log": log}
            restarts += 1
    while True:
        hat = list(range(N))
        gives = [None] * N
        ok = True
        for s in range(N):
            allowed = [g for g in hat if not bad(s, g)]
            if not allowed:
                ok = False
                break
            if bot == "skip":
                g = allowed[rng.randrange(len(allowed))]
                pulls += 1
                if trace: log.append(("pull", s, g))
            else:
                while True:
                    g = hat[rng.randrange(len(hat))]
                    pulls += 1
                    if trace: log.append(("pull", s, g))
                    if not bad(s, g):
                        break
                    if bot == "redo":
                        ok = False
                        break
                    if trace: log.append(("back", s, g))
                if not ok:
                    break
            gives[s] = g
            hat.remove(g)
        if ok:
            if trace: log.append(("done",))
            return {"gives": gives, "pulls": pulls, "restarts": restarts, "log": log}
        restarts += 1
        if trace: log.append(("restart", s))

def allowed_pairings():
    return [p for p in itertools.permutations(range(N)) if all(not bad(i, p[i]) for i in range(N))]

def main():
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 68
    A = allowed_pairings()
    fairpair = Counter()
    for p in A:
        for i in range(N): fairpair[(i, p[i])] += 1
    print(f"allowed pairings: {len(A)} of 40320 ({len(A) / 40320:.2%} of plain random draws are clean)")
    print("fair chance Ivy->Gus 0; Ivy->Ava", f"{fairpair[(7, 0)] / len(A):.1%}", "Ivy->Eli", f"{fairpair[(7, 4)] / len(A):.1%}")
    fp = sorted(set(round(v / len(A), 4) for v in fairpair.values()))
    print("fair per-pair chances:", fp)
    for bot in BOTS:
        rng = random.Random(seed * 100003 + BOTS.index(bot))
        pulls = restarts = maxpulls = 0
        pair = Counter(); patterns = Counter(); norestart = 0
        for _ in range(draws):
            r = play(bot, rng)
            pulls += r["pulls"]; restarts += r["restarts"]; maxpulls = max(maxpulls, r["pulls"])
            norestart += r["restarts"] == 0
            for i in range(N): pair[(i, r["gives"][i])] += 1
            patterns[tuple(r["gives"])] += 1
        dev = max(abs(pair[k] / draws - fairpair[k] / len(A)) for k in fairpair)
        worst = max(fairpair, key=lambda k: abs(pair[k] / draws - fairpair[k] / len(A)))
        print(f"{bot:8s} pulls {pulls / draws:5.2f} (max {maxpulls})  restarts {restarts / draws:5.2f}  "
              f"no restart {norestart / draws:6.1%}  distinct {len(patterns)}  worst pair "
              f"{NAMES[worst[0]]}->{NAMES[worst[1]]} {pair[worst] / draws:.1%} (fair {fairpair[worst] / len(A):.1%})")
        row = "  Ivy gets: " + ", ".join(f"{NAMES[j]} {pair[(7, j)] / draws:.1%}" for j in range(6))
        print(row)
        row = "  Gus gets: " + ", ".join(f"{NAMES[j]} {pair[(6, j)] / draws:.1%}" for j in range(6))
        print(row)
    left_for_gus(draws, seed)

def left_for_gus(draws, seed):
    """How often each name is still in the hat when Gus (seat 7) draws, put-back rule (seats 1-6 never get stuck)."""
    rng = random.Random(seed * 10000 + 1); c = Counter()
    for _ in range(draws):
        hat = list(range(N))
        for s in range(6):
            while True:
                g = hat[rng.randrange(len(hat))]
                if not bad(s, g): break
            hat.remove(g)
        for h in hat: c[h] += 1
    print("still in the hat when Gus draws: " + ", ".join(f"{NAMES[k]} {c[k] / draws:.1%}" for k in range(N)))

if __name__ == "__main__":
    main()
