"""Draws every frame of a video from a spec + timeline, in the HybridAi style.

usage:
  python3 render.py <spec.json> <workdir> part <i> <n>     render frames part i of n -> part{i}.mp4
  python3 render.py <spec.json> <workdir> still <t> [<t>...] save still_<t>.png for checking
  python3 render.py <spec.json> <workdir> cover <out.png>     toon Shorts: the opening frame (bot + headline)

Scene types (each scene also has "lines": the narration):
  title     kicker, title, sub
  bignum    label, value, sub, color, count (true = count up to a number)
  list      title, items: [str | {text, mark: x|check, color}]
  bars      title, bars: [{label, frac (0-1), display}]
  terminal  title, log: [[text, color]], fs (font px, optional)
  chart     title, x: [labels], y: [numbers], unit, ymin (optional axis floor), point_colors: [color per point] (bigger dots),
            legend: [[label, color]] drawn under the axis
  statement text, color, sub
  posted    title, start, end (ISO dates), empty: [ISO dates with no Short], late: [ISO dates posted late],
            keys ([[sec into scene, days shown], ...]), focus: [from, to] (outlined range), caption: a month x day
            grid of every day of the channel (green = a Short aired, red = none, amber = aired late) that fills in
  cal       title, days: [{n, m, mark: check|x, color, note, line}], cols: a calendar strip of day cards
  search    title, queries: [{q, note, line}], result: the YouTube search bar types each query
            in turn; earlier ones stack below it with their note (e.g. a % share)
  game      title, bot, seed, tps (ticks/sec, default 30), tail (only replay the last N walls),
            caption: replays a real game of games/gap_runner.py (Gap Runner), drawn live
  pop       title, seed, bag (index of the bag in play(bot, bag+1, seed)), upto (game seconds), keys ([[sec into
            scene, game sec], ...]), marks: [{bot, name, color}]: replays one real bag of games/pop_stop.py (Pop Stop):
            300 kernels (grey unpopped, white popped, brown burnt), pops-per-second strip, each bot's stop line + score
  flat      title, seed, hunt (index: play(bot, hunt+1, seed, trace=True)[-1]), upto (apartments shown), keys
            ([[sec into scene, shown], ...]), look (shade the first N: the 37% rule's look-only part), marks:
            [{bot, name, color}]: replays one real hunt of games/flat_hunt.py (Flat Hunt): 20 apartment cards
            revealed in order (score 1-100), each bot's pick ringed in its color, the best one green at the end
  heat      title, a, b (bots), seed (day = play(bot, 1, seed, trace=True)), from, upto (hours of day), keys
            ([[sec into scene, hour], ...] clock sync), mark, mark_label, name_a/b, color_a/b, tmin, tmax:
            replays one real day of games/heat_dial.py (Heat Dial): indoor temp lines, furnace on/off, fuel hours
  maze      title, bot (random|hand|memory), seed, loops, sps (steps/sec), trail, caption,
            banner, banner_at: replays a real run of games/maze_bots.py (exit = green cell)
  dice      title, bot, seed, rps (rolls/sec, default 1.2), caption: replays one real turn of
            games/bust_dice.py (Bust Dice): dice land in a row, pot counts up, repeat = BUST
  catch     title, bot (random|chaser|dodger|learner), seed, train (learner practice games, trained
            with seed 12), tps (ticks/sec, default 4), from, upto (tick window), caption: replays a
            real game of games/sky_catch.py (Sky Catch): coins and bombs fall, the player catches
  forage    title, bot ("greedy" or a genome [w_food, w_visited, w_center, w_straight]), board (seed
            for the board and the greedy bot's random moves), sps (moves/sec, default 10), caption:
            replays a real game of games/forager.py (Forager): pellets, sight diamond, trail, energy
  snake     title, bot (random|greedy|careful|cycle|shortcut), seed (game = play(bot, Random(seed))),
            sps (steps/sec, or "fit": end fit_end s (default 2) before the scene ends), from (start step), show_loop,
            caption: replays a real game of games/snake_bots.py (Tail Trap)
  sources   title, video (small caption under the title), rows: [{label, pct (0-100), views, color, line}]:
            a Studio-style "top traffic sources" card; 0% rows are drawn dim with an empty bar
  duel      title, a, b (bots), seed (game = play(a, b, Random(seed), trace=True)), sps (steps/sec or "fit"),
            name_a, name_b, color_a, color_b, caption: replays a real game of games/trail_duel.py (Trail Duel)
  notify    title, app, text, to (recipient line), note: a phone notification card slides in,
            bell icon rings; the "to" line and note reveal on lines 1 and 2
  grab      title, a, b (bots; a moves first), board (seed: board = new_board(Random(board))), seed
            (game = play(a, b, board, Random(seed))), mps (moves/sec or "fit", fit_end s), name_a, name_b,
            color_a, color_b, upto (stop after N moves), caption: replays a real game of games/cross_grab.py
            (Cross Grab): the allowed row + column glow, claimed cells fill with the claimer's color
  bid       title, a, b (bots), seed (game = play(a, b, Random(seed), trace=True)), rps (rounds/sec or "fit",
            fit_end s), name_a, name_b, color_a, color_b, caption: replays a real game of games/coin_bid.py
            (Coin Bid): the deck strip fills with who took each card, the prize card flips up, both bids
            reveal, the winner's coins drop
  curves    title, xmax, xunit (axis label, e.g. "days"), xticks: [numbers], ymax, unit, series: [{label,
            color, pts: [[x, y], ...], line (narration line that starts drawing it), end_label}]: real
            numbers over real time; each series draws itself left to right, dots on every checked point
  lift      title, bot, seed (game = play(bot, Random(seed), trace=True)), from, upto (tick window), tps
            (ticks/sec or "fit"), color, banner (shown while full and parked by waiting people), caption:
            replays a real game of games/lift_rush.py (Lift Rush): floors, waiting people, the car and its riders
  park      title, bot, seed (game = play(bot, Random(seed), trace=True)), from, upto (step window), sps
            (steps/sec or "fit", fit_end s), color, banner (shown once laps >= banner_at), caption: replays a real
            hunt in games/park_hunt.py (Park Hunt): 40 stalls, door on the left, the car drives left, laps count up
  split     title, a, b (bots), seed (game = play(a, b, Random(seed), trace=True)), upto (rounds), rps (rounds/sec
            or "fit", fit_end s), name_a, name_b, color_a, color_b: replays a real match of games/cookie_split.py
            (Cookie Split): one cell per round for each bot (green = shared, red = grabbed), cookie totals count up
  bus       title, bot, seed (game = play(bot, Random(seed), trace=True)), upto, tps (ticks/sec or "fit", fit_end s),
            color, show_passed, done, caption: replays a real commute in games/bus_or_walk.py (Bus or Walk):
            the road from depot to work, stops, buses, and me (dot; inside the bus once on it)
  lights    title, a, b (bots), seed (both play(bot, Random(seed), trace=True)), sps (game seconds per second
            or "fit", fit_end s), name_a, name_b, color_a, color_b, caption: replays a real drive in
            games/green_light.py (Green Light) on two roads with the same 9 lights; cars, speed, stops
  lanes     title, bot, seed (game = play(bot, Random(seed), trace=True)), upto, tps (ticks/sec or "fit", fit_end s),
            color, show_switches, done (end text), caption: replays a real trip in games/line_pick.py (Line Pick):
            4 checkout lanes, cashier speed on the left, each cart shows items left, our bot is ME
  vac       title, bot, seed (room = play(bot, Random(seed), trace=True)), upto (turns), tps (turns/sec or "fit",
            fit_end s), name, color, caption: replays a real run of games/robo_vac.py (Robo Vac): the room grid,
            furniture, cleaned cells fill in, the robot, % clean, bumps
  pizza     title, bot, seed (evening = play(bot, Random(seed), trace=True)), upto (minutes), mps (minutes/sec or
            "fit", fit_end s), name, color, watch (order id to ring), caption: replays a real evening of
            games/pizza_rush.py (Pizza Rush): 9x9 town, shop in the middle, waiting orders turn amber then red
            with age, the driver, delivered count, and the ringed order's wait
  board     title, bot, seed (game = play(bot, Random(seed), trace=True)), sps (game seconds/sec or "fit", fit_end s),
            name, color, caption: replays a real boarding in games/board_rush.py (Board Rush): the plane sideways
            (door left, seats A-C, aisle, D-F), seated passengers fill in, aisle walkers white, bag-stowers amber
  rain      title, a, b (bots), seed (both play(bot, Random(seed), trace=True): same rain, same wind), sps (game
            seconds/sec or "fit", fit_end s), name_a, name_b, color_a, color_b, caption: replays a real trip in
            games/rain_dash.py (Rain Dash): two side-view strips that follow each runner, drops, wind, drop count
  escal     title, bot, seed (game = play(bot, Random(seed), trace=True)), tps (ticks/sec or "fit", fit_end s),
            upto (last tick shown), name, color, caption: replays a real rush in games/step_rush.py (Step Rush):
            the escalator as two lanes of 60 steps (bottom left, top right), walkers amber, standers white,
            the queue at each lane's foot, people off the top
  merge     title, bot, seed (game = play(bot, Random(seed), trace=True)), sps (game seconds/sec or "fit", fit_end s),
            upto (last game second shown), name, color, caption: replays a real rush hour in games/lane_drop.py
            (Lane Drop): the whole road on a thin strip (cars red when crawling), a close-up of the work zone,
            jam length and cars through
  hand      title, a, b (bots), seed (game = play(a, b, Random(seed), trace=True)), upto (throws), rps (throws/sec
            or "fit", fit_end s), name_a, name_b, color_a, color_b, caption: replays a real match of
            games/hand_duel.py (Hand Duel, rock paper scissors): each bot's current throw drawn big, score
            counting up, and one cell per throw (green = won it, red = lost it, grey = tie)
  snow      title, a, b (bots; a on the left), seed (game = play(a, b, Random(seed), trace=True)), upto (game s),
            keys ([[sec into scene, game sec], ...]), name_a, name_b, color_a, color_b, caption: replays a real
            snowball fight of games/snow_fort.py (Snow Fort): side view, walls of blocks, balls in flight, HIT/WALL/miss,
            each player's action, balls, wall and hits taken
  sub       title, a, b (bots), seed (fleet: play(bot, seed, trace=True)), keys ([[sec into scene, shot], ...]),
            name_a, name_b, color_a, color_b, caption: replays one real fleet of games/sub_hunt.py (Sub Hunt) for two
            bots side by side: 10x10 sea, hidden subs faint, hits red, misses dots, sunk subs in the bot's color
  roll      title, a, b (bots), seed (yard: play(bot, seed, trace=True)), keys ([[sec into scene, game sec], ...]),
            name_a, name_b, color_a, color_b, caption: replays one real yard of games/snow_roll.py (Snow Roll) for two
            bots, one yard above the other: snow depth white, bare ground green, the ball grows with its kg
  ice       a, b (bots), seed (lake seed: play(bot, seed, trace=True)), upto (game minutes), keys ([[sec into scene,
            game minute], ...]), name_a, name_b, color_a, color_b, caption: replays a real day of games/ice_hole.py
            (Ice Hole): the lake from above, 12 holes, fish schools as dark patches, two anglers, fish and moves
  gift      title, seats (bot per seat, turn order), seed (party = play(seats, Random(seed), trace=True)), upto (events),
            eps (events/sec or "fit", fit_end s), names {bot: label}, colors {bot: color}, caption: replays a real
            party of games/gift_grab.py (Gift Grab, a gift swap with stealing): 8 seat cards with each one's gift
            value and steal dots (3 = locked), wrapped gifts left, and the latest open/steal
  hat       title, [game: name_hat (default) | couple_hat], bot, seed (draw = play(bot, Random(seed), trace=True)), keys ([[sec into scene, events shown], ...]
            or fit), highlight {name: color}, caption: replays one real Secret Santa draw of games/name_hat.py (Name Hat):
            name slips left in the hat, 8 friend cards with who each drew, own-name pulls in red
  exit      title, bots [a, b], seed (night = play(bots, seed, trace=True)), keys ([[sec into scene, game sec], ...]),
            names {bot: label}, colors {bot: color}, caption: replays one real night of games/fireworks_exit.py
            (Fireworks Exit): the plaza from above, river + fireworks at the top, the crowd as dots, a packed line
            at each gate (count shown), my two bots ringed, and a card per bot with its gate and time out
  puzzle    title (optional), bots [a, b], seed (puzzle = play(bot, seed, trace=True)), keys ([[sec into scene, tries], ...]),
            names {bot: label}, colors {bot: color}, caption: replays one real puzzle of games/piece_hunt.py (Piece Hunt)
            for two bots on one shared tries clock: a 40 x 25 board each (picture ghosted, placed pieces lit), pieces
            placed and DONE at N tries per bot
  habit     title, bots [a, b], seed (year = play(bot, seed, trace=True)), keys ([[sec into scene, days shown], ...]),
            names {bot: label}, colors {bot: color}, caption: replays one real year of games/resolution_run.py (Resolution
            Run) for two bots: a 12-month x 31-day grid each, done days lit (brighter = more minutes), missed days red,
            weekends off grey, days after quitting dark; date, minutes so far and QUIT date per bot
Items/bars/log rows reveal one by one across the scene, or at {"line": i} if given.

"style": "toon" (daily Shorts): a warm stage with the HybridAi bot standing on it, each scene shown on
a floating screen above it, and big word-by-word captions. Lines written as {"text", "who": "human"}
add a human character who talks with the bot (a skit); whoever is speaking bounces and moves its mouth.
"""
import json, os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SPEC = json.load(open(sys.argv[1]))
WD = sys.argv[2]
TL = json.load(open(f"{WD}/timeline.json"))
SHORT = SPEC.get("format", "long") == "short"
W, H = (1080, 1920) if SHORT else (1920, 1080)
FPS = 30
DUR = TL["duration"]
NFRAMES = int(DUR * FPS)
SC = SPEC["scenes"]
for i, s in enumerate(SC):
    s["_start"], s["_end"] = TL["scenes"][i]["start"], TL["scenes"][i]["end"]
    s["_lines"] = [l for l in TL["lines"] if l["scene"] == i]
LINES = TL["lines"]

BG, FG, DIM, GRID = (10, 12, 16), (236, 240, 245), (120, 130, 145), (22, 26, 34)
COL = {"acc": (61, 255, 162), "red": (255, 77, 94), "amb": (255, 196, 61), "fg": FG, "dim": DIM, "blue": (90, 170, 255)}
ACC, RED = COL["acc"], COL["red"]
CARD, EDGE = (20, 24, 32), (48, 54, 68)

GF = "/usr/share/fonts/truetype/google-fonts/"
IF = "/usr/share/fonts/opentype/inter/"
DJ = "/usr/share/fonts/truetype/dejavu/"
_fc = {}
def F(name, size):
    k = (name, int(size))
    if k not in _fc:
        p = {"head": GF + "Poppins-Bold.ttf", "med": GF + "Poppins-Medium.ttf",
             "body": IF + "Inter-Medium.otf", "bold": IF + "Inter-Bold.otf",
             "black": IF + "Inter-Black.otf", "mono": DJ + "DejaVuSansMono.ttf",
             "monob": DJ + "DejaVuSansMono-Bold.ttf", "sym": DJ + "DejaVuSans-Bold.ttf"}[name]
        if not os.path.exists(p): p = os.path.join(HERE, "fonts", os.path.basename(p))  # bundled copy (owner's Mac)
        _fc[k] = ImageFont.truetype(p, int(size))
    return _fc[k]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def rgba(c, a): return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)
def col(name, default=FG): return COL.get(name, default) if isinstance(name, str) else (tuple(name) if name else default)

# layout
CX = W // 2
CW = int(W * (0.84 if SHORT else 0.72))
TOP = 300 if SHORT else 150
BOT = int(H * 0.66) if SHORT else H - 210
K = 1.15 if SHORT else 1.0   # text scale

base = Image.new("RGB", (W, H), BG)
d0 = ImageDraw.Draw(base)
for x in range(0, W, 60): d0.line([(x, 0), (x, H)], fill=GRID)
for y in range(0, H, 60): d0.line([(0, y), (W, y)], fill=GRID)
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-300, -250, W + 300, H + 250], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(220))
base = Image.composite(base, Image.new("RGB", (W, H), (4, 5, 7)), vig)

def wrap(d, s, font, maxw):
    out = []
    for para in str(s).split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw: cur = t
            else:
                if cur: out.append(cur)
                cur = w
        out.append(cur)
    return out

def text_block(d, y, s, font, color, a, maxw=None, lh=1.18):
    lines = wrap(d, s, font, maxw or CW)
    step = font.size * lh
    for i, ln in enumerate(lines):
        d.text((CX, y + i * step), ln, font=font, fill=rgba(color, a), anchor="mt")
    return y + len(lines) * step

def fit_font(d, s, name, size, maxw, maxlines):
    while size > 24:
        f = F(name, size)
        ls = wrap(d, s, f, maxw)
        if len(ls) <= maxlines and max(d.textlength(l, font=f) for l in ls) <= maxw: return f
        size -= 4
    return F(name, size)

def card(d, box, outline, fill, a, r=20, w=3):
    d.rounded_rectangle(box, radius=r, fill=rgba(fill, a), outline=rgba(outline, a) if outline else None, width=w)

def reveal_times(sc, items):
    n = len(items)
    st, en = sc["_start"], sc["_end"]
    ls = [l["start"] for l in sc["_lines"]]
    out = []
    for k, it in enumerate(items):
        if isinstance(it, dict) and "line" in it and it["line"] < len(ls):
            out.append(ls[it["line"]])
        else:
            out.append(st + 0.3 + (en - st - 1.0) * 0.8 * k / max(1, n))
    return out

def head(d, sc, t, y):
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    if sc.get("kicker"):
        d.text((CX, y), sc["kicker"].upper(), font=F("bold", 38 * K), fill=rgba(ACC, a), anchor="mt")
        y += 60 * K
    if sc.get("title"):
        f = fit_font(d, sc["title"], "head", 92 * K, CW, 2)
        y = text_block(d, y, sc["title"], f, FG, a) + 30 * K
    return y

# ---------- scene drawers ----------
def s_title(d, sc, t):
    y = TOP + (BOT - TOP) * 0.18
    a = ease((t - sc["_start"] + 0.1) / 0.45)
    if sc.get("kicker"):
        d.text((CX, y), sc["kicker"].upper(), font=F("bold", 42 * K), fill=rgba(ACC, a), anchor="mt"); y += 80 * K
    f = fit_font(d, sc.get("title", ""), "head", 130 * K, CW, 3)
    y = text_block(d, y, sc.get("title", ""), f, col(sc.get("color"), FG), a) + 40 * K
    if sc.get("sub"):
        ls = sc["_lines"]
        ta = ls[1]["start"] if len(ls) > 1 else sc["_start"] + 1.2
        text_block(d, y, sc["sub"], F("med", 50 * K), DIM, ease((t - ta) / 0.4))

def s_statement(d, sc, t):
    a = ease((t - sc["_start"] + 0.1) / 0.45)
    f = fit_font(d, sc["text"], "head", 120 * K, CW, 4)
    n = len(wrap(d, sc["text"], f, CW))
    y = (TOP + BOT) / 2 - n * f.size * 1.18 / 2 - (40 * K if sc.get("sub") else 0)
    y = text_block(d, y, sc["text"], f, col(sc.get("color"), FG), a) + 30 * K
    if sc.get("sub"):
        ls = sc["_lines"]
        ta = ls[1]["start"] if len(ls) > 1 else sc["_start"] + 1.0
        text_block(d, y, sc["sub"], F("med", 48 * K), DIM, ease((t - ta) / 0.4))

def s_bignum(d, sc, t):
    a = ease((t - sc["_start"] + 0.1) / 0.45)
    y = TOP + (BOT - TOP) * 0.12
    if sc.get("label"):
        d.text((CX, y), sc["label"].upper(), font=F("bold", 44 * K), fill=rgba(col(sc.get("label_color"), COL["amb"]), a), anchor="mt")
        y += 90 * K
    v = str(sc["value"])
    if sc.get("count"):
        try:
            target = float(v.replace(",", ""))
            frac = ease((t - sc["_start"]) / max(0.8, min(2.5, (sc["_end"] - sc["_start"]) * 0.4)))
            cur = target * frac
            v = f"{cur:,.0f}" if target == int(target) else f"{cur:,.1f}"
        except ValueError:
            pass
    f = fit_font(d, str(sc["value"]), "black", 300 * K, CW * 0.9, 1)
    d.text((CX, y), v, font=f, fill=rgba(col(sc.get("color"), FG), a), anchor="mt")
    y += f.size * 1.15
    if sc.get("sub"):
        ls = sc["_lines"]
        ta = ls[1]["start"] if len(ls) > 1 else sc["_start"] + 0.8
        text_block(d, y, sc["sub"], F("med", 54 * K), DIM, ease((t - ta) / 0.4))

def s_list(d, sc, t):
    y = head(d, sc, t, TOP)
    items = sc.get("items", [])
    times = reveal_times(sc, items)
    n = len(items)
    room = BOT - y
    rowh = min(130 * K, room / max(1, n))
    fsz = min(48 * K, rowh * 0.42)
    for k, it in enumerate(items):
        a = ease((t - times[k]) / 0.35)
        if a <= 0: continue
        it = it if isinstance(it, dict) else {"text": it}
        c = col(it.get("color"), EDGE)
        yy = y + k * rowh + (1 - a) * 20
        x0, x1 = CX - CW / 2, CX + CW / 2
        card(d, (x0, yy, x1, yy + rowh * 0.84), c if it.get("color") else EDGE, CARD, a, w=2)
        mark = it.get("mark")
        tx = x0 + 40
        if mark:
            sym = {"x": "✗", "check": "✓"}.get(mark, mark)
            mc = RED if mark == "x" else ACC
            d.text((tx, yy + rowh * 0.42), sym, font=F("sym", fsz * 1.1), fill=rgba(mc, a), anchor="lm")
            tx += fsz * 1.5
        f = F("med", fsz)
        s = it["text"]
        while d.textlength(s, font=f) > (x1 - tx - 30) and len(s) > 4: s = s[:-2]
        if s != it["text"]: s = s.rstrip() + "…"
        d.text((tx, yy + rowh * 0.42), s, font=f, fill=rgba(FG, a), anchor="lm")
        if it.get("strike"):
            sa = ease((t - times[k] - 0.4) / 0.3)
            if sa > 0:
                tw = d.textlength(s, font=f)
                d.line([(tx, yy + rowh * 0.42), (tx + tw * sa, yy + rowh * 0.42)], fill=rgba(RED, a), width=5)

def s_bars(d, sc, t):
    y = head(d, sc, t, TOP)
    bars = sc.get("bars", [])
    times = reveal_times(sc, bars)
    rowh = min(150 * K, (BOT - y) / max(1, len(bars)))
    x0, x1 = CX - CW / 2, CX + CW / 2
    for k, b in enumerate(bars):
        a = ease((t - times[k]) / 0.4)
        if a <= 0: continue
        yy = y + k * rowh
        d.text((x0, yy), b["label"], font=F("bold", 40 * K), fill=rgba(FG, a), anchor="lt")
        d.text((x1, yy), b.get("display", ""), font=F("mono", 36 * K), fill=rgba(DIM, a), anchor="rt")
        by = yy + 58 * K
        card(d, (x0, by, x1, by + 38 * K), None, (30, 35, 45), a, r=18, w=0)
        frac = max(0.0, min(1.0, float(b.get("frac", 0)))) * ease((t - times[k] - 0.2) / 0.8)
        c = col(b.get("color"), ACC)
        card(d, (x0, by, x0 + max(10, (x1 - x0) * frac), by + 38 * K), None, c, a, r=18, w=0)

def s_terminal(d, sc, t):
    y = head(d, sc, t, TOP)
    a0 = ease((t - sc["_start"] + 0.1) / 0.4)
    x0, x1 = CX - CW / 2 - 20, CX + CW / 2 + 20
    y1 = BOT
    card(d, (x0, y, x1, y1), EDGE, (13, 16, 21), a0, r=18, w=2)
    for k, c in enumerate([RED, COL["amb"], ACC]):
        d.ellipse([x0 + 30 + k * 40, y + 25, x0 + 52 + k * 40, y + 47], fill=rgba(c, a0))
    log = sc.get("log", [])
    times = reveal_times(sc, log)
    fs = sc.get("fs", 34 * K if not SHORT else 34)
    yy = y + 80
    for k, row in enumerate(log):
        txt, c = (row[0], row[1]) if isinstance(row, list) else (row, "fg")
        tt = t - times[k]
        if tt <= 0: break
        for ln in wrap(d, txt, F("mono", fs), x1 - x0 - 80):
            n = int(len(ln) * min(1, tt / 0.45))
            d.text((x0 + 40, yy), ln[:n], font=F("mono", fs), fill=rgba(col(c), 1))
            yy += fs * 1.45
        if yy > y1 - 40: break

def s_chart(d, sc, t):
    y = head(d, sc, t, TOP)
    xs, ys = sc.get("x", []), sc.get("y", [])
    if not ys: return
    a = ease((t - sc["_start"]) / 0.5)
    x0, x1 = CX - CW / 2 + 60, CX + CW / 2
    y0, y1 = y + 20, BOT - 60
    lo = float(sc.get("ymin", 0))   # optional axis floor, so small changes on a big total show
    top = lo + (max(ys) - lo) * 1.15 or 1
    d.line([(x0, y1), (x1, y1)], fill=rgba(EDGE, a), width=3)
    pts = [(x0 + (x1 - x0) * i / max(1, len(ys) - 1), y1 - (y1 - y0) * (v - lo) / (top - lo)) for i, v in enumerate(ys)]
    prog = ease((t - sc["_start"] - 0.3) / max(1.0, (sc["_end"] - sc["_start"]) * 0.6))
    upto = prog * (len(pts) - 1)
    drawn = [pts[0]]
    for i in range(1, len(pts)):
        if i <= upto: drawn.append(pts[i])
        else:
            f = upto - (i - 1)
            if f > 0: drawn.append((pts[i-1][0] + (pts[i][0]-pts[i-1][0]) * f, pts[i-1][1] + (pts[i][1]-pts[i-1][1]) * f))
            break
    if len(drawn) > 1: d.line(drawn, fill=rgba(ACC, a), width=8, joint="curve")
    for i, p in enumerate(pts):
        if i <= upto + 0.01:
            pc = sc.get("point_colors", [])
            c = col(pc[i], ACC) if i < len(pc) else ACC
            r = 16 if i < len(pc) else 10
            d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=rgba(c, a))
            d.text((p[0], p[1] - 22), f"{ys[i]:,}", font=F("bold", 32 * K), fill=rgba(c if i < len(pc) else FG, a), anchor="mb")
        if i < len(xs):
            d.text((p[0], y1 + 16), str(xs[i]), font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="mt")
    for k, (lbl, cn) in enumerate(sc.get("legend", [])):
        lx = x0 + k * (x1 - x0) / max(1, len(sc["legend"]))
        d.ellipse([lx, y1 + 92 * K, lx + 28, y1 + 92 * K + 28], fill=rgba(col(cn), a))
        d.text((lx + 42, y1 + 92 * K + 14), lbl, font=F("bold", 34 * K), fill=rgba(col(cn), a), anchor="lm")
    if sc.get("unit"):
        d.text((x0 - 40, y0), sc["unit"], font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="lt")

_games = {}
def game_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _games:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import gap_runner as G
        score, frames = G.play(sc["bot"], _r.Random(sc["seed"]), trace=True)
        _games[k] = (G, score, frames)
    return _games[k]

def s_game(d, sc, t):
    G, score, frames = game_trace(sc)
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    tail = sc.get("tail")
    i0 = max(0, len(frames) - tail * G.SPACING) if tail else 0
    tps = sc.get("tps", 30)
    i = i0 + int(max(0.0, t - sc["_start"] - 0.3) * tps)
    died = score < G.MAX_WALLS
    i = min(i, len(frames) - 1)
    py_, tw, g0, g1, sc_now = frames[i]
    x0, x1 = CX - CW / 2, CX + CW / 2
    y0, y1 = y + 60 * K, BOT - 10
    card(d, (x0, y0, x1, y1), EDGE, (13, 16, 21), a, r=18, w=2)
    fy = lambda v: y0 + 10 + (y1 - y0 - 20) * (1 - v / G.FIELD)
    px = x0 + (x1 - x0) * 0.2
    ppt = (x1 - x0) * 0.75 / G.SPACING  # pixels per tick
    ww = 34
    for ticks, gc in ((tw, g0), (tw + G.SPACING, g1)):
        wx = px + ticks * ppt
        if wx - ww / 2 > x1 - 6: continue
        lo, hi = fy(gc + G.GAP / 2), fy(gc - G.GAP / 2)
        xa, xb = max(x0 + 6, wx - ww / 2), min(x1 - 6, wx + ww / 2)
        if xb <= xa: continue
        d.rectangle([xa, y0 + 6, xb, lo], fill=rgba(COL["blue"], a))
        d.rectangle([xa, hi, xb, y1 - 6], fill=rgba(COL["blue"], a))
    end = died and i == len(frames) - 1
    rr = (y1 - y0 - 20) * G.R / G.FIELD * 1.6
    c = RED if end else ACC
    d.ellipse([px - rr, fy(py_) - rr, px + rr, fy(py_) + rr], fill=rgba(c, a))
    d.text((x0, y0 - 14), sc.get("caption", sc["bot"]).upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lb")
    d.text((x1, y0 - 14), f"WALLS {sc_now}", font=F("monob", 34 * K), fill=rgba(c, a), anchor="rb")
    if end:
        d.text((CX, (y0 + y1) / 2), "HIT", font=F("black", 120 * K), fill=rgba(RED, a), anchor="mm")

def s_search(d, sc, t):
    y = head(d, sc, t, TOP)
    a0 = ease((t - sc["_start"] + 0.1) / 0.4)
    x0, x1 = CX - CW / 2, CX + CW / 2
    bh = 120 * K
    card(d, (x0, y, x1, y + bh), FG, (16, 19, 26), a0, r=int(bh / 2), w=3)
    # magnifier icon
    mx, my, r = x0 + 70, y + bh / 2 - 6, 24 * K
    d.ellipse([mx - r, my - r, mx + r, my + r], outline=rgba(DIM, a0), width=6)
    d.line([(mx + r * 0.7, my + r * 0.7), (mx + r * 1.6, my + r * 1.6)], fill=rgba(DIM, a0), width=8)
    qs = sc.get("queries", [])
    times = reveal_times(sc, qs)
    cur = max([k for k in range(len(qs)) if t >= times[k]], default=-1)
    f = F("med", 52 * K)
    tx = x0 + 130 * K
    if cur >= 0:
        q = qs[cur]["q"]
        n = int(len(q) * min(1, (t - times[cur]) / 0.9))
        d.text((tx, y + bh / 2), q[:n], font=f, fill=rgba(FG, a0), anchor="lm")
        if int(t * 2) % 2 == 0 or n < len(q):
            cx = tx + d.textlength(q[:n], font=f) + 6
            d.line([(cx, y + bh / 2 - 32 * K), (cx, y + bh / 2 + 32 * K)], fill=rgba(ACC, a0), width=4)
    else:
        d.text((tx, y + bh / 2), "Search", font=f, fill=rgba(DIM, a0), anchor="lm")
    # finished queries stack below
    yy = y + bh + 50 * K
    rowh = 105 * K
    for k in range(len(qs)):
        done = times[k] + 1.2
        if t < done: continue
        a = ease((t - done) / 0.35)
        card(d, (x0, yy, x1, yy + rowh * 0.82), EDGE, CARD, a, w=2)
        d.text((x0 + 40, yy + rowh * 0.41), qs[k]["q"], font=F("med", 44 * K), fill=rgba(FG, a), anchor="lm")
        if qs[k].get("note"):
            d.text((x1 - 40, yy + rowh * 0.41), qs[k]["note"], font=F("monob", 38 * K), fill=rgba(ACC, a), anchor="rm")
        yy += rowh
    if sc.get("result") and len(qs) and t >= times[-1] + 1.8:
        a = ease((t - times[-1] - 1.8) / 0.4)
        text_block(d, yy + 20 * K, sc["result"], F("med", 46 * K), DIM, a)

_mazes = {}
def maze_trace(sc):
    k = (sc["bot"], sc["seed"], bool(sc.get("loops")))
    if k not in _mazes:
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import maze_bots as M
        _mazes[k] = (M,) + M.play(sc["bot"], sc["seed"], bool(sc.get("loops")))
    return _mazes[k]

def s_maze(d, sc, t):
    M, mz, goal, steps, path = maze_trace(sc)
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    side = min(CW, BOT - 10 - (y + 60 * K))
    x0, y0 = CX - side / 2, y + 60 * K
    cs = side / M.N
    card(d, (x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    # exit cell
    gx, gy = goal
    d.rectangle([x0 + gx * cs + 6, y0 + gy * cs + 6, x0 + (gx + 1) * cs - 6, y0 + (gy + 1) * cs - 6], fill=rgba(ACC, a * 0.85))
    # trail
    sps = sc.get("sps", 10)
    i = min(len(path) - 1, int(max(0.0, t - sc["_start"] - 0.4) * sps))
    trail = sc.get("trail", 60)
    lo = max(0, i - trail)
    for j in range(lo, i):
        (ax, ay), (bx, by) = path[j], path[j + 1]
        f = (j - lo + 1) / max(1, i - lo)
        d.line([(x0 + (ax + .5) * cs, y0 + (ay + .5) * cs), (x0 + (bx + .5) * cs, y0 + (by + .5) * cs)],
               fill=rgba(COL["amb"], a * (0.15 + 0.6 * f)), width=int(cs * 0.22))
    # walls
    wc = rgba(FG, a)
    lw = max(3, int(cs * 0.08))
    for (cx, cy), op in mz.items():
        px, py = x0 + cx * cs, y0 + cy * cs
        if 0 not in op: d.line([(px, py), (px + cs, py)], fill=wc, width=lw)
        if 3 not in op: d.line([(px, py), (px, py + cs)], fill=wc, width=lw)
        if cx == M.N - 1: d.line([(px + cs, py), (px + cs, py + cs)], fill=wc, width=lw)
        if cy == M.N - 1: d.line([(px, py + cs), (px + cs, py + cs)], fill=wc, width=lw)
    done = steps is not None and i == len(path) - 1
    bx, by = path[i]
    rr = cs * 0.3
    c = ACC if done else (COL["blue"])
    d.ellipse([x0 + (bx + .5) * cs - rr, y0 + (by + .5) * cs - rr, x0 + (bx + .5) * cs + rr, y0 + (by + .5) * cs + rr], fill=rgba(c, a))
    d.text((x0 - 14, y0 - 30), sc.get("caption", sc["bot"]).upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lb")
    stuck_now = steps is None and i == len(path) - 1
    d.text((x0 + side + 14, y0 - 30), f"STEP {i:,}", font=F("monob", 34 * K), fill=rgba(RED if stuck_now else FG, a), anchor="rb")
    if done:
        f = F("black", 110 * K)
        tw = d.textlength("OUT", font=f)
        d.rounded_rectangle([CX - tw / 2 - 30, y0 + side / 2 - 80 * K, CX + tw / 2 + 30, y0 + side / 2 + 80 * K], radius=20, fill=rgba(BG, a * 0.85))
        d.text((CX, y0 + side / 2), "OUT", font=f, fill=rgba(ACC, a), anchor="mm")
    if sc.get("banner") and t >= sc["_start"] + sc.get("banner_at", 0):
        ba = ease((t - sc["_start"] - sc.get("banner_at", 0)) / 0.4)
        f = F("black", 110 * K)
        tw = d.textlength(sc["banner"], font=f)
        d.rounded_rectangle([CX - tw / 2 - 30, y0 + side / 2 - 80 * K, CX + tw / 2 + 30, y0 + side / 2 + 80 * K], radius=20, fill=rgba(BG, ba * 0.85))
        d.text((CX, y0 + side / 2), sc["banner"], font=f, fill=rgba(RED, ba), anchor="mm")

_dice = {}
def dice_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _dice:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import bust_dice as B
        tr = []
        v = B.turn(sc["bot"], _r.Random(sc["seed"]), trace=tr)
        _dice[k] = (tr, v)
    return _dice[k]

PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
def die(d, cx, cy, size, v, c, a, fill=FG):
    h = size / 2
    d.rounded_rectangle([cx - h, cy - h, cx + h, cy + h], radius=int(size * 0.18), fill=rgba(fill, a), outline=rgba(c, a), width=8)
    pr = size * 0.09
    for px, py in PIPS[v]:
        x, y = cx + px * size * 0.27, cy + py * size * 0.27
        d.ellipse([x - pr, y - pr, x + pr, y + pr], fill=rgba(BG, a))

def s_dice(d, sc, t):
    rolls, banked = dice_trace(sc)
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    x0, x1 = CX - CW / 2, CX + CW / 2
    y0, y1 = y + 60 * K, BOT - 10
    card(d, (x0, y0, x1, y1), EDGE, (13, 16, 21), a, r=18, w=2)
    d.text((x0, y0 - 14), sc.get("caption", sc["bot"]).upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lb")
    rps = sc.get("rps", 1.2)
    el = max(0.0, t - sc["_start"] - 0.5) * rps
    n = min(len(rolls), int(el) + (1 if el > 0 else 0))
    bust = banked == 0
    done = el >= len(rolls) + 0.3
    # dice in two rows of up to 4
    size = min((x1 - x0 - 100) / 4 - 24, (y1 - y0) * 0.26)
    for k in range(n):
        v = rolls[k]
        lt = ease((el - k) / 0.35)
        row, colk = divmod(k, 4)
        cx = x0 + 50 + size / 2 + colk * (size + 24) + (x1 - x0 - 100 - 4 * size - 3 * 24) / 2
        cy = y0 + 50 + size / 2 + row * (size + 30) - (1 - lt) * 60
        rep = bust and k == len(rolls) - 1
        die(d, cx, cy, size, v, RED if rep else (EDGE if not done else (RED if bust else ACC)), a * lt, fill=(255, 210, 215) if rep else FG)
    pot = sum(rolls[:n]) if not (bust and n == len(rolls)) else sum(rolls[:n - 1])
    py = y0 + 50 + 2 * (size + 30) + 30
    ba = ease((el - len(rolls) - 0.3) / 0.4 * rps) if done else 0.0
    pa = a * (1 - ba)
    if pa > 0.02: d.text((x0 + 50, py), "POT", font=F("bold", 40 * K), fill=rgba(DIM, pa), anchor="lt")
    if pa > 0.02: d.text((x1 - 50, py), str(pot), font=F("black", 110 * K), fill=rgba(FG, pa), anchor="rt")
    if done:
        txt = "BUST: 0" if bust else f"BANK {banked}"
        f = F("black", 120 * K)
        d.text((CX, py + 60 * K), txt, font=f, fill=rgba(RED if bust else ACC, ba * a), anchor="mm")

_catch = {}
def catch_trace(sc):
    k = (sc["bot"], sc["seed"], sc.get("train", 0))
    if k not in _catch:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import sky_catch as S
        Q = None
        if sc["bot"] == "learner":
            Q = {}; S.train(Q, sc.get("train", 0), _r.Random(12))
        tr = []
        S.play(sc["bot"], _r.Random(sc["seed"]), Q, tr)
        _catch[k] = (S, tr)
    return _catch[k]

def s_catch(d, sc, t):
    S, tr = catch_trace(sc)
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    top = y + 60 * K
    hgt = BOT - 70 * K - top
    cs = min(CW / S.COLS, hgt / S.ROWS)
    gw, gh = cs * S.COLS, cs * S.ROWS
    x0, y0 = CX - gw / 2, top + (hgt - gh) / 2
    card(d, (x0 - 14, y0 - 14, x0 + gw + 14, y0 + gh + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    for c in range(1, S.COLS):
        d.line([(x0 + c * cs, y0), (x0 + c * cs, y0 + gh)], fill=rgba(GRID, a), width=2)
    lo = sc.get("from", 0)
    hi = min(len(tr) - 1, sc.get("upto", len(tr) - 1))
    tps = sc.get("tps", 4)
    el = lo + max(0.0, t - sc["_start"] - 0.4) * tps
    i = min(hi, int(el))
    f = 0.0 if i >= hi else el - i
    grid, col, score, died, tick = tr[i]
    ncol = tr[min(i + 1, hi)][1] if i < hi else col
    mv = ease(min(1.0, f * 2.5))
    pc = col + (ncol - col) * mv
    fa = ease(min(1.0, f * 1.0))
    for r in range(S.ROWS):
        for c in range(S.COLS):
            v = grid[r][c]
            if v == S.EMPTY: continue
            ry = r + fa if i < hi else r
            cx, cy = x0 + (c + .5) * cs, y0 + (ry + .5) * cs
            rr = cs * 0.3
            if v == S.COIN:
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(COL["amb"], a), outline=rgba((140, 100, 20), a), width=5)
            else:
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(RED, a))
                q = rr * 0.45
                d.line([(cx - q, cy - q), (cx + q, cy + q)], fill=rgba(BG, a), width=7)
                d.line([(cx - q, cy + q), (cx + q, cy - q)], fill=rgba(BG, a), width=7)
    end = i >= hi and hi == len(tr) - 1
    boom = end and died
    px = x0 + (pc + .5) * cs
    py = y0 + (S.ROWS - 0.5) * cs
    pw, ph = cs * 0.42, cs * 0.2
    d.rounded_rectangle([px - pw, py - ph + cs * 0.15, px + pw, py + ph + cs * 0.15], radius=int(ph), fill=rgba(RED if boom else (COL["blue"]), a))
    d.text((CX, y0 - 30), sc.get("caption", sc["bot"]).upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="mb")
    d.text((x0 - 14, y0 + gh + 24), f"COINS {score}", font=F("monob", 34 * K), fill=rgba(COL["amb"], a), anchor="lt")
    d.text((x0 + gw + 14, y0 + gh + 24), f"TICK {tick}", font=F("mono", 34 * K), fill=rgba(DIM, a), anchor="rt")
    if boom:
        fb = F("black", 110 * K)
        tw = d.textlength("BOOM", font=fb)
        d.rounded_rectangle([CX - tw / 2 - 30, y0 + gh / 2 - 80 * K, CX + tw / 2 + 30, y0 + gh / 2 + 80 * K], radius=20, fill=rgba(BG, a * 0.85))
        d.text((CX, y0 + gh / 2), "BOOM", font=fb, fill=rgba(RED, a), anchor="mm")

_forage = {}
def forage_trace(sc):
    k = (json.dumps(sc["bot"]), sc["board"])
    if k not in _forage:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import forager as G
        b = G.board(_r.Random(sc["board"]))
        tr = []
        bot = sc["bot"] if sc["bot"] == "greedy" else tuple(sc["bot"])
        G.play(bot, b, _r.Random(sc["board"]), tr)
        _forage[k] = (G, tr)
    return _forage[k]

def s_forage(d, sc, t):
    G, tr = forage_trace(sc)
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    side = min(CW, BOT - 80 * K - (y + 60 * K))
    x0, y0 = CX - side / 2, y + 60 * K
    cs = side / G.N
    card(d, (x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    for c in range(1, G.N):
        d.line([(x0 + c * cs, y0), (x0 + c * cs, y0 + side)], fill=rgba(GRID, a), width=1)
        d.line([(x0, y0 + c * cs), (x0 + side, y0 + c * cs)], fill=rgba(GRID, a), width=1)
    sps = sc.get("sps", 10)
    i = min(len(tr) - 1, int(max(0.0, t - sc["_start"] - 0.5) * sps))
    bx, by, e, eaten, food = tr[i]
    # sight diamond
    for gx in range(G.N):
        for gy in range(G.N):
            if abs(gx - bx) + abs(gy - by) <= G.SIGHT:
                d.rectangle([x0 + gx * cs + 1, y0 + gy * cs + 1, x0 + (gx + 1) * cs - 1, y0 + (gy + 1) * cs - 1], fill=rgba(COL["blue"], a * 0.10))
    # trail
    pts = [(x0 + (p[0] + .5) * cs, y0 + (p[1] + .5) * cs) for p in tr[:i + 1]]
    if len(pts) > 1: d.line(pts, fill=rgba(COL["blue"], a * 0.45), width=max(3, int(cs * 0.16)), joint="curve")
    rr = cs * 0.24
    for fx, fy in food:
        cx, cy = x0 + (fx + .5) * cs, y0 + (fy + .5) * cs
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(COL["amb"], a))
    end = i == len(tr) - 1
    cleared = end and not food
    starved = end and food and e <= 0
    c = ACC if cleared else (RED if starved else FG)
    br = cs * 0.36
    cx, cy = x0 + (bx + .5) * cs, y0 + (by + .5) * cs
    d.ellipse([cx - br, cy - br, cx + br, cy + br], fill=rgba(c, a))
    d.text((x0 - 14, y0 - 30), sc.get("caption", "").upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lb")
    d.text((x0 + side + 14, y0 - 30), f"MOVE {i}", font=F("mono", 34 * K), fill=rgba(DIM, a), anchor="rb")
    d.text((x0 - 14, y0 + side + 30), f"FOOD {eaten}/{G.FOOD}", font=F("monob", 38 * K), fill=rgba(COL["amb"], a), anchor="lt")
    d.text((x0 + side + 14, y0 + side + 30), f"ENERGY {e}", font=F("monob", 38 * K), fill=rgba(RED if e <= 5 else ACC, a), anchor="rt")
    if cleared or starved:
        txt = "CLEARED" if cleared else "STARVED"
        fb = F("black", 110 * K)
        tw = d.textlength(txt, font=fb)
        d.rounded_rectangle([CX - tw / 2 - 30, y0 + side / 2 - 80 * K, CX + tw / 2 + 30, y0 + side / 2 + 80 * K], radius=20, fill=rgba(BG, a * 0.85))
        d.text((CX, y0 + side / 2), txt, font=fb, fill=rgba(c, a), anchor="mm")

_snake = {}
def snake_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _snake:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import snake_bots as G
        tr = []
        res = G.play(sc["bot"], _r.Random(sc["seed"]), tr)
        _snake[k] = (G, tr, res)
    return _snake[k]

def s_snake(d, sc, t):
    G, tr, res = snake_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    if SHORT:
        y = head(d, sc, t, TOP)
        side = min(CW, BOT - 80 * K - (y + 60 * K))
        x0, y0 = CX - side / 2, y + 60 * K
    else:
        # long video: smaller one-line title, bigger board, stats beside it
        d.text((CX, 98), sc.get("title", ""), font=fit_font(d, sc.get("title", ""), "head", 56, CW, 1), fill=rgba(FG, a), anchor="mt")
        y0 = 240
        side = H - 335 - y0
        x0 = CX - side / 2
    cs = side / G.N
    card(d, (x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    for c in range(1, G.N):
        d.line([(x0 + c * cs, y0), (x0 + c * cs, y0 + side)], fill=rgba(GRID, a), width=1)
        d.line([(x0, y0 + c * cs), (x0 + side, y0 + c * cs)], fill=rgba(GRID, a), width=1)
    if sc.get("show_loop"):
        c0 = (0, 0); pts = []
        for _ in range(G.CELLS + 1):
            pts.append((x0 + (c0[0] + .5) * cs, y0 + (c0[1] + .5) * cs)); c0 = G.NEXT[c0]
        d.line(pts, fill=rgba(COL["blue"], a * 0.28), width=max(2, int(cs * 0.06)))
    fr = sc.get("from", 0)
    sps = sc.get("sps", 8)
    if sps == "fit":
        sps = max(1.0, (len(tr) - 1 - fr) / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 2.0)))
    i = min(len(tr) - 1, fr + int(max(0.0, t - sc["_start"] - 0.5) * sps))
    body, apple = tr[i]
    end = i == len(tr) - 1
    win = end and res["result"] == "win"
    dead = end and not win
    if apple:
        ax, ay = x0 + (apple[0] + .5) * cs, y0 + (apple[1] + .5) * cs
        rr = cs * 0.28
        d.ellipse([ax - rr, ay - rr, ax + rr, ay + rr], fill=rgba(COL["amb"], a))
    n = len(body)
    w = max(4, int(cs * 0.62))
    for j in range(n - 1, -1, -1):
        bx, by = body[j]
        f = 1 - 0.55 * j / max(1, n - 1)
        base_c = RED if dead else ACC
        c = tuple(int(v * f + 20 * (1 - f)) for v in base_c)
        m = cs * 0.5 - w / 2
        d.rounded_rectangle([x0 + bx * cs + m, y0 + by * cs + m, x0 + (bx + 1) * cs - m, y0 + (by + 1) * cs - m], radius=int(w * 0.3), fill=rgba(c, a))
        if j + 1 < n:
            px, py = body[j + 1]
            if abs(px - bx) + abs(py - by) == 1:
                ax_, ay_ = x0 + (min(px, bx) + .5) * cs, y0 + (min(py, by) + .5) * cs
                bx_, by_ = x0 + (max(px, bx) + .5) * cs, y0 + (max(py, by) + .5) * cs
                d.rectangle([ax_ - w / 2, ay_ - w / 2, bx_ + w / 2, by_ + w / 2], fill=rgba(c, a))
    hx, hy = body[0]
    ex, ey = x0 + (hx + .5) * cs, y0 + (hy + .5) * cs
    er = cs * 0.08
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=rgba(BG, a))
    d.text((x0 - 14, y0 - 30), sc.get("caption", "").upper(), font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lb")
    d.text((x0 + side + 14, y0 - 30), f"STEP {i}", font=F("mono", 34 * K), fill=rgba(DIM, a), anchor="rb")
    if SHORT:
        d.text((x0 - 14, y0 + side + 30), f"LENGTH {n}", font=F("monob", 38 * K), fill=rgba(ACC, a), anchor="lt")
        d.text((x0 + side + 14, y0 + side + 30), f"{G.CELLS - n} EMPTY", font=F("monob", 38 * K), fill=rgba(DIM, a), anchor="rt")
    else:
        lx, rx = x0 - 70, x0 + side + 70
        d.text((lx, y0 + side / 2 - 10), "LENGTH", font=F("bold", 34), fill=rgba(DIM, a), anchor="rb")
        d.text((lx, y0 + side / 2 + 10), str(n), font=F("black", 110), fill=rgba(RED if dead else ACC, a), anchor="rt")
        d.text((rx, y0 + side / 2 - 10), "EMPTY CELLS", font=F("bold", 34), fill=rgba(DIM, a), anchor="lb")
        d.text((rx, y0 + side / 2 + 10), str(G.CELLS - n), font=F("black", 110), fill=rgba(FG, a), anchor="lt")
    if end:
        txt = {"win": "BOARD FULL", "crash": "TRAPPED", "stall": "STALLED"}.get(res["result"], "")
        fb = F("black", 100 * K if SHORT else 64)
        tw = d.textlength(txt, font=fb)
        by = y0 + side / 2 if SHORT else y0 + side + 50
        hh = 75 * K if SHORT else 46
        d.rounded_rectangle([CX - tw / 2 - 30, by - hh, CX + tw / 2 + 30, by + hh], radius=20, fill=rgba(BG, a * 0.85))
        d.text((CX, by), txt, font=fb, fill=rgba(ACC if win else RED, a), anchor="mm")

_duel = {}
def duel_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _duel:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import trail_duel as G
        res, steps, trails = G.play(sc["a"], sc["b"], _r.Random(sc["seed"]), trace=True)
        _duel[k] = (G, res, steps, trails)
    return _duel[k]

def s_duel(d, sc, t):
    G, res, steps, trails = duel_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    side = min(CW, BOT + 40 - (y + 70 * K))
    x0, y0 = CX - side / 2, y + 70 * K
    cs = side / G.N
    card(d, (x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    for c in range(1, G.N):
        d.line([(x0 + c * cs, y0), (x0 + c * cs, y0 + side)], fill=rgba(GRID, a), width=1)
        d.line([(x0, y0 + c * cs), (x0 + side, y0 + c * cs)], fill=rgba(GRID, a), width=1)
    sps = sc.get("sps", 8)
    if sps == "fit":
        sps = max(1.0, steps / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 2.0)))
    i = min(steps, int(max(0.0, t - sc["_start"] - 0.5) * sps))
    end = i == steps
    cols = [col(sc.get("color_a", "acc")), col(sc.get("color_b", "blue"))]
    w = max(4, int(cs * 0.5))
    for p in range(2):
        tr = trails[p][:i + 1]
        crashed = end and (res == 0 or res == 2 - p)
        c = cols[p]
        for j in range(len(tr) - 1):
            ax, ay = tr[j]; bx, by = tr[j + 1]
            if not (0 <= bx < G.N and 0 <= by < G.N):
                bx, by = ax + (bx - ax) * 0.5, ay + (by - ay) * 0.5
            d.line([(x0 + (ax + .5) * cs, y0 + (ay + .5) * cs), (x0 + (bx + .5) * cs, y0 + (by + .5) * cs)], fill=rgba(tuple(int(v * 0.62) for v in c), a), width=w)
        hx, hy = tr[-1]
        hx, hy = min(max(hx, -0.3), G.N - 0.7), min(max(hy, -0.3), G.N - 0.7)
        cx_, cy_ = x0 + (hx + .5) * cs, y0 + (hy + .5) * cs
        rr = cs * 0.42
        d.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], fill=rgba(RED if crashed else c, a), outline=rgba(FG, a), width=3)
    na, nb = sc.get("name_a", sc["a"]).upper(), sc.get("name_b", sc["b"]).upper()
    d.text((x0 - 14, y0 - 30), na, font=F("monob", 36 * K), fill=rgba(cols[0], a), anchor="lb")
    d.text((x0 + side + 14, y0 - 30), nb, font=F("monob", 36 * K), fill=rgba(cols[1], a), anchor="rb")
    d.text((CX, y0 - 30), f"STEP {i}", font=F("mono", 34 * K), fill=rgba(DIM, a), anchor="mb")
    if end:
        txt = "DRAW" if res == 0 else f"{(na if res == 1 else nb)} WINS"
        fb = fit_font(d, txt, "black", 96 * K, side * 0.9, 1)
        tw = d.textlength(txt, font=fb)
        by = y0 + side / 2
        hh = fb.size * 0.72
        d.rounded_rectangle([CX - tw / 2 - 30, by - hh, CX + tw / 2 + 30, by + hh], radius=20, fill=rgba(BG, a * 0.88))
        d.text((CX, by), txt, font=fb, fill=rgba(COL["amb"] if res == 0 else cols[res - 1], a), anchor="mm")

_grab = {}
def grab_trace(sc):
    k = (sc["a"], sc["b"], sc["board"], sc["seed"])
    if k not in _grab:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import cross_grab as G
        board = G.new_board(_r.Random(sc["board"]))
        sa, sb, moves = G.play(sc["a"], sc["b"], board, _r.Random(sc["seed"]))
        _grab[k] = (G, board, moves)
    return _grab[k]

def s_grab(d, sc, t):
    G, board, moves = grab_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(moves), sc.get("upto", len(moves)))
    mps = sc.get("mps", 1.5)
    if mps == "fit":
        mps = max(0.5, n / max(1.0, sc["_end"] - sc["_start"] - 0.6 - sc.get("fit_end", 2.0)))
    i = min(n, int(max(0.0, t - sc["_start"] - 0.6) * mps))
    end = i == len(moves)
    cols = [col(sc.get("color_a", "acc")), col(sc.get("color_b", "blue"))]
    side = min(CW * 0.9, BOT - 40 - (y + 150 * K))
    x0, y0 = CX - side / 2, y + 150 * K
    cs = side / G.N
    owner = {}
    sc_ = [0, 0]
    for j, m in enumerate(moves[:i]):
        owner[m] = j % 2; sc_[j % 2] += board[m]
    last = moves[i - 1] if i else None
    lr, lc = divmod(last, G.N) if last is not None else (None, None)
    # scores
    na, nb = sc.get("name_a", sc["a"]).upper(), sc.get("name_b", sc["b"]).upper()
    fs = F("monob", 38 * K); fn = F("black", 76 * K)
    d.text((x0, y + 10), na, font=fs, fill=rgba(cols[0], a), anchor="lt")
    d.text((x0 + side, y + 10), nb, font=fs, fill=rgba(cols[1], a), anchor="rt")
    d.text((x0, y + 58 * K), str(sc_[0]), font=fn, fill=rgba(cols[0], a), anchor="lt")
    d.text((x0 + side, y + 58 * K), str(sc_[1]), font=fn, fill=rgba(cols[1], a), anchor="rt")
    if not end:
        tomove = i % 2
        d.text((CX, y + 66 * K), ("<" if tomove == 0 else ">"), font=F("monob", 64 * K), fill=rgba(cols[tomove], a), anchor="mt")
    card(d, (x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), EDGE, (13, 16, 21), a, r=14, w=2)
    glow = cols[i % 2] if not end else DIM
    ff = F("black", cs * 0.5)
    for r in range(G.N):
        for c in range(G.N):
            m = r * G.N + c
            bx = (x0 + c * cs + 5, y0 + r * cs + 5, x0 + (c + 1) * cs - 5, y0 + (r + 1) * cs - 5)
            if m in owner:
                cc = cols[owner[m]]
                fill = tuple(int(v * 0.30) for v in cc)
                d.rounded_rectangle(bx, radius=12, fill=rgba(fill, a), outline=rgba(cc, a * (1 if m == last else 0.5)), width=6 if m == last else 2)
                d.text(((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2), str(board[m]), font=ff, fill=rgba(tuple(int(v * 0.75) for v in cc), a), anchor="mm")
            else:
                lane = last is not None and not end and (r == lr or c == lc)
                d.rounded_rectangle(bx, radius=12, fill=rgba(tuple(int(v * 0.16) for v in glow) if lane else (24, 28, 36), a),
                                    outline=rgba(glow, a * 0.9) if lane else rgba(EDGE, a), width=3 if lane else 2)
                d.text(((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2), str(board[m]), font=ff, fill=rgba(FG if (lane or last is None) else DIM, a), anchor="mm")
    if end:
        res = 0 if sc_[0] == sc_[1] else (1 if sc_[0] > sc_[1] else 2)
        txt = "DRAW" if res == 0 else f"{(na if res == 1 else nb)} WINS"
        fb = fit_font(d, txt, "black", 96 * K, side * 0.9, 1)
        tw = d.textlength(txt, font=fb)
        by = y0 + side / 2
        hh = fb.size * 0.72
        d.rounded_rectangle([CX - tw / 2 - 30, by - hh, CX + tw / 2 + 30, by + hh], radius=20, fill=rgba(BG, a * 0.9))
        d.text((CX, by), txt, font=fb, fill=rgba(COL["amb"] if res == 0 else cols[res - 1], a), anchor="mm")
    if sc.get("caption"):
        text_block(d, y0 + side + 34, sc["caption"], F("body", 34 * K), DIM, a)

def s_sources(d, sc, t):
    y = head(d, sc, t, TOP)
    a0 = ease((t - sc["_start"] + 0.1) / 0.4)
    x0, x1 = CX - CW / 2 - 10, CX + CW / 2 + 10
    rows = sc.get("rows", [])
    times = reveal_times(sc, rows)
    rowh = 150 * K
    hh = 110 * K if sc.get("video") else 70 * K
    y1 = y + hh + rowh * len(rows) + 20 * K
    card(d, (x0, y, x1, y1), EDGE, (13, 16, 21), a0, r=22, w=2)
    d.text((x0 + 40, y + 34 * K), "TOP TRAFFIC SOURCES", font=F("bold", 32 * K), fill=rgba(DIM, a0), anchor="lt")
    if sc.get("video"):
        f = F("med", 34 * K); v = sc["video"]
        while d.textlength(v, font=f) > (x1 - x0 - 80) and len(v) > 4: v = v[:-2]
        if v != sc["video"]: v = v.rstrip() + "…"
        d.text((x0 + 40, y + 76 * K), v, font=f, fill=rgba(FG, a0 * 0.8), anchor="lt")
    yy = y + hh + 10 * K
    for k, r in enumerate(rows):
        a = ease((t - times[k]) / 0.35)
        if a <= 0: yy += rowh; continue
        pct = float(r.get("pct", 0))
        c = col(r.get("color"), ACC) if pct > 0 else DIM
        d.text((x0 + 40, yy + 20 * K), r["label"], font=F("bold", 44 * K), fill=rgba(FG if pct > 0 else DIM, a), anchor="lt")
        txt = (f"{pct:g}%" if pct else "0%") + (f"  ({r['views']})" if "views" in r else "")
        d.text((x1 - 40, yy + 20 * K), txt, font=F("monob", 40 * K), fill=rgba(c, a), anchor="rt")
        by = yy + 86 * K
        card(d, (x0 + 40, by, x1 - 40, by + 26 * K), None, (30, 35, 45), a, r=13, w=0)
        fr = pct / 100 * ease((t - times[k] - 0.2) / 0.8)
        if fr > 0:
            card(d, (x0 + 40, by, x0 + 40 + max(26, (x1 - x0 - 80) * fr), by + 26 * K), None, c, a, r=13, w=0)
        yy += rowh

def bell(d, cx, cy, s, c, a, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(x, y): return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    body = [R(-0.55 * s, 0.35 * s), R(-0.42 * s, -0.25 * s), R(-0.2 * s, -0.55 * s), R(0, -0.62 * s),
            R(0.2 * s, -0.55 * s), R(0.42 * s, -0.25 * s), R(0.55 * s, 0.35 * s), R(0.7 * s, 0.5 * s), R(-0.7 * s, 0.5 * s)]
    d.polygon(body, fill=rgba(c, a))
    kx, ky = R(0, 0.68 * s)
    d.ellipse([kx - 0.16 * s, ky - 0.16 * s, kx + 0.16 * s, ky + 0.16 * s], fill=rgba(c, a))

def s_notify(d, sc, t):
    y = head(d, sc, t, TOP)
    st = sc["_start"]
    ls = [l["start"] for l in sc["_lines"]]
    a0 = ease((t - st + 0.1) / 0.4)
    ring = math.sin((t - st) * 18) * 0.35 * max(0, 1 - (t - st) / 1.6)
    bs = 90 * K
    bell(d, CX, y + bs * 0.75, bs, COL["amb"], a0, ring)
    y += bs * 1.9
    sl = ease((t - st - 0.4) / 0.5)
    x0, x1 = CX - CW / 2, CX + CW / 2
    yy = y + (1 - sl) * -60
    ch = 230 * K
    card(d, (x0, yy, x1, yy + ch), EDGE, (28, 32, 42), sl, r=30, w=2)
    d.ellipse([x0 + 34, yy + 34, x0 + 34 + 70 * K, yy + 34 + 70 * K], fill=rgba(ACC, sl))
    d.text((x0 + 34 + 35 * K, yy + 34 + 35 * K), "H", font=F("black", 44 * K), fill=rgba(BG, sl), anchor="mm")
    d.text((x0 + 60 + 70 * K, yy + 40), sc.get("app", "YouTube"), font=F("bold", 34 * K), fill=rgba(DIM, sl), anchor="lt")
    d.text((x1 - 34, yy + 40), "now", font=F("med", 32 * K), fill=rgba(DIM, sl), anchor="rt")
    f = F("med", 40 * K)
    tl = wrap(d, sc.get("text", ""), f, x1 - x0 - 100 - 70 * K)[:2]
    for i, ln in enumerate(tl):
        d.text((x0 + 60 + 70 * K, yy + 95 * K + i * 50 * K), ln, font=f, fill=rgba(FG, sl), anchor="lt")
    y = yy + ch + 60 * K
    if sc.get("to"):
        ta = ls[1] if len(ls) > 1 else st + 1.5
        a = ease((t - ta) / 0.4)
        d.text((CX, y), sc["to"], font=F("head", 64 * K), fill=rgba(FG, a), anchor="mt")
        y += 110 * K
    if sc.get("note"):
        ta = ls[2] if len(ls) > 2 else st + 3
        text_block(d, y, sc["note"], F("med", 44 * K), COL["amb"], ease((t - ta) / 0.4))

def s_curves(d, sc, t):
    y = head(d, sc, t, TOP)
    a = ease((t - sc["_start"]) / 0.5)
    x0, x1 = CX - CW / 2 + 70, CX + CW / 2 - 10
    y0, y1 = y + 60 * K, BOT - 70
    xmax = float(sc.get("xmax", 1)); ymax = float(sc.get("ymax", 1))
    X = lambda v: x0 + (x1 - x0) * v / xmax
    Y = lambda v: y1 - (y1 - y0) * v / ymax
    d.line([(x0, y1), (x1, y1)], fill=rgba(EDGE, a), width=3)
    d.line([(x0, y0), (x0, y1)], fill=rgba(EDGE, a), width=3)
    for xt in sc.get("xticks", []):
        d.line([(X(xt), y1), (X(xt), y1 + 12)], fill=rgba(EDGE, a), width=3)
        d.text((X(xt), y1 + 20), f"{xt:g}", font=F("mono", 30 * K), fill=rgba(DIM, a), anchor="mt")
    if sc.get("xunit"):
        d.text((x1, y1 + 66 * K), sc["xunit"], font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="rt")
    if sc.get("unit"):
        d.text((x0 - 50, y0 - 46 * K), sc["unit"], font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="lt")
    ls = [l["start"] for l in sc["_lines"]]
    for k, se in enumerate(sc.get("series", [])):
        ts = ls[se["line"]] if "line" in se and se["line"] < len(ls) else sc["_start"] + 0.3
        prog = ease((t - ts) / float(se.get("draw", 1.8)))
        if prog <= 0: continue
        c = col(se.get("color"), ACC)
        pts = [(X(px), Y(py)) for px, py in se["pts"]]
        segs = [0.0]
        for i in range(1, len(pts)):
            segs.append(segs[-1] + math.dist(pts[i - 1], pts[i]))
        upto = prog * segs[-1]
        drawn = [pts[0]]
        for i in range(1, len(pts)):
            if segs[i] <= upto: drawn.append(pts[i])
            else:
                f = (upto - segs[i - 1]) / max(1e-6, segs[i] - segs[i - 1])
                drawn.append((pts[i-1][0] + (pts[i][0]-pts[i-1][0]) * f, pts[i-1][1] + (pts[i][1]-pts[i-1][1]) * f))
                break
        if len(drawn) > 1: d.line(drawn, fill=rgba(c, a), width=8, joint="curve")
        for i, p in enumerate(pts):
            if i and segs[i] <= upto + 0.5:
                d.ellipse([p[0]-11, p[1]-11, p[0]+11, p[1]+11], fill=rgba(c, a))
        if prog >= 0.98:
            la = ease((t - ts - float(se.get("draw", 1.8)) * 0.9) / 0.4)
            ex, ey = pts[-1]
            lbl = se.get("end_label", f'{se["label"]}: {se["pts"][-1][1]:g}')
            f = F("bold", 38 * K)
            tw = d.textlength(lbl, font=f)
            lx = min(max(ex, x0 + tw / 2 + 10), x1 - tw / 2)
            d.text((lx, ey - 26), lbl, font=f, fill=rgba(c, a * la), anchor="mb")

_bid = {}
def bid_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _bid:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import coin_bid as G
        pts, log = G.play(sc["a"], sc["b"], _r.Random(sc["seed"]), trace=True)
        _bid[k] = (G, pts, log)
    return _bid[k]

def s_bid(d, sc, t):
    G, pts, log = bid_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = len(log)
    rps = sc.get("rps", 0.8)
    if rps == "fit":
        rps = max(0.3, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    x = max(0.0, t - sc["_start"] - 0.5) * rps
    i = min(n, int(x)); ph = x - i if i < n else 1.0   # round i is in progress, phase 0-1
    done = log[:i]
    cols = [col(sc.get("color_a", "acc")), col(sc.get("color_b", "blue"))]
    na, nb = sc.get("name_a", sc["a"]).upper(), sc.get("name_b", sc["b"]).upper()
    prev = done[-1] if done else None
    coins = prev[3] if prev else [G.START, G.START]
    score = prev[4] if prev else [0, 0]
    cur = log[i] if i < n else None
    if cur and ph >= 0.75:  # winner of the current round shown
        coins, score = cur[3], cur[4]
    # deck strip: past cards, colored by who took them
    sw = CW / 9
    for j in range(9):
        bx = (CX - CW / 2 + j * sw + 6, y, CX - CW / 2 + (j + 1) * sw - 6, y + sw * 1.25)
        if j < len(done) or (cur and j == i and ph >= 0.75):
            c_, b_, w_ = log[j][0], log[j][1], log[j][2]
            cc = cols[w_] if w_ is not None else DIM
            d.rounded_rectangle(bx, radius=10, fill=rgba(tuple(int(v * 0.25) for v in cc), a), outline=rgba(cc, a), width=3)
            d.text(((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2), str(c_), font=F("black", sw * 0.55), fill=rgba(cc, a), anchor="mm")
        else:
            d.rounded_rectangle(bx, radius=10, fill=rgba((24, 28, 36), a), outline=rgba(EDGE, a), width=2)
    y += sw * 1.25 + 40 * K
    # current card in the middle, players on each side
    cw_, ch_ = 230 * K, 320 * K
    cy0 = y + 20
    colx = [CX - CW / 2, CX + CW / 2]
    for p, nm in enumerate((na, nb)):
        anc = "l" if p == 0 else "r"
        xx = colx[p]
        d.text((xx, cy0), nm, font=F("monob", 40 * K), fill=rgba(cols[p], a), anchor=anc + "t")
        d.text((xx, cy0 + 50 * K), f"{score[p]} pts", font=F("black", 64 * K), fill=rgba(FG, a), anchor=anc + "t")
        bw = (CW - cw_) / 2 - 40
        bx0 = xx if p == 0 else xx - bw
        by0 = cy0 + 140 * K
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + 28], radius=14, fill=rgba((30, 34, 44), a))
        fw = bw * coins[p] / G.START
        if fw > 0:
            fx0 = bx0 if p == 0 else bx0 + bw - fw
            d.rounded_rectangle([fx0, by0, fx0 + fw, by0 + 28], radius=14, fill=rgba(COL["amb"], a))
        d.text((xx, by0 + 44), f"{coins[p]} coins", font=F("mono", 34 * K), fill=rgba(COL["amb"], a), anchor=anc + "t")
        if cur and ph >= 0.4:
            bv = cur[1][p]
            win = ph >= 0.75 and cur[2] == p
            tie = ph >= 0.75 and cur[2] is None
            txt = f"BID {bv}"
            fb = F("black", 58 * K)
            ty = by0 + 110 * K
            tw = d.textlength(txt, font=fb)
            rx0 = xx if p == 0 else xx - tw - 40
            oc = cols[p] if win else (DIM if (ph >= 0.75) else FG)
            d.rounded_rectangle([rx0, ty, rx0 + tw + 40, ty + fb.size * 1.3], radius=14, fill=rgba((16, 20, 28), a), outline=rgba(oc, a), width=5 if win else 2)
            d.text((rx0 + 20 + tw / 2, ty + fb.size * 0.65), txt, font=fb, fill=rgba(oc if win or tie or ph < 0.75 else DIM, a), anchor="mm")
    if cur:
        k_ = ease(min(1.0, ph / 0.2))
        bx = (CX - cw_ / 2, cy0 + (1 - k_) * 60, CX + cw_ / 2, cy0 + ch_ + (1 - k_) * 60)
        cc = COL["amb"] if cur[0] >= 7 else FG
        if ph >= 0.75: cc = cols[cur[2]] if cur[2] is not None else DIM
        d.rounded_rectangle(bx, radius=22, fill=rgba((22, 26, 36), a * k_), outline=rgba(cc, a * k_), width=6)
        d.text((CX, (bx[1] + bx[3]) / 2 - 10), str(cur[0]), font=F("black", 170 * K), fill=rgba(cc, a * k_), anchor="mm")
        d.text((CX, bx[3] - 30), "POINTS", font=F("bold", 28 * K), fill=rgba(DIM, a * k_), anchor="mb")
        if ph >= 0.75 and cur[2] is None:
            d.text((CX, bx[3] + 20), "TIE: NOBODY", font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="mt")
    else:
        res = 0 if pts[0] == pts[1] else (1 if pts[0] > pts[1] else 2)
        txt = "DRAW" if res == 0 else f"{(na if res == 1 else nb)} WINS"
        fb = fit_font(d, txt, "black", 110 * K, CW * 0.9, 1)
        d.text((CX, cy0 + ch_ * 0.85), txt, font=fb, fill=rgba(COL["amb"] if res == 0 else cols[res - 1], a), anchor="mm")
        d.text((CX, cy0 + ch_ * 0.85 + fb.size * 0.8), f"{pts[0]} - {pts[1]}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, cy0 + ch_ + 120 * K, sc["caption"], F("body", 34 * K), DIM, a)

_lift = {}
def lift_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _lift:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import lift_rush as G
        _lift[k] = (G, G.play(sc["bot"], _r.Random(sc["seed"]), trace=True)["log"])
    return _lift[k]

def s_lift(d, sc, t):
    G, log = lift_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    t0, t1 = sc.get("from", 0), min(len(log), sc.get("upto", len(log)))
    tps = sc.get("tps", 8)
    if tps == "fit":
        tps = max(1.0, (t1 - t0) / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(t1 - 1, t0 + int(max(0.0, t - sc["_start"] - 0.5) * tps))
    floor, act, n, wait, done, ages = log[i]
    color = col(sc.get("color", "acc"))
    frozen = act == 0 and n == G.CAP and wait[floor] > 0
    bh = BOT + 40 - y - 20
    rh = bh / G.FLOORS
    x0 = CX - CW / 2
    sx0, sx1 = x0 + 90 * K, x0 + 90 * K + rh * 1.3   # shaft
    card(d, (x0, y, CX + CW / 2, y + bh), EDGE, (13, 16, 21), a, r=14, w=2)
    for f in range(G.FLOORS):
        ry = y + bh - (f + 1) * rh
        if f: d.line([(sx1, ry + rh), (CX + CW / 2 - 20, ry + rh)], fill=rgba(GRID, a), width=2)
        d.text((x0 + 45 * K, ry + rh / 2), str(f), font=F("monob", 34 * K), fill=rgba(DIM, a), anchor="mm")
        pr = rh * 0.26
        for j in range(min(wait[f], 9)):
            px = sx1 + 40 + j * pr * 2.5
            d.ellipse([px - pr, ry + rh / 2 - pr, px + pr, ry + rh / 2 + pr], fill=rgba(COL["amb"], a))
        if wait[f] > 9:
            d.text((sx1 + 40 + 9 * pr * 2.5, ry + rh / 2), f"+{wait[f] - 9}", font=F("bold", 30 * K), fill=rgba(COL["amb"], a), anchor="lm")
    d.rectangle([sx0, y + 10, sx1, y + bh - 10], fill=rgba((8, 10, 14), a))
    ey = y + bh - (floor + 1) * rh
    ec = RED if frozen else color
    d.rounded_rectangle([sx0 + 4, ey + 4, sx1 - 4, ey + rh - 4], radius=8, fill=rgba(tuple(int(v * 0.3) for v in ec), a), outline=rgba(ec, a), width=4)
    for j in range(G.CAP):
        cx_ = sx0 + (sx1 - sx0) * (0.22 + 0.28 * (j % 3)); cy_ = ey + rh * (0.33 + 0.34 * (j // 3))
        r_ = rh * 0.11
        d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=rgba(FG if j < n else (40, 46, 58), a))
    # right panel
    px = CX + CW / 2 - 30
    d.text((px, y + 30), f"TICK {i}", font=F("mono", 34 * K), fill=rgba(DIM, a), anchor="rt")
    d.text((px, y + 80 * K), f"{done} done", font=F("black", 56 * K), fill=rgba(color, a), anchor="rt")
    d.text((px, y + 150 * K), f"inside {n}/{G.CAP}", font=F("bold", 40 * K), fill=rgba(RED if n == G.CAP else FG, a), anchor="rt")
    lw = max(ages) if ages else 0
    d.text((px, y + 205 * K), f"longest wait {lw}", font=F("bold", 40 * K), fill=rgba(COL["amb"], a), anchor="rt")
    if frozen and sc.get("banner"):
        fb = F("black", 80 * K)
        d.text((px, y + 290 * K), sc["banner"], font=fb, fill=rgba(RED, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, y + bh + 30, sc["caption"], F("body", 34 * K), DIM, a)

_park = {}
def park_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _park:
        import os, random as _r
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "games"))
        import park_hunt as G
        _park[k] = (G, G.play(sc["bot"], _r.Random(sc["seed"]), trace=True)["log"])
    return _park[k]

def s_park(d, sc, t):
    G, log = park_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    t0, t1 = sc.get("from", 0), min(len(log), sc.get("upto", len(log)))
    sps = sc.get("sps", 10)
    if sps == "fit":
        sps = max(1.0, (t1 - t0) / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(t1 - 1, t0 + int(max(0.0, t - sc["_start"] - 0.5) * sps))
    pos, taken, loops, drive, score = log[i]
    color = col(sc.get("color", "acc"))
    x0, x1 = CX - CW / 2, CX + CW / 2
    sw = (x1 - x0 - 120) / G.N
    lx = x0 + 100
    top, sh = y + 20, 360 * K
    card(d, (x0, y - 10, x1, top + sh + 130 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    # door on the left
    d.rectangle([x0 + 20, top, x0 + 70, top + sh], fill=rgba(COL["amb"], a * 0.9))
    d.text((x0 + 45, top + sh + 20), "DOOR", font=F("bold", 26 * K), fill=rgba(COL["amb"], a), anchor="mt")
    for j in range(G.N):
        sx = lx + j * sw
        d.line([(sx, top), (sx, top + sh)], fill=rgba(EDGE, a), width=2)
        if taken[j]:
            d.rounded_rectangle([sx + 3, top + 14, sx + sw - 3, top + sh - 14], radius=4, fill=rgba((95, 105, 125), a))
    d.line([(lx + G.N * sw, top), (lx + G.N * sw, top + sh)], fill=rgba(EDGE, a), width=2)
    # our car: parked in its spot, or driving on the road under the stalls
    cx_ = lx + (pos + 0.5) * sw
    if score is not None:
        d.rounded_rectangle([cx_ - sw / 2 + 3, top + 14, cx_ + sw / 2 - 3, top + sh - 14], radius=4, fill=rgba(color, a))
    else:
        ry = top + sh + 45 * K
        d.rounded_rectangle([cx_ - sw * 1.2, ry, cx_ + sw * 1.2, ry + 60 * K], radius=8, fill=rgba(color, a))
        d.polygon([(cx_ - sw * 1.2 - 24, ry + 30 * K), (cx_ - sw * 1.2, ry + 4), (cx_ - sw * 1.2, ry + 60 * K - 4)], fill=rgba(color, a))
    # stats
    sy = top + sh + 170 * K
    d.text((x0 + 20, sy), f"laps {loops}", font=F("black", 64 * K), fill=rgba(RED if loops else FG, a), anchor="lt")
    d.text((x0 + 20, sy + 90 * K), f"driven {drive}", font=F("bold", 46 * K), fill=rgba(DIM, a), anchor="lt")
    if score is not None:
        d.text((x1 - 20, sy), f"score {score}", font=F("black", 64 * K), fill=rgba(color, a), anchor="rt")
    elif sc.get("banner") and loops >= sc.get("banner_at", 1):
        d.text((x1 - 20, sy), sc["banner"], font=F("black", 64 * K), fill=rgba(RED, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, sy + 170 * K, sc["caption"], F("body", 34 * K), DIM, a)

_lanes = {}
def lanes_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _lanes:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import line_pick as G
        _lanes[k] = (G, G.play(sc["bot"], _r.Random(sc["seed"]), trace=True)["log"])
    return _lanes[k]

def s_lanes(d, sc, t):
    G, log = lanes_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(log), sc.get("upto", len(log)))
    tps = sc.get("tps", 10)
    if tps == "fit":
        tps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * tps))
    tick, lanes, switches = log[i]
    done = i == len(log) - 1
    color = col(sc.get("color", "acc"))
    x0, x1 = CX - CW / 2, CX + CW / 2
    rh = 135 * K
    card(d, (x0, y - 10, x1, y + 4 * rh + 40), EDGE, (13, 16, 21), a, r=14, w=2)
    bw = (x1 - x0 - 46 - 120 * K) / 6 - 10   # room for 6 carts per lane
    for j, lane in enumerate(lanes):
        ly = y + 10 + j * rh
        d.rounded_rectangle([x0 + 16, ly + 8, x0 + 16 + 120 * K, ly + rh - 8], radius=10, fill=rgba(COL["amb"], a * 0.85))
        d.text((x0 + 16 + 60 * K, ly + rh / 2 - 16 * K), f"LANE {j + 1}", font=F("bold", 24 * K), fill=rgba((20, 20, 24), a), anchor="mm")
        d.text((x0 + 16 + 60 * K, ly + rh / 2 + 20 * K), f"{G.SPEED[j]}/tick", font=F("mono", 24 * K), fill=rgba((20, 20, 24), a), anchor="mm")
        for q, (left, me) in enumerate(lane):
            bx = x0 + 36 + 120 * K + q * (bw + 10)
            if bx + bw > x1 - 10:
                d.text((x1 - 30, ly + rh / 2), "+", font=F("black", 50 * K), fill=rgba(DIM, a), anchor="mm"); break
            f = color if me else (95, 105, 125)
            d.rounded_rectangle([bx, ly + 14, bx + bw, ly + rh - 14], radius=12, fill=rgba(f, a))
            d.text((bx + bw / 2, ly + rh / 2), "ME" if me else str(left), font=F("black", 36 * K), fill=rgba((15, 15, 20) if me else FG, a), anchor="mm")
    sy = y + 4 * rh + 70
    d.text((x0 + 20, sy), f"time {tick}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="lt")
    if sc.get("show_switches", False):
        d.text((x1 - 20, sy), f"switches {switches}", font=F("black", 56 * K), fill=rgba(color, a), anchor="rt")
    if done:
        d.text((CX, sy + 100 * K), sc.get("done", "OUT"), font=F("black", 60 * K), fill=rgba(color, a), anchor="mt")
    elif sc.get("caption"):
        text_block(d, sy + 100 * K, sc["caption"], F("body", 34 * K), DIM, a)

_split = {}
def split_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _split:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import cookie_split as G
        _split[k] = (G, G.play(sc["a"], sc["b"], _r.Random(sc["seed"]), trace=True)["log"])
    return _split[k]

def s_split(d, sc, t):
    G, log = split_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(log), sc.get("upto", len(log)))
    rps = sc.get("rps", 20)
    if rps == "fit":
        rps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n, int(max(0.0, t - sc["_start"] - 0.5) * rps))   # rounds played so far
    score = (log[i - 1][2], log[i - 1][3]) if i else (0, 0)
    x0, x1 = CX - CW / 2, CX + CW / 2
    cols = 20
    rows = G.ROUNDS // cols
    ph = (BOT + 40 - y - 60) / 2
    for p in (0, 1):
        py = y + p * (ph + 20)
        c = col(sc.get("color_b" if p else "color_a", "blue" if p else "amb"))
        card(d, (x0, py, x1, py + ph), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((x0 + 24, py + 16), sc.get("name_b" if p else "name_a", sc["b" if p else "a"]), font=F("black", 52 * K), fill=rgba(c, a), anchor="lt")
        d.text((x1 - 24, py + 10), f"{score[p]}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="rt")
        gy = py + 96 * K
        cw = (x1 - x0 - 48) / cols
        ch = (py + ph - 16 - gy) / rows
        for j in range(G.ROUNDS):
            bx, by = x0 + 24 + (j % cols) * cw, gy + (j // cols) * ch
            f = (30, 35, 45) if j >= i else (RED if log[j][p] else COL["acc"])
            d.rounded_rectangle([bx + 2, by + 2, bx + cw - 2, by + ch - 2], radius=4, fill=rgba(f, a))
    d.text((CX, y + 2 * ph + 28), f"ROUND {i}/{G.ROUNDS}   green = share   red = grab", font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="mt")

_bus = {}
def bus_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _bus:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import bus_or_walk as G
        _bus[k] = (G, G.play(sc["bot"], _r.Random(sc["seed"]), trace=True)["log"])
    return _bus[k]

def s_bus(d, sc, t):
    G, log = bus_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(log), sc.get("upto", len(log)))
    tps = sc.get("tps", 10)
    if tps == "fit":
        tps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * tps))
    tick, buses, pos, mode, passed = log[i]
    done = i == len(log) - 1
    color = col(sc.get("color", "acc"))
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 330 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    lo, hi = -G.DEPOT, G.END
    def X(b): return x0 + 40 + (b - lo) / (hi - lo) * (x1 - x0 - 80)
    ry = y + 190 * K
    d.line([X(lo), ry, X(hi), ry], fill=rgba((90, 98, 115), a), width=int(10 * K))
    for b in range(0, G.END, G.GAP):
        d.line([X(b), ry - 70 * K, X(b), ry], fill=rgba(DIM, a), width=4)
        d.rectangle([X(b) - 9, ry - 78 * K, X(b) + 9, ry - 62 * K], fill=rgba(DIM, a))
    d.text((X(0), ry + 70 * K), "HOME", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="mt")
    d.text((X(hi), ry + 70 * K), "WORK", font=F("bold", 26 * K), fill=rgba(COL["acc"], a), anchor="rt")
    d.text((X(lo), ry + 70 * K), "DEPOT", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="lt")
    bw, bh = 2.4 * (x1 - x0 - 80) / (hi - lo), 56 * K
    for bp in buses:
        bx = X(bp)
        d.rounded_rectangle([bx - bw / 2, ry - 12 - bh, bx + bw / 2, ry - 12], radius=10, fill=rgba(COL["amb"], a))
    r = 20 * K
    if mode == "bus":
        mx, my = X(pos), ry - 12 - bh / 2
    else:
        mx, my = X(pos), ry + 38 * K
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=rgba(color, a), outline=rgba((15, 15, 20), a), width=4)
    sy = y + 360 * K
    d.text((x0 + 20, sy), f"time {tick}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="lt")
    label = {"stop": "WAITING", "walking": "WALKING", "bus": "ON THE BUS"}[mode]
    d.text((x1 - 20, sy), label, font=F("black", 56 * K), fill=rgba(color, a), anchor="rt")
    yy = sy + 90 * K
    if sc.get("show_passed", False):
        d.text((x0 + 20, yy), f"buses that passed me: {passed}", font=F("bold", 44 * K), fill=rgba(COL["red"] if passed else DIM, a), anchor="lt")
        yy += 70 * K
    if done:
        d.text((CX, yy + 20 * K), sc.get("done", "AT WORK"), font=F("black", 60 * K), fill=rgba(color, a), anchor="mt")
    elif sc.get("caption"):
        text_block(d, yy + 20 * K, sc["caption"], F("body", 34 * K), DIM, a)

_gl = {}
def lights_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _gl:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import green_light as G
        ga = G.play(sc["a"], _r.Random(sc["seed"]), trace=True)
        gb = G.play(sc["b"], _r.Random(sc["seed"]), trace=True)
        _gl[k] = (G, ga["offs"], ga["log"], gb["log"])
    return _gl[k]

def s_lights(d, sc, t):
    G, offs, la, lb = lights_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = max(len(la), len(lb))
    sps = sc.get("sps", "fit")  # game seconds per real second
    if sps == "fit":
        sps = max(1.0, n * G.DT / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * sps / G.DT))
    now = (i + 1) * G.DT
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 600 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    def X(m): return x0 + 50 + m / G.LENGTH * (x1 - x0 - 100)
    roads = [(la, col(sc.get("color_a", "red")), sc.get("name_a", sc["a"]), y + 160 * K),
             (lb, col(sc.get("color_b", "acc")), sc.get("name_b", sc["b"]), y + 430 * K)]
    lc = {"G": COL["acc"], "A": COL["amb"], "R": RED}
    for log, c, name, ry in roads:
        d.line([X(0), ry, X(G.LENGTH), ry], fill=rgba((90, 98, 115), a), width=int(8 * K))
        d.text((X(0), ry - 70 * K), name, font=F("black", 54 * K), fill=rgba(c, a), anchor="lb")
        for L, off in zip(G.LIGHTS, offs):
            lx, r = X(L), 14 * K
            d.line([lx, ry - 6, lx, ry - 30 * K], fill=rgba(DIM, a), width=3)
            d.ellipse([lx - r, ry - 30 * K - 2 * r, lx + r, ry - 30 * K], fill=rgba(lc[G.color(off, now)], a))
        d.line([X(G.LENGTH), ry - 40 * K, X(G.LENGTH), ry + 20 * K], fill=rgba(FG, a), width=4)
        tt, xx, vv, stops = log[min(i, len(log) - 1)]
        cw_, ch_ = 56 * K, 32 * K
        d.rounded_rectangle([X(xx) - cw_, ry + 8, X(xx), ry + 8 + ch_], radius=8, fill=rgba(c, a))
        fin = i >= len(log) - 1
        info = f"FINISHED {tt:.0f}s" if fin else f"{tt:.0f}s  {vv * 3.6:.0f} km/h"
        d.text((X(0), ry + 56 * K), info, font=F("bold", 44 * K), fill=rgba(c if fin else FG, a), anchor="lt")
        d.text((X(G.LENGTH), ry + 56 * K), f"stops: {stops}", font=F("bold", 44 * K), fill=rgba(RED if stops else DIM, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, y + 630 * K, sc["caption"], F("body", 34 * K), DIM, a)

_rv = {}
def vac_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _rv:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import robo_vac as V
        _rv[k] = (V, V.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _rv[k]

def s_vac(d, sc, t):
    V, g = vac_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    log = g["log"][: sc.get("upto", len(g["log"]) - 1) + 1]
    n = len(log)
    tps = sc.get("tps", "fit")  # turns per second
    if tps == "fit":
        tps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * tps))
    c = col(sc.get("color", "acc"))
    gy = y + 40 * K
    # fit grid + two text rows inside the toon card's crop window (CROP bottom 1300 on Shorts)
    cs = int(min((CW - 40) / V.COLS, ((1280 if SHORT else H - 170) - gy - 150 * K) / V.ROWS))
    gx = CX - cs * V.COLS / 2
    card(d, (gx - 20, gy - 20, gx + cs * V.COLS + 20, gy + cs * V.ROWS + 20), EDGE, (13, 16, 21), a, r=14, w=2)
    clean = {p for p, _ in log[: i + 1]}
    for xx in range(V.COLS):
        for yy in range(V.ROWS):
            box = [gx + xx * cs + 2, gy + yy * cs + 2, gx + (xx + 1) * cs - 2, gy + (yy + 1) * cs - 2]
            if (xx, yy) in g["block"]:
                d.rounded_rectangle(box, radius=6, fill=rgba((70, 58, 48), a))
            elif (xx, yy) in clean:
                d.rounded_rectangle(box, radius=6, fill=rgba(shade(c, 0.55), a))
            else:
                d.rounded_rectangle(box, radius=6, fill=rgba((44, 40, 36), a))
    d.text((gx + 6, gy + 4), "DOCK", font=F("bold", 18 * K), fill=rgba(FG, a * 0.8), anchor="lt")
    (px, py), bumps = log[i]
    r = cs * 0.42
    ccx, ccy = gx + (px + 0.5) * cs, gy + (py + 0.5) * cs
    d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=rgba(FG, a), outline=rgba(c, a), width=5)
    pct = len(clean) / g["floor"] * 100
    sy = gy + cs * V.ROWS + 35 * K
    d.text((gx, sy), sc.get("name", sc["bot"]), font=F("black", 52 * K), fill=rgba(c, a), anchor="lt")
    d.text((gx + cs * V.COLS, sy), f"{pct:.0f}% clean", font=F("black", 52 * K), fill=rgba(FG, a), anchor="rt")
    d.text((gx, sy + 68 * K), f"turn {i} of {V.BATTERY}", font=F("bold", 38 * K), fill=rgba(DIM, a), anchor="lt")
    d.text((gx + cs * V.COLS, sy + 68 * K), f"bumps: {bumps}", font=F("bold", 38 * K), fill=rgba(DIM, a), anchor="rt")

_pz = {}
def pizza_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _pz:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import pizza_rush as P
        _pz[k] = (P, P.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _pz[k]

def s_pizza(d, sc, t):
    P, g = pizza_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    fr = g["frames"][: sc.get("upto", len(g["frames"]))]
    n = len(fr)
    mps = sc.get("mps", "fit")  # game minutes per second
    if mps == "fit":
        mps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * mps))
    tm, pos, waiting, bag, done = fr[i]
    c = col(sc.get("color", "acc"))
    gy = y + 40 * K
    cs = int(min((CW - 40) / P.SIZE, ((1280 if SHORT else H - 170) - gy - 150 * K) / P.SIZE))
    gx = CX - cs * P.SIZE / 2
    card(d, (gx - 20, gy - 20, gx + cs * P.SIZE + 20, gy + cs * P.SIZE + 20), EDGE, (13, 16, 21), a, r=14, w=2)
    for xx in range(P.SIZE):
        for yy in range(P.SIZE):
            box = [gx + xx * cs + 8, gy + yy * cs + 8, gx + (xx + 1) * cs - 8, gy + (yy + 1) * cs - 8]
            d.rounded_rectangle(box, radius=8, fill=rgba((44, 40, 36), a))
    sx, sy0 = P.SHOP
    d.rounded_rectangle([gx + sx * cs + 4, gy + sy0 * cs + 4, gx + (sx + 1) * cs - 4, gy + (sy0 + 1) * cs - 4], radius=10, fill=rgba(shade(c, 0.55), a))
    d.text((gx + (sx + 0.5) * cs, gy + (sy0 + 0.5) * cs), "SHOP", font=F("bold", 20 * K), fill=rgba(FG, a), anchor="mm")
    od = g["od"]
    watch = sc.get("watch")
    for oid in waiting + bag:
        o = od[oid]
        age = tm - o["t"]
        cc = COL["acc"] if age <= 15 else COL["amb"] if age <= P.COLD else COL["red"]
        hx, hy = gx + (o["house"][0] + 0.5) * cs, gy + (o["house"][1] + 0.5) * cs
        r = cs * 0.22
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=rgba(cc, a))
    if watch is not None:
        o = od[watch]
        hx, hy = gx + (o["house"][0] + 0.5) * cs, gy + (o["house"][1] + 0.5) * cs
        if o["t"] < tm and (watch in waiting or watch in bag):
            r = cs * 0.42
            d.ellipse([hx - r, hy - r, hx + r, hy + r], outline=rgba(FG, a), width=5)
    px, py = pos
    r = cs * 0.3
    ccx, ccy = gx + (px + 0.5) * cs, gy + (py + 0.5) * cs
    d.rounded_rectangle([ccx - r, ccy - r * 0.7, ccx + r, ccy + r * 0.7], radius=8, fill=rgba(FG, a), outline=rgba(c, a), width=5)
    by = gy + cs * P.SIZE + 35 * K
    lx, rx = CX - (CW - 120) / 2, CX + (CW - 120) / 2
    d.text((lx, by), sc.get("name", sc["bot"]), font=F("black", 46 * K), fill=rgba(c, a), anchor="lt")
    d.text((rx, by), f"{done}/{g['orders']} delivered", font=F("black", 40 * K), fill=rgba(FG, a), anchor="rt")
    d.text((lx, by + 62 * K), f"minute {tm}", font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="lt")
    if watch is not None:
        o = od[watch]
        if tm <= o["t"]:
            txt, cc = "ringed: not ordered", DIM
        elif watch in waiting or watch in bag:
            txt, cc = f"ringed: waiting {tm - o['t']} min", RED
        else:
            txt, cc = f"ringed: {o['wait']} min", FG
        d.text((rx, by + 62 * K), txt, font=F("bold", 34 * K), fill=rgba(cc, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, by + 130 * K, sc["caption"], F("body", 34 * K), DIM, a)

_br = {}
def board_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _br:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import board_rush as B
        _br[k] = (B, B.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _br[k]

def s_board(d, sc, t):
    B, g = board_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    fr = g["frames"]
    n = len(fr)
    sps = sc.get("sps", "fit")  # game seconds per second
    if sps == "fit":
        sps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * sps))
    tm, aisle, seated, inline = fr[i]
    c = col(sc.get("color", "acc"))
    # plane drawn sideways: nose + door on the left, rows left to right, seats A-C on top, aisle, D-F below
    cs = int((CW - 40) / (B.ROWS + 1.5))
    gx = CX - cs * (B.ROWS + 1.5) / 2 + cs * 1.5
    gy = y + 60 * K
    card(d, (gx - cs * 1.5 - 10, gy - 20, gx + cs * B.ROWS + 20, gy + cs * 7 + 20), EDGE, (13, 16, 21), a, r=cs, w=2)
    d.text((gx - cs * 0.75, gy + cs * 3.5), "DOOR", font=F("bold", 16 * K), fill=rgba(DIM, a), anchor="mm")
    for r in range(B.ROWS):
        for j, s_ in enumerate("ABC_DEF"):
            box = [gx + r * cs + 3, gy + j * cs + 3, gx + (r + 1) * cs - 3, gy + (j + 1) * cs - 3]
            if s_ == "_":
                continue
            fill = shade(c, 0.75) if (r, s_) in seated else (44, 40, 36)
            d.rounded_rectangle(box, radius=6, fill=rgba(fill, a))
        p = aisle[r]
        if p is not None:
            stow = g["line"][p]["row"] == r
            ccx, ccy, rr = gx + (r + 0.5) * cs, gy + 3.5 * cs, cs * 0.36
            d.ellipse([ccx - rr, ccy - rr, ccx + rr, ccy + rr], fill=rgba(COL["amb"] if stow else FG, a))
    by = gy + cs * 7 + 45 * K
    lx, rx = CX - (CW - 60) / 2, CX + (CW - 60) / 2
    d.text((lx, by), sc.get("name", sc["bot"]), font=F("black", 50 * K), fill=rgba(c, a), anchor="lt")
    d.text((rx, by), f"{tm // 60}:{tm % 60:02d}", font=F("black", 50 * K), fill=rgba(FG, a), anchor="rt")
    d.text((lx, by + 68 * K), f"seated {len(seated)}/{g['n']}", font=F("bold", 36 * K), fill=rgba(DIM, a), anchor="lt")
    d.text((rx, by + 68 * K), f"in line {inline}", font=F("bold", 36 * K), fill=rgba(DIM, a), anchor="rt")
    d.text((lx, by + 120 * K), "amber = stowing a bag in the aisle", font=F("bold", 30 * K), fill=rgba(COL["amb"], a * 0.9), anchor="lt")
    if sc.get("caption"):
        text_block(d, by + 180 * K, sc["caption"], F("body", 34 * K), DIM, a)

_ld = {}
def merge_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _ld:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import lane_drop as L
        _ld[k] = (L, L.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _ld[k]

def s_merge(d, sc, t):
    L, g = merge_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    fr = g["frames"][:sc.get("upto", len(g["frames"]))]
    n = len(fr)
    sps = sc.get("sps", "fit")
    if sps == "fit":
        sps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * sps))
    tm, cars, done, q = fr[i]
    c = col(sc.get("color", "acc"))
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 560 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    def carcol(lane, v):
        return RED if v <= 1 else (COL["amb"] if lane == 0 else FG)
    # whole road strip
    pad = 30
    def X(m): return x0 + pad + m / L.END * (x1 - x0 - 2 * pad)
    sy, lh = y + 40 * K, 20 * K
    d.text((X(0), sy - 8), "the whole road (1.7 km)", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="lb")
    for ln in (0, 1):
        e = L.DROP if ln == 0 else L.END
        d.rectangle([X(0), sy + ln * lh, X(e), sy + (ln + 1) * lh - 3], fill=rgba((40, 44, 54), a))
    d.line([X(L.SIGN), sy - 4, X(L.SIGN), sy + lh], fill=rgba(COL["amb"], a), width=2)
    for ln, x, v in cars:
        d.rectangle([X(x), sy + ln * lh + 2, X(x + 1) - 1, sy + (ln + 1) * lh - 5], fill=rgba(carcol(ln, v), a))
    zx = X(L.DROP - 30)
    d.rectangle([zx, sy - 6, X(L.DROP + 8), sy + 2 * lh + 3], outline=rgba(c, a * 0.8), width=2)
    # close-up of the work zone
    v0, v1 = L.DROP - 30, L.DROP + 8
    def Z(m): return x0 + pad + (m - v0) / (v1 - v0) * (x1 - x0 - 2 * pad)
    zy, zl = sy + 2 * lh + 70 * K, 64 * K
    d.text((Z(v0), zy - 10), "close-up: where the left lane ends", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="lb")
    for ln in (0, 1):
        e = L.DROP if ln == 0 else v1
        d.rounded_rectangle([Z(v0), zy + ln * zl, Z(e), zy + (ln + 1) * zl - 6], radius=8, fill=rgba((40, 44, 54), a))
    for k in range(4):   # cones at the end of the left lane
        cx_, cy_ = Z(L.DROP) + 6 + k * 10, zy + 6 + k * (zl - 18) / 3
        d.polygon([(cx_, cy_), (cx_ - 7, cy_ + 16), (cx_ + 7, cy_ + 16)], fill=rgba(COL["amb"], a))
    cw = (Z(1) - Z(0))
    for ln, x, v in cars:
        if v0 <= x < v1:
            d.rounded_rectangle([Z(x) + 2, zy + ln * zl + 12, Z(x) + cw - 2, zy + (ln + 1) * zl - 18], radius=5,
                                fill=rgba(carcol(ln, v), a))
    by = zy + 2 * zl + 40 * K
    lx, rx = x0 + 40, x1 - 40
    d.text((lx, by), sc.get("name", sc["bot"]), font=F("black", 50 * K), fill=rgba(c, a), anchor="lt")
    d.text((rx, by), f"{tm // 60}:{tm % 60:02d}", font=F("black", 50 * K), fill=rgba(FG, a), anchor="rt")
    d.text((lx, by + 68 * K), f"jam {q * L.CELL:,.0f} m", font=F("bold", 38 * K), fill=rgba(RED if q > 20 else DIM, a), anchor="lt")
    d.text((rx, by + 68 * K), f"through {done}", font=F("bold", 38 * K), fill=rgba(DIM, a), anchor="rt")
    d.text((lx, by + 124 * K), "red = crawling   amber = left lane", font=F("bold", 30 * K), fill=rgba(DIM, a * 0.9), anchor="lt")
    if sc.get("caption"):
        text_block(d, by + 180 * K, sc["caption"], F("body", 34 * K), DIM, a)

_sr = {}
def escal_trace(sc):
    k = (sc["bot"], sc["seed"])
    if k not in _sr:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import step_rush as S
        _sr[k] = (S, S.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _sr[k]

def s_escal(d, sc, t):
    S, g = escal_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    fr = g["frames"][:sc.get("upto", len(g["frames"]))]
    n = len(fr)
    tps = sc.get("tps", "fit")
    if tps == "fit":
        tps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n - 1, int(max(0.0, t - sc["_start"] - 0.5) * tps))
    tk, lanes, q, off = fr[i]
    c = col(sc.get("color", "acc"))
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 590 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    qw = 150 * K                      # queue area on the left
    sx0, sx1 = x0 + 30 + qw, x1 - 30
    cw = (sx1 - sx0) / S.LEN
    ly, lh = y + 70 * K, 110 * K
    d.text((x0 + 30, ly - 14), "amber = walking   white = standing", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="lb")
    d.text((sx1, ly - 14), "bottom → top", font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="rb")
    for k, nm in ((0, "LEFT"), (1, "RIGHT")):
        yy = ly + k * (lh + 75 * K)
        d.rounded_rectangle([sx0, yy, sx1, yy + lh], radius=10, fill=rgba((40, 44, 54), a))
        for s_ in range(0, S.LEN, 2):  # step lines
            xx = sx0 + s_ * cw
            d.line([xx, yy + 6, xx, yy + lh - 6], fill=rgba((54, 60, 72), a), width=1)
        for s_, p in enumerate(lanes[k]):
            if p is not None:
                cx_, cy_, rr = sx0 + (s_ + 0.5) * cw, yy + lh / 2, max(5, cw * 0.9)
                d.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], fill=rgba(COL["amb"] if g["walk"][p] else FG, a))
        # queue at the foot: dots stacked in a block, plus the count
        qn = q[k]
        for j in range(min(qn, 24)):
            qx, qy = x0 + 30 + (j % 6) * 22 * K, yy + 14 + (j // 6) * 24 * K
            d.ellipse([qx, qy, qx + 14 * K, qy + 14 * K], fill=rgba(RED if qn > 12 else DIM, a))
        d.text((x0 + 30, yy + lh + 10), f"{nm} lane: {qn} in queue", font=F("bold", 30 * K), fill=rgba(RED if qn > 12 else DIM, a), anchor="lt")
    by = ly + 2 * lh + 140 * K
    lx, rx = x0 + 40, x1 - 40
    d.text((lx, by), sc.get("name", sc["bot"]), font=F("black", 50 * K), fill=rgba(c, a), anchor="lt")
    sec = tk // 2
    d.text((rx, by), f"{sec // 60}:{sec % 60:02d}", font=F("black", 50 * K), fill=rgba(FG, a), anchor="rt")
    d.text((lx, by + 68 * K), f"waiting {q[0] + q[1]}", font=F("bold", 38 * K), fill=rgba(RED if q[0] + q[1] > 20 else DIM, a), anchor="lt")
    d.text((rx, by + 68 * K), f"at the top {off}", font=F("bold", 38 * K), fill=rgba(DIM, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, by + 130 * K, sc["caption"], F("body", 34 * K), DIM, a)

_rd = {}
def rain_trace(sc, bot):
    k = (bot, sc["seed"])
    if k not in _rd:
        import random as _r, numpy as _np
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import rain_dash as R
        g = R.play(bot, _r.Random(sc["seed"]), trace=True)
        v, w, ts, xs = g["v"], g["wind"], g["ts"], g["xs"]
        # contact time of each hitting drop (same maths as rain_dash.hits)
        a_ = _np.maximum(ts + (R.H - R.TALL) / R.FALL, 0.0)
        r0, rel = xs - w * ts, w - v
        if abs(rel) < 1e-12:
            e0 = _np.full(len(ts), -_np.inf)
        else:
            e0 = _np.minimum((-R.TOP - r0) / rel, -r0 / rel)
        g["tc"] = _np.where(g["hit"], _np.maximum(a_, e0), _np.inf)
        _rd[k] = (R, g)
    return _rd[k]

def s_rain(d, sc, t):
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    runs = [(sc["a"], sc.get("name_a", sc["a"]), col(sc.get("color_a", "acc"))),
            (sc["b"], sc.get("name_b", sc["b"]), col(sc.get("color_b", "amb")))]
    gs = [rain_trace(sc, b) for b, _, _ in runs]
    R = gs[0][0]
    tmax = max(g["time"] for _, g in gs)
    sps = sc.get("sps", "fit")
    if sps == "fit":
        sps = tmax / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
    tg = max(0.0, t - sc["_start"] - 0.5) * sps
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 640 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    w = gs[0][1]["wind"]
    arrow = "→" if w > 0 else "←"
    d.text((x0 + 30, y + 14), f"wind {abs(w):.1f} m/s {arrow}  ({'at my back' if w > 0 else 'in my face'})",
           font=F("bold", 30 * K), fill=rgba(COL["amb"] if w > 0 else DIM, a), anchor="lt")
    VW, VH = 14.0, 3.2
    ppm = (x1 - x0 - 60) / VW
    lh = VH * ppm
    for k, ((bot, name, c), (_, g)) in enumerate(zip(runs, gs)):
        ly = y + 70 * K + k * (lh + 120 * K)
        tt = min(tg, g["time"])
        px = g["v"] * tt                       # front of my box
        vx0 = px - VW * 0.45
        X = lambda m: x0 + 30 + (m - vx0) * ppm
        Y = lambda h: ly + lh - h * ppm
        d.rounded_rectangle([x0 + 30, ly, x1 - 30, ly + lh], radius=10, fill=rgba((24, 30, 40), a))
        # dry ends: doorway at 0, shelter at D
        for e in (0.0, R.D):
            if vx0 - 3 < e < vx0 + VW + 3:
                ex = X(e) if e else X(0) - 2.0 * ppm
                d.rectangle([ex, Y(2.6), ex + 2.0 * ppm, Y(2.4)], fill=rgba(DIM, a))
        for m in range(0, int(R.D) + 1, 10):
            if vx0 <= m <= vx0 + VW:
                d.text((X(m), Y(0) - 6), f"{m} m", font=F("bold", 20 * K), fill=rgba((80, 90, 105), a), anchor="mb")
        # drops in view at game time tt
        age = tt - g["ts"]
        live = (age >= 0) & (age * R.FALL <= R.H) & (g["tc"] > tt)
        dx = g["xs"] + g["wind"] * age
        dh = R.H - R.FALL * age
        sel = live & (dx > vx0) & (dx < vx0 + VW) & (dh < VH)
        L = 0.28 / (g["wind"] ** 2 + R.FALL ** 2) ** 0.5
        for xx, hh in zip(dx[sel], dh[sel]):
            d.line([X(xx), Y(hh), X(xx - g["wind"] * L), Y(hh + R.FALL * L)], fill=rgba((120, 170, 230), a * 0.9), width=2)
        # me: a box TOP deep, TALL tall
        bx0, bx1 = X(px - R.TOP), X(px)
        d.rounded_rectangle([bx0 - 4, Y(R.TALL), bx1 + 4, Y(0)], radius=8, fill=rgba(c, a))
        d.ellipse([bx0 - 8, Y(R.TALL) - 22 * K, bx1 + 8, Y(R.TALL) + 4], fill=rgba(c, a))
        d.line([x0 + 30, Y(0), x1 - 30, Y(0)], fill=rgba(DIM, a), width=2)
        wet = int((g["tc"] <= tt).sum())
        by = ly + lh + 14 * K
        d.text((x0 + 40, by), f"{name}  {g['v']:.1f} m/s", font=F("black", 40 * K), fill=rgba(c, a), anchor="lt")
        done = tg >= g["time"]
        d.text((x1 - 40, by), f"{wet} drops", font=F("black", 40 * K),
               fill=rgba(FG, a), anchor="rt")
        d.text((x0 + 40, by + 52 * K), ("at the shelter" if done else f"{min(px, R.D):.0f} of {R.D:.0f} m"), font=F("bold", 28 * K), fill=rgba(DIM, a), anchor="lt")
    if sc.get("caption"):
        text_block(d, y + 660 * K, sc["caption"], F("body", 34 * K), DIM, a)

_hand = {}
def hand_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _hand:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import hand_duel as G
        _hand[k] = (G, G.play(sc["a"], sc["b"], _r.Random(sc["seed"]), trace=True)["log"])
    return _hand[k]

def throw_icon(d, cx, cy, s, m, c, a):
    if m == "R":
        d.ellipse([cx - s, cy - s * 0.85, cx + s, cy + s * 0.85], fill=rgba(c, a))
    elif m == "P":
        d.rounded_rectangle([cx - s * 0.75, cy - s, cx + s * 0.75, cy + s], radius=int(s * 0.15), fill=rgba(c, a))
        for f in (-0.4, 0.0, 0.4):
            d.line([cx - s * 0.5, cy + f * s, cx + s * 0.5, cy + f * s], fill=rgba((13, 16, 21), a), width=max(3, int(s * 0.08)))
    else:
        w = max(6, int(s * 0.2))
        d.line([cx - s * 0.9, cy - s, cx + s * 0.5, cy + s * 0.3], fill=rgba(c, a), width=w)
        d.line([cx + s * 0.9, cy - s, cx - s * 0.5, cy + s * 0.3], fill=rgba(c, a), width=w)
        for sx in (-0.5, 0.5):
            r = s * 0.32
            d.ellipse([cx + sx * s - r, cy + s * 0.55 - r, cx + sx * s + r, cy + s * 0.55 + r], outline=rgba(c, a), width=w)

def s_hand(d, sc, t):
    G, log = hand_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(log), sc.get("upto", len(log)))
    rps = sc.get("rps", 10)
    if rps == "fit":
        rps = max(1.0, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n, int(max(0.0, t - sc["_start"] - 0.5) * rps))   # throws so far
    score = (log[i - 1][2], log[i - 1][3]) if i else (0, 0)
    names = {"R": "ROCK", "P": "PAPER", "S": "SCISSORS"}
    x0, x1 = CX - CW / 2, CX + CW / 2
    cols = 20
    rows = G.THROWS // cols
    ph = (BOT + 40 - y - 60) / 2
    for p in (0, 1):
        py = y + p * (ph + 20)
        c = col(sc.get("color_b" if p else "color_a", "blue" if p else "amb"))
        card(d, (x0, py, x1, py + ph), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((x0 + 24, py + 16), sc.get("name_b" if p else "name_a", sc["b" if p else "a"]), font=F("black", 52 * K), fill=rgba(c, a), anchor="lt")
        d.text((x1 - 24, py + 10), f"{score[p]}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="rt")
        if i:
            m = log[i - 1][p]
            throw_icon(d, x0 + 70 * K, py + 150 * K, 38 * K, m, c, a)
            d.text((x0 + 130 * K, py + 150 * K), names[m], font=F("black", 44 * K), fill=rgba(FG, a), anchor="lm")
        gy = py + 210 * K
        cw = (x1 - x0 - 48) / cols
        ch = min(cw, (py + ph - 16 - gy) / rows)
        for j in range(G.THROWS):
            bx, by = x0 + 24 + (j % cols) * cw, gy + (j // cols) * ch
            if j >= i:
                f = (30, 35, 45)
            else:
                r = G.result(log[j][p], log[j][1 - p])
                f = COL["acc"] if r > 0 else (RED if r < 0 else (70, 78, 92))
            d.rounded_rectangle([bx + 2, by + 2, bx + cw - 2, by + ch - 2], radius=4, fill=rgba(f, a))
    d.text((CX, y + 2 * ph + 28), f"THROW {i}/{G.THROWS}   green = won   red = lost", font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, y + 2 * ph + 80 * K, sc["caption"], F("body", 34 * K), DIM, a)

_gift = {}
def gift_trace(sc):
    k = (tuple(sc["seats"]), sc["seed"])
    if k not in _gift:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import gift_grab as G
        _gift[k] = (G, G.play(list(sc["seats"]), _r.Random(sc["seed"]), trace=True)["log"])
    return _gift[k]

def s_gift(d, sc, t):
    G, log = gift_trace(sc)
    seats = sc["seats"]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = min(len(log), sc.get("upto", len(log)))
    eps = sc.get("eps", 2)
    if eps == "fit":
        eps = max(0.5, n / max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6)))
    i = min(n, int(max(0.0, t - sc["_start"] - 0.5) * eps))   # events so far
    held, steals = (log[i - 1][5], log[i - 1][6]) if i else ([None] * len(seats), {})
    vals = {e[2]: e[3] for e in log[:i]}
    names, colors = sc.get("names", {}), sc.get("colors", {})
    x0, x1 = CX - CW / 2, CX + CW / 2
    wrapped = len(seats) - len(vals)
    d.text((CX, y), f"WRAPPED GIFTS LEFT: {wrapped}", font=F("mono", 30 * K), fill=rgba(DIM, a), anchor="mt")
    y += 56 * K
    ev = log[i - 1] if i else None
    ncol, gap = (2 if SHORT else 4), 16   # 16:9 has room for 4 columns, not 4 rows
    rows = (len(seats) + ncol - 1) // ncol
    ch = (BOT - 150 * K - y - gap * (rows - 1)) / rows
    cw = (x1 - x0 - gap * (ncol - 1)) / ncol
    for s, bot in enumerate(seats):
        bx, by = x0 + (s % ncol) * (cw + gap), y + (s // ncol) * (ch + gap)
        c = col(colors.get(bot, "fg"))
        hot = ev is not None and (ev[1] == s or ev[4] == s)
        card(d, (bx, by, bx + cw, by + ch), c if hot else EDGE, (13, 16, 21), a, r=14, w=4 if hot else 2)
        d.text((bx + 18, by + 12), f"SEAT {s + 1}", font=F("mono", 24 * K), fill=rgba(DIM, a), anchor="lt")
        d.text((bx + 18, by + 44 * K), names.get(bot, bot), font=F("black", 40 * K), fill=rgba(c, a), anchor="lt")
        g = held[s]
        gx, gy = bx + cw - 24, by + ch / 2
        if g is None:
            d.text((gx, gy), "-", font=F("black", 56 * K), fill=rgba((70, 78, 92), a), anchor="rm")
        else:
            v = vals[g]
            k = steals.get(g, 0)
            d.text((gx, gy - 8 * K), str(v), font=F("black", 66 * K), fill=rgba(RED if k >= G.LOCK else FG, a), anchor="rm")
            for j in range(G.LOCK):
                r = 8 * K
                cx, cy = bx + 150 * K + j * 26 * K, by + 12 + 12 * K
                fill = RED if j < k else (40, 46, 58)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(fill, a))
            # locked gifts: all 3 dots red and the value turns red (no room for a word on the card)
    if ev is not None:
        who = f"Seat {ev[1] + 1} ({names.get(seats[ev[1]], seats[ev[1]])})"
        msg = f"{who} opens: {ev[3]}" if ev[0] == "open" else f"{who} steals {ev[3]} from seat {ev[4] + 1}" + (": LOCKED" if ev[6][ev[2]] >= G.LOCK else "")
        f = fit_font(d, msg, "bold", 40 * K, CW, 1)
        d.text((CX, BOT - 110 * K), msg, font=f, fill=rgba(ACC if ev[0] == "open" else RED, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, BOT - 50 * K, sc["caption"], F("body", 30 * K), DIM, a)

_heat = {}
def heat_trace(sc, bot):
    k = (bot, sc["seed"])
    if k not in _heat:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import heat_dial as HD
        r = HD.play(bot, 1, sc["seed"], trace=True)
        _heat[k] = (HD, {"T": r["T"][0], "on": r["on"][0], "out": r["out"][0]})
    return _heat[k]

def s_heat(d, sc, t):
    """One real day of games/heat_dial.py: indoor temperature of two bots, minute by minute."""
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    runs = [(sc["a"], sc.get("name_a", sc["a"]), col(sc.get("color_a", "acc"))),
            (sc["b"], sc.get("name_b", sc["b"]), col(sc.get("color_b", "red")))]
    gs = [heat_trace(sc, b)[1] for b, _, _ in runs]
    HD = heat_trace(sc, runs[0][0])[0]
    h0, h1 = sc.get("from", 16.0), sc.get("upto", 22.0)
    span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.4))
    hn = h0 + (h1 - h0) * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    if sc.get("keys"):   # [[seconds into the scene, hour of day], ...] to sync the clock with the narration
        import numpy as _np
        ks = sc["keys"]
        hn = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    x0, x1 = CX - CW / 2, CX + CW / 2
    card(d, (x0, y - 10, x1, y + 560 * K), EDGE, (13, 16, 21), a, r=14, w=2)
    hh, mm = int(hn) % 24, int(round((hn % 1) * 60)) % 60
    clock = f"{(hh - 1) % 12 + 1}:{mm:02d} {'PM' if hh >= 12 else 'AM'}"
    d.text((x0 + 30, y + 16), clock, font=F("black", 46 * K), fill=rgba(FG, a), anchor="lt")
    i_now = int(hn * 60)
    d.text((x1 - 30, y + 24), f"outside {gs[0]['out'][min(i_now, 1439)]:.0f}°F", font=F("bold", 32 * K),
           fill=rgba(DIM, a), anchor="rt")
    lo, hi = sc.get("tmin", 50.0), sc.get("tmax", 80.0)
    px0, px1 = x0 + 110, x1 - 30
    py0, py1 = y + 80 * K, y + 360 * K
    X = lambda h: px0 + (h - h0) / (h1 - h0) * (px1 - px0)
    Y = lambda T: py1 - (min(max(T, lo), hi) - lo) / (hi - lo) * (py1 - py0)
    for T in range(int(lo), int(hi) + 1, 10):
        d.line([px0, Y(T), px1, Y(T)], fill=rgba((40, 48, 60), a), width=1)
        d.text((px0 - 14, Y(T)), f"{T}°", font=F("bold", 24 * K), fill=rgba((90, 100, 115), a), anchor="rm")
    for T, lab in ((HD.COMFY, "68° comfy"),):
        for xx in range(int(px0), int(px1), 24):
            d.line([xx, Y(T), xx + 12, Y(T)], fill=rgba(DIM, a), width=2)
        d.text((px1, Y(T) - 6), lab, font=F("bold", 22 * K), fill=rgba(DIM, a), anchor="rb")
    if h0 <= sc.get("mark", 18.0) <= h1:
        mx = X(sc.get("mark", 18.0))
        d.line([mx, py0, mx, py1], fill=rgba((70, 80, 95), a), width=2)
        d.text((mx + 8, py0), sc.get("mark_label", "home"), font=F("bold", 22 * K), fill=rgba(DIM, a), anchor="lt")
    for h in range(int(h0), int(h1) + 1, 2):
        d.text((X(h), py1 + 10), f"{(h - 1) % 12 + 1}{'pm' if h % 24 >= 12 else 'am'}", font=F("bold", 22 * K),
               fill=rgba((90, 100, 115), a), anchor="mt")
    for k, ((bot, name, c), g) in reversed(list(enumerate(zip(runs, gs)))):
        i0, i1 = int(h0 * 60), max(int(h0 * 60) + 1, min(i_now, 1439))
        pts = [(X(i / 60), Y(g["T"][i])) for i in range(i0, i1 + 1, 2)]
        if len(pts) > 1:
            d.line(pts, fill=rgba(c, a), width=(4 if k == 0 else 10), joint="curve")
        Tn = g["T"][i1]
        d.ellipse([pts[-1][0] - 9, pts[-1][1] - 9, pts[-1][0] + 9, pts[-1][1] + 9], fill=rgba(c, a))
        by = py1 + 50 * K + k * 66 * K
        fuel = g["on"][int(h0 * 60):i1 + 1].sum() / 60.0   # furnace hours since the replay starts
        flame = "on" if g["on"][i1] else "off"
        d.text((x0 + 40, by), f"{name}", font=F("black", 38 * K), fill=rgba(c, a), anchor="lt")
        d.text((x0 + 40 + 230 * K, by + 6), f"{Tn:.0f}°F  furnace {flame}", font=F("bold", 30 * K),
               fill=rgba(COL["amb"] if flame == "on" else DIM, a), anchor="lt")
        d.text((x1 - 40, by + 6), f"{fuel:.1f} h", font=F("black", 34 * K), fill=rgba(FG, a), anchor="rt")
    if sc.get("caption"):
        text_block(d, y + 580 * K, sc["caption"], F("body", 34 * K), DIM, a)

_pop = {}
def pop_trace(sc):
    k = (sc["seed"], sc["bag"])
    if k not in _pop:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import pop_stop as PS
        r = {b: PS.play(b, sc["bag"] + 1, sc["seed"], trace=True)[-1] for b in PS.BOTS}
        _pop[k] = (PS, r)
    return _pop[k]

def s_pop(d, sc, t):
    """One real bag of games/pop_stop.py: kernels pop and burn as the microwave runs; bots' stop lines."""
    import numpy as _np
    PS, r = pop_trace(sc)
    w, _, _, _, _, (pt, ps) = r["button"]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    upto = sc.get("upto", 170.0)
    span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.2))
    tn = upto * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    if sc.get("keys"):
        ks = sc["keys"]
        tn = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    x0, x1 = CX - CW / 2, CX + CW / 2
    d.text((x0 + 10, y), f"{int(tn) // 60}:{int(tn) % 60:02d}", font=F("black", 64 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 10, y + 14), f"{w:,.0f} W microwave", font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="rt")
    y += 96 * K
    cols, rows = 25, 12
    cell = (x1 - x0) / cols
    for i in range(PS.N):
        cx, cy = x0 + (i % cols + 0.5) * cell, y + (i // cols + 0.5) * cell
        popped = pt[i] < tn
        if not popped:
            c, rr = (95, 88, 60), cell * 0.18
        elif tn - pt[i] > ps[i]:
            c, rr = (120, 70, 35), cell * 0.38
        else:
            c, rr = (250, 244, 225), cell * 0.40
        if popped and pt[i] > tn - 0.25:
            rr *= 1.25          # just popped
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(c, a))
    y += rows * cell + 24 * K
    popped = pt < tn
    burnt = popped & (tn - pt > ps)
    d.text((x0 + 10, y), f"good {int(popped.sum() - burnt.sum())}", font=F("black", 40 * K), fill=rgba(FG, a), anchor="lt")
    d.text((CX, y), f"burnt {int(burnt.sum())}", font=F("black", 40 * K), fill=rgba((200, 120, 70), a), anchor="mt")
    d.text((x1 - 10, y), f"unpopped {int((~popped).sum())}", font=F("black", 40 * K), fill=rgba(DIM, a), anchor="rt")
    y += 70 * K
    # pops per second strip
    h = 110 * K
    X = lambda s: x0 + s / upto * (x1 - x0)
    cnt = _np.histogram(pt[_np.isfinite(pt)], bins=int(upto), range=(0, upto))[0]
    mx = max(1, cnt.max())
    for sec in range(int(min(tn, upto))):
        bh = cnt[sec] / mx * h
        d.rectangle([X(sec), y + h - bh, X(sec + 1) - 1, y + h], fill=rgba((150, 160, 175), a))
    d.line([X(tn), y - 6, X(tn), y + h + 6], fill=rgba(ACC, a), width=3)
    d.text((x0, y + h + 8), "pops per second", font=F("bold", 22 * K), fill=rgba((90, 100, 115), a), anchor="lt")
    for j, m in enumerate(sc.get("marks", [])):
        _, st, good, bur, _ = r[m["bot"]][:5]
        if tn < st:
            continue
        c = col(m.get("color", "acc"))
        d.line([X(st), y - 10, X(st), y + h], fill=rgba(c, a), width=5)
        msg = f"{m['name']} stops at {int(st) // 60}:{int(st) % 60:02d}: {good} good, {bur} burnt"
        f = fit_font(d, msg, "bold", 36 * K, CW, 1)
        d.text((CX, y + h + 50 * K + j * 54 * K), msg, font=f, fill=rgba(c, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, BOT - 50 * K, sc["caption"], F("body", 30 * K), DIM, a)

_flat = {}
def flat_trace(sc):
    k = (sc["seed"], sc["hunt"])
    if k not in _flat:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import flat_hunt as FH
        r = {b: FH.play(b, sc["hunt"] + 1, sc["seed"], trace=True)[-1] for b in FH.BOTS}
        _flat[k] = (FH, r)
    return _flat[k]

def s_flat(d, sc, t):
    """One real hunt of games/flat_hunt.py: 20 apartments revealed in order; each bot's pick gets a ring."""
    import numpy as _np
    FH, r = flat_trace(sc)
    f = r["first"][3]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    upto = sc.get("upto", FH.N)
    if sc.get("keys"):
        ks = sc["keys"]
        n = int(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    else:
        span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
        n = int(upto * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span))
    n = max(0, min(upto, n))
    x0, x1 = CX - CW / 2, CX + CW / 2
    look = sc.get("look", 0)
    ncol, gap = 4, 14
    rows = (FH.N + ncol - 1) // ncol
    marks = sc.get("marks", [])
    ch = min(230 * K, (BOT - 80 * K - len(marks) * 54 * K - y - gap * (rows - 1)) / rows)
    cw = (x1 - x0 - gap * (ncol - 1)) / ncol
    best = max(f)
    picks = {}
    for m in marks:
        i = r[m["bot"]][4]
        picks.setdefault(i, []).append(m)
    for i in range(FH.N):
        bx, by = x0 + (i % ncol) * (cw + gap), y + (i // ncol) * (ch + gap)
        shown = i < n
        fill = (34, 42, 70) if (i < look) else (13, 16, 21)
        edge, w = EDGE, 2
        ms = [m for m in picks.get(i, []) if shown]
        if ms:
            edge, w = col(ms[0].get("color", "acc")), 7
        card(d, (bx, by, bx + cw, by + ch), edge, fill, a, r=14, w=w)
        d.text((bx + 12, by + 8), f"#{i + 1}", font=F("mono", 22 * K), fill=rgba(DIM, a), anchor="lt")
        if shown:
            v = f[i]
            c = ACC if (v == best and n >= FH.N) else FG
            d.text((bx + cw / 2, by + ch / 2 + 8 * K), str(v), font=F("black", 72 * K), fill=rgba(c, a), anchor="mm")
        else:
            d.text((bx + cw / 2, by + ch / 2 + 8 * K), "?", font=F("black", 48 * K), fill=rgba((60, 68, 82), a), anchor="mm")
        if len(ms) > 1:
            for j, m in enumerate(ms[1:]):
                rr = 9 * K
                cx, cy = bx + cw - 18 - j * 24 * K, by + 18
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(col(m.get("color", "acc")), a))
    y += rows * (ch + gap) + 6 * K
    if look:
        d.text((x0, y), f"Blue #1-#{look}: the 37% rule only looks", font=F("bold", 32 * K), fill=rgba((110, 125, 160), a), anchor="lt")
    y += 44 * K
    for j, m in enumerate(marks):
        sc_, _, stuck, _, i = r[m["bot"]]
        if n <= i:
            continue
        c = col(m.get("color", "acc"))
        msg = f"{m['name']}: takes #{i + 1}, score {sc_}" + (" (stuck with the last)" if stuck else "")
        ff = fit_font(d, msg, "bold", 36 * K, CW, 1)
        d.text((CX, y + j * 54 * K), msg, font=ff, fill=rgba(c, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, BOT - 50 * K, sc["caption"], F("body", 30 * K), DIM, a)

_snow = {}
def snow_trace(sc):
    k = (sc["a"], sc["b"], sc["seed"])
    if k not in _snow:
        import random as _r
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import snow_fort as G
        r = G.play(sc["a"], sc["b"], _r.Random(sc["seed"]), trace=True)
        log = r[4]
        st = [(e[0], e[2]) for e in log if e[1] == "state"]
        throws = [(e[0], e[2]) for e in log if e[1] == "throw"]
        lands = [(e[0], e[1], e[2]) for e in log if isinstance(e[1], int)]
        _snow[k] = (G, r, st, throws, lands)
    return _snow[k]

def snow_kid(d, x, gy, s, crouch, c, a, face):
    """A round kid in a hat: body, head, hat; crouched = squashed low."""
    bh = s * (0.55 if crouch else 1.0)
    d.rounded_rectangle([x - s * 0.42, gy - bh, x + s * 0.42, gy], radius=int(s * 0.2), fill=rgba(c, a))
    hr = s * 0.3
    hy = gy - bh - hr * 0.9
    d.ellipse([x - hr, hy - hr, x + hr, hy + hr], fill=rgba((235, 205, 175), a))
    d.pieslice([x - hr, hy - hr * 1.25, x + hr, hy + hr * 0.75], 180, 360, fill=rgba(c, a))
    ex = x + face * hr * 0.4
    d.ellipse([ex - 4, hy - 2, ex + 4, hy + 6], fill=rgba((20, 22, 28), a))

def s_snow(d, sc, t):
    """One real game of games/snow_fort.py: side view, two players, walls, snowballs in flight."""
    import numpy as _np
    G, r, st, throws, lands = snow_trace(sc)
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    end = sc.get("upto", st[-1][0])
    span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
    gt = end * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    if sc.get("keys"):
        ks = sc["keys"]
        gt = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    i = max(0, min(len(st) - 1, int(round(gt / G.DT)) - 1))
    state = st[i][1]
    x0, x1 = CX - CW / 2, CX + CW / 2
    names = [sc.get("name_a", sc["a"]), sc.get("name_b", sc["b"])]
    cs = [col(sc.get("color_a", "amb")), col(sc.get("color_b", "blue"))]
    d.text((x0 + 10, y), f"{int(gt) // 60}:{int(gt) % 60:02d}", font=F("black", 60 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 10, y + 12), f"{abs(state[1][0] - state[0][0]):.0f} m apart", font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="rt")
    y += 90 * K
    fh = 470 * K
    card(d, (x0, y, x1, y + fh), EDGE, (16, 24, 36), a, r=14, w=2)
    gy = y + fh - 50 * K
    d.rectangle([x0 + 3, gy, x1 - 3, y + fh - 3], fill=rgba((225, 235, 245), a))
    X = lambda m: x0 + 70 * K + m / G.START * (x1 - x0 - 140 * K)
    s = 160 * K
    bw, bh = 44 * K, 38 * K
    for p in (0, 1):
        px, act, balls, wall, wx, hits = state[p]
        face = 1 if p == 0 else -1
        if wall > 0:
            wxp = X(wx) + face * 82 * K
            for b in range(wall):
                d.rectangle([wxp - bw / 2, gy - (b + 1) * bh, wxp + bw / 2, gy - b * bh - 2], fill=rgba((245, 250, 255), a), outline=rgba((170, 190, 210), a))
        snow_kid(d, X(px), gy, s, act in G.CROUCH, cs[p], a, face)
    for (tt, p) in throws:            # balls in the air
        if tt <= gt < tt + 0.5:
            f = (gt - tt) / 0.5
            sx = X(state[p][0]); ex = X(state[1 - p][0])
            bx = sx + (ex - sx) * f
            by = gy - s * 1.1 - math.sin(f * math.pi) * 90 * K
            rr = 14 * K
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=rgba((255, 255, 255), a), outline=rgba((150, 170, 190), a))
    for (tt, p, res) in lands:        # flash what happened for 0.6 s
        if tt <= gt < tt + 0.6:
            msg, c = {"hit": ("HIT!", RED), "wall": ("WALL", (200, 220, 240)), "miss": ("miss", DIM)}[res]
            d.text((X(state[p][0]), y + 20 * K), msg, font=F("black", 48 * K), fill=rgba(c, a), anchor="mt")
    y += fh + 20 * K
    acts = {"make": "packing a snowball", "build": "building the wall", "throw": "throwing", "step": "walking in", None: ""}
    for p in (0, 1):
        px, act, balls, wall, wx, hits = state[p]
        rh = 120 * K
        card(d, (x0, y, x1, y + rh), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((x0 + 22, y + 14), names[p], font=F("black", 46 * K), fill=rgba(cs[p], a), anchor="lt")
        d.text((x0 + 22, y + 70 * K), f"{acts.get(act, '')}  ·  {balls} ball{'s' if balls != 1 else ''}  ·  wall {wall}", font=F("bold", 30 * K), fill=rgba(DIM, a), anchor="lt")
        for h in range(G.HITS):     # hits taken: red dots fill in
            hx = x1 - 30 * K - h * 46 * K
            rr = 16 * K
            filled = h < hits
            d.ellipse([hx - rr, y + 40 * K - rr, hx + rr, y + 40 * K + rr], fill=rgba(RED if filled else (40, 46, 58), a))
        d.text((x1 - 22, y + 76 * K), "hits taken", font=F("bold", 24 * K), fill=rgba(DIM, a), anchor="rt")
        y += rh + 14 * K
    if sc.get("caption"):
        text_block(d, y + 10 * K, sc["caption"], F("body", 30 * K), DIM, a)

_ice = {}
def ice_trace(sc, bot):
    """Per-bot list of segments (t0, t1, kind, hole_a, hole_b) and fish times for one real day of games/ice_hole.py."""
    k = (bot, sc["seed"])
    if k not in _ice:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import ice_hole as G
        fish, moves, fished, log = G.play(bot, sc["seed"], trace=True)
        segs, fishes, h = [], [], None
        for (t0, hole, ev) in log:
            if hole is None:
                _, a, b, cost = ev
                segs.append((t0, t0 + cost, "walk", a, b)); h = b
            else:
                dur = 2 if ev == "fish" else 1
                segs.append((t0, t0 + dur, "fish", hole, hole)); h = hole
                if ev == "fish": fishes.append(t0)
        _ice[k] = (G, segs, fishes, fish, moves)
    return _ice[k]

def s_ice(d, sc, t):
    """One real day of games/ice_hole.py: the lake from above, 12 holes, fish schools, two anglers."""
    import numpy as _np, random as _r
    bots = [sc["a"], sc["b"]]
    G = ice_trace(sc, bots[0])[0]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    end = sc.get("upto", G.DAY)
    span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
    gt = end * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    if sc.get("keys"):
        ks = sc["keys"]
        gt = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    gt = max(0.0, min(G.DAY - 0.01, gt))
    x0, x1 = CX - CW / 2, CX + CW / 2
    names = [sc.get("name_a", bots[0]), sc.get("name_b", bots[1])]
    cs = [col(sc.get("color_a", "amb")), col(sc.get("color_b", "acc"))]
    d.text((x0 + 10, y), f"{int(gt) // 60}:{int(gt) % 60:02d}", font=F("black", 60 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 10, y + 14), "of a 4-hour day", font=F("bold", 32 * K), fill=rgba(DIM, a), anchor="rt")
    y += 84 * K
    lh = (x1 - x0) * G.LAKE_H / G.LAKE_W
    card(d, (x0, y, x1, y + lh), (170, 195, 220), (196, 214, 230), a, r=18, w=3)
    X = lambda m: x0 + m / G.LAKE_W * (x1 - x0)
    Y = lambda m: y + m / G.LAKE_H * lh
    sch, _ = G.make_lake(_r.Random(sc["seed"]))
    m = int(gt)
    blob = Image.new("RGBA", (int(x1 - x0), int(lh)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blob)
    for path in sch:                 # each school: a soft dark-blue patch under the ice
        sx, sy = path[m]
        for rr, al in ((2.2, 0.24), (1.5, 0.36), (0.8, 0.52)):
            R = rr * G.SPREAD / G.LAKE_W * (x1 - x0)
            px, py = sx / G.LAKE_W * (x1 - x0), sy / G.LAKE_H * lh
            bd.ellipse([px - R, py - R, px + R, py + R], fill=(40, 80, 140, int(255 * al * a)))
    blob = blob.filter(ImageFilter.GaussianBlur(18))
    d._image.alpha_composite(blob, (int(x0), int(y))) if d._image.mode == "RGBA" else d._image.paste(blob, (int(x0), int(y)), blob)
    for i, (hx, hy) in enumerate(G.HOLES):
        rr = 26 * K
        d.ellipse([X(hx) - rr, Y(hy) - rr, X(hx) + rr, Y(hy) + rr], fill=rgba((18, 30, 46), a), outline=rgba((235, 245, 255), a), width=4)
    off = [(-34 * K, -34 * K), (34 * K, 34 * K)]
    for p, bot in enumerate(bots):
        _, segs, fishes, fish, moves = ice_trace(sc, bot)
        seg = next((s_ for s_ in segs if s_[0] <= gt < s_[1]), segs[-1])
        ha, hb = G.HOLES[seg[3]], G.HOLES[seg[4]]
        f = 0.0 if seg[2] == "fish" else min(1.0, (gt - seg[0]) / max(0.01, seg[1] - seg[0]))
        bx, by = X(ha[0] + (hb[0] - ha[0]) * f) + off[p][0], Y(ha[1] + (hb[1] - ha[1]) * f) + off[p][1]
        rr = 22 * K
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=rgba(cs[p], a), outline=rgba((20, 22, 28), a), width=4)
        if any(ft <= gt < ft + 2.5 for ft in fishes):
            d.text((bx, by - 34 * K), "FISH!", font=F("black", 40 * K), fill=rgba(cs[p], a), anchor="mb", stroke_width=4, stroke_fill=(20, 22, 28))
    y += lh + 18 * K
    for p, bot in enumerate(bots):
        _, segs, fishes, fish, moves = ice_trace(sc, bot)
        n = sum(1 for ft in fishes if ft <= gt)
        mv = sum(1 for s_ in segs if s_[2] == "walk" and s_[0] <= gt)
        rh = 96 * K
        card(d, (x0, y, x1, y + rh), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((x0 + 22, y + rh / 2), names[p], font=F("black", 44 * K), fill=rgba(cs[p], a), anchor="lm")
        d.text((x1 - 22, y + rh / 2), f"{n} fish · {mv} move{'' if mv == 1 else 's'}", font=F("bold", 38 * K), fill=rgba(FG, a), anchor="rm")
        y += rh + 12 * K
    if sc.get("caption"):
        text_block(d, y + 6 * K, sc["caption"], F("body", 30 * K), DIM, a)

_sub = {}
def sub_trace(sc, bot):
    """(shots, log [(cell, result)], fleet) for one real game of games/sub_hunt.py."""
    k = (bot, sc["seed"])
    if k not in _sub:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import sub_hunt as G
        _sub[k] = (G,) + tuple(G.play(bot, sc["seed"], trace=True))
    return _sub[k]

def s_sub(d, sc, t):
    """One real fleet of games/sub_hunt.py hunted by two bots side by side, one shot each per step."""
    import numpy as _np
    bots = [sc["a"], sc["b"]]
    G = sub_trace(sc, bots[0])[0]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    most = max(sub_trace(sc, b)[1] for b in bots)
    if sc.get("keys"):
        ks = sc["keys"]
        n = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    else:
        span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
        n = most * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    n = int(max(0, min(most, n)))
    d.text((CX, y), f"SHOT {n}", font=F("black", 72 * K), fill=rgba(FG, a), anchor="mt")
    y += 100 * K
    x0, x1 = CX - CW / 2, CX + CW / 2
    pw = (x1 - x0 - 24) / 2
    cs = [col(sc.get("color_a", "amb")), col(sc.get("color_b", "acc"))]
    names = [sc.get("name_a", bots[0]), sc.get("name_b", bots[1])]
    for p, bot in enumerate(bots):
        _, shots, log, fleet = sub_trace(sc, bot)
        px = x0 + p * (pw + 24)
        cw = (pw - 20) / G.N
        ph = 80 * K + cw * G.N + 150 * K
        card(d, (px, y, px + pw, y + ph), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((px + pw / 2, y + 18), names[p], font=F("black", 46 * K), fill=rgba(cs[p], a), anchor="mt")
        gx, gy = px + 10, y + 80 * K
        k = min(n, shots)
        done = log[:k]
        sunk = set()
        for s_ in fleet:
            if all(c in {x for x, _ in done} for c in s_):
                sunk.update(s_)
        tried = {x: r for x, r in done}
        subcells = {c for s_ in fleet for c in s_}
        for r in range(G.N):
            for c in range(G.N):
                bx, by = gx + c * cw, gy + r * cw
                f = (22, 44, 70) if (r, c) not in subcells else (40, 62, 88)
                if (r, c) in sunk:
                    f = cs[p]
                elif tried.get((r, c)) in ("hit", "sunk"):
                    f = RED
                d.rectangle([bx + 1.5, by + 1.5, bx + cw - 1.5, by + cw - 1.5], fill=rgba(f, a))
                if tried.get((r, c)) == "miss":
                    rr = cw * 0.13
                    d.ellipse([bx + cw / 2 - rr, by + cw / 2 - rr, bx + cw / 2 + rr, by + cw / 2 + rr], fill=rgba((200, 215, 235), a))
        if 0 < k and n <= shots:
            (lr, lc), _r = log[k - 1]
            bx, by = gx + lc * cw, gy + lr * cw
            d.rectangle([bx - 2, by - 2, bx + cw + 2, by + cw + 2], outline=rgba(FG, a), width=4)
        ns = sum(1 for _, r in done if r == "sunk")
        sy = gy + cw * G.N + 22 * K
        if n >= shots:
            d.text((px + pw / 2, sy), f"ALL SUNK", font=F("black", 50 * K), fill=rgba(cs[p], a), anchor="mt")
            d.text((px + pw / 2, sy + 64 * K), f"in {shots} shots", font=F("bold", 40 * K), fill=rgba(FG, a), anchor="mt")
        else:
            d.text((px + pw / 2, sy), f"{ns}/5 sunk", font=F("black", 50 * K), fill=rgba(FG, a), anchor="mt")
            hits = sum(1 for _, r in done if r != "miss")
            d.text((px + pw / 2, sy + 64 * K), f"{hits} hits · {k - hits} misses", font=F("bold", 34 * K), fill=rgba(DIM, a), anchor="mt")
    y += 80 * K + ((x1 - x0 - 24) / 2 - 20) + 150 * K + 20 * K
    d.text((CX, y), "faint = hidden sub   red = hit   dot = miss", font=F("mono", 26 * K), fill=rgba(DIM, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, y + 50 * K, sc["caption"], F("body", 30 * K), DIM, a)

_roll = {}
def roll_trace(sc, bot):
    """(G, kg, t, log [(t, pos, kg, got)], yard) for one real yard of games/snow_roll.py."""
    k = (bot, sc["seed"])
    if k not in _roll:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import snow_roll as G
        kg, tt, log, yard, _ss = G.play(bot, sc["seed"], trace=True)
        _roll[k] = (G, kg, tt, log, yard)
    return _roll[k]

def s_roll(d, sc, t):
    """One real yard of games/snow_roll.py rolled by two bots, one yard above the other, on the same game clock."""
    import numpy as _np
    bots = [sc["a"], sc["b"]]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    if sc.get("keys"):
        ks = sc["keys"]
        gt = float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks]))
    else:
        span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
        gt = 480 * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span)
    m, s_ = divmod(int(gt), 60)
    d.text((CX, y), f"{m}:{s_:02d} / 8:00", font=F("black", 60 * K), fill=rgba(FG, a), anchor="mt")
    y += 80 * K
    x0, x1 = CX - CW / 2, CX + CW / 2
    cs = [col(sc.get("color_a", "amb")), col(sc.get("color_b", "acc"))]
    names = [sc.get("name_a", bots[0]), sc.get("name_b", bots[1])]
    G0 = roll_trace(sc, bots[0])[0]
    cw = min((x1 - x0 - 20) / G0.COLS, (1290 - y - 2 * (56 * K + 20 + 16 * K) - 36) / (2 * G0.ROWS))
    gw = cw * G0.COLS + 20
    x0, x1 = CX - gw / 2, CX + gw / 2
    for p, bot in enumerate(bots):
        G, kg_end, t_end, log, yard = roll_trace(sc, bot)
        ph = 56 * K + cw * G.ROWS + 20
        card(d, (x0, y, x1, y + ph), EDGE, (13, 16, 21), a, r=14, w=2)
        k = 0
        while k + 1 < len(log) and log[k + 1][0] <= gt:
            k += 1
        _t, pos, kg, _g = log[k]
        gone = {c for e in log[1:k + 1] for c in e[3]}
        gone.add(log[0][1])
        d.text((x0 + 20, y + 14), names[p], font=F("black", 38 * K), fill=rgba(cs[p], a), anchor="lt")
        d.text((x1 - 20, y + 14), f"{kg:.0f} kg", font=F("black", 38 * K), fill=rgba(FG, a), anchor="rt")
        gx, gy = x0 + 10, y + 56 * K
        for r in range(G.ROWS):
            for c in range(G.COLS):
                dep = 0.0 if (r, c) in gone else yard[r][c]
                if dep <= 0:
                    f = (52, 64, 46)
                else:
                    q = min(1.0, dep / 18.0)
                    f = (int(120 + 135 * q), int(140 + 115 * q), int(170 + 85 * q))
                bx, by = gx + c * cw, gy + r * cw
                d.rectangle([bx + 1, by + 1, bx + cw - 1, by + cw - 1], fill=rgba(f, a))
        rad = cw * G.diameter_cm(kg) / 50.0 / 2
        bx, by = gx + (pos[1] + 0.5) * cw, gy + (pos[0] + 0.5) * cw
        d.ellipse([bx - rad, by - rad, bx + rad, by + rad], fill=rgba((250, 252, 255), a), outline=rgba(cs[p], a), width=6)
        y += ph + 16 * K
    d.text((CX, y), "white = deep snow   green = bare ground", font=F("mono", 26 * K), fill=rgba(DIM, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, y + 50 * K, sc["caption"], F("body", 30 * K), DIM, a)

def s_cal(d, sc, t):
    """cal: title, days: [{n (day number), m (month, e.g. "DEC"), mark: check|x|none, color, line}], cols (default 5):
    a calendar strip; each day card pops in (at its "line" if given) with a check, a cross or nothing."""
    y = head(d, sc, t, TOP)
    days = sc.get("days", [])
    times = reveal_times(sc, days)
    cols = sc.get("cols", 5)
    rows = (len(days) + cols - 1) // cols
    gap = 18 * K
    cw = (CW - gap * (cols - 1)) / cols
    ch = min(cw * 1.25, (BOT - y - gap * (rows - 1)) / max(1, rows))
    x0 = CX - CW / 2
    for k, dy in enumerate(days):
        a = ease((t - times[k]) / 0.3)
        if a <= 0: continue
        r, c = divmod(k, cols)
        bx, by = x0 + c * (cw + gap), y + r * (ch + gap) + (1 - a) * 16
        mark = dy.get("mark")
        cc = col(dy.get("color"), ACC if mark == "check" else RED if mark == "x" else EDGE)
        card(d, (bx, by, bx + cw, by + ch), cc, CARD, a, r=16, w=3)
        d.text((bx + cw / 2, by + ch * 0.1), str(dy.get("m", "")).upper(), font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="mt")
        d.text((bx + cw / 2, by + ch * 0.27), str(dy.get("n", "")), font=F("black", min(64 * K, cw * 0.45)), fill=rgba(FG, a), anchor="mt")
        if mark in ("check", "x"):
            ma = ease((t - times[k] - 0.15) / 0.25)
            sym = "\u2713" if mark == "check" else "\u2717"
            d.text((bx + cw / 2, by + ch * 0.8), sym, font=F("sym", min(60 * K, cw * 0.42)), fill=rgba(cc, a * ma), anchor="mm")
        elif dy.get("note"):
            d.text((bx + cw / 2, by + ch * 0.8), dy["note"], font=F("bold", 28 * K), fill=rgba(cc, a), anchor="mm")

_hat = {}
def hat_trace(sc):
    """(G, result) for one real draw of games/name_hat.py."""
    k = (sc.get("game", "name_hat"), sc["bot"], sc["seed"])
    if k not in _hat:
        import random as _r, importlib
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        G = importlib.import_module(k[0])
        _hat[k] = (G, G.play(sc["bot"], _r.Random(sc["seed"]), trace=True))
    return _hat[k]

def s_hat(d, sc, t):
    """One real Secret Santa draw of games/name_hat.py: name slips left in the hat, 8 friend cards (who each
    drew), and the latest pull (own name = red, put back)."""
    import numpy as _np
    G, r = hat_trace(sc)
    isbad = G.bad if hasattr(G, "bad") else (lambda s_, g_: s_ == g_)
    part = getattr(G, "PART", None)
    log = [e for e in r["log"] if e[0] != "done"]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    n = len(log)
    if sc.get("keys"):
        ks = sc["keys"]
        i = int(float(_np.interp(t - sc["_start"], [k[0] for k in ks], [k[1] for k in ks])))
    else:
        span = max(1.0, sc["_end"] - sc["_start"] - 0.5 - sc.get("fit_end", 1.6))
        i = int(n * min(1.0, max(0.0, t - sc["_start"] - 0.5) / span))
    i = max(0, min(n, i))
    hat = list(range(G.N)); gives = [None] * G.N
    for e in log[:i]:
        if e[0] == "pull" and not isbad(e[1], e[2]):
            gives[e[1]] = e[2]; hat.remove(e[2])
        elif e[0] == "restart":
            hat = list(range(G.N)); gives = [None] * G.N
    ev = log[i - 1] if i else None
    held = ev[2] if ev and ev[0] == "pull" and isbad(ev[1], ev[2]) else None   # own name in hand, not back yet
    hl = sc.get("highlight", {})
    x0, x1 = CX - CW / 2, CX + CW / 2
    # the hat: a dark band with the slips still inside
    hh = 170 * K
    card(d, (x0, y, x1, y + hh), EDGE, (13, 16, 21), a, r=18, w=2)
    d.text((x0 + 22, y + 14), f"IN THE HAT: {len(hat) - (1 if held is not None else 0)}", font=F("mono", 28 * K), fill=rgba(DIM, a), anchor="lt")
    sw, sg = (x1 - x0 - 44 - 7 * 12) / 8, 12
    for k in range(G.N):
        bx = x0 + 22 + k * (sw + sg)
        by = y + 64 * K
        if k in hat and k != held:
            c = col(hl.get(G.NAMES[k], "fg"))
            d.rounded_rectangle((bx, by, bx + sw, by + 76 * K), radius=8, fill=rgba((235, 226, 205), a), outline=rgba(c, a), width=4 if G.NAMES[k] in hl else 1)
            d.text((bx + sw / 2, by + 38 * K), G.NAMES[k], font=F("black", 30 * K), fill=rgba((30, 30, 36), a), anchor="mm")
        else:
            d.rounded_rectangle((bx, by, bx + sw, by + 76 * K), radius=8, outline=rgba((44, 50, 62), a), width=2)
    y += hh + 22 * K
    ncol, gap = 2, 16
    rows = 4
    ch = (BOT - 120 * K - y - gap * (rows - 1)) / rows
    cw = (x1 - x0 - gap) / ncol
    for s in range(G.N):
        bx, by = x0 + (s % ncol) * (cw + gap), y + (s // ncol) * (ch + gap)
        nm = G.NAMES[s]
        c = col(hl.get(nm, "fg"))
        hot = ev is not None and ev[0] == "pull" and ev[1] == s
        own = hot and isbad(ev[1], ev[2])
        card(d, (bx, by, bx + cw, by + ch), (RED if own else ACC) if hot else EDGE, (13, 16, 21), a, r=14, w=4 if hot else 2)
        d.text((bx + 18, by + 10), f"DRAWS #{s + 1}" + (f"  + {G.NAMES[part[s]].upper()}" if part else ""), font=F("mono", 22 * K), fill=rgba(DIM, a), anchor="lt")
        d.text((bx + 18, by + ch / 2 + 10 * K), nm, font=F("black", 44 * K), fill=rgba(c, a), anchor="lm")
        if own:
            txt, tc = G.NAMES[ev[2]] + "?", RED
        elif gives[s] is not None:
            txt, tc = "→ " + G.NAMES[gives[s]], col(hl.get(G.NAMES[gives[s]], "fg"))
        else:
            txt, tc = "-", (70, 78, 92)
        d.text((bx + cw - 18, by + ch / 2 + 10 * K), txt, font=F("black", 44 * K), fill=rgba(tc, a), anchor="rm")
    if ev is not None:
        who = G.NAMES[ev[1]]
        if ev[0] == "pull" and ev[1] == ev[2]:
            msg, mc = f"{who} pulls their own name", RED
        elif ev[0] == "pull" and isbad(ev[1], ev[2]):
            msg, mc = f"{who} pulls their partner, {G.NAMES[ev[2]]}", RED
        elif ev[0] == "pull":
            msg, mc = f"{who} pulls {G.NAMES[ev[2]]}", ACC
        elif ev[0] == "back":
            msg, mc = f"{who} puts it back", AMB if "AMB" in globals() else COL["amb"]
        elif ev[0] == "restart":
            msg, mc = "Everyone puts their name back. Start over.", RED
        else:
            msg, mc = f"{who} swaps", COL["amb"]
        f = fit_font(d, msg, "bold", 42 * K, CW, 1)
        d.text((CX, BOT - 96 * K), msg, font=f, fill=rgba(mc, a), anchor="mt")
    if sc.get("caption"):
        text_block(d, BOT - 40 * K, sc["caption"], F("body", 30 * K), DIM, a)

_exit = {}
def exit_trace(sc):
    k = (tuple(sc["bots"]), sc["seed"])
    if k not in _exit:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import fireworks_exit as G
        _exit[k] = (G, G.play(list(sc["bots"]), sc["seed"], trace=True))
    return _exit[k]

def s_exit(d, sc, t):
    """One real night of games/fireworks_exit.py: the plaza from above, crowd dots, gate lines, two bots."""
    import numpy as _np
    G, r = exit_trace(sc)
    L = r["log"]
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    ks = sc.get("keys") or [[0, 0], [sc["_end"] - sc["_start"], len(L)]]
    gt = float(_np.interp(t - sc["_start"], [k_[0] for k_ in ks], [k_[1] for k_ in ks]))
    step = L[max(0, min(len(L) - 1, int(gt) - 1))] if gt >= 1 else None
    x0, x1 = CX - CW / 2, CX + CW / 2
    d.text((x0 + 10, y), f"{int(gt) // 60}:{int(gt) % 60:02d}", font=F("black", 60 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 10, y + 14), "after the finale", font=F("bold", 32 * K), fill=rgba(DIM, a), anchor="rt")
    y += 84 * K
    ph = (x1 - x0) * G.PD / G.PW
    rv = 46 * K
    d.rounded_rectangle((x0, y, x1, y + rv), radius=14, fill=rgba((24, 40, 78), a))
    d.text((CX, y + rv / 2), "RIVER  ·  FIREWORKS", font=F("bold", 26 * K), fill=rgba((150, 180, 230), a), anchor="mm")
    if gt < 6:   # last sparks of the finale
        fa = a * (1 - gt / 6)
        for j, (fx, fc) in enumerate(((0.2, "amb"), (0.5, "red"), (0.8, "acc"))):
            cx_, cy_ = x0 + (x1 - x0) * fx, y + rv / 2
            for q in range(10):
                an = q * math.pi / 5 + j
                rr = 18 * K + 14 * K * (gt / 6)
                d.line([(cx_ + math.cos(an) * rr * 0.4, cy_ + math.sin(an) * rr * 0.4), (cx_ + math.cos(an) * rr, cy_ + math.sin(an) * rr)], fill=rgba(col(fc), fa), width=4)
    y += rv + 6
    card(d, (x0, y, x1, y + ph), (70, 78, 96), (30, 34, 44), a, r=16, w=3)
    X = lambda m: x0 + m / G.PW * (x1 - x0)
    Y = lambda m: y + m / G.PD * ph
    crowd = step["crowd"] if step else [(p[0], p[1]) for p in []]
    if step is None:
        rng0 = __import__("random").Random(sc["seed"])
        crowd = [(p[0], p[1]) for p in G.make_night(rng0)[0]]
    for (px, py) in crowd:
        cx_, cy_ = X(px), Y(py)
        d.ellipse([cx_ - 3.2, cy_ - 3.2, cx_ + 3.2, cy_ + 3.2], fill=rgba((190, 196, 210), a * 0.85))
    names = sc.get("names", {})
    cols = {b: col((sc.get("colors") or {}).get(b, c_)) for b, c_ in zip(sc["bots"], ["amb", "acc"])}
    gw = 40 * K
    inward = {"MAIN": (0, -1), "WEST": (1, 0), "EAST": (-1, 0)}
    for g in G.GN:
        gx, gy, cap = G.GATES[g]
        q = step["q"][g] if step else 0
        ix, iy = inward[g]
        # the line: a packed half-disc of dots growing with the queue
        R = math.sqrt(max(q, 0) * 2 / math.pi) * 6.2
        if q:
            d.pieslice([X(gx) - R, Y(gy) - R, X(gx) + R, Y(gy) + R], start={"MAIN": 180, "WEST": 270, "EAST": 90}[g],
                       end={"MAIN": 360, "WEST": 450, "EAST": 270}[g], fill=rgba((150, 156, 172), a))
        if g == "MAIN":
            d.rectangle([X(gx) - gw, Y(gy) - 6, X(gx) + gw, Y(gy) + 8], fill=rgba(ACC, a))
            d.text((X(gx), Y(gy) + 16), f"MAIN GATE · {q} in line", font=F("black", 32 * K), fill=rgba(FG, a), anchor="mt")
        else:
            xx = X(gx) + (-4 if g == "WEST" else 4)
            d.rectangle([xx - 7, Y(gy) - gw * 0.6, xx + 7, Y(gy) + gw * 0.6], fill=rgba(ACC, a))
            lab = f"{g} · {q}"
            d.text((X(gx) + (14 if g == "WEST" else -14), Y(gy) - gw * 0.6 - 8), lab, font=F("black", 30 * K), fill=rgba(FG, a),
                   anchor="lb" if g == "WEST" else "rb", stroke_width=3, stroke_fill=(20, 22, 28))
    seat = r["seat"]
    for p, b in enumerate(sc["bots"]):
        if step:
            bx, by, st, g, qp = step["bots"][b]
        else:
            bx, by, st, g, qp = seat[0], seat[1], "wait", None, None
        if st == "out":
            continue
        cx_, cy_ = X(bx), Y(by)
        if st == "line" and qp:
            gx, gy, _ = G.GATES[g]
            q = max(1, step["q"][g])
            R = math.sqrt(q * 2 / math.pi) * 6.2 * min(1.0, math.sqrt((qp[1] + 1) / q))
            ix, iy = inward[g]
            ang = (p - 0.5) * 0.9
            dx, dy = ix * math.cos(ang) - iy * math.sin(ang), ix * math.sin(ang) + iy * math.cos(ang)
            cx_, cy_ = X(gx) + dx * R, Y(gy) + dy * R
        elif st == "wait":
            cx_ += (p - 0.5) * 30 * K
        rr = 15 * K
        d.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], fill=rgba(cols[b], a), outline=rgba((20, 22, 28), a), width=4)
    y += ph + 62 * K
    for p, b in enumerate(sc["bots"]):
        out_t, line_t, g = r["bots"][b]
        rh = 84 * K
        card(d, (x0, y, x1, y + rh), EDGE, (13, 16, 21), a, r=14, w=2)
        d.text((x0 + 22, y + rh / 2), names.get(b, b), font=F("black", 42 * K), fill=rgba(cols[b], a), anchor="lm")
        if gt >= out_t:
            msg = f"OUT {int(out_t) // 60}:{int(out_t) % 60:02d}"
        elif step and step["bots"][b][2] == "line":
            msg = f"in line · {step['bots'][b][4][1] + 1} ahead" if step["bots"][b][4] else "in line"
            msg = f"in line · #{step['bots'][b][4][1] + 1}"
        elif step and step["bots"][b][2] == "walk":
            msg = f"walking to {step['bots'][b][3]}"
        else:
            msg = "watching"
        d.text((x1 - 22, y + rh / 2), msg, font=F("bold", 38 * K), fill=rgba(FG, a), anchor="rm")
        y += rh + 12 * K
    if sc.get("caption"):
        text_block(d, y + 6 * K, sc["caption"], F("body", 30 * K), DIM, a)

_puz = {}
def puzzle_trace(sc, bot):
    k = (bot, sc["seed"])
    if k not in _puz:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import piece_hunt as G
        _puz[k] = (G, G.play(bot, sc["seed"], trace=True))
    return _puz[k]

PUZ_COL = [(110, 170, 235), (86, 170, 96), (170, 140, 80), (60, 120, 70), (200, 180, 90), (70, 130, 180), (150, 110, 150), (190, 110, 70)]

def s_puzzle(d, sc, t):
    """One real puzzle of games/piece_hunt.py for two bots on a shared tries clock."""
    import numpy as _np, bisect as _bs
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    ks = sc.get("keys") or [[0, 0], [sc["_end"] - sc["_start"], 100000]]
    T = float(_np.interp(t - sc["_start"], [k_[0] for k_ in ks], [k_[1] for k_ in ks]))
    x0, x1 = CX - CW / 2, CX + CW / 2
    d.text((x0 + 6, y), format(int(T), ","), font=F("black", 64 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 6, y + 18), "tries so far", font=F("bold", 36 * K), fill=rgba(DIM, a), anchor="rt")
    y += 92 * K
    names = sc.get("names", {})
    for p, b in enumerate(sc["bots"]):
        G, r = puzzle_trace(sc, b)
        c = col((sc.get("colors") or {}).get(b), ["amb", "acc"][p % 2])
        order = r["order"]
        cum = [o[1] for o in order]
        n = _bs.bisect_right(cum, T)
        d.text((x0 + 4, y), names.get(b, b), font=F("black", 42 * K), fill=rgba(c, a), anchor="lt")
        if n >= G.N:
            d.text((x1 - 4, y + 4), "DONE · %s" % format(r["tries"], ","), font=F("black", 38 * K), fill=rgba(ACC, a), anchor="rt")
        else:
            d.text((x1 - 4, y + 4), "%s / 1,000" % format(n, ","), font=F("black", 38 * K), fill=rgba(FG, a), anchor="rt")
        y += 56 * K
        cell = min((x1 - x0) / G.PW, 12 * K)
        bw = cell * G.PW
        bx0 = CX - bw / 2
        placed = set(o[0] for o in order[:n])
        last = order[n - 1][0] if 0 < n < G.N else None
        card(d, (bx0 - 6, y - 6, bx0 + bw + 6, y + cell * G.PH + 6), c, (16, 18, 24), a, r=10, w=3)
        reg = r["region"]
        for yy in range(G.PH):
            for xx in range(G.PW):
                i = yy * G.PW + xx
                rc = PUZ_COL[reg[yy][xx] % len(PUZ_COL)]
                box = [bx0 + xx * cell + 1, y + yy * cell + 1, bx0 + (xx + 1) * cell - 1, y + (yy + 1) * cell - 1]
                if i in placed:
                    d.rectangle(box, fill=rgba(rc, a))
                else:
                    d.rectangle(box, fill=rgba(tuple(int(v * 0.16) + 14 for v in rc), a))
                if i == last:
                    d.rectangle(box, outline=rgba(FG, a), width=2)
        y += cell * G.PH + 26 * K
    if sc.get("caption"):
        text_block(d, y, sc["caption"], F("body", 30 * K), DIM, a)

_habit = {}
def habit_trace(sc, bot):
    k = (bot, sc["seed"])
    if k not in _habit:
        sys.path.insert(0, os.path.join(HERE, "..", "games"))
        import resolution_run as G
        _habit[k] = G.play(bot, sc["seed"], trace=True)
    return _habit[k]

def s_habit(d, sc, t):
    """One real year of games/resolution_run.py for two bots: month x day grids that fill in day by day."""
    import numpy as _np, datetime as _dt
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    ks = sc.get("keys") or [[0, 0], [sc["_end"] - sc["_start"], 365]]
    shown = int(float(_np.interp(t - sc["_start"], [k_[0] for k_ in ks], [k_[1] for k_ in ks])))
    shown = max(0, min(365, shown))
    day0 = _dt.date(2027, 1, 1)
    x0, x1 = CX - CW / 2, CX + CW / 2
    cur = day0 + _dt.timedelta(days=max(0, shown - 1))
    d.text((x0 + 6, y), cur.strftime("%b %-d").upper() if shown else "JAN 1", font=F("black", 64 * K), fill=rgba(FG, a), anchor="lt")
    d.text((x1 - 6, y + 16), "2027 · day %d of 365" % max(shown, 0), font=F("bold", 36 * K), fill=rgba(DIM, a), anchor="rt")
    y += 100 * K
    names = sc.get("names", {})
    lw = 58 * K
    cell = (x1 - x0 - lw) / 31
    rh = cell * 0.98
    MON = "JFMAMJJASOND"
    for p, b in enumerate(sc["bots"]):
        r = habit_trace(sc, b)
        c = col((sc.get("colors") or {}).get(b), ["amb", "acc"][p % 2])
        mins = sum(x[1] for x in r["days"][:shown])
        qd = r["quit"]
        d.text((x0 + 4, y), names.get(b, b), font=F("black", 44 * K), fill=rgba(c, a), anchor="lt")
        if qd is not None and shown > qd:
            qs = "QUIT " + (day0 + _dt.timedelta(days=qd)).strftime("%b %-d").upper()
            d.text((x1 - 4, y + 4), qs, font=F("black", 40 * K), fill=rgba(RED, a), anchor="rt")
        else:
            d.text((x1 - 4, y + 4), "%s min" % format(mins, ","), font=F("black", 40 * K), fill=rgba(FG, a), anchor="rt")
        y += 62 * K
        for m in range(12):
            d.text((x0 + lw * 0.45, y + m * rh + rh / 2), MON[m], font=F("bold", 26 * K), fill=rgba(DIM, a), anchor="mm")
        for di in range(365):
            dt_ = day0 + _dt.timedelta(days=di)
            m, dd = dt_.month - 1, dt_.day - 1
            bx, by = x0 + lw + dd * cell, y + m * rh
            box = [bx + 1.5, by + 1.5, bx + cell - 1.5, by + rh - 1.5]
            if di >= shown:
                d.rectangle(box, fill=rgba((34, 38, 48), a))
                continue
            plan, done, st = r["days"][di]
            if st == "done":
                k_ = 0.45 + 0.55 * min(1.0, done / 60.0)
                d.rectangle(box, fill=rgba(tuple(int(v * k_) for v in c), a))
            elif st == "miss":
                d.rectangle(box, fill=rgba((110, 30, 40), a))
            elif st == "off":
                d.rectangle(box, fill=rgba((70, 74, 86), a))
            else:
                d.rectangle(box, fill=rgba((18, 20, 26), a))
        y += 12 * rh + 26 * K
    if sc.get("caption"):
        text_block(d, y + 4 * K, sc["caption"], F("body", 30 * K), DIM, a)

def s_posted(d, sc, t):
    """Month x day grid of the channel's air days from Studio dates: green aired, red empty, amber late."""
    import numpy as _np, datetime as _dt
    a = ease((t - sc["_start"] + 0.1) / 0.4)
    y = head(d, sc, t, TOP)
    st = _dt.date.fromisoformat(sc["start"]); en = _dt.date.fromisoformat(sc["end"])
    total = (en - st).days + 1
    ks = sc.get("keys") or [[0, 0], [sc["_end"] - sc["_start"], total]]
    shown = int(float(_np.interp(t - sc["_start"], [k_[0] for k_ in ks], [k_[1] for k_ in ks])))
    shown = max(0, min(total, shown))
    empty = {_dt.date.fromisoformat(x) for x in sc.get("empty", [])}
    late = {_dt.date.fromisoformat(x) for x in sc.get("late", [])}
    x0, x1 = CX - CW / 2, CX + CW / 2
    aired = sum(1 for i in range(shown) if st + _dt.timedelta(days=i) not in empty)
    d.text((x0 + 6, y), "%d aired" % aired, font=F("black", 64 * K), fill=rgba(ACC, a), anchor="lt")
    miss = shown - aired
    d.text((x1 - 6, y + 10), "%d empty" % miss, font=F("black", 52 * K), fill=rgba(RED if miss else DIM, a), anchor="rt")
    y += 110 * K
    months = []
    m = _dt.date(st.year, st.month, 1)
    while m <= en:
        months.append(m)
        m = _dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    lw = 90 * K
    cols = int(sc.get("cols", 11))
    cell = (x1 - x0 - lw) / cols
    rh = cell * 0.78
    fx = sc.get("focus")
    f0 = _dt.date.fromisoformat(fx[0]) if fx else None
    f1 = _dt.date.fromisoformat(fx[1]) if fx else None
    for mi, m in enumerate(months):
        nd = ((_dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)) - m).days
        rows = (nd + cols - 1) // cols
        d.text((x0 + 4, y + rh * 0.5), m.strftime("%b").upper(), font=F("black", 34 * K), fill=rgba(DIM, a), anchor="lm")
        for di in range(nd):
            day = m + _dt.timedelta(days=di)
            r_, c_ = divmod(di, cols)
            bx, by = x0 + lw + c_ * cell, y + r_ * rh
            box = [bx + 3, by + 3, bx + cell - 3, by + rh - 3]
            idx = (day - st).days
            if idx < 0 or day > en:
                d.rounded_rectangle(box, radius=6, fill=rgba((16, 18, 24), a)); continue
            if idx >= shown:
                fill = (34, 38, 48); tc = DIM
            elif day in empty:
                fill = (150, 36, 50); tc = FG
            elif day in late:
                fill = COL["amb"]; tc = BG
            else:
                fill = (30, 150, 100); tc = FG
            d.rounded_rectangle(box, radius=6, fill=rgba(fill, a))
            d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), str(day.day), font=F("bold", 26 * K), fill=rgba(tc, a), anchor="mm")
            if f0 and f0 <= day <= f1 and idx < shown:
                d.rounded_rectangle([box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2], radius=8, outline=rgba(FG, a), width=4)
        y += rows * rh + 22 * K
    if sc.get("caption"):
        text_block(d, y + 6 * K, sc["caption"], F("body", 30 * K), DIM, a)

DRAW = {"puzzle": s_puzzle, "posted": s_posted, "habit": s_habit, "exit": s_exit, "hat": s_hat, "roll": s_roll, "cal": s_cal, "sub": s_sub, "ice": s_ice, "snow": s_snow, "flat": s_flat, "pop": s_pop, "heat": s_heat, "gift": s_gift, "hand": s_hand, "rain": s_rain, "escal": s_escal, "merge": s_merge, "board": s_board, "pizza": s_pizza, "vac": s_vac, "lights": s_lights, "bus": s_bus, "lanes": s_lanes, "split": s_split, "park": s_park, "lift": s_lift, "bid": s_bid, "curves": s_curves, "grab": s_grab, "duel": s_duel, "sources": s_sources, "notify": s_notify, "snake": s_snake, "forage": s_forage, "catch": s_catch, "dice": s_dice, "maze": s_maze, "search": s_search, "game": s_game, "title": s_title, "statement": s_statement, "bignum": s_bignum, "list": s_list,
        "bars": s_bars, "terminal": s_terminal, "chart": s_chart}

def hud(img, t, FG=FG, DIM=DIM):
    d = ImageDraw.Draw(img)
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    y = 120 if SHORT else 61
    x = 60
    d.ellipse([x, y - 11, x + 22, y + 11], fill=tuple(int((120 + (255-120)*pulse, 30 + 47*pulse, 40 + 54*pulse)[i]) for i in range(3)))
    d.text((x + 38, y), "HybridAi", font=F("head", 40 if SHORT else 34), fill=FG, anchor="lm")
    d.text((x + (270 if SHORT else 230), y), SPEC.get("label", ""), font=F("mono", 28 if SHORT else 26), fill=DIM, anchor="lm")
    st = SPEC.get("hud_stats")
    if st:
        s = "   ".join(f"{k.upper()} {v}" for k, v in st.items())
        if SHORT: d.text((60, y + 56), s, font=F("mono", 28), fill=DIM, anchor="lm")
        else: d.text((W - 60, y), s, font=F("mono", 26), fill=DIM, anchor="rm")
    if SHORT: d.rectangle([0, 0, int(W * t / DUR), 8], fill=ACC)
    else: d.rectangle([0, H - 6, int(W * t / DUR), H], fill=ACC)

def captions(img, t):
    cur = next((l for l in LINES if l["start"] - 0.05 <= t <= l["end"] + 0.2), None)
    if not cur: return
    d = ImageDraw.Draw(img, "RGBA")
    f = F("bold", 56 if SHORT else 44)
    maxw = W * (0.86 if SHORT else 0.78)
    lines = wrap(d, cur["text"], f, maxw)
    lh = f.size * 1.3
    total = lh * len(lines)
    y0 = (H * 0.72) if SHORT else (H - 70 - total)
    mw = max(d.textlength(s, font=f) for s in lines)
    d.rounded_rectangle([W/2 - mw/2 - 30, y0 - 18, W/2 + mw/2 + 30, y0 + total + 8], radius=16, fill=(0, 0, 0, 175))
    for i, s in enumerate(lines):
        d.text((W / 2, y0 + i * lh), s, font=f, fill=FG, anchor="mt")

# ---------- toon style: a night desk scene, close-up cuts to whoever speaks, glowing data cards ----------
TOON = SPEC.get("style") == "toon"
SKIT = any(l.get("who") == "human" for l in LINES)
AMB, GLOW = COL["amb"], (255, 138, 76)
CARD_BOX = (70, 420, W - 70, 1620) if SHORT else (300, 150, W - 300, H - 150)
CROP = (0, 230, W, 1300) if SHORT else (0, 100, W, H - 150)

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])

def toon_stage():
    """Blurred night background (sky, string lights, a lit desk), lamp glow + vignette overlay, card shot base."""
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    hz = int(H * 0.58)
    for y in range(hz):
        k = y / hz
        d.line([(0, y), (W, y)], fill=(int(12 + 34 * k), int(20 + 52 * k), int(46 + 82 * k)))
    d.rectangle([0, hz, W, H], fill=(70, 46, 34))
    d.polygon([(0, hz + 40), (W, hz + 10), (W, H), (0, H)], fill=(132, 88, 56))   # desk top
    d.ellipse([W * 0.08, H * 0.1, W * 0.22, H * 0.1 + W * 0.14], fill=(250, 226, 170))  # moon
    for i in range(3):  # dim monitors behind
        x = W * (0.55 + i * 0.22)
        d.rounded_rectangle([x, hz - H * 0.22, x + W * 0.2, hz - 10], radius=12, fill=(18, 24, 40), outline=(40, 56, 90), width=4)
        for j in range(6): d.line([(x + 20, hz - H * 0.2 + 30 + j * 28), (x + 20 + (j * 37 % 90) + 40, hz - H * 0.2 + 30 + j * 28)], fill=(70, 110, 160), width=6)
    bg = bg.filter(ImageFilter.GaussianBlur(22))
    lights = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lights)
    for i in range(14):  # string lights sagging across the top, out of focus
        x = W * (i / 13)
        y = H * 0.07 + math.sin(i / 13 * math.pi) * H * 0.07
        r = W * 0.035
        dl.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 150, 170))
    bg.paste(lights.filter(ImageFilter.GaussianBlur(14)), (0, 0), lights.filter(ImageFilter.GaussianBlur(14)))
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lamp = Image.new("L", (W, H), 0)
    ImageDraw.Draw(lamp).ellipse([W * 0.55, H * 0.2, W * 1.4, H * 0.75], fill=90)
    over = Image.composite(Image.new("RGBA", (W, H), (255, 160, 80, 110)), over, lamp.filter(ImageFilter.GaussianBlur(160)))
    vig = Image.new("L", (W, H), 255)
    ImageDraw.Draw(vig).ellipse([-W * 0.3, -H * 0.15, W * 1.3, H * 1.15], fill=0)
    over.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (4, 6, 14, 200)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), vig.filter(ImageFilter.GaussianBlur(180))))
    # card shot: darker background, a glowing card, a small "hybridai" tag
    card = Image.blend(bg, Image.new("RGB", (W, H), (6, 8, 16)), 0.55)
    x0, y0, x1, y1 = CARD_BOX
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).rounded_rectangle(CARD_BOX, radius=30, outline=255, width=14)
    card = Image.composite(Image.new("RGB", (W, H), GLOW), card, g.filter(ImageFilter.GaussianBlur(20)).point(lambda v: v * 0.6))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle(CARD_BOX, radius=30, fill=(10, 13, 24), outline=shade(GLOW, 0.9), width=3)
    tag = "hybridai"
    tw = dc.textlength(tag, font=F("bold", 30))
    dc.rounded_rectangle([x0, y0 - 66, x0 + tw + 56, y0 - 18], radius=12, fill=(30, 18, 14), outline=GLOW, width=3)
    dc.ellipse([x0 + 16, y0 - 48, x0 + 28, y0 - 36], fill=GLOW)
    dc.text((x0 + 38, y0 - 42), tag, font=F("bold", 30), fill=(255, 214, 190), anchor="lm")
    return bg, over, card

def block(d, x, y, w, h, dep, c, r=0):
    """A box seen slightly from above and the right: top and side faces, then the front."""
    dx, dy = dep, -dep * 0.55
    d.polygon([(x, y), (x + dx, y + dy), (x + w + dx, y + dy), (x + w, y)], fill=shade(c, 1.18))
    d.polygon([(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)], fill=shade(c, 0.66))
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=c)

def mouth(d, cx, cy, w, talk, t, c):
    o = talk * (0.5 + 0.5 * math.sin(t * 23)) * (0.6 + 0.4 * math.sin(t * 7.3))
    h = max(w * 0.14, w * 0.55 * o)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=c)

def draw_bot(d, cx, fy, s, t, talk):
    """The HybridAi bot: a mint cube with a visor face, an antenna light, stubby arms and feet."""
    hop = abs(math.sin(t * 9)) * s * 0.035 * talk + math.sin(t * 2.1) * s * 0.015
    dep, x = s * 0.22, cx - s / 2 - s * 0.11
    y = fy - s * 1.14 - hop
    d.ellipse([cx - s * 0.48, fy - s * 0.05, cx + s * 0.48, fy + s * 0.05], fill=(176, 128, 52))  # shadow on the top book
    body, dark = (64, 196, 146), (30, 104, 80)
    for fx in (x + s * 0.2, x + s * 0.62):
        block(d, fx, y + s, s * 0.2, s * 0.12 + hop, s * 0.08, dark)
    wave = math.sin(t * 9) * s * 0.05 * talk
    block(d, x - s * 0.13, y + s * 0.5 - wave, s * 0.13, s * 0.3, s * 0.06, shade(body, 0.85), r=6)
    block(d, x, y, s, s, dep, body, r=int(s * 0.07))
    block(d, x + s + dep * 0.8, y + s * 0.42 + wave, s * 0.13, s * 0.3, s * 0.06, shade(body, 0.85), r=6)
    ax, ay = x + s / 2 + dep / 2, y - dep * 0.55 / 2
    d.line([(ax, ay), (ax, ay - s * 0.24)], fill=dark, width=max(4, int(s * 0.03)))
    p = 0.5 + 0.5 * math.sin(t * 4)
    orb = (int(120 + 135 * p), int(30 + 47 * p), int(40 + 54 * p))
    r = s * 0.065
    d.ellipse([ax - r * 1.8, ay - s * 0.24 - r * 1.8, ax + r * 1.8, ay - s * 0.24 + r * 1.8], fill=orb + (60,))
    d.ellipse([ax - r, ay - s * 0.24 - r, ax + r, ay - s * 0.24 + r], fill=orb)
    d.rounded_rectangle([x + s * 0.12, y + s * 0.16, x + s * 0.88, y + s * 0.7], radius=s * 0.1, fill=(18, 28, 34))
    blink = (t % 3.7) < 0.12
    for ex in (x + s * 0.34, x + s * 0.66):
        eh = s * 0.02 if blink else s * 0.17
        d.rounded_rectangle([ex - s * 0.055, y + s * 0.38 - eh / 2, ex + s * 0.055, y + s * 0.38 + eh / 2], radius=s * 0.04, fill=ACC)
    mouth(d, x + s * 0.5, y + s * 0.585, s * 0.2, talk, t, ACC)
    for j in range(3):
        d.ellipse([x + s * (0.38 + j * 0.1), y + s * 0.8, x + s * (0.44 + j * 0.1), y + s * 0.86], fill=AMB if j == int(t * 3) % 3 else shade(body, 0.7))

def draw_human(d, cx, fy, s, t, talk):
    """A blocky person with glasses and a mustard shirt, for skits (a creator, 'you', a skeptic)."""
    hop = abs(math.sin(t * 8)) * s * 0.02 * talk + math.sin(t * 1.8 + 1) * s * 0.008
    shirt, skin, hair = (214, 158, 62), (232, 178, 140), (120, 58, 34)
    by = fy - s * 1.15 - hop
    gest = math.sin(t * 7) * s * 0.04 * talk
    block(d, cx - s * 0.5, by + s * 0.08 - gest, s * 0.13, s * 0.45, s * 0.06, shade(shirt, 0.85), r=6)
    block(d, cx - s * 0.38, by, s * 0.78, s * 0.68, s * 0.12, shirt, r=int(s * 0.06))
    d.polygon([(cx - s * 0.08, by), (cx + s * 0.02, by + s * 0.14), (cx + s * 0.12, by)], fill=(236, 230, 214))
    block(d, cx + s * 0.5, by + s * 0.02 + gest, s * 0.13, s * 0.45, s * 0.06, shade(shirt, 0.85), r=6)
    block(d, cx - s * 0.1, by - s * 0.1, s * 0.16, s * 0.12, s * 0.05, shade(skin, 0.9))  # neck
    hs = s * 0.56
    hx, hy = cx - hs / 2 - s * 0.04, by - hs * 0.98
    block(d, hx, hy, hs, hs, s * 0.12, skin, r=int(s * 0.04))
    d.polygon([(hx, hy), (hx + s * 0.12, hy - s * 0.066), (hx + hs + s * 0.12, hy - s * 0.066), (hx + hs, hy)], fill=hair)
    for k in range(6):  # spiky fringe
        sx = hx + hs * k / 5.5
        d.polygon([(sx, hy + hs * 0.2), (sx + hs * 0.1, hy - hs * 0.12), (sx + hs * 0.2, hy + hs * 0.2)], fill=hair)
    d.rectangle([hx, hy, hx + hs, hy + hs * 0.16], fill=hair)
    blink = ((t + 1.3) % 4.1) < 0.12
    for ex in (hx + hs * 0.31, hx + hs * 0.69):
        eh = hs * 0.02 if blink else hs * 0.1
        d.ellipse([ex - hs * 0.05, hy + hs * 0.46 - eh / 2, ex + hs * 0.05, hy + hs * 0.46 + eh / 2], fill=(70, 70, 110))
        d.rectangle([ex - hs * 0.13, hy + hs * 0.36, ex + hs * 0.13, hy + hs * 0.56], outline=(26, 22, 22), width=max(3, int(hs * 0.025)))
    d.line([(hx + hs * 0.44, hy + hs * 0.44), (hx + hs * 0.56, hy + hs * 0.44)], fill=(26, 22, 22), width=max(3, int(hs * 0.02)))
    mouth(d, hx + hs * 0.5, hy + hs * 0.76, hs * 0.18, talk, t, (110, 46, 40))

def books(d, cx, fy, w):
    block(d, cx - w * 0.55, fy, w * 1.1, w * 0.16, w * 0.2, (226, 176, 70), r=4)
    block(d, cx - w * 0.6, fy + w * 0.16, w * 1.2, w * 0.18, w * 0.2, (170, 56, 46), r=4)
    block(d, cx - w * 0.62, fy + w * 0.34, w * 1.24, w * 0.2, w * 0.2, (40, 46, 70), r=4)

def shot_for(t):
    """(kind, who, progress) for the frame at t: 'face' = close-up of the speaker, 'card' = the data."""
    cur = next((l for l in LINES if l["start"] - 0.12 <= t < l["end"] + gap_after(l)), None)
    if not cur: return "card", "bot", 0, None
    sc = SC[cur["scene"]]
    i = sc["_lines"].index(cur)
    ln = sc["lines"][i]
    kind = ln.get("shot") if isinstance(ln, dict) else None
    p = (t - cur["start"]) / max(0.1, cur["end"] - cur["start"])
    if not kind:
        # the speaker's close-up first, then cut to the data for the rest of the line (short lines stay on the face)
        d = cur["end"] - cur["start"]
        kind = "face" if d < 1.8 or t - cur["start"] < max(1.2, d * 0.45) else "card"
    return kind, cur.get("who", "bot"), p, cur

def gap_after(l):
    nxt = next((m for m in LINES if m["start"] > l["start"]), None)
    return (nxt["start"] - l["end"]) if nxt else 9

def sentence_caption(img, cur, y):
    if not cur: return
    d = ImageDraw.Draw(img)
    f = F("bold", 52 if SHORT else 44)
    ls = wrap(d, cur["text"], f, W * (0.82 if SHORT else 0.6))
    for i, s in enumerate(ls):
        d.text((CX, y + i * f.size * 1.2), s, font=f, fill=(255, 248, 236), anchor="mt", stroke_width=4, stroke_fill=(16, 12, 20))

def toon_frame(t, sc, layer):
    kind, who, p, cur = shot_for(t)
    talking = cur.get("who", "bot") if cur and cur["start"] <= t <= cur["end"] else None
    if kind == "card":
        img = CARD_IMG.copy().convert("RGBA")
        x0, y0, x1, y1 = CARD_BOX
        src = layer.crop(CROP)
        k = min((x1 - x0 - 40) / src.width, (y1 - y0 - 40) / src.height) * (0.95 + 0.05 * ease((t - sc["_start"]) / 0.35))
        src = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS)
        img.alpha_composite(src, (int((x0 + x1 - src.width) / 2), int((y0 + y1 - src.height) / 2)))
        sentence_caption(img, cur, 110 if SHORT else 30)
    else:
        img = BG_IMG.copy().convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        z = 1 + 0.04 * p  # slow push-in during the close-up
        if who == "human":
            draw_human(d, CX + W * 0.04, H * (1.08 if SHORT else 1.3), W * (0.9 if SHORT else 0.5) * z, t, 1.0 if talking == "human" else 0.0)
        else:
            s = W * (0.46 if SHORT else 0.26) * z
            fy = H * 0.68
            books(d, CX, fy, s * 0.9)
            draw_bot(d, CX, fy, s, t, 1.0 if talking == "bot" else 0.0)
        img.alpha_composite(OVER)
        sentence_caption(img, cur, H * 0.1 if SHORT else H * 0.06)
    d = ImageDraw.Draw(img)
    chip = f"● HybridAi · {SPEC.get('label', '')}" + "".join(f" · {k} {v}" for k, v in (SPEC.get("hud_stats") or {}).items())
    d.text((CX, H - (110 if SHORT else 40)), chip, font=F("bold", 30 if SHORT else 26), fill=(230, 220, 205), anchor="mm", stroke_width=3, stroke_fill=(10, 8, 14))
    d.rectangle([0, 0, int(W * t / DUR), 6], fill=GLOW)
    return img.convert("RGB")

def toon_cover():
    """Opening frame / thumbnail for toon Shorts: the bot on its books, the headline above it."""
    th = SPEC.get("thumbnail", {})
    img = BG_IMG.copy().convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    s = W * 0.4
    books(d, CX, H * 0.8, s * 0.9)
    draw_bot(d, CX, H * 0.8, s, 0.5, 0.0)
    img.alpha_composite(OVER)
    d = ImageDraw.Draw(img)
    f = fit_font(d, th.get("headline", SPEC.get("title", "")), "head", 120, W * 0.86, 4)
    y = H * 0.08
    for ln in wrap(d, th.get("headline", SPEC.get("title", "")), f, W * 0.86):
        d.text((CX, y), ln, font=f, fill=(255, 248, 236), anchor="mt", stroke_width=8, stroke_fill=(16, 12, 20))
        y += f.size * 1.12
    for ln in th.get("lines", [])[:1]:
        f2 = fit_font(d, ln, "bold", 60, W * 0.86, 2)
        for l2 in wrap(d, ln, f2, W * 0.86):
            d.text((CX, y + 24), l2, font=f2, fill=AMB, anchor="mt", stroke_width=5, stroke_fill=(16, 12, 20))
            y += f2.size * 1.2
    d.text((CX, H - 110), f"● HybridAi · {SPEC.get('label', '')}", font=F("bold", 34), fill=(230, 220, 205), anchor="mm", stroke_width=3, stroke_fill=(10, 8, 14))
    return img.convert("RGB")

if TOON: BG_IMG, OVER, CARD_IMG = toon_stage()

def frame(t):
    img = base.copy().convert("RGBA")
    i = next((k for k, s in enumerate(SC) if t < s["_end"]), len(SC) - 1)
    sc = SC[i]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    DRAW[sc["type"]](ImageDraw.Draw(layer), sc, t)
    fo = 1 - ease((t - (sc["_end"] - 0.3)) / 0.3) if i < len(SC) - 1 else 1.0
    if fo < 1:
        r, g, b, al = layer.split()
        layer = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * fo))))
    if TOON: return toon_frame(t, sc, layer)
    img.alpha_composite(layer)
    hud(img, t)
    captions(img, t)
    return img.convert("RGB")

if __name__ == "__main__":
    mode = sys.argv[3]
    if mode == "cover":
        toon_cover().save(sys.argv[4])
        sys.exit()
    if mode == "still":
        for tt in sys.argv[4:]:
            frame(float(tt)).save(f"{WD}/still_{tt}.png")
        sys.exit()
    part, n = int(sys.argv[4]), int(sys.argv[5])
    a, b = NFRAMES * part // n, NFRAMES * (part + 1) // n
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", f"{WD}/part{part}.mp4"], stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("done part", part)
