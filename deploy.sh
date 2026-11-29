#!/bin/bash
set -euo pipefail
cd /home/dachnikapp/app
git pull
docker compose up -d --build
docker compose exec -T web python manage.py migrate --noinput
docker compose exec -T web python manage.py collectstatic --noinput
docker image prune -f
echo "✅ Deploy done"