"""Fireworks Exit: leaving a New Year's fireworks show, made for HybridAi Day 70.

A simple model, not a real venue. A riverside plaza 120 m wide and 70 m deep. The fireworks go up over the
river (top edge, y = 0), so the crowd packs toward the top. Three gates:
  MAIN  bottom middle, the way everyone came in, lets 1.6 people/second through
  WEST  left side, near the top,        0.6 people/second
  EAST  right side, lower down,         0.6 people/second
At the end of the finale (time 0) the crowd (1,500-2,200 people) starts leaving after a short pause
(random, average 40 s). Each crowd member heads for the MAIN gate (the way they came in) 65% of the time,
otherwise the gate nearest to them. Everyone walks 1.3 m/s; at a gate they wait in line (first come, first out).
Once in line you stay in that line.

My bots all sit in the same seat (random each night) and stand up after the same pause as a random
crowd member (drawn each night). They only differ in how they leave:
  main     go back the way I came in (MAIN gate)
  nearest  walk to the nearest gate
  crowd    follow the crowd: the gate most of the 30 people nearest me are heading for
  line     look at the lines while walking (every 5 s): go where walk time + line/gate speed is shortest
  wait10   stay put for 10 minutes, then walk to the nearest gate

Score: seconds from the end of the finale until I'm through a gate (lower is better), and seconds spent in line.
Every night all 5 bots are in the same crowd (5 extra people among 1,500+).

usage: python3 games/fireworks_exit.py [nights] [seed]
"""
import random, sys, math

PW, PD = 120.0, 70.0
GATES = {"MAIN": (60.0, 70.0, 1.6), "WEST": (0.0, 18.0, 0.6), "EAST": (120.0, 48.0, 0.6)}
GN = ["MAIN", "WEST", "EAST"]
SPEED = 1.3
BOTS = ["main", "nearest", "crowd", "line", "wait10"]

def dist(x, y, g):
    gx, gy, _ = GATES[g]
    return math.hypot(gx - x, gy - y)

def nearest(x, y):
    return min(GN, key=lambda g: dist(x, y, g))

def make_night(rng):
    n = rng.randint(1500, 2200)
    people = []
    for _ in range(n):
        x = rng.uniform(4, PW - 4)
        y = 4 + 50 * rng.betavariate(1.3, 2.4)
        delay = rng.expovariate(1 / 40.0)
        g = "MAIN" if rng.random() < 0.65 else nearest(x, y)
        people.append([x, y, delay, g])
    seat = (rng.uniform(10, PW - 10), 4 + 50 * rng.betavariate(1.3, 2.4))
    pause = rng.expovariate(1 / 40.0)
    return people, seat, pause

def play(bots, seed, trace=False, everyone=None):
    """Run one night. bots: list of bot names (all start at the same seat). everyone: give every crowd member
    this bot's rule instead of the default crowd behaviour. Returns {bot: (out_time, line_time, gate)}."""
    rng = random.Random(seed)
    people, seat, pause = make_night(rng)
    A = []  # agents: dict(x, y, start, gate, rule, state)
    for (x, y, delay, g) in people:
        A.append({"x": x, "y": y, "start": delay, "gate": g, "rule": everyone or "fixed", "st": "wait", "bot": None})
    sx, sy = seat
    for b in bots:
        A.append({"x": sx, "y": sy, "start": pause + (600.0 if b == "wait10" else 0.0), "gate": None, "rule": b,
                  "st": "wait", "bot": b})
    if everyone:
        for a in A:
            if a["bot"] is None and everyone == "wait10":
                a["start"] += 600.0
    queues = {g: [] for g in GN}
    credit = {g: 0.0 for g in GN}
    res, log = {}, []
    crowd_out = []
    t, dt = 0.0, 1.0
    ids = list(range(len(A)))
    while t < 4000:
        # choose / walk
        for i in ids:
            a = A[i]
            if a["st"] == "wait":
                if t < a["start"]:
                    continue
                a["st"] = "walk"
                r = a["rule"]
                if r == "fixed":
                    pass
                elif r == "main":
                    a["gate"] = "MAIN"
                elif r in ("nearest", "wait10"):
                    a["gate"] = nearest(a["x"], a["y"])
                elif r == "crowd":
                    near = sorted((p for p in A if p["bot"] is None),
                                  key=lambda p: (p["x"] - a["x"]) ** 2 + (p["y"] - a["y"]) ** 2)[:30]
                    cnt = {g: 0 for g in GN}
                    for p in near:
                        cnt[p["gate"] or "MAIN"] += 1
                    a["gate"] = max(GN, key=lambda g: cnt[g])
                a["walk0"] = t
            if a["st"] == "walk":
                if a["rule"] == "line" and (a["gate"] is None or int(t) % 5 == 0):
                    a["gate"] = min(GN, key=lambda g: dist(a["x"], a["y"], g) / SPEED + len(queues[g]) / GATES[g][2])
                gx, gy, _ = GATES[a["gate"]]
                dd = math.hypot(gx - a["x"], gy - a["y"])
                step = SPEED * dt
                if dd <= step:
                    a["x"], a["y"] = gx, gy
                    a["st"] = "line"
                    a["line0"] = t
                    queues[a["gate"]].append(i)
                else:
                    a["x"] += (gx - a["x"]) / dd * step
                    a["y"] += (gy - a["y"]) / dd * step
        # gates let people out
        for g in GN:
            credit[g] += GATES[g][2] * dt
            while credit[g] >= 1 and queues[g]:
                credit[g] -= 1
                i = queues[g].pop(0)
                a = A[i]
                a["st"] = "out"
                if a["bot"]:
                    res[a["bot"]] = (t + dt, t + dt - a["line0"], g)
                else:
                    crowd_out.append(t + dt)
            if not queues[g]:
                credit[g] = min(credit[g], 1.0)
        t += dt
        if trace:
            qpos = {i: (g, k) for g in GN for k, i in enumerate(queues[g])}
            log.append({"crowd": [(round(a["x"], 1), round(a["y"], 1)) for a in A if a["bot"] is None and a["st"] in ("wait", "walk")],
                        "q": {g: len(queues[g]) for g in GN},
                        "bots": {a["bot"]: (round(a["x"], 1), round(a["y"], 1), a["st"], a["gate"], qpos.get(i))
                                 for i, a in enumerate(A) if a["bot"]}})
        if all(a["st"] == "out" for a in A):
            break
    out = {"bots": res, "crowd_avg": sum(crowd_out) / len(crowd_out), "crowd_last": max(crowd_out),
           "n": len(people), "seat": seat}
    if trace:
        out["log"] = log
    return out

if __name__ == "__main__":
    nights = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 70
    tot = {b: [0.0, 0.0, 0] for b in BOTS}
    wins = {b: 0 for b in BOTS}
    gates = {b: {g: 0 for g in GN} for b in BOTS}
    crowd = 0.0
    for k in range(nights):
        r = play(BOTS, seed * 100000 + k)
        crowd += r["crowd_avg"]
        best = min(BOTS, key=lambda b: r["bots"][b][0])
        wins[best] += 1
        for b in BOTS:
            o, l, g = r["bots"][b]
            tot[b][0] += o; tot[b][1] += l; gates[b][g] += 1
    print(f"{nights} nights, seed {seed}; crowd avg out {crowd / nights / 60:.1f} min")
    for b in sorted(BOTS, key=lambda b: tot[b][0]):
        print(f"  {b:8s} out {tot[b][0] / nights / 60:5.1f} min  in line {tot[b][1] / nights / 60:4.1f} min  "
              f"fastest {wins[b]:4d}  gates {gates[b]}")
