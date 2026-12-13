"""Snow Fort: an original snowball fight game, made for HybridAi Day 56.

Rules (game rules, a simple model):
  Two players start 16 m apart. Time runs in ticks of 0.1 s; both act at the same time.
  Actions (durations jitter +-20%):
    make   crouch and pack one snowball: 1.5 s (holds up to 6)
    build  crouch and add one block to your wall: 2.0 s (wall max 4 blocks; the wall stays where you built it)
    throw  stand up and throw: 0.6 s, ball flies 0.5 s (needs a ball)
    step   walk 1 m toward the other player: 0.5 s (leaves any wall behind)
  A ball arriving at its target:
    - target crouched behind its own standing wall (wall has 1+ blocks and they haven't walked away):
      the wall takes it, one block breaks
    - otherwise it hits with chance clamp(1.15 - distance/20, 0.15, 0.95), halved if the target is crouched
  First player hit 3 times loses. After 120 s, fewer hits wins; equal hits = draw.

Bots:
  quick    make one, throw it, repeat
  fort     build a 4-block wall first, then make/throw from behind it; rebuilds when the wall is gone
  pile     make 6 balls first, then throw all 6 back to back, repeat
  charge   walk to 5 m away, then make/throw

usage: python3 games/snow_fort.py [games per pairing] [seed]
"""
import sys, random

BOTS = ["quick", "fort", "pile", "charge"]
DT, START, HITS, LIMIT = 0.1, 16.0, 3, 120.0
DUR = {"make": 1.5, "build": 2.0, "throw": 0.6, "step": 0.5}
CROUCH = {"make", "build"}

def hit_chance(dist, crouched):
    p = min(0.95, max(0.15, 1.15 - dist / 20))
    return p / 2 if crouched else p

class P:
    def __init__(s, bot, x):
        s.bot, s.x, s.balls, s.wall, s.wall_x, s.hits = bot, x, 0, 0, x, 0
        s.act, s.left, s.dump = None, 0.0, False

def choose(p, dist):
    b = p.bot
    if b == "charge" and dist > 5.0:
        return "step"
    if b == "fort" and (p.wall < 4 and not p.built_once or p.wall == 0):
        return "build"
    if b == "pile":
        if p.dump and p.balls > 0:
            return "throw"
        p.dump = False
        if p.balls >= 6:
            p.dump = True
            return "throw"
        return "make"
    return "throw" if p.balls > 0 else "make"

def play(a, b, g, trace=False):
    ps = [P(a, 0.0), P(b, START)]
    for p in ps:
        p.built_once = False
    flying, t, log = [], 0.0, []
    while t < LIMIT and all(p.hits < HITS for p in ps):
        dist = abs(ps[1].x - ps[0].x)
        for i, p in enumerate(ps):
            if p.left <= 0:
                p.act = choose(p, dist)
                p.left = DUR[p.act] * g.uniform(0.8, 1.2)
        for i, p in enumerate(ps):
            p.left -= DT
            if p.left <= 0:
                o = ps[1 - i]
                if p.act == "make":
                    p.balls = min(6, p.balls + 1)
                elif p.act == "build":
                    if p.wall_x != p.x:
                        p.wall, p.wall_x = 0, p.x
                    p.wall = min(4, p.wall + 1)
                    if p.wall == 4:
                        p.built_once = True
                elif p.act == "throw":
                    p.balls -= 1
                    flying.append([t + 0.5, 1 - i])
                    if trace:
                        log.append((t, "throw", i))
                elif p.act == "step":
                    p.x += 1.0 if i == 0 else -1.0
        t = round(t + DT, 1)
        for f in [f for f in flying if f[0] <= t]:
            flying.remove(f)
            q = ps[f[1]]
            crouched = q.act in CROUCH and q.left > 0
            if crouched and q.wall > 0 and q.wall_x == q.x:
                q.wall -= 1
                res = "wall"
            elif g.random() < hit_chance(abs(ps[1].x - ps[0].x), crouched):
                q.hits += 1
                res = "hit"
            else:
                res = "miss"
            if trace:
                log.append((t, f[1], res))
        if trace:
            log.append((t, "state", [(p.x, p.act, p.balls, p.wall, p.wall_x, p.hits) for p in ps]))
    h0, h1 = ps[0].hits, ps[1].hits
    win = 0 if h1 > h0 else 1 if h0 > h1 else None
    return (win, round(t, 1), h0, h1, log) if trace else (win, round(t, 1), h0, h1)

def matchup(a, b, n, seed):
    """n games with a on the left, n with b on the left; returns a's wins, b's wins, draws."""
    g = random.Random(seed)
    wa = wb = dr = 0
    for k in range(2 * n):
        left, right = (a, b) if k % 2 == 0 else (b, a)
        w = play(left, right, g)[0]
        if w is None:
            dr += 1
        elif (w == 0) == (k % 2 == 0):
            wa += 1
        else:
            wb += 1
    return wa, wb, dr

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 56
    total = {b: [0, 0, 0] for b in BOTS}
    for i, a in enumerate(BOTS):
        for b in BOTS[i + 1:]:
            wa, wb, dr = matchup(a, b, n, seed)
            print(f"{a:6s} vs {b:6s}: {wa:5d} - {wb:5d}  draws {dr}")
            total[a][0] += wa; total[a][1] += wb; total[a][2] += dr
            total[b][0] += wb; total[b][1] += wa; total[b][2] += dr
    for b, (w, l, d) in sorted(total.items(), key=lambda x: -x[1][0]):
        print(f"{b:6s} won {w:5d}  lost {l:5d}  draws {d:4d}  ({w / (w + l + d):.1%})")
    # self-check: hit chance bounds and a game always ends
    assert hit_chance(100, False) == 0.15 and hit_chance(0, False) == 0.95 and hit_chance(0, True) == 0.475
    r = play("quick", "quick", random.Random(1))
    assert r[1] <= LIMIT + DT and (max(r[2], r[3]) == HITS or r[1] >= LIMIT)
    print("self-check ok")
