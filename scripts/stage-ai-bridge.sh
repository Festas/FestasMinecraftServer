#!/usr/bin/env bash
# Run from Survival's plugins directory, with private staging on the same filesystem.
set -euo pipefail
umask 077
stage=$1
sha=$2
checksum=$3
plugin=FestasAIBridge
jar=$plugin.jar
pending=update/$jar
marker=$plugin/INSTALLED_VERSION

[[ "$sha" =~ ^[0-9a-f]{40}$ && "$checksum" =~ ^[0-9a-f]{64}$ ]]
printf '%s  %s\n' "$checksum" "$stage/$jar" | sha256sum -c --status
grep -Eq "^  password: '[0-9a-f]{64}'$" "$stage/config.yml"
for path in "$plugin" "$plugin/config.yml" "$plugin/jar-backups" "$marker" "$jar" update "$pending"; do
  [[ ! -L "$path" ]]
done

# Pterodactyl can run Paper under a different UID. Give just that UID access.
paper=$(stat -c %u ..)
mkdir -p "$plugin" update
if [[ "$paper" != "$(id -u)" ]]; then
  setfacl -m "u:$paper:r" "$stage/config.yml"
  for dir in "$plugin" update; do
    if [[ "$(stat -c %u "$dir")" != "$paper" ]]; then
      setfacl -m "u:$paper:rwx" "$dir"
    fi
  done
fi
chmod 644 "$stage/$jar"

# Don't publish a fresh update after Paper consumed the previous one, even if a
# rebuild at the same SHA has different ZIP timestamps.
candidate=$jar
if [[ -f "$pending" ]]; then candidate=$pending; fi
unchanged=false
if [[ -f "$jar" && -f "$marker" ]] && read -r previous digest < "$marker" &&
  [[ "$previous" == "$sha" && "$digest" =~ ^[0-9a-f]{64}$ ]] &&
  printf '%s  %s\n' "$digest" "$candidate" | sha256sum -c --status; then
  unchanged=true
fi

if ! cmp -s "$stage/config.yml" "$plugin/config.yml"; then
  mv -fT "$stage/config.yml" "$plugin/config.yml"
fi
if "$unchanged"; then
  echo "FestasAIBridge $sha already installed or staged."
  exit 0
fi

if [[ -f "$jar" ]]; then
  mkdir -p "$plugin/jar-backups"
  backup=$(sha256sum "$jar" | cut -d' ' -f1)
  if [[ ! -f "$plugin/jar-backups/$backup.jar" ]]; then
    cp "$jar" "$stage/backup"
    mv -T "$stage/backup" "$plugin/jar-backups/$backup.jar"
  fi
  mv -fT "$stage/$jar" "$pending"
else
  # Paper's update folder only works when the plugin is already installed.
  rm -f "$pending"
  mv -T "$stage/$jar" "$jar"
fi
printf '%s %s\n' "$sha" "$checksum" > "$stage/version"
mv -fT "$stage/version" "$marker"
echo "FestasAIBridge $sha ready for the next Survival restart."
