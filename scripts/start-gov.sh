#!/bin/bash
# start-gov.sh — what pm2 runs for Gov. Reads Gov's .env fresh at every start,
# then becomes the server (exec: same process id). The file wins over anything
# pm2 holds, and pm2 is given no secret (q228, ops.env_one_source). The same
# reading as Accord's scripts/serve-bosly.sh: nothing in a value is run, and
# no value is printed.
set -uo pipefail
set +x
cd "${GOV_APP_DIR:-/home/bosly_accord/bosly-gov}" || { echo "start-gov: the folder is missing" >&2; exit 1; }
[ -r .env ] || { echo "start-gov: .env is missing or cannot be read. Not starting without it." >&2; exit 1; }
n=0
while IFS= read -r line || [ -n "$line" ]; do
  line="${line%$'\r'}"
  line="${line#"${line%%[![:space:]]*}"}"; line="${line%"${line##*[![:space:]]}"}"
  case "$line" in ""|"#"*) continue ;; *=*) ;; *) continue ;; esac
  key="${line%%=*}"; value="${line#*=}"
  key="${key%"${key##*[![:space:]]}"}"; value="${value#"${value%%[![:space:]]*}"}"
  [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
  if [ "${#value}" -ge 2 ]; then
    case "$value" in \"*\"|\'*\') value="${value:1:${#value}-2}" ;; esac
  fi
  export "$key=$value"
  n=$((n + 1))
done < .env
echo "start-gov: $n settings read from .env"
exec python3 server.py
