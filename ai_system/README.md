# 10-Day Ads + PMF AI Operator

An AI agent that runs Satya Jaganathan's `$10/Day Ads System` and `Profit
Multiplier Formula` end-to-end. Built on the Claude Agent SDK with the
Computer Use tool driving a real Chromium session for browser actions.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full design.

## Quick start

```bash
cd build/ai_system
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 1. fill in your secrets
cp config/accounts.example.yaml config/accounts.yaml
$EDITOR config/accounts.yaml          # ANTHROPIC_API_KEY, Meta cookies path, etc.

# 2. build the knowledge index from the transcribed course
python -m src.rag.index --rebuild

# 3. run the PMF worksheet coach (creates MOAT.md = your operator state)
python -m src.cli.main coach

# 4. generate ad creative and copy from MOAT.md
python -m src.cli.main write-ads --n 3

# 5. launch a campaign (opens Chromium, you watch it click)
python -m src.cli.main launch --creative ./video.mp4 --budget 10

# 6. daily monitor + troubleshoot
python -m src.cli.main monitor
```

## Modes

- `assist` (default) — agent prepares everything, you click final Publish.
- `auto` — agent acts within `config/settings.yaml` spend caps.

## Subagents

| Agent                | Tool surface                                          |
|----------------------|-------------------------------------------------------|
| orchestrator         | spawn, kb_search, operator_state                      |
| pmf_coach            | kb_search, kb_lesson, operator_state                  |
| ad_writer            | kb_search, operator_state, chatgpt_run                |
| campaign_launcher    | computer, kb_search, operator_state                   |
| lead_responder       | computer, whatsapp_reply, operator_state              |
| dashboard_analyst    | sheets_read, kb_search, operator_state                |
