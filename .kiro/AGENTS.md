# blender-asl-cheremes-public

- public repo, apache-2.0 code, cc by-sa meshes. nothing private may land here
- before every push: `git grep -n -I -E 'chasko-labs|/home/' -- scripts tests` must print nothing
- it is a hand port from `blender-asl-cheremes-signs`, not a mirror. 74 signs-repo scripts are deliberately absent
- `RIG_DIR` is the only rig source. a hardcoded rig path shadowed it before (b6255e7)
- checks: `pytest`, `scripts/lint_lexicon.py`, `scripts/validate_gloss.py`. the thank-you pose gate failed once (745762c)
- releases are github releases (v0.2-batch5 glb files); no deploy
- home repo and status map: `chasko-labs/blender-asl-cheremes` `STATUS.md`
