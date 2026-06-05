# Setup — from zero to first launched campaign

Estimated time: 30–45 min the first time.

## 0. Prerequisites on this Linux box

```bash
sudo apt-get install -y xdotool scrot chromium-browser ffmpeg
```

You also need:
- An Anthropic API key with Claude Sonnet 4.6 access (Computer Use is in
  the Sonnet 4.x family).
- A Meta Business account with an Ads account, a Facebook Page, and a
  verified WhatsApp Business number.
- A Google account with the user-copied versions of Satya's two
  spreadsheets (Ads Tracking + Leads Tracking).
- (Optional) A ChatGPT account if you want the `chatgpt_run` tool.

## 1. Python deps

```bash
cd build/ai_system
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

If you don't have `xdotool`/`scrot`/`chromium-browser`, install them
(Computer Use needs an X display to drive — works on bare Linux desktop
or on a VNC/xpra session).

## 2. Configure credentials

```bash
cp config/settings.example.yaml config/settings.yaml
cp config/accounts.example.yaml config/accounts.yaml
$EDITOR config/accounts.yaml
```

Fill in:
- `anthropic_api_key` (or export `ANTHROPIC_API_KEY` in shell)
- `meta_ad_account_ids` — find them in Meta Ads Manager URL after
  `act_…`
- `meta_page_id` — Facebook Page Settings → Page ID
- `whatsapp_number` — the WhatsApp Business number connected to your
  page (E.164 format, e.g. `+14155551234`)
- `ads_dashboard_sheet_id` — from `https://docs.google.com/spreadsheets/d/<ID>/edit`
- `leads_dashboard_sheet_id` — same

For Google Sheets access, create a service account in Google Cloud
Console, download the JSON key as `config/google_oauth.json`, and share
both sheets with the service account email.

## 3. One-time init: build RAG, create MOAT.md

```bash
python -m src.cli.main init
```

This embeds all 67 extracted docs + however many video transcripts are
ready in `build/transcripts/` and writes the index to
`data/vector_db/kb.sqlite`. Re-run any time new transcripts land — the
sha-based dedupe makes it incremental.

## 4. First-run browser logins (do these once, the cookies stick)

The agent uses a persistent Chromium profile per service. The first
time you run `launch`/`leads`, the browser will open at the login page
— sign in manually, complete 2FA if asked. From then on, the agent
takes over.

```bash
# Pre-warm the Meta profile (optional — you can also just run `launch` and log in then):
chromium --user-data-dir=~/.cache/pmf-agent/chrome-meta https://adsmanager.facebook.com

# Pre-warm WhatsApp Web (scan the QR code from your phone):
chromium --user-data-dir=~/.cache/pmf-agent/chrome-whatsapp https://web.whatsapp.com
```

## 5. PMF Coach — define your offer

```bash
python -m src.cli.main coach
```

The agent asks you one question at a time, applies the Golden Trifecta
filter, runs the pricing math, and writes a complete offer + price
sheet into `data/MOAT.md`. Plan ~30 min for a thorough pass.

## 6. Generate ad creative

```bash
python -m src.cli.main write-ads --n 3 --style talking-head
```

Output: `data/artifacts/ads_draft.md` — 3 complete variants (video
script + captions + primary text + 5 headlines + 3 descriptions +
targeting checklist + policy lint).

## 7. Record your video(s)

The agent doesn't record video. Use Satya's tips from
*Bonus: Tips to Make Your Videos Engaging*:
- 30–90 sec max
- Talking-head smartphone is fine
- Title overlay
- Captions burned in
- Lead with a number/case study in first 3 sec

## 8. Launch a campaign

```bash
python -m src.cli.main launch \
    --creative ./my-video.mp4 \
    --budget 10 \
    --name "Day 1 — Test"
```

A Chromium window opens; you watch Claude click through Ads Manager. In
assist mode (default), it pauses for `y/n` before each mutating step.

## 9. Process leads

```bash
python -m src.cli.main leads --inbox whatsapp
```

The agent reads new WhatsApp Web messages and proposes the
appropriate step (1–6) of Satya's script for each lead. Approve each
reply before it sends (assist mode).

## 10. Daily monitor

```bash
python -m src.cli.main monitor                    # one-shot
python -m src.cli.main monitor --daemon           # loop every 6h
```

Produces today's report with the troubleshooting flowchart verdict per
campaign. In auto mode, pauses obvious losers and bumps obvious winners
within spend cap.

---

## Switching to auto mode

Edit `config/settings.yaml`:

```yaml
mode: auto
spend_cap_daily_usd: 50      # raise carefully
```

Auto mode still escalates: 2FA prompts, policy disapprovals, anything
that touches the page/BM/account.

## Logs + audit

- Every Claude turn → `data/sessions/<agent>-<unix>.jsonl`
- Every Computer-Use screenshot → `data/screenshots/frame_<ms>.png`
- Every launched campaign → `data/artifacts/campaigns/<date>__<name>.json`

If something goes wrong, the screenshots + jsonl give you a complete
replay.
