# Remote Blender from a Mac: view the THANK-YOU animation

This guide covers running Blender on a remote Linux render box
from a Mac over SSH. You render and export a sign there, then
watch it on the Mac. THANK-YOU on the Fiona rig is the worked
example. Run every Blender command from the repo root on the
remote host.

Placeholders: `<render-host>` is your Linux box's SSH host or
alias. `<repo>` is the path to this repo on that host.
`<rig-root>` is the rig folder described in the README section
"Get a rig".

## Prerequisites

| item                     | where  | check                                          |
| ------------------------ | ------ | ---------------------------------------------- |
| SSH access               | Mac    | `ssh <render-host> true` exits 0               |
| Blender 5.2 LTS          | remote | `blender --version` prints `Blender 5.2.x LTS` |
| this repo, cloned        | remote | `<repo>/scripts/blender/` exists               |
| Fiona rig                | remote | `<rig-root>/fiona/fiona.glb` exists            |
| Blender 5.2 LTS (viewer) | Mac    | optional, for interactive playback             |

The commands below call the binary as `blender`. If yours is
named `blender-5.2`, swap the name.

## Path A: headless render, view on the Mac (verified)

This path needs no remote display. It works over plain SSH.

1. Connect and set up:

   ```bash
   ssh <render-host>
   cd <repo>
   export RIG_DIR=<rig-root>
   mkdir -p /tmp/asl-thank-you-test
   ```

2. Render the citation still:

   ```bash
   blender -b --factory-startup --python-exit-code 1 \
     -P scripts/blender/render_host_shots.py -- \
     --out-dir /tmp/asl-thank-you-test --shot sign-thank-you --rig fiona
   # RENDER_OK /tmp/asl-thank-you-test/spike-sign-thank-you.png posed=36
   ```

3. Export the 72-frame engine clip:

   ```bash
   blender -b --factory-startup --python-exit-code 1 \
     -P scripts/blender/export_sign_clip.py -- \
     --sign thank-you --rig fiona \
     --out /tmp/asl-thank-you-test/sign-thank-you-fiona.glb
   # CLIP_OK /tmp/asl-thank-you-test/sign-thank-you-fiona.glb action=thank-you
   ```

4. From a Mac terminal, pull the outputs and the rig:

   ```bash
   mkdir -p ~/Downloads/asl-thank-you
   scp '<render-host>:/tmp/asl-thank-you-test/*' ~/Downloads/asl-thank-you/
   scp -r '<render-host>:<rig-root>/fiona' ~/Downloads/asl-thank-you/
   open ~/Downloads/asl-thank-you/spike-sign-thank-you.png
   ```

5. Play the clip in Blender on the Mac. Open Blender and delete
   the cube. Import `fiona/fiona.glb` with
   `File > Import > glTF 2.0`, then import
   `sign-thank-you-fiona.glb` the same way. Open a Dope Sheet
   and switch it to Action Editor. Select Fiona's armature, pick
   the `thank-you` action, then press Spacebar. At frame 36 the
   fingertips of the flat hand touch the chin.

The clip carries animation on the armature only, with no mesh.
That is why you import the rig first.

## Path B: the live web viewer (no Blender needed)

Open this URL in a browser on the Mac:

<https://bryanchasko.com/blender-asl-cheremes/?host=fiona&shot=signing>

Set `host=` to pick a different rig. If a fresh deploy still
shows old content, add a cache buster such as `&bust=1`.

## Path C: the remote Blender window (not verified)

You can drive the Blender GUI on the remote host from the Mac.
The test run below did not verify this path.

| option         | remote side                          | Mac side                                             |
| -------------- | ------------------------------------ | ---------------------------------------------------- |
| X11 forwarding | `X11Forwarding yes` in `sshd_config` | install XQuartz, then `ssh -Y <render-host> blender` |
| VNC            | x11vnc against a running X display   | Screen Sharing or any VNC client over an SSH tunnel  |

Over X11 forwarding, the remote host renders the viewport and
streams it to the Mac. Expect lag, and expect OpenGL errors with
some XQuartz setups. VNC needs a running desktop session on the
remote host. For watching a sign, Path A is faster.

## Test results, 2026-11-28

Blender 5.2.5 LTS ran headless on the remote Linux host with the
Fiona rig. Commands ran exactly as written in Path A.

| step                  | result                                                                   |
| --------------------- | ------------------------------------------------------------------------ |
| `blender --version`   | pass, `Blender 5.2.5 LTS`                                                |
| render citation still | pass, exit 0, `RENDER_OK ... posed=36`, 960x540 PNG                      |
| visual check of still | pass, flat-hand fingertips at the chin on Fiona                          |
| export clip           | pass, exit 0, `CLIP_OK ... action=thank-you`, 141620-byte GLB            |
| live viewer URL       | HTTP 200; animation playback in a browser not checked in this run        |
| scp to Mac            | not run in this test, the test ran on the remote host                    |
| Path C, remote GUI    | not verified; sshd allows X11 forwarding, no desktop session was running |

## Troubleshooting

| symptom                                 | likely cause                      | fix                                                         |
| --------------------------------------- | --------------------------------- | ----------------------------------------------------------- |
| rig not found                           | `RIG_DIR` unset or wrong          | `ls $RIG_DIR/fiona/fiona.glb` must succeed                  |
| `blender: command not found`            | binary not on `PATH`              | call it by full path or the `blender-5.2` name              |
| no `RENDER_OK` or `CLIP_OK`, exit 1     | Python error in the script        | rerun without filtering output and read the traceback       |
| clip imports but nothing moves          | rig not imported, or wrong action | import `fiona.glb` first, pick `thank-you` in Action Editor |
| `scp` glob fails                        | local shell expanded the `*`      | keep the remote path in single quotes                       |
| X11 window is black or errors on OpenGL | XQuartz GL limits                 | use Path A                                                  |
