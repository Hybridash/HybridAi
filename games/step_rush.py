"""Step Rush: an original escalator game, made for HybridAi Day 44.

Rules:
  An up escalator, two people wide (lane 0 left, lane 1 right), LEN steps long. One game tick is half a
  second; each tick the escalator carries everyone up one step. A person is a walker (chance WALKERS) or a
  stander. Standers keep one free step in front of them; walkers keep two free steps in front and, after
  the escalator moves, climb one more step if those steps are still free (otherwise they ride).
  So a walker on a clear lane goes twice as fast as a stander but needs more room.
  During the rush (RUSH ticks) people arrive at the bottom with chance ARRIVE per tick and join a queue
  for a lane (the rule below picks which). A person steps on when the bottom steps their spacing needs
  are free. Trip time = waiting at the bottom + the ride. Each game uses one seed, so every rule gets the
  same people at the same times.

Bots (escalator rules, used by everyone):
  classic  stand right, walk left: walkers queue for the left lane, standers for the right.
  stand    everyone stands, both sides: join the shorter queue.
  walk     everyone walks, both sides: join the shorter queue.
  random   pick a random side; walkers stuck behind a stander just ride.

usage: python3 games/step_rush.py [games_per_bot] [seed] [arrive]
"""
import random, sys

LEN, RUSH, WALKERS = 60, 360, 0.3          # 60 steps, 3-minute rush
ARRIVE = 0.8                               # people per tick (1.6 per second): a busy station
BOTS = ["classic", "stand", "walk", "random"]
GAP = {False: 1, True: 2}                  # free steps kept in front: stander 1, walker 2

def people(rng, arrive):
    return [(t, rng.random() < WALKERS) for t in range(RUSH) for _ in range(2) if rng.random() < arrive / 2]

def free(lane, a, b):
    return all(lane[s] is None for s in range(a, min(b, LEN)))

def play(bot, rng, arrive=ARRIVE, trace=False):
    ppl = people(rng, arrive)
    pick = random.Random(rng.random())
    lanes = [[None] * LEN, [None] * LEN]   # step -> person id
    q = [[], []]
    trips, frames, t, nxt = {}, [], 0, 0
    walk = {}
    while nxt < len(ppl) or q[0] or q[1] or any(p is not None for ln in lanes for p in ln):
        # escalator moves; people past the top step off
        for ln in lanes:
            top = ln[-1]
            if top is not None:
                trips[top] = t - ppl[top][0]
            ln[1:] = ln[:-1]; ln[0] = None
        # walkers climb (top first)
        for ln in lanes:
            for s in range(LEN - 1, -1, -1):
                i = ln[s]
                if i is not None and walk[i]:
                    if s + 1 >= LEN:
                        trips[i] = t - ppl[i][0] + 0; ln[s] = None
                    elif free(ln, s + 1, s + 2 + GAP[True]):
                        ln[s + 1], ln[s] = i, None
        # arrivals join a queue
        while nxt < len(ppl) and ppl[nxt][0] <= t:
            w = ppl[nxt][1] if bot in ("classic", "random") else bot == "walk"
            walk[nxt] = w
            if bot == "classic":
                side = 0 if w else 1
            elif bot == "random":
                side = pick.randrange(2)
            else:
                side = 0 if len(q[0]) <= len(q[1]) else 1
            q[side].append(nxt); nxt += 1
        # step on
        for k in (0, 1):
            if q[k] and free(lanes[k], 0, 1 + GAP[walk[q[k][0]]]):
                lanes[k][0] = q[k].pop(0)
        if trace:
            frames.append((t, [list(l) for l in lanes], [len(q[0]), len(q[1])], len(trips)))
        t += 1
        assert t < 100000
    tt = [trips[i] for i in range(len(ppl))]
    wk = [trips[i] for i in range(len(ppl)) if ppl[i][1]]
    st = [trips[i] for i in range(len(ppl)) if not ppl[i][1]]
    return {"avg": sum(tt) / max(1, len(tt)) / 2, "walkers": sum(wk) / max(1, len(wk)) / 2,
            "standers": sum(st) / max(1, len(st)) / 2, "n": len(ppl), "end": t / 2,
            "frames": frames, "walk": walk, "peakq": max((f[2][0] + f[2][1] for f in frames), default=0)}

def summary(bot, games, seed, arrive):
    return [play(bot, random.Random(seed * 100003 + g), arrive) for g in range(games)]

if __name__ == "__main__":
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 44
    arrive = float(sys.argv[3]) if len(sys.argv) > 3 else ARRIVE
    res = {b: summary(b, games, seed, arrive) for b in BOTS}
    for b, rs in res.items():
        m = lambda k: sum(r[k] for r in rs) / games
        print(f"{b:8s} avg trip {m('avg'):6.1f} s  walkers {m('walkers'):6.1f}  standers {m('standers'):6.1f}  "
              f"last off {m('end'):6.1f} s  people {m('n'):.0f}")
    for a, b in (("stand", "classic"), ("walk", "classic"), ("classic", "random")):
        print(f"{a} lower avg than {b} in {sum(x['avg'] < y['avg'] for x, y in zip(res[a], res[b]))} of {games}")
    # self-check: everyone gets off exactly once; an empty escalator ride takes LEN ticks for a stander
    g = play("stand", random.Random(1))
    assert g["n"] > 0
    solo = play("stand", random.Random(2), arrive=0.02)
    assert solo["n"] > 0 and abs(solo["avg"] - LEN / 2) < 1, solo["avg"]   # quiet: no queue, 30 s ride
