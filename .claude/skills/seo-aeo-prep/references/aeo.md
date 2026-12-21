# AEO: getting cited by AI search

AEO (answer engine optimization), also called GEO (generative engine optimization), is about showing up when people ask ChatGPT, Perplexity, Gemini, Copilot, Claude or Google AI Overviews a question.

## How AI engines find you
- **Google AI Overviews and Gemini** use Google's index. Normal Google SEO is the price of entry.
- **ChatGPT search and Microsoft Copilot** lean heavily on Bing. Set up Bing Webmaster Tools. Most people skip this.
- **Perplexity** runs its own crawler plus search APIs.
- **Claude** uses its own crawlers and web search.
- All of them favor pages that are crawlable, fast, clearly structured, and backed up by other sites.

If the site isn't indexed, it can't be cited. Fix SEO first.

## Let the crawlers in
Default robots.txt for clients who want AI visibility allows these. Blocking them is a business decision; explain it:

| Bot | Who | Purpose |
|---|---|---|
| Googlebot | Google | Search and AI Overviews. Never block. |
| Bingbot | Microsoft | Bing, Copilot, feeds ChatGPT search. Never block. |
| Google-Extended | Google | Gemini training. Blocking does NOT remove you from AI Overviews. |
| OAI-SearchBot | OpenAI | ChatGPT search results. Allow for visibility. |
| GPTBot | OpenAI | Model training. |
| ChatGPT-User | OpenAI | Fetches a page when a user asks about it. |
| ClaudeBot / Claude-SearchBot / Claude-User | Anthropic | Training / search / user fetch. |
| PerplexityBot / Perplexity-User | Perplexity | Index / user fetch. |
| Applebot-Extended | Apple | Apple Intelligence training. |

A middle path some clients like: block the training bots (GPTBot, ClaudeBot, Google-Extended, CCBot), allow the search and user bots. They still get cited.

Also check the CDN or host. Cloudflare and some hosts block AI bots by default now. Check the bot settings, not just robots.txt.

Most AI crawlers don't run JavaScript. Key content must be in the HTML the server sends. Webflow and static HTML are fine. Client-side-only React apps are not.

## Write content AI can quote
1. **Answer first.** Put a direct one or two sentence answer right under each question heading. Then explain.
2. **Question headings.** Use the words people actually type or say. Pull them from Search Console queries, Google's "People also ask", sales calls, and the client's inbox.
3. **One idea per section.** Short paragraphs, lists, and tables. AI lifts chunks, so each chunk should make sense on its own.
4. **Specifics beat adjectives.** "Built 80+ sites since 2015 for federal agencies, churches and credit unions" gets quoted. "Award-winning innovative solutions" doesn't.
5. **Name the entity.** Say the business name, city and service together in plain text on the home and about pages. "Mitchell Strategies is a branding and web design agency in [city] that..."
6. **Show the people.** Author names, bios, credentials, photos. Date posts and update them.
7. **Original material.** Data, case study numbers, pricing ranges, process steps, opinions. AI cites sources that add something new.
8. **FAQ blocks** on service pages with `FAQPage` schema. 5 to 8 real questions.
9. **Comparison and "best" content.** Honest pages like "Webflow vs WordPress for churches" get pulled into AI answers.

## Build the entity off-site
AI engines trust what other sites agree on.
- Google Business Profile complete and active.
- Same name, address, phone, description on LinkedIn, Facebook, Instagram, Yelp, BBB, Clutch, industry directories.
- `sameAs` in schema linking all of these.
- Reviews on Google and one or two industry sites. Reply to them.
- Mentions on other sites: podcasts, guest posts, local news, partner pages, chamber of commerce. Unlinked mentions still count for AI.
- A Wikipedia or Wikidata entry only if the business is truly notable. Don't force it.

## The 11 AI SEO levers

These are the terms going around in AI SEO circles. Each one below says what it means in plain words, what we do on the site, and what we do off it. Score them with `templates/aeo-scorecard.md`.

### 1. Query fan-outs
**What:** AI doesn't run your question as one search. It splits "best realtor in Austin" into several: "top Austin realtors", "Austin realtor reviews", "realtor awards Austin", "Austin luxury agents", "reddit Austin realtor". It then builds the answer from whatever ranks for those.
**On-site:** For each core service, write out 6 to 10 likely fan-out searches: reviews, cost, comparisons, awards or credentials, specialties, "for [audience]", "near [place]". Make sure the site has a clear passage for each. Usually a mix of service page sections, FAQs, a reviews or results page, and a pricing page.
**Off-site:** The fan-outs that point to other sites (reviews, Reddit, awards) go into the off-site plan.

### 2. Schema optimization
**What:** JSON-LD labels that tell machines exactly what the page and business are.
**On-site:** Everything in `references/schema.md`. For AI, the two most important properties are `sameAs` (proves the entity) and `knowsAbout` (says what it's an expert in). Keep `knowsAbout` to 4 to 8 real topics.

### 3. OBLs (outbound links)
**What:** Links from your pages out to trusted sources. Showing where your facts come from makes the page more credible to people, Google and AI.
**On-site:** On every content page (service pages, guides, blog posts), link 1 to 3 claims to a strong source: a study, government data (BLS, Census, CDC, NCUA, state agencies), an industry body, or a named expert. Link the exact page, not a homepage. Open in the same tab; no need for `nofollow` on sources you trust. Never link to competitors. A short "Sources" list at the end of long guides works well.
**Audit:** The script counts outbound source links per page and flags the site when fewer than half its content pages cite anything.

### 4. Entity stacking
**What:** The same facts about the business on many trusted profiles, so AI sees one consistent entity.
**On-site:** Organization schema with every profile in `sameAs`. An about page that states the core facts plainly.
**Off-site:** Same name, one-line description, address, phone, logo and website on Google Business Profile, LinkedIn, Facebook, Instagram, Apple Business Connect, Bing Places, Yelp, BBB, Crunchbase, and industry directories. Write the one-line description once in the intake and paste it everywhere.

### 5. Non-branded mentions
**What:** Getting named when someone asks a question that doesn't include your name. "Who is the best realtor in Austin?" → your client in the answer. This is the actual goal; the other levers feed it.
**How:** Measure it with the AI visibility test in the scorecard. It moves when levers 1, 4, 6, 10 and 11 are in place. Expect weeks to months, not days.

### 6. Citation seed sites
**What:** The handful of sites AI keeps citing in a niche: a subreddit, an industry blog, a review site, a local news site. Being on them is the shortest path into AI answers.
**How:** Run the AI visibility test and tally the sources each engine cites. The top domains are the seed sites for that client. For each one, decide how to show up: a profile (review sites, directories), a guest post or interview (blogs, podcasts), a pitch (news), or real participation (Reddit, forums). On Reddit and forums, the client posts as themselves, discloses who they are, and actually helps. No fake accounts, no planted reviews.

### 7. Semantic content networks
**What:** Covering a whole topic with a pillar page and supporting cluster pages, all linked together, so the site reads as the authority on it.
**On-site:** One pillar page per main service (e.g. "Church Website Design"). Cluster pages answer the specific questions around it ("church website cost", "best church website platforms", "ADA rules for church sites", case studies). Every cluster links up to the pillar; the pillar links down to every cluster; related clusters link sideways. The content plan builds these from Search Console data and fan-outs.

### 8. Passage optimization
**What:** AI quotes passages, not pages. One passage should equal one complete answer.
**On-site:** Question heading, then the answer in the first sentence, then support. 40 to 80 words for the core answer. Each section should still make sense if it's the only thing someone reads. Avoid "as mentioned above". Tables and short lists for comparisons and steps.

### 9. Semantic triples
**What:** Facts written as subject, verb, object: "Mitchell Strategies offers Webflow web design for churches." Machines store facts this way, so clear triples are easy to extract and repeat.
**On-site:** On home, about and service pages, state the key facts as plain sentences with the full business name as the subject: who they are, what they offer, who they serve, where, since when, and notable results. Avoid burying the business behind "we" and "our" in every key fact. One clear sentence per fact. Match the wording to the schema.

### 10. Third-party listicles
**What:** "Top 5 web design agencies in [city]" and "Best [service] for [audience]" articles on other sites. AI leans on these heavily for "best" questions.
**Off-site:** Search Google and ask AI for "best [service] in [place]" and "top [service] for [audience]". List the articles that come up. For each, check how entries get there: an editorial pick (pitch the author with proof), a review platform's ranking (get reviews there: Clutch, G2, Yelp, Google), or a directory listing (submit). Paid placements exist. Only use them if they're clearly labeled, and tell the client honestly that they're ads.
**On-site:** Honest comparison and "best for" pages on the client's own site are fine. A page that ranks your own business #1 among competitors reads as self-serving and is weak proof, for Google and AI alike.

### 11. Press syndication
**What:** One press release gets republished across many news sites, creating lots of mentions at once.
**Off-site:** Only for real news: a launch, a new location, a milestone, original data, an award. Write it as a real story with the business name, a clear fact-based summary, and a quote. Distribute through a wire service, and pitch local and trade outlets directly. Be honest with clients about what they get: syndicated copies are mostly low-traffic sites with nofollow links, so the value is in entity mentions and the occasional real pickup, not rankings. Skip anyone selling "guaranteed placement on 300 news sites" as an SEO fix. One newsworthy release a quarter beats monthly filler.

## llms.txt
A markdown file at `/llms.txt` that summarizes the site for AI tools. It's a proposed standard. No major engine has said it uses it for ranking. It's ten minutes of work, so add it, but don't sell it to clients as a ranking lever.

## Measure it
- GA4: Reports > Acquisition > Traffic acquisition, filter session source for `chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai`. Or build an "AI referrals" channel group.
- Search Console: AI Overview impressions are counted inside normal Performance data.
- Bing Webmaster Tools: has AI performance reporting for Copilot citations.
- Manual check monthly: ask each engine "best [service] in [city]", "who is [business]", "[business] reviews". Log whether it's mentioned and if the facts are right.
