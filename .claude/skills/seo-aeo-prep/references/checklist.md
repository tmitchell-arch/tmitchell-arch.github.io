# Technical SEO checklist

Work top to bottom. Each item says what good looks like.

## Crawl and index
- HTTPS everywhere. HTTP redirects to HTTPS with a 301.
- One preferred host (www or non-www). The other 301s to it.
- `robots.txt` at the root, with a `Sitemap:` line. Nothing important disallowed.
- `sitemap.xml` lists only indexable, 200-status, canonical URLs. Include `<lastmod>`.
- Missing pages return a real 404, not a 200 "not found" page.
- No orphan pages. Every page is linked from at least one other page.
- Staging, prototype and thank-you pages carry `noindex` and stay out of the sitemap.

## Head tags (every page)
```html
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Primary Keyword: Specific Benefit | Brand</title>
<meta name="description" content="140-160 chars. Say what it is, who it's for, and why click.">
<link rel="canonical" href="https://www.example.com/page/">
<meta property="og:type" content="website">
<meta property="og:url" content="https://www.example.com/page/">
<meta property="og:title" content="Same idea as the title, can be warmer">
<meta property="og:description" content="Short version of the meta description">
<meta property="og:image" content="https://www.example.com/og/page.jpg"><!-- 1200x630 -->
<meta property="og:site_name" content="Brand">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico">
```

### Title rules
- 50 to 60 characters so it doesn't get cut.
- Keyword or service + location first. Brand last.
- Unique per page. Home can be "Brand | What you do in City".

### Meta description rules
- 140 to 160 characters.
- Not a ranking factor, but it drives clicks and AI engines often quote it.
- Unique per page. No duplicate boilerplate.

## Page content
- One `<h1>` that says what the page is about.
- H2s and H3s in order. Turn key H2s into real questions ("How much does a church website cost?").
- First 100 words state the topic plainly.
- Images: descriptive filenames, `alt` text that says what's in the image, compressed (WebP/AVIF), `width` and `height` set.
- Decorative images get `alt=""`.
- Internal links with descriptive anchor text. Each service page links to related case studies and back.
- Clean URLs: lowercase, hyphens, short (`/services/web-design`), no dates or IDs.

## Speed and Core Web Vitals
Test at pagespeed.web.dev, mobile.
- LCP under 2.5 s. Preload the hero image, don't lazy-load it.
- INP under 200 ms. Cut heavy third-party scripts.
- CLS under 0.1. Set image dimensions, reserve space for embeds and fonts.
- Lazy-load images below the fold (`loading="lazy"`).
- Self-host or preconnect fonts. `font-display: swap`.

## Accessibility (helps SEO too)
- Color contrast passes WCAG AA.
- Buttons and links have text or `aria-label`.
- Forms have labels.

## Local business extras
- Name, address, phone (NAP) in the footer, same format everywhere.
- Embedded Google Map on the contact page.
- Location pages only if they really serve each place, each with unique content.
- `LocalBusiness` schema matching the Business Profile exactly.
