"""Piece Hunt: doing a 1,000-piece jigsaw puzzle, made for HybridAi Day 74 (Jan 2, puzzle season).

A simple game model, not a study of real people. The puzzle is 40 x 25 = 1,000 pieces. Its picture is a
landscape: a sky across the top (a wavy skyline, 8-12 rows deep) and 5-7 other colour areas below it
(hills, trees, a lake...: random patches). A piece that touches another colour area shows two colours.

One TRY = picking up one piece and testing it in one spot. When a bot digs through a pile for the piece
that fits a spot, it tests pieces in random order and never tests the same one twice for that spot, so
finding it in a pile of n costs 1..n tries (n/2 on average). A pile shrinks as its pieces are placed.
Sorting costs one try per piece (one look at each piece).

Bots:
  dig      dump and dig: no sorting; for every spot, dig through all the loose pieces
  edges    edges first: sort out the flat-edged pieces (1,000 looks), build the frame from them,
           then fill the inside digging through the rest
  colors   colour piles: sort every piece into a pile by colour (1,000 looks; a two-colour piece goes in
           one of its two piles at random), then fill the picture area by area, digging in that area's
           pile first (and the other pile if the piece isn't there)
  both     edges + colours: one look per piece sorts it by edge and colour; frame first, then the inside
           area by area from colour piles
  grab     grab and try: pick up a random loose piece and try it in every open spot next to what's built;
           if it fits nowhere, put it back and grab another

Score: total tries to finish the puzzle (lower is better).

usage: python3 games/piece_hunt.py [puzzles] [seed]
"""
import random, sys

PW, PH = 40, 25
N = PW * PH
BOTS = ["dig", "edges", "colors", "both", "grab"]

def make_puzzle(rng):
    """region[y][x]: 0 = sky, 1..k = other areas."""
    base = rng.uniform(8, 12)
    ph1, ph2 = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
    a1, a2 = rng.uniform(1, 2.5), rng.uniform(0.5, 1.5)
    import math
    sky = [base + a1 * math.sin(x / 6.0 + ph1) + a2 * math.sin(x / 2.7 + ph2) for x in range(PW)]
    k = rng.randint(5, 7)
    seeds = [(rng.uniform(0, PW), rng.uniform(base, PH)) for _ in range(k)]
    region = [[0] * PW for _ in range(PH)]
    for y in range(PH):
        for x in range(PW):
            if y < sky[x]:
                region[y][x] = 0
            else:
                region[y][x] = 1 + min(range(k), key=lambda i: (seeds[i][0] - x) ** 2 + 2.0 * (seeds[i][1] - y) ** 2)
    return region

def pieces(region, rng):
    """Per piece (index y*PW+x): (region, second colour or None, is_edge)."""
    out = []
    for y in range(PH):
        for x in range(PW):
            r = region[y][x]
            other = sorted({region[y2][x2] for x2, y2 in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                            if 0 <= x2 < PW and 0 <= y2 < PH and region[y2][x2] != r})
            two = rng.choice(other) if other else None
            edge = x == 0 or y == 0 or x == PW - 1 or y == PH - 1
            out.append((r, two, edge))
    return out

def dig(rng, n):
    return rng.randint(1, n)

def solve_piles(P, rng, use_edges, use_colors):
    """Returns (total tries, placement order [(piece, tries so far)], tries spent per region)."""
    tries = 0
    order = []
    per_region = {}
    if use_edges or use_colors:
        tries += N   # one look per piece to sort
    pile_of = {}
    for i, (r, two, edge) in enumerate(P):
        e = edge if use_edges else False
        c = (r if two is None or rng.random() < 0.5 else two) if use_colors else 0
        if e:
            c = -1  # the frame pieces stay one pile
        pile_of[i] = (e, c)
    left = {}
    for i, k_ in pile_of.items():
        left[k_] = left.get(k_, 0) + 1
    spots = list(range(N))
    rng.shuffle(spots)
    areas = sorted({P[i][0] for i in range(N)})
    rng.shuffle(areas)
    rank = {a: j for j, a in enumerate(areas)}
    def key(i):
        frame = use_edges and P[i][2]
        return (0 if frame else 1, 0 if (frame or not use_colors) else rank[P[i][0]])
    spots.sort(key=key)   # frame first, then area by area (random order within: stable sort)
    for i in spots:
        r, two, edge = P[i]
        home = pile_of[i]
        first = (True, -1) if (use_edges and edge) else ((False, r) if use_colors else (False, 0))
        if home == first:
            cost = dig(rng, left[home])
        else:   # not in the pile I expected: dig all of that one, then find it in the other
            cost = left.get(first, 0) + dig(rng, left[home])
        left[home] -= 1
        tries += cost
        per_region[r] = per_region.get(r, 0) + cost
        order.append((i, tries))
    return tries, order, per_region

def solve_grab(P, rng):
    tries = 0
    placed = set()
    frontier = set()
    loose = N
    order = []
    def add(i):
        nonlocal loose
        placed.add(i)
        frontier.discard(i)
        loose -= 1
        x, y = i % PW, i // PW
        for x2, y2 in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= x2 < PW and 0 <= y2 < PH:
                j = y2 * PW + x2
                if j not in placed:
                    frontier.add(j)
    first = rng.randrange(N)
    tries += 1
    add(first)
    order.append((first, tries))
    while loose:
        F = len(frontier)
        p = F / loose
        # pieces grabbed that fit nowhere (geometric), each tested in all F open spots
        fails = 0
        while rng.random() >= p:
            fails += 1
        tries += fails * F + rng.randint(1, F)
        i = rng.choice(sorted(frontier))
        add(i)
        order.append((i, tries))
    return tries, order, {}

def play(bot, seed, trace=False):
    rng = random.Random(seed)
    region = make_puzzle(rng)
    P = pieces(region, rng)
    if bot == "grab":
        t, order, per = solve_grab(P, rng)
    else:
        t, order, per = solve_piles(P, rng, bot in ("edges", "both"), bot in ("colors", "both"))
    if trace:
        return {"tries": t, "order": order, "region": region, "per_region": per, "pieces": P}
    return t

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 74
    tot = {b: [] for b in BOTS}
    sky_share, sky_size, two_share, edge_n = [], [], [], 0
    wins = {b: 0 for b in BOTS}
    for g in range(n):
        s = seed * 100000 + g
        res = {}
        for b in BOTS:
            r = play(b, s, trace=True)
            res[b] = r["tries"]
            tot[b].append(r["tries"])
            if b == "colors":
                sky_share.append(r["per_region"].get(0, 0) / (r["tries"] - N))
                sky_size.append(sum(1 for p in r["pieces"] if p[0] == 0))
                two_share.append(sum(1 for p in r["pieces"] if p[1] is not None) / N)
                edge_n = sum(1 for p in r["pieces"] if p[2])
        wins[min(res, key=res.get)] += 1
    print(f"{n} puzzles of {N} pieces ({PW}x{PH}), seed {seed}; edge pieces {edge_n}")
    for b in BOTS:
        v = sorted(tot[b])
        print(f"  {b:7s} avg {sum(v)/n:10,.0f}  median {v[n//2]:10,.0f}  min {v[0]:9,}  max {v[-1]:9,}  fewest {wins[b]}")
    d = sum(tot['dig']) / n
    for b in BOTS:
        print(f"  {b:7s} vs dig: {100*(1 - sum(tot[b])/n/d):+.1f}% fewer")
    print(f"  colors: sky share of digging tries {100*sum(sky_share)/n:.1f}%, sky pieces avg {sum(sky_size)/n:.0f}, two-colour pieces {100*sum(two_share)/n:.1f}%")

if __name__ == "__main__":
    main()
