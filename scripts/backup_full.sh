#!/bin/bash
# Fail loudly: a failed step stops the backup and nothing old is deleted.
set -uo pipefail
# Full Bosly backup — code, data, database, config

BACKUP_DIR="/home/bosly_accord/backups/full"
DATE=$(date +%Y%m%d-%H%M%S)
mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting full backup..."

# 0. Locking (q213, 29 Dec 2026). The database and data archives are locked with
# Jamie's backup key, a public key: this server can lock them and cannot open
# them. Each is made and tested in a private folder first, and gets its real
# name only when it is locked, so a half-made one is never taken for a backup.
# With no key set up they are kept as before, unlocked, and the log says so: a
# readable backup is better than none. A key that does not work fails loudly.
BACKUP_KEY="/home/bosly_accord/.config/bosly-backup/backup-key.asc"
PRIVATE=$(mktemp -d "$BACKUP_DIR/.making-XXXXXX") || { echo "[$(date)] FAIL: no private folder" >&2; exit 1; }
chmod 700 "$PRIVATE"
trap 'rm -rf -- "$PRIVATE"' EXIT
keep_locked() { # the file in $PRIVATE -> $BACKUP_DIR, locked when there is a key
  local name=$1
  if [ ! -s "$BACKUP_KEY" ]; then
    echo "[$(date)] NOTE: $name is not locked: no backup key at $BACKUP_KEY"
    chmod 600 "$PRIVATE/$name" && mv "$PRIVATE/$name" "$BACKUP_DIR/$name"
    return
  fi
  mkdir -p -m 700 "$PRIVATE/gpg" &&
  gpg --homedir "$PRIVATE/gpg" --batch --quiet --yes --trust-model always --compress-algo none \
    --recipient-file "$BACKUP_KEY" --output "$PRIVATE/$name.gpg" --encrypt "$PRIVATE/$name" &&
  [ "$(stat -c%s "$PRIVATE/$name.gpg")" -ge "$(stat -c%s "$PRIVATE/$name")" ] &&
  chmod 600 "$PRIVATE/$name.gpg" && mv "$PRIVATE/$name.gpg" "$BACKUP_DIR/$name.gpg" && rm -f -- "$PRIVATE/$name"
}

# q212: no .env file goes in an archive, whatever it is called (.env,
# .env.production, .env.old, live.env). The code archive held .env.production,
# with the server key, beside the database dump, until 23 Dec 2026. Step 3
# keeps them, locked.
NO_ENV=(--exclude=".env*" --exclude="*.env" --exclude="env-*.production")

# 1. Backup code
tar -czf "$BACKUP_DIR/code-$DATE.tar.gz" "${NO_ENV[@]}" \
  --exclude="node_modules" \
  --exclude=".next" \
  --exclude=".git" \
  --exclude="*.log" \
  -C /home/bosly_accord/bosly-1.0 . || [ $? -eq 1 ] || { echo "[$(date)] FAIL: code archive" >&2; exit 1; }

# 2. Backup data — only what cannot be regenerated: uploads (client
# files) and copilot-knowledge (state). Exclude logs and agent-sessions,
# which were 370 MB of noise per day. Not backups/state (q246): those are 14
# days of older copies, already locked, and packing them in here made them last
# three weeks. What they are copies of is in this archive anyway.
tar -czf "$PRIVATE/data-$DATE.tar.gz" "${NO_ENV[@]}" \
  --exclude="*node_modules*" \
  --exclude="*_snapshots*" \
  --exclude="*test-results*" \
  --exclude="*test-training.jsonl" \
  --exclude="*logs*" \
  --exclude="*agent-sessions*" \
  --exclude="*audit-2026*" \
  --exclude="*.log" \
  --exclude="*.log.alerts" \
  --exclude="*gov-interactions.jsonl" \
  --exclude="./backups/state" \
  -C /mnt/bosly/bosly-data . || [ $? -eq 1 ] || { echo "[$(date)] FAIL: data archive" >&2; exit 1; }
gzip -t "$PRIVATE/data-$DATE.tar.gz" && keep_locked "data-$DATE.tar.gz" || { echo "[$(date)] FAIL: locking the data archive" >&2; exit 1; }
# Gov's own memory, by itself and not locked, so a check can prove every day
# that it comes back (the_corpus_can_be_restored). Nothing of a customer's is in it.
CORPUS=copilot-knowledge/bosly-gov/memory.json
if [ -f "/mnt/bosly/bosly-data/$CORPUS" ]; then
  tar -czf "$BACKUP_DIR/corpus-$DATE.tar.gz" -C /mnt/bosly/bosly-data "./$CORPUS" || { echo "[$(date)] FAIL: Gov's memory" >&2; exit 1; }
fi

# 3. Secrets (q163): never copied in the clear. Only encrypted to Jamie's
# backup key, a public key whose private half is not on this server. With no
# key set up, they are not backed up, and the log says so. Every .env file in
# the three folders (q212), except the examples, which hold no secrets.
SECRETS_MISSED=
if [ -s "$BACKUP_KEY" ]; then
  SECRETS=$(find /home/bosly_accord/bosly-1.0 /home/bosly_accord/bosly-keep /home/bosly_accord/bosly-gov \
    \( -name node_modules -o -name .next -o -name .git -o -name .venv -o -name venv \) -prune -o \
    -xtype f \( -name '.env*' -o -name '*.env' \) ! -name '.env.example' -print) || SECRETS_MISSED=1
  while IFS= read -r secret; do
    [ -n "$secret" ] || continue
    name=$(echo "${secret#/home/bosly_accord/}" | tr '/' '_')
    GPG_HOME=$(mktemp -d)
    if ! gpg --homedir "$GPG_HOME" --batch --quiet --yes --trust-model always \
         --recipient-file "$BACKUP_KEY" --output "$BACKUP_DIR/secrets-$name-$DATE.gpg" --encrypt "$secret"; then
      rm -rf -- "$GPG_HOME"; rm -f "$BACKUP_DIR/secrets-$name-$DATE.gpg"
      echo "[$(date)] FAIL: encrypting $name" >&2
      exit 1
    fi
    rm -rf -- "$GPG_HOME"
    chmod 600 "$BACKUP_DIR/secrets-$name-$DATE.gpg"
  done <<< "$SECRETS"
else
  echo "[$(date)] NOTE: .env files not backed up: no backup key at $BACKUP_KEY"
fi

# 4. Backup database (dump for Bosly; Keep's below)
# The bosly_accord role has peer auth, so this works under cron with
# no password. No "|| true": an empty dump must fail loudly.
DUMP="bosly-db-$DATE.sql.gz"
pg_dump -d bosly | gzip > "$PRIVATE/$DUMP"
DUMP_STATUS=("${PIPESTATUS[@]}")
# pipefail alone is not enough: check pg_dump and gzip each, then test the archive.
if [ "${DUMP_STATUS[0]}" -ne 0 ] || [ "${DUMP_STATUS[1]}" -ne 0 ] || ! gzip -t "$PRIVATE/$DUMP"; then
  echo "[$(date)] FAIL: database dump (pg_dump ${DUMP_STATUS[0]}, gzip ${DUMP_STATUS[1]})" >&2
  exit 1
fi
if [ "$(stat -c%s "$PRIVATE/$DUMP")" -lt 1024 ]; then
  echo "[$(date)] FAIL: database dump is empty or under 1 KB" >&2
  exit 1
fi
# Its last line, read now: once locked, nothing on this server can look inside.
if [ "$(gzip -dc "$PRIVATE/$DUMP" | tail -c 4096 | grep -c "PostgreSQL database dump complete")" -lt 1 ]; then
  echo "[$(date)] FAIL: database dump is cut short" >&2
  exit 1
fi
if ! keep_locked "$DUMP"; then
  echo "[$(date)] FAIL: locking the database dump" >&2
  exit 1
fi

# 5. Keep's databases (q163): SQLite's own backup, restore-tested, after the
# customer database so a Keep problem never stops that one. A failure stops
# here, loudly, before anything old is deleted.
if ! python3 /home/bosly_accord/bosly-gov/scripts/backup_keep.py; then
  echo "[$(date)] FAIL: Keep backup" >&2
  exit 1
fi

# A folder that could not be searched for .env files (step 3) is said here, so
# it never stops the database backup, and nothing old is deleted.
if [ -n "$SECRETS_MISSED" ]; then
  echo "[$(date)] FAIL: a folder could not be searched for .env files" >&2
  exit 1
fi

# 6. Keep the last 7 days of backups; Keep's databases 60 days (they are small).
# Not deleted, however old (q212, Jamie 23 Dec 2026): a code archive with a
# .env file in it, or one that cannot be read, and the plain env-* copies from
# before q163. They may be the only spare copy of the keys that unlock users'
# data. They go when a locked copy of every .env is off this server and Jamie
# has proved it opens (ops.old_env_archives), not before.
find "$BACKUP_DIR" -type f ! -name 'keep-*.db' ! -name 'code-*.tar.gz' ! -name 'env-*' -mtime +7 -delete
HELD=$(find "$BACKUP_DIR" -type f -name 'env-*' -mtime +7 | wc -l)
while IFS= read -r archive; do
  [ -n "$archive" ] || continue
  # Deleted only when it was read to the end and exactly 0 .env files were
  # counted. Any doubt keeps it. (No grep -q here: with pipefail it can stop
  # tar early, and an archive with a key in it would look clean.)
  if NAMES=$(tar -tzf "$archive" 2>/dev/null) && [ -n "$NAMES" ] &&
     [ "$(awk -F/ '{ f = ($NF == "") ? $(NF-1) : $NF } f != ".env.example" && (f ~ /^\.env/ || f ~ /\.env$/ || f ~ /^env-.*\.production$/) { n++ } END { print n + 0 }' <<< "$NAMES")" = 0 ]; then
    rm -f -- "$archive"
  else
    HELD=$((HELD + 1))
  fi
done <<< "$(find "$BACKUP_DIR" -type f -name 'code-*.tar.gz' -mtime +7)"
[ "$HELD" -eq 0 ] || echo "[$(date)] NOTE: $HELD old backup(s) that may hold a .env file kept past 7 days (ops.old_env_archives)"
find "$BACKUP_DIR" -type f -name 'keep-*.db' -mtime +60 -delete
# The safety copies made before a big change (~/backups/before-go-live and
# before-finance-move) go after 28 days (q246): the privacy page says every
# backup that holds a customer's details is deleted within 30.
find "${BACKUP_DIR%/*}" -mindepth 2 -maxdepth 2 -type f -path '*/before-*/*' -mtime +27 -delete

# 7. Questions Bosly could not answer go after 30 days (q242). Last, so tonight's
# backup is already safe, and a problem here never stops a backup.
if ! python3 /home/bosly_accord/bosly-gov/scripts/forget_questions.py; then
  echo "[$(date)] FAIL: deleting questions older than 30 days" >&2
  exit 1
fi

echo "[$(date)] Full backup complete"
ls -lh "$BACKUP_DIR/"
