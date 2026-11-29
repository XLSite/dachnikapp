#!/bin/bash
set -euo pipefail
cd /home/dachnikapp/app
source .env
STAMP=$(date +%F_%H-%M)

docker compose exec -T db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" \
  | gzip > "backups/db_${STAMP}.sql.gz"

tar -czf "backups/media_${STAMP}.tar.gz" -C "$SITE_ROOT" media

find backups -type f -mtime +14 -delete