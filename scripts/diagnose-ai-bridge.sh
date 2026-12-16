#!/usr/bin/env bash
# Only fixed-format metadata is emitted; no chat, Redis credentials or full server logs.
set -euo pipefail
plugin=FestasAIBridge
server=$(basename "$(dirname "$PWD")")
[[ "$server" == cfb531d8-3843-4bff-a8d5-b534aa58fc92 ]]
docker inspect -f 'survival_running={{.State.Running}} started={{.State.StartedAt}}' "$server"
for jar in "$plugin.jar" "update/$plugin.jar"; do
  if [[ -f "$jar" ]]; then sha256sum "$jar"; else printf 'missing=%s\n' "$jar"; fi
done
if [[ -f "$plugin/INSTALLED_VERSION" ]]; then
  grep -E '^[0-9a-f]{40} [0-9a-f]{64}$' "$plugin/INSTALLED_VERSION"
fi
if [[ -f "$plugin/config.yml" ]]; then
  stat -c 'bridge_config_modified=%y' "$plugin/config.yml"
  grep -E '^(world-border-mode: (true|false)|spawn-protection-radius: [0-9]+|  (minX|maxX|minY|maxY|minZ|maxZ): -?[0-9]+|  (required|enabled): (true|false))$' "$plugin/config.yml"
fi
awk '
  match($0, /(Enabling|Loading server plugin) (FestasAIBridge|Lands|WorldGuard|PlotSquared) v[[:alnum:].+_-]+/) {
    print substr($0,RSTART,RLENGTH)
  }
  /Bounded Paper bridge enabled/ { print "bridge_enabled=true" }
  /Paper AI Bridge disabled/ { print "bridge_disabled=true" }
  match($0, /Claim provider unavailable for (Lands|WorldGuard|PlotSquared)/) {
    print substr($0,RSTART,RLENGTH)
  }
' ../logs/latest.log

# Issue only the read-only status command to the verified Survival console.
state=$(docker inspect -f '{{.State.Running}} {{.Config.Tty}} {{.Config.OpenStdin}} {{.Config.StdinOnce}}' "$server")
[[ "$state" == 'true true true false' ]]
since=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)
{ sleep 2; printf 'architect status\r'; sleep 1
  printf 'minecraft:data get entity FestasArchitect Dimension\r'; sleep 1
  printf 'minecraft:data get entity FestasArchitect playerGameType\r'; sleep 1
  printf 'minecraft:data get entity FestasArchitect UUID\r'; sleep 1
  printf '\020\021'; } |
  timeout 10 script -qec "docker attach --sig-proxy=false $server" /dev/null >/dev/null 2>&1 || true
docker logs --since "$since" "$server" 2>&1 | grep -oE \
  'Architect build bridge is (paused|running)|FestasArchitect has the following entity data: ("[a-z0-9_:./-]+"|[0-3]|\[I; -?[0-9]+, -?[0-9]+, -?[0-9]+, -?[0-9]+\])'
python3 - <<'PY'
import json
from pathlib import Path

bot = "a5261064-fa26-49b7-8059-e483c6378c23"
players = json.loads(Path("../ops.json").read_text())
print("dedicated_bot_is_operator=" + str(any(entry["uuid"].lower() == bot for entry in players)).lower())
PY
