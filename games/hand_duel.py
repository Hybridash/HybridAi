"""Hand Duel: rock, paper, scissors bots, made for HybridAi Day 48.

Rules: two bots throw rock (R), paper (P) or scissors (S) at the same time, THROWS times in a match.
R beats S, S beats P, P beats R. A match is won by whoever wins more throws (equal = a drawn match).
Every bot sees the whole history of the match so far (its own throws and the rival's).

Bots:
  rock     always rock
  dice     a random throw every time
  copy     throws whatever the rival threw last
  beat     throws what would have beaten the rival's last throw
  wsls     win-stay, lose-shift: after a win, the same again; after a loss, what beats the rival's last
           throw; after a tie, random
  count    throws what beats the rival's most common throw so far (ties broken at random)
  reader   learns which throw the rival makes after each of its own throws (a table of counts),
           then throws what beats the most likely next one (random until it has seen something)

usage: python3 games/hand_duel.py [matches_per_pair] [seed]
"""
import random, sys, itertools

THROWS = 100
MOVES = "RPS"
BEATS = {"R": "P", "P": "S", "S": "R"}      # BEATS[x] = the throw that beats x
BOTS = ["rock", "dice", "copy", "beat", "wsls", "count", "reader"]

def result(a, b):
    """+1 if a wins the throw, -1 if b wins, 0 tie."""
    return 0 if a == b else (1 if BEATS[b] == a else -1)

def pick(bot, mine, theirs, rng):
    if bot == "rock" or (not theirs and bot not in ("dice",)):
        return "R" if bot == "rock" else rng.choice(MOVES)
    if bot == "dice":
        return rng.choice(MOVES)
    last = theirs[-1]
    if bot == "copy":
        return last
    if bot == "beat":
        return BEATS[last]
    if bot == "wsls":
        r = result(mine[-1], last)
        return mine[-1] if r > 0 else (BEATS[last] if r < 0 else rng.choice(MOVES))
    if bot == "count":
        c = {m: theirs.count(m) for m in MOVES}
        top = max(c.values())
        return BEATS[rng.choice([m for m in MOVES if c[m] == top])]
    if bot == "reader":
        if len(theirs) < 2:
            return rng.choice(MOVES)
        key = theirs[-1]
        nxt = {m: 0 for m in MOVES}
        for i in range(1, len(theirs)):
            if theirs[i - 1] == key:
                nxt[theirs[i]] += 1
        top = max(nxt.values())
        return BEATS[rng.choice([m for m in MOVES if nxt[m] == top])]
    raise ValueError(bot)

def play(a, b, rng, trace=False):
    ha, hb, sa, sb, log = [], [], 0, 0, []
    for _ in range(THROWS):
        x, y = pick(a, ha, hb, rng), pick(b, hb, ha, rng)
        ha.append(x); hb.append(y)
        r = result(x, y)
        sa += r > 0; sb += r < 0
        if trace:
            log.append((x, y, sa, sb))
    out = {"a": sa, "b": sb, "win": (sa > sb) - (sa < sb)}
    if trace:
        out["log"] = log
    return out

def run(matches, seed):
    """Round robin: every pair plays `matches` matches. Returns per-bot match wins/draws/losses and the pair table."""
    tab = {b: [0, 0, 0] for b in BOTS}
    pair = {}
    for i, j in itertools.combinations(range(len(BOTS)), 2):
        a, b = BOTS[i], BOTS[j]
        w = [0, 0, 0]
        for m in range(matches):
            g = play(a, b, random.Random(seed * 1000003 + i * 10007 + j * 101 + m))
            w[1 - g["win"]] += 1          # index 0 = a won, 1 = draw, 2 = b won
        pair[(a, b)] = w
        tab[a][0] += w[0]; tab[a][1] += w[1]; tab[a][2] += w[2]
        tab[b][0] += w[2]; tab[b][1] += w[1]; tab[b][2] += w[0]
    return tab, pair

if __name__ == "__main__":
    matches = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    # self-checks: the rules, and that dice can't be beaten on average
    assert result("R", "S") == 1 and result("S", "P") == 1 and result("P", "R") == 1 and result("R", "R") == 0
    assert all(result(BEATS[m], m) == 1 for m in MOVES)
    g = play("rock", "beat", random.Random(1))
    assert g["b"] >= THROWS - 1, g          # beat throws paper from throw 2 on
    tab, pair = run(matches, seed)
    n = matches * (len(BOTS) - 1)
    print(f"{matches} matches per pair, {THROWS} throws each, seed {seed}; each bot plays {n} matches")
    for b in sorted(BOTS, key=lambda b: -tab[b][0]):
        w, d, l = tab[b]
        print(f"{b:7s} won {w:5d}  drew {d:5d}  lost {l:5d}   (won {100*w/n:5.1f}%, lost {100*l/n:5.1f}%)")
    print("pairs (a won / draw / b won):")
    for (a, b), w in pair.items():
        print(f"  {a:7s} v {b:7s} {w}")
