---
subject: "The campaign that wouldn't spend (and what it taught me)"
preview: "Day 21 of 30. Opening Arc 5 — launch + leads. Why the wrong campaign objective will quietly bankrupt your patience."
---

Welcome to Arc 5. Today we click Publish.

Before we do, I want to tell you about a campaign that wouldn't spend, because the story makes the structural decisions we're about to make non-negotiable. Composite again — call him Carlos. Brand designer turned packaging specialist for craft food brands at $500K–$5M ARR. Three years in the niche. Offer locked at a $6,800 packaging-refresh sprint with a $1,400/month maintenance retainer. Videos recorded. Scripts polished. Lavalier mic purchased.

Carlos launches his first campaign on a Tuesday morning. $10/day budget. Three creative variants. He hits Publish and closes the laptop.

Wednesday morning he opens Ads Manager and the campaign has spent $1.47.

He refreshes. The number doesn't change. He thinks something is broken. He checks the campaign status. "Active." He checks the ad set status. "Active." He checks each ad. "Active." Everything is active. The budget is set. The payment method works (he tested it). The audience exists. Nothing is "broken." It just isn't spending.

He goes to bed Wednesday assuming Thursday will be different. Thursday morning: $4.18 spent. He starts tweaking. He changes the audience from open targeting to a stack of three interest groups. He raises the budget from $10 to $25 to see if that "frees up" the algorithm. He pauses two creatives because he reads on a marketing forum that "more than one creative confuses Meta in the first 48 hours." He hits save.

Friday morning: $7.40 spent over three days. He opens a support ticket with Meta. He posts in two marketing forums. By Saturday he's convinced paid ads are a scam and starts drafting a LinkedIn post about how Meta Ads are designed to extract money from small businesses without delivering value.

Here's what was actually happening, in technical order, in Carlos's campaign.

<strong>Layer 1: the objective was wrong.</strong>

Carlos selected the "Traffic" objective when creating the campaign. Traffic optimizes for link clicks, which is fine if your goal is people landing on a page. It is wrong if your goal is people starting WhatsApp conversations, which is what Carlos actually wanted. Meta's algorithm under Traffic was happy to serve impressions and even clicks, but it was not optimizing for the conversion event Carlos cared about, so the people getting served the ad were people likely to click links, not people likely to send messages. That's a very different cohort.

The right objective for the freelancer-to-WhatsApp playbook is <strong>Engagement</strong>, with the conversion location set to WhatsApp. (In Meta's current UI, this is sometimes labeled "Messages" depending on which interface version you're seeing.) Engagement-with-WhatsApp-conversion tells Meta: "find me people likely to start a message thread with this business." The algorithm now optimizes for the right behavior. The campaign starts spending normally because the auction is targeting a real, dense conversion pool instead of a vague clicking pool.

This single setting fix would have moved Carlos's campaign from $1.47/day to $9–$11/day inside of 24 hours.

<strong>Layer 2: the conversion event wasn't verified.</strong>

Even after selecting Engagement-WhatsApp, the campaign still needs the WhatsApp number connected to Business Manager and the conversion event verified. If Meta can't see message events firing on your WhatsApp number, the optimization stalls. Carlos had his WhatsApp number entered in the ad set, but his Business Manager didn't have the number actually verified — there's a separate verification flow you have to complete once for the number to be trusted.

The agent's <code>pmf launch</code> command checks this verification status before letting the campaign go live. The manual version is: Business Manager → WhatsApp Accounts → verify the number is showing "Active" and has been authorized for ad placement.

<strong>Layer 3: he panicked-edited too early.</strong>

The biggest mistake Carlos made wasn't the wrong objective; it was the Wednesday tweak. By Thursday morning, the campaign had been live for less than 24 hours. The Meta algorithm's "learning phase" is designed to run for 50 conversion events or 7 days, whichever comes first. During the learning phase, performance is noisy and not predictive. Edits during the learning phase reset the learning phase. Carlos's Wednesday tweak essentially threw away the 18 hours of signal Meta had already built and restarted the clock.

He did this every day for three days. Each day, the learning reset. By Saturday, the campaign had effectively been "in its first 24 hours" for the entire week, because Carlos kept restarting it. No learning ever consolidated. No optimization ever happened. The $7.40 of total spend was the algorithm being maximally cautious because it had no idea what to do.

<strong>The structural fix.</strong>

Three rules, non-negotiable, for the first 72 hours of any Meta campaign:

<em>Rule 1: don't open Ads Manager.</em> Set the campaign live on Monday. Don't look at it until Thursday. Yes, really. If something is materially wrong, you'll get an email notification. Otherwise, looking at the dashboard hourly in the first 72 hours produces only anxiety and panic-edits.

<em>Rule 2: don't edit anything.</em> No creative changes, no audience tweaks, no budget changes >15%, no pausing ads, no nothing. Three days, hands off. The campaign needs to consolidate enough signal for the algorithm to learn who to target. Editing in this window is like restarting the oven every fifteen minutes and wondering why the bread isn't rising.

<em>Rule 3: respond to every WhatsApp message within an hour.</em> This is the one operational thing you do during the 72-hour hold. Response speed is a signal Meta uses to decide whether your business is real. Fast replies → Meta serves more of the right people → cheaper conversations. Slow replies → Meta lowers your delivery quality → more expensive conversations. The single highest-leverage thing you can do during launch week is have your phone on you and reply within 60 minutes to every DM, even if the DM is "hi" and nothing else.

<strong>The settings that matter for Tuesday's launch.</strong>

If you record videos this weekend and want to launch Monday or Tuesday, here are the settings to use. The agent's <code>pmf launch</code> command sets all of these by default; this is the manual version for your own override:

<pre>OBJECTIVE              Engagement (sometimes labeled "Messages")
CONVERSION LOCATION    WhatsApp
DAILY BUDGET           $10/day
CAMPAIGN LIFETIME CAP  $100 (safety net; 10× your daily for a 10-day run)
START DATE             Tomorrow 12:00 AM local time
END DATE               None (no scheduled end — you'll pause manually)

AUDIENCE
  Locations           Your tier-1 country/countries
  Age                 28–55 (or your niche's plausible range)
  Languages           English (or your campaign language)
  Detailed targeting  EMPTY (no interests, no behaviors)
  Custom audiences    EMPTY
  Lookalikes          EMPTY

PLACEMENTS             Advantage+ (Meta auto-places across Feed/Reels/Stories)

CREATIVE
  Format              Single Video, 9:16 or 1:1
  Three videos        Loaded as three separate ads in one ad set
  Primary text        Pasted from your write-ads output
  Headline            One of the five from your write-ads output
  Description         One of the three from your write-ads output

CTA BUTTON             Send Message
WHATSAPP NUMBER        Your verified business WhatsApp number
WHATSAPP PRE-FILL      "Hi! I saw your ad about [your offer] and I'd love to learn more."</pre>

That's the entire setup. Anything more than this is over-engineering. Anything less is the Carlos failure mode.

Tomorrow we walk through what happens after the first WhatsApp message arrives. The 6-step qualification script that turns "hi" into a booked discovery call without selling in chat. This is where most freelancers fumble even good leads — they treat WhatsApp as a sales channel instead of a qualification channel — so we'll be specific about the words.

Tonight's action: walk through the eight settings above. For each one, write down whether you have it in place or whether it's still missing. Business Manager verified, Page linked, Instagram linked, WhatsApp number verified, payment method real, three videos recorded, scripts polished, pre-fill message written. By Sunday night, every checkbox should be green. Monday is launch day.

The agent's <code>pmf launch --creative ./video.mp4 --budget 10</code> takes your <code>MOAT.md</code> niche + offer, your three video files, and the locked settings above, and opens a real Chromium with your saved Meta session to click through the entire setup. It pauses before clicking Publish so you can sanity-check the review screen. <a href="https://10dayads.mikee.ai/#download">Download the agent</a> if you haven't.

Full lesson: <a href="https://10dayads.mikee.ai/course/07-launch-the-campaign/">Module 07 — Launch the campaign</a>.

Tomorrow: the 6-step WhatsApp script. The first reply, the qualifier, the hook, the invite, the call, the tag.
