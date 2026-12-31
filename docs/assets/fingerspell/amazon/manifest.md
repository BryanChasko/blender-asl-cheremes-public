# AMAZON — fingerspelled sign handoff

Fiona (adult female host) fingerspells A-M-A-Z-O-N, one letter hold
per step. There is no standard ASL sign for Amazon, so the name is
spelled out — this is the normal way to sign proper names.

## What is in this folder

- `sign-amazon.webp` — the full word, one letter per frame. Open it
  in any browser or image viewer. It loops on its own.
- `stills/` — one photo per letter (a, m, z, o, n). These show the
  whole upper body so you can see where the hand sits.
- `proofs/` — close-up photo per letter so you can check each finger
  position clearly.

## Letters

A (fist, thumb up alongside) - M (three fingers folded over thumb) -
Z (index finger up; the traced Z motion is not shown, just the hand
shape) - O (fingers curved into a circle) - N (two fingers folded
over thumb).

## References used

- Lifeprint fingerspelling chart and lessons:
  https://www.lifeprint.com/asl101/fingerspelling/fingerspelling.htm
- Handspeak and Lifeprint search, November 2026: no standard sign
  found for Amazon, so fingerspelling is the right call.

## How the clips work

One clip per letter lives at
`assets/clips/adult_female/sign-fs-<letter>.glb`, 72 frames at 24
frames per second. Each clip starts and ends at rest and holds its
letter in the middle. The engine plays them in order, about 450 ms
per letter (that is the pacing of the webp above).

## Limits (read before showing this to fluent signers)

- The flow between letters is plain sequencing, not certified
  natural fingerspelling rhythm.
- The Z frame is a still hand shape. Real Z traces a Z in the air;
  that motion is not in this bake.
- Baked on Fiona with Blender 4.4.0 (5.2 was not on this machine).
  Every clip checked out exact against its staged pose.
