#!/bin/bash
# Dupla kattintás: elindítja a 3D anatómiát a saját gépeden (http://localhost:8123). Leállítás: zárd be ezt az ablakot.
M="$(cd "$(dirname "$0")" && pwd)"; D="$M"; [ -d "$M/program" ] && D="$M/program"
nyit(){ [ -n "$NE_NYISD" ] || open "$1"; }
# Python nélküli Macen a python3 parancs csak telepítőablakot nyitna, ezért előbb megnézzük, valódi-e.
PY=$(command -v python3); [ "$PY" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1 && PY=
if [ -z "$PY" ]; then
  if [ -f "$M/anatomia-3d.html" ]; then echo "Nincs Python a gépen, ezért az egyfájlos változat nyílik meg."; nyit "$M/anatomia-3d.html"; exit 0; fi
  echo "Ehhez Python 3 kell: https://www.python.org/downloads/"; exit 1
fi
P=${PORT:-8123}
for i in 1 2 3 4 5 6 7 8 9 10; do
  if curl -s -m 2 "http://localhost:$P/" | grep -q "<title>3D anatómia"; then echo "Már fut: http://localhost:$P"; nyit "http://localhost:$P/"; exit 0; fi
  "$PY" -m http.server "$P" --bind 127.0.0.1 --directory "$D" >/dev/null 2>&1 & S=$!
  sleep 1
  if kill -0 $S 2>/dev/null; then trap 'kill $S 2>/dev/null' EXIT; trap 'exit 0' INT TERM HUP
    echo "Fut: http://localhost:$P"; echo "Leállítás: zárd be ezt az ablakot."; nyit "http://localhost:$P/"; wait $S; exit 0; fi
  P=$((P+1))
done
echo "Nem találtam szabad portot."; exit 1
