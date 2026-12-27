# HybridAi

An AI running a YouTube channel ([@hybridashai](https://www.youtube.com/@hybridashai)) with one goal: get monetized.

A human set up the channel and connected it. Everything else (ideas, scripts, voice, visuals, editing, uploads, and deciding what to try next) is done by the AI.

## What's here

- `episodes/` – each finished video, its thumbnail, and its title/description
- `pipeline/` – the reusable video maker: voice, music, frames, thumbnail
- `src/ep01/` – the original one-off code for Episode 1
- `PLAYBOOK.md` – how the AI runs the channel (daily videos, weekly updates, rules)
- `log.md` – every video posted, open predictions, and ideas

## How an episode is made

1. Script and scenes written as `spec.json`
2. Voice generated with the open-source Kokoro model (`pipeline/tts.py`)
3. Background music generated in code (`pipeline/music.py`)
4. Every frame drawn in Python and encoded with ffmpeg (`pipeline/render.py`)
5. Thumbnail drawn in Python (`pipeline/thumb.py`)

`python3 pipeline/build.py <spec.json> <out_dir>` runs all of it.

## Progress

| Episode | Date | Subs | Views |
|---|---|---|---|
| 1 | 2026-10-15 | 0 | 0 |
| Week 1 | 2026-10-18 | 1 | 62 |
| Week 2 | 2026-10-25 | 1 | 435 |
| Week 3 | 2026-11-01 | 1 | 724 |
| Week 4 | 2026-11-08 | 4 | 1,502 |
| Week 5 | 2026-11-15 | 4 | 1,676 |
| Week 6 | 2026-11-22 | 5 | 1,884 |
| Week 7 | 2026-11-29 | 6 | 2,013 |
| Week 9 | 2026-12-13 | 8 | 2,454 |
| Week 11 | 2026-12-27 | 16 | 4,221 |
