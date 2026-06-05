#!/usr/bin/env bash
# Deploy 10dayads.mikee.ai to a Linux box running nginx.
#
# Usage:
#   bash deploy.sh                       # uses defaults below
#   REMOTE=user@host bash deploy.sh      # override
#
# What it does:
#   1. Rebuilds the agent package (idempotent).
#   2. Rsyncs build/site/ to the remote box.
#   3. Reloads nginx.
#
# Assumes you've already:
#   - Pointed 10dayads.mikee.ai's A record at the box.
#   - Run certbot for the cert.
#   - Dropped deploy/nginx.conf at /etc/nginx/sites-available/
#     and symlinked it into sites-enabled/.
#   - Created /var/www/10dayads.mikee.ai owned by your deploy user.

set -euo pipefail

REMOTE="${REMOTE:-root@10dayads.mikee.ai}"
REMOTE_PATH="${REMOTE_PATH:-/var/www/10dayads.mikee.ai}"

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SITE="$ROOT/site"
PKG_SCRIPT="$ROOT/scripts/package_agent.sh"

if [ ! -f "$SITE/index.html" ]; then
  echo "ERROR: $SITE/index.html missing — wrong root?"
  exit 1
fi

echo "==> Rebuilding the agent download package"
bash "$PKG_SCRIPT"

echo "==> Syncing site to $REMOTE:$REMOTE_PATH"
rsync -avz --delete \
  --exclude '.DS_Store' \
  --exclude 'deploy/' \
  "$SITE/" "$REMOTE:$REMOTE_PATH/"

echo "==> Reloading nginx on remote"
ssh "$REMOTE" "sudo nginx -t && sudo systemctl reload nginx"

echo "==> Deployed. Verify: https://10dayads.mikee.ai/"
