---
name: mitchell-strategies-app-security-audit
description: Mitchell Strategies App Security Audit. Audits an app for the 16 common ways vibe-coded apps get hacked (XSS, open /admin, secrets in the browser, IDOR, price tampering, no login rate limit, exposed .env, role=admin at signup, Supabase RLS off, coupon race conditions, prompt injection, malicious uploads, SSRF, unsigned JWTs, lookalike usernames, timing leaks), plus 13 pen-test-level checks that run when the app has the feature (bcrypt limits, Math.random tokens, 2FA replay, ReDoS, Microsoft login spoofing, GraphQL, SAML, CBC crypto, template injection, XXE, WebSockets, cache poisoning, own HTTP/2 proxy). Proposes a fix plan, applies the approved fixes one at a time, and writes a SECURITY-REPORT.md. Use whenever the user builds, finishes, ships, deploys or reviews an app, website, API or backend, adds a big feature, or asks for a security check, pen test, hardening pass, pre-launch check or "is my app safe".
---

# Mitchell Strategies App Security Audit

Check the app for 16 core attacks and 13 advanced ones, get the user's OK on a fix plan, fix, then write a report. Work in this order. **Change no code until the user approves the plan.** Do not skip the report.

Run it before launch and again after every big feature.

## 1. Map the app (2 minutes)

Find out, from the code and config, not guesses. Write it as one line the user can confirm, e.g. "Next.js on Vercel, Supabase Postgres + Auth, Stripe, no GraphQL/WebSockets/SAML/XML".
- Frontend framework and what gets shipped to the browser (`public/`, `static/`, `dist/`, `src/` of a SPA, `*.html`).
- Backend: API routes, server actions, edge functions, serverless functions.
- Database and auth: Supabase, Firebase, Prisma, raw SQL, Clerk, NextAuth, Auth0, custom JWT. Login methods: password, magic link, Google, **Microsoft**, **SAML**, **authenticator codes**.
- Hosting: Vercel, Netlify, self-hosted, static folder, AWS. **CDN caching** of HTML or API responses. **Own proxy or server** (nginx, Caddy, load balancer, Node HTTP/2).
- Payments, file uploads, AI/LLM calls, any code that fetches a URL, **GraphQL**, **WebSockets**, **XML parsing** (SVG, office files, RSS, SAML), **server-side templates** (emails, PDFs).
- The live URL, if there is one (README, package.json `homepage`, CNAME, deploy config). Ask the user only if it matters and you can't find it.

The bold items decide which advanced checks apply.

## 2. Run the scanner

```bash
python3 <skill-dir>/scripts/scan.py <project-root> --out <project-root>/.security-scan.json
# with a live site (does the "/.env, /admin, keys in the browser" checks for you):
python3 <skill-dir>/scripts/scan.py <project-root> --url https://example.com --out <project-root>/.security-scan.json
```

`<skill-dir>` is the folder this file is in. No dependencies. It prints a summary for the 16 core checks and the advanced tier (A1 to A13) and writes JSON. In the JSON, advanced checks have IDs 101 to 113 (A1 = 101).

The scanner gives leads, not verdicts. It uses patterns, so it misses things and flags things that are fine. Open the file for every lead and decide. Delete `.security-scan.json` once the report is written (it can hold partial secrets). If you build the app (`npm run build`), scan again so the build output gets checked for secrets and source maps.

## 3. Review by hand

**Core 16:** open `references/checks.md`. For each check, read what it is, who it applies to, and what to look for, then read the actual code: every API route, every DB read and write, every auth path. Do this even when the scanner found nothing. Server-side authorization (checks 2, 4, 5, 8, 9) can't be pattern-matched well and is where most real holes are.

**Advanced A1 to A13:** open `references/advanced.md`. Most apps hit only a few. For each, first check whether the feature exists. If not, mark N/A with one line saying how you can tell from the code or config, and move on. Don't spend time on features the app doesn't have.

For each check, decide:
- **Applies:** yes / no / can't tell from the repo.
- **Evidence:** file and line if yes, or how you can tell it doesn't apply.
- **Fix:** what the fix would change in this codebase.
- **Severity** if yes: critical (anyone can take money, data or accounts now), high, medium, low.

## 4. Show the plan and wait

Post the audit in chat:
1. The "yes" items first, worst first, core and advanced together, each with file:line and the fix. Then "can't tell", then a one-line list of "no" items.
2. A numbered fix plan, **smallest safe change first**.
3. **Settings the user must check or change**, which you can't see or do from the repo. Name the exact setting and where it lives, e.g. "Supabase → Authentication → Rate Limits → sign-in attempts", "Vercel → Project → Settings → Environment Variables", "AWS EC2 → instance → Modify instance metadata options → IMDSv2 required", "Cloudflare → Caching → Cache Rules". Include key rotation here.

Then stop and ask which items to fix. If the user already said to go ahead without asking, skip the wait.

## 5. Fix what was approved, one at a time

Fix one approved item at a time. After each, run the project's checks (tests, typecheck, lint, build, whichever exist) before starting the next. If a check fails, fix or revert that change before moving on. Use the fix from the reference files and the project's existing libraries and style.

**Never do these without asking first**, even if a fix needs it:
- Install, upgrade or remove a package.
- Change or rotate any key, or edit `.env` files that hold real values.
- Touch production: live databases, deploys, hosting, DNS, CDN or auth-provider settings.
- Rewrite git history.

Other rules:
- **Never print a full secret** in chat, the report, or commits. Show the first 6 characters and `****`.
- **A leaked key is stolen.** If it ever shipped to the browser, was committed, or `.env` was reachable, it must be rotated. Deleting it isn't enough. Put rotation in "Do these now".
- Remove tracked env files with `git rm --cached`, add them to `.gitignore`, and list history cleanup as a to-do.
- Database policy changes go in a migration file for the user to apply.
- Keep fixes small and on-pattern. Don't refactor unrelated code.
- When done, re-run the scanner. Report what still fails.

## 6. Write the report

Write `SECURITY-REPORT.md` in the project root. Ask before committing it if the repo is public, since it describes weaknesses. Use this shape:

```markdown
# Mitchell Strategies App Security Audit: <app name>
Date: <date> · Scope: <repo path> <+ live URL if probed>
Stack: <the one-line map from step 1>

## Summary
<2–3 plain sentences: how bad it was, what you fixed, what the user must still do.>

## Do these now
1. <Actions only the user can do: rotate keys, apply migration, change a named setting. Most urgent first.>

## The 16 core checks
| # | Check | Applies | Status | What I found | What I changed |
|---|-------|---------|--------|--------------|----------------|
| 1 | Script in the username box (XSS) | yes / no / can't tell | Pass / Fixed / Needs you / N/A | `file:line` … | … |
… all 16 rows, every time …

## Advanced checks
| # | Check | Applies | Status | How I can tell / what I found | What I changed |
|---|-------|---------|--------|-------------------------------|----------------|
| A1 | bcrypt 72-byte cutoff | … | … | … | … |
… all 13 rows, every time. N/A rows get one line on how you can tell. …

## Details
<One short section per Fixed or Needs-you item: the risk in one line, evidence (file:line), the fix or exact next step.>

## Extra findings
<Anything outside the 29: missing security headers, committed junk files, vulnerable dependencies.>

## Limits
This is a first pass, not a guarantee. It only covers what's in the repo<, plus the live URL>. It can't see settings in live dashboards (Supabase, hosting, CDN, AWS, Stripe), and it can miss things. Get a person to check anything that touches money or customer data before launch. Run this again after every big feature.
<Plus anything specific you couldn't check: no live URL, couldn't run the app, etc.>
```

Status meanings: **Pass** = you checked the real code and it's handled. **Fixed** = it was broken and you changed code. **Needs you** = still open, needs the user (key rotation, a setting, a decision, a package install, or a fix they didn't approve). **N/A** = the feature doesn't exist in this app.

Then tell the user in chat, in a few lines: counts by status, the top "Do these now" items, and the report path.
