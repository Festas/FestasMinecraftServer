#!/usr/bin/env bash
# Run from Survival's plugins directory. Warns players, saves, and restarts Survival so a
# staged FestasAIBridge update loads now instead of at the 03:55 restart.
set -euo pipefail
server=$(basename "$(dirname "$PWD")")
[[ "$server" == cfb531d8-3843-4bff-a8d5-b534aa58fc92 ]]
state=$(docker inspect -f '{{.State.Running}} {{.Config.Tty}} {{.Config.OpenStdin}} {{.Config.StdinOnce}}' "$server")
[[ "$state" == 'true true true false' ]]
console() {
  { sleep 2; printf '%s\r' "$1"; sleep 1; printf '\020\021'; } |
    timeout 8 script -qec "docker attach --sig-proxy=false $server" /dev/null >/dev/null 2>&1 || true
}
before=$(docker inspect -f '{{.State.StartedAt}}' "$server")
marker=$(mktemp)
trap 'rm -f "$marker"' EXIT

wings_token() {
  local file=/etc/pterodactyl/config.yml
  { cat "$file" 2>/dev/null || sudo -n cat "$file" 2>/dev/null; } | python3 -c '
import re, sys
text = sys.stdin.read()
token = re.search(r"^token:[ \t]*[\x27\"]?([^\x27\"\s]+)", text, re.M)
api = re.search(r"^api:\n((?:[ \t].*\n)+)", text, re.M)
port = re.search(r"^\s+port:\s*(\d+)", api.group(1), re.M) if api else None
ssl = re.search(r"^\s+ssl:\n\s+enabled:\s*(true|false)", api.group(1), re.M) if api else None
if not token or not port: sys.exit(1)
print(token.group(1), port.group(1), "https" if ssl and ssl.group(1) == "true" else "http")'
}

if read -r token port scheme < <(wings_token); then
  console 'cmi broadcast &c&lDer Survival-Server startet in 2 Minuten kurz neu (Update)!'
  sleep 60
  console 'cmi broadcast &c&lDer Survival-Server startet in 1 Minute kurz neu!'
  sleep 50
  console 'cmi save-all'
  sleep 10
  if curl -fsS -k -o /dev/null -X POST "$scheme://127.0.0.1:$port/api/servers/$server/power" \
    -H "Authorization: Bearer $token" -H 'Accept: application/json' -H 'Content-Type: application/json' \
    --data '{"action":"restart","wait_seconds":90}'; then
    echo "restart_method=wings"
  else
    console 'cmi schedule RestartWarning'
    echo "restart_method=cmi"
  fi
  unset token
else
  # Same sequence as the nightly CMI RestartWarning (5-minute warning, save-all, stop).
  console 'cmi schedule RestartWarning'
  echo "restart_method=cmi"
fi

# Wait for a fresh container start; if nothing brings Survival back, start it once.
for i in $(seq 1 72); do
  sleep 10
  now=$(docker inspect -f '{{.State.Running}} {{.State.StartedAt}}' "$server")
  if [[ "$now" == "true "* && "${now#true }" != "$before" ]]; then break; fi
  if [[ "$i" == 60 && "$now" != "true "* ]]; then docker start "$server" >/dev/null; echo "fallback_start=true"; fi
done
now=$(docker inspect -f '{{.State.Running}} {{.State.StartedAt}}' "$server")
echo "survival_running=${now%% *} started=${now#* }"
[[ "$now" == "true "* && "${now#true }" != "$before" ]]
sleep 30  # let Paper rotate the previous latest.log
for i in $(seq 1 36); do
  # Paper writes to logs/latest.log (rotated at startup), not to the container's stdout log.
  if [[ ../logs/latest.log -nt "$marker" ]] && grep -q 'Bounded Paper bridge enabled' ../logs/latest.log; then
    echo "bridge_enabled=true"; exit 0
  fi
  sleep 10
done
echo "bridge_enabled=unconfirmed"
exit 1
