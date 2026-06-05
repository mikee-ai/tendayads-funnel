---
subject: "The troubleshooting ladder (CPM, CTR, CPC, CPL — in that order)"
preview: "Day 28 of 30. When something's actually broken, here's how to find it without chasing the wrong fix."
---

Today the operator's manual for every common ad failure mode. There are exactly four health metrics on a freelancer Meta campaign — CPM, CTR, CPC, CPL — and almost every problem you'll ever see is one of them out of range. The fix depends on which one. The order matters. Diagnosing them out of sequence is how freelancers chase the wrong fix for two weeks while their campaign quietly bleeds money.

The rule: <strong>climb the ladder top to bottom. Fix one rung at a time. Don't move down until the rung above is green.</strong>

<strong>Rung 1: CPM ($7–$30 healthy).</strong>

If CPM is out of range — above $30 — every other metric is unreliable until you fix it. High CPM means you're paying too much for impressions, which compounds into expensive clicks, expensive conversations, expensive everything. The campaign can be perfectly designed and still lose money if CPM is broken.

What causes high CPM:

<em>Cause 1: audience too narrow.</em> Most common. You've stacked interest layers, narrowed the location to a single city, or excluded too many people. Each narrowing raises the auction price because Meta has fewer eligible impressions to serve.

<em>Fix 1:</em> remove interest layers. Use open targeting (no interests at all). If you have location set to a single city, expand to the country. If you have age set to a 5-year window, expand to 15 years.

<em>Cause 2: expensive country.</em> Tier-1 countries (US, UK, AU, CA, DE, FR, NL) have high CPMs because every advertiser wants those audiences. CPM in tier-1 with open targeting is naturally $20–$45.

<em>Fix 2:</em> if your offer can be delivered to tier-2 markets, add them. If not, accept the higher CPM and read CTR with the tier-1 baseline in mind.

<em>Cause 3: ad-set-level exclusions.</em> You've excluded so many audiences that the remaining pool is small and contested.

<em>Fix 3:</em> remove exclusions unless you have a specific reason (e.g. excluding past converters).

Don't move to CTR diagnosis until CPM is in range. If CPM is $80 and your CTR looks bad, you can't tell if CTR is actually bad — it might be fine for the right audience, but your CPM is forcing the wrong audience.

<strong>Rung 2: CTR (0.5%–2% healthy).</strong>

CTR is the diagnostic for creative quality. Healthy CPM + low CTR means the right people are seeing your ad and not clicking, which is purely a creative problem.

What causes low CTR:

<em>Cause 1: weak first 3 seconds.</em> The hook isn't stopping scroll. The viewer's thumb keeps moving before any of your message lands.

<em>Fix 1:</em> rewrite the open using one or two of the five scroll-stoppers from day 17. Specifically: lead with a number, a category callout, a contrarian statement, a visible artifact, or a recognition question. Re-record the first 10 seconds of the video; you can leave the rest.

<em>Cause 2: missing title overlay.</em> No persistent text on screen calling out who the ad is for. The category cue isn't doing its job in the silent feed view.

<em>Fix 2:</em> add a 4–6 word overlay across the top third of the frame, persistent the entire video duration. White text on a 50%-opacity black bar.

<em>Cause 3: captions not burned in.</em> Auto-captions are inconsistent across placements; if your script is invisible to sound-off viewers (80% of feed), CTR drops.

<em>Fix 3:</em> burn captions into the video file using CapCut or Descript.

<em>Cause 4: weak primary-text first line.</em> The line under the video, especially the first one before "See more" cuts off, isn't earning attention.

<em>Fix 4:</em> rewrite primary text so the first line is a hook in its own right (mirrors the video's opening hook).

Don't move to CPC diagnosis until CTR is in range. Click rate is what drives click cost; fix the creative before worrying about cost-per-click downstream.

<strong>Rung 3: CPC ($0.50–$4 healthy).</strong>

CPC is a derived metric: CPM ÷ (CTR × 10). If CPM and CTR are both healthy and CPC is still high, the most common explanation is auction competition for high-CTR placements (Reels and Stories tend to cost more than Feed). This is rarely worth fixing directly; the algorithm will optimize toward the better cost-per-result placements over a week or two.

If CPC is out of range despite healthy CPM and CTR for more than 7 days:

<em>Cause:</em> measurement noise on a small sample. With $10/day spend, daily click counts are small enough that CPC can fluctuate widely without anything being wrong.

<em>Fix:</em> read CPC on a 7-day rolling average, not a daily reading. Daily CPC is noise; weekly CPC is signal.

Almost no campaigns need a direct CPC intervention. Move to CPL.

<strong>Rung 4: CPL (≤ 10% of new-client revenue, healthy).</strong>

CPL is the metric that pays your bills. If CPM, CTR, and CPC are all healthy but CPL is bad, the failure is happening between the click and the conversation — the click landed on WhatsApp but the conversation never started.

What causes high CPL with healthy upstream metrics:

<em>Cause 1: WhatsApp pre-fill missing or generic.</em> The viewer tapped "Send Message," landed in a WhatsApp window with no pre-filled text, and didn't know what to say. They bounced.

<em>Fix 1:</em> set the pre-fill to something specific: "Hi! I saw your ad about [offer]..." This single change typically lifts conversation-from-click by 2–4×.

<em>Cause 2: vague CTA in the video.</em> The viewer reached the end of the video and the CTA was "click below" or "let me know if you're interested." No specific instruction. They didn't click through.

<em>Fix 2:</em> use a specific instruction: "DM me the word [WORD] on WhatsApp." Specific instructions get followed; vague ones get scrolled past.

<em>Cause 3: offer is unclear at the end of the video.</em> The viewer reached the CTA without understanding what you were offering. They couldn't picture what they'd be asking about if they messaged.

<em>Fix 3:</em> end the video with one sentence that names the offer in plain terms. "If you've got a [niche] and want a [signature outcome], DM me [WORD] on WhatsApp."

<strong>The "campaign isn't spending at all" sub-ladder.</strong>

Separate diagnosis. If your campaign is live but daily spend is under $1 for more than 24 hours, the issue is almost always one of:

1. Ad not approved (check Status column — should say "Active," not "In Review")
2. Account daily-spend limit reached (Billing → Account Spending Limit)
3. Audience too narrow (open targeting fixes 95% of these)
4. Conversion event not firing (WhatsApp number not verified in Business Manager)
5. >3 ads in one ad set (collapses delivery; reduce to 3)
6. Stale ad ID (rare; duplicate the ad set with a minor rename as a last resort)

Walk through these in order. Don't move to creative or audience changes until you've confirmed the campaign is technically able to spend.

<strong>The decision rule for the dashboard read.</strong>

Every morning, 5 minutes:

<pre>1. Did the campaign spend yesterday? If no, run the spending sub-ladder.
2. CPM in $7–$30? If no, audience problem (fix this week, not today).
3. CTR ≥ 0.5%? If no, creative problem (fix in Friday's revision block).
4. CPL ≤ 10% of new-client revenue? If no, funnel problem (fix today).
5. Everything green? Note the day. Don't edit anything. Close the dashboard.</pre>

The hardest part of running ads competently is doing nothing when the dashboard is green. Every freelancer has the urge to "improve" a working campaign. Resist it. Working campaigns scale themselves through compounding spend; broken campaigns get fixed via this ladder. Don't intervene in the working ones.

Tomorrow: what running this system <em>feels like</em> when you've been doing it for a quarter. The calm operator. The 10-day loop in steady state. The version of your business you're building toward.

Tonight's action: print or save the ladder above and the spending sub-ladder. Stick them next to the index card from yesterday with the four legal scaling moves. The two cards together are the entire operator's manual for the system you're now running.

The agent's <code>pmf monitor</code> runs the entire ladder in 5 seconds, identifies which rung is failing if any, and tells you the specific fix. In auto mode within your spend cap, it can apply the simpler fixes (e.g. pause an obvious losing creative) and email you. <a href="https://10dayads.mikee.ai/#download">Download the agent</a> if you haven't.

Full lesson: <a href="https://10dayads.mikee.ai/course/09-read-the-numbers/">Module 09 — Read your numbers</a>.

Tomorrow: the calm operator. The 10-day loop in steady state. What month 6 of running this looks like.
