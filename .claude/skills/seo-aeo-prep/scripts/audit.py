#!/usr/bin/env python3
"""SEO + AEO audit. Standard library only.

Usage:
  audit.py https://example.com [--max-pages 25]
  audit.py path/to/dir_or_file.html [--base https://example.com]

Prints a markdown report to stdout.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (compatible; seo-aeo-audit/1.0)"

AI_BOTS = [
    "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
    "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended",
    "Applebot-Extended", "CCBot", "Bingbot", "Googlebot",
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), url
    except Exception as e:  # network error
        return None, str(e), url


def head(url):
    """Return (status, size_in_bytes or None). Falls back to GET when HEAD is refused."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers={"User-Agent": UA}, method=method)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                size = r.headers.get("Content-Length")
                if method == "GET" and size is None:
                    size = len(r.read())
                return r.status, int(size) if size else None
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code, None
        except Exception:
            if method == "HEAD":
                continue
            return None, None
    return None, None


def slug_issues(path):
    """Flag URL paths that are hard to read or share."""
    out = []
    path = urlparse(path).path if "://" in path else path
    if not path or path == "/":
        return out
    if re.search(r"[A-Z]", path):
        out.append("uppercase letters")
    if "_" in path:
        out.append("underscores (use hyphens)")
    if re.search(r"%20| ", path):
        out.append("spaces")
    if re.search(r"\.(dc|php|aspx?)(\.html)?$|\s\d+\.html$|%20\d+\.html$", path, re.I):
        out.append("tool or copy artifacts in the filename")
    if len(path) > 75:
        out.append(f"long ({len(path)} chars)")
    if re.search(r"/\d{4}/\d{2}/|[?&]id=|/[0-9a-f]{12,}", path, re.I):
        out.append("dates or IDs")
    return out


BIG_IMAGE = 300 * 1024


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self._in = None
        self.meta = {}
        self.links = []
        self.canonical = None
        self.lang = None
        self.headings = []
        self.imgs = []
        self.jsonld = []
        self._buf = ""
        self._script_ld = False
        self.word_text = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in, self._buf = "title", ""
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link" and "canonical" in a.get("rel", "").lower():
            self.canonical = a.get("href")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag in ("h1", "h2", "h3", "h4"):
            self._in, self._buf = tag, ""
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "script":
            if a.get("type", "").lower() == "application/ld+json":
                self._script_ld, self._buf = True, ""
            else:
                self._skip += 1
        elif tag == "style":
            self._skip += 1

    def handle_endtag(self, tag):
        if tag == "title" and self._in == "title":
            self.title = self._buf.strip()
            self._in = None
        elif tag in ("h1", "h2", "h3", "h4") and self._in == tag:
            self.headings.append((tag, " ".join(self._buf.split())))
            self._in = None
        elif tag == "script":
            if self._script_ld:
                self.jsonld.append(self._buf)
                self._script_ld = False
            elif self._skip:
                self._skip -= 1
        elif tag == "style" and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._in or self._script_ld:
            self._buf += data
        if not self._skip and not self._script_ld:
            self.word_text.append(data)


ORG_TYPES = {
    "Organization", "Corporation", "LocalBusiness", "ProfessionalService", "Church",
    "School", "EducationalOrganization", "CreditUnion", "BankOrCreditUnion",
    "FinancialService", "NGO", "GovernmentOrganization", "MedicalBusiness", "Dentist",
    "Restaurant", "LegalService", "HomeAndConstructionBusiness", "Store",
}

# Domains that are social or platform links, not "sources" for an outbound citation.
NOT_SOURCES = re.compile(
    r"(facebook|instagram|linkedin|twitter|x\.com|tiktok|youtube|youtu\.be|pinterest|threads"
    r"|webflow\.(com|io)|website-files|google\.(com/maps|maps)|goo\.gl|calendly|apple\.com/app"
    r"|spotify|bit\.ly|wa\.me)", re.I)


def schema_types(blocks, entity=None):
    types, errors = [], []
    for raw in blocks:
        try:
            data = json.loads(raw)
        except Exception as e:
            errors.append(f"invalid JSON-LD: {e}")
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            elif isinstance(d, dict):
                t = d.get("@type")
                if t:
                    tl = t if isinstance(t, list) else [t]
                    types.extend(tl)
                    if entity is not None and set(tl) & ORG_TYPES:
                        same = d.get("sameAs") or []
                        same = same if isinstance(same, list) else [same]
                        entity["found"] = True
                        entity["sameAs"] = max(entity.get("sameAs", 0), len(same))
                        entity["knowsAbout"] = entity.get("knowsAbout") or bool(d.get("knowsAbout"))
                stack.extend(v for v in d.values() if isinstance(v, (dict, list)))
    return types, errors


def audit_page(label, html):
    p = PageParser()
    p.feed(html)
    issues, notes = [], []
    m = p.meta

    t = p.title or ""
    if not t:
        issues.append("Missing `<title>`.")
    elif not 30 <= len(t) <= 60:
        issues.append(f"Title is {len(t)} chars (aim 50-60): \"{t}\"")
    d = m.get("description", "")
    if not d:
        issues.append("Missing meta description.")
    elif not 120 <= len(d) <= 160:
        issues.append(f"Meta description is {len(d)} chars (aim 140-160).")
    if not p.canonical:
        issues.append("No canonical link.")
    if not p.lang:
        issues.append("No `lang` on `<html>`.")
    if "viewport" not in m:
        issues.append("No viewport meta.")
    robots = m.get("robots", "")
    if "noindex" in robots.lower():
        notes.append(f"Page is `noindex` ({robots}). Fine for prototypes, wrong for real pages.")

    h1s = [h for tag, h in p.headings if tag == "h1"]
    if len(h1s) == 0:
        issues.append("No `<h1>`.")
    elif len(h1s) > 1:
        issues.append(f"{len(h1s)} `<h1>` tags (use one).")
    q_heads = [h for tag, h in p.headings if tag in ("h2", "h3") and h.endswith("?")]

    missing_alt = [i.get("src", "")[-50:] for i in p.imgs if "alt" not in i]
    if missing_alt:
        issues.append(f"{len(missing_alt)} of {len(p.imgs)} images have no `alt`.")

    no_dims = [i for i in p.imgs if not (i.get("width") and i.get("height"))]
    if no_dims:
        issues.append(f"{len(no_dims)} images have no width/height (causes layout shift, hurts CLS).")
    bad_slug = slug_issues(label)
    if bad_slug:
        issues.append("URL slug: " + ", ".join(bad_slug) + ".")

    og_missing = [k for k in ("og:title", "og:description", "og:image", "og:url", "og:type") if k not in m]
    if og_missing:
        issues.append("Open Graph missing: " + ", ".join(og_missing))
    if "twitter:card" not in m:
        issues.append("No `twitter:card`.")

    p.entity = {}
    types, errs = schema_types(p.jsonld, p.entity)
    p.types = types
    host = urlparse(label).netloc if "://" in label else None
    p.obl = sorted({urlparse(h).netloc for h in p.links
                    if h.startswith(("http://", "https://")) and urlparse(h).netloc != host
                    and not NOT_SOURCES.search(h)})
    p.q_heads = [h for tag, h in p.headings if tag in ("h2", "h3") and h.rstrip().endswith("?")]
    issues.extend(errs)
    if not types:
        issues.append("No JSON-LD structured data.")

    words = len(" ".join(p.word_text).split())
    p.words = words
    if words < 300:
        notes.append(f"Thin page: about {words} words of visible text.")

    out = [f"### {label}", ""]
    out.append(f"- Title: {t or '(none)'}")
    out.append(f"- H1: {h1s[0] if h1s else '(none)'}")
    out.append(f"- Schema types: {', '.join(sorted(set(types))) or 'none'}")
    out.append(f"- Question-style headings (good for AEO): {len(q_heads)}")
    out.append(f"- Words: ~{words}")
    out.append(f"- Outbound links to sources: {len(p.obl)}" + (f" ({', '.join(p.obl[:4])})" if p.obl else ""))
    if issues:
        out.append("")
        out.append("**Issues**")
        out += [f"- [ ] {i}" for i in issues]
    if notes:
        out.append("")
        out.append("**Notes**")
        out += [f"- {n}" for n in notes]
    out.append("")
    return "\n".join(out), p, len(issues)


def robots_report(txt):
    lines = []
    if not txt.strip():
        return ["- [ ] robots.txt is empty. Add one with a `Sitemap:` line."]
    if "sitemap:" not in txt.lower():
        lines.append("- [ ] robots.txt has no `Sitemap:` line.")
    # group parse
    groups, cur, seen_rule = {}, [], False
    for raw in txt.splitlines():
        line = raw.split("#")[0].strip()
        if ":" not in line:
            continue
        k, v = [s.strip() for s in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if seen_rule:
                cur, seen_rule = [], False
            cur.append(v.lower())
            groups.setdefault(v.lower(), [])
        elif k in ("disallow", "allow"):
            seen_rule = True
            for ua in cur:
                groups[ua].append((k, v))
    blocked = []
    for bot in AI_BOTS:
        rules = groups.get(bot.lower(), groups.get("*", []))
        if any(k == "disallow" and v == "/" for k, v in rules):
            blocked.append(bot)
    if blocked:
        lines.append("- [ ] Fully blocked crawlers: " + ", ".join(blocked)
                     + (" (BAD: search engines)" if {"Googlebot", "Bingbot"} & set(blocked) else ""))
    else:
        lines.append("- AI and search crawlers are allowed.")
    return lines


def crawl(start, max_pages):
    host = urlparse(start).netloc
    queue, seen, pages = [start], set(), []
    while queue and len(pages) < max_pages:
        url = queue.pop(0).split("#")[0]
        key = url.rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        status, body, final = fetch(url)
        if status != 200 or "<html" not in body[:2000].lower():
            continue
        pages.append((final, body))
        p = PageParser()
        p.feed(body)
        for href in p.links:
            nxt = urljoin(final, href).split("#")[0]
            u = urlparse(nxt)
            if u.netloc == host and u.scheme in ("http", "https") and not re.search(
                    r"\.(pdf|jpg|jpeg|png|gif|svg|webp|zip|mp4)$", u.path, re.I):
                if nxt.rstrip("/") not in seen:
                    queue.append(nxt)
    return pages


def links_and_images(pages, is_url, args):
    """Broken links and heavy images across all audited pages."""
    links, imgs = {}, {}
    local_root = args.target if os.path.isdir(args.target) else os.path.dirname(args.target)
    for label, html in pages:
        p = PageParser()
        p.feed(html)
        for href in p.links:
            if href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")) or "{{" in href or "${" in href:
                continue
            links.setdefault(resolve(label, href, is_url, local_root), label)
        for i in p.imgs:
            src = i.get("src", "")
            if src and not src.startswith("data:") and "{{" not in src and "${" not in src:
                imgs.setdefault(resolve(label, src, is_url, local_root), label)

    broken, big, checked = [], [], 0
    host = urlparse(pages[0][0]).netloc if (is_url and pages) else None

    def check(target):
        if is_url:
            return head(target)
        if "://" in target:
            return (None, None) if not args.external else head(target)
        path = target.split("?")[0]
        if os.path.isdir(path):
            path = os.path.join(path, "index.html")
        return (200, os.path.getsize(path)) if os.path.exists(path) else (404, None)

    for target, src in links.items():
        external = ("://" in target) and (urlparse(target).netloc != host)
        if external and not args.external:
            continue
        if checked >= args.max_checks:
            break
        checked += 1
        status, _ = check(target)
        if status is None and not is_url and "://" in target:
            continue
        if status is None or status >= 400:
            broken.append((target, src, status))
    for target, src in imgs.items():
        if checked >= args.max_checks:
            break
        if not is_url and "://" in target and not args.external:
            continue
        checked += 1
        status, size = check(target)
        if status is None or status >= 400:
            broken.append((target, src, status))
        elif size and size > BIG_IMAGE:
            big.append((size, target, src))

    out = ["## Links and images", "",
           f"Checked {checked} unique links and images"
           + ("" if args.external else " (internal links only; add --external for other sites)") + ".", ""]
    if broken:
        out.append(f"**Broken ({len(broken)})**")
        out += [f"- [ ] `{t}` (status {st}) linked from {src}" for t, src, st in broken[:50]]
        out.append("")
    else:
        out += ["- No broken links or images found.", ""]
    if big:
        big.sort(reverse=True)
        out.append(f"**Images over {BIG_IMAGE // 1024} KB ({len(big)})**. Resize to display size and convert to WebP or AVIF.")
        out += [f"- [ ] {sz // 1024} KB `{t}` on {src}" for sz, t, src in big[:25]]
        out.append("")
    if checked >= args.max_checks:
        out += [f"Stopped at --max-checks {args.max_checks}. Raise it to check the rest.", ""]
    return out


def ai_signals(parsed):
    """Site-wide checks for the AI SEO levers a script can see."""
    out = ["## AI signals", ""]
    ent = {}
    for p in parsed:
        if p.entity.get("found"):
            ent = {k: max(ent.get(k, 0), v) for k, v in p.entity.items()}
    if not ent:
        out.append("- [ ] Entity: no Organization / LocalBusiness schema on any page. AI engines can't confirm who the business is.")
    else:
        n = ent.get("sameAs", 0)
        out.append(f"- Entity schema found, {n} sameAs profiles."
                   if n >= 3 else f"- [ ] Entity: only {n} sameAs profiles in schema (aim for every official profile, 3+).")
        if not ent.get("knowsAbout"):
            out.append("- [ ] Entity: no `knowsAbout` in schema. List the topics the business is an expert in.")
    content = [p for p in parsed if getattr(p, "words", 0) >= 500]
    with_obl = [p for p in content if p.obl]
    if content and len(with_obl) < len(content) / 2:
        out.append(f"- [ ] Outbound links: only {len(with_obl)} of {len(content)} content pages cite an outside source (study, gov data, expert).")
    elif content:
        out.append(f"- {len(with_obl)} of {len(content)} content pages cite outside sources.")
    qh = sum(len(p.q_heads) for p in parsed)
    out.append(f"- {qh} question-style headings across the site." if qh >= 3
               else f"- [ ] Passages: only {qh} question-style headings site-wide. AI quotes answers to questions.")
    if not any("FAQPage" in p.types for p in parsed):
        out.append("- [ ] No FAQPage schema anywhere. Add FAQs to service pages.")
    out.append("")
    out.append("Not checked by the script: fan-out coverage, semantic triples, non-branded AI mentions, "
               "citation seed sites, listicles, press. Score those in the AEO scorecard (templates/aeo-scorecard.md).")
    out.append("")
    return out


def resolve(page, ref, is_url, local_root="."):
    ref = ref.split("#")[0]
    if is_url or "://" in ref or ref.startswith("//"):
        return urljoin(page, ref)
    from urllib.parse import unquote
    if ref.startswith("/"):
        return os.path.join(local_root, unquote(ref.lstrip("/")))
    return os.path.normpath(os.path.join(os.path.dirname(page), unquote(ref)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--base", help="Live base URL, to check robots/sitemap/llms.txt for local audits")
    ap.add_argument("--max-pages", type=int, default=25)
    ap.add_argument("--external", action="store_true", help="Also check links to other sites")
    ap.add_argument("--max-checks", type=int, default=300, help="Cap on links and images checked")
    args = ap.parse_args()

    out = ["# SEO + AEO audit", ""]
    is_url = args.target.startswith(("http://", "https://"))
    base = args.target if is_url else args.base

    if base:
        root = f"{urlparse(base).scheme}://{urlparse(base).netloc}"
        out += ["## Site-level", "", f"Base: {root}", ""]
        s, body, _ = fetch(root + "/robots.txt")
        out += (robots_report(body) if s == 200 else [f"- [ ] No robots.txt (status {s})."])
        sitemap_urls = re.findall(r"(?im)^sitemap:\s*(\S+)", body if s == 200 else "")
        sm = sitemap_urls[0] if sitemap_urls else root + "/sitemap.xml"
        s2, smbody, _ = fetch(sm)
        if s2 == 200 and ("<urlset" in smbody or "<sitemapindex" in smbody):
            n = smbody.count("<loc>")
            out.append(f"- Sitemap found at {sm} ({n} URLs).")
        else:
            out.append(f"- [ ] No sitemap at {sm} (status {s2}).")
        s3, llbody, _ = fetch(root + "/llms.txt")
        out.append("- llms.txt present." if s3 == 200 and not llbody.lstrip().lower().startswith("<!doctype")
                   else "- [ ] No llms.txt (optional, low cost).")
        s4, _, _ = fetch(root + "/this-page-should-not-exist-404-check")
        out.append("- 404 page returns 404." if s4 == 404 else f"- [ ] Missing page returns status {s4}, should be 404.")
        if root.startswith("http://"):
            out.append("- [ ] Site is not on HTTPS.")
        else:
            s5, _, final = fetch("http://" + urlparse(root).netloc + "/")
            if final.startswith("https://"):
                out.append("- HTTP redirects to HTTPS.")
            else:
                out.append(f"- [ ] http:// does not redirect to https:// (status {s5}).")
        out.append("")

    if is_url:
        pages = crawl(args.target, args.max_pages)
    else:
        paths = []
        if os.path.isdir(args.target):
            for dp, _, files in os.walk(args.target):
                if "/." in dp:
                    continue
                paths += [os.path.join(dp, f) for f in files if f.endswith(".html")]
        else:
            paths = [args.target]
        pages = []
        for pth in sorted(paths):
            with open(pth, encoding="utf-8", errors="replace") as f:
                pages.append((pth, f.read()))

    out += [f"## Pages ({len(pages)})", ""]
    titles, descs, total, parsed = {}, {}, 0, []
    for label, html in pages:
        text, p, n = audit_page(label, html)
        parsed.append(p)
        total += n
        out.append(text)
        if p.title:
            titles.setdefault(p.title, []).append(label)
        if p.meta.get("description"):
            descs.setdefault(p.meta["description"], []).append(label)

    out += links_and_images(pages, is_url, args)
    out += ai_signals(parsed)

    dup = [(t, ls) for t, ls in titles.items() if len(ls) > 1]
    dupd = [(t, ls) for t, ls in descs.items() if len(ls) > 1]
    if dup or dupd:
        out += ["## Duplicates", ""]
        out += [f"- [ ] Same title on {len(ls)} pages: \"{t}\"" for t, ls in dup]
        out += [f"- [ ] Same description on {len(ls)} pages." for _, ls in dupd]
        out.append("")
    out += ["## Summary", "", f"{len(pages)} pages, {total} page-level issues.", ""]
    print("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
