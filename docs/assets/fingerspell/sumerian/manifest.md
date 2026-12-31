# SUMERIAN — fingerspelled sign handoff

Fiona (adult female host) fingerspells S-U-M-E-R-I-A-N, one letter
hold per step. Sumerian is the name of an ancient people and has no
standard ASL sign, so the name is spelled out — this is the normal
way to sign names.

## What is in this folder

- `sign-sumerian.webp` — the full word, one letter per frame. Open
  it in any browser or image viewer. It loops on its own.
- `stills/` — one photo per letter (s, u, m, e, r, i, a, n). These
  show the whole upper body so you can see where the hand sits.
- `proofs/` — close-up photo per letter so you can check each finger
  position clearly.

## Letters

S (fist, thumb across the front) - U (index and middle up together) -
M (three fingers folded over thumb) - E (fingers bent down to the
thumb) - R (index crossed over middle) - I (pinky up only) -
A (fist, thumb up alongside) - N (two fingers folded over thumb).

## References used

- Lifeprint fingerspelling chart and lessons:
  https://www.lifeprint.com/asl101/fingerspelling/fingerspelling.htm
- Handspeak and Lifeprint search, November 2026: no standard sign
  found for Sumerian; names of peoples are spelled out.

## How the clips work

One clip per letter lives at
`assets/clips/adult_female/sign-fs-<letter>.glb`, 72 frames at 24
frames per second. Each clip starts and ends at rest and holds its
letter in the middle. The engine plays them in order, about 450 ms
per letter (that is the pacing of the webp above).

## Limits (read before showing this to fluent signers)

- The flow between letters is plain sequencing, not certified
  natural fingerspelling rhythm.
- Baked on Fiona with Blender 4.4.0 (5.2 was not on this machine).
  Every clip checked out exact against its staged pose.
