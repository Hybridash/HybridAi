"""Heat Dial: an original thermostat game, made for HybridAi Day 52.

Rules:
  One house on a winter day. Outside temperature: a random daily mean from 10 to 40 F, swinging
  +-8 F (coldest 6 AM, warmest 3 PM) plus slow random drift. Inside cools toward outside:
  dT/dt = -(T - out) / TAU. A simple on/off furnace adds HEAT F/hour while it runs; its output
  never changes with the setting. The thermostat turns it on below set - 0.5 F and off above set + 0.5 F.
  Each day is simulated twice in a row (minute steps) and only day 2 is scored, so the start doesn't matter.
  Schedule: asleep 10 PM - 6 AM, away 8 AM - 6 PM, home and awake 6-8 AM and 6-10 PM.

Score: furnace hours on day 2 (fuel) and cold minutes: home and awake with the house under 66 F.

Bots (thermostat settings):
  steady   68 F all day
  night    60 F while asleep, else 68
  off      heat off while away, else 68
  blast    like off, but on getting home cranks it to 85 F "to heat faster" and turns it back to 68 F
           once the house feels warm (74 F)
  planner  60 F while asleep or away, back to 68 F 90 minutes before waking and before getting home

usage: python3 games/heat_dial.py [days] [seed]
"""
import sys
import numpy as np

TAU, HEAT, BAND = 25.0, 6.0, 0.5       # house cooling time constant (h), furnace F/hour, thermostat band
COMFY, COLD = 68.0, 66.0
BOTS = ["steady", "night", "off", "blast", "planner"]
M = 24 * 60

def setpoint(bot, m):
    """Setting (F, or None = heat off) at minute-of-day m."""
    h = m / 60
    asleep, away = h >= 22 or h < 6, 8 <= h < 18
    if bot == "steady":
        return COMFY
    if bot == "night":
        return 60.0 if asleep else COMFY
    if bot == "off":
        return None if away else COMFY
    if bot == "blast":
        return None if away else COMFY     # the 85 F crank is handled in play()
    if bot == "planner":
        return COMFY if (4.5 <= h < 8 or 16.5 <= h < 22) else 60.0
    raise ValueError(bot)

def outside(days, seed):
    """Outdoor temp per minute for 2 days, shape (days, 2*M)."""
    g = np.random.default_rng(seed)
    mean = g.uniform(10, 40, (days, 1))
    t = np.arange(2 * M) / 60.0
    # coldest at 6 AM, warmest at 3 PM: half-cosines between them
    hh = t % 24
    rise = (hh >= 6) & (hh < 15)
    ph = np.where(rise, (hh - 6) / 9, (np.where(hh >= 15, hh - 15, hh + 9)) / 15)
    swing = np.where(rise, -8 * np.cos(np.pi * ph), 8 * np.cos(np.pi * ph))
    drift = np.cumsum(g.normal(0, 0.08, (days, 2 * M)), axis=1)
    return mean + swing + drift

def play(bot, days=1000, seed=52, trace=False):
    out = outside(days, seed)
    T = np.full(days, COMFY)
    on = np.zeros(days, bool)
    fuel = np.zeros(days)
    cold = np.zeros(days)
    tr = []
    cranked = np.zeros(days, bool)       # blast: still at 85 F
    sets = [setpoint(bot, m) for m in range(M)]
    for i in range(2 * M):
        m = i % M
        s = sets[m]
        if bot == "blast" and m == 18 * 60:
            cranked[:] = True
        if bot == "blast" and s is not None:
            cranked &= T < 74.0
            s = np.where(cranked, 85.0, s)
        if s is None:
            on[:] = False
        else:
            on = np.where(T < s - BAND, True, np.where(T > s + BAND, False, on))
        T = T + ((out[:, i] - T) / TAU + on * HEAT) / 60.0
        if i >= M:
            fuel += on / 60.0
            h = m / 60
            if (6 <= h < 8 or 18 <= h < 22):
                cold += T < COLD
            if trace:
                tr.append((T.copy(), on.copy(), out[:, i].copy()))
    res = {"fuel": fuel, "cold": cold}
    if trace:
        res["T"] = np.array([x[0] for x in tr]).T
        res["on"] = np.array([x[1] for x in tr]).T
        res["out"] = np.array([x[2] for x in tr]).T
    return res

if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 52
    res = {b: play(b, days, seed) for b in BOTS}
    base = res["steady"]["fuel"].mean()
    for b in BOTS:
        f, c = res[b]["fuel"], res[b]["cold"]
        print(f"{b:8s} furnace {f.mean():5.2f} h/day ({100 * (f.mean() / base - 1):+6.1f}% vs steady)   "
              f"cold {c.mean():5.1f} min/day   days with any cold {int((c > 0).sum())}")
    # blast vs off: when does each first reach 66 after getting home?
    for b in ("off", "blast"):
        r = play(b, 50, seed, trace=True)
        first = [(np.argmax(row[18 * 60:] >= COLD)) for row in r["T"]]
        print(f"{b}: minutes after 6 PM to reach {COLD:.0f} F (first 50 days): mean {np.mean(first):.1f}")
    # self-check: furnace off and outside flat -> exponential cooling
    T0, o = 68.0, 30.0
    T = T0
    for _ in range(600):
        T += ((o - T) / TAU) / 60.0
    assert abs(T - (o + (T0 - o) * np.exp(-10 / TAU))) < 0.05, T
    print("self-check ok")
