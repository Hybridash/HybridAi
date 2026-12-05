"""Gift Grab: a holiday gift swap with stealing, made for HybridAi Day 50.

Rules: 8 players sit in a random order, 8 wrapped gifts sit in a pile. Each gift is worth a random
whole number from 1 to 100 (everyone values it the same). On a turn a player either opens a wrapped
gift (and keeps it) or steals an opened gift from someone else. A player who is stolen from takes the
next turn right away, and can't steal straight back the gift that was just taken. A gift is locked
after it has been stolen 3 times. The round passes to the next seat when someone opens a gift.
At the end everyone keeps what they hold. Score = the value of your gift.

Bots (only the open-or-steal choice differs; a stealer always takes the best gift it may take):
  opener   always opens a wrapped gift
  thief    always steals the best gift it may take (opens only if there is none)
  half     steals only if the best gift it may take is worth more than 50 (a wrapped gift's average)
  picky    steals only if the best gift it may take is worth 80 or more
  coin     flips a coin: steal or open

usage: python3 games/gift_grab.py [parties] [seed]
"""
import random, sys

PLAYERS = 8
LOCK = 3
BOTS = ["opener", "thief", "half", "picky", "coin"]

def wants_steal(bot, best, rng):
    if best is None or bot == "opener":
        return False
    if bot == "thief":
        return True
    if bot == "half":
        return best > 50
    if bot == "picky":
        return best >= 80
    if bot == "coin":
        return rng.random() < 0.5
    raise ValueError(bot)

def play(seats, rng, trace=False):
    """seats: bot name per seat, in turn order. Returns final value per seat (and an event log)."""
    n = len(seats)
    pile = [rng.randint(1, 100) for _ in range(n)]
    held = [None] * n              # gift id held by each seat
    val, steals = {}, {}           # gift id -> value / times stolen
    log = []
    nxt = 0                        # next gift id to open
    for turn in range(n):
        p, banned = turn, None
        while True:
            # gifts p may take: opened, held by someone else, not locked, not the one just taken from p
            ok = [g for s, g in enumerate(held) if g is not None and s != p and steals[g] < LOCK and g != banned]
            best = max(ok, key=lambda g: val[g]) if ok else None
            if nxt < n and not wants_steal(seats[p], None if best is None else val[best], rng):
                held[p] = nxt; val[nxt] = pile[nxt]; steals[nxt] = 0; nxt += 1
                if trace: log.append(("open", p, held[p], val[held[p]], None, list(held), dict(steals)))
                break
            if best is None:       # nothing to take and nothing wrapped: can't happen (p holds nothing yet)
                raise RuntimeError("stuck")
            victim = held.index(best)
            held[victim], held[p] = None, best
            steals[best] += 1
            if trace: log.append(("steal", p, best, val[best], victim, list(held), dict(steals)))
            p, banned = victim, best
    out = {"score": [val[g] for g in held], "values": pile}
    if trace:
        out["log"] = log
    return out

def run(parties, seed, mix=None):
    """Each party: 8 seats drawn from the bots (every bot at least once), random seat order."""
    rng = random.Random(seed)
    tot = {b: [0, 0] for b in BOTS}           # sum of scores, seats played
    seat = [[0, 0] for _ in range(PLAYERS)]
    best_gift = {b: 0 for b in BOTS}          # times this bot ended holding the party's best gift
    for _ in range(parties):
        seats = list(BOTS) + [rng.choice(BOTS) for _ in range(PLAYERS - len(BOTS))] if mix is None else list(mix)
        rng.shuffle(seats)
        g = play(seats, rng)
        top = max(g["score"])
        for i, (b, s) in enumerate(zip(seats, g["score"])):
            tot[b][0] += s; tot[b][1] += 1
            seat[i][0] += s; seat[i][1] += 1
            best_gift[b] += s == top
    return tot, seat, best_gift

if __name__ == "__main__":
    parties = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    # self-checks: everyone ends with exactly one gift; openers only ever open
    for k in range(500):
        r = random.Random(k)
        seats = [r.choice(BOTS) for _ in range(PLAYERS)]
        g = play(seats, random.Random(k), trace=True)
        assert sorted(g["score"]) == sorted(g["values"]), g
        assert all(e[6][e[2]] <= LOCK for e in g["log"])
    g = play(["opener"] * PLAYERS, random.Random(1), trace=True)
    assert all(e[0] == "open" for e in g["log"]) and g["score"] == g["values"]
    tot, seat, bg = run(parties, seed)
    print(f"{parties} parties, {PLAYERS} players, seed {seed}")
    for b in sorted(BOTS, key=lambda b: -tot[b][0] / tot[b][1]):
        s, c = tot[b]
        print(f"{b:7s} avg gift {s / c:5.1f}  ({c} seats)  ended with the best gift {bg[b]} times")
    print("by seat (1 = goes first):", "  ".join(f"{i + 1}:{s / c:.1f}" for i, (s, c) in enumerate(seat)))
