# Remote Blender from a Mac: watch THANK-YOU in the Blender window

This guide runs the interactive Blender window on a Linux render
box and shows it on a Mac's display. THANK-YOU on the Fiona rig
is the worked example. Blender, the rig, and this repo stay on the
Linux box. The Mac only displays the window and sends mouse and
keyboard input.

Placeholders used below:

| placeholder     | meaning                                                         |
| --------------- | --------------------------------------------------------------- |
| `<render-host>` | the Linux box's SSH host or alias, as used from the Mac         |
| `<repo>`        | this repo's path on the Linux box                               |
| `<rig-root>`    | the rig folder from the README section "requirements and a rig" |

Two ways to get the window onto the Mac:

| path                         | Mac needs                    | Linux box needs     | status 2026-11-28 |
| ---------------------------- | ---------------------------- | ------------------- | ----------------- |
| A: virtual display over VNC  | built-in Screen Sharing only | Xvfb, x11vnc        | verified          |
| B: X11 forwarding (`ssh -Y`) | XQuartz (admin install)      | `X11Forwarding yes` | not verified      |

Path A needs no installs on the Mac, so it comes first.

## Prerequisites

| item                | where     | check                                      |
| ------------------- | --------- | ------------------------------------------ |
| SSH from Mac to box | Mac       | `ssh <render-host> true` exits 0           |
| Blender 5.2 LTS     | Linux box | `blender --version` prints `Blender 5.2.x` |
| Xvfb and x11vnc     | Linux box | `command -v Xvfb x11vnc` prints two paths  |
| this repo           | Linux box | `<repo>/scripts/blender/` exists           |
| Fiona rig           | Linux box | `<rig-root>/fiona/fiona.glb` exists        |

If `xvfb` or `x11vnc` is missing, install them with the box's
package manager. On Debian or Ubuntu that is
`sudo apt install xvfb x11vnc`.

## Path A: Blender on a virtual display, viewed with Screen Sharing

### 1. Export the THANK-YOU clip on the Linux box

```bash
ssh <render-host>
cd <repo>
export RIG_DIR=<rig-root>
mkdir -p /tmp/asl-gui
blender -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/export_sign_clip.py -- \
  --sign thank-you --rig fiona --out /tmp/asl-gui/sign-thank-you-fiona.glb
# CLIP_OK /tmp/asl-gui/sign-thank-you-fiona.glb action=thank-you
```

### 2. Start a virtual display and a VNC server bound to localhost

Still on the Linux box. The VNC server listens on 127.0.0.1 only,
so it is reachable only through the SSH tunnel in step 4. The
password file is per session; pick any throwaway password.

#### Option A: one script for steps 2 and 3

`scripts/remote/blender-gui-session.sh` runs as your normal user.
No step needs an admin password on either machine.

```bash
cd <repo>
scripts/remote/blender-gui-session.sh start \
  --rig <rig-root>/fiona/fiona.glb \
  --clip /tmp/asl-gui/sign-thank-you-fiona.glb --frame 20
scripts/remote/blender-gui-session.sh status
scripts/remote/blender-gui-session.sh stop
```

On the first start, the script asks for a throwaway VNC password
and stores it in `~/.vnc-blender/passwd`. Without a terminal it
generates one instead and writes it to
`~/.vnc-blender/session-pass`, mode 600. It also seeds a
throwaway Blender preferences folder, so the first-run dialog
never covers the viewport. Then skip to step 4.

#### Option B: manual steps

```bash
mkdir -p ~/.vnc-blender && chmod 700 ~/.vnc-blender
x11vnc -storepasswd ~/.vnc-blender/passwd   # prompts for a session password
nohup Xvfb :77 -screen 0 1920x1080x24 +extension GLX \
  > ~/.vnc-blender/xvfb.log 2>&1 &
nohup x11vnc -display :77 -localhost -rfbport 5977 \
  -rfbauth ~/.vnc-blender/passwd -forever -shared -noxdamage \
  > ~/.vnc-blender/x11vnc.log 2>&1 &
ss -ltn | grep 5977   # expect 127.0.0.1:5977 LISTEN
```

### 3. Open Blender on that display with THANK-YOU loaded

`scripts/blender/open_sign_in_gui.py` does the README's GUI steps
for you. It starts from an empty scene, imports the rig and the
clip, and hides the clip's own armature. Then it puts the
`thank-you` action on Fiona's armature, switches the bottom editor
to Action Editor, frames Fiona, and jumps to the chosen frame.
Add `--play` to start playback.

```bash
cd <repo>
DISPLAY=:77 nohup blender -P scripts/blender/open_sign_in_gui.py -- \
  --rig <rig-root>/fiona/fiona.glb \
  --clip /tmp/asl-gui/sign-thank-you-fiona.glb \
  --frame 20 > ~/.vnc-blender/blender.log 2>&1 &
sleep 10; grep GUI_OK ~/.vnc-blender/blender.log
# GUI_OK rig=Armature action=thank-you frame=20
```

On a first run of Blender 5.2, a "Create New Preferences" dialog
covers the viewport. Click "Save New Preferences" once in the
window and it stays gone.

### 4. On the Mac: tunnel and open Screen Sharing

```bash
ssh -f -N -L 5977:localhost:5977 <render-host>
open vnc://localhost:5977
```

Screen Sharing asks for the session password from step 2. The
Blender window then fills the Screen Sharing window.

### 5. Watch the sign

In the Blender window, hover over the viewport and press Spacebar
to play. Spacebar again stops. Drag the playhead in the Action
Editor to scrub. Frame 20 is the chin contact: the flat hand's
fingertips touch the chin.

![Blender on the render box at frame 20 of thank-you, viewed over Screen Sharing](assets/remote-gui-thank-you-frame20.webp)

Expect about 3 frames per second. Xvfb has no GPU, so Blender
draws the viewport with software OpenGL. Scrubbing frame by frame
reads better than live playback.

### 6. Shut down

On the Linux box:

```bash
pkill -f 'blender -P scripts/blender/open_sign_in_gui.py'
pkill -f 'x11vnc -display :77'
pkill -f 'Xvfb :77'
```

On the Mac, close Screen Sharing and stop the tunnel:

```bash
pkill -f 'L 5977:localhost:5977'
```

## Path B: X11 forwarding with XQuartz (not verified)

Path B draws the Blender window natively on the Mac, with no
Screen Sharing in between. It needs XQuartz, and the XQuartz
installer asks for a macOS admin password.

1. On the Mac: `brew install --cask xquartz`, then log out of
   macOS and back in once.
2. Start XQuartz and leave it running.
3. Connect with trusted forwarding: `ssh -Y <render-host>`. Use
   `-Y`, not `-X`: untrusted forwarding breaks the OpenGL calls
   Blender makes.
4. On the Linux box, run step 3 of Path A without `DISPLAY=:77`
   and without `nohup`.

If Blender fails with OpenGL errors, try
`LIBGL_ALWAYS_INDIRECT=1 blender`, or fall back to Path A.

## Test results, 2026-11-28

Blender 5.2.5 LTS on the Linux box, Fiona rig, macOS Screen
Sharing on the Mac.

| step                                | result                                                                        |
| ----------------------------------- | ----------------------------------------------------------------------------- |
| export clip                         | pass, `CLIP_OK ... action=thank-you`, 141620-byte GLB                         |
| Xvfb and x11vnc on `:77`, port 5977 | pass, listening on 127.0.0.1 only                                             |
| Blender GUI on the virtual display  | pass, Blender 5.2.5 window drawn by software OpenGL                           |
| `open_sign_in_gui.py`               | pass, `GUI_OK rig=Armature action=thank-you frame=20`                         |
| visual check, frame 20              | pass, fingertips at the chin                                                  |
| visual check, playback              | pass, frame 16 hand at chin, frame 70 back at rest, about 3 frames per second |
| Mac tunnel and Screen Sharing       | pass, x11vnc logged the client connection and encoding setup                  |
| what the Mac's screen showed        | not captured, macOS blocks screen capture from an SSH session                 |
| Path B, XQuartz install over SSH    | blocked, the installer needs the admin password at the Mac                    |

## Troubleshooting

| symptom                                       | likely cause                               | fix                                                                  |
| --------------------------------------------- | ------------------------------------------ | -------------------------------------------------------------------- |
| Screen Sharing cannot connect                 | tunnel not up, or x11vnc not running       | on the Mac `nc -z localhost 5977`; on the box `ss -ltn`              |
| Blender window shows only a dot at the origin | view not framed                            | use `open_sign_in_gui.py`, or select the meshes and press numpad `.` |
| huge spikes or spheres fill the viewport      | a second rig or the clip armature is shown | start from an empty scene, import the rig once                       |
| hand stays at the waist all through playback  | the action is on the clip's armature       | put `thank-you` on Fiona's armature, hide the clip armature          |
| `prepare_ui_blend.py --rig fiona` fails       | that script wants a file path              | pass `--rig <rig-root>/fiona/fiona.glb`                              |
| `GUI_FAIL no action named thank-you`          | wrong clip file                            | re-run step 1, check for `CLIP_OK ... action=thank-you`              |

## Sign pose gate

`scripts/qa/sign_pose_metrics.py` poses the rig the way
`export_sign_clip.py` keys a sign: bind, start, end, bind. It samples
the rise, the movement and the return on the deformed mesh. It checks
the right arm against the torso in horizontal cross-sections, the
fingertip-to-chin distance at the start, and the handshape (finger
spread, thumb distance from the index). The geometry lives in
`scripts/qa/pose_metrics_geom.py`, tested by
`tests/test_pose_metrics_geom.py`.

```bash
RIG_DIR=<rig-root> blender -b --factory-startup --python-exit-code 1 \
  -P scripts/qa/sign_pose_metrics.py -- --sign thank-you --host fiona --gate
```

`--gate` exits 1 when a limit fails. The defaults suit chin-contact
signs: arm at least 8 mm outside the torso, contact between -2 and
15 mm, spread at most 6 degrees, thumb within 20 mm of the index.

THANK-YOU results, 2026-11-28:

| pose           | rig      | arm clearance | chin contact | spread | thumb   | result |
| -------------- | -------- | ------------- | ------------ | ------ | ------- | ------ |
| before the fix | fiona    | -68.1 mm      | -5.4 mm      | 8.6°   | 43.6 mm | FAIL   |
| before the fix | cristine | -56.2 mm      | -4.9 mm      | 8.6°   | 43.6 mm | FAIL   |
| after the fix  | fiona    | 24.4 mm       | 5.6 mm       | 2.4°   | 11.1 mm | PASS   |
| after the fix  | cristine | 14.0 mm       | 5.3 mm       | 2.4°   | 11.1 mm | PASS   |

Negative numbers are depth inside: before the fix the elbow sat
inside her side and the fingertips pressed into the chin. The earlier
capsule-based `arm_torso_clearance.py` passed this clip, so it was
removed. Reference for the target form:
[Handspeak THANK-YOU](https://www.handspeak.com/word/2186/).
