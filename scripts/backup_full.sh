#!/bin/bash
# Fail loudly: a failed step stops the backup and nothing old is deleted.
set -uo pipefail
# Full Bosly backup — code, data, database, config

BACKUP_DIR="/home/bosly_accord/backups/full"
DATE=$(date +%Y%m%d-%H%M%S)
mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting full backup..."

# 1. Backup code
tar -czf "$BACKUP_DIR/code-$DATE.tar.gz" \
  --exclude="node_modules" \
  --exclude=".next" \
  --exclude=".git" \
  --exclude="*.log" \
  -C /home/bosly_accord/bosly-1.0 . || [ $? -eq 1 ] || { echo "[$(date)] FAIL: code archive" >&2; exit 1; }

# 2. Backup data — only what cannot be regenerated: uploads (client
# files) and copilot-knowledge (state). Exclude logs and agent-sessions,
# which were 370 MB of noise per day.
tar -czf "$BACKUP_DIR/data-$DATE.tar.gz" \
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
  -C /mnt/bosly/bosly-data . || [ $? -eq 1 ] || { echo "[$(date)] FAIL: data archive" >&2; exit 1; }

# 3. Secrets (q163): never copied in the clear. Only encrypted to Jamie's
# backup key, a public key whose private half is not on this server. With no
# key set up, they are not backed up, and the log says so.
BACKUP_KEY="/home/bosly_accord/.config/bosly-backup/backup-key.asc"
if [ -s "$BACKUP_KEY" ]; then
  for secret in /home/bosly_accord/bosly-1.0/.env.production /home/bosly_accord/bosly-keep/.env /home/bosly_accord/bosly-gov/.env; do
    [ -f "$secret" ] || continue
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
  done
else
  echo "[$(date)] NOTE: .env files not backed up: no backup key at $BACKUP_KEY"
fi

# 4. Backup database (dump for Bosly; Keep's below)
# The bosly_accord role has peer auth, so this works under cron with
# no password. No "|| true": an empty dump must fail loudly.
pg_dump -d bosly | gzip > "$BACKUP_DIR/bosly-db-$DATE.sql.gz"
DUMP_STATUS=("${PIPESTATUS[@]}")
# pipefail alone is not enough: check pg_dump and gzip each, then test the archive.
if [ "${DUMP_STATUS[0]}" -ne 0 ] || [ "${DUMP_STATUS[1]}" -ne 0 ] || ! gzip -t "$BACKUP_DIR/bosly-db-$DATE.sql.gz"; then
  echo "[$(date)] FAIL: database dump (pg_dump ${DUMP_STATUS[0]}, gzip ${DUMP_STATUS[1]})" >&2
  rm -f "$BACKUP_DIR/bosly-db-$DATE.sql.gz"
  exit 1
fi
if [ ! -s "$BACKUP_DIR/bosly-db-$DATE.sql.gz" ] || [ "$(stat -c%s "$BACKUP_DIR/bosly-db-$DATE.sql.gz")" -lt 1024 ]; then
  echo "[$(date)] FAIL: database dump is empty or under 1 KB" >&2
  exit 1
fi

# 5. Keep's databases (q163): SQLite's own backup, restore-tested, after the
# customer database so a Keep problem never stops that one. A failure stops
# here, loudly, before anything old is deleted.
if ! python3 /home/bosly_accord/bosly-gov/scripts/backup_keep.py; then
  echo "[$(date)] FAIL: Keep backup" >&2
  exit 1
fi

# 6. Keep the last 7 days of backups; Keep's databases 60 days (they are small).
find "$BACKUP_DIR" -type f ! -name 'keep-*.db' -mtime +7 -delete
find "$BACKUP_DIR" -type f -name 'keep-*.db' -mtime +60 -delete

echo "[$(date)] Full backup complete"
ls -lh "$BACKUP_DIR/"
