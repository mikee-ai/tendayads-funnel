# 10-Day Ads + PMF — AI Operator System

## What it does

A locally-run AI agent that executes Satya Jaganathan's `$10/Day Ads System`
**and** her `Profit Multiplier Formula` end-to-end. The agent:

1. **Coaches** the user through the PMF worksheets (packaging, pricing, 5
   profit levers) and produces filled-out worksheets, signature/intro/retainer
   offers, and a price sheet — all derived from the user's specific situation.
2. **Generates** Meta-ad video scripts and ad copy from the PMF outputs
   using Satya's prompts and "high-conversion ad" rules.
3. **Launches** Meta ad campaigns in Ads Manager via browser automation
   that *clicks like a human* — using Claude's Computer Use tool to drive
   a real Chromium session.
4. **Handles incoming leads** in WhatsApp / Instant Forms via Satya's
   5-step qualification script, tags them hot/warm/cold, schedules follow-up.
5. **Reads the Ads tracking dashboard** every morning, runs the
   troubleshooting flowcharts (CPM > $30? CTR < 0.5%? CPC > $4? budget not
   spending?), and either auto-fixes (in assist mode → suggests; in auto
   mode → applies) or pages the user.
6. **Answers questions** about the course from a verbatim transcript +
   document RAG index.

## Why this shape

- **Claude Agent SDK** (`@anthropic-ai/claude-agent-sdk` or
  `anthropic` Python SDK with the agent loop) is the orchestrator. It
  owns the system prompt that encodes Satya's voice and operating
  doctrine.
- **Computer Use** (`computer_20250124` tool on Claude Sonnet/Opus 4.x)
  is the *browser body*. Vision-based clicking survives Meta's frequent
  Ads Manager UI shuffles in a way DOM selectors can't.
- **Subagents** (separate Claude conversations spawned via the SDK) own
  bounded slices of work so the orchestrator's context stays clean:
  - `pmf-coach` — runs the PMF worksheets, writes packages/pricing
  - `ad-writer` — generates scripts + ad copy per Satya's prompts
  - `campaign-launcher` — Computer-Use Meta Ads Manager flow
  - `lead-responder` — WhatsApp + Instant-Form lead triage
  - `dashboard-analyst` — daily report + troubleshooting flowcharts
- **Local RAG** over `build/transcripts/*.txt` + `build/extracted/*.md`
  via a SQLite-backed `sqlite-vec` index, embedded locally with
  `sentence-transformers/all-MiniLM-L6-v2` (CPU is fine for 100 docs).
  No outside vendor needed for the brain.
- **Operator file** (`MOAT.md`) — the user's filled-out PMF state
  (offer, prices, niche, target client) — is the agent's source of
  ground truth and is read on every run.

## Module layout

```
ai_system/
  src/
    agents/             one file per subagent, each exports get_agent_definition()
      orchestrator.py
      pmf_coach.py
      ad_writer.py
      campaign_launcher.py
      lead_responder.py
      dashboard_analyst.py
    tools/              @tool-decorated python functions exposed to the SDK
      kb_search.py      RAG over transcripts + docs
      kb_lesson.py      fetch a specific lesson verbatim
      operator_state.py read/write MOAT.md
      chatgpt_run.py    drive ChatGPT in a separate browser session
      sheets_read.py    read the user's Google-Sheet ads dashboard via gspread
      whatsapp_reply.py post a message to a WhatsApp Web session (Computer Use)
    browser/
      session.py        manages a persistent Chromium profile (Playwright + xdotool)
      computer_use.py   Anthropic Computer Use tool implementation backed by xdotool
      vision.py         pre-/post-screenshot helpers (crop, downscale, mask)
      anti_detection.py user-agent rotation, viewport jitter, human-like cadence
    rag/
      index.py          build/update SQLite-vec index from build/extracted + build/transcripts
      query.py          top-k retrieval with module-tag filtering
    knowledge/
      satya_doctrine.md condensed, hand-curated rules distilled from the corpus
      playbooks/        one md per executable procedure (campaign-setup, lead-triage, …)
    prompts/
      orchestrator.system.md
      ad_writer.system.md
      …
    cli/
      main.py           `pmf run`, `pmf coach`, `pmf launch`, `pmf monitor`, `pmf chat`
  data/
    vector_db/          SQLite + sqlite-vec
    sessions/           persistent Claude conversation transcripts
    artifacts/          generated scripts, ad copy, proposals, completed worksheets
    screenshots/        Computer-Use captures, kept for audit
  config/
    accounts.yaml       Meta, ChatGPT, WhatsApp, Sheets credentials path
    settings.yaml       run mode (assist|auto), spend caps, alert thresholds
```

## The Computer-Use browser loop

The campaign-launcher subagent runs in this loop, mirroring the
Anthropic Computer Use reference implementation:

```
state = { browser: chromium-profile, screenshot: None }
prompt = build_launcher_prompt(operator_state, ad_creative, target_audience)

while True:
    msg = claude.messages.create(
        model="claude-sonnet-4-6",
        tools=[computer_20250124, kb_search, operator_state, ...],
        system=load("prompts/campaign_launcher.system.md"),
        messages=conversation,
        betas=["computer-use-2025-01-24"],
    )
    if msg.stop_reason == "end_turn":
        break
    for block in msg.content:
        if block.type == "tool_use" and block.name == "computer":
            result = run_computer_action(block.input)   # screenshot, click, type, key
            conversation.append(tool_result_block(block.id, result))
        elif block.type == "tool_use":
            conversation.append(tool_result_block(block.id, call_local_tool(block)))
```

The browser is a **real Chromium with the user's logged-in Meta cookies**
(loaded from a persistent profile dir). Computer Use takes screenshots,
sends them to Claude with vision, gets back coordinates, and dispatches
xdotool mouse/keyboard events on the host display. This is genuinely
indistinguishable from a human at the OS event layer — Meta's anti-bot
fingerprinting catches DOM automation (Playwright leaks
`navigator.webdriver`, etc.) but not a real X session.

Anti-detection layer on top:
- Persistent profile dir per Meta account (cookies, IndexedDB)
- xdotool typing cadence randomized 60-220 ms per keystroke
- Mouse paths use Bezier curves with overshoot (not straight lines)
- Random 400-1200 ms dwell between actions
- Page screenshots downscaled to ≤1280px before sending to Claude
  (cheaper + matches the trained Computer Use distribution)

## RAG / knowledge brain

- Index built from `build/extracted/*.md` (67 docs) +
  `build/transcripts/*.txt` (24 transcripts, verbatim Whisper output).
- Chunks: 512 tokens, 64 overlap, with module/lesson tags from the
  filename slugs.
- Hand-curated `knowledge/satya_doctrine.md` distills the
  non-negotiable rules (CPM benchmarks, ad-copy keyword requirements,
  do/don't list, the 4-step PRODUCTIZED process, the 5 Profit Levers,
  the 6-step lead-handling script). This is *always* in the system
  prompt; RAG is for everything else.

## Modes

- `assist` — agent prepares everything (creative, copy, target audience,
  campaign config) and presents a single "review & launch" panel. User
  clicks the final Publish. Default.
- `auto` — agent launches campaigns within configured spend caps,
  monitors dashboard, applies the troubleshooting flowchart fixes
  itself, and only escalates on policy disapprovals / unusual spend.
  Requires explicit per-account opt-in in `config/accounts.yaml`.

## CLI surface

```
pmf init                          # one-time: load creds, build RAG, create MOAT.md
pmf coach                         # interactive PMF worksheet walkthrough → fills MOAT.md
pmf write-ads --n 3               # generate 3 video scripts + 3 ad-copy variants
pmf launch --creative ./video.mp4 # launch a campaign (Computer Use)
pmf monitor                       # one-shot dashboard read + troubleshoot report
pmf monitor --daemon              # loop every morning + alert on Slack/email
pmf chat                          # free-form chat with the knowledge brain
pmf leads --inbox whatsapp        # process new WhatsApp leads via Satya's script
```

## Safety + boundaries

- Every Computer-Use action that *mutates* something (clicking
  Publish, sending a WhatsApp reply, raising a daily budget) requires
  the agent to first state its intent in plain text. In `assist` mode
  it then pauses for `y/n`. In `auto` mode it logs to
  `data/sessions/<date>.jsonl` and proceeds.
- Hard spend cap pulled from `config/settings.yaml` is enforced
  *before* the campaign-launcher tool is allowed to set a daily budget;
  any attempt above cap returns a tool error.
- Meta Ads policy guardrails (no personal attributes, no before/after,
  no medical claims, no ALL-CAPS) are enforced in `ad_writer` as a
  post-generation lint pass before any copy reaches the launcher.
- All sessions logged with screenshots → reproducible audit trail.
