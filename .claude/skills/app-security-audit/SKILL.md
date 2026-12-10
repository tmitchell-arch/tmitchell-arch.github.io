---
name: app-security-audit
description: Audit an app for the 16 common ways vibe-coded apps get hacked (XSS, open /admin, secrets in the browser, IDOR, price tampering, no login rate limit, exposed .env, role=admin at signup, Supabase RLS off, coupon race conditions, prompt injection, malicious uploads, SSRF, unsigned JWTs, lookalike usernames, timing leaks), fix what can be fixed safely, and write a SECURITY-REPORT.md. Use whenever the user builds, finishes, ships, deploys or reviews an app, website, API or backend, or asks for a security check, hardening pass, pre-launch check or "is my app safe".
---

# App security audit

Check the app for 16 attacks, fix them, then write a report. Work in this order. Do not skip the report.

## 1. Map the app (2 minutes)

Find out, from the code, not guesses:
- Frontend framework and what gets shipped to the browser (`public/`, `static/`, `dist/`, `src/` of a SPA, `*.html`).
- Backend: API routes, server actions, edge functions, serverless functions.
- Database and auth: Supabase, Firebase, Prisma, raw SQL, Clerk, NextAuth, custom JWT.
- Payments, file uploads, AI/LLM calls, any code that fetches a URL.
- The live URL, if there is one (README, package.json `homepage`, CNAME, deploy config). Ask the user only if it matters and you can't find it.

A check that doesn't apply (no uploads, no database, static site) is marked **N/A** with one line saying why.

## 2. Run the scanner

```bash
python3 <skill-dir>/scripts/scan.py <project-root> --out <project-root>/.security-scan.json
# with a live site:
python3 <skill-dir>/scripts/scan.py <project-root> --url https://example.com --out <project-root>/.security-scan.json
```

`<skill-dir>` is the folder this file is in. The scanner has no dependencies. It prints a summary and writes JSON.

The scanner is a lead generator, not a verdict. It uses patterns, so it misses things and flags things that are fine. Every finding marked `review` needs you to open the file and decide. Do not delete `.security-scan.json` until the report is written, then delete it (it can hold partial secrets).

## 3. Review all 16 by hand

Open `references/checks.md`. For each of the 16 checks, read what to look for, then read the actual code paths involved: every API route, every DB write, every auth path. Do this even when the scanner found nothing for that check. Server-side authorization (checks 2, 4, 5, 8, 9) can't be pattern-matched well and is where most real holes are.

## 4. Fix

Fix what you can fix safely in code, using the fix described in `references/checks.md` and the project's existing libraries and style. Rules:

- **Never print a full secret** in chat, the report, or commits. Show the first 6 characters and `****`.
- **A leaked key is stolen.** Moving it out of client code is not enough. Tell the user to rotate it. You can't rotate keys for them.
- **Don't rewrite git history** (removing a committed `.env` from history) without asking. Remove it from tracking with `git rm --cached`, add it to `.gitignore`, and list history cleanup as a to-do.
- **Don't change database policies on a live project** without asking. Write the migration file; let the user apply it.
- **Ask before** adding a new paid service (Upstash, Redis) or a big dependency. Prefer what the stack already has.
- Keep fixes small and on-pattern. Don't refactor unrelated code.
- After fixing, run the project's tests, typecheck and build if they exist. Re-run the scanner. Report what still fails.

## 5. Write the report

Write `SECURITY-REPORT.md` in the project root (ask before committing it if the repo is public, since it describes weaknesses). Use this shape:

```markdown
# Security report: <app name>
Date: <date> · Scope: <repo path> <+ live URL if probed>

## Summary
<2–3 plain sentences: how bad it was, what you fixed, what the user must still do.>

## Do these now
1. <Actions only the user can do: rotate keys, apply migration, enable a setting. Most urgent first.>

## The 16 checks
| # | Check | Status | What I found | What I changed |
|---|-------|--------|--------------|----------------|
| 1 | Script in the username box (XSS) | Pass / Fixed / Needs you / N/A | `file:line` … | … |
… all 16 rows, every time …

## Details
<One short section per Fixed or Needs-you item: the risk in one line, the evidence (file:line), the fix or the exact next step.>

## Extra findings
<Anything outside the 16, such as missing security headers or committed junk files.>

## Not checked
<Honest limits: no live URL, couldn't run the app, couldn't see DB policies, etc.>
```

Status meanings: **Pass** = you checked the real code and it's handled. **Fixed** = it was broken and you changed code. **Needs you** = still open, needs the user (key rotation, dashboard setting, a decision). **N/A** = the feature doesn't exist in this app.

Then tell the user in chat, in a few lines: counts by status, the top "Do these now" items, and the report path.
