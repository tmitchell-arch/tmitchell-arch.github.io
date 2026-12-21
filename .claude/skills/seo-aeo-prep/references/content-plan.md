# What to write next: content plan from Search Console

Fixing the site gets it indexed. New pages that answer what people actually search are what grow traffic and AI citations. The questions people type into Google are the same ones they ask ChatGPT.

## When this works
Needs Search Console data, so a site that's been verified for at least 3 to 4 weeks. For a brand-new site, use the "10 questions customers ask" from the intake form, plus Google's "People also ask" and autocomplete for the main service + city.

## 1. Get the export (client or agency with Search Console access)
1. Search Console > Performance > Search results.
2. Date range: last 3 months (last 12 if traffic is low).
3. Add filter > Query > **Custom (regex)** > "Matches regex", paste:
   ```
   ^(who|what|where|when|why|how|which|is|are|can|does|do|should|best|top)\b|\bvs\b|\bversus\b|near me|cost|price|how much|review|alternative
   ```
4. Export > Download CSV. You get a zip.

No filter is fine too. The script filters it the same way.

## 2. Run the script
```bash
python3 .claude/skills/seo-aeo-prep/scripts/gsc_queries.py export.zip --brand "client name,short name"
```
Drop brand terms so they don't drown the list. Add `--all` to keep non-question queries.

## 3. Group into topics (you do this)
From the output:
- Cluster queries that one page could answer. "church website cost", "how much is a church website", "church website pricing" = one topic.
- Sum impressions per topic. Sort high to low.
- Flag topics that already have a page. Those get improved, not duplicated.
- Mark quick wins: topics with queries sitting at position 5 to 20. Smallest effort, fastest results.
- Skip topics the client doesn't actually sell.

Output a table:

| Topic | Example queries | Total impr | Best pos | Existing page | Action |
|---|---|---:|---:|---|---|
| Church website cost | how much does a church website cost; church website pricing | 610 | 11.4 | none | New page |

Action is one of: **New page**, **Expand existing page** (add a section and FAQ), **Add FAQ** (small topic, fold into a service page).

## 4. Map query fan-outs
AI breaks one question into several searches (see `references/aeo.md`, lever 1). For each main service, list 6 to 10 fan-outs: reviews, cost, comparisons, awards and credentials, specialties, "for [audience]", "best in [place]". Mark each one: covered by an existing page or section, needs a new page or section, or off-site (reviews, Reddit, lists). Add the gaps to the topic table.

## 5. Arrange topics as a content network
Group the topics under pillars, one per main service:

```
Pillar: /services/church-websites
  ├─ Cluster: /church-website-cost
  ├─ Cluster: /webflow-vs-wordpress-for-churches
  ├─ Cluster: /church-website-ada-requirements
  └─ Case studies: /case-studies/[church]
```

Each cluster links up to its pillar, the pillar links down to every cluster, and related clusters link to each other. Build the pillar first if it doesn't exist.

## 6. Outline the top page
For the top 1 to 3 topics, write an outline:

```
URL: /short-topic-slug
Title (50-60 chars):
Meta description (140-160):
H1:
Opening answer (2 sentences, answers the main query outright, names the business and location):

H2: [main question in searcher's words]
  - direct answer first, then detail
H2: [second question from the cluster]
H2: [comparison or cost table if relevant]
H2: How [business] does it / what you get
H2: FAQ (4-6 questions from the cluster, 40-60 word answers)
CTA:

Key facts as plain sentences (semantic triples): "[Business] offers [service] for [audience] in [place]."
Sources to link out to (2-3 studies, gov data or experts):
Pillar this belongs to:
Internal links in: [existing pages that should link here]
Internal links out: [service page, case study, contact]
Schema: Article or Service + FAQPage + BreadcrumbList
Proof to include: [numbers, case study, quote, photo]
```

Page types that win in search and AI answers:
- **Cost pages.** "How much does X cost in [city]". Give real ranges. Most competitors won't.
- **Comparison pages.** "X vs Y". Be honest about when the other option is better.
- **Best-for pages.** "Best X for [audience]". Works even if the client is one of several options.
- **Local pages.** "[Service] in [city]", only with real local proof (projects, clients, photos there).

## 7. Repeat monthly
Re-export, re-run, compare. Pages published last month should show rising impressions within 4 to 8 weeks. Check the AI engines by asking them the topic question directly.
