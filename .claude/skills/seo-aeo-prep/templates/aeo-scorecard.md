# AEO scorecard: {{site}}

Score each lever in Phase 1 (before) and Phase 3 (after). 0 = missing, 1 = partly there, 2 = solid. Max 22.
How to do each one: `references/aeo.md`, section "The 11 AI SEO levers".

Copy every lever scored below 2 into `audit-before.md` under `## AEO scorecard` as a `- [ ]` line, so it gets a FIXED / OPEN / SKIP line in `fixes.md` like everything else.

| # | Lever | What 2 looks like | Before | After | Where it's fixed |
|---|---|---|:-:|:-:|---|
| 1 | Query fan-outs | Each core service has passages for the follow-up searches AI runs: reviews, cost, comparisons, awards, "best in [city]" | | | On-site content |
| 2 | Schema | Organization/LocalBusiness + WebSite on home, Service on service pages, FAQPage, `knowsAbout`, valid | | | On-site code |
| 3 | Outbound links (OBLs) | Content pages cite studies, gov data or experts for their claims | | | On-site content |
| 4 | Entity stacking | Same name, description, address, phone, logo on site, Google, LinkedIn, directories; all in `sameAs` | | | Both |
| 5 | Non-branded mentions | Business shows up when AI is asked "best [service] in [place]" with no brand name | | | Result of the rest |
| 6 | Citation seed sites | Present on the sites AI cites for this niche (found in the prompt test) | | | Off-site plan |
| 7 | Semantic content network | Pillar page per main service, cluster pages around it, linked both ways | | | On-site content |
| 8 | Passage optimization | Question headings, answer in the first sentence, each section makes sense alone | | | On-site content |
| 9 | Semantic triples | Key facts stated as plain subject-verb-object sentences ("X offers Y in Z") | | | On-site content |
| 10 | Third-party listicles | Named on other sites' "best [service]" or "top [type] in [city]" lists | | | Off-site plan |
| 11 | Press syndication | Real news (launch, milestone, data) distributed and picked up by outlets | | | Off-site plan |
| | **Total** | | **/22** | **/22** | |

Levers 5, 6, 10 and 11 are off-site and slow. A same-day "after" score won't move much on them. Re-score at 30, 60 and 90 days.

---

## AI visibility test

Run in Phase 1 to get a baseline, and again at 30/60/90 days. Use logged-out or private windows. AI answers vary, so run each prompt twice and count it as a mention only if it shows up both times.

**Prompts (8 to 12).** Mostly non-branded. Pull them from the intake questions and the content plan.
- Non-branded: "best {{service}} in {{city}}", "who should I hire for {{service}} for a {{audience}}", "how much does {{service}} cost in {{city}}", "{{option A}} vs {{option B}} for {{audience}}"
- Branded: "who is {{business}}", "{{business}} reviews", "is {{business}} good for {{service}}"

| Prompt | Engine | Mentioned? | Position | Facts right? | Sources it cited |
|---|---|:-:|:-:|:-:|---|
| | ChatGPT | | | | |
| | Perplexity | | | | |
| | Gemini / AI Overview | | | | |
| | Copilot | | | | |
| | Claude | | | | |

**Mention rate:** {{n}} of {{n}} non-branded prompts. **Branded facts correct:** {{n}} of {{n}}.

**Citation seed sites.** Tally the "sources it cited" column. The domains that show up most are the sites AI trusts in this niche. They go to the top of the off-site plan.

| Domain | Times cited | Client present there? | Action |
|---|:-:|:-:|---|
| | | | |
