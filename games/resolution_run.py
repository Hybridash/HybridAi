"""Resolution Run: keeping a New Year's resolution for a year, made for HybridAi Day 72 (New Year's Eve).

A simple game model, not a study of real people. The resolution: practice something every day in 2027
(Jan 1 2027 is a Friday). Each day a bot plans some minutes; whether it actually does them depends on:
  - spare energy that day: random, average 40, never below 0 (busy days, lazy days)
  - January boost: energy x 1.6 on Jan 1, fading back to x 1.0 (halves every 3 weeks)
  - three rough weeks a year at random times (sick, travel, deadlines): energy x 0.3
  - habit strength H (0..1): the effort a session takes is minutes x (1 - 0.6 H). A done day grows H
    (H += 0.03 (1 - H)), a missed day shrinks it (H x 0.9)
A day counts as done if effort <= energy (all planned minutes are done) else it is a missed day (0 minutes).
Every bot gives up for good after 14 missed days in a row (the resolution is dead).

Bots (what they plan each day):
  big      go big: 60 minutes every day
  tiny     start tiny: 5 minutes, +5 after every week with 5+ done days, up to 60
  twice    never miss twice: 30 minutes; the day after a miss, only 5
  weekday  weekends off: 45 minutes Monday to Friday, nothing planned on weekends (not a miss)
  streak   streak or nothing: 30 minutes every day, but quits the first time a streak of 7+ days breaks

Score: total minutes done in the year; still going on Dec 31.

usage: python3 games/resolution_run.py [years] [seed]
"""
import random, sys

DAYS = 365
BOTS = ["big", "tiny", "twice", "weekday", "streak"]
QUIT_GAP = 14

def make_year(rng):
    energy = [max(0.0, rng.gauss(40, 18)) for _ in range(DAYS)]
    rough = set()
    for _ in range(3):
        s = rng.randrange(0, DAYS - 7)
        rough.update(range(s, s + 7))
    for d in range(DAYS):
        energy[d] *= 1 + 0.6 * 0.5 ** (d / 21.0)
        if d in rough:
            energy[d] *= 0.3
    return energy, rough

def play(bot, seed, trace=False):
    """One year for one bot (same year for every bot with the same seed).
    Returns {"minutes", "done", "quit" (day index or None), "days": per-day (planned, done_minutes, state)}."""
    rng = random.Random(seed)
    energy, rough = make_year(rng)
    H, plan_tiny, week_done = 0.0, 5, 0
    miss_run, streak, best_streak = 0, 0, 0
    total, done_days, quit_day = 0, 0, None
    prev_missed = False
    days = []
    for d in range(DAYS):
        wd = (d + 4) % 7   # 0 = Monday; Jan 1 2027 is a Friday
        if quit_day is not None:
            days.append((0, 0, "quit")); continue
        if bot == "big": plan = 60
        elif bot == "tiny": plan = plan_tiny
        elif bot == "twice": plan = 5 if prev_missed else 30
        elif bot == "weekday": plan = 45 if wd < 5 else 0
        else: plan = 30
        if plan == 0:
            days.append((0, 0, "off"))
            state = "off"
        elif plan * (1 - 0.6 * H) * 1.0 <= energy[d]:
            total += plan; done_days += 1
            H += 0.03 * (1 - H)
            miss_run, prev_missed = 0, False
            streak += 1; best_streak = max(best_streak, streak)
            state = "done"
            days.append((plan, plan, state))
        else:
            H *= 0.9
            miss_run += 1; prev_missed = True
            broke = streak
            streak = 0
            state = "miss"
            days.append((plan, 0, state))
            if miss_run >= QUIT_GAP or (bot == "streak" and broke >= 7):
                quit_day = d
        if bot == "tiny":
            week_done += state == "done"
            if wd == 6:   # Sunday: end of the week
                if week_done >= 5: plan_tiny = min(60, plan_tiny + 5)
                week_done = 0
    r = {"minutes": total, "done": done_days, "quit": quit_day, "best_streak": best_streak}
    if trace:
        r["days"] = days
        r["rough"] = sorted(rough)
    return r

if __name__ == "__main__":
    years = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 72
    S = {b: {"min": 0, "done": 0, "alive": 0, "quit": [], "jan": 0, "best": 0} for b in BOTS}
    for k in range(years):
        rs = {b: play(b, seed * 100000 + k, trace=True) for b in BOTS}
        top = max(BOTS, key=lambda b: rs[b]["minutes"])
        S[top]["best"] += 1
        for b in BOTS:
            r = rs[b]
            S[b]["min"] += r["minutes"]; S[b]["done"] += r["done"]
            S[b]["jan"] += sum(x[1] for x in r["days"][:31])
            if r["quit"] is None: S[b]["alive"] += 1
            else: S[b]["quit"].append(r["quit"])
    print(f"{years} years, seed {seed}")
    for b in sorted(BOTS, key=lambda b: -S[b]["min"]):
        q = sorted(S[b]["quit"])
        med = q[len(q) // 2] if q else None
        print(f"  {b:8s} {S[b]['min'] / years:7.0f} min/yr ({S[b]['min'] / years / 60:5.1f} h)  done days {S[b]['done'] / years:5.1f}"
              f"  Jan {S[b]['jan'] / years:5.0f} min  still going Dec 31 {S[b]['alive'] / years * 100:5.1f}%"
              f"  median quit day {med}  most minutes {S[b]['best']}")
