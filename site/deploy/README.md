# Deploying 10dayads.mikee.ai

Self-hosted nginx on a Linux box. One-time setup, then `deploy.sh` for
each update.

## One-time setup on the server

```bash
# 1. DNS
#    Point A record for 10dayads.mikee.ai at your box.

# 2. Create the deploy user + webroot
sudo useradd -m -s /bin/bash deploy
sudo mkdir -p /var/www/10dayads.mikee.ai
sudo chown deploy:deploy /var/www/10dayads.mikee.ai

# 3. Install nginx + certbot
sudo apt-get update
sudo apt-get install -y nginx certbot python3-certbot-nginx

# 4. Drop the server block
sudo cp nginx.conf /etc/nginx/sites-available/10dayads.mikee.ai
sudo ln -s /etc/nginx/sites-available/10dayads.mikee.ai /etc/nginx/sites-enabled/

# 5. Get the cert (certbot will edit the server block to point at it)
sudo certbot --nginx -d 10dayads.mikee.ai

# 6. Verify nginx config
sudo nginx -t && sudo systemctl reload nginx
```

## Set up your SSH key for the deploy user

On your local box:

```bash
ssh-copy-id deploy@10dayads.mikee.ai
```

Then test:

```bash
ssh deploy@10dayads.mikee.ai 'echo ok'
```

## Allow the deploy user to reload nginx without a password

On the server, run `sudo visudo` and add:

```
deploy ALL=(ALL) NOPASSWD: /usr/sbin/nginx, /bin/systemctl reload nginx
```

(This is what makes `deploy.sh`'s `ssh ... systemctl reload nginx` work
without prompting.)

## Lead-capture endpoint

The landing page POSTs `{email, source, ts}` JSON to whatever URL is
set in `<meta name="capture-endpoint">` (or falls back to `/api/leads`).

Pick one of:

### Option A: third-party service (simplest)

Sign up for Formspree / ConvertKit / EmailOctopus / Mailchimp / Buttondown.
Grab the endpoint URL. Edit `index.html`:

```html
<meta name="capture-endpoint" content="https://formspree.io/f/XXXXX">
```

Remove the `/api/` block from `nginx.conf`.

### Option B: tiny local microservice

Run a small Python service that accepts JSON and appends to a file or
writes to your DB. The nginx config already proxies `/api/` to
`127.0.0.1:8787`. Example skeleton (deploy as a systemd service):

```python
# leads_capture.py — run with: uvicorn leads_capture:app --port 8787
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr
from pathlib import Path
import json, datetime

app = FastAPI()
LOG = Path("/var/log/10dayads/leads.jsonl")
LOG.parent.mkdir(parents=True, exist_ok=True)

class Lead(BaseModel):
    email: EmailStr
    source: str = "10dayads.mikee.ai"
    ts: str | None = None

@app.post("/api/leads")
def capture(lead: Lead):
    rec = lead.model_dump()
    rec.setdefault("ts", datetime.datetime.utcnow().isoformat())
    with LOG.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return {"ok": True}
```

systemd unit:

```ini
# /etc/systemd/system/leads_capture.service
[Unit]
Description=10dayads lead capture
After=network.target

[Service]
User=deploy
WorkingDirectory=/var/www/10dayads.mikee.ai
ExecStart=/usr/bin/uvicorn leads_capture:app --host 127.0.0.1 --port 8787
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now leads_capture
```

## Deploying updates

After the one-time setup, every push is one command from your local
machine:

```bash
cd build/site/deploy
REMOTE=deploy@10dayads.mikee.ai bash deploy.sh
```

It rebuilds the agent zip, rsyncs the whole site (HTML, CSS, JS,
downloads, support cards, course modules), and reloads nginx.

## Smoke-test checklist after deploy

- [ ] `https://10dayads.mikee.ai/` loads, no console errors.
- [ ] Email unlock form: enter a dummy email, verify it triggers the
      download zone.
- [ ] `https://10dayads.mikee.ai/downloads/pmf-agent-latest.zip` returns
      a real zip (check `CHECKSUMS.txt` matches).
- [ ] At least one course module (e.g. `/course/01-the-thesis/`) loads.
- [ ] At least one support card loads.
- [ ] DNS + cert reported by SSL Labs (one-time check) is at least an A.

## Rolling back

`deploy.sh` doesn't snapshot. If you need a rollback:

```bash
# on the server
cd /var/www
sudo cp -r 10dayads.mikee.ai 10dayads.mikee.ai.rollback-$(date +%F)
```

before running deploy. Or version the directory with a symlink:

```bash
sudo ln -sfn /var/www/10dayads.releases/2026-05-17 /var/www/10dayads.mikee.ai
```

and have `deploy.sh` rsync into a new dated dir, then flip the symlink.
Not required for v1; do it once you have traffic.
