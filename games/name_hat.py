"""Name Hat: drawing names for a Secret Santa, made for HybridAi Day 66.

Rules: 8 friends each put their name in a hat. In a fixed order (seat 1 first), each friend draws one
name and buys a gift for that person. Nobody may end up with their own name. A draw is done when every
friend holds a name that isn't theirs.

Bots (how the group handles someone drawing their own name):
  redo     anyone draws their own name: everybody puts their name back and the whole draw starts over
  putback  you draw your own name: put it back and draw again; if the last friend is left with only
           their own name, the whole draw starts over
  swap     like putback, but if the last friend is left with their own name, they swap names with a
           random friend who already drew (no restart)
  circle   shuffle the 8 names into a circle once; everyone gives to the next name round the circle

Measured per finished draw: names pulled out of the hat, restarts, who gives to whom.
A fair draw makes every allowed pairing equally likely (each friend gives to each other friend 1/7
of the time, and there are 14,833 allowed ways to pair 8 friends).

usage: python3 games/name_hat.py [draws] [seed]
"""
import random, sys
from collections import Counter

N = 8
NAMES = ["Ava", "Ben", "Cal", "Dee", "Eli", "Fay", "Gus", "Ivy"]
BOTS = ["redo", "putback", "swap", "circle"]

def play(bot, rng, trace=False):
    """Returns dict: gives (list: seat i gives to gives[i]), pulls, restarts, log (events if trace).
    log events: ("pull", seat, name_idx), ("back", seat, name_idx), ("restart", seat), ("swap", seat, other),
    ("done",)."""
    pulls = restarts = 0
    log = []
    if bot == "circle":
        order = list(range(N))
        rng.shuffle(order)
        gives = [None] * N
        for k in range(N):
            gives[order[k]] = order[(k + 1) % N]
        pulls = N
        if trace:
            for s in range(N):
                log.append(("pull", s, gives[s]))
            log.append(("done",))
        return {"gives": gives, "pulls": pulls, "restarts": 0, "log": log, "order": order}
    while True:
        hat = list(range(N))
        gives = [None] * N
        ok = True
        for s in range(N):
            while True:
                g = hat[rng.randrange(len(hat))]
                pulls += 1
                if trace: log.append(("pull", s, g))
                if g != s:
                    break
                if bot == "redo":
                    ok = False
                    break
                if len(hat) == 1:          # last friend, only their own name left
                    if bot == "swap":
                        o = rng.randrange(N - 1)   # a friend who already drew (seats 0..6)
                        gives[s], gives[o] = gives[o], s
                        hat.remove(g)
                        if trace: log.append(("swap", s, o))
                        break
                    ok = False             # putback: start over
                    break
                if trace: log.append(("back", s, g))   # put it back, draw again
            if not ok:
                break
            if gives[s] is None:
                gives[s] = g
                hat.remove(g)
        if ok:
            if trace: log.append(("done",))
            assert sorted(gives) == list(range(N)) and all(gives[i] != i for i in range(N))
            return {"gives": gives, "pulls": pulls, "restarts": restarts, "log": log}
        restarts += 1
        if trace: log.append(("restart", s))

def cycles(gives):
    seen, out = set(), []
    for i in range(N):
        if i in seen: continue
        L, j = 0, i
        while j not in seen:
            seen.add(j); j = gives[j]; L += 1
        out.append(L)
    return sorted(out)

def main():
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 66
    # self-check: derangements of 8 = 14833, so a plain random draw has nobody with their own name 14833/40320
    from math import factorial
    D = [1, 0]
    for n in range(2, N + 1): D.append((n - 1) * (D[-1] + D[-2]))
    assert D[N] == 14833
    print(f"allowed pairings of {N}: {D[N]}; clean first draw chance {D[N] / factorial(N):.4f}")
    for bot in BOTS:
        rng = random.Random(seed * 100003 + BOTS.index(bot))
        pulls = restarts = 0
        pair = Counter(); mutual = 0; whole = 0; patterns = Counter(); never_restart = 0
        maxpulls = 0
        for _ in range(draws):
            r = play(bot, rng)
            pulls += r["pulls"]; restarts += r["restarts"]; maxpulls = max(maxpulls, r["pulls"])
            never_restart += r["restarts"] == 0
            g = r["gives"]
            for i in range(N): pair[(i, g[i])] += 1
            c = cycles(g)
            mutual += 2 in c
            whole += c == [N]
            patterns[tuple(g)] += 1
        ps = [pair[(i, j)] / draws for i in range(N) for j in range(N) if i != j]
        last_to_first = pair[(N - 1, 0)] / draws
        print(f"{bot:8s} pulls {pulls / draws:5.2f} (max {maxpulls})  restarts {restarts / draws:4.2f}  "
              f"no restart {never_restart / draws:6.1%}  pair min {min(ps):5.1%} max {max(ps):5.1%}  "
              f"some pair swap gifts {mutual / draws:5.1%}  one big loop {whole / draws:5.1%}  "
              f"distinct pairings {len(patterns)}  Ivy->Ava {last_to_first:5.1%}")
        mx = max(pair.items(), key=lambda kv: kv[1]); mn = min((kv for kv in pair.items() if kv[0][0] != kv[0][1]), key=lambda kv: kv[1])
        print(f"          most common {NAMES[mx[0][0]]}->{NAMES[mx[0][1]]} {mx[1] / draws:.1%}, least {NAMES[mn[0][0]]}->{NAMES[mn[0][1]]} {mn[1] / draws:.1%}")

if __name__ == "__main__":
    main()
