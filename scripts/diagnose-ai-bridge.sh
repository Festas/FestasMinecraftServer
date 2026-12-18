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
  /Bounded Paper bridge enabled/ && match($0, /living-details=(true|false); displace-water=(true|false); slice-ceiling=[0-9]+/) {
    print "bridge_loaded=" substr($0,RSTART,RLENGTH)
  }
  /Paper AI Bridge disabled/ { print "bridge_disabled=true" }
  match($0, /Claim provider unavailable for (Lands|WorldGuard|PlotSquared)/) {
    print substr($0,RSTART,RLENGTH)
  }
' ../logs/latest.log

# Issue only the read-only status command to the verified Survival console.
state=$(docker inspect -f '{{.State.Running}} {{.Config.Tty}} {{.Config.OpenStdin}} {{.Config.StdinOnce}}' "$server")
[[ "$state" == 'true true true false' ]]
bot_operator() {
  python3 - <<'PY'
import json
from pathlib import Path

bot = "a5261064-fa26-49b7-8059-e483c6378c23"
players = json.loads(Path("../ops.json").read_text())
matches = [entry for entry in players
           if entry["uuid"].lower() == bot or entry["name"].lower() == "festasarchitect"]
if any(entry["uuid"].lower() != bot or entry["name"].lower() != "festasarchitect" for entry in matches):
    raise SystemExit("Operator list has an unexpected FestasArchitect identity")
print("true" if matches else "false")
PY
}
before=$(bot_operator)
command='architect status'
if [[ "${1:-report}" == remove-bot-op && "$before" == true ]]; then
  command='minecraft:deop FestasArchitect'
fi
since=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)
{ sleep 2; printf '%s\r' "$command"; sleep 2
  printf 'architect status\r'; sleep 1
  printf 'minecraft:data get entity FestasArchitect Pos\r'; sleep 1
  printf '\020\021'; } |
  timeout 10 script -qec "docker attach --sig-proxy=false $server" /dev/null >/dev/null 2>&1 || true
docker logs --since "$since" "$server" 2>&1 | grep -oE 'Architect build bridge is (paused|running)' | tail -1
sleep 1
# Fixed-format presence/position of the dedicated bot only.
pos=$(grep -aoE 'FestasArchitect has the following entity data: \[-?[0-9.]+d, -?[0-9.]+d, -?[0-9.]+d\]' ../logs/latest.log | tail -1 |
  grep -oE '\[.*\]' || true)
if [[ -n "$pos" ]]; then echo "bot_in_survival_pos=$pos"; else echo "bot_in_survival=false_or_unknown"; fi
grep -aoE 'FestasArchitect (joined the game|left the game|lost connection: .{0,60})' ../logs/latest.log | tail -4 || true
after=$(bot_operator)
echo "dedicated_bot_is_operator=$after"
if [[ "${1:-report}" == remove-bot-op ]]; then
  [[ "$after" == false ]]
fi
