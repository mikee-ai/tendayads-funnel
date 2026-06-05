#!/usr/bin/env bash
# Add 10dayads.mikee.ai → http://localhost:8089 to the existing dashboard-
# managed Cloudflare Tunnel, and CNAME the subdomain so traffic flows
# Cloudflare edge → Spark via the tunnel (no router port-forwarding needed).
#
# Requires CLOUDFLARE_API_TOKEN in env. Scopes (zone scoped to mikee.ai):
#   Account → Cloudflare Tunnel → Edit
#   Zone    → DNS               → Edit
# Create at dash.cloudflare.com → My Profile → API Tokens.
#
# Idempotent: re-running upserts the DNS record and replaces our ingress
# rule without disturbing rules for other hostnames.
set -euo pipefail

: "${CLOUDFLARE_API_TOKEN:?Set CLOUDFLARE_API_TOKEN first}"

ACCOUNT_ID="8f6601044146b89997df52e1978538cb"
TUNNEL_ID="28075bbd-ab76-4ec2-8b15-f0c1128b7cf2"
HOSTNAME="10dayads.mikee.ai"
SERVICE="http://localhost:8089"
ZONE_NAME="mikee.ai"

CF() {
  curl -fsS -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
       -H "Content-Type: application/json" "$@"
}

echo "→ Resolving zone id for $ZONE_NAME"
ZONE_ID=$(CF "https://api.cloudflare.com/client/v4/zones?name=${ZONE_NAME}" \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['result'][0]['id'])")
echo "  $ZONE_ID"

CNAME_TARGET="${TUNNEL_ID}.cfargotunnel.com"
echo "→ Target CNAME: $HOSTNAME → $CNAME_TARGET"

echo "→ Upserting proxied CNAME"
EXISTING=$(CF "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records?name=${HOSTNAME}" \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['result']; print(r[0]['id'] if r else '')")
PAYLOAD="{\"type\":\"CNAME\",\"name\":\"${HOSTNAME}\",\"content\":\"${CNAME_TARGET}\",\"proxied\":true,\"ttl\":1}"
if [ -n "$EXISTING" ]; then
  CF -X PUT "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records/${EXISTING}" \
     --data "$PAYLOAD" >/dev/null
  echo "  replaced existing record ($EXISTING)"
else
  CF -X POST "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records" \
     --data "$PAYLOAD" >/dev/null
  echo "  created"
fi

echo "→ Reading current tunnel configuration"
CFG=$(CF "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations")

echo "→ Upserting ingress rule for $HOSTNAME"
NEW_CFG=$(echo "$CFG" | python3 - <<EOF
import json, sys
data = json.load(sys.stdin)
inner = (data.get('result') or {}).get('config') or {}
ingress = inner.get('ingress') or [{'service': 'http_status:404'}]

# Drop any prior rule for this hostname
ingress = [r for r in ingress if r.get('hostname') != "$HOSTNAME"]

# Catch-all rule must be the last entry; pop, append new, then catch-all.
catchall = ingress.pop()
ingress.append({
    "hostname": "$HOSTNAME",
    "service": "$SERVICE",
    "originRequest": {
        "noTLSVerify": False,
        "connectTimeout": "30s",
        "httpHostHeader": "$HOSTNAME"
    },
})
ingress.append(catchall)

inner['ingress'] = ingress
print(json.dumps({'config': inner}))
EOF
)
CF -X PUT "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations" \
   --data "$NEW_CFG" >/dev/null
echo "  tunnel config updated"

echo
echo "✓ Done. Give DNS ~30s, then:"
echo "    curl -I https://${HOSTNAME}/"
