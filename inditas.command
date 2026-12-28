#!/bin/bash
# Dupla kattintás: elindítja a 3D anatómiát a http://localhost:8123 címen. Leállítás: zárd be ezt az ablakot.
cd "$(dirname "$0")" || exit 1
if ! curl -s http://localhost:8123/ | grep -q "3D anatómia"; then python3 -m http.server 8123 --bind 127.0.0.1 >/dev/null 2>&1 & sleep 1; fi
open http://localhost:8123/
echo "Fut: http://localhost:8123  (leállítás: Ctrl+C vagy zárd be az ablakot)"; wait
