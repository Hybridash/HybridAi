"""Rain Dash: an original rain game, made for HybridAi Day 46.

Rules (a 2D side view):
  I leave a doorway and go D metres along an open street to a bus shelter. Both ends are dry.
  Raindrops start at height H at random places and times (RATE drops per metre of street per second)
  and fly in a straight line: down at FALL m/s, sideways with the wind. The wind for each trip is random,
  from -WMAX (in my face) to +WMAX (at my back) m/s. I'm a box TOP m deep and TALL m tall moving at a
  steady speed. Every drop that touches the box on the way counts as one drop on me. Each trip uses one
  seed, so every bot gets the same rain and the same wind.

Bots (each picks a speed before leaving, and can feel the wind):
  walk    1.4 m/s
  jog     3 m/s
  sprint  7 m/s
  wind    wind at my back faster than a walk: move at the wind's speed (the rain then falls straight
          down on me). Otherwise sprint.

usage: python3 games/rain_dash.py [trips_per_bot] [seed]
"""
import random, sys
import numpy as np

D, H, FALL = 100.0, 8.0, 6.0       # street length (m), drop start height (m), fall speed (m/s)
TOP, TALL = 0.3, 1.7               # my box: depth front-to-back, height (m)
RATE = 4.0                         # drops per metre of street per second
WMAX = 4.0
WALK, JOG, SPRINT = 1.4, 3.0, 7.0
BOTS = ["walk", "jog", "sprint", "wind"]

def speed(bot, w):
    if bot == "wind":
        return min(w, SPRINT) if w > WALK else SPRINT
    return {"walk": WALK, "jog": JOG, "sprint": SPRINT}[bot]

def rain(rng, w, tmax):
    """Drops: spawn time ts, spawn x. Covers every drop that could reach the street during [0, tmax]."""
    fall_t = H / FALL
    lo, hi = min(0.0, -w * fall_t) - 2, D + max(0.0, -w * fall_t) + 2
    t0, t1 = -fall_t, tmax
    n = np.random.default_rng(rng.getrandbits(32)).poisson(RATE * (hi - lo) * (t1 - t0))
    g = np.random.default_rng(rng.getrandbits(32))
    return g.uniform(t0, t1, n), g.uniform(lo, hi, n)

def hits(v, w, ts, xs):
    """Which drops touch the box moving from x=0 at speed v during [0, D/v]. Box spans [x-TOP, x]."""
    T = D / v
    a = ts + (H - TALL) / FALL            # drop enters my height band
    b = ts + H / FALL                     # drop hits the ground
    lo_t, hi_t = np.maximum(a, 0.0), np.minimum(b, T)
    rel = w - v                           # r(t) = xs + w(t - ts) - v t, need -TOP <= r <= 0
    r0 = xs - w * ts
    with np.errstate(divide="ignore", invalid="ignore"):
        if abs(rel) < 1e-12:
            ok = (r0 >= -TOP) & (r0 <= 0)
            e0, e1 = np.where(ok, -np.inf, np.inf), np.where(ok, np.inf, -np.inf)
        else:
            ta, tb = (-TOP - r0) / rel, (0 - r0) / rel
            e0, e1 = np.minimum(ta, tb), np.maximum(ta, tb)
    return np.maximum(lo_t, e0) <= np.minimum(hi_t, e1)

def trip(rng):
    w = rng.uniform(-WMAX, WMAX)
    ts, xs = rain(rng, w, D / WALK)       # long enough for the slowest bot
    return w, ts, xs

def play(bot, rng, trace=False):
    w, ts, xs = trip(rng)
    v = speed(bot, w)
    m = hits(v, w, ts, xs)
    out = {"wet": int(m.sum()), "wind": w, "v": v, "time": D / v}
    if trace:
        out.update(ts=ts, xs=xs, hit=m)
    return out

def run(trips, seed):
    res = {b: [] for b in BOTS}
    for g in range(trips):
        for b in BOTS:
            res[b].append(play(b, random.Random(seed * 100003 + g)))
    return res

if __name__ == "__main__":
    trips = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 46
    res = run(trips, seed)
    for b, rs in res.items():
        avg = sum(r["wet"] for r in rs) / trips
        back = [r["wet"] for r in rs if r["wind"] > WALK]
        face = [r["wet"] for r in rs if r["wind"] < 0]
        print(f"{b:7s} avg {avg:6.1f} drops   wind at back >{WALK}: {sum(back)/len(back):6.1f} ({len(back)})   "
              f"in face: {sum(face)/len(face):6.1f} ({len(face)})")
    win = {b: 0 for b in BOTS}
    for g in range(trips):
        ws = [res[b][g]["wet"] for b in BOTS]
        for b in BOTS:
            if res[b][g]["wet"] == min(ws): win[b] += 1
    print("driest (ties count for all):", win)
    tb = [g for g in range(trips) if res["sprint"][g]["wind"] > WALK]
    print(f"wind at back: wind beat sprint in {sum(res['wind'][g]['wet'] < res['sprint'][g]['wet'] for g in tb)} of {len(tb)}")
    print(f"walk vs sprint: sprint drier in {sum(res['sprint'][g]['wet'] < res['walk'][g]['wet'] for g in range(trips))} of {trips}")
    # self-check: the count matches the flux formula RATE/FALL*(FALL*TOP + |w-v|*TALL)*time on average
    for v, w in ((1.4, 0.0), (7.0, 3.0), (3.0, 3.0)):
        sim = np.mean([hits(v, w, *rain(random.Random(i), w, D / v)).sum() for i in range(200)])
        exp = RATE / FALL * (FALL * TOP + abs(w - v) * TALL) * D / v
        assert abs(sim - exp) < 0.08 * exp + 2, (v, w, sim, exp)
    print("self-check ok")
