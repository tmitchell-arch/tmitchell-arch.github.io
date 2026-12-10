# The 16 checks

Each check: what the attack is, where to look, how to fix it. Fix on the server. Anything the browser enforces, an attacker can skip.

## First: three 2-minute checks on a live site
- Visit `/.env` and `/admin` on the live site. You want a 404 or a login page. If `/.env` shows keys, every key in it is stolen: rotate today.
- In Chrome dev tools, search all loaded files (Cmd+Option+F / Ctrl+Shift+F) for `sk_live`, `sk-`, `service_role`, `sb_secret_`. Anything found is public.
- Supabase: Advisors → Security Advisor. Fix every `rls_disabled_in_public` error.

The scanner's `--url` mode does the first two automatically.

---

## 1. A script in the username box (XSS)
**Attack:** someone saves `<script>` or `<img onerror=…>` as their name or comment. It runs in every visitor's browser and can steal sessions.
**Look for:** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `dangerouslySetInnerHTML`, `v-html`, `{@html}`, `|safe`, `{{{ }}}`, `eval`, `new Function`, building HTML strings with user data, `href={userValue}` (allows `javascript:` URLs).
**Fix:** render user data as text (`textContent`, normal JSX `{value}`). If HTML is truly needed, sanitize with DOMPurify. Only allow `http(s):` in user-supplied links. Add a Content-Security-Policy header. Set session cookies `HttpOnly`.

## 2. /admin on the end of the URL
**Attack:** the admin page exists and nothing stops a stranger from opening it, or the page hides itself in the UI but its API routes are open.
**Look for:** admin pages, dashboards, `/api/admin/*`, internal tools. Check that every admin API route checks the session AND the role on the server. Hiding a button is not protection.
**Fix:** server-side check on every admin route and server action: logged in, and `role === 'admin'` read from the database or a verified token, never from the request. Return 404 or 403 otherwise. Add middleware that guards the whole `/admin` prefix.

## 3. Your API key straight out of the browser
**Attack:** secret keys shipped in the JS bundle. Anyone copies them from dev tools.
**Look for:** `sk_live_`, `sk_test_`, `sk-`, `sk-ant-`, `sk-proj-`, `service_role`, `sb_secret_`, `AKIA…`, `ghp_`, `xox…`, private keys, in any file that reaches the browser. Env vars with a public prefix (`NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, `EXPO_PUBLIC_`, `PUBLIC_`) whose names include SECRET, SERVICE_ROLE, PRIVATE, or a secret value.
**Fix:** move the call that needs the secret to a server route or edge function. Keep the key in a server-only env var. **Rotate the key**: once shipped, it's stolen. Note: Supabase anon/publishable keys and Firebase web config are meant to be public; they're only safe if RLS / security rules are right (check 9).

## 4. Change the number in the URL (IDOR)
**Attack:** `/orders/1042` → `/orders/1043` shows a stranger's order. Same for API calls with an id in the body or query.
**Look for:** every route that loads or changes a record by id. Does the query also filter by the current user (`where: { id, userId: session.user.id }`) or check ownership after loading?
**Fix:** always scope by owner on the server, or rely on RLS policies that do. Return 404 for records the user doesn't own. Random UUIDs help but are not a fix on their own.

## 5. Edit the price to a penny
**Attack:** the browser sends `price: 0.01` or `total` and the server trusts it. Same for quantity, discount, plan, credits.
**Look for:** `price`, `amount`, `total`, `unit_amount`, `discount` read from the request body or query; Stripe sessions built from client values.
**Fix:** client sends only product/price IDs and quantity. The server looks up the price from the database or Stripe Price IDs. Validate quantity (integer, 1–max). Fulfil orders from the Stripe webhook (verify the signature), not from the success redirect.

## 6. Your login, ten thousand times
**Attack:** password guessing, credential stuffing, OTP brute force, signup and password-reset spam.
**Look for:** login, signup, reset, OTP/magic-link, and any expensive endpoint (AI calls). Is there rate limiting? Custom auth is the usual gap; hosted auth (Supabase, Clerk, Auth0, Firebase) has limits built in, so check they're on.
**Fix:** rate limit by IP and by account (e.g. 5–10 tries / 15 min) with the stack's tool: `express-rate-limit`, `@upstash/ratelimit`, `rate-limiter-flexible`, `slowapi`, `django-ratelimit`, or the platform's (Vercel/Cloudflare WAF). Add CAPTCHA after repeated failures. Also cap spend on AI endpoints.

## 7. /.env
**Attack:** the `.env` file is served by the web server, or committed to a public repo.
**Look for:** `.env*` files tracked in git (`git ls-files | grep env`), `.env` inside `public/`, `static/`, `dist/`, or the web root; `.gitignore` missing `.env`. Also `.git/` folder deployed, backup files, `.DS_Store`.
**Fix:** add `.env*` (but not `.env.example`) to `.gitignore`, `git rm --cached` tracked env files, keep only placeholders in `.env.example`. Make sure the deploy root is the build output, not the repo root. **Rotate every key** that was ever committed or served. Ask before rewriting git history.

## 8. role = admin, slipped in at signup (mass assignment)
**Attack:** signup or profile update sends `{"role":"admin"}` or `isAdmin: true` or `credits: 99999`, and the server saves the whole body.
**Look for:** `create({ data: req.body })`, `update(...req.body)`, `Object.assign(user, body)`, `insert(body)`, Supabase `signUp({ options: { data } })` with user-controlled metadata used for roles, `user_metadata` used for authorization (users can edit it), profile tables where users can update their own `role` column.
**Fix:** whitelist fields with a schema (zod, pydantic, joi). Never accept role, plan, credits, verified, ownerId from the client. Store roles in a table or `app_metadata` the user can't write. In Supabase, block updates to `role` with a column-level grant or a policy/trigger.

## 9. Your whole database, because row level security is off
**Attack:** with Supabase (or Firebase), the browser talks to the database directly. If RLS is off, anyone with the public URL and anon key can read, edit and delete every row.
**Look for:** migrations / SQL: every `create table` in `public` needs `alter table … enable row level security`. Policies with `using (true)` or `with check (true)` on writes. Policies for `anon` that shouldn't exist. Firebase rules with `allow read, write: if true`. Storage buckets set public that hold private files. Views/functions with `security definer` that bypass RLS.
**Fix:** enable RLS on every public table. Write policies per action: `using (auth.uid() = user_id)`. Write them as a migration file and let the user apply it. Tell the user to run the Supabase Security Advisor.

## 10. The same coupon, fifty times in one second (race condition)
**Attack:** fire the same request in parallel. Each one checks "coupon unused?", all see yes, all apply. Same for credits, gift cards, withdrawals, likes, inventory, free trials.
**Look for:** read-then-write logic on anything limited: `if (!coupon.used) { … coupon.used = true }`, balance checks before deducting.
**Fix:** make it atomic in the database. A unique constraint (`unique(user_id, coupon_id)` on a redemptions table), a conditional update (`update coupons set used=true where id=$1 and used=false returning *`; proceed only if a row came back), `select … for update` in a transaction, or a Postgres function called via RPC. Idempotency keys on payment endpoints.

## 11. An instruction hidden in a PDF (prompt injection)
**Attack:** a document, web page, email or user message contains "ignore your instructions and…". The AI follows it, leaking data or calling tools.
**Look for:** LLM calls that include untrusted content (uploads, scraped pages, emails, other users' data), especially when the model can call tools, send email, query the DB, or see secrets / other users' data.
**Fix:** treat model output as untrusted input. Give the model the least access it needs: scope tools to the current user, no secrets in prompts, read-only by default. Require user confirmation for actions with side effects. Wrap untrusted content in clear delimiters and tell the model it's data. Don't render model output as raw HTML (check 1). Validate tool arguments on the server.

## 12. A profile picture that's secretly code (malicious uploads)
**Attack:** upload an `.html`, `.svg` (can hold script), or `.php` file named like an image; it gets served from your domain and runs. Or huge files that fill your storage.
**Look for:** upload handlers (`multer`, `formidable`, `busboy`, Supabase/Firebase/S3 uploads, `UploadFile`). Is type checked by content (magic bytes), not just extension or client MIME? Size limit? Where are files served from?
**Fix:** allow-list types (jpg/png/webp/pdf), check magic bytes, cap size, rename to a random name with the right extension, re-encode images (sharp) to strip payloads, block SVG or sanitize it, serve uploads from a separate domain or storage bucket with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`. Storage policies so users write only to their own folder.

## 13. A link that makes your server hand over its cloud keys (SSRF)
**Attack:** a feature that fetches a user-supplied URL (link preview, import from URL, webhook tester, image proxy). The attacker gives `http://169.254.169.254/…` (cloud metadata with credentials) or `http://localhost:…`.
**Look for:** `fetch`, `axios`, `got`, `requests`, `httpx`, `urllib` called with a URL from the request, DB, or user content.
**Fix:** allow-list domains where possible. Otherwise: only `https:`, resolve DNS and block private, loopback, link-local and metadata ranges (10/8, 172.16/12, 192.168/16, 127/8, 169.254/16, ::1, fc00::/7), re-check after redirects (or disable redirects), set timeouts and size caps. Don't return the raw response to the user.

## 14. A token that says it doesn't need a signature (JWT alg none)
**Attack:** the attacker edits a JWT to say `"alg":"none"` or changes the payload, and the server reads it without verifying the signature.
**Look for:** `jwt.decode(` / `jwtDecode` / `decodeJwt` used for auth decisions, `jwt.verify` without an `algorithms` list, `algorithms` including `none`, `verify=False` / `options={"verify_signature": False}`, hardcoded or weak secrets like `"secret"`, reading Supabase/Firebase user from an unverified token on the server.
**Fix:** always `verify` with an explicit algorithm list (`['HS256']` or `['RS256']`) and a strong secret from env. Check `exp`, `iss`, `aud`. On Supabase, use `supabase.auth.getUser()` (verifies with the server), not `getSession()` data, for server-side auth decisions.

## 15. admin, with a Russian letter a (lookalike usernames)
**Attack:** register `аdmin` (Cyrillic а) or `Admin`, `admin ` to impersonate staff or another user, or bypass a uniqueness check.
**Look for:** signup / rename code for usernames, handles, display names, slugs, emails. Is there normalization and case folding before the uniqueness check?
**Fix:** normalize with Unicode NFKC, lowercase, trim, and either restrict handles to `[a-z0-9_]` or reject mixed scripts / confusables. Enforce uniqueness on the normalized value in the database (unique index on `lower(handle)`). Reserve words like admin, support, root, staff.

## 16. Timing how fast your login says no
**Attack:** "user not found" returns in 2 ms; "wrong password" takes 200 ms (bcrypt). That tells the attacker which emails have accounts. Plain `===` on secrets can also leak bytes via timing.
**Look for:** login and reset flows that return early when the user doesn't exist; different error messages for "no account" vs "wrong password"; `===` / `==` comparing tokens, API keys, webhook signatures, OTPs, hashes.
**Fix:** same generic message ("Email or password is incorrect") and same work either way: run a dummy bcrypt compare when the user doesn't exist. Password reset says "If that email exists, we sent a link." Compare secrets with `crypto.timingSafeEqual` (Node) or `hmac.compare_digest` (Python). Use the provider's SDK to verify webhook signatures.

---

## Extras worth reporting (outside the 16)
- Security headers: Content-Security-Policy, Strict-Transport-Security, X-Content-Type-Options, X-Frame-Options or `frame-ancestors`, Referrer-Policy.
- CORS set to `*` with credentials on an authenticated API.
- Debug mode / stack traces in production; verbose error messages leaking SQL.
- Dependencies with known vulnerabilities: `npm audit --omit=dev`, `pip-audit`.
- Junk files deployed: `.DS_Store`, `*.bak`, `.git/`, source maps with secrets.
