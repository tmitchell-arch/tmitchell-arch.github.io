#!/usr/bin/env python3
"""
Mitchell Strategies Website Audit Tool: static scanner for client websites.

Scans HTML, CSS, and JS files for common legal-risk and accessibility problems:
missing alt text, unlabeled fields, low contrast, trackers and pixels, consent
gaps, missing policy pages, risky claims, placeholder reviews, exposed secrets,
mixed content, broken local links, and stray files.

It's a heuristic. Verify every finding before reporting it.

Usage:
  python3 audit_site.py <folder-or-file> [--out DIR] [--industry TYPE] [--eu] [--sells]

Python 3.8+, standard library only.
"""

import argparse
import csv
import datetime
import json
import os
import re
import sys
from collections import OrderedDict
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

SEVERITIES = ["Critical", "High", "Medium", "Low", "Info"]
SKIP_DIRS = {".git", "node_modules", ".claude", ".audit", "__pycache__", ".venv", "venv", ".next", "dist-cache"}
HTML_EXT = (".html", ".htm")
CURRENT_YEAR = datetime.date.today().year

INDUSTRIES = ["general", "health", "finance", "school", "public-school", "nonprofit",
              "church", "government", "ecommerce"]
SENSITIVE_INDUSTRIES = {"health", "finance", "school", "public-school"}

# ---------------------------------------------------------------------------
# Third-party catalog: (pattern, name, category)
# Categories drive the risk rules below.
# ---------------------------------------------------------------------------
THIRD_PARTY = [
    # Analytics
    (r"google-analytics\.com|gtag/js|\bgtag\(", "Google Analytics", "analytics"),
    (r"googletagmanager\.com", "Google Tag Manager", "tag-manager"),
    (r"plausible\.io", "Plausible", "analytics-cookieless"),
    (r"usefathom\.com|cdn\.usefathom", "Fathom", "analytics-cookieless"),
    (r"simpleanalytics", "Simple Analytics", "analytics-cookieless"),
    (r"matomo", "Matomo", "analytics"),
    (r"cdn\.segment\.com", "Segment", "analytics"),
    (r"mixpanel", "Mixpanel", "analytics"),
    (r"heapanalytics|cdn\.heapanalytics", "Heap", "analytics"),
    (r"static\.cloudflareinsights\.com", "Cloudflare Web Analytics", "analytics-cookieless"),
    # Session replay
    (r"clarity\.ms|\bclarity\(", "Microsoft Clarity", "session-replay"),
    (r"hotjar\.com|\bhj\(", "Hotjar", "session-replay"),
    (r"fullstory\.com", "FullStory", "session-replay"),
    (r"mouseflow", "Mouseflow", "session-replay"),
    (r"logrocket", "LogRocket", "session-replay"),
    (r"smartlook", "Smartlook", "session-replay"),
    (r"luckyorange", "Lucky Orange", "session-replay"),
    # Ad pixels
    (r"connect\.facebook\.net|\bfbq\(", "Meta Pixel", "ad-pixel"),
    (r"snap\.licdn\.com|px\.ads\.linkedin", "LinkedIn Insight Tag", "ad-pixel"),
    (r"analytics\.tiktok\.com|\bttq\.", "TikTok Pixel", "ad-pixel"),
    (r"static\.ads-twitter\.com|\btwq\(", "X (Twitter) Pixel", "ad-pixel"),
    (r"bat\.bing\.com", "Microsoft Ads UET", "ad-pixel"),
    (r"doubleclick\.net|googleadservices\.com|googlesyndication", "Google Ads / DoubleClick", "ad-pixel"),
    (r"\bpintrk\(|s\.pinimg\.com/ct", "Pinterest Tag", "ad-pixel"),
    (r"redditstatic\.com/ads|\brdt\(", "Reddit Pixel", "ad-pixel"),
    (r"sc-static\.net/scevent", "Snap Pixel", "ad-pixel"),
    # Chat
    (r"widget\.intercom\.io|intercomcdn", "Intercom", "chat"),
    (r"js\.driftt\.com|drift\.com", "Drift", "chat"),
    (r"embed\.tawk\.to", "Tawk.to", "chat"),
    (r"client\.crisp\.chat", "Crisp", "chat"),
    (r"static\.zdassets\.com|zopim", "Zendesk Chat", "chat"),
    (r"livechatinc\.com", "LiveChat", "chat"),
    (r"js\.hs-scripts\.com|js\.hsforms|hs-analytics", "HubSpot", "chat"),
    (r"code\.tidio\.co", "Tidio", "chat"),
    # Video
    (r"youtube\.com/embed|youtube\.com/iframe_api", "YouTube embed", "video-youtube"),
    (r"youtube-nocookie\.com", "YouTube (privacy mode)", "video-ok"),
    (r"player\.vimeo\.com", "Vimeo embed", "video-vimeo"),
    (r"fast\.wistia", "Wistia", "video"),
    (r"loom\.com/embed", "Loom", "video"),
    # Maps
    (r"google\.com/maps|maps\.googleapis\.com|maps\.google\.com", "Google Maps", "maps"),
    (r"api\.mapbox\.com", "Mapbox", "maps"),
    # Fonts
    (r"fonts\.googleapis\.com|fonts\.gstatic\.com", "Google Fonts (remote)", "fonts-google"),
    (r"use\.typekit\.net|p\.typekit\.net", "Adobe Fonts", "fonts-adobe"),
    (r"fast\.fonts\.net", "Fonts.com", "fonts"),
    # Forms and scheduling
    (r"calendly\.com", "Calendly", "forms"),
    (r"tidycal\.com|tidycal\.b-cdn\.net", "TidyCal", "forms"),
    (r"typeform\.com", "Typeform", "forms"),
    (r"jotform", "Jotform", "forms"),
    (r"docs\.google\.com/forms", "Google Forms", "forms"),
    (r"formspree\.io", "Formspree", "forms"),
    (r"list-manage\.com|mailchimp", "Mailchimp", "forms"),
    (r"convertkit|kit\.com/forms", "Kit (ConvertKit)", "forms"),
    (r"tally\.so", "Tally", "forms"),
    (r"acuityscheduling", "Acuity Scheduling", "forms"),
    # Payments
    (r"js\.stripe\.com|checkout\.stripe\.com", "Stripe", "payments"),
    (r"paypal\.com/sdk|paypalobjects", "PayPal", "payments"),
    (r"squareup\.com|square\.site", "Square", "payments"),
    (r"donorbox|givebutter|classy\.org|tithe\.ly|pushpay|subsplash", "Donation platform", "payments"),
    # Social embeds
    (r"platform\.twitter\.com|platform\.x\.com", "X (Twitter) embed", "social"),
    (r"instagram\.com/embed|instagram\.com/p/.+/embed|www\.instagram\.com/embed\.js", "Instagram embed", "social"),
    (r"connect\.facebook\.net/.+/sdk|facebook\.com/plugins", "Facebook embed/SDK", "social"),
    (r"tiktok\.com/embed", "TikTok embed", "social"),
    (r"open\.spotify\.com/embed", "Spotify embed", "social"),
    (r"podcasts\.apple\.com|embed\.podcasts\.apple", "Apple Podcasts embed", "social"),
    # CAPTCHA
    (r"google\.com/recaptcha|gstatic\.com/recaptcha", "Google reCAPTCHA", "captcha"),
    (r"hcaptcha\.com", "hCaptcha", "captcha"),
    (r"challenges\.cloudflare\.com/turnstile", "Cloudflare Turnstile", "captcha-ok"),
    # CDNs
    (r"cdnjs\.cloudflare\.com", "cdnjs", "cdn"),
    (r"cdn\.jsdelivr\.net", "jsDelivr", "cdn"),
    (r"unpkg\.com", "unpkg", "cdn"),
    (r"code\.jquery\.com", "jQuery CDN", "cdn"),
    (r"cdn\.tailwindcss\.com", "Tailwind Play CDN", "cdn-dev"),
    # Consent managers
    (r"cookiebot|consent\.cookiebot", "Cookiebot", "consent"),
    (r"cookieyes|cdn-cookieyes", "CookieYes", "consent"),
    (r"osano\.com", "Osano", "consent"),
    (r"onetrust|cookielaw\.org", "OneTrust", "consent"),
    (r"termly\.io", "Termly", "consent"),
    (r"iubenda", "iubenda", "consent"),
    (r"usercentrics", "Usercentrics", "consent"),
    (r"klaro", "Klaro", "consent"),
    (r"complianz", "Complianz", "consent"),
    (r"termageddon|policies\.termageddon", "Termageddon", "consent"),
    # Accessibility overlays (avoid)
    (r"acsbapp|accessibe", "accessiBe overlay", "overlay"),
    (r"userway", "UserWay overlay", "overlay"),
    (r"audioeye", "AudioEye", "overlay"),
    (r"equalweb|nagishli", "EqualWeb overlay", "overlay"),
    (r"max-access|maxaccess", "Max Access overlay", "overlay"),
]
THIRD_PARTY_RE = [(re.compile(p, re.I), n, c) for p, n, c in THIRD_PARTY]

# Tracker calls that show up in inline snippets without a URL.
CODE_CALLS = [
    (r"\bfbq\(\s*['\"]init", "Meta Pixel", "ad-pixel"),
    (r"\bgtag\(\s*['\"]config", "Google Analytics", "analytics"),
    (r"\bhj\(\s*['\"]|_hjSettings", "Hotjar", "session-replay"),
    (r"\bclarity\(\s*['\"]|\(c\.clarity", "Microsoft Clarity", "session-replay"),
    (r"\bttq\.(?:load|page)\(", "TikTok Pixel", "ad-pixel"),
    (r"\btwq\(\s*['\"]", "X (Twitter) Pixel", "ad-pixel"),
    (r"\bpintrk\(\s*['\"]", "Pinterest Tag", "ad-pixel"),
    (r"\brdt\(\s*['\"]init", "Reddit Pixel", "ad-pixel"),
    (r"_linkedin_partner_id", "LinkedIn Insight Tag", "ad-pixel"),
    (r"window\.intercomSettings", "Intercom", "chat"),
    (r"Tawk_API", "Tawk.to", "chat"),
    (r"\$crisp", "Crisp", "chat"),
    (r"window\.dataLayer", "Google Tag Manager", "tag-manager"),
]
CODE_CALLS_RE = [(re.compile(p), n, c) for p, n, c in CODE_CALLS]
URL_IN_CODE_RE = re.compile(r"""(?:https?:)?//[A-Za-z0-9.-]+\.[A-Za-z]{2,}[^\s'"<>)`]*""")
TEMPLATE_RE = re.compile(r"\{\{|\}\}|\$\{|\{%|<%")

TRACKING_CATEGORIES = {"analytics", "tag-manager", "session-replay", "ad-pixel", "chat"}

# ---------------------------------------------------------------------------
# Text patterns
# ---------------------------------------------------------------------------
CLAIM_PATTERNS = [
    r"#\s?1\b", r"\bnumber one\b", r"\bbest (?:in|of|rated)\b", r"\bguarantee[ds]?\b",
    r"\b100\s?%", r"\brisk[- ]free\b", r"\bclinically proven\b", r"\bproven to\b",
    r"\bcures?\b", r"\bdoctor[- ]recommended\b", r"\bFDA[- ]approved\b", r"\baward[- ]winning\b",
    r"\blowest prices?\b", r"\bno fees?\b", r"\bfastest\b", r"\btrusted by (?:over )?[\d,]+",
    r"\b[\d,]+\+?\s+(?:happy|satisfied) (?:clients|customers)\b",
]
CLAIM_RE = re.compile("|".join(CLAIM_PATTERNS), re.I)

PLACEHOLDER_RE = re.compile(
    r"lorem ipsum|dolor sit amet|\bTODO\b|\bTBD\b|\[placeholder|\bplaceholder text\b|"
    r"\bjohn doe\b|\bjane doe\b|\bjohn smith\b|\bjane smith\b|example\.com|555-\d{4}|"
    r"\b(?:123|1234) (?:main|any) st", re.I)

# Filler Latin that doesn't say "lorem ipsum" (common in Webflow and Relume templates).
FILLER_WORDS = {"quisque", "tincidunt", "adipiscing", "pretium", "consequat", "ullamcorper", "scelerisque",
                "aenean", "vulputate", "fermentum", "suspendisse", "sollicitudin", "viverra", "phasellus",
                "pellentesque", "rhoncus", "imperdiet", "facilisi", "euismod", "porttitor", "malesuada",
                "egestas", "faucibus", "condimentum", "elementum", "dignissim", "volutpat", "mauris", "nulla"}
POLICY_PAGE_RE = re.compile(r"privacy|terms|cookie|refund|return|accessib|legal|disclaimer", re.I)

REVIEW_CLASS_RE = re.compile(r"testimonial|review|quote-card|rating", re.I)
ANON_REVIEW_RE = re.compile(r"[-–—~]\s*anonymous\b|\banonymous (?:client|customer|member|parent|patient|donor|reviewer)\b|^\s*anonymous\s*$", re.I)
STARS_RE = re.compile(r"★★★★★|⭐⭐⭐⭐⭐|\b5[- ]stars?\b|\b4\.\d\s*(?:/\s*5|stars?)\b", re.I)

SENSITIVE_FIELD_RE = re.compile(
    r"\bssn\b|social[\s_-]?security|date[\s_-]?of[\s_-]?birth|\bdob\b|birth[\s_-]?date|"
    r"account[\s_-]?(?:number|no\b|num)|routing|card[\s_-]?number|\bcvv\b|\bcvc\b|"
    r"diagnos|medical|medication|health[\s_-]?condition|insurance[\s_-]?(?:id|number)|"
    r"driver'?s?[\s_-]?licen[cs]e|passport|student[\s_-]?id", re.I)

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key", "Critical"),
    (r"sk_live_[0-9a-zA-Z]{20,}", "Stripe secret key", "Critical"),
    (r"rk_live_[0-9a-zA-Z]{20,}", "Stripe restricted key", "Critical"),
    (r"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}", "GitHub token", "Critical"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token", "Critical"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "Private key", "Critical"),
    (r"sk-(?:proj-|ant-)?[A-Za-z0-9_-]{32,}", "AI API secret key", "Critical"),
    (r"SG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}", "SendGrid key", "Critical"),
    (r"AIza[0-9A-Za-z_-]{35}", "Google API key (OK only if restricted to your domain)", "Medium"),
    (r"""(?i)(?:api[_-]?key|secret|password|passwd|auth[_-]?token)\s*[:=]\s*['"][^'"\s]{12,}['"]""",
     "Hard-coded credential", "High"),
]
SECRET_RE = [(re.compile(p), n, s) for p, n, s in SECRET_PATTERNS]

STRAY_FILE_RE = re.compile(
    r"(^\.DS_Store$|^\.env(\..*)?$|\.bak$|\.old$|\.orig$|~$|\.swp$|\.sql$|\.log$|"
    r"\.zip$|\.tar(\.gz)?$|\.psd$|\.sketch$|\.fig$|^Thumbs\.db$|"
    r" \d+(\.[^.]+)+$| copy(\s?\d*)?(\.[^.]+)+$|\(\d+\)(\.[^.]+)+$)", re.I)

POLICY_PATTERNS = {
    "privacy": re.compile(r"privacy", re.I),
    "terms": re.compile(r"terms|conditions", re.I),
    "cookie": re.compile(r"cookie", re.I),
    "accessibility": re.compile(r"accessibility", re.I),
    "refund": re.compile(r"refund|return polic|returns", re.I),
    "do_not_sell": re.compile(r"do not sell|do-not-sell|your privacy choices|opt[- ]out", re.I),
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
ADDRESS_RE = re.compile(
    r"\b\d{2,6}\s+[A-Za-z0-9 .]{2,40}\b(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|"
    r"lane|ln|way|court|ct|place|pl|suite|ste|parkway|pkwy|highway|hwy)\b\.?", re.I)
COPYRIGHT_RE = re.compile(r"(?:©|&copy;|\bcopyright\b)\s*(?:\w+\s+)?(\d{4})(?:\s*[-–—]\s*(\d{4}))?", re.I)

NAMED_COLORS = {
    "white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0), "gray": (128, 128, 128),
    "grey": (128, 128, 128), "silver": (192, 192, 192), "navy": (0, 0, 128), "blue": (0, 0, 255),
    "green": (0, 128, 0), "yellow": (255, 255, 0), "orange": (255, 165, 0), "lightgray": (211, 211, 211),
    "lightgrey": (211, 211, 211), "darkgray": (169, 169, 169), "darkgrey": (169, 169, 169),
    "gold": (255, 215, 0), "beige": (245, 245, 220), "ivory": (255, 255, 240),
}


# ---------------------------------------------------------------------------
# Findings
# ---------------------------------------------------------------------------
class Findings:
    def __init__(self):
        self.items = OrderedDict()

    def add(self, check, severity, title, why, fix, loc=None, owner="Build"):
        key = (check, title)
        if key not in self.items:
            self.items[key] = {
                "check": check, "severity": severity, "title": title, "why": why,
                "fix": fix, "owner": owner, "locations": [],
            }
        item = self.items[key]
        # Keep the worst severity if the same finding is raised at different levels.
        if SEVERITIES.index(severity) < SEVERITIES.index(item["severity"]):
            item["severity"] = severity
        if loc and loc not in item["locations"]:
            item["locations"].append(loc)

    def sorted(self):
        return sorted(self.items.values(), key=lambda f: (SEVERITIES.index(f["severity"]), f["check"]))


# ---------------------------------------------------------------------------
# Color helpers
# ---------------------------------------------------------------------------
def _clamp(x):
    return max(0, min(255, int(round(float(x)))))


def parse_color(value, css_vars, depth=0):
    if value is None or depth > 5:
        return None
    v = value.strip().lower().replace("!important", "").strip()
    m = re.match(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)$", v)
    if m:
        name, fallback = m.group(1), m.group(2)
        if name in css_vars:
            return parse_color(css_vars[name], css_vars, depth + 1)
        return parse_color(fallback, css_vars, depth + 1) if fallback else None
    if v in NAMED_COLORS:
        return NAMED_COLORS[v]
    m = re.match(r"#([0-9a-f]{3,8})$", v)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            if len(h) == 4 and h[3] != "f":
                return None
            return tuple(int(c * 2, 16) for c in h[:3])
        if len(h) in (6, 8):
            if len(h) == 8 and h[6:8] != "ff":
                return None
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        return None
    m = re.match(r"rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$", v)
    if m:
        a = m.group(4)
        if a is not None:
            alpha = float(a[:-1]) / 100 if a.endswith("%") else float(a)
            if alpha < 1:
                return None
        return (_clamp(m.group(1)), _clamp(m.group(2)), _clamp(m.group(3)))
    return None


def background_color(value, css_vars):
    if not value:
        return None
    v = value.lower()
    if "gradient" in v or "url(" in v:
        return None
    token = re.search(r"var\([^)]*\)|#[0-9a-f]{3,8}\b|rgba?\([^)]*\)|\b(?:%s)\b" % "|".join(NAMED_COLORS), v)
    return parse_color(token.group(0), css_vars) if token else None


def luminance(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_decls(block):
    decls = {}
    for part in block.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            decls[k.strip().lower()] = v.strip()
    return decls


def css_rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        yield m.group(1).strip(), m.group(2), css.count("\n", 0, m.start()) + 1


def collect_vars(css, into):
    for _, block, _ in css_rules(css):
        for k, v in parse_decls(block).items():
            if k.startswith("--"):
                into.setdefault(k, v)


# ---------------------------------------------------------------------------
# HTML parser
# ---------------------------------------------------------------------------
class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.has_title = False
        self._in_title = False
        self._svg = 0
        self.viewport = None
        self.robots = None
        self.imgs = []
        self.controls = []
        self.label_for = set()
        self._label_depth = 0
        self._named = []
        self.links = []
        self.buttons = []
        self.iframes = []
        self.scripts = []          # (line, src, integrity)
        self.inline_scripts = []   # (line, code)
        self._script = None
        self.style_blocks = []     # (line, css)
        self._style = None
        self.inline_styles = []    # (line, style)
        self.headings = []
        self.landmarks = set()
        self.media = []
        self._media = None
        self.forms = []
        self._form = None
        self.text = []             # (line, text)
        self.resources = []        # (line, tag, url)
        self.review_markers = []   # line numbers
        self.skip_link = False

    def _attr(self, attrs):
        return {k.lower(): (v if v is not None else "") for k, v in attrs}

    def handle_starttag(self, tag, attrs):
        a = self._attr(attrs)
        line = self.getpos()[0]
        if a.get("style"):
            self.inline_styles.append((line, a["style"]))
        cls = (a.get("class", "") + " " + a.get("id", ""))
        if REVIEW_CLASS_RE.search(cls):
            self.review_markers.append(line)
        role = a.get("role", "")
        if role in ("main", "navigation", "banner", "contentinfo"):
            self.landmarks.add(role)

        if tag == "svg":
            self._svg += 1
        elif tag == "html":
            self.lang = a.get("lang")
        elif tag == "title" and self._svg == 0:
            self._in_title = True
            self.has_title = True
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "viewport":
                self.viewport = a.get("content", "")
            elif name == "robots":
                self.robots = a.get("content", "")
        elif tag == "img":
            self.imgs.append({"line": line, "src": a.get("src", ""), "alt": a.get("alt"),
                              "role": role, "aria_hidden": a.get("aria-hidden") == "true",
                              "width": a.get("width"), "height": a.get("height"),
                              "loading": a.get("loading", ""), "srcset": a.get("srcset", "")})
            if self._named and a.get("alt"):
                self._named[-1]["text"] += " " + a["alt"]
            self.resources.append((line, "img", a.get("src", "")))
            for src in re.split(r",\s*", a.get("srcset", "")):
                if src.strip():
                    self.resources.append((line, "img", src.strip().split(" ")[0]))
        elif tag in ("input", "select", "textarea"):
            itype = a.get("type", "text").lower() if tag == "input" else tag
            if itype in ("submit", "button", "reset", "image"):
                name = a.get("value") or a.get("aria-label") or a.get("title") or a.get("alt")
                self.buttons.append({"line": line, "name": (name or "").strip(), "attrs": a})
            elif itype != "hidden":
                ctl = {"line": line, "tag": tag, "type": itype, "attrs": a,
                       "wrapped": self._label_depth > 0}
                self.controls.append(ctl)
                if self._form is not None:
                    self._form["controls"].append(ctl)
        elif tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        elif tag in ("a", "button"):
            self._named.append({"tag": tag, "line": line, "attrs": a, "text": ""})
            if tag == "a" and a.get("href"):
                href = a["href"]
                if href.startswith("#") and len(href) > 1 and re.search(r"main|content|skip", href + a.get("class", ""), re.I):
                    self.skip_link = True
        elif tag == "iframe":
            self.iframes.append({"line": line, "src": a.get("src", "") or a.get("data-src", ""), "title": a.get("title", "")})
            self.resources.append((line, "iframe", a.get("src", "")))
        elif tag == "script":
            src = a.get("src")
            if src:
                self.scripts.append((line, src, a.get("integrity")))
                self.resources.append((line, "script", src))
            self._script = (line, [])
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if "stylesheet" in rel or "preconnect" in rel or "preload" in rel or "icon" in rel:
                self.resources.append((line, "link", a.get("href", "")))
                if "stylesheet" in rel:
                    self.scripts.append((line, a.get("href", ""), a.get("integrity")))
        elif tag == "style":
            self._style = (line, [])
        elif re.match(r"h[1-6]$", tag):
            self.headings.append((line, int(tag[1])))
        elif tag in ("main", "nav", "header", "footer"):
            self.landmarks.add({"main": "main", "nav": "navigation", "header": "banner", "footer": "contentinfo"}[tag])
        elif tag in ("video", "audio"):
            self._media = {"line": line, "tag": tag, "autoplay": "autoplay" in a, "muted": "muted" in a,
                           "controls": "controls" in a, "track": False, "src": a.get("src", "")}
            if a.get("src"):
                self.resources.append((line, tag, a["src"]))
        elif tag == "track" and self._media is not None:
            if a.get("kind", "subtitles") in ("captions", "subtitles"):
                self._media["track"] = True
        elif tag == "source":
            if a.get("src"):
                self.resources.append((line, "source", a["src"]))
        elif tag == "form":
            self._form = {"line": line, "action": a.get("action", ""), "controls": [], "text": [], "links": []}
            if a.get("action"):
                self.resources.append((line, "form", a["action"]))

        if self._named and tag in ("svg",) and (a.get("aria-label")):
            self._named[-1]["text"] += " " + a["aria-label"]

    def handle_endtag(self, tag):
        if tag == "svg" and self._svg:
            self._svg -= 1
        elif tag == "title":
            self._in_title = False
        elif tag == "label" and self._label_depth:
            self._label_depth -= 1
        elif tag in ("a", "button"):
            for i in range(len(self._named) - 1, -1, -1):
                if self._named[i]["tag"] == tag:
                    el = self._named.pop(i)
                    self._finish_named(el)
                    break
        elif tag == "script" and self._script is not None:
            code = "".join(self._script[1])
            if code.strip():
                self.inline_scripts.append((self._script[0], code))
            self._script = None
        elif tag == "style" and self._style is not None:
            self.style_blocks.append((self._style[0], "".join(self._style[1])))
            self._style = None
        elif tag in ("video", "audio") and self._media is not None:
            self.media.append(self._media)
            self._media = None
        elif tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None

    def _finish_named(self, el):
        a = el["attrs"]
        name = el["text"].strip() or a.get("aria-label", "").strip() or a.get("title", "").strip()
        if a.get("aria-labelledby"):
            name = name or "(labelledby)"
        rec = {"line": el["line"], "name": re.sub(r"\s+", " ", name), "attrs": a}
        if el["tag"] == "a":
            self.links.append(rec)
            if self._form is not None:
                self._form["links"].append(rec)
        else:
            self.buttons.append(rec)
        if self._named:
            self._named[-1]["text"] += " " + el["text"]

    def handle_data(self, data):
        if self._script is not None:
            self._script[1].append(data)
            return
        if self._style is not None:
            self._style[1].append(data)
            return
        if self._in_title and self._svg == 0:
            self.title += data
            return
        if data.strip():
            line = self.getpos()[0]
            self.text.append((line, data))
            if self._named:
                self._named[-1]["text"] += data
            if self._form is not None:
                self._form["text"].append(data)

    def close(self):
        super().close()
        while self._named:
            self._finish_named(self._named.pop())
        if self._media is not None:
            self.media.append(self._media)
        if self._form is not None:
            self.forms.append(self._form)


# ---------------------------------------------------------------------------
# Scanner
# ---------------------------------------------------------------------------
class Scanner:
    def __init__(self, root, industry="general", eu=False, sells=False):
        self.root = os.path.abspath(root)
        self.base = self.root if os.path.isdir(self.root) else os.path.dirname(self.root)
        self.industry = industry
        self.eu = eu
        self.sells = sells
        self.f = Findings()
        self.pages = []
        self.third_party = OrderedDict()   # name -> {"category", "pages": set}
        self.images = []
        self.css_vars = {}
        self.policy_hits = {k: set() for k in POLICY_PATTERNS}
        self.pages_with_privacy_link = set()
        self.contact = {"email": False, "phone": False, "address": False}
        self.form_count = 0
        self.has_phone_field = False

    def rel(self, path):
        return os.path.relpath(path, self.base)

    def loc(self, path, line=None):
        return "%s:%s" % (self.rel(path), line) if line else self.rel(path)

    # --- file discovery -----------------------------------------------------
    def walk(self):
        html, css, js, stray = [], [], [], []
        if os.path.isfile(self.root):
            return [self.root], [], [], []
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                low = fn.lower()
                if STRAY_FILE_RE.search(fn):
                    stray.append(p)
                if low.endswith(HTML_EXT):
                    html.append(p)
                elif low.endswith(".css"):
                    css.append(p)
                elif low.endswith((".js", ".mjs")) and not low.endswith(".min.js"):
                    js.append(p)
        return sorted(html), sorted(css), sorted(js), sorted(stray)

    @staticmethod
    def read(path):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except OSError:
            return ""

    # --- main ---------------------------------------------------------------
    def run(self):
        html_files, css_files, js_files, stray = self.walk()
        if not html_files:
            print("No HTML files found under %s" % self.root, file=sys.stderr)

        for p in css_files:
            collect_vars(self.read(p), self.css_vars)
        parsed = []
        for p in html_files:
            src = self.read(p)
            parser = PageParser()
            try:
                parser.feed(src)
                parser.close()
            except Exception as exc:  # malformed HTML shouldn't stop the scan
                self.f.add("S0", "Info", "File could not be fully parsed",
                           "Malformed HTML can also break screen readers.", "Validate the HTML.", self.loc(p))
                print("warn: parse error in %s: %s" % (p, exc), file=sys.stderr)
            parsed.append((p, src, parser))

        global_vars = dict(self.css_vars)
        for p, src, parser in parsed:
            self.pages.append(p)
            page_vars = {}
            for _, css in parser.style_blocks:
                collect_vars(css, page_vars)
            self.css_vars = dict(global_vars)
            self.css_vars.update(page_vars)
            self.check_page(p, src, parser)
        self.css_vars = global_vars
        for p in css_files:
            self.check_css(p, self.read(p))
        for p in js_files:
            self.check_js(p, self.read(p))
        self.check_stray(stray)
        self.check_site()
        return self.f

    # --- per page -----------------------------------------------------------
    def check_page(self, path, src, pp):
        L = lambda line=None: self.loc(path, line)

        # A1 / A2
        if not pp.lang:
            self.f.add("A1", "Medium", "Page is missing the lang attribute",
                       "Screen readers need it to pronounce content correctly.",
                       'Add lang="en" (or the right language) to the <html> tag.', L())
        if not pp.title.strip():
            self.f.add("A2", "Medium", "Page has no title",
                       "The title is the first thing screen reader users hear, and it shows in tabs and search.",
                       "Add a unique, descriptive <title>.", L())

        # A12 viewport
        if pp.viewport is None:
            self.f.add("A12", "Medium", "No viewport meta tag",
                       "Without it the page won't reflow on phones.",
                       'Add <meta name="viewport" content="width=device-width, initial-scale=1">.', L())
        elif re.search(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", pp.viewport, re.I):
            self.f.add("A12", "Medium", "Zoom is disabled in the viewport tag",
                       "Blocking pinch-zoom fails WCAG 1.4.4 and hurts low-vision users.",
                       "Remove user-scalable=no and maximum-scale=1.", L())

        # A3 images
        for img in pp.imgs:
            self.images.append({"page": self.rel(path), "line": img["line"], "src": img["src"],
                                "alt": img["alt"] if img["alt"] is not None else ""})
            if img["alt"] is None and not img["aria_hidden"] and img["role"] not in ("presentation", "none"):
                self.f.add("A3", "High", "Image missing alt text",
                           "Screen readers can't describe it. Missing alt text is the most common item in ADA website lawsuits.",
                           'Add alt text that says what the image shows, or alt="" if it is purely decorative.',
                           L(img["line"]))
            elif img["alt"] and re.search(r"^(image|photo|picture|img|graphic|logo|icon|banner)\s*\d*$|\.(jpe?g|png|gif|webp|svg|avif)$|^(img|dsc|screen ?shot)[_ -]?\d+", img["alt"].strip(), re.I):
                self.f.add("A3", "Medium", "Alt text looks like a filename or a generic word",
                           "Alt like 'image' or 'IMG_1234.jpg' tells a screen reader user nothing.",
                           "Write a real description.", L(img["line"]))

        # W performance: image weight, format, dimensions, lazy loading
        self.check_image_performance(path, pp)

        # A6 form controls
        for c in pp.controls:
            a = c["attrs"]
            labelled = (a.get("aria-label") or a.get("aria-labelledby") or a.get("title") or c["wrapped"]
                        or (a.get("id") and a["id"] in pp.label_for))
            if not labelled:
                if a.get("placeholder"):
                    self.f.add("A6", "High", "Form field uses placeholder text instead of a label",
                               "Placeholders disappear when typing and many screen readers skip them.",
                               "Add a visible <label for=...> tied to the field's id.", L(c["line"]))
                else:
                    self.f.add("A6", "High", "Form field has no label",
                               "Screen reader users can't tell what to enter.",
                               "Add a visible <label for=...> tied to the field's id.", L(c["line"]))
            fname = (a.get("name", "") + " " + a.get("id", "") + " " + a.get("type", "")).lower()
            if c["type"] in ("email", "tel") or re.search(r"\b(email|phone|tel|first|last|fname|lname|full[_-]?name|address|zip|postal)\b", fname):
                if not a.get("autocomplete"):
                    self.f.add("A6", "Low", "Personal-info field has no autocomplete attribute",
                               "WCAG 1.3.5 asks for autocomplete on name, email, phone, and address fields.",
                               'Add autocomplete="email", "tel", "name", etc.', L(c["line"]))

        # A7 links and buttons
        for ln in pp.links:
            href = ln["attrs"].get("href")
            if not ln["name"]:
                self.f.add("A7", "High", "Link has no accessible name",
                           "Screen readers announce it as just 'link'. Usually an icon or image link with no label.",
                           "Add text, alt text on the image inside, or an aria-label.", L(ln["line"]))
            elif re.fullmatch(r"(click here|here|read more|more|learn more|link)\.?", ln["name"].strip(), re.I):
                self.f.add("A7", "Low", "Vague link text",
                           "'Click here' and 'Read more' don't make sense out of context.",
                           "Say where the link goes, or add a visually hidden description.", L(ln["line"]))
            if href is not None:
                if href.strip() in ("#", "") or href.lower().startswith("javascript:"):
                    self.f.add("B4", "Low", "Dead link (href=\"#\" or javascript:)",
                               "Looks clickable but goes nowhere. If it acts as a button, it should be a <button>.",
                               "Point it at a real page or change it to a <button>.", L(ln["line"]))
                self.check_local_link(path, href, ln["line"])
                if href.lower().startswith("mailto:"):
                    self.contact["email"] = True
                if href.lower().startswith("tel:"):
                    self.contact["phone"] = True
            if ln["attrs"].get("target") == "_blank" and "noopener" not in ln["attrs"].get("rel", "") and "noreferrer" not in ln["attrs"].get("rel", ""):
                self.f.add("S5", "Low", 'New-tab link without rel="noopener"',
                           "Older browsers let the opened page control yours.",
                           'Add rel="noopener".', L(ln["line"]))
            blob = (href or "") + " " + ln["name"]
            for key, rx in POLICY_PATTERNS.items():
                if rx.search(blob):
                    self.policy_hits[key].add(self.rel(path))
                    if key == "privacy":
                        self.pages_with_privacy_link.add(self.rel(path))
        for b in pp.buttons:
            if not b["name"]:
                self.f.add("A7", "High", "Button has no accessible name",
                           "Usually an icon-only button. Screen readers just say 'button'.",
                           "Add visible text or an aria-label.", L(b["line"]))

        # A8 headings
        levels = [lvl for _, lvl in pp.headings]
        if pp.headings or pp.text:
            if 1 not in levels:
                self.f.add("A8", "Medium", "Page has no <h1>",
                           "Screen reader users jump by headings. The h1 tells them what the page is.",
                           "Add one <h1> describing the page.", L())
            elif levels.count(1) > 1:
                self.f.add("A8", "Low", "Page has more than one <h1>",
                           "Makes the page outline harder to follow.",
                           "Keep one <h1>. Make the others <h2>.", L())
        prev = 0
        for line, lvl in pp.headings:
            if prev and lvl > prev + 1:
                self.f.add("A8", "Low", "Heading level skipped",
                           "Jumping from h2 to h4 breaks the outline for screen reader users.",
                           "Use the next level down, and style it with CSS.", L(line))
                break
            prev = lvl

        # A9 landmarks
        if pp.text and "main" not in pp.landmarks:
            self.f.add("A9", "Low", "No <main> landmark",
                       "Lets screen reader users skip straight to content.",
                       "Wrap the main content in <main>.", L())

        # A10 media
        for m in pp.media:
            if m["autoplay"] and (m["tag"] == "audio" or not m["muted"]):
                self.f.add("A10", "High", "Media autoplays with sound",
                           "Sound that starts on its own talks over screen readers. WCAG 1.4.2 failure.",
                           "Remove autoplay, or mute it and show controls.", L(m["line"]))
            elif m["autoplay"] and not m["controls"]:
                self.f.add("A10", "Medium", "Autoplaying video has no pause control",
                           "Motion over 5 seconds needs a way to pause it (WCAG 2.2.2).",
                           "Add controls or a visible pause button.", L(m["line"]))
            if m["tag"] == "video" and not m["track"] and not (m["autoplay"] and m["muted"]):
                self.f.add("A10", "Medium", "Video has no captions track",
                           "Deaf and hard-of-hearing users need captions for any video with speech.",
                           "Add a <track kind=\"captions\"> file, or confirm the video has no speech.", L(m["line"]))

        # A18 iframes
        for fr in pp.iframes:
            if not fr["title"].strip():
                self.f.add("A18", "Medium", "Iframe has no title",
                           "Screen readers announce it as an unnamed frame.",
                           'Add title="What this embed is".', L(fr["line"]))

        # Contrast
        for line, css in pp.style_blocks:
            self.check_contrast_css(css, path, line - 1)
        for line, style in pp.inline_styles:
            self.check_contrast_decls(parse_decls(style), path, line, "inline style")

        # Resources: third parties, mixed content
        for line, tag, url in pp.resources:
            if url.lower().startswith("http://") and not re.match(r"http://(localhost|127\.)", url, re.I):
                sev = "High" if tag in ("script", "iframe", "link") else "Medium"
                self.f.add("S1", sev, "Resource loaded over insecure http://",
                           "Browsers block or warn on mixed content, and it can be tampered with.",
                           "Change to https://.", L(line))
            if re.match(r"(?:https?:)?//", url, re.I):
                self.detect_third_party(url, path)
        for line, code in pp.inline_scripts:
            self.detect_in_code(code, path)
            self.check_secrets(code, path, line)
        for line, src, integrity in pp.scripts:
            host = urlparse(src).netloc.lower() if src.startswith(("http", "//")) else ""
            if host and not integrity and re.search(r"cdnjs|jsdelivr|unpkg|code\.jquery", host):
                self.f.add("S4", "Low", "CDN file loaded without an integrity (SRI) hash",
                           "If the CDN is compromised, the file could be swapped.",
                           "Add integrity and crossorigin attributes, or self-host the file.", L(line))
            if "cdn.tailwindcss.com" in src:
                self.f.add("S4", "Medium", "Tailwind Play CDN used in production",
                           "Tailwind says the Play CDN is for development only. It's slow and generates CSS in the browser.",
                           "Build Tailwind into a CSS file before launch.", L(line))

        # Forms
        for form in pp.forms:
            self.check_form(form, path)

        # Text checks
        page_text = " ".join(t for _, t in pp.text)
        for line, t in pp.text:
            m = CLAIM_RE.search(t)
            if m:
                self.f.add("C4", "Medium", "Claim that needs proof on file",
                           "Superlatives, guarantees, and stats are what the FTC and competitors go after.",
                           "Keep a source for each claim, soften it, or remove it.",
                           "%s  \"%s\"" % (L(line), snippet(t, m)), owner="Client")
            m = PLACEHOLDER_RE.search(t)
            if m:
                self.f.add("B3", "High", "Placeholder or dummy content",
                           "Lorem ipsum, fake names, or sample contact info look careless, and fake names in testimonials can count as fake reviews.",
                           "Replace with real content.", "%s  \"%s\"" % (L(line), snippet(t, m)))
            words = set(re.findall(r"[a-z]+", t.lower()))
            if not PLACEHOLDER_RE.search(t) and len(words & FILLER_WORDS) >= 4:
                policy = bool(POLICY_PAGE_RE.search(os.path.basename(path)))
                self.f.add("B3", "Critical" if policy else "High",
                           "Latin filler text on a policy page" if policy else "Latin filler text (template placeholder)",
                           "Template filler that never got replaced. On a policy page it means the site has no real policy, while looking like it does.",
                           "Replace with real content. For policies, start from templates/ and have a lawyer review.",
                           "%s  \"%s\"" % (L(line), re.sub(r"\s+", " ", t).strip()[:60]))
            m = ANON_REVIEW_RE.search(t)
            if m:
                self.f.add("C1", "High", "Review or testimonial signed \"Anonymous\"",
                           "Anonymous reviews can't be verified and look invented. The FTC's fake reviews rule bans made-up testimonials.",
                           "Replace with a real, named testimonial used with permission (first name and last initial is fine), or remove it.",
                           "%s  \"%s\"" % (L(line), snippet(t, m)), owner="Client")
            m = STARS_RE.search(t)
            if m:
                self.f.add("C1", "Medium", "Star rating or review score shown",
                           "Ratings must reflect real, current reviews. Made-up ratings break the FTC fake reviews rule.",
                           "Confirm the source and keep proof, or remove it.",
                           "%s  \"%s\"" % (L(line), snippet(t, m)), owner="Client")
            if EMAIL_RE.search(t):
                self.contact["email"] = True
            if PHONE_RE.search(t):
                self.contact["phone"] = True
            if ADDRESS_RE.search(t):
                self.contact["address"] = True
        for line in sorted(set(pp.review_markers))[:1]:
            self.f.add("C1", "Medium", "Testimonials or reviews section",
                       "Every testimonial must be real, from an actual customer, and used with permission. "
                       "Paid or employee endorsements must say so.",
                       "Confirm each one with the client and keep written permission on file.", L(line), owner="Client")

        for m in COPYRIGHT_RE.finditer(page_text):
            year = int(m.group(2) or m.group(1))
            if 1990 < year < CURRENT_YEAR:
                self.f.add("I8", "Low", "Copyright year is out of date",
                           "Makes the site look unmaintained.",
                           "Update the year, or generate it with a script.", "%s  (%d)" % (L(), year))
            break

        self.check_secrets(src, path, None, html=True)

    # --- performance ----------------------------------------------------------
    def resolve_local(self, page, url):
        u = url.strip()
        if not u or TEMPLATE_RE.search(u) or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", u, re.I):
            return None
        u = unquote(u.split("#")[0].split("?")[0])
        full = os.path.join(self.base, u.lstrip("/")) if u.startswith("/") else os.path.join(os.path.dirname(page), u)
        full = os.path.normpath(full)
        return full if os.path.isfile(full) else None

    def check_image_performance(self, path, pp):
        for i, img in enumerate(pp.imgs):
            local = self.resolve_local(path, img["src"])
            where = self.loc(path, img["line"])
            if local:
                size = os.path.getsize(local)
                rel_img = self.rel(local)
                if size > 1024 * 1024:
                    self.f.add("W1", "High", "Very large image (over 1 MB)",
                               "Big images slow the page, cost mobile visitors data, and hurt search rankings.",
                               "Run scripts/optimize_images.py to resize and convert to WebP.",
                               "%s  %s (%d KB)" % (where, rel_img, size // 1024))
                elif size > 300 * 1024:
                    self.f.add("W1", "Medium", "Large image (over 300 KB)",
                               "Slows page load, especially on phones.",
                               "Run scripts/optimize_images.py to resize and convert to WebP.",
                               "%s  %s (%d KB)" % (where, rel_img, size // 1024))
                if local.lower().endswith((".jpg", ".jpeg", ".png")) and size > 20 * 1024:
                    self.f.add("W2", "Low", "Image could be WebP",
                               "WebP files are usually 25 to 35% smaller than JPG or PNG at the same quality.",
                               "Run scripts/optimize_images.py --update-html.", "%s  %s" % (where, rel_img))
            if img["src"] and not (img["width"] and img["height"]):
                self.f.add("W3", "Low", "Image has no width and height",
                           "The page jumps around as images load (layout shift), which annoys visitors and hurts Core Web Vitals.",
                           "Add width and height attributes with the image's real size.", where)
            if i >= 2 and not img["loading"]:
                self.f.add("W4", "Low", "Image below the fold isn't lazy-loaded",
                           "The browser downloads every image up front, even ones nobody scrolls to.",
                           'Add loading="lazy" to images below the first screen. Never on the hero image.', where)

    # --- helpers --------------------------------------------------------------
    def check_local_link(self, path, href, line):
        h = href.strip()
        if not h or h.startswith(("#", "mailto:", "tel:", "sms:", "javascript:", "data:")) or re.match(r"^[a-z][a-z0-9+.-]*:|^//", h, re.I):
            return
        if TEMPLATE_RE.search(h):
            return
        target = unquote(h.split("#")[0].split("?")[0])
        if not target:
            return
        if target.startswith("/"):
            full = os.path.join(self.base, target.lstrip("/"))
        else:
            full = os.path.join(os.path.dirname(path), target)
        full = os.path.normpath(full)
        candidates = [full, os.path.join(full, "index.html"), full + ".html"]
        if not any(os.path.isfile(c) for c in candidates):
            self.f.add("B4", "Medium", "Broken local link",
                       "Points to a file that doesn't exist in the project.",
                       "Fix the path or remove the link.", "%s  -> %s" % (self.loc(path, line), h))

    def detect_third_party(self, text, path):
        if not text:
            return
        for rx, name, cat in THIRD_PARTY_RE:
            if rx.search(text):
                entry = self.third_party.setdefault(name, {"category": cat, "pages": set()})
                entry["pages"].add(self.rel(path))

    def detect_in_code(self, code, path):
        """Count a tool only when code loads it (a URL) or calls its API, not when copy mentions its name."""
        for m in URL_IN_CODE_RE.finditer(code):
            self.detect_third_party(m.group(0), path)
        for rx, name, cat in CODE_CALLS_RE:
            if rx.search(code):
                self.third_party.setdefault(name, {"category": cat, "pages": set()})["pages"].add(self.rel(path))

    def check_secrets(self, text, path, line, html=False):
        for rx, name, sev in SECRET_RE:
            for m in rx.finditer(text):
                ln = line if line else text.count("\n", 0, m.start()) + 1
                if html and line is None:
                    ln = text.count("\n", 0, m.start()) + 1
                val = m.group(0)
                if name == "Hard-coded credential" and re.search(r"your|example|xxxx|placeholder|changeme", val, re.I):
                    continue
                self.f.add("S2", sev, "Possible secret in code: %s" % name,
                           "Anyone can read code shipped to the browser. Exposed keys get abused within hours.",
                           "Remove it, rotate the key now, and keep secrets on a server or in environment variables.",
                           "%s  (%s...)" % (self.loc(path, ln), val[:8]))

    def check_form(self, form, path):
        self.form_count += 1
        L = self.loc(path, form["line"])
        text = " ".join(form["text"]).lower()
        names = " ".join((c["attrs"].get("name", "") + " " + c["attrs"].get("id", "") + " " +
                          c["attrs"].get("placeholder", "") + " " + c["type"]) for c in form["controls"]).lower()
        collects_personal = bool(re.search(r"email|tel|phone|name|address", names))
        has_phone = bool(re.search(r"\btel\b|phone|mobile|cell", names))
        if has_phone:
            self.has_phone_field = True
        has_privacy_link = any(re.search(r"privacy", (l["attrs"].get("href", "") + l["name"]), re.I) for l in form["links"])

        if form["action"].lower().startswith("http://"):
            self.f.add("F6", "Critical", "Form submits over insecure http://",
                       "Anything typed can be intercepted.", "Change the form action to https://.", L)
        if SENSITIVE_FIELD_RE.search(names):
            sev = "Critical" if self.industry in SENSITIVE_INDUSTRIES else "High"
            self.f.add("P10", sev, "Form asks for sensitive information",
                       "SSNs, birth dates, account numbers, and health or student details need a secure, compliant tool, not a basic form.",
                       "Remove the field, or move it to a secure portal or compliant form tool (with a BAA for health).",
                       "%s  (fields: %s)" % (L, snippet(names, SENSITIVE_FIELD_RE.search(names), 40)))
        if collects_personal and not has_privacy_link:
            self.f.add("F2", "Medium", "Form collects personal info with no privacy link nearby",
                       "People should see how their info is used before they submit.",
                       "Add a short note with a link to the privacy policy next to the submit button.", L)
        for c in form["controls"]:
            if c["type"] == "checkbox" and "checked" in c["attrs"]:
                label = (c["attrs"].get("name", "") + " " + c["attrs"].get("id", "")).lower()
                self.f.add("F1", "High", "Checkbox is pre-checked",
                           "Pre-checked marketing or consent boxes don't count as consent under most laws.",
                           "Leave consent checkboxes unchecked by default.", "%s  (%s)" % (self.loc(path, c["line"]), label.strip() or "checkbox"))
        if has_phone and not re.search(r"msg|message|text|sms", text):
            self.f.add("F3", "Info", "Form collects a phone number",
                       "If this number will ever get marketing texts, the TCPA requires clear written consent first.",
                       "If texting is planned, add the SMS consent checkbox from templates/form-consent-language.md.", L)

    def check_contrast_css(self, css, path, line_offset=0):
        for selector, block, line in css_rules(css):
            if selector.startswith("@"):
                continue
            self.check_contrast_decls(parse_decls(block), path, line_offset + line, selector[:60])

    def check_contrast_decls(self, decls, path, line, label):
        fg = parse_color(decls.get("color"), self.css_vars) if "color" in decls else None
        bg_raw = decls.get("background-color") or decls.get("background")
        bg = background_color(bg_raw, self.css_vars) if bg_raw else None
        if not fg or not bg:
            return
        ratio = contrast(fg, bg)
        if ratio < 3:
            self.f.add("A4", "High", "Text color contrast fails (under 3:1)",
                       "Too faint for many readers, even at large sizes. Fails WCAG 1.4.3.",
                       "Darken the text or lighten the background to at least 4.5:1.",
                       "%s  %s  (%.2f:1)" % (self.loc(path, line), label, ratio))
        elif ratio < 4.5:
            self.f.add("A4", "Medium", "Text contrast below 4.5:1",
                       "Passes only for large text (24px, or 18.66px bold). Fails for normal body text.",
                       "Confirm the text is large, or adjust the colors to reach 4.5:1.",
                       "%s  %s  (%.2f:1)" % (self.loc(path, line), label, ratio))

    def check_css(self, path, css):
        self.check_contrast_css(css, path)
        for m in re.finditer(r"url\(\s*['\"]?(http://[^)'\"]+)", css):
            self.f.add("S1", "Medium", "Resource loaded over insecure http://",
                       "Browsers block or warn on mixed content.", "Change to https://.",
                       self.loc(path, css.count("\n", 0, m.start()) + 1))
        for m in re.finditer(r"@import\s+url\(\s*['\"]?([^)'\"]+)|@import\s+['\"]([^'\"]+)", css):
            self.detect_third_party(m.group(1) or m.group(2), path)
        if re.search(r"outline\s*:\s*(none|0)\b", css) and not re.search(r":focus-visible", css):
            self.f.add("A5", "Medium", "Focus outline removed with no replacement found",
                       "Keyboard users can't see where they are on the page.",
                       "Keep a visible focus style, e.g. :focus-visible { outline: 2px solid ... }.", self.loc(path))

    def check_js(self, path, code):
        self.detect_in_code(code, path)
        self.check_secrets(code, path, None)

    def check_stray(self, stray):
        for p in stray:
            fn = os.path.basename(p)
            sev = "Critical" if fn.lower().startswith(".env") else ("Medium" if re.search(r"\.(sql|zip|tar|gz|bak|log)$", fn, re.I) else "Low")
            self.f.add("S3", sev, "Stray file that probably shouldn't be published",
                       "Duplicates, backups, and system files are public on most hosts. They can leak drafts, data, or secrets.",
                       "Delete it, or add it to .gitignore if it's needed locally.", self.rel(p))

    # --- site-level -----------------------------------------------------------
    def check_site(self):
        cats = {}
        for name, d in self.third_party.items():
            cats.setdefault(d["category"], []).append(name)
        tracking = [n for c in TRACKING_CATEGORIES for n in cats.get(c, [])]
        has_consent = bool(cats.get("consent"))
        sensitive = self.industry in SENSITIVE_INDUSTRIES
        pages = len(self.pages)

        # Session replay
        for name in cats.get("session-replay", []):
            self.f.add("T3", "Critical" if sensitive else "High", "Session recording tool: %s" % name,
                       "Session replay records clicks and typing. It's a top target for wiretap (CIPA) class actions.",
                       "Remove it, or disclose it in the privacy policy and load it only after consent. Mask all form fields.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]), owner="Client")
        for name in cats.get("chat", []):
            self.f.add("T3", "High" if sensitive else "Medium", "Chat or marketing widget: %s" % name,
                       "Chat tools that record conversations or track visitors are a wiretap-lawsuit target.",
                       "Disclose it in the privacy policy, show a notice before chat starts, and check the vendor's recording settings.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]), owner="Client")
        for name in cats.get("ad-pixel", []):
            self.f.add("T4", "Critical" if sensitive else "High", "Advertising pixel: %s" % name,
                       "Ad pixels share visitor data with ad platforms. On health, finance, school, or video pages they drive "
                       "HIPAA, GLBA, VPPA, and state privacy lawsuits. In privacy-law states this can count as 'selling or sharing.'",
                       "Keep it off sensitive pages, disclose it, add an opt-out (\"Do Not Sell or Share\"), and load it only after consent for EU visitors. Have a lawyer review.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]), owner="Lawyer")
        if tracking and not has_consent:
            sev = "High" if (self.eu or sensitive or cats.get("ad-pixel") or cats.get("session-replay")) else "Medium"
            self.f.add("T2", sev, "Tracking tools found but no consent manager detected",
                       "Tools found: %s. EU/UK visitors need opt-in before these load. US privacy-law states need disclosure and an opt-out for ad tracking." % ", ".join(sorted(tracking)),
                       "Remove what isn't needed, switch to cookieless analytics, or add a consent tool that actually blocks scripts until consent (see tools.md).")
        if cats.get("tag-manager"):
            self.f.add("T1", "Info", "Google Tag Manager present",
                       "GTM can load other trackers that don't appear in the code.",
                       "Open the GTM container and list every tag it fires. Check the live site's Network tab.", owner="Build")
        for name in cats.get("video-youtube", []):
            self.f.add("T5", "Low", "YouTube embed not in privacy mode",
                       "Standard YouTube embeds set tracking cookies on page load.",
                       "Change youtube.com/embed to youtube-nocookie.com/embed, or use click-to-load.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]))
        for name in cats.get("video-vimeo", []):
            self.f.add("T5", "Low", "Vimeo embed", "Vimeo sets cookies unless told not to.",
                       "Add dnt=1 to the Vimeo URL.", ", ".join(sorted(self.third_party[name]["pages"])[:5]))
        for name in cats.get("fonts-google", []):
            self.f.add("T6", "Medium" if self.eu else "Low", "Google Fonts loaded from Google's servers",
                       "Sends every visitor's IP address to Google. A German court ruled this violates GDPR.",
                       "Self-host the font files (google-webfonts-helper makes this easy).",
                       "%d page(s)" % len(self.third_party[name]["pages"]))
        for name in cats.get("fonts-adobe", []):
            self.f.add("I2", "Info", "Adobe Fonts in use",
                       "Adobe Fonts only work while the subscription that owns the project is active.",
                       "Make sure the client (not the builder) owns the Adobe account, or license the fonts directly.", owner="Client")
        for name in cats.get("maps", []):
            self.f.add("T7", "Low" if not self.eu else "Medium", "Map embed: %s" % name,
                       "Map embeds set cookies and send visitor data to the provider.",
                       "Disclose in the privacy policy. For EU audiences, use click-to-load or a static map image.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]))
        for name in cats.get("social", []):
            self.f.add("T7", "Low", "Social or media embed: %s" % name,
                       "Social embeds track visitors for the platform.",
                       "Disclose in the privacy policy. Consider a linked image instead.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]))
        for name in cats.get("captcha", []):
            self.f.add("F5", "Low", "CAPTCHA: %s" % name,
                       "Puzzle CAPTCHAs can block disabled users, and reCAPTCHA sends data to Google.",
                       "Consider Cloudflare Turnstile or a honeypot field. Disclose it in the privacy policy.")
        for name in cats.get("overlay", []):
            self.f.add("A16", "High", "Accessibility overlay widget: %s" % name,
                       "Overlays don't fix the code. Sites using them still get sued, and the FTC fined accessiBe $1M in 2025.",
                       "Remove the widget and fix the underlying issues.",
                       ", ".join(sorted(self.third_party[name]["pages"])[:5]), owner="Client")
        pay_pages = sorted({pg for n in cats.get("payments", []) for pg in self.third_party[n]["pages"]})
        auto_sells = bool(pay_pages) and not self.sells
        if pay_pages:
            self.sells = True

        collects = bool(tracking or self.form_count or cats.get("forms") or cats.get("payments"))

        # Policies
        if not self.policy_hits["privacy"]:
            self.f.add("P1", "High" if collects else "Medium", "No link to a privacy policy found",
                       "California's CalOPPA requires a posted privacy policy for any commercial site collecting personal info from Californians, including analytics.",
                       "Draft one from templates/privacy-policy.md, have a lawyer review it, and link it in every page footer.", owner="Lawyer")
        elif pages > 1:
            missing = [self.rel(p) for p in self.pages if self.rel(p) not in self.pages_with_privacy_link]
            if missing and len(missing) < pages:
                for m in missing:
                    self.f.add("P1", "Medium", "Page has no privacy policy link",
                               "The policy should be reachable from every page, usually the footer.",
                               "Add the privacy link to the shared footer.", m)
        if not self.policy_hits["accessibility"]:
            self.f.add("A15", "Medium", "No accessibility statement found",
                       "A statement with a contact method shows good faith and gives people a way to report problems before they sue.",
                       "Add one from templates/accessibility-statement.md and link it in the footer.")
        if tracking and not self.policy_hits["cookie"]:
            self.f.add("T8", "Medium", "Trackers found but no cookie policy or cookie settings link",
                       "Visitors should be able to see what's tracking them and change it.",
                       "Add a cookie policy (templates/cookie-policy.md) or a consent tool's cookie settings link.")
        if not self.policy_hits["terms"]:
            sev = "High" if self.sells else "Low"
            self.f.add("B6", sev, "No terms of use found",
                       "Terms set the rules for using the site and limit liability. Essential if selling or allowing accounts.",
                       "Draft from templates/terms-of-use.md and have a lawyer review.", owner="Lawyer")
        if self.sells and not self.policy_hits["refund"]:
            self.f.add("E1", "High" if auto_sells else "Critical", "Site takes payments but no refund or return policy found",
                       "Customers must see refund terms before buying. Some states default to a full refund right if none is posted."
                       + (" (Auto-detected from a payment tool. Ignore if this isn't a live checkout.)" if auto_sells else ""),
                       "Get the terms from the client and publish a policy (templates/refund-policy.md).",
                       ", ".join(pay_pages[:5]) or None, owner="Client")
        if cats.get("ad-pixel") and not self.policy_hits["do_not_sell"]:
            self.f.add("P4", "High", "Ad pixels found but no \"Do Not Sell or Share\" or opt-out link",
                       "In California and other privacy-law states, sharing data with ad platforms can require an opt-out link.",
                       "Have a lawyer confirm which laws apply, then add the link and honor the GPC signal.", owner="Lawyer")

        # Business details
        missing = [k for k, v in self.contact.items() if not v]
        if missing:
            self.f.add("B1", "Medium", "Business contact details not found: %s" % ", ".join(missing),
                       "Real contact info builds trust and is required on many sites (sales, email marketing, EU sites).",
                       "Add the legal business name, email, phone, and mailing address in the footer or contact page.", owner="Client")

        # Images
        if self.images:
            self.f.add("I1", "Info", "%d image references to license-check" % len(self.images),
                       "Unlicensed images lead to copyright demand letters, often $500 to $5,000+ per image.",
                       "Fill in image-license-log.csv with the source and license for each image.", owner="Client")

        # Industry reminders
        reminders = {
            "finance": ("X1", "Credit union or bank disclosures: NCUA/FDIC statement, Equal Housing logo, Reg Z/Reg DD rate ads, GLBA notice. Compliance officer must sign off."),
            "school": ("X2", "School checks: FERPA, student photo releases, nondiscrimination notices, COPPA if under-13 features."),
            "public-school": ("X2", "Public school: DOJ ADA Title II rule requires WCAG 2.1 AA (deadlines April 2026/2027, verify). Plus FERPA, photo releases, Title IX/504 notices."),
            "health": ("X5", "Health checks: no pixels on patient pages, HIPAA-compliant forms with a BAA, state consumer health data laws."),
            "nonprofit": ("X4", "Nonprofit checks: 501(c)(3) language, state charitable solicitation disclosures on donation pages, donor privacy."),
            "church": ("X3", "Church checks: photo consent for minors, CCLI streaming license, donation language."),
            "government": ("X6", "Government checks: DOJ Title II rule, Section 508, plain language, translations, records rules."),
            "ecommerce": ("E", "Commerce checks: refund policy, terms of sale, all-in pricing, auto-renewal rules, hosted checkout."),
        }
        if self.industry in reminders:
            cid, text = reminders[self.industry]
            self.f.add(cid, "Info", "Industry module to review manually", text,
                       "Walk the %s section of references/checklist.md." % cid, owner="Client")


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
def snippet(text, m, width=60):
    if not m:
        return ""
    s = max(0, m.start() - width // 2)
    e = min(len(text), m.end() + width // 2)
    return re.sub(r"\s+", " ", text[s:e]).strip()


CATEGORY_LABELS = {
    "analytics": "Analytics (uses cookies)", "analytics-cookieless": "Analytics (cookieless)",
    "tag-manager": "Tag manager", "session-replay": "Session recording", "ad-pixel": "Advertising pixel",
    "chat": "Chat / marketing widget", "video-youtube": "Video embed", "video-vimeo": "Video embed",
    "video": "Video embed", "video-ok": "Video embed (privacy mode)", "maps": "Map embed",
    "fonts-google": "Web fonts (remote)", "fonts-adobe": "Web fonts (subscription)", "fonts": "Web fonts",
    "forms": "Forms / scheduling", "payments": "Payments / donations", "social": "Social / media embed",
    "captcha": "CAPTCHA", "captcha-ok": "CAPTCHA (privacy-friendly)", "cdn": "Code CDN",
    "cdn-dev": "Dev-only CDN", "consent": "Consent manager / policy tool", "overlay": "Accessibility overlay (avoid)",
}


def write_reports(scanner, out_dir, max_locs):
    os.makedirs(out_dir, exist_ok=True)
    findings = scanner.f.sorted()
    counts = {s: 0 for s in SEVERITIES}
    for f in findings:
        counts[f["severity"]] += 1

    md = []
    md.append("# Automated Scan Results\n")
    md.append("- **Scanned:** `%s`" % scanner.root)
    md.append("- **Pages:** %d" % len(scanner.pages))
    md.append("- **Date:** %s" % datetime.date.today().isoformat())
    md.append("- **Industry:** %s | **EU/UK audience:** %s | **Takes payments:** %s" %
              (scanner.industry, "yes" if scanner.eu else "no", "yes" if scanner.sells else "no"))
    md.append("")
    md.append("> This is a heuristic scan. It finds likely problems, not every problem, and some findings will be false positives. "
              "Verify each one, then finish the manual checks in references/checklist.md. Keep this report private.\n")
    md.append("## Summary\n")
    md.append("| Severity | Findings |\n|---|---|")
    for s in SEVERITIES:
        md.append("| %s | %d |" % (s, counts[s]))
    md.append("")

    md.append("## Third-party tools detected\n")
    if scanner.third_party:
        md.append("| Tool | Type | Pages |\n|---|---|---|")
        for name, d in sorted(scanner.third_party.items(), key=lambda kv: kv[1]["category"]):
            md.append("| %s | %s | %d |" % (name, CATEGORY_LABELS.get(d["category"], d["category"]), len(d["pages"])))
        md.append("\nEvery tool here belongs in the privacy policy. Tag managers can load more tools at runtime, so also check the live site's Network tab.\n")
    else:
        md.append("None found in the code. Still check the live site, since hosts and tag managers can inject scripts.\n")

    md.append("## Findings\n")
    for sev in SEVERITIES:
        group = [f for f in findings if f["severity"] == sev]
        if not group:
            continue
        md.append("### %s\n" % sev)
        for f in group:
            md.append("#### [%s] %s" % (f["check"], f["title"]))
            md.append("- **Why it matters:** %s" % f["why"])
            md.append("- **Fix:** %s" % f["fix"])
            md.append("- **Owner:** %s" % f["owner"])
            locs = f["locations"]
            if locs:
                md.append("- **Where** (%d):" % len(locs))
                for l in locs[:max_locs]:
                    md.append("  - `%s`" % l.replace("`", "'"))
                if len(locs) > max_locs:
                    md.append("  - ...and %d more (see scan-results.json)" % (len(locs) - max_locs))
            md.append("")

    md.append("## What this scan can't check\n")
    md.append("- Whether claims are true and reviews are real")
    md.append("- Whether images, fonts, and logos are licensed")
    md.append("- Whether the privacy policy matches what the business actually does")
    md.append("- Keyboard flow, focus order, and screen reader experience (test by hand)")
    md.append("- Contrast for colors set by JavaScript, images, or classes split across files")
    md.append("- Scripts loaded at runtime by tag managers, hosts, or plugins")
    md.append("- Industry disclosures and local laws (see the X modules in the checklist)")
    md.append("")

    with open(os.path.join(out_dir, "scan-report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))

    data = {
        "root": scanner.root, "date": datetime.date.today().isoformat(), "pages": len(scanner.pages),
        "industry": scanner.industry, "eu": scanner.eu, "sells": scanner.sells, "counts": counts,
        "third_party": {n: {"category": d["category"], "pages": sorted(d["pages"])} for n, d in scanner.third_party.items()},
        "findings": findings,
        "facts": {
            "pages": [scanner.rel(p) for p in scanner.pages],
            "form_count": scanner.form_count,
            "has_phone_field": scanner.has_phone_field,
            "image_count": len(scanner.images),
            "categories": sorted({d["category"] for d in scanner.third_party.values()}),
            "policies_found": sorted(k for k, v in scanner.policy_hits.items() if v),
            "contact_found": scanner.contact,
        },
    }
    with open(os.path.join(out_dir, "scan-results.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)

    with open(os.path.join(out_dir, "image-license-log.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["page", "line", "image_src", "alt_text", "source (where it came from)",
                    "license type", "proof (link or receipt)", "people shown? release on file?", "notes"])
        seen = set()
        for img in scanner.images:
            key = (img["page"], img["src"])
            if key in seen:
                continue
            seen.add(key)
            w.writerow([img["page"], img["line"], img["src"][:300], img["alt"], "", "", "", "", ""])
    return counts


def main():
    ap = argparse.ArgumentParser(description="Static legal-risk and accessibility scanner for websites.")
    ap.add_argument("path", help="Site folder or a single HTML file")
    ap.add_argument("--out", default=None, help="Output folder (default: ./.audit next to the site, outside the web root if possible)")
    ap.add_argument("--industry", default="general", choices=INDUSTRIES)
    ap.add_argument("--eu", action="store_true", help="Site targets EU/UK visitors")
    ap.add_argument("--sells", action="store_true", help="Site takes payments or donations")
    ap.add_argument("--max-locations", type=int, default=15, help="Locations listed per finding in the markdown report")
    args = ap.parse_args()

    if not os.path.exists(args.path):
        print("Path not found: %s" % args.path, file=sys.stderr)
        sys.exit(2)

    scanner = Scanner(args.path, industry=args.industry, eu=args.eu, sells=args.sells)
    scanner.run()
    out = args.out or os.path.join(scanner.base, ".audit")
    counts = write_reports(scanner, out, args.max_locations)

    print("Scanned %d page(s). Findings: %s" % (len(scanner.pages), ", ".join("%s %d" % (s, counts[s]) for s in SEVERITIES)))
    print("Report: %s" % os.path.join(out, "scan-report.md"))
    print("Keep the report private. Don't publish it with the site.")
    sys.exit(1 if counts["Critical"] else 0)


if __name__ == "__main__":
    main()
