---
name: seo-aeo-prep
description: Prepares a website to rank in Google and get cited by AI answer engines (ChatGPT, Perplexity, Gemini, Google AI Overviews, Copilot, Claude). Audits a live URL or local HTML, fixes titles, meta descriptions, canonicals, headings, alt text, Open Graph, robots.txt, sitemap, llms.txt and JSON-LD schema, rewrites key content so AI can quote it, checks broken links, heavy images, HTTPS and URL slugs, turns a Search Console query export into a plan for new pages, builds a backlink plan, and hands back a setup checklist for Google Search Console, GA4, Google Business Profile and Bing Webmaster Tools. Use for any SEO, AEO, GEO, "AI search", schema, meta tag, sitemap, Search Console, Analytics, Business Profile, backlink, content plan or "what should I write" request, for the agency site or a client site, on static HTML or Webflow, even if the user just says "make this site rank" or "get this site ready to launch".
---

# SEO + AEO site prep

Goal: every site leaves our hands easy for Google to crawl and rank, and easy for AI engines to understand, trust and quote.

SEO and AEO are mostly the same work. AI engines pull from search indexes (ChatGPT and Copilot lean on Bing, AI Overviews and Gemini on Google). So technical SEO comes first. AEO adds: clear entity facts, schema, quotable answers, and letting AI crawlers in.

## Workflow

Run these in order. Don't skip the audit.

### 1. Intake
Fill `templates/intake.md` with the client before touching code. Schema and Business Profile need exact facts: legal name, address or service area, phone, hours, services, founders, social profiles, logo URL. Never invent these. If a fact is missing, leave a `TODO:` and list it in the final report.

### 2. Audit
```bash
python3 .claude/skills/seo-aeo-prep/scripts/audit.py https://example.com            # live site, crawls up to 25 pages
python3 .claude/skills/seo-aeo-prep/scripts/audit.py path/to/site/ --base https://example.com   # local HTML
```
It prints a markdown report: site-level files (robots.txt, sitemap, llms.txt, AI crawler access, HTTP to HTTPS redirect), per-page issues (tags, headings, alt text, image dimensions, URL slugs), broken links and images, and images over 300 KB. Add `--external` to also check links to other sites. Save it as `seo-audit-before.md` next to the site.

Also run pagespeed.web.dev on the home page and one service page, mobile. The script can't measure Core Web Vitals or how the layout looks on a phone.

### 3. Fix on-page basics (every page)
Read `references/checklist.md` for the exact rules. The short version:
- Unique `<title>`, 50 to 60 characters, main keyword first, brand last.
- Unique meta description, 140 to 160 characters, written like an answer plus a reason to click.
- One `<h1>`. Headings in order. Phrase key H2s as the questions people ask.
- Self-referencing `<link rel="canonical">` with the absolute URL.
- `<html lang>`, viewport meta, descriptive `alt` on every meaningful image.
- Open Graph and Twitter card tags with a 1200x630 image.
- Descriptive internal links ("our web design services", not "click here").
- No `noindex` on pages that should rank. Prototype and staging pages should have `noindex`.
- Fix every broken link from the audit: update the link, or 301 redirect the dead URL to the right page.
- Images: resize to the size they display at, convert to WebP or AVIF, keep under 200 KB (hero under 300 KB). Set `width` and `height`. `loading="lazy"` below the fold, never on the hero.
- Mobile: check at 375 px wide. No sideways scroll, tap targets at least 44 px, body text at least 16 px.
- Clean slugs: lowercase, hyphens, short. When you rename a live URL, add a 301 redirect from the old one.
- HTTPS: if http:// doesn't redirect, turn on "force HTTPS" at the host (GitHub Pages: Settings > Pages > Enforce HTTPS; Webflow: SSL is on by default; check the site settings if the audit flags it).

### 4. Site-level files
- `robots.txt` from `templates/robots.txt`. Allow search and AI crawlers, point to the sitemap.
- `sitemap.xml` listing every indexable page with `<lastmod>`.
- `llms.txt` from `templates/llms.txt`. Cheap to add, not a ranking factor. Don't oversell it to clients.
- A real 404 page that returns status 404.

### 5. Structured data (JSON-LD)
Use `references/schema.md`. Minimum for every site:
- Home: `Organization` (or `LocalBusiness` / `ProfessionalService` if they serve a local area) + `WebSite`.
- Every page: `BreadcrumbList` if the site has depth.
- Service pages: `Service`. Blog posts: `Article` with a real `author` (`Person`).
- FAQ sections: `FAQPage`. Google only shows FAQ rich results for gov and health sites now, but AI engines still read it. Only mark up FAQs that are visible on the page.
- `sameAs` must list every official profile (LinkedIn, Facebook, Instagram, YouTube, Google Business Profile URL, Crunchbase). This is how AI engines confirm the entity.

Validate with Google's Rich Results Test and validator.schema.org before calling it done.

### 6. AEO content pass
Read `references/aeo.md`. On the home, about and each service page:
- Open with a one or two sentence answer to "what is this and who is it for". Name the business, the city or market, and the service in plain words.
- Add a short FAQ block with real questions customers ask. Answer each in 40 to 60 words, first sentence answers it outright.
- Use specific facts: numbers, years, client counts, named results. AI quotes specifics, skips fluff.
- Keep facts identical across the site, Google Business Profile, LinkedIn and directories. Mismatched names, addresses or phone numbers break trust for both Google and AI.
- Show who's behind it: an about page with names, roles, credentials, photos. That's the E-E-A-T signal.

Edit copy only when the user asked for copy changes. Otherwise list suggested rewrites in the report.

### 7. Content plan: what to write next
Read `references/content-plan.md`. If the site has 3+ weeks of Search Console data, have the user export queries (Performance > Search results > filter Query by Custom (regex) > Export) and run:
```bash
python3 .claude/skills/seo-aeo-prep/scripts/gsc_queries.py export.zip --brand "client name"
```
Group the queries into topics, sort by impressions, mark quick wins (position 5 to 20), and outline the top 1 to 3 pages. New site with no data: build the same plan from the intake questions instead.

### 8. Backlink plan
Read `references/backlinks.md`. Build a 10 to 20 target list for this client in four tiers (listings, relationships, earned, reclaimed) with a 90-day sequence. Only list targets with a real reason to link.

### 9. Account setup hand-off
These need the owner's Google login, so you can't do them. Generate the steps from `references/google-setup.md` with the client's details filled in:
- Google Search Console (verify by DNS, submit sitemap).
- GA4 (install tag, mark key events like form submits).
- Google Business Profile (if they have a location or service area).
- Bing Webmaster Tools (import from Search Console; this feeds ChatGPT search and Copilot).

If the user gives you a GA4 measurement ID or a Search Console verification meta tag, install it.

### 10. Report
Re-run the audit, save `seo-audit-after.md`, and give the user:
- What you changed, by file.
- What's still open and why (missing facts, needs a login, needs copy approval).
- The content plan (step 7) and backlink plan (step 8).
- The hand-off checklist from step 9.
- How to check progress in 2 to 4 weeks: Search Console coverage and queries, GA4 traffic from AI referrers (chatgpt.com, perplexity.ai, copilot.microsoft.com, gemini.google.com), and asking the AI engines directly about the business.

## Platform notes

**Static HTML (GitHub Pages, this repo):** edit `<head>` directly. Put JSON-LD in a `<script type="application/ld+json">` in the head. Put robots.txt, sitemap.xml and llms.txt at the site root (the repo root for a user GitHub Pages site).

**Webflow:** use the Webflow MCP tools if connected (`webflow_guide_tool` first). Per page: Page Settings > SEO (title, description) and Open Graph. Schema goes in Page Settings > Custom Code > Inside `<head>`, or in a CMS template with field bindings. Site settings > SEO: set robots.txt, turn on auto-generated sitemap, set the canonical base URL. Site settings > Custom Code for the GA4 tag. llms.txt has to be hosted another way or skipped on Webflow (no root file uploads); a CMS page at `/llms` is a fallback, not the same thing.

**Prototypes and portfolio pages:** these should NOT rank. Add `<meta name="robots" content="noindex">` and leave them out of the sitemap so they don't compete with the real client site.

## Rules
- Never invent business facts, reviews, ratings or awards. `AggregateRating` only with real, on-page reviews.
- Don't keyword-stuff. Write for one person reading.
- Don't block Googlebot or Bingbot, ever. Blocking AI crawlers is the client's call; default to allow and explain the tradeoff.
- Keep changes reversible: one commit per step on a branch.
