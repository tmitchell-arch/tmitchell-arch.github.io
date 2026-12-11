---
name: mitchell-strategies-app-security-audit
description: Mitchell Strategies App Security Audit. Audits an app for the 16 common ways vibe-coded apps get hacked (XSS, open /admin and private routes, secrets in the browser, IDOR, price tampering, no login rate limit, exposed .env, role=admin at signup, Supabase RLS off, coupon race conditions, prompt injection, malicious uploads, SSRF, unsigned JWTs, lookalike usernames, timing leaks), 12 baseline checks (SQL injection, password storage, input validation, HTTPS, cookies, CSRF, CORS, security headers, debug mode, dependencies, secrets in git history, logging), and 13 pen-test-level checks that run when the app has the feature (bcrypt limits, Math.random tokens, 2FA replay, ReDoS, Microsoft login spoofing, GraphQL, SAML, CBC crypto, template injection, XXE, WebSockets, cache poisoning, own HTTP/2 proxy). Proposes a fix plan, applies approved fixes one at a time on a safety branch, proves each with an attacker-style test, and writes a SECURITY-REPORT.md with launch-readiness reminders. Has a 10-minute quick mode. Use whenever the user builds, finishes, ships, launches, deploys or reviews an app, website, API or backend, adds a big feature, leaks a key, or asks for a security check, pen test, hardening pass, pre-launch check or "is my app safe".
---

# Mitchell Strategies App Security Audit

Check the app against 41 checks in three groups, get the user's OK on a fix plan, fix and prove each fix, then write a report. **Change no code until the user approves the plan.** Do not skip the report.

| Group | File | When |
|---|---|---|
| Core 1–16 | `references/checks.md` | Always |
| Baseline B1–B12 | `references/baseline.md` | Always |
| Advanced A1–A13 | `references/advanced.md` | Only if the app has the feature |
| Playbooks | `references/launch.md` | Leaked keys, quick mode, double-check tools, launch reminders |

Run it before launch and again after every big feature.

**Quick mode:** if the user is short on time, asks for a "quick check", or is about to share the link, run the 10-minute launch check in `references/launch.md` instead of the full audit, then say plainly that a full audit is still needed.

**A key just leaked?** Go straight to the leaked-key emergency plan in `references/launch.md`, then come back for the audit.

## 1. Map the app (2 minutes)

Find out, from the code and config, not guesses. Write it as one line the user can confirm, e.g. "Next.js on Vercel, Supabase Postgres + Auth, Stripe, no GraphQL/WebSockets/SAML/XML".
- Frontend framework and what gets shipped to the browser (`public/`, `static/`, `dist/`, `src/` of a SPA, `*.html`).
- Backend: API routes, server actions, edge functions, serverless functions. Raw SQL anywhere.
- Database and auth: Supabase, Firebase, Prisma, raw SQL, Clerk, NextAuth, Auth0, custom JWT. Cookie sessions or bearer tokens. Login methods: password, magic link, Google, **Microsoft**, **SAML**, **authenticator codes**.
- Hosting: Vercel, Netlify, self-hosted, static folder, AWS. **CDN caching** of HTML or API responses. **Own proxy or server** (nginx, Caddy, load balancer, Node HTTP/2).
- Payments, file uploads, AI/LLM calls, any code that fetches a URL, **GraphQL**, **WebSockets**, **XML parsing** (SVG, office files, RSS, SAML), **server-side templates** (emails, PDFs).
- Package manager and lockfile. The live URL, if there is one (README, package.json `homepage`, CNAME, deploy config). Ask the user only if it matters and you can't find it.

The bold items decide which advanced checks apply.

## 2. Run the scanner and the dependency audit

```bash
python3 <skill-dir>/scripts/scan.py <project-root> --out <project-root>/.security-scan.json
# with a live site (adds /.env, /admin, keys in the browser, HTTPS redirect, cookie flags, CORS, headers):
python3 <skill-dir>/scripts/scan.py <project-root> --url https://example.com --out <project-root>/.security-scan.json
```

`<skill-dir>` is the folder this file is in. No dependencies. It scans the files, the full git history for secrets, and (with `--url`) the live site. It prints a summary per group and writes JSON. JSON check IDs: core 1–16, baseline 201–212 (B1 = 201), advanced 101–113 (A1 = 101), extras 0.

Then run the read-only dependency audit for the stack, if the tool is already there: `npm audit --omit=dev`, `pnpm audit --prod`, `yarn npm audit`, `pip-audit`, `bundle audit`. Don't install an audit tool without asking.

The scanner gives leads, not verdicts. It uses patterns, so it misses things and flags things that are fine. Open the file for every lead and decide. Delete `.security-scan.json` once the report is written (it can hold partial secrets). If you build the app (`npm run build`), scan again so the build output gets checked.

## 3. Review by hand

- **Core 16** (`checks.md`) and **Baseline 12** (`baseline.md`): every one, every time. Read the actual code: every route, every DB read and write, every auth path. Do this even when the scanner found nothing. Server-side authorization (checks 2, 4, 5, 8, 9) can't be pattern-matched well and is where most real holes are.
- **Advanced 13** (`advanced.md`): first check whether the feature exists. If not, mark N/A with one line saying how you can tell, and move on.

For each check, decide:
- **Applies:** yes / no / can't tell from the repo.
- **Evidence:** file and line if yes, or how you can tell it doesn't apply.
- **Fix:** what the fix would change in this codebase.
- **Severity** if yes: critical (anyone can take money, data or accounts now), high, medium, low.

## 4. Show the plan and wait

Post the audit in chat:
1. The "yes" items, worst first, all groups together, each with file:line and the fix. Then "can't tell", then a one-line list of "no" items.
2. A numbered fix plan in this order: **leaked or exposed keys → database access (RLS, views, IDOR) → login and admin routes → payments → everything else.** Within each group, smallest safe change first.
3. **Settings the user must check or change**, which you can't see or do from the repo. Name the exact setting and where it lives, e.g. "Supabase → Authentication → Rate Limits", "Vercel → Project → Settings → Environment Variables", "AWS EC2 → Modify instance metadata options → IMDSv2 required", "Cloudflare → Caching → Cache Rules". Include key rotation (leaked-key plan in `launch.md`).

Then stop and ask which items to fix. If the user already said to go ahead without asking, skip the wait.

## 5. Fix what was approved, one at a time

1. **Back up first.** Commit or stash nothing of the user's without asking; if the working tree is clean and you're on a main branch, create a branch such as `security-pass` so every change is easy to review or undo. Tell the user the branch name.
2. Fix one approved item at a time, using the fix in the reference file and the project's existing libraries and style.
3. After each fix, run the project's checks (tests, typecheck, lint, build, whichever exist). If one fails, fix or revert before moving on.
4. **Prove it like an attacker.** Run the check's **Test** from the reference file. If the app runs locally, run it (curl, a script, or a test file added to the project's suite). If it can't run, write the test as an automated test or give the user the exact steps. A fix only counts as Fixed once its test passes; otherwise it's Needs you.

**Never do these without asking first**, even if a fix needs it:
- Install, upgrade or remove a package (including `npx` tools that download).
- Change or rotate any key, or edit `.env` files that hold real values.
- Touch production: live databases, deploys, hosting, DNS, CDN or auth-provider settings.
- Rewrite git history.
- Run attack tests against a live site the user hasn't confirmed they own.

Other rules:
- **Never print a full secret** in chat, the report, logs or commits. Show the first 6 characters and `****`.
- **A leaked key is stolen.** Follow the leaked-key plan in `launch.md`. Deleting it isn't enough.
- Remove tracked env files with `git rm --cached`, add them to `.gitignore`, and list history cleanup as a to-do.
- Database policy changes go in a migration file for the user to apply.
- Keep fixes small and on-pattern. Don't refactor unrelated code.
- When done, re-run the scanner and the dependency audit. Report what still fails.

## 6. Write the report

Write `SECURITY-REPORT.md` in the project root. Ask before committing it if the repo is public, since it describes weaknesses. Use this shape:

```markdown
# Mitchell Strategies App Security Audit: <app name>
Date: <date> · Scope: <repo path> <+ live URL if probed> · Branch: <security-pass or none>
Stack: <the one-line map from step 1>

## Summary
<2–3 plain sentences: how bad it was, what you fixed, what the user must still do.>
<Counts: Pass / Fixed / Needs you / N/A>

## Do these now
1. <Actions only the user can do: rotate keys, apply migration, change a named setting. Most urgent first.>

## Core checks (1–16)
| # | Check | Applies | Status | Severity | What I found | What I changed | Tested |
|---|-------|---------|--------|----------|--------------|----------------|--------|
| 1 | Script in the username box (XSS) | yes / no / can't tell | Pass / Fixed / Needs you / N/A | critical / high / medium / low / – | `file:line` … | … | ✓ how, or – |
… all 16 rows, every time …

## Baseline checks (B1–B12)
<same columns, all 12 rows, every time>

## Advanced checks (A1–A13)
<same columns, all 13 rows, every time. N/A rows get one line on how you can tell.>

## Details
<One short section per Fixed or Needs-you item: the risk in one line, evidence (file:line), the fix, and the test you ran with its result, or the exact next step.>

## Extra findings
<Anything outside the 41: committed junk files, source maps, etc.>

## Double-check my work
<The double-check tools list from launch.md.>

## Launch readiness (not security, not audited)
<The four launch reminders from launch.md as a checklist.>

## Limits
This is a first pass, not a guarantee. It only covers what's in the repo<, plus the live URL>. It can't see settings in live dashboards (Supabase, hosting, CDN, AWS, Stripe), and it can miss things. For apps handling payments, health or sensitive personal data, get a professional security review too. Run this again after every big feature.
<Plus anything specific you couldn't check: no live URL, couldn't run the app, etc.>
```

Status meanings: **Pass** = you checked the real code and it's handled. **Fixed** = it was broken, you changed code, and its test passed. **Needs you** = still open, needs the user (key rotation, a setting, a decision, a package install, a fix they didn't approve, or a fix you couldn't test). **N/A** = the feature doesn't exist in this app.

Then tell the user in chat, in a few lines: counts by status, the top "Do these now" items, and the report path.
