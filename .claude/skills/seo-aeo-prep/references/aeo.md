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

## llms.txt
A markdown file at `/llms.txt` that summarizes the site for AI tools. It's a proposed standard. No major engine has said it uses it for ranking. It's ten minutes of work, so add it, but don't sell it to clients as a ranking lever.

## Measure it
- GA4: Reports > Acquisition > Traffic acquisition, filter session source for `chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai`. Or build an "AI referrals" channel group.
- Search Console: AI Overview impressions are counted inside normal Performance data.
- Bing Webmaster Tools: has AI performance reporting for Copilot citations.
- Manual check monthly: ask each engine "best [service] in [city]", "who is [business]", "[business] reviews". Log whether it's mentioned and if the facts are right.
