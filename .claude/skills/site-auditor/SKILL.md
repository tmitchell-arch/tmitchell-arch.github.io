---
name: site-auditor
description: Pre-launch legal-risk and quality audit for client websites. Checks privacy and data collection, cookies and tracking pixels, accessibility (WCAG 2.2 AA), claims and reviews, image and font rights, business disclosures, commerce policies, form and SMS/email consent, security hygiene, and industry rules (credit unions, schools, churches, nonprofits, health, government). Produces a ranked fix list, fixes what it safely can, drafts missing policy pages marked for lawyer review, and recommends third-party tools. Use whenever a website, landing page, prototype, or HTML artifact is being built, reviewed, launched, or handed to a client, or when the user says "audit this site", "check compliance", "make sure we won't get sued", "is this ready to launch", or "run the auditor". Works on a repo, a folder of HTML, a single artifact, or a live URL.
---

# Site Auditor

The goal: get every client site as close to lawsuit-resistant as a build team can before launch.

No audit makes a site lawsuit-proof. This one catches the common problems behind demand letters, class actions, regulator complaints, and takedown notices. It fixes what can be fixed in code. It clearly marks what needs a human: the client, a lawyer, or a specialist.

Run the same process on every site so results are consistent from client to client.

## Ground rules

- Never say a site "is compliant" or "is legally safe." Say what passed, what failed, and what is unknown.
- Never invent business facts like addresses, license numbers, refund terms, or data practices. Use `[PLACEHOLDER: what's needed]` and add it to the client questions.
- Every policy you draft is a draft. Keep the lawyer-review banner at the top.
- Never add accessibility overlay widgets (accessiBe, UserWay, AudioEye toolbar, and similar). They don't fix the code, sites using them still get sued, and the FTC fined accessiBe $1M in 2025 for misleading claims.
- Don't delete client-written content (testimonials, claims, stats) without asking. Flag it and propose a fix. Placeholder or invented reviews get removed.
- Tag every finding with its check ID from `references/checklist.md` so reports read the same across sites.
- An audit report is a map of a client's weak spots. Never save it inside a publicly served folder (like a GitHub Pages repo root) or publish it as a public page. Save it outside the web root, in a dotfolder like `.audit/`, or share it privately.

## Step 1: Intake

Read the site first. Then ask only what you can't figure out. If nobody can answer, assume the riskier option and list the assumption in the report.

Use `templates/client-intake.md` as the question list. The facts that change the audit most:

1. Client industry and entity type (business, nonprofit, church, public school, private school, credit union, health provider, government)
2. Where the business is, and where visitors are (which US states, EU/UK, Canada)
3. What the site does: information only, contact forms, newsletter, SMS, donations, online sales, subscriptions, bookings, user accounts, file uploads
4. Does it collect health, financial, student, or children's information?
5. Which analytics, ad pixels, chat widgets, video embeds, and form tools are on it, or planned
6. Who supplied the images, fonts, icons, copy, testimonials, and logos

Then pick modules from the checklist: the core sections always apply, and the industry modules apply based on the answers.

## Step 2: Automated scan

If you can run code and have the files, run the scanner:

```bash
python3 <skill-folder>/scripts/audit_site.py <site-folder-or-file> --out <private-output-folder> --industry <type> [--eu] [--sells]
```

`--industry` options: general, health, finance, school, public-school, nonprofit, church, government, ecommerce.
Add `--eu` if the site targets EU/UK visitors. Add `--sells` if it takes payments.

It writes `scan-report.md`, `scan-results.json`, and `image-license-log.csv` (a blank log to record where every image came from).

The scanner is a heuristic. It finds likely problems. Check each finding before you report it, and drop false positives.

For a live URL, also run the tools in `references/tools.md` if available (Lighthouse, pa11y, or axe). If you can only fetch HTML, save the pages to a folder and scan that.

Prototypes and design exports (like Claude Design `.dc.html` files) will show links to unbuilt pages, missing titles, and placeholder copy. That's expected in a mockup. Report those as "fix before launch," not as live risks, and audit the final built site again before it goes live.

If you can't run code (Claude Design, an artifact, a pasted page), do the same checks by reading the HTML against the checklist. Say in the report which mode you used.

## Step 3: Manual review

Walk `references/checklist.md` for the chosen modules. A script can't judge these, so you must:

- Are the claims true and backed up? Are the reviews real and used with permission?
- Does the privacy policy match what the site actually collects and every tool it loads?
- Is every image, font, icon, and logo licensed for this use?
- Can the whole site be used with a keyboard only? Is focus visible? Does link text make sense out of context?
- Are the required industry disclosures present and worded right?

## Step 4: Fix what you can

Fix these directly in code. They're low-risk:

- Alt text. Write real descriptions. Use `alt=""` for purely decorative images.
- Form labels, button names, link names, iframe titles, `lang` attribute, page titles, heading order
- Contrast. Adjust within the brand palette. Ask first if a brand color changes noticeably.
- Unchecked-by-default consent checkboxes, privacy policy links next to forms
- Footer links to the policy pages on every page
- YouTube embeds switched to `youtube-nocookie.com`
- Placeholder text, dead links, stray files (`.DS_Store`, `* 2.html`, `.env`, backups)
- `rel="noopener"` on new-tab links, http to https for resources

Ask before you:

- Delete or rewrite real client content
- Add a paid tool (consent banner, policy generator)
- Remove a tracking tool the client relies on

Draft any missing documents from `templates/`. Fill in what you know. Placeholders for the rest. Keep the lawyer banner.

## Step 5: Report

Use `references/report-template.md`. Every finding gets:

- **ID** from the checklist, plus a short title
- **Severity**: Critical, High, Medium, Low (see below)
- **Where**: file and line, or URL
- **Why it matters**: one plain line
- **Fix**: what to do
- **Owner**: Build, Client, Lawyer, or Specialist
- **Status**: Fixed, Needs input, or Open

End the report with:

1. Questions for the client
2. Lawyer review packet: which drafts to review, plus specific questions to ask
3. Recommended tools
4. When to re-audit

### Severity guide

- **Critical**: A common lawsuit or regulator trigger, or a launch blocker. Examples: ad pixels on health or banking pages, session-replay or chat tools with no disclosure, fake reviews, collecting sensitive data over a plain form, exposed secret keys, a sales site with no refund or terms.
- **High**: A real legal or accessibility exposure. Examples: images missing alt text, unlabeled form fields, no privacy policy, trackers with no consent setup for EU visitors, autoplaying audio, an accessibility overlay, unlicensed images.
- **Medium**: Weakens the site's defense or user trust. Examples: no accessibility statement, contrast borderline, policy not linked on every page, missing business contact details, broken links.
- **Low**: Cleanup and best practice. Examples: outdated copyright year, stray files, missing `rel="noopener"`.

## Re-audit triggers

Re-run the audit when the site adds a tracking tool, form, payment flow, new market or language, or industry claim. Run it once a year anyway, since laws change. The checklist has a "last reviewed" date. If it's more than 6 months old, check the items marked (verify) for updates before you rely on them.

## Files in this skill

- `references/checklist.md`: every check, with IDs, grouped by area, plus industry modules
- `references/tools.md`: third-party tools for each area, and what to avoid
- `references/report-template.md`: the client-ready report format
- `templates/`: client intake, privacy policy, terms of use, cookie policy, accessibility statement, refund policy, and form/SMS consent language
- `scripts/audit_site.py`: the automated scanner (Python 3, no installs needed)
