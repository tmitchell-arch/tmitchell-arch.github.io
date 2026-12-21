---
name: seo-aeo-prep
description: Prepares a website to rank in Google and get cited by AI answer engines (ChatGPT, Perplexity, Gemini, Google AI Overviews, Copilot, Claude). Audits a live URL or local HTML, fixes titles, meta descriptions, canonicals, headings, alt text, Open Graph, robots.txt, sitemap, llms.txt and JSON-LD schema, rewrites key content so AI can quote it, checks broken links, heavy images, HTTPS and URL slugs, scores the 11 AI SEO levers (query fan-outs, schema, outbound links, entity stacking, non-branded mentions, citation seed sites, content networks, passages, semantic triples, listicles, press syndication), runs an AI visibility test, turns a Search Console query export into a plan for new pages, builds an off-site plan, and hands back a setup checklist for Google Search Console, GA4, Google Business Profile and Bing Webmaster Tools. Use for any SEO, AEO, GEO, "AI search", schema, meta tag, sitemap, Search Console, Analytics, Business Profile, backlink, AI visibility, entity, citation, content plan or "what should I write" request, for the agency site or a client site, on static HTML or Webflow, even if the user just says "make this site rank" or "get this site ready to launch".
---

# SEO + AEO site prep

Goal: every site leaves our hands easy for Google to crawl and rank, and easy for AI engines to understand, trust and quote.

SEO and AEO are mostly the same work. AI engines pull from search indexes (ChatGPT and Copilot lean on Bing, AI Overviews and Gemini on Google). So technical SEO comes first. AEO adds: clear entity facts, schema, quotable answers, and letting AI crawlers in.

## Workflow: audit, then fix, then report

Every job runs all three phases in order, and each phase leaves a file. Don't fix anything before the audit is saved. Don't call the job done until the after-audit is run and the report is written.

Keep the files in `.seo-reports/<domain>/<YYYY-MM-DD>/` in the working directory. The dot folder keeps them off GitHub Pages and out of the audit crawl.

```
.seo-reports/example.com/2026-12-11/
  audit-before.md   phase 1
  aeo-scorecard.md  phase 1 (before) and phase 3 (after), plus the AI visibility test
  fixes.md          phase 2, one line per change
  audit-after.md    phase 3
  compare.md        phase 3
  report.md         phase 3, the client deliverable
```

Run straight through by default. Stop and ask only when a fix needs a fact you don't have, a login, or approval to change copy. Log those as open and keep going with everything else.

---

## Phase 1: Audit

### 1.1 Intake
Fill `templates/intake.md` with the client's facts. Schema and Business Profile need exact facts: legal name, address or service area, phone, hours, services, founders, social profiles, logo URL. Never invent these. Missing facts become open items.

### 1.2 Run the audit
```bash
D=.seo-reports/example.com/$(date +%F); mkdir -p $D
python3 .claude/skills/seo-aeo-prep/scripts/audit.py https://example.com > $D/audit-before.md                  # live site
python3 .claude/skills/seo-aeo-prep/scripts/audit.py path/to/site/ --base https://example.com > $D/audit-before.md   # local HTML
```
It checks site files (robots.txt, sitemap, llms.txt, AI crawler access, HTTP to HTTPS), each page (title, description, canonical, headings, alt text, image dimensions, Open Graph, schema, URL slug), broken links and images, and images over 300 KB. Add `--external` to check links to other sites.

### 1.3 Manual checks the script can't do
Append these to `audit-before.md` under `## Manual checks`, as `- [ ]` lines so they get tracked:
- PageSpeed (pagespeed.web.dev), mobile, home and one service page. Record the score, LCP, INP and CLS.
- Mobile layout at 375 px wide: sideways scroll, tiny text, tap targets too close.
- Schema validity: Rich Results Test on any page that has schema.
- AEO read-through of home, about and service pages (see `references/aeo.md`): does the opener say who, what and where? Are there FAQs? Specific facts or fluff?
- Facts match across the site, Business Profile and LinkedIn (name, address, phone).
- Search Console, GA4, Business Profile, Bing Webmaster Tools: set up or not?

### 1.4 AEO scorecard and AI visibility test
Copy `templates/aeo-scorecard.md` into the report folder. Read `references/aeo.md`, section "The 11 AI SEO levers", then:
- Score each of the 11 levers 0, 1 or 2 in the Before column. The audit's `## AI signals` section covers schema, entity, outbound links, passages and FAQs. Judge the rest by reading the site and searching for the business.
- Run the AI visibility test: 8 to 12 prompts, mostly without the business name, across ChatGPT, Perplexity, Gemini or AI Overviews, Copilot and Claude. If you can't run the engines yourself, write the prompt list and have the user paste the answers back. Log mentions and the sources each engine cites.
- Tally the cited sources into the citation seed site table.
- Add every lever scored below 2 to `audit-before.md` under `## AEO scorecard` as a `- [ ]` line, so it's tracked through fixes and the compare.

### 1.5 Tell the user
Give a short summary: the issue count, the AEO score out of 22, the AI mention rate, the top 5 problems in plain words, and anything you need from them (missing facts, logins, copy approval). Then move on to Phase 2.

---

## Phase 2: Fix

Work through `audit-before.md` top to bottom. For every `- [ ]` item, write one line in `fixes.md`:

```
- FIXED: Home: title shortened to 58 chars ("...")  [index.html]
- OPEN (needs client): LocalBusiness schema missing phone number
- OPEN (needs login): Search Console not verified
- OPEN (needs approval): Home opener rewrite, draft in report
- SKIP: /old-page has noindex on purpose (thank-you page)
```

Every audit item ends up as FIXED, OPEN with a reason, or SKIP with a reason. Nothing gets silently dropped.

### 2.1 Page fixes
Read `references/checklist.md` for the exact rules. The short version:
- Unique `<title>`, 50 to 60 characters, main keyword first, brand last.
- Unique meta description, 140 to 160 characters, written like an answer plus a reason to click.
- One `<h1>`. Headings in order. Phrase key H2s as the questions people ask.
- Self-referencing `<link rel="canonical">` with the absolute URL.
- `<html lang>`, viewport meta, descriptive `alt` on every meaningful image.
- Open Graph and Twitter card tags with a 1200x630 image.
- Descriptive internal links ("our web design services", not "click here").
- No `noindex` on pages that should rank. Prototype and staging pages should have `noindex`.
- Fix every broken link: update the link, or 301 redirect the dead URL to the right page.
- Images: resize to the size they display at, convert to WebP or AVIF, keep under 200 KB (hero under 300 KB). Set `width` and `height`. `loading="lazy"` below the fold, never on the hero.
- Mobile: no sideways scroll at 375 px, tap targets at least 44 px, body text at least 16 px.
- Clean slugs: lowercase, hyphens, short. When you rename a live URL, add a 301 redirect from the old one.
- HTTPS: if http:// doesn't redirect, turn on "force HTTPS" at the host (GitHub Pages: Settings > Pages > Enforce HTTPS; Webflow: SSL is on by default; check the site settings if the audit flags it).

### 2.2 Site files
- `robots.txt` from `templates/robots.txt`. Allow search and AI crawlers, point to the sitemap.
- `sitemap.xml` listing every indexable page with `<lastmod>`.
- `llms.txt` from `templates/llms.txt`. Cheap to add, not a ranking factor. Don't oversell it to clients.
- A real 404 page that returns status 404.

### 2.3 Structured data (JSON-LD)
Use `references/schema.md`. Minimum for every site:
- Home: `Organization` (or `LocalBusiness` / `ProfessionalService` if they serve a local area) + `WebSite`.
- Every page: `BreadcrumbList` if the site has depth.
- Service pages: `Service`. Blog posts: `Article` with a real `author` (`Person`).
- FAQ sections: `FAQPage`. Google only shows FAQ rich results for gov and health sites now, but AI engines still read it. Only mark up FAQs that are visible on the page.
- `sameAs` must list every official profile (LinkedIn, Facebook, Instagram, YouTube, Google Business Profile URL, Crunchbase). This is how AI engines confirm the entity.

Validate with Google's Rich Results Test and validator.schema.org.

### 2.4 AEO content
Read `references/aeo.md`, "The 11 AI SEO levers". These are the on-site ones. On the home, about and each service page:
- Open with a one or two sentence answer to "what is this and who is it for". Name the business, the city or market, and the service in plain words.
- **Semantic triples:** state key facts as plain sentences with the business name as the subject ("[Business] offers [service] for [audience] in [place]"). Match the schema wording.
- **Passages:** question headings, answer in the first sentence, each section readable on its own.
- **Outbound links:** cite 1 to 3 trusted sources (studies, gov data, industry bodies) on each content page.
- **Fan-outs:** check each service page covers reviews or results, cost, comparisons, credentials and "for [audience]". Add sections or FAQs for gaps. Bigger gaps go into the content plan.
- **Content network:** link each service page (pillar) to its related case studies and articles, and those back to it.
- Add a short FAQ block with real questions customers ask. Answer each in 40 to 60 words, first sentence answers it outright.
- Use specific facts: numbers, years, client counts, named results. AI quotes specifics, skips fluff.
- Show who's behind it: names, roles, credentials, photos. That's the E-E-A-T signal.

Change copy only when the user approved copy changes. Otherwise write the drafts into the report and log them as OPEN (needs approval).

### 2.5 Tags from the client
If the user gives you a GA4 measurement ID or a Search Console verification meta tag, install it now.

Commit after each sub-step (2.1, 2.2...) so any fix can be rolled back on its own.

---

## Phase 3: Report

### 3.1 Re-audit and compare
Publish or deploy first if auditing a live site, then:
```bash
python3 .claude/skills/seo-aeo-prep/scripts/audit.py <same target and flags as before> > $D/audit-after.md
python3 .claude/skills/seo-aeo-prep/scripts/compare.py $D/audit-before.md $D/audit-after.md > $D/compare.md
```
Redo the manual checks from 1.3 and add them to `audit-after.md` the same way. Fill the After column of the scorecard and add levers still below 2 under `## AEO scorecard` in `audit-after.md`. Off-site levers (5, 6, 10, 11) won't move the same day; mark them OPEN with the 30/60/90-day re-test date. Anything under "New since the fixes" in `compare.md` is a regression: fix it or explain it before writing the report.

### 3.2 Plans
- **What to write next.** Read `references/content-plan.md`. If the site has 3+ weeks of Search Console data, have the user export queries (Performance > Search results > filter Query by Custom (regex) > Export) and run `scripts/gsc_queries.py export.zip --brand "client name"`. Group into topics, sort by impressions, mark quick wins (position 5 to 20), outline the top 1 to 3 pages. New site: build it from the intake questions.
- **Off-site plan.** Read `references/backlinks.md`. Start from the citation seed sites and listicles found in the AI visibility test, then the tiers: listings, relationships, earned links, AI-specific (seed sites, listicles, press, forums), reclaimed. 10 to 20 targets with a 90-day sequence.
- **Account setup.** Fill the steps from `references/google-setup.md` for whatever isn't set up yet: Search Console, GA4, Business Profile, Bing Webmaster Tools. These need the owner's login.

### 3.3 Write the report
Fill `templates/report.md` and save it as `report.md`. Pull numbers from `compare.md`, fixes from `fixes.md`, and every OPEN line from `fixes.md` into "Still open" with an owner. Write it for the client: plain words, no jargon without a short explanation.

### 3.4 Done check
Only call the job done when all of these are true:
- [ ] `audit-before.md`, `aeo-scorecard.md`, `fixes.md`, `audit-after.md`, `compare.md` and `report.md` all exist.
- [ ] The scorecard has Before and After scores for all 11 levers, and the AI visibility baseline is logged.
- [ ] Every item in `audit-before.md` has a FIXED, OPEN or SKIP line in `fixes.md`.
- [ ] Nothing new in `compare.md` is left unexplained.
- [ ] The report lists every open item with who owns it.

Then give the user the report's summary, the before and after numbers (issues and AEO score), and the path to `report.md`.

## Platform notes

**Static HTML (GitHub Pages, this repo):** edit `<head>` directly. Put JSON-LD in a `<script type="application/ld+json">` in the head. Put robots.txt, sitemap.xml and llms.txt at the site root (the repo root for a user GitHub Pages site).

**Webflow:** use the Webflow MCP tools if connected (`webflow_guide_tool` first). Per page: Page Settings > SEO (title, description) and Open Graph. Schema goes in Page Settings > Custom Code > Inside `<head>`, or in a CMS template with field bindings. Site settings > SEO: set robots.txt, turn on auto-generated sitemap, set the canonical base URL. Site settings > Custom Code for the GA4 tag. llms.txt has to be hosted another way or skipped on Webflow (no root file uploads); a CMS page at `/llms` is a fallback, not the same thing.

**Prototypes and portfolio pages:** these should NOT rank. Add `<meta name="robots" content="noindex">` and leave them out of the sitemap so they don't compete with the real client site.

## Rules
- Never invent business facts, reviews, ratings or awards. `AggregateRating` only with real, on-page reviews.
- Don't keyword-stuff. Write for one person reading.
- Don't block Googlebot or Bingbot, ever. Blocking AI crawlers is the client's call; default to allow and explain the tradeoff.
- Keep changes reversible: one commit per fix step on a branch.
