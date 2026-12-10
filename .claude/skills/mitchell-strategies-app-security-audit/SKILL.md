---
name: mitchell-strategies-app-security-audit
description: Mitchell Strategies App Security Audit. Audits an app for the 16 common ways vibe-coded apps get hacked (XSS, open /admin, secrets in the browser, IDOR, price tampering, no login rate limit, exposed .env, role=admin at signup, Supabase RLS off, coupon race conditions, prompt injection, malicious uploads, SSRF, unsigned JWTs, lookalike usernames, timing leaks), proposes a fix plan, applies the approved fixes, and writes a SECURITY-REPORT.md. Use whenever the user builds, finishes, ships, deploys or reviews an app, website, API or backend, or asks for a security check, hardening pass, pre-launch check or "is my app safe".
---

# Mitchell Strategies App Security Audit

Check the app for 16 attacks, get the user's OK on a fix plan, fix, then write a report. Work in this order. **Change no code until the user approves the plan.** Do not skip the report.

## 1. Map the app (2 minutes)

Find out, from the code, not guesses:
- Frontend framework and what gets shipped to the browser (`public/`, `static/`, `dist/`, `src/` of a SPA, `*.html`).
- Backend: API routes, server actions, edge functions, serverless functions.
- Database and auth: Supabase, Firebase, Prisma, raw SQL, Clerk, NextAuth, Auth0, custom JWT.
- Hosting: Vercel, Netlify, self-hosted, static folder, AWS. This decides whether checks 7, 12 and 13 apply.
- Payments, file uploads, AI/LLM calls, any code that fetches a URL.
- The live URL, if there is one (README, package.json `homepage`, CNAME, deploy config). Ask the user only if it matters and you can't find it.

## 2. Run the scanner

```bash
python3 <skill-dir>/scripts/scan.py <project-root> --out <project-root>/.security-scan.json
# with a live site (does the "/.env, /admin, keys in the browser" checks for you):
python3 <skill-dir>/scripts/scan.py <project-root> --url https://example.com --out <project-root>/.security-scan.json
```

`<skill-dir>` is the folder this file is in. No dependencies. It prints a summary and writes JSON.

The scanner gives leads, not verdicts. It uses patterns, so it misses things and flags things that are fine. Open the file for every lead and decide. Delete `.security-scan.json` once the report is written (it can hold partial secrets). If you build the app (`npm run build`), scan again so the build output gets checked for secrets and source maps.

## 3. Review all 16 by hand

Open `references/checks.md`. For each check, read what it is, who it applies to, and what to look for, then read the actual code: every API route, every DB read and write, every auth path. Do this even when the scanner found nothing. Server-side authorization (checks 2, 4, 5, 8, 9) can't be pattern-matched well and is where most real holes are.

For each of the 16, decide:
- **Applies:** yes / no / can't tell from the repo.
- **Evidence:** file and line if yes.
- **Fix:** the specific change for this codebase.
- **Severity** if yes: critical (anyone can take money, data or accounts now), high, medium, low.

## 4. Show the plan and wait

Post the audit in chat:
1. The "yes" items first, worst first, each with file:line and the fix. Then "can't tell", then a one-line list of "no" items.
2. A numbered fix plan, **smallest safe change first**.
3. **Dashboard changes the user must make**, which you can't see or do from the repo: rotate keys, Supabase Security Advisor and RLS, auth rate-limit settings, hosting config, AWS IMDSv2, Stripe settings.

Then stop and ask which items to fix. If the user already said to go ahead without asking, skip the wait.

## 5. Fix what was approved

Use the fix from `references/checks.md` and the project's existing libraries and style. Rules:

- **Never print a full secret** in chat, the report, or commits. Show the first 6 characters and `****`.
- **A leaked key is stolen.** If it ever shipped to the browser, was committed, or `.env` was reachable, it must be rotated. Deleting it isn't enough. You can't rotate keys for the user; put it in "Do these now".
- **Don't rewrite git history** without asking. Remove tracked env files with `git rm --cached`, add them to `.gitignore`, and list history cleanup as a to-do.
- **Don't change database policies on a live project.** Write the migration file; let the user apply it.
- **Ask before** adding a paid service (Upstash, Redis) or a big dependency. Prefer what the stack already has.
- Keep fixes small and on-pattern. Don't refactor unrelated code.
- After fixing, run the project's tests, typecheck and build if they exist. Re-run the scanner. Report what still fails.

## 6. Write the report

Write `SECURITY-REPORT.md` in the project root. Ask before committing it if the repo is public, since it describes weaknesses. Use this shape:

```markdown
# Mitchell Strategies App Security Audit: <app name>
Date: <date> · Scope: <repo path> <+ live URL if probed>

## Summary
<2–3 plain sentences: how bad it was, what you fixed, what the user must still do.>

## Do these now
1. <Actions only the user can do: rotate keys, apply migration, change a dashboard setting. Most urgent first.>

## The 16 checks
| # | Check | Applies | Status | What I found | What I changed |
|---|-------|---------|--------|--------------|----------------|
| 1 | Script in the username box (XSS) | yes / no / can't tell | Pass / Fixed / Needs you / N/A | `file:line` … | … |
… all 16 rows, every time …

## Details
<One short section per Fixed or Needs-you item: the risk in one line, evidence (file:line), the fix or exact next step.>

## Extra findings
<Anything outside the 16: missing security headers, committed junk files, vulnerable dependencies.>

## Limits
This is a first pass, not a guarantee. It only covers what's in the repo<, plus the live URL>. It can't see settings in live dashboards (Supabase, hosting, AWS, Stripe), and it can miss things. Get a person to check anything that touches money or customer data before launch.
<Plus anything specific you couldn't check: no live URL, couldn't run the app, etc.>
```

Status meanings: **Pass** = you checked the real code and it's handled. **Fixed** = it was broken and you changed code. **Needs you** = still open, needs the user (key rotation, dashboard setting, a decision, or a fix they didn't approve). **N/A** = the feature doesn't exist in this app.

Then tell the user in chat, in a few lines: counts by status, the top "Do these now" items, and the report path.
