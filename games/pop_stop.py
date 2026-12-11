"""Pop Stop: an original microwave popcorn game, made for HybridAi Day 54.

Rules (game rules, a simple model, not food science):
  One bag of 300 kernels in a random microwave (700 to 1,200 W). Each kernel pops at its own time:
  at 1,000 W the middle kernel pops at 120 s, spread +-15% (normal); a weaker oven is slower in proportion
  (time x 1000/W). 4% of kernels are too dry and never pop.
  A popped kernel burns if the oven keeps running more than its own scorch time after it popped:
  45 s on average (+-10 s), also scaled by 1000/W.
  The bots decide when to stop the microwave. Nothing pops or burns after it stops.

Score: good popcorn = popped and not burnt. Also counted: burnt and unpopped kernels.

Bots:
  button    the popcorn button: always 2:45, whatever the oven
  one_sec   listens, stops when pops are 1 second apart
  two_sec   listens, stops when pops are 2 seconds apart (the common bag rule)
  last      listens, waits until 6 seconds pass with no pop, to get every kernel
  The listening bots only start judging gaps after 50 pops (once popping is really going).

usage: python3 games/pop_stop.py [bags] [seed]
"""
import sys
import numpy as np

N, DUD, MID, SPREAD, SCORCH, SCORCH_SD, BUTTON, START_AFTER = 300, 0.04, 120.0, 0.15, 45.0, 10.0, 165.0, 50
BOTS = ["button", "one_sec", "two_sec", "last"]
GAPS = {"one_sec": 1.0, "two_sec": 2.0, "last": 6.0}

def bag(g):
    """One bag: oven watts, sorted pop times (inf = dud), scorch time per kernel (same order)."""
    w = g.uniform(700, 1200)
    k = 1000.0 / w
    t = MID * k * (1 + SPREAD * g.standard_normal(N))
    t[g.random(N) < DUD] = np.inf
    s = np.maximum(5.0, g.normal(SCORCH, SCORCH_SD, N)) * k
    o = np.argsort(t)
    return w, t[o], s[o]

def stop_time(bot, t):
    if bot == "button":
        return BUTTON
    gap = GAPS[bot]
    p = t[np.isfinite(t)]
    for i in range(START_AFTER, len(p)):
        if p[i] - p[i - 1] >= gap:
            return p[i - 1] + gap       # heard nothing for `gap` seconds: stop
    return p[-1] + gap

def score(t, s, stop):
    popped = t < stop
    burnt = popped & (stop - t > s)
    return int(popped.sum() - burnt.sum()), int(burnt.sum()), int((~popped).sum())

def play(bot, bags=1000, seed=54, trace=False):
    g = np.random.default_rng(seed)
    out = []
    for _ in range(bags):
        w, t, s = bag(g)
        st = stop_time(bot, t)
        r = (w, st) + score(t, s, st)
        out.append(r + ((t, s),) if trace else r)
    return out

if __name__ == "__main__":
    bags = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 54
    res = {b: play(b, bags, seed) for b in BOTS}   # same seed -> every bot gets the same bags
    for b in BOTS:
        r = np.array([x[1:] for x in res[b]])
        print(f"{b:8s} stop {r[:, 0].mean():6.1f}s  good {r[:, 1].mean():6.1f}  burnt {r[:, 2].mean():5.1f}  "
              f"unpopped {r[:, 3].mean():5.1f}  bags with 10+ burnt {(r[:, 2] >= 10).sum():4d}  "
              f"best-of-4 bags {0}")
    good = np.array([[x[2] for x in res[b]] for b in BOTS])
    wins = np.bincount(good.argmax(0), minlength=len(BOTS))
    print("most good popcorn per bag (ties -> first):", dict(zip(BOTS, wins.tolist())))
    w = np.array([x[0] for x in res["button"]])
    for lo, hi in ((700, 850), (850, 1050), (1050, 1200)):
        m = (w >= lo) & (w < hi)
        print(f"  {lo}-{hi} W:", {b: round(float(np.mean([x[2] for x, mm in zip(res[b], m) if mm])), 1) for b in BOTS},
              " burnt:", {b: round(float(np.mean([x[3] for x, mm in zip(res[b], m) if mm])), 1) for b in BOTS})
    # self-check: stopping before anything pops gives 0 good, 0 burnt, all unpopped
    g = np.random.default_rng(1)
    _, t, s = bag(g)
    assert score(t, s, 0.0) == (0, 0, N)
    assert stop_time("two_sec", t) >= t[START_AFTER - 1]
    print("self-check ok")
