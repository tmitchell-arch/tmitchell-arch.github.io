#!/usr/bin/env python3
"""
Mitchell Strategies Website Audit Tool: report builder.

Turns scan results, the fix log, and the image optimizer report into a
client-ready audit report, as Markdown and as a print-ready HTML page
(open it in a browser and print to PDF).

Usage:
  python3 build_report.py --scan AFTER.json [--before BEFORE.json] [--fixes fix-log.json]
                          [--images images.json] --client "Client Name" --site "https://..."
                          [--out DIR] [--sms] [--subscriptions] [--kids] [--accounts]
                          [--user-content] [--eu] [--canada] [--email-marketing]

The fix log is a JSON list the auditor keeps while fixing. Each entry:
  {"check": "A3", "title": "Wrote alt text for 134 images", "where": "nslfcu pages",
   "status": "Fixed", "owner": "Build", "question": "optional question for the client",
   "notes": "optional"}
Status is one of: Fixed, Drafted, Needs input, Open, Not applicable.

Python 3.8+, standard library only.
"""

import argparse
import datetime
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(HERE, "..", "references", "lawyer-questions.md")
SEVERITIES = ["Critical", "High", "Medium", "Low", "Info"]
SENSITIVE_INDUSTRIES = {"health", "finance", "school", "public-school"}
TRACKING = {"analytics", "tag-manager", "session-replay", "ad-pixel", "chat"}
VIDEO = {"video-youtube", "video-vimeo", "video", "video-ok"}

DOCS = [
    # key, label, check id, scanner policy key
    ("privacy", "Privacy policy", "P1", "privacy"),
    ("terms", "Terms of use", "B6", "terms"),
    ("cookie", "Cookie policy", "T8", "cookie"),
    ("accessibility", "Accessibility statement", "A15", "accessibility"),
    ("refund", "Refund / return policy", "E1", "refund"),
    ("consent", "Form and SMS consent language", "F2", None),
]

TOOL_TIPS = {
    "A": "Accessibility: axe DevTools or WAVE on every page template, plus a VoiceOver or NVDA pass on the main flows. For high-risk clients, a professional audit (Level Access, Deque, TPGi, or a certified independent auditor).",
    "W": "Speed: PageSpeed Insights on the live home page. Keep using the built-in image optimizer for new images.",
    "T": "Tracking: Blacklight (themarkup.org/blacklight) on the live site to confirm what loads. If a consent tool is needed: CookieYes, Cookiebot, or Osano.",
    "P": "Policies: Termageddon or iubenda keep policies updated as laws change. The lawyer still reviews the final version.",
    "I": "Image rights: TinEye or Google Lens for unknown images. Keep the image license log with the client's records.",
    "S": "Security: Mozilla HTTP Observatory and SSL Labs on the live domain. MXToolbox for email authentication (SPF, DKIM, DMARC).",
    "F": "Forms and texts: a texting provider with built-in compliance (Twilio, SimpleTexting) and 10DLC registration if SMS is used.",
}

CANT_CHECK = [
    "Whether claims are true and reviews are real (the client confirms)",
    "Whether every image, font, and logo is licensed (the client confirms with the license log)",
    "Whether the privacy policy matches what the business actually does with data",
    "A perfect automated score isn't a pass. Hands-on keyboard and screen reader testing is listed in the fix log if it was done.",
    "Scripts added later by tag managers, hosting platforms, or plugins",
    "Behavior behind logins or in third-party tools (payment, booking, donation pages)",
    "Legal conclusions. Items marked Lawyer need a qualified attorney.",
]


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
def load_json(path, default=None):
    if not path:
        return default
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def counts(scan):
    c = {s: 0 for s in SEVERITIES}
    for f in scan.get("findings", []):
        c[f["severity"]] += 1
    return c


def triggers_for(scan, fixes, args):
    facts = scan.get("facts", {})
    cats = set(facts.get("categories") or [d["category"] for d in scan.get("third_party", {}).values()])
    checks = {f["check"] for f in scan.get("findings", [])} | {f.get("check", "") for f in fixes}
    industry = scan.get("industry", "general")
    t = {"always", "industry:%s" % industry}
    if facts.get("form_count") or "forms" in cats or checks & {"F1", "F2", "F3", "P10"}:
        t.add("forms")
    if cats & TRACKING:
        t.add("tracking")
    for c in ("ad-pixel", "session-replay", "chat"):
        if c in cats:
            t.add(c)
    if cats & {"analytics", "tag-manager"}:
        t.add("analytics")
    if cats & VIDEO:
        t.add("video")
    if scan.get("sells") or "payments" in cats:
        t.add("sells")
    if industry in ("nonprofit", "church") or any(n == "Donation platform" for n in scan.get("third_party", {})):
        t.add("donations")
    if "P10" in checks or industry in SENSITIVE_INDUSTRIES:
        t.add("sensitive-data")
    if "C1" in checks:
        t.add("testimonials")
    if "C4" in checks:
        t.add("claims")
    if args.sms or facts.get("has_phone_field"):
        t.add("sms")
    if industry in ("school", "public-school") or args.kids:
        t.add("kids")
    for flag in ("subscriptions", "accounts", "eu", "canada"):
        if getattr(args, flag) or (flag == "eu" and scan.get("eu")):
            t.add(flag)
    if args.user_content:
        t.add("user-content")
    if args.email_marketing:
        t.add("email-marketing")
    return t


def load_questions(triggers):
    """Parse lawyer-questions.md. Returns [(section, [questions])]."""
    out, section = [], None
    try:
        text = open(QUESTIONS_FILE, "r", encoding="utf-8").read()
    except OSError:
        return out
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+)", line)
        if m:
            section = m.group(1).strip()
            continue
        m = re.match(r"^-\s*\[([^\]]+)\]\s*(.+)", line)
        if m and section:
            tags = {x.strip() for x in m.group(1).split(",")}
            if tags & triggers:
                if not out or out[-1][0] != section:
                    out.append((section, []))
                out[-1][1].append(m.group(2).strip())
    return out


def human(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%.0f %s" if unit in ("B", "KB") else "%.1f %s") % (n, unit)
        n /= 1024


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


# ---------------------------------------------------------------------------
# Markdown report
# ---------------------------------------------------------------------------
def build_markdown(args, scan, before, fixes, images):
    today = datetime.date.today()
    after_c = counts(scan)
    before_c = counts(before) if before else None
    fixed = [f for f in fixes if f.get("status") in ("Fixed", "Drafted")]
    open_fix = [f for f in fixes if f.get("status") in ("Open", "Needs input")]
    findings = [f for f in scan.get("findings", []) if f["severity"] != "Info"]
    facts = scan.get("facts", {})
    cats = set(facts.get("categories", []))
    trig = triggers_for(scan, fixes, args)
    md = []
    w = md.append

    w("# Website Audit: %s\n" % args.client)
    w("**Site:** %s  " % args.site)
    w("**Audited:** %s  " % today.strftime("%B %-d, %Y"))
    w("**Prepared by:** %s  " % args.auditor)
    w("**Mode:** %s  " % args.mode)
    mods = ["Core"]
    if scan.get("sells"):
        mods.append("Commerce")
    if scan.get("industry", "general") != "general":
        mods.append("Industry: %s" % scan["industry"])
    w("**Modules checked:** %s\n" % ", ".join(mods))
    w("> This audit lowers risk. It doesn't guarantee legal compliance or prevent lawsuits. "
      "Items marked Lawyer need review by a qualified attorney. Keep this report private. Don't publish it on the website.\n")

    # Summary
    w("## Summary\n")
    if after_c["Critical"]:
        rec = "Not ready. Critical items are still open."
    elif after_c["High"]:
        rec = "Ready after the open High items are done."
    else:
        rec = "Ready to launch once the client and lawyer items below are signed off."
    parts = ["We checked %d page(s) for legal risk, accessibility, privacy, and speed." % len(facts.get("pages", [])) if facts.get("pages") else
             "We checked the site for legal risk, accessibility, privacy, and speed."]
    if fixed:
        parts.append("We fixed or drafted %d item(s)." % len(fixed))
    open_total = sum(after_c[s] for s in ("Critical", "High", "Medium", "Low")) + len(open_fix)
    parts.append("%d item(s) are still open, and each one below says who owns it." % open_total)
    w(" ".join(parts) + "\n")
    w("| Severity | %sOpen now |" % ("Found at start | " if before_c else ""))
    w("|---|%s---|" % ("---|" if before_c else ""))
    for s in ("Critical", "High", "Medium", "Low"):
        w("| %s | %s%d |" % (s, ("%d | " % before_c[s]) if before_c else "", after_c[s]))
    w("\n**Launch recommendation:** %s\n" % rec)

    # What we fixed
    w("## What we fixed\n")
    if fixed:
        w("| ID | What we did | Where | Status |\n|---|---|---|---|")
        for f in fixed:
            w("| %s | %s | %s | %s |" % (cell(f.get("check", "")), cell(f.get("title", "")), cell(f.get("where", "")), cell(f.get("status", ""))))
        w("")
    else:
        w("No fixes logged yet.\n")

    # Before and after
    rows = []
    if before_c:
        b = before_c["Critical"] + before_c["High"]
        a = after_c["Critical"] + after_c["High"]
        rows.append(("Critical + High findings", b, a))
        rows.append(("All findings", sum(before_c[s] for s in SEVERITIES[:4]), sum(after_c[s] for s in SEVERITIES[:4])))
    if images and images.get("total_before"):
        tb, ta = images["total_before"], images["total_after"]
        rows.append(("Weight of converted images", human(tb), "%s (%d%% smaller)" % (human(ta), round(100 * (tb - ta) / tb))))
    for label, b, a in (args.metric or []):
        rows.append((label, b, a))
    if rows:
        w("### Before and after\n")
        w("| Measure | Before | After |\n|---|---|---|")
        for r in rows:
            w("| %s | %s | %s |" % tuple(cell(x) for x in r))
        w("")

    # Still open
    w("## What's still open\n")
    if not findings and not open_fix:
        w("Nothing open from the automated scan. The manual and lawyer items below still apply.\n")
    for f in open_fix:
        w("#### [%s] %s" % (f.get("check", ""), f.get("title", "")))
        if f.get("where"):
            w("- **Where:** %s" % f["where"])
        if f.get("notes"):
            w("- **Notes:** %s" % f["notes"])
        w("- **Owner:** %s" % f.get("owner", "Client"))
        w("- **Status:** %s\n" % f.get("status"))
    for sev in ("Critical", "High", "Medium"):
        group = [f for f in findings if f["severity"] == sev]
        if not group:
            continue
        w("### %s\n" % sev)
        for f in group:
            w("#### [%s] %s" % (f["check"], f["title"]))
            locs = f.get("locations", [])
            if locs:
                shown = ", ".join("`%s`" % l.replace("`", "'") for l in locs[:5])
                more = " and %d more" % (len(locs) - 5) if len(locs) > 5 else ""
                w("- **Where:** %s%s" % (shown, more))
            w("- **Why it matters:** %s" % f["why"])
            w("- **Fix:** %s" % f["fix"])
            w("- **Owner:** %s" % f["owner"])
            w("- **Status:** Open\n")
    low = [f for f in findings if f["severity"] == "Low"]
    if low:
        w("### Low\n")
        w("| ID | Item | Count | Fix |\n|---|---|---|---|")
        for f in low:
            w("| %s | %s | %d | %s |" % (f["check"], cell(f["title"]), max(1, len(f.get("locations", []))), cell(f["fix"])))
        w("")

    # Third parties
    w("## Third-party tools on the site\n")
    tp = scan.get("third_party", {})
    if tp:
        w("| Tool | Type | Pages | In privacy policy? |\n|---|---|---|---|")
        for name, d in sorted(tp.items(), key=lambda kv: kv[1]["category"]):
            w("| %s | %s | %d | Confirm |" % (cell(name), d["category"].replace("-", " "), len(d["pages"])))
        w("\nEvery tool here should be named in the privacy policy. Tools added later through a tag manager or plugin won't show up in a code scan.\n")
    else:
        w("No third-party tools found in the code. Confirm on the live site.\n")

    # Documents
    w("## Documents\n")
    w("| Document | Status | Notes |\n|---|---|---|")
    found = set(facts.get("policies_found", []))
    for key, label, check, pkey in DOCS:
        logged = [f for f in fixes if f.get("check") == check]
        if logged:
            status = logged[-1].get("status", "")
            note = logged[-1].get("where", "")
        elif pkey and pkey in found:
            status, note = "On the site", "Review that it's current"
        elif key == "refund" and not scan.get("sells"):
            status, note = "Not needed", "Site doesn't take payments"
        elif key == "cookie" and not (cats & TRACKING):
            status, note = "Not needed yet", "Needed if tracking tools are added"
        elif key == "consent":
            status, note = ("Check forms", "See form findings") if "forms" in trig else ("Not needed", "No forms found")
        else:
            status, note = "Missing", "Template in the audit tool"
        w("| %s | %s | %s |" % (label, cell(status), cell(note)))
    w("")

    # Client questions
    qs = [f["question"] for f in fixes if f.get("question")]
    w("## Questions for the client\n")
    if qs:
        for i, q in enumerate(qs, 1):
            w("%d. %s" % (i, q))
    else:
        w("1. Please confirm the business name, address, phone, and email shown on the site.")
        w("2. Please confirm you have rights to every image, logo, and testimonial on the site.")
        w("3. Please confirm which analytics, marketing, and form tools you use or plan to add.")
    w("")

    # Lawyer packet
    w("## Lawyer review packet\n")
    drafts = [f for f in fixes if f.get("status") == "Drafted"]
    w("**Send the attorney:**\n")
    for f in drafts:
        w("- %s%s" % (f.get("title", ""), (" (%s)" % f["where"]) if f.get("where") else ""))
    w("- This audit report\n")
    w("**Questions to ask:**\n")
    n = 0
    for section, items in load_questions(trig):
        w("*%s*\n" % section)
        for q in items:
            n += 1
            w("%d. %s" % (n, q))
        w("")

    # Tools
    prefixes = {f["check"][0] for f in findings} | {f.get("check", " ")[0] for f in open_fix}
    tips = [TOOL_TIPS[p] for p in "AWTPISF" if p in prefixes]
    if tips:
        w("## Recommended tools\n")
        for t in tips:
            w("- %s" % t)
        w("")

    w("## What this audit can't confirm\n")
    for c in CANT_CHECK:
        w("- %s" % c)
    w("")

    nxt = today.replace(year=today.year + 1) if not (today.month == 2 and today.day == 29) else today + datetime.timedelta(days=365)
    w("## Next audit\n")
    w("By %s, or sooner if the site adds a tracking tool, form, payment flow, new market, or new industry claim.\n" % nxt.strftime("%B %Y"))
    return "\n".join(md)


# ---------------------------------------------------------------------------
# Markdown -> HTML (only the subset this report uses)
# ---------------------------------------------------------------------------
def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    return t


def to_html(md, title):
    out, i, lines = [], 0, md.splitlines()
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            lvl = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lvl, inline(m.group(2)), lvl))
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(set(c) <= set("-: ") for c in r)]
            out.append('<div class="table-wrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
                "".join("<th>%s</th>" % inline(c) for c in head),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in body)))
            continue
        if line.startswith("> "):
            out.append('<p class="notice">%s</p>' % inline(line[2:]))
            i += 1
            continue
        if re.match(r"^(- |\d+\. )", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            start = ""
            if ordered:
                first = re.match(r"^(\d+)\.", lines[i - len(items)])
                if first and first.group(1) != "1":
                    start = ' start="%s"' % first.group(1)
            out.append("<%s%s>%s</%s>" % (tag, start, "".join("<li>%s</li>" % inline(x) for x in items), tag))
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||> |- |\d+\. )", lines[i]):
            para.append(inline(lines[i].rstrip()))
            i += 1
        out.append("<p>%s</p>" % "<br>".join(para))
    body = "\n".join(out)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>%s</title>
<style>
  :root { --ink:#1b1f24; --muted:#555d66; --line:#d6dbe0; --accent:#1d4e89; --bg:#ffffff; --soft:#f3f6f9; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  main { max-width: 860px; margin: 0 auto; padding: 48px 20px 64px; }
  .brand { font-size: 13px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); font-weight: 700; margin-bottom: 8px; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 16px; }
  h2 { font-size: 22px; margin: 40px 0 12px; padding-top: 16px; border-top: 2px solid var(--line); }
  h3 { font-size: 18px; margin: 28px 0 8px; }
  h4 { font-size: 16px; margin: 22px 0 6px; }
  p, li { margin: 0 0 10px; }
  ul, ol { padding-left: 22px; margin: 0 0 14px; }
  code { font: 13px/1.4 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; background: var(--soft); padding: 1px 4px; border-radius: 3px; word-break: break-word; }
  .notice { background: var(--soft); border-left: 4px solid var(--accent); padding: 12px 16px; color: var(--muted); }
  .table-wrap { overflow-x: auto; margin: 0 0 16px; }
  table { border-collapse: collapse; width: 100%%; font-size: 14px; }
  th, td { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--line); }
  th { background: var(--soft); font-weight: 600; }
  @media print {
    main { padding: 0; max-width: none; }
    h2 { break-before: auto; }
    h4, tr { break-inside: avoid; }
    .table-wrap { overflow: visible; }
  }
</style>
</head>
<body>
<main>
<div class="brand">Mitchell Strategies</div>
%s
</main>
</body>
</html>
""" % (html.escape(title), body)


def main():
    ap = argparse.ArgumentParser(description="Build a client-ready audit report.")
    ap.add_argument("--scan", required=True, help="scan-results.json from the final (after-fix) scan")
    ap.add_argument("--before", help="scan-results.json from the first scan, for before/after numbers")
    ap.add_argument("--fixes", help="fix-log.json kept while fixing")
    ap.add_argument("--images", help="JSON report from optimize_images.py --report")
    ap.add_argument("--client", required=True)
    ap.add_argument("--site", required=True)
    ap.add_argument("--auditor", default="Mitchell Strategies")
    ap.add_argument("--mode", default="Code scan, fixes, and manual review")
    ap.add_argument("--out", default=None, help="Output folder (default: next to the scan file)")
    ap.add_argument("--metric", nargs=3, action="append", metavar=("LABEL", "BEFORE", "AFTER"),
                    help='Extra before/after row, e.g. --metric "Lighthouse accessibility" 71 98')
    for flag in ("sms", "subscriptions", "kids", "accounts", "user-content", "eu", "canada", "email-marketing"):
        ap.add_argument("--" + flag, action="store_true")
    args = ap.parse_args()

    scan = load_json(args.scan)
    before = load_json(args.before)
    fixes = load_json(args.fixes, [])
    images = load_json(args.images)
    if not isinstance(fixes, list):
        print("The fix log must be a JSON list.", file=sys.stderr)
        sys.exit(2)

    md = build_markdown(args, scan, before, fixes, images)
    out = args.out or os.path.dirname(os.path.abspath(args.scan))
    os.makedirs(out, exist_ok=True)
    md_path = os.path.join(out, "AUDIT-REPORT.md")
    html_path = os.path.join(out, "AUDIT-REPORT.html")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(md)
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(to_html(md, "Website Audit: %s" % args.client))
    print("Report: %s" % md_path)
    print("Print-ready: %s (open in a browser, then print to PDF)" % html_path)
    print("Keep it private. Don't publish it with the site.")


if __name__ == "__main__":
    main()
