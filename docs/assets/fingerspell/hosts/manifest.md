# HOSTS — fingerspelled sign handoff

Fiona (adult female host) fingerspells H-O-S-T-S, one letter hold
per step. There is no standard ASL sign for hosts as a
word — the Lifeprint "host" page is video-only with no written
hand-shape notes, and search found no text reference with a usable
formation — so the name is spelled out, the normal way to sign
proper names.

## What is in this folder

- `sign-hosts.webp` — the full word, one letter per frame. Open it
  in any browser or image viewer. It loops on its own.
- `stills/` — one photo per letter (h, o, s, t). These show the
  whole upper body so you can see where the hand sits.
- `proofs/` — close-up photo per letter so you can check each finger
  position clearly.

## Letters

H (index and middle together, fingers horizontal pointing out to
the signer's right, palm forward — the same handshape as U, turned
sideways) - O (fingers curved into a circle) - S (fist, thumb across
the front) - T (fist, thumb tip between index and middle) - S.

## The H restage

The old H staging (neutral wrist, same arm as every other letter)
read as U: fingers up, neutral wrist, indistinguishable from the U
hold. Thirteen single-joint wrist/elbow tries (kept at
`docs/assets/hero-handoff/work/htrial*`) never produced a clean
sideways H without risking a visible wrist crease, so the wave
shipped without HOSTS.

The restage shares the ~90-degree turn across the shoulder and the
elbow instead of bending the wrist: shoulder X swing plus Z midline
carry (the same trick the THANK-YOU sign uses to share its wrist
turn), elbow X roll (rigid distal rotation — the joint the cardinal
numbers already trust with the big rotation, zero mesh
deformation), and the wrist keeps the neutral letter bend, so it
never creases. Nine tries (h1-h9); the winner measures 88 degrees
from vertical and 9 degrees off pure sideways, palm forward, on
Fiona. The frontal close-up reads unambiguous H and the side
close-up shows a smooth wrist.

One framing note: every other letter proof uses the bone-derived
close-up camera, which maps the finger direction to frame-up — that
framing would photograph H fingers-up and read as U. So
`proofs/h.png` is shot with a fixed world-up camera instead
(fingers horizontal in frame). The o/s/t proofs are the reviewed
plates shared with the AMAZON/SUMERIAN/META handoffs; their poses
did not change.

## References used

- Lifeprint fingerspelling chart and lessons:
  https://www.lifeprint.com/asl101/fingerspelling/fingerspelling.htm
- Handspeak and Lifeprint search, November 2026: no standard sign
  found for hosts, so fingerspelling is the right call.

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
- The H elbow roll (-2.5 rad) is large but rigid — no mesh
  deformation on the stills; watch it on a fluent pass.
