# Baseline: B1 to B12

The basics every app needs, whatever the stack. Always run these. Most take a minute each. Each check has a **Test**: run it to prove the fix works. A fix only counts once its test passes.

---

## B1. SQL injection (parameterized queries)
**What it is:** SQL built by gluing user input into a string. Someone types `' OR 1=1 --` and reads or deletes the whole table.
**Applies to:** any app that writes SQL itself, including raw queries inside an ORM. Supabase client calls (`.from().select()`) and normal ORM methods are safe; `.rpc()` into a function that builds SQL with `EXECUTE` is not.
**Look for:** `query(`, `execute(`, `raw(`, `sequelize.query`, `knex.raw`, `db.run/all/get`, `cursor.execute` with template strings (`${…}`), `+` concatenation, f-strings, `%` or `.format()`. Prisma `$queryRawUnsafe` / `$executeRawUnsafe`. Postgres functions using `EXECUTE` with string concatenation.
**Fix:** parameterized queries (`$1`, `?`, `%s` with a params tuple) or the ORM's normal methods. Prisma: tagged `$queryRaw\`…\``, never the Unsafe versions with user input. Column or table names from users go through an allow-list.
**Test:** put `' OR '1'='1` and `'; --` into every search box, filter and id. The app must return nothing extra and no SQL error.

## B2. Password storage
**What it is:** passwords stored as plain text, or hashed with fast hashes (MD5, SHA1, SHA256). One database leak hands over every password, and people reuse them.
**Applies to:** apps that store passwords themselves. Hosted auth (Supabase, Clerk, Auth0, Firebase) handles this.
**Look for:** `md5`, `sha1`, `sha256`, `createHash` near `password`; password columns written straight from the request; homemade hashing.
**Fix:** bcrypt (cost 12+) or Argon2id, salted by the library. Hash only the password (see A1 for the 72-byte cutoff). Migrate old hashes on next login. Never log or email passwords.
**Test:** look at the users table. Every password should look like `$2b$12$…` or `$argon2id$…`, never readable text or a 32/40-character hex string.

## B3. Server-side input validation
**What it is:** checks that only run in the browser. Anyone can skip them with dev tools or curl.
**Applies to:** every API route, server action and form handler.
**Look for:** endpoints that use request fields without a schema check: type, length, range, format, required fields. Is there a validation library (zod, valibot, yup, joi, pydantic, class-validator, express-validator)?
**Fix:** validate every input on the server with a schema. Reject anything outside the allowed type, length and range. Cap string and array lengths. This also backs up checks 5 and 8.
**Test:** send a request with a negative quantity, a 1 MB string, a missing field and a wrong type. Each must get a clear 400, not a crash or a save.

## B4. HTTPS everywhere
**What it is:** plain HTTP lets anyone on the same Wi-Fi read or change traffic, including login cookies.
**Applies to:** every live site. Most hosts force HTTPS by default; custom servers and custom domains are where it slips.
**Look for:** live site: does `http://` redirect to `https://`? Is `Strict-Transport-Security` set? Code: hardcoded `http://` API or asset URLs (mixed content).
**Fix:** redirect all HTTP to HTTPS (host setting or server config). Add `Strict-Transport-Security: max-age=31536000; includeSubDomains`. Switch hardcoded URLs to `https://`.
**Test:** open `http://yourdomain.com`. It should jump straight to `https://`. Run SSL Labs and aim for an A.

## B5. Session cookie flags
**What it is:** a session cookie readable by JavaScript can be stolen by any XSS. One sent over HTTP can be sniffed. One without SameSite helps CSRF.
**Applies to:** apps that set their own cookies for login or sessions.
**Look for:** `res.cookie(`, `cookies().set(`, `setCookie(`, `set_cookie(`, session middleware config. Live: the `Set-Cookie` headers.
**Fix:** session cookies get `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`), a sensible expiry, and the narrowest `Path`/`Domain`.
**Test:** dev tools → Application → Cookies. The session cookie shows HttpOnly ✓, Secure ✓, SameSite Lax or Strict. `document.cookie` in the console must not show it.

## B6. CSRF
**What it is:** with cookie-based login, another site can make a logged-in user's browser send requests to your app, like "change email" or "delete account".
**Applies to:** apps using cookie sessions for state-changing requests. Token-in-header auth (Authorization: Bearer) and Next.js Server Actions (built-in Origin check) are mostly covered.
**Look for:** cookie sessions plus POST/PUT/PATCH/DELETE routes with no CSRF token, no Origin/Referer check, and cookies without SameSite.
**Fix:** use the framework's CSRF protection (Django, Rails, Laravel have it; Express: `csrf-csrf` or a double-submit token), plus `SameSite=Lax` cookies and an Origin check on state-changing routes. Never change state on GET.
**Test:** from a page on a different origin, submit a form that POSTs to a state-changing route while logged in. It must be rejected.

## B7. CORS
**What it is:** CORS decides which other websites may call your API from a browser. `*` with credentials, or reflecting any Origin, lets any site read logged-in users' data.
**Applies to:** apps with an API called from browsers.
**Look for:** `Access-Control-Allow-Origin: *`, `origin: true`, `origin: '*'`, `cors()` with no options, code that echoes the request Origin, combined with `credentials: true`.
**Fix:** allow-list your production and local domains only. Never wildcard or reflect origins on authenticated endpoints.
**Test:** `curl -H "Origin: https://evil.example" -I https://yourdomain.com/api/…`. The response must not echo that origin, especially not with `Access-Control-Allow-Credentials: true`.

## B8. Security headers
**What it is:** headers that turn off whole classes of attack: Content-Security-Policy (XSS backstop), Strict-Transport-Security, X-Content-Type-Options, frame-ancestors / X-Frame-Options (clickjacking), Referrer-Policy.
**Applies to:** every live site.
**Look for:** where headers are set: `next.config` `headers()`, `vercel.json`, `netlify.toml`, `_headers`, `helmet`, server config. Live: the response headers.
**Fix:** add them in the one place the stack sets headers. Start CSP in report-only mode if scripts might break, then enforce.
**Test:** scan on securityheaders.com and Mozilla HTTP Observatory. Aim for an A.

## B9. Debug mode and error pages
**What it is:** debug mode and stack traces leak file paths, queries and sometimes secrets.
**Applies to:** every app with a server.
**Look for:** `DEBUG = True`, `app.run(debug=True)`, error handlers that send `err.stack` or `err.message` to the client, verbose ORM errors returned to users, `NODE_ENV` not set to production.
**Fix:** debug off in production. Users see a friendly message with a reference ID; full details go to server logs only.
**Test:** trigger an error in production (bad id, malformed JSON). You should see a plain message, no stack trace, path or SQL.

## B10. Dependencies
**What it is:** old packages with known holes, and unused packages that are extra code you trust for nothing.
**Applies to:** every project with a package manager.
**Look for:** run the audit (read-only): `npm audit --omit=dev`, `pnpm audit --prod`, `yarn npm audit`, `pip-audit` (only if already installed), `bundle audit` (if installed). Unused packages: imports vs. `package.json`.
**Fix:** update packages with high or critical issues, listing breaking changes to test. Remove unused packages. Suggest Dependabot alerts. Installing or upgrading needs the user's OK. Don't run `npx depcheck` without asking: npx downloads a package.
**Test:** the audit shows no high or critical issues, and the app still builds and passes tests.

## B11. Secrets in git history
**What it is:** deleting a key from the latest commit doesn't remove it. Anyone with the repo can read every old commit.
**Applies to:** every git repo, and urgently any public one.
**Look for:** the scanner checks every commit's added lines for key patterns and lists every `.env` file ever committed. For a deeper scan, suggest `gitleaks git -v` or `trufflehog git file://.` (the user installs them).
**Fix:** every key found in history counts as leaked: follow the leaked-key emergency plan in `launch.md`. Rewriting history only after asking, and only after the keys are rotated (rotation is what actually protects you). Suggest gitleaks as a pre-commit hook or CI check.
**Test:** rerun the history scan after rotation. Every key found must show as revoked in its provider's dashboard.

## B12. Logging and alerts
**What it is:** if nobody records failed logins, resets and admin actions, an attack can run for weeks unnoticed.
**Applies to:** every app with logins or admin actions.
**Look for:** logging on failed logins, password resets, admin actions, permission errors (403s), payment failures. Also the opposite: logs that include passwords, tokens, keys or full card data.
**Fix:** log those security events with user ID, IP and time, never secrets. Use the stack's logger or error tracker (pino, winston, Sentry, the host's logs). Set one simple alert for spikes in failed logins or 403s.
**Test:** fail a login 10 times. You should see it in the logs, and the logs should not contain the password.
