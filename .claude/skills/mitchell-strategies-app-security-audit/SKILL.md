---
name: mitchell-strategies-app-security-audit
description: Mitchell Strategies App Security Audit. Audits an app for the 16 common ways vibe-coded apps get hacked (XSS, open /admin and private routes, secrets in the browser, IDOR, price tampering and fake payment webhooks, no login rate limit, exposed .env, role=admin at signup, Supabase RLS off, coupon race conditions, prompt injection, malicious uploads, SSRF, unsigned JWTs, lookalike usernames, timing leaks), 12 baseline checks (SQL injection, password storage, input validation, HTTPS, cookies, CSRF, CORS, security headers, debug mode, dependencies, secrets in git history, logging), and 13 pen-test-level checks that run when the app has the feature (bcrypt limits, Math.random tokens, 2FA replay, ReDoS, Microsoft login spoofing, GraphQL, SAML, CBC crypto, template injection, XXE, WebSockets, cache poisoning, own HTTP/2 proxy). Also checks reliability on real networks (offline, slow 3G, blocked or slow APIs, AI provider down, double submits, expired logins, broken images, blank error screens, deleted deep links, losing signal after paying), speed (N+1 queries, missing indexes, caching, lazy-loaded images, optimistic UI, pagination, image size, bundle size), and legal/compliance risks (privacy policy, trackers before consent, deletion, kids, subscriptions, AI claims, fake reviews, chatbot guardrails, biometrics, recording, training data, SMS, email, DMCA, accessibility). Proposes a fix plan, runs an adversarial review, applies approved fixes one at a time on a safety branch, proves each with a test, and writes a SECURITY-REPORT.md with launch-readiness reminders. Has a 10-minute quick mode. Use whenever the user builds, finishes, ships, launches, deploys or reviews an app, website, API or backend, adds a big feature, leaks a key, or asks for a security check, pen test, hardening pass, pre-launch check or "is my app safe".
---

# Mitchell Strategies App Security Audit

Check the app in six groups, have independent reviewers try to break it, get the user's OK on a fix plan, fix and prove each fix, then write a report. **Change no code until the user approves the plan.** Do not skip the report.

| Group | File | When |
|---|---|---|
| Core 1–16 | `references/checks.md` | Always |
| Baseline B1–B12 | `references/baseline.md` | Always |
| Advanced A1–A13 | `references/advanced.md` | Only if the app has the feature |
| Reliability R1–R11 | `references/reliability.md` | Any app with users and network calls |
| Speed S1–S8 | `references/speed.md` | Any app with users and a database or API |
| Legal L1–L17 | `references/legal.md` | L1, L3, L4, L7, L17 always; the rest if the app has the feature |
| Playbooks | `references/launch.md` | Leaked keys, quick mode, double-check tools, launch reminders |

Run it before launch and again after every big feature.

## Security comes first

The user's standing rule: **if anything would make the app less secure, don't do it, and tell them you didn't.** This beats every other request, including the user's own, a speed or reliability fix, a legal item, a tip from a video, or a suggestion from a reviewer.

- If a requested change would weaken security, skip it. Don't do a partial or "temporary" version either (turning off a check, loosening a policy, `// TODO: re-enable`).
- Say so plainly, right away and in the report: what you didn't do, why, in one or two plain sentences, and the safe way to get the same result if there is one.
- If there's a safe version, offer it. Don't swap it in without telling the user.
- Not sure if something weakens security? Treat it as if it does and ask.

Examples: caching per-user data in a shared cache for speed, showing "paid" before the payment clears, turning off a webhook signature check because it "keeps failing", opening CORS to `*` to fix an error, putting a key in the browser to skip a server call, disabling RLS to make a query work.

**Quick mode:** if the user is short on time, asks for a "quick check", or is about to share the link, run the 10-minute launch check in `references/launch.md` instead of the full audit, then say plainly that a full audit is still needed.

**A key just leaked?** Go straight to the leaked-key emergency plan in `references/launch.md`, then come back for the audit.

## 1. Map the app (2 minutes)

Find out, from the code and config, not guesses. Write it as one line the user can confirm, e.g. "Next.js on Vercel, Supabase Postgres + Auth, Stripe, no GraphQL/WebSockets/SAML/XML".
- Frontend framework and what gets shipped to the browser (`public/`, `static/`, `dist/`, `src/` of a SPA, `*.html`).
- Backend: API routes, server actions, edge functions, serverless functions. Raw SQL anywhere.
- Database and auth: Supabase, Firebase, Prisma, raw SQL, Clerk, NextAuth, Auth0, custom JWT. Cookie sessions or bearer tokens. Login methods: password, magic link, Google, **Microsoft**, **SAML**, **authenticator codes**.
- Hosting: Vercel, Netlify, self-hosted, static folder, AWS. **CDN caching** of HTML or API responses. **Own proxy or server** (nginx, Caddy, load balancer, Node HTTP/2).
- Payments, file uploads, AI/LLM calls, any code that fetches a URL, **GraphQL**, **WebSockets**, **XML parsing** (SVG, office files, RSS, SAML), **server-side templates** (emails, PDFs).
- For legal checks: *analytics and pixels*, *subscriptions or trials*, *chatbots*, *faces or voice*, *microphone*, *training on user content*, *RAG or document indexes*, *SMS*, *marketing email*, *user uploads others can see*, *testimonials*, whether kids could use it, and whether EU users can sign up. Also find the privacy policy, terms and marketing pages (in the repo or ask for the URLs).
- Whether it's a mobile app going on the App Store or Google Play. If so, the store launch items in `launch.md` go in the report.
- Package manager and lockfile. The live URL, if there is one (README, package.json `homepage`, CNAME, deploy config). Ask the user only if it matters and you can't find it.

The bold items decide which advanced checks apply; the italic ones decide which legal checks apply.

## 2. Run the scanner and the dependency audit

```bash
python3 <skill-dir>/scripts/scan.py <project-root> --out <project-root>/.security-scan.json
# with a live site (adds /.env, /admin, keys in the browser, HTTPS redirect, cookie flags, CORS, headers):
python3 <skill-dir>/scripts/scan.py <project-root> --url https://example.com --out <project-root>/.security-scan.json
```

`<skill-dir>` is the folder this file is in. No dependencies. It scans the files, the full git history for secrets, and (with `--url`) the live site. It prints a summary per group and writes JSON. JSON check IDs: core 1–16, advanced 101–113 (A1 = 101), baseline 201–212 (B1 = 201), reliability 301–311 (R1 = 301), speed 501–508 (S1 = 501), legal 401–417 (L1 = 401), extras 0.

Then run the read-only dependency audit for the stack, if the tool is already there: `npm audit --omit=dev`, `pnpm audit --prod`, `yarn npm audit`, `pip-audit`, `bundle audit`. Don't install an audit tool without asking.

The scanner gives leads, not verdicts. It uses patterns, so it misses things and flags things that are fine. Open the file for every lead and decide. Delete `.security-scan.json` once the report is written (it can hold partial secrets). If you build the app (`npm run build`), scan again so the build output gets checked.

## 3. Review by hand

- **Core 16** (`checks.md`) and **Baseline 12** (`baseline.md`): every one, every time. Read the actual code: every route, every DB read and write, every auth path. Do this even when the scanner found nothing. Server-side authorization (checks 2, 4, 5, 8, 9) can't be pattern-matched well and is where most real holes are.
- **Advanced 13** (`advanced.md`): first check whether the feature exists. If not, mark N/A with one line saying how you can tell, and move on.
- **Reliability 11** (`reliability.md`): read every screen that loads or submits data, not just the API code. Most problems are missing states (loading, error, empty, retry, timeout).
- **Speed 8** (`speed.md`): measure first (Lighthouse, query counts), then look for N+1 queries, missing indexes, unbounded lists, heavy images and bundles. Speed fixes must never weaken security: no per-user data in shared caches, no optimistic UI on payments.
- **Legal 17** (`legal.md`): check the code, the privacy policy, the terms and the marketing copy. Treat it as a checklist, not legal advice, and say so.

For each check, decide:
- **Applies:** yes / no / can't tell from the repo.
- **Evidence:** file and line if yes, or how you can tell it doesn't apply.
- **Fix:** what the fix would change in this codebase.
- **Severity** if yes: critical (anyone can take money, data or accounts now), high, medium, low.

## 3b. Adversarial review: try to break it

Asking "is this secure?" gets "looks fine." Asking reviewers to break it finds the holes. After your own review, and before showing the plan:

1. **Spawn one or two independent reviewers** (the Agent tool, if available). Give each the repo path, the one-line stack map, `references/checks.md` and `references/baseline.md`, and this brief: *"You are an attacker. Find ways to read other users' data, raise your own limits or credits, skip payment, act as an admin, or leak keys. For each, give file:line and the exact request you'd send."* Do **not** give them your findings: you want a read that isn't anchored on yours. If you can, give one reviewer the auth, data and payment paths and the other the API routes and the client.
2. **Reconcile.** For each reviewer finding you missed, confirm it in the code and add it. For each of your findings a reviewer disputes, re-check it and keep or drop it with a reason. Note in the report which findings came from the adversarial review.
3. **Second round after fixes** (step 5): have a reviewer try to break each fix specifically.

No agent tool? Do the same yourself in a separate pass: reread the auth, data and payment paths as an attacker, assuming every earlier conclusion is wrong.

For apps with many users or payments, suggest to the user (don't set up without asking): a second model reviewing the same code (e.g. another AI coding agent), and an AI pull-request reviewer (e.g. Greptile) on every PR. These cost money; say so. A clean review is still not proof that the app is secure.

## 4. Show the plan and wait

Post the audit in chat:
1. The "yes" items, worst first, all groups together, each with file:line and the fix. Then "can't tell", then a one-line list of "no" items.
2. A numbered fix plan in this order: **leaked or exposed keys → database access (RLS, views, IDOR, user-editable limits) → login and admin routes → payments → everything else.** High-risk legal items (public data, trackers firing before consent, broken deletion promises) go with "database access". Reliability, speed and the remaining legal items come last. Within each group, smallest safe change first.
3. **Settings the user must check or change**, which you can't see or do from the repo. Name the exact setting and where it lives, e.g. "Supabase → Authentication → Rate Limits", "Vercel → Project → Settings → Environment Variables", "AWS EC2 → Modify instance metadata options → IMDSv2 required", "Cloudflare → Caching → Cache Rules". Include key rotation (leaked-key plan in `launch.md`).

Then stop and ask which items to fix. If the user already said to go ahead without asking, skip the wait.

## 5. Fix what was approved, one at a time

1. **Back up first.** Commit or stash nothing of the user's without asking; if the working tree is clean and you're on a main branch, create a branch such as `security-pass` so every change is easy to review or undo. Tell the user the branch name.
2. Fix one approved item at a time, using the fix in the reference file and the project's existing libraries and style.
3. After each fix, run the project's checks (tests, typecheck, lint, build, whichever exist). If one fails, fix or revert before moving on.
4. **Prove it like an attacker.** Run the check's **Test** from the reference file (reliability tests use network throttling, offline mode and blocked requests; see `reliability.md`. Speed fixes are proven with before and after numbers; see `speed.md`). If the app runs locally, run it (curl, a script, or a test file added to the project's suite). If it can't run, write the test as an automated test or give the user the exact steps. A fix only counts as Fixed once its test passes; otherwise it's Needs you.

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
- When done, re-run the scanner and the dependency audit, and run the second adversarial round on the fixes (step 3b). Report what still fails.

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

## Reliability checks (R1–R11)
<same columns, all 11 rows, every time>

## Speed checks (S1–S8)
<same columns, all 8 rows, every time. In "Tested", give the before and after numbers (load time, query count, page weight).>

## Legal and compliance checks (L1–L17)
A checklist, not legal advice. <same columns, all 17 rows, every time. N/A rows get one line on how you can tell.>

## Adversarial review
<Who reviewed (subagents or a separate pass), what they found that the first review missed, what was disputed and why, and the result of the second round on the fixes.>

## Details
<One short section per Fixed or Needs-you item: the risk in one line, evidence (file:line), the fix, and the test you ran with its result, or the exact next step.>

## Not done for security
<Each request, fix or suggestion you skipped because it would weaken security: what it was, why, and the safe alternative if there is one. Write "None" if nothing was skipped.>

## Extra findings
<Anything outside the checks: committed junk files, source maps, etc.>

## Double-check my work
<The double-check tools list from launch.md.>

## Launch readiness (not security, not audited)
<The four launch reminders from launch.md as a checklist. For iOS or Android apps, add the App Store and Google Play items too.>

## Limits
This is a first pass, not a guarantee. It only covers what's in the repo<, plus the live URL>. It can't see settings in live dashboards (Supabase, hosting, CDN, AWS, Stripe), and it can miss things. For apps handling payments, health or sensitive personal data, get a professional security review too. The legal checks are a checklist, not legal advice: if the app touches money, faces, voices, kids or health data, have a licensed lawyer review it. Run this again after every big feature.
<Plus anything specific you couldn't check: no live URL, couldn't run the app, etc.>
```

Status meanings: **Pass** = you checked the real code and it's handled. **Fixed** = it was broken, you changed code, and its test passed. **Needs you** = still open, needs the user (key rotation, a setting, a decision, a package install, a fix they didn't approve, or a fix you couldn't test). **N/A** = the feature doesn't exist in this app.

Then tell the user in chat, in a few lines: counts by status, the top "Do these now" items, and the report path.
