---
name: mitchell-strategies-website-audit-tool
description: Mitchell Strategies Website Audit Tool. Audits a client website for legal risk, accessibility, privacy, and performance, then fixes everything it can. Covers privacy and data collection, cookies and tracking pixels, accessibility (WCAG 2.2 AA), claims and reviews, image and font rights, business disclosures, commerce policies, form and SMS/email consent, security hygiene, page speed and image weight, and industry rules (credit unions, schools, churches, nonprofits, health, government). It writes alt text, converts images to WebP, fixes contrast, labels, and links, drafts and publishes policy pages, adds consent and accessibility patterns, and recommends third-party tools where code alone can't solve it. Use whenever a website, landing page, prototype, or HTML artifact is being built, reviewed, launched, or handed to a client, or when the user says "audit this site", "check compliance", "make sure we won't get sued", "is this ready to launch", "fix this site", or "run the audit tool". Works on a repo, a folder of HTML, a single artifact, or a live URL.
---

# Mitchell Strategies Website Audit Tool

## The job

Find the problems, then fix them. Don't stop at a list.

The goal is to get every client site as close to lawsuit-resistant, accessible, and fast as a build team can before launch. An audit that only points out problems is half the job. For every finding, do the most meaningful fix you can:

1. **Fix it in the code** when you can. Alt text, contrast, labels, WebP images, policy pages, footer links, consent patterns, cleanup.
2. **Draft it** when it needs approval. Policies, statements, consent wording, client emails. Publish the draft on the site with placeholders, marked for review.
3. **Set it up** when a tool is the right answer. Recommend the specific tool, explain why, and add the integration code if you can.
4. **Hand it off clearly** only when it truly needs a person. Say exactly what's needed, from whom, and what you've already prepared for them.

No audit makes a site lawsuit-proof. The aim is to get as close as possible and to leave the client with a clear record of what was done.

## Ground rules

- Never say a site "is compliant" or "is legally safe." Say what passed, what was fixed, and what's still open.
- Never invent business facts like addresses, license numbers, refund terms, or data practices. Use `[PLACEHOLDER: what's needed]` and add it to the client questions. Finish everything around the placeholder so the client only fills in blanks.
- Every policy is a draft until a lawyer or the client approves it. Keep the review banner in the source, and keep it out of the visible page only once approved.
- Never add accessibility overlay widgets (accessiBe, UserWay, AudioEye toolbar, and similar). They don't fix the code, sites using them still get sued, and the FTC fined accessiBe $1M in 2025. Fix the code instead.
- Keep originals. Convert images to new files and keep the old ones until the client confirms. Never overwrite source images.
- Don't silently delete real client content like testimonials, claims, or stats. Rewrite or flag it. Placeholder and invented content gets replaced.
- Tag every finding and fix with its check ID from `references/checklist.md`.
- An audit report maps a client's weak spots. Never save it in a publicly served folder or publish it as a public page. Use `.audit/` or another private location.

## What to fix without asking

Do these as part of the audit. They're low-risk and always improve the site:

- **Alt text.** Write real descriptions by looking at each image. Use `alt=""` for decorative images.
- **Images.** Convert JPG and PNG to WebP with `scripts/optimize_images.py`, resize oversized images, add `width`/`height`, and add `loading="lazy"` below the fold. Keep originals.
- **Accessibility code.** Labels, button and link names, `lang`, page titles, heading order, landmarks, skip link, visible focus styles, iframe titles, reduced-motion CSS, zoom unblocked, autocomplete on personal fields.
- **Contrast.** Adjust colors to pass, staying as close to the brand palette as possible.
- **Forms.** Uncheck pre-checked boxes, add the privacy note by each form, add the sensitive-info warning, add proper labels and error text.
- **Policy pages.** Create any missing pages (privacy, terms, accessibility statement, cookie policy, refund policy if selling) from `templates/`, styled to match the site, filled with everything you know, and linked in every footer.
- **Embeds.** Switch YouTube to `youtube-nocookie.com`, add `dnt=1` to Vimeo, self-host Google Fonts when the files can be downloaded.
- **Cleanup.** Placeholder text, dead links, broken paths, outdated copyright year, `rel="noopener"`, http to https, stray files (`.DS_Store`, `* 2.html`, backups).

## What to ask about first

Prepare the fix, then ask before applying it:

- Removing a tracking tool, pixel, or chat widget the client may rely on
- Adding a paid service (consent banner, policy generator, professional audit)
- Noticeably changing a brand color, layout, or design
- Deleting or rewriting real client content (testimonials, claims, stats)
- Anything that changes how the site collects or sends data

## What needs a person

Prepare everything you can, then hand off:

- **Client:** business facts, image licenses, testimonial permissions, proof for claims, refund terms, which tools they use
- **Lawyer:** final policy review, which privacy laws apply, industry disclosures, liability terms
- **Specialist:** professional accessibility audit for high-risk clients (public schools, government, credit unions, health), screen reader testing if you can't do it

## The process

### Step 1: Intake

Read the site first. Ask only what you can't figure out. If nobody can answer, assume the riskier option and note the assumption.

Use `templates/client-intake.md`. The facts that change the audit most: industry, location and audience, what the site does (forms, sales, donations, SMS), sensitive data, which tools are on it, and who supplied the content.

Pick modules from the checklist: the core sections always apply. Industry modules apply based on the answers.

### Step 2: Scan

If you can run code, run the scanner:

```bash
python3 <skill-folder>/scripts/audit_site.py <site-folder-or-file> --out <private-output-folder> --industry <type> [--eu] [--sells]
```

`--industry` options: general, health, finance, school, public-school, nonprofit, church, government, ecommerce.

It writes `scan-report.md`, `scan-results.json`, and `image-license-log.csv`. It's a heuristic, so verify each finding and drop false positives.

For a live URL, also run Lighthouse, pa11y, or axe if available (see `references/tools.md`). If you can only fetch HTML, save the pages to a folder and scan that.

Prototypes and design exports (like Claude Design `.dc.html` files) will show links to unbuilt pages and placeholder copy. That's expected in a mockup. Fix what's real, mark the rest "fix before launch," and re-audit the final build.

If you can't run code (Claude Design, an artifact, a pasted page), do the same checks by reading the HTML against the checklist, then make the fixes directly in the HTML you return.

### Step 3: Manual review

Walk `references/checklist.md` for the chosen modules. Judge what a script can't: whether claims are true, whether reviews are real, whether the policy matches what the site does, whether images are licensed, keyboard flow, focus visibility, link text, and industry disclosures.

### Step 4: Fix

Work through the findings from Critical down. Use `references/remediation.md` for the exact fix for each check ID, and `assets/snippets/` for ready-made code (skip link, focus styles, accessible forms, footer legal links, policy page shell, consent banner, reduced motion).

Order of work:
1. Critical and High fixes in the code
2. Policy pages and footer links
3. Image optimization (run `scripts/optimize_images.py`, then update references)
4. Medium and Low fixes
5. Re-run the scanner and confirm the fixes landed. Fix anything new.

**Reuse what works.** If a fix was already built for another Mitchell Strategies site (a footer, a consent banner, an accessibility statement page, a form pattern), reuse it instead of starting over. When you build a good new fix, save a cleaned-up, client-neutral copy to `assets/snippets/` so the next site gets it for free.

### Step 5: Report

Use `references/report-template.md`. The report leads with what was fixed, then what's left. Every item gets an ID, severity, location, a one-line reason, the fix, the owner (Build, Client, Lawyer, Specialist), and a status (Fixed, Drafted, Needs input, Open).

End with: questions for the client, the lawyer review packet, recommended tools, and when to re-audit. Include before-and-after numbers where you have them (findings count, total image weight, contrast ratios).

### Severity guide

- **Critical**: A common lawsuit or regulator trigger, or a launch blocker. Examples: ad pixels on health or banking pages, session replay or chat tools with no disclosure, fake reviews, sensitive data over a plain form, exposed secret keys, a sales site with no refund policy or terms.
- **High**: A real legal or accessibility exposure. Examples: images missing alt text, unlabeled form fields, no privacy policy, trackers with no consent setup for EU visitors, autoplaying audio, an accessibility overlay, unlicensed images.
- **Medium**: Weakens the site's defense, speed, or trust. Examples: no accessibility statement, borderline contrast, oversized images, policy not linked on every page, missing contact details, broken links.
- **Low**: Cleanup and best practice. Examples: old copyright year, stray files, images not in WebP, missing `rel="noopener"`.

## Re-audit triggers

Re-run the audit when the site adds a tracking tool, form, payment flow, new market or language, or industry claim. Run it once a year anyway. The checklist has a "last reviewed" date. If it's more than 6 months old, check the items marked (verify) before relying on them.

## Files in this skill

- `references/checklist.md`: every check with IDs, grouped by area, plus industry modules
- `references/remediation.md`: how to fix each check, step by step
- `references/tools.md`: third-party tools for each area, and what to avoid
- `references/report-template.md`: the client-ready report format
- `templates/`: client intake, privacy policy, terms of use, cookie policy, accessibility statement, refund policy, form and SMS consent language
- `assets/snippets/`: drop-in code for common fixes. Add to it as you build new fixes.
- `scripts/audit_site.py`: the scanner (Python 3, no installs needed)
- `scripts/optimize_images.py`: converts images to WebP, resizes oversized ones, and can update HTML references (needs Pillow or `cwebp`)
