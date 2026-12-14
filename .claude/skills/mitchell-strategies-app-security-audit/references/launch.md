# Launch playbooks

## Leaked-key emergency plan

Use this for any key that was ever in browser code, in a public or shared repo (including old commits), in a reachable `.env`, in logs, or pasted somewhere public. Assume it's stolen. Speed matters more than perfection.

1. **Revoke it at the provider** (Stripe, OpenAI, Anthropic, Supabase, AWS, etc.). Deleting it from code does nothing.
2. **Create a new key** and store it only in server-side environment variables (host dashboard, or `.env` that's gitignored). Never in frontend code or git.
3. **Update every place that uses it.** Find them in the code; list the env var names in every environment (local, preview, production).
4. **Redeploy**, then confirm the old key shows as revoked.
5. **Check for misuse:** the provider's usage logs and billing for spikes or calls you don't recognise, around and after the leak date. For database keys, check for new users, deleted rows or exports.
6. **Stop it happening again:** `.env*` in `.gitignore`, gitleaks as a pre-commit hook or CI check, and the scanner in this skill before each launch.

Claude can't do steps 1, 2, 4 or 5. Give the user the exact dashboard path for each provider, e.g. "Stripe → Developers → API keys → Roll key", "Supabase → Project Settings → API Keys", "OpenAI → API keys → Revoke". Find each place the key is used yourself.

## Quick mode: the 10-minute launch check

Use when the user says they're short on time, wants a "quick check", or is about to share the link. Check only these, with the test for each. Then say plainly that a full audit is still needed.

1. HTTPS forced, no mixed content (B4)
2. No secret keys in frontend code or the built JS bundle (check 3)
3. Row level security on every table, no open views (check 9)
4. Every private page and API route checks login on the server (check 2)
5. Admin routes check the role on the server (check 2)
6. Rate limit on login, signup and password reset (check 6)
7. Prices and payments verified on the server (check 5)
8. Debug mode off, generic error pages (B9)
9. `/.env` and `/.git/config` return 404 (check 7)
10. Dependency audit shows no high or critical issues (B10)

Report it as a 10-row table with Pass / Fixed / Needs you.

## Double-check tools (all free to start)

List these at the end of every report, so the user can check Claude's work:
- **securityheaders.com**: grades security headers.
- **Mozilla HTTP Observatory** (developer.mozilla.org/en-US/observatory): headers, cookies, HTTPS.
- **SSL Labs** (ssllabs.com/ssltest): HTTPS / TLS setup.
- **Gitleaks** and **TruffleHog**: secrets in the repo and its git history.
- **npm audit / pip-audit / GitHub Dependabot**: known-vulnerable packages, with alerts.
- **OWASP ZAP**: free scanner that attacks a running app the way a hacker would. Only point it at apps the user owns.
- **OWASP Top 10** and **OWASP Cheat Sheet Series**: reference for every topic.

## Launch readiness reminders (not security, not audited)

These kill launches too, but Claude can't do them or check them from the code. Put them in every full report as a checklist for the user:
- [ ] **Restore a backup somewhere.** A backup you've never restored is just a folder. Restore to a scratch database and check the data is there.
- [ ] **Run a live payment in production.** Real card, real money, then refund it. Sandbox doesn't catch live-mode keys, webhooks or tax settings.
- [ ] **Load test the main table.** Not the whole app: the one table everything reads and writes. Simulate launch-day traffic on reads and writes and watch for slow queries and timeouts.
- [ ] **Terms and privacy policy that fit this business.** Cover user content, data ownership, privacy and disputes. A template copied from a competitor was written for a different business. Get a lawyer for anything handling payments, health or kids' data. The legal checks (`legal.md`, L1–L17) cover what the code has to match.

## App Store and Google Play launch (mobile apps only)

From Eeshan Kulkarni, who shipped two apps and learned these the hard way. Add these to the report's launch checklist when the app is going on a store:
- [ ] **Read the App Store Review Guidelines before you submit.** Apple rejects for rules most people have never heard of. Common ones: naming another platform like Android in your description or screenshots, placeholder text, broken links, no privacy policy link, no way to delete your account inside the app (see L3), third-party login with no Sign in with Apple or similar privacy-focused option, and digital goods sold outside in-app purchase. Give the reviewer a working demo login.
- [ ] **Set up a business address before you sell in the EU.** Under the EU Digital Services Act, Apple shows a trader's address, phone and email on the App Store page. If you're solo and skip this, that's your home address. Get a business address or virtual office first.
- [ ] **Apply for the App Store Small Business Program.** Apple's cut drops from 30% to 15% if you made under $1M last year. It's not automatic: you have to apply. On Google Play, check your account is set up for the 15% rate on your first $1M.
- [ ] **Ship a force-update screen in version 1.** People don't update. At launch, the app checks a minimum version from your server or remote config and blocks with an "Update now" screen if it's too old. Build it before launch, or you can't push old users off a broken version later.
- [ ] **Nominate the app for featuring.** App Store Connect has a Featuring Nominations form. It's free. Submit a few weeks before launch or a big update.
