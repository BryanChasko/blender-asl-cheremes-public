#!/usr/bin/env bash
# blender-gui-session.sh - start a VNC-accessible Blender GUI session
#
# This script starts a virtual display and VNC server for remote Blender
# access without needing admin rights on the Mac. The Mac uses built-in
# Screen Sharing to connect.
#
# Usage:
#   ./blender-gui-session.sh start --rig /path/to/fiona.glb --clip /path/to/clip.glb [--frame N]
#   ./blender-gui-session.sh stop
#   ./blender-gui-session.sh status
#
# After "start", on the Mac:
#   ssh -f -N -L 5977:localhost:5977 <render-host>
#   open vnc://localhost:5977
#
# The VNC password is stored in ~/.vnc-blender/passwd
# and is created on first run.

set -e

VNC_DIR="$HOME/.vnc-blender"
BLENDER_CONF="$VNC_DIR/blender-config"
DISPLAY_NUM=77
VNC_PORT=5977
PID_FILE="$VNC_DIR/session.pid"

cmd="${1:-}"
shift || true

log() { echo "[$(date +%H:%M:%S)] $*"; }

ensure_vnc_dir() {
	mkdir -p "$VNC_DIR"
	chmod 700 "$VNC_DIR"
}

ensure_password() {
	if [ ! -f "$VNC_DIR/passwd" ]; then
		log "Creating VNC password file..."
		if [ -t 0 ]; then
			log "Choose a throwaway password for this session:"
			x11vnc -storepasswd "$VNC_DIR/passwd"
		else
			umask 077
			head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 8 >"$VNC_DIR/session-pass"
			x11vnc -storepasswd "$(cat "$VNC_DIR/session-pass")" "$VNC_DIR/passwd" >/dev/null 2>&1
			log "No terminal: generated a session password in $VNC_DIR/session-pass"
		fi
		chmod 600 "$VNC_DIR/passwd"
	fi
}

ensure_blender_config() {
	if [ ! -f "$BLENDER_CONF/userpref.blend" ]; then
		mkdir -p "$BLENDER_CONF"
		BLENDER_USER_CONFIG="$BLENDER_CONF" blender -b --factory-startup --python-expr \
			"import bpy; bpy.context.preferences.view.show_splash = False; bpy.ops.wm.save_userpref()" \
			>/dev/null 2>&1
	fi
}

start_xvfb() {
	if pgrep -f "^Xvfb :$DISPLAY_NUM " >/dev/null; then
		log "Xvfb already running on :$DISPLAY_NUM"
	else
		log "Starting Xvfb on :$DISPLAY_NUM..."
		nohup Xvfb :$DISPLAY_NUM -screen 0 1920x1080x24 +extension GLX \
			>"$VNC_DIR/xvfb.log" 2>&1 &
		for _ in 1 2 3 4 5 6 7 8 9 10; do
			[ -S "/tmp/.X11-unix/X$DISPLAY_NUM" ] && break
			sleep 0.5
		done
		if [ ! -S "/tmp/.X11-unix/X$DISPLAY_NUM" ]; then
			log "Xvfb did not start; see $VNC_DIR/xvfb.log"
			exit 1
		fi
	fi
}

start_x11vnc() {
	if pgrep -f "^x11vnc -display :$DISPLAY_NUM " >/dev/null; then
		log "x11vnc already running on :$DISPLAY_NUM"
	else
		log "Starting x11vnc on port $VNC_PORT..."
		nohup x11vnc -display :$DISPLAY_NUM -localhost -rfbport $VNC_PORT \
			-rfbauth "$VNC_DIR/passwd" -forever -shared -noxdamage \
			>"$VNC_DIR/x11vnc.log" 2>&1 &
		sleep 1
	fi
}

start_blender() {
	local rig="${1:-}"
	local clip="${2:-}"
	local frame="${3:-20}"

	if [ -z "$rig" ] || [ -z "$clip" ]; then
		echo "ERROR: --rig and --clip required"
		exit 1
	fi

	if pgrep -f "^blender -P scripts/blender/open_sign_in_gui.py" >/dev/null; then
		log "Blender already running, killing..."
		pkill -f "^blender -P scripts/blender/open_sign_in_gui.py" || true
		sleep 2
	fi

	log "Starting Blender on :$DISPLAY_NUM..."
	ensure_blender_config
	BLENDER_USER_CONFIG="$BLENDER_CONF" DISPLAY=:$DISPLAY_NUM nohup blender -P scripts/blender/open_sign_in_gui.py -- \
		--rig "$rig" --clip "$clip" --frame "$frame" \
		>"$VNC_DIR/blender.log" 2>&1 &

	for _ in 1 2 3 4 5 6 7 8 9 10; do
		grep -q "GUI_OK" "$VNC_DIR/blender.log" && break
		sleep 2
	done
	if grep -q "GUI_OK" "$VNC_DIR/blender.log"; then
		log "Blender started: $(grep GUI_OK "$VNC_DIR/blender.log")"
	else
		log "Blender log tail:"
		tail -5 "$VNC_DIR/blender.log"
	fi
}

stop_all() {
	log "Stopping Blender..."
	pkill -f "^blender -P scripts/blender/open_sign_in_gui.py" 2>/dev/null || true

	log "Stopping x11vnc..."
	pkill -f "^x11vnc -display :$DISPLAY_NUM " 2>/dev/null || true

	log "Stopping Xvfb..."
	pkill -f "^Xvfb :$DISPLAY_NUM " 2>/dev/null || true

	rm -f "$PID_FILE"
	log "Stopped"
}

show_status() {
	echo "Session status:"
	echo ""

	if pgrep -f "^Xvfb :$DISPLAY_NUM " >/dev/null; then
		echo "  Xvfb:    running on :$DISPLAY_NUM"
	else
		echo "  Xvfb:    not running"
	fi

	if pgrep -f "^x11vnc -display :$DISPLAY_NUM " >/dev/null; then
		echo "  x11vnc:  listening on port $VNC_PORT"
	else
		echo "  x11vnc:  not running"
	fi

	if pgrep -f "^blender -P scripts/blender/open_sign_in_gui.py" >/dev/null; then
		echo "  Blender: running"
	else
		echo "  Blender: not running"
	fi

	echo ""

	if ss -ltn | grep -q ":$VNC_PORT"; then
		echo "VNC port $VNC_PORT is open (tunnel from Mac: ssh -L 5977:localhost:5977)"
	fi
}

case "$cmd" in
start)
	ensure_vnc_dir
	ensure_password
	start_xvfb
	start_x11vnc

	# Parse remaining args
	rig=""
	clip=""
	frame="20"

	while [ $# -gt 0 ]; do
		case "$1" in
		--rig)
			rig="$2"
			shift 2
			;;
		--clip)
			clip="$2"
			shift 2
			;;
		--frame)
			frame="$2"
			shift 2
			;;
		*) shift ;;
		esac
	done

	if [ -n "$rig" ] && [ -n "$clip" ]; then
		start_blender "$rig" "$clip" "$frame"
	else
		log "Xvfb and x11vnc started. Use --rig and --clip to start Blender."
	fi

	echo "$$" >"$PID_FILE"
	show_status
	;;

stop)
	stop_all
	;;

status)
	show_status
	;;

*)
	echo "Usage: $0 {start|stop|status}"
	echo ""
	echo "  start [--rig RIG] [--clip CLIP] [--frame N]"
	echo "        Start Xvfb, x11vnc, and optionally Blender"
	echo ""
	echo "  stop  Stop all services"
	echo ""
	echo "  status"
	echo "        Show what's running"
	exit 1
	;;
esac
