# Advanced tier: A1 to A13

Pen-test-level attacks. Most apps hit only a few, because most need a specific feature: GraphQL, SAML, your own server, XML uploads. For each one, first decide whether the feature exists. If it doesn't, mark it N/A with one line saying how you can tell from the code or config, and move on.

Each has a real incident behind it. The named company bugs were fixed long ago; the point is to check this app.

---

## A1. bcrypt's 72-byte cutoff
**What it is:** bcrypt reads only the first 72 bytes. Okta bcrypt-hashed userId + username + password as a cache key, so with a 52+ character username the password fell past the cutoff and could be skipped (Okta advisory, Nov 2024).
**Applies if:** bcrypt hashes anything besides the password on its own: username + password, an ID in front, a pepper.
**Look for:** `bcrypt.hash(` / `hashpw(` with concatenation, template strings or joins. Password inputs with no max length.
**Fix:** hash only the password. Enforce a 72-byte max (bytes, not characters). Argon2id for new systems. If an auth provider handles passwords, let it.

## A2. Predictable random tokens
**What it is:** `Math.random()` isn't cryptographically secure. Reset tokens, invite codes or session IDs made with it can be predicted (MDN).
**Applies if:** any token, code or ID that guards something is generated in app code.
**Look for:** `Math.random` near token/code/invite/reset/session/otp/key; Python `random.*` for the same; `uuid` v1.
**Fix:** `crypto.getRandomValues`, `crypto.randomUUID()`, `crypto.randomBytes` (Node), `secrets.token_urlsafe` (Python).

## A3. Authenticator code replay
**What it is:** a TOTP code stays valid for its whole 30-second step. If the server accepts it twice, anyone who sees it once can use it. RFC 6238 section 5.2: the verifier MUST NOT accept a code again after it was accepted.
**Applies if:** the app verifies authenticator codes itself (otplib, speakeasy, pyotp) rather than through an auth provider.
**Look for:** the verify call. Is the last accepted time step stored per user?
**Fix:** store the last accepted time step per user and refuse any code from that step or earlier. Also rate-limit code attempts (check 6).

## A4. Regex that freezes the server (ReDoS)
**What it is:** some regexes take exponentially long on crafted input, so one request pins a CPU. Stack Overflow went down for 34 minutes in July 2016 from one malformed post.
**Applies if:** regexes with nested repetition run on user input: validation, parsing, search.
**Look for:** nested quantifiers like `(a+)+`, `(\w+)*`, `(.*a){n}`, overlapping alternation `(a|a)+` on server-side input.
**Fix:** cap input length before any regex runs. Rewrite the pattern without nested quantifiers, or replace it with plain string functions. Use a vetted validator for emails/URLs.

## A5. Microsoft login matched by email (nOAuth)
**What it is:** in Azure AD / Entra the email claim can be set to an address the account doesn't own. An app that finds or merges users by that email hands over the account (Descope research).
**Applies if:** the app offers "Log in with Microsoft".
**Look for:** user lookup or account linking by `email` after a Microsoft login.
**Fix:** match users on `oid` + `tid` together (or `sub`), never the email claim. Never merge accounts on an unverified email. Dashboard item: check the auth provider's account-linking setting.

## A6. GraphQL alias brute force
**What it is:** one GraphQL request can run the same mutation hundreds of times under different aliases. A per-request rate limiter sees one request while the server checks hundreds of codes (PortSwigger).
**Applies if:** the app has a GraphQL API.
**Look for:** login, 2FA, reset-code, coupon or invite mutations reachable via GraphQL. Any alias or batch limits?
**Fix:** count attempts per account on the server inside the resolver, not per HTTP request. Cap aliases and batched operations per request (e.g. `graphql-armor`), and add query depth/cost limits.

## A7. SAML signature bypass (CVE-2024-45409)
**What it is:** a ruby-saml bug let anyone with any signed SAML document forge a login as any user. Scored 9.9; GitLab shipped a critical patch.
**Applies if:** the app offers SAML single sign-on.
**Look for:** SAML libraries in lockfiles. ruby-saml must be 1.17.0+, omniauth-saml 2.2.1+. Other SAML libraries: latest release.
**Fix:** update the library. Ask before installing or upgrading.

## A8. Homemade CBC encryption (padding oracle)
**What it is:** if the app encrypts cookies or tokens itself in CBC mode and answers differently when padding is wrong, an attacker can decrypt (and forge) the data without the key (OWASP WSTG).
**Applies if:** the app encrypts cookies or tokens itself.
**Look for:** `aes-*-cbc`, `AES.MODE_CBC`, `modes.CBC`; different errors for decryption failures.
**Fix:** authenticated encryption (AES-GCM) or the framework's encrypted sessions. One generic error for any decryption failure.

## A9. Server-side template injection
**What it is:** user input becomes part of the template text instead of a value passed in, and the engine runs it. Can mean full server takeover. Classic test: `${7*7}` returns 49 (PortSwigger).
**Applies if:** templates are built from user input: custom emails, PDFs, user-designed pages.
**Look for:** `render_template_string(user_input)`, `Handlebars.compile(req.body…)`, `ejs.render(userString)`, `Environment().from_string(…)`, string-concatenated templates.
**Fix:** pass input as variables, never into template text. If users must write templates, use a logic-less engine (Mustache) or a sandbox.

## A10. XML external entities (XXE)
**What it is:** XML can define an entity that points at a file, and a parser with that feature on pastes the file into the result. Attackers read server files (PortSwigger).
**Applies if:** the app parses XML from users, which includes SVG and office-file uploads, RSS feeds and SAML.
**Look for:** XML parsers in server code and their options: `noent: true`, `resolve_entities=True`, `load_dtd=True`, Java `DocumentBuilderFactory` defaults.
**Fix:** turn off external entities, DTDs and XInclude. In Python use `defusedxml`. Cross-check with check 12 (uploads).

## A11. Cross-site WebSocket hijacking
**What it is:** browsers send cookies when any site opens a WebSocket to your server. If the handshake checks nothing else, a page on another site can open the socket as the logged-in user and talk both ways (PortSwigger).
**Applies if:** the app uses WebSockets with cookie sessions.
**Look for:** the handshake / `connection` handler. Does it check `Origin` against an allow-list and require a per-session token?
**Fix:** check the Origin header on the handshake and require a CSRF-style token (or auth token in the first message rather than relying on cookies).

## A12. Web cache poisoning
**What it is:** a CDN decides what's "the same page" from a few request parts (the cache key). If the app builds a response from a header outside the key, like `X-Forwarded-Host`, one bad request gets cached and served to everyone (PortSwigger).
**Applies if:** a CDN caches HTML or API responses AND the app reads headers like `X-Forwarded-Host`, `X-Forwarded-Scheme`, `X-Original-URL`.
**Look for:** URLs, redirects or script tags built from request headers; cache-control on dynamic pages.
**Fix:** build absolute URLs from a configured base URL, not request headers. Cache only static responses. Dashboard item: name the exact CDN cache rule to check.

## A13. Own HTTP/2 server or proxy (Rapid Reset, request smuggling)
**What it is:** Rapid Reset (CVE-2023-44487) opens and cancels HTTP/2 requests over and over; Google saw 398 million requests per second. Request smuggling hides a second request inside the first when a proxy and server disagree where a request ends (both `Content-Length` and `Transfer-Encoding`).
**Applies if:** the app runs its own nginx, Caddy, HAProxy, Envoy, load balancer or Node HTTP/2 server. Managed hosts and CDNs (Vercel, Netlify, Cloudflare) handle this.
**Look for:** proxy configs, Dockerfiles, `http2.createSecureServer`, server versions.
**Fix:** update whatever terminates HTTP/2 to a release patched for CVE-2023-44487. Use HTTP/2 end to end where possible and turn off HTTP downgrading. Reject requests with both Content-Length and Transfer-Encoding. Ask before upgrading anything in production.

---

## Sources
- Google Cloud: largest DDoS attack, 398 million rps (Rapid Reset)
- Okta security advisory, Nov 2024 (bcrypt 52-character username); OWASP Password Storage Cheat Sheet
- GitHub Advisory GHSA-jw9c-mfg7-9rx2 (CVE-2024-45409); GitLab patch release 17.3.3
- Descope: nOAuth; Microsoft Learn: validating claims (use oid + tid)
- PortSwigger Web Security Academy: GraphQL, JWT algorithm confusion, request smuggling, web cache poisoning, prototype pollution, SSTI, XXE, WebSockets
- OWASP: GraphQL Cheat Sheet, ReDoS, WSTG padding oracle, Cryptographic Storage Cheat Sheet
- IETF RFC 6238 section 5.2; MDN Math.random(); Node crypto.timingSafeEqual
- Supabase: Row Level Security (views and security_invoker); Express: behind proxies (trust proxy)
- Spotify Engineering, 2013: creative usernames and account hijacking
