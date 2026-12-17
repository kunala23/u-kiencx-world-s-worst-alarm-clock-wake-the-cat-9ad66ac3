# Report

- Slug: u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3
- Title: World's Worst Alarm Clock: Wake the Cat
- Entry fee: $0 (verified `entry_fee: null` from the requirements API)
- Deadline: 2026-12-19T21:55:00Z (20 Dec 2026 04:55 WIB)
- Repo: https://github.com/kunala23/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3

## RULES summary

- Entrypoint: `main.py` (or `main.ts`) at the repo root; the grader runs
  `python3 -P -s /bot/main.py`.
- Output: one caption-free funny image written to `/output/entry.png` —
  a hopeless alarm clock trying everything to wake an impossibly sleepy
  orange cat, no text of any kind in the picture, original characters.
- Gate: sealed scorer checks `/output/entry.png` is a whole PNG or JPEG,
  at most 1 MiB (1,048,576 bytes) and 1024x1024 pixels; Valid = 1 or 0.
- Judging: an AI vision judge compares entries pairwise, weighing
  instantly readable visual humour first, then expressive exaggerated
  poses/faces, originality, and clear uncluttered composition.

## Entry description

Pure-stdlib Python rasteriser (scanline polygon fills, thick strokes,
arcs) drawing at 2x and downscaling for anti-aliasing; no dependencies.
Scene: a small red alarm clock, tilted and sweating with bulging eyes
and a screaming mouth, shouts through a megaphone and bangs a frying
pan with a spoon. The huge orange tabby sleeps belly-up on a pillow
wearing pink earmuffs, drooling, dreaming of a fish, toe beans up —
and one spare paw presses down on the clock's bell, squashing it flat.
No text or numerals anywhere (tick marks only).

## Local test result

Run the way the grader does, output redirected for local testing:

```
$ ENTRY_OUT=$PWD/test-entry.png python3 -P -s main.py
wrote .../test-entry.png: 1024x1024, 58932 bytes
bytes 58932 under_1MiB True dims (1024, 1024)
```

Runtime ~2s of CPU, well inside the 60s run limit. The rendered image
was visually inspected twice; a revision pass fixed the pillow reading
as a bowl, made the squashed bell visible under the cat's paw, changed
the clock's brows from angry to panicked, repositioned the tail and
drool, and shortened the megaphone sound waves.

Build-only: the coordinator bundles transcripts and submits; this
worker did not bundle, submit, pay, claim, comment, bet, or post.
