#!/usr/bin/env python3
"""Pattern scanner for the 16 common app attacks. No dependencies.

Usage:
  python3 scan.py <project-root> [--url https://live.site] [--out report.json]

It finds leads, not verdicts. Every finding needs a human (or Claude) to open
the file and decide. Secrets are redacted in all output.
"""
import argparse
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

CHECKS = {
    1: "Script in the username box (XSS)",
    2: "/admin and private routes",
    3: "API key in the browser",
    4: "Change the number in the URL (IDOR)",
    5: "Edit the price to a penny",
    6: "Login brute force (no rate limit)",
    7: "/.env exposed",
    8: "role=admin at signup (mass assignment)",
    9: "Row level security off",
    10: "Coupon race condition",
    11: "Prompt injection",
    12: "Malicious uploads",
    13: "SSRF",
    14: "Unsigned / unverified JWT",
    15: "Lookalike usernames",
    16: "Timing leaks",
    0: "Extra",
    # Advanced tier: only matters when the app has the feature. Shown as A1..A13.
    101: "A1 bcrypt 72-byte cutoff",
    102: "A2 Predictable random tokens",
    103: "A3 Authenticator code replay",
    104: "A4 Regex that freezes the server (ReDoS)",
    105: "A5 Microsoft login by email (nOAuth)",
    106: "A6 GraphQL alias brute force",
    107: "A7 SAML signature bypass",
    108: "A8 Homemade CBC encryption (padding oracle)",
    109: "A9 Server-side template injection",
    110: "A10 XML external entities (XXE)",
    111: "A11 Cross-site WebSocket hijacking",
    112: "A12 Web cache poisoning",
    113: "A13 Own HTTP/2 server or proxy (Rapid Reset, smuggling)",
    # Baseline: always run. Shown as B1..B12.
    201: "B1 SQL injection",
    202: "B2 Password storage",
    203: "B3 Server-side input validation",
    204: "B4 HTTPS everywhere",
    205: "B5 Session cookie flags",
    206: "B6 CSRF",
    207: "B7 CORS",
    208: "B8 Security headers",
    209: "B9 Debug mode and error pages",
    210: "B10 Dependencies",
    211: "B11 Secrets in git history",
    212: "B12 Logging and alerts",
}

SKIP_DIRS = {
    "node_modules", ".git", ".venv", "venv", "env", "__pycache__", ".next/cache",
    ".turbo", ".cache", "coverage", ".pytest_cache", ".mypy_cache", "vendor",
    ".svelte-kit/output/server", "Pods", ".gradle", ".idea", ".claude",
}
CODE_EXT = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro",
    ".html", ".htm", ".py", ".rb", ".php", ".go", ".java", ".kt", ".cs", ".rs",
    ".sql", ".json", ".yml", ".yaml", ".toml", ".env", ".rules", ".dart", ".swift",
}
CLIENT_HINTS = ("public/", "static/", "dist/", "build/", "out/", ".next/static/",
                "www/", "assets/", "client/", "frontend/", "web/", "app/src/")
MAX_BYTES = 3_000_000

# ---------- secret patterns (check 3) ----------
SECRETS = [
    ("Stripe live secret key", r"\bsk_live_[0-9a-zA-Z]{16,}", "high"),
    ("Stripe restricted key", r"\brk_live_[0-9a-zA-Z]{16,}", "high"),
    ("Stripe test secret key", r"\bsk_test_[0-9a-zA-Z]{16,}", "medium"),
    ("Anthropic API key", r"\bsk-ant-[0-9a-zA-Z_\-]{20,}", "high"),
    ("OpenAI API key", r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}", "high"),
    ("Supabase secret key", r"\bsb_secret_[0-9a-zA-Z_\-]{10,}", "high"),
    ("AWS access key ID", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b", "high"),
    ("GitHub token", r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[0-9A-Za-z_]{20,}", "high"),
    ("Slack token", r"\bxox[baprs]-[0-9A-Za-z\-]{10,}", "high"),
    ("Private key block", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY", "high"),
    ("SendGrid key", r"\bSG\.[0-9A-Za-z_\-]{20,}\.[0-9A-Za-z_\-]{20,}", "high"),
    ("Twilio key", r"\bSK[0-9a-fA-F]{32}\b", "medium"),
    ("Resend key", r"\bre_[0-9A-Za-z]{8,}_[0-9A-Za-z]{16,}", "high"),
    ("Google API key (often public, check restrictions)", r"\bAIza[0-9A-Za-z_\-]{35}\b", "low"),
]
JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.(eyJ[A-Za-z0-9_\-]{10,})\.[A-Za-z0-9_\-]{10,}")
PUBLIC_ENV_SECRET = re.compile(
    r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|EXPO_PUBLIC|PUBLIC|NUXT_PUBLIC|GATSBY)_[A-Z0-9_]*"
    r"(?:SECRET|SERVICE_ROLE|PRIVATE|PASSWORD|STRIPE_SK|OPENAI|ANTHROPIC)[A-Z0-9_]*")

# ---------- code patterns: (check, title, regex, severity, note) ----------
P = [
    (1, "Raw HTML sink", r"\.(?:innerHTML|outerHTML)\s*[+]?=(?!=)|insertAdjacentHTML\s*\(|document\.write\s*\(", "medium",
     "If any user data reaches this, it's XSS. Use textContent or sanitize with DOMPurify."),
    (1, "React raw HTML", r"dangerouslySetInnerHTML", "medium", "Make sure the HTML is sanitized (DOMPurify) or trusted."),
    (1, "Template raw HTML", r"v-html\s*=|\{@html\s|\|\s*safe\b|\{\{\{[^}]+\}\}\}|\bmark_safe\s*\(|html_safe\b|<%-", "medium",
     "Raw HTML output. Confirm the value can't come from a user."),
    (1, "Markdown rendered with raw HTML", r"rehype-raw|markdown-?it\([^)]*html\s*:\s*true|\bhtml\s*:\s*true\b|marked(?:\.parse)?\s*\(", "medium",
     "Markdown can carry HTML. Sanitize the output with DOMPurify."),
    (1, "User value in href/src", r"(?:href|src)\s*=\s*\{[^}]*\b(?:user|profile|author|website|link|url)\w*", "low",
     "Only allow http(s) URLs here, or javascript: links can run code."),
    (1, "eval / new Function", r"(?<![\w.])eval\s*\(|new\s+Function\s*\(", "medium", "Avoid eval on anything user-controlled."),
    (5, "Price/amount read from request", r"(?:req\.body|request\.json\(\)|body|params|searchParams|formData|request\.(?:form|data|json))[\w.\[\]'\"]*\b(?:price|amount|total|unit_amount|discount|cost)\b", "high",
     "Server must look up the price itself. Never trust a price from the client."),
    (5, "Stripe amount from variable", r"unit_amount\s*:\s*(?!\d)[\w.]+", "medium", "Confirm unit_amount comes from your DB/Stripe Price, not the client. Prefer price IDs."),
    (8, "Whole request body saved", r"(?:create|update|insert|upsert|save|findOneAndUpdate|updateOne)\s*\(\s*\{?\s*(?:data\s*:\s*)?(?:req\.body|body|await\s+req\.json\(\)|request\.json|input|payload)\s*[,)}]", "high",
     "Mass assignment. Whitelist fields with a schema; drop role/plan/credits."),
    (8, "Request body spread into record", r"\.\.\.\s*(?:req\.body|body|data|input|payload|values)\b", "medium", "Check this isn't spreading user input into a DB write."),
    (8, "Object.assign from request", r"Object\.assign\s*\([^,]+,\s*(?:req\.body|body)\b", "high", "Mass assignment."),
    (8, "Role taken from request", r"\b(?:role|isAdmin|is_admin|plan|credits)\s*[:=]\s*(?:req\.body|body|data|input|params|formData)\b", "high",
     "Role/plan/credits must never come from the client."),
    (8, "user_metadata used for roles", r"user_metadata[\w.?\[\]'\"]*\b(?:role|admin|plan)\b", "high",
     "Users can edit their own user_metadata. Use app_metadata or a roles table."),
    (9, "Firebase rules open to all", r"allow\s+(?:read|write|read,\s*write)\s*:\s*if\s+true", "high", "Anyone can read/write. Scope rules to request.auth.uid."),
    (9, "Policy that allows everything", r"(?:using|with\s+check)\s*\(\s*true\s*\)", "medium", "A true policy lets everyone through. Fine for public reads only."),
    (11, "LLM call", r"\b(?:anthropic|openai|messages\.create|chat\.completions|generateText|streamText|generateObject|ChatOpenAI|ChatAnthropic|GoogleGenerativeAI|ollama)\b", "info",
     "Check what untrusted content reaches the prompt and what tools the model can call."),
    (12, "Upload handler", r"\b(?:multer|formidable|busboy|UploadFile|upload\.single|upload\.array|\.storage\s*\.from\([^)]*\)\s*\.upload|putObject|PutObjectCommand|uploadBytes|request\.files)\b", "info",
     "Check type (magic bytes), size limit, random filename, and where files are served from."),
    (13, "Fetch of a user-supplied URL", r"(?:fetch|axios(?:\.get|\.post)?|got|request|requests\.(?:get|post)|httpx\.(?:get|post)|urlopen)\s*\(\s*(?:req\.(?:body|query|params)|body|params|searchParams|request\.(?:args|json|form|GET|POST)|targetUrl|imageUrl|userUrl|inputUrl)", "high",
     "Possible SSRF. Allow-list hosts and block private/metadata IPs."),
    (14, "JWT decoded without verifying", r"\bjwt\.decode\s*\(|\bjwtDecode\s*\(|\bdecodeJwt\s*\(|jwt_decode\s*\(", "high",
     "Decoding doesn't check the signature. Use verify with explicit algorithms for any auth decision."),
    (14, "JWT 'none' algorithm or verification off", r"algorithms?['\"]?\s*[:=]\s*\[?[^\]\n]{0,40}['\"]none['\"]|['\"]alg['\"]\s*:\s*['\"]none['\"]|verify_signature['\"]?\s*:\s*False|jwt\.decode\([^)]*verify\s*=\s*False|ignoreExpiration\s*:\s*true", "high",
     "Signature or expiry checking is disabled."),
    (14, "jwt.verify without pinned algorithms", r"jwt\.verify\s*\((?![^\n]*algorithms)", "medium",
     "Pass { algorithms: ['HS256'] } (or RS256) so 'none' and algorithm swaps are rejected. Check options on the next lines too."),
    (14, "Weak hardcoded JWT secret", r"(?:jwt\.sign|jwt\.verify|JWT_SECRET\s*[:=])\s*\(?[^)\n]*['\"](?:secret|changeme|password|mysecret|your-secret|supersecret|test)['\"]", "high",
     "Use a long random secret from env."),
    (14, "Supabase getSession on server", r"auth\.getSession\s*\(", "low",
     "getSession data isn't verified. On the server use auth.getUser() for auth decisions."),
    (16, "Plain compare on a secret", r"\b(?:token|secret|signature|apiKey|api_key|hash|otp|code|hmac|digest|password)\w*\s*(?:===|!==|==|!=)\s*\w+", "medium",
     "Use crypto.timingSafeEqual / hmac.compare_digest for secrets."),
    # ---- core additions
    (6, "trust proxy set to true", r"set\(\s*['\"]trust proxy['\"]\s*,\s*true|trustProxy\s*:\s*true", "high",
     "Anyone can fake their IP with X-Forwarded-For and dodge per-IP limits. Set it to the real number of proxies, and limit per account too."),
    (8, "Deep merge of request data (prototype pollution)", r"(?:\b_|lodash|\bdeepmerge|\bmerge|\bdefaultsDeep|\bsetWith|\bset)\s*(?:\.\s*(?:merge|defaultsDeep|set|setWith|mergeWith))?\s*\([^)\n]*\b(?:req\.(?:body|query|params)|body|payload|input)\b", "high",
     "A __proto__ key can poison every object in the process. Validate with a schema, block __proto__/constructor/prototype, use Map for user-keyed data."),
    (14, "JWT algorithm taken from the token", r"algorithms?\s*:\s*\[?\s*(?:\w+\.)*(?:header|decoded|token|jwt)\w*\.alg\b", "high",
     "Algorithm confusion. Pin the algorithm in code, never read it from the token."),
    # ---- advanced tier (A1..A13)
    (101, "bcrypt fed more than the password", r"(?:bcrypt|bcryptjs|hashpw|generate_password_hash)\w*(?:\.\w+)?\s*\([^)\n]*(?:\+|\$\{|\bf['\"]|\.format\(|concat|join\()", "high",
     "bcrypt ignores everything past 72 bytes. Hash only the password and cap it at 72 bytes (or use Argon2id)."),
    (102, "Math.random for a token/code/ID", r"Math\.random\(\)(?=[^\n]*\b(?:token|code|secret|invite|reset|session|otp|key|nonce|salt|password|pin|uuid|slug)\w*)|\b(?:token|code|secret|invite|reset|session|otp|key|nonce|salt|password|pin)\w*\s*[:=][^\n]*Math\.random\(\)", "high",
     "Math.random is predictable. Use crypto.getRandomValues / crypto.randomUUID / crypto.randomBytes."),
    (102, "Non-crypto random for a token (Python)", r"\b(?:token|code|secret|invite|reset|otp|key|nonce|salt|password|pin)\w*\s*=\s*[^\n]*\brandom\.(?:random|randint|choice|choices|getrandbits)\(", "high",
     "Use the secrets module (secrets.token_urlsafe)."),
    (103, "Authenticator (TOTP) code check", r"\b(?:otplib|speakeasy|pyotp|totp\.verify|authenticator\.(?:verify|check)|verifyTotp|verify_totp|TOTP\()", "info",
     "If you verify codes yourself, store the last accepted time step per user and refuse reuse (RFC 6238 5.2)."),
    (104, "Regex with nested repetition", r"(?:/|RegExp\(|re\.(?:compile|match|search|fullmatch|sub)\(\s*r?['\"])[^\n]*\((?:[^()\n]|\\.)*[+*](?:[^()\n])*\)\s*[+*{]", "medium",
     "Patterns like (a+)+ can hang on crafted input. Cap input length first and rewrite the regex or use string functions."),
    (105, "Microsoft / Azure AD login", r"AzureAD|azure-ad|AzureADProvider|MicrosoftEntraID|login\.microsoftonline\.com|provider\s*:\s*['\"](?:azure|microsoft)|signInWithOAuth\(\s*\{[^}]*azure", "info",
     "Match users on oid+tid (or sub), never the email claim. Never merge accounts on an unverified email."),
    (106, "GraphQL API", r"(?<![\w-])(?:apollo-server|@apollo/server|graphql-yoga|mercurius|express-graphql|graphql-http|strawberry|graphene|type-graphql|@nestjs/graphql|pothos)\b|\bbuildSchema\(|\bgql`", "info",
     "One request can carry hundreds of aliased login/2FA/coupon checks. Count attempts per account in code and cap aliases."),
    (107, "SAML sign-in", r"\b(?:ruby-saml|omniauth-saml|passport-saml|@node-saml|node-saml|samlify|python3-saml|onelogin\.saml|pysaml2|saml2-js)\b", "info",
     "Keep the SAML library on its latest release (ruby-saml >= 1.17.0, omniauth-saml >= 2.2.1)."),
    (108, "CBC-mode encryption", r"aes-\d+-cbc|AES\.MODE_CBC|modes\.CBC\(|/CBC/|CipherMode\.CBC", "medium",
     "Use AES-GCM or the framework's encrypted sessions, and one generic error for any decryption failure."),
    (109, "Template built from user input", r"render_template_string\s*\(|(?:Handlebars|handlebars)\.compile\s*\(\s*(?:req|body|user|input|params|template)|(?:ejs|pug|nunjucks|swig|dot|eta)\.(?:render|renderString|compile)\s*\(\s*(?:req|body|user|input|params)|Environment\([^)]*\)\.from_string\(|\bTemplate\(\s*(?:request|req|body|user|input)|_\.template\s*\(\s*(?:req|body|user|input)", "high",
     "User input must be a variable passed to a template, never part of the template text."),
    (110, "XML parser with entities on", r"noent\s*:\s*true|resolve_entities\s*=\s*True|processEntities\s*:\s*true|XMLParser\([^)]*load_dtd\s*=\s*True|DocumentBuilderFactory\.newInstance\(", "high",
     "Turn off external entities, DTDs and XInclude in the parser."),
    (110, "XML parsing", r"\b(?:libxmljs2?|xml2js|fast-xml-parser|xmldom|@xmldom/xmldom|sax|lxml|xml\.etree|minidom|xml\.sax|defusedxml)\b", "info",
     "If users supply the XML (SVG, office files, RSS, SAML), confirm entities/DTDs are off. In Python, use defusedxml."),
    (111, "WebSocket server", r"new\s+WebSocketServer|WebSocket\.Server\(|require\(['\"]ws['\"]\)|from\s+['\"]ws['\"]|socket\.io|@fastify/websocket|express-ws|websockets\.serve|channels\.generic\.websocket|@nestjs/websockets", "info",
     "If the socket uses cookie sessions, check the Origin header on the handshake and require a per-session token."),
    (112, "Response built from X-Forwarded-Host", r"x-forwarded-host|X_FORWARDED_HOST|forwardedHost", "medium",
     "If a CDN caches this, one bad header poisons everyone's copy. Don't build URLs from request headers; use a configured base URL."),
    (113, "Own HTTP/2 server", r"http2\.createSecureServer|http2\.createServer|\bhttp2\s+on\b|listen\s+\d+[^;\n]*\bhttp2\b", "info",
     "Make sure the server/proxy is patched for CVE-2023-44487 (Rapid Reset)."),
    # ---- baseline (B1..B12)
    (201, "SQL built from strings", r"(?:\.query|\.execute|\.raw|sequelize\.query|knex\.raw|db\.(?:run|all|get|exec)|cursor\.execute|\.prepare)\s*\(\s*(?:`[^`]*\$\{|['\"][^'\"]*['\"]\s*\+|f['\"]|['\"][^'\"]*['\"]\s*%\s*[\w(]|['\"][^'\"]*\{\}[^'\"]*['\"]\s*\.format)", "high",
     "SQL injection risk. Use parameters ($1, ?, %s with a params tuple) or the ORM."),
    (201, "Prisma unsafe raw query", r"\$(?:queryRawUnsafe|executeRawUnsafe)\s*\(", "medium",
     "Never pass user input to the Unsafe versions. Use the tagged $queryRaw`...` form."),
    (201, "Dynamic SQL in a database function", r"\bexecute\s+(?:format\s*\(\s*)?'[^'\n]*'\s*\|\|", "medium",
     "String-built SQL inside a Postgres function. Use format() with %I/%L or EXECUTE ... USING."),
    (202, "Fast hash used for passwords", r"(?:createHash\(\s*['\"](?:md5|sha1|sha256)['\"]\)|hashlib\.(?:md5|sha1|sha256)|\bmd5\(|\bsha1\()[^\n]*pass(?:word|wd)|pass(?:word|wd)[^\n]*(?:createHash\(\s*['\"](?:md5|sha1|sha256)|hashlib\.(?:md5|sha1|sha256)|\bmd5\(|\bsha1\()", "high",
     "MD5/SHA are too fast for passwords. Use bcrypt (cost 12+) or Argon2id."),
    (202, "Password possibly saved as sent", r"\bpassword\s*:\s*(?:req\.body|body|input|data|values|formData|args|params)\.password\b", "medium",
     "Looks like the raw password goes into the record. Hash it first (unless an auth provider receives it)."),
    (204, "Hardcoded http:// URL", r"(?:fetch\(\s*|axios\.\w+\(\s*|src\s*=\s*)['\"`]http://(?!localhost|127\.0\.0\.1|0\.0\.0\.0|www\.w3\.org)", "low",
     "Plain HTTP request or asset (mixed content). Use https://."),
    (207, "CORS wide open", r"Access-Control-Allow-Origin['\"]?\s*[:,]\s*['\"]\*|origin\s*:\s*['\"]\*['\"]|cors\(\s*\)", "low",
     "Fine for a public API. Not with cookies or auth headers: allow-list your domains."),
    (207, "CORS reflects any origin", r"origin\s*:\s*true\b|callback\(\s*null\s*,\s*true\s*\)|cb\(\s*null\s*,\s*true\s*\)", "medium",
     "Echoing any Origin with credentials lets any site read users' data. Allow-list your domains."),
    (209, "Debug mode on", r"\bDEBUG\s*=\s*True\b|app\.run\([^)]*debug\s*=\s*True", "medium", "Turn off debug in production."),
    (209, "Error details sent to the user", r"(?:res\.(?:send|json)|\.status\(\d+\)\.(?:send|json)|Response\.json|NextResponse\.json|jsonify)\s*\([^)\n]*\b(?:err|error|e|ex|exc)\.(?:stack|message)\b|traceback\.format_exc\(\)", "medium",
     "Send a generic message with a reference ID; keep details in server logs."),
    (212, "Secret written to logs", r"console\.(?:log|info|debug|warn)\([^)\n]*\b(?:password|passwd|secret|apiKey|api_key|accessToken|refreshToken|authorization|cardNumber)\w*|logger?\.\w+\([^)\n]*\b(?:password|secret|api_key|apiKey)\w*", "medium",
     "Never log passwords, tokens or keys."),
]
P = [(c, t, re.compile(r, re.I if c not in (3,) else 0), s, n) for c, t, r, s, n in P]

# Repo-level "is this feature present / is a guard present" markers.
HAS = {
    "auth_route": re.compile(r"(?:login|signin|sign-in|sign_in|authenticate|password|otp|verify-email|reset)", re.I),
    "rate_limit": re.compile(r"rate.?limit|ratelimit|express-rate-limit|rate-limiter-flexible|@upstash/ratelimit|slowapi|django_ratelimit|throttle|Throttler|limiter", re.I),
    "hosted_auth": re.compile(r"supabase\.auth\.|@clerk/|next-auth|@auth/|firebase/auth|auth0|@kinde|lucia|better-auth|stack-auth", re.I),
    "username": re.compile(r"\b(?:username|user_name|handle|display_?name|slug)\b", re.I),
    "normalize": re.compile(r"normalize\(\s*['\"]NFKC|NFKC|unicodedata\.normalize|confusable|homoglyph|\[a-z0-9_\]", re.I),
    "coupon": re.compile(r"\b(?:coupon|promo|redeem|voucher|gift.?card|credits?|balance|withdraw|referral)\b", re.I),
    "atomic": re.compile(r"\btransaction\b|\$transaction|for\s+update|\bunique\b|on\s+conflict|\.rpc\(|atomic|increment|decrement|idempotency", re.I),
    "upload_validate": re.compile(r"mimetype|fileFilter|file-type|magic|limits\s*:\s*\{|fileSize|maxFileSize|content_type|allowedTypes|accept=", re.I),
    "llm_untrusted": re.compile(r"pdf-parse|pdfjs|pdf\.js|PyPDF|pypdf|pdfplumber|unstructured|mammoth|cheerio|readability|scrape|firecrawl|puppeteer|playwright|gmail|imap", re.I),
    "origin_check": re.compile(r"origin", re.I),
    "validation": re.compile(r"\b(?:zod|valibot|yup|joi|pydantic|class-validator|express-validator|superstruct|ajv|typebox|arktype|marshmallow|cerberus|wtforms|FormRequest)\b|validates?\(", re.I),
    "cookie_session": re.compile(r"express-session|cookie-session|iron-session|req\.session\b|request\.session\b|SESSION_COOKIE|res\.cookie\(|cookies\(\)\.set\(|set_cookie\(|setCookie\(", re.I),
    "csrf": re.compile(r"csrf|xsrf|sameSite\s*[:=]\s*['\"]?strict|use server", re.I),
    "headers_set": re.compile(r"Content-Security-Policy|helmet|securityHeaders|frame-ancestors|X-Frame-Options", re.I),
    "logger": re.compile(r"\b(?:pino|winston|bunyan|@sentry|sentry_sdk|logtail|datadog|logging\.getLogger|structlog|loguru|axiom|logger\.)", re.I),
    "admin": re.compile(r"/admin\b|\badmin(?:Route|Page|Panel|Dashboard)\b|app/admin|pages/admin|routes/admin", re.I),
    "user_lookup_early_return": re.compile(r"(?:user not found|no user|User does not exist|email not found|invalid email)", re.I),
}

CLIENT_ENV_SECRET = re.compile(r"(?:process\.env|import\.meta\.env)\.(?!(?:NEXT_PUBLIC|VITE|PUBLIC)_SUPABASE_(?:ANON|PUBLISHABLE))\w*(?:SECRET|SERVICE_ROLE|PRIVATE)\w*")
SQL_VIEW = re.compile(r"create\s+(?:or\s+replace\s+)?(?:materialized\s+)?view\s+(?:if\s+not\s+exists\s+)?(?:\"?public\"?\.)?\"?(\w+)\"?", re.I)
SQL_VIEW_FIX = re.compile(r"alter\s+view\s+(?:\"?public\"?\.)?\"?(\w+)\"?\s+set\s*\(\s*security_invoker", re.I)
COOKIE_SET = re.compile(r"res\.cookie\(|cookies\(\)\.set\(|\.cookies\.set\(|setCookie\(|set_cookie\(|serialize\(\s*['\"]\w*(?:session|token|auth)", re.I)
SERVER_FILE = re.compile(r"(?:^|/)(?:api|server|routes|controllers|actions|functions|handlers|views|backend|lib/server|app/api|pages/api|supabase/functions)(?:/|\.)|\.server\.|route\.(?:ts|js)$|server\.(?:ts|js|py)$|app\.py$|main\.py$|manage\.py$", re.I)
SQL_CREATE = re.compile(r"create\s+table\s+(?:if\s+not\s+exists\s+)?(?:\"?public\"?\.)?\"?(\w+)\"?", re.I)
SQL_RLS = re.compile(r"alter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?(?:\"?public\"?\.)?\"?(\w+)\"?\s+enable\s+row\s+level\s+security", re.I)


def redact(s):
    s = s.strip()
    return s[:6] + "****" if len(s) > 6 else "****"


def is_client_path(rel):
    r = rel.replace("\\", "/").lower()
    if r.endswith((".html", ".htm")):
        return True
    if any(h in "/" + r for h in ("/" + x for x in CLIENT_HINTS)):
        return not any(x in r for x in ("/api/", "server", "/functions/", "supabase/functions", ".server."))
    if r.startswith("src/") and not any(x in r for x in ("/api/", "server", "/lib/server", "actions")):
        return True  # SPA source usually ships to the browser
    return False


def git_tracked(root):
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, timeout=30)
        return set(out.stdout.splitlines()) if out.returncode == 0 else None
    except Exception:
        return None


def walk(root):
    for d, dirs, files in os.walk(root):
        rel_d = os.path.relpath(d, root).replace("\\", "/")
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and f"{rel_d}/{x}".lstrip("./") not in SKIP_DIRS]
        for f in files:
            yield os.path.join(d, f), os.path.relpath(os.path.join(d, f), root).replace("\\", "/")


class Scan:
    def __init__(self):
        self.findings = []
        self.seen = {}

    def add(self, check, title, severity, where, note, evidence="", kind="review"):
        key = (check, title, where.rsplit(":", 1)[0] if where[-1:].isdigit() else where)
        if key in self.seen:  # one finding per file per issue; count the rest
            self.seen[key]["also"] += 1
            return
        f = {"check": check, "check_name": CHECKS[check], "title": title, "severity": severity,
             "confidence": kind, "where": where, "evidence": evidence[:160], "note": note, "also": 0}
        self.seen[key] = f
        self.findings.append(f)


def scan_repo(root, s):
    tracked = git_tracked(root)
    flags = {k: [] for k in HAS}
    sql_created, sql_rls = {}, set()
    sql_views, sql_view_fixed = {}, set()
    server_files, manifests = [], []
    gitignore = ""
    gi = os.path.join(root, ".gitignore")
    if os.path.exists(gi):
        gitignore = open(gi, errors="ignore").read()

    for path, rel in walk(root):
        name = os.path.basename(rel)
        ext = os.path.splitext(name)[1].lower()
        is_env = name.startswith(".env")

        # ---- check 7: env / junk files
        if is_env and not name.endswith((".example", ".sample", ".template")):
            if tracked is not None and rel in tracked:
                s.add(7, ".env file committed to git", "high", rel,
                      "Remove with git rm --cached, add to .gitignore, rotate every key in it. History still has it.", kind="confirmed")
            if is_client_path(rel) or rel.count("/") == 0 and os.path.exists(os.path.join(root, "index.html")):
                s.add(7, ".env file inside a served folder", "high", rel,
                      "This folder is served to the web. Anyone can download the file.", kind="confirmed")
        if name in (".DS_Store",) or ext in (".bak", ".sql.gz", ".dump") or name.endswith("~"):
            if tracked is None or rel in tracked:
                s.add(0, "Junk/backup file in repo", "low", rel, "Delete it and add to .gitignore; it can leak file names or data.", kind="confirmed")

        if ext == ".map" and is_client_path(rel):
            s.add(7, "Source map in a served folder", "low", rel,
                  "Lets anyone read your original source. Turn off production source maps or don't deploy them.", kind="confirmed")
        if name in ("package.json", "requirements.txt", "pyproject.toml", "Gemfile", "composer.json", "go.mod", "Cargo.toml") and "node_modules" not in rel:
            manifests.append(rel)
        if name == "Gemfile.lock":
            try:
                lock = open(path, errors="ignore").read()
            except Exception:
                lock = ""
            for gem, minv in (("ruby-saml", (1, 17, 0)), ("omniauth-saml", (2, 2, 1))):
                m = re.search(r"^\s{4}" + re.escape(gem) + r" \((\d+)\.(\d+)\.?(\d*)", lock, re.M)
                if m and tuple(int(x or 0) for x in m.groups()) < minv:
                    s.add(107, f"{gem} below {'.'.join(map(str, minv))}", "critical", rel,
                          "CVE-2024-45409: attackers can forge SAML logins as any user. Update now.", m.group(0).strip(), "confirmed")
        if name in ("nginx.conf", "Caddyfile", "haproxy.cfg", "traefik.yml", "traefik.toml", "envoy.yaml") or rel.endswith((".nginx", "/nginx/default.conf")):
            s.add(113, "Own reverse proxy config", "info", rel,
                  "You run your own proxy: keep it patched (CVE-2023-44487), prefer HTTP/2 end to end, reject requests with both Content-Length and Transfer-Encoding.",
                  kind="confirmed")
        if ext not in CODE_EXT and not is_env:
            continue
        try:
            if os.path.getsize(path) > MAX_BYTES:
                continue
            text = open(path, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        lines = text.splitlines()
        minified = any(len(l) > 1500 for l in lines[:50])
        client = is_client_path(rel)

        # ---- check 3: secrets (also in minified bundles)
        for i, line in enumerate(lines, 1):
            if len(line) > 20000:
                chunks = [line[j:j + 20000] for j in range(0, len(line), 19900)]
            else:
                chunks = [line]
            for chunk in chunks:
                for title, rx, sev in SECRETS:
                    for m in re.finditer(rx, chunk):
                        where = f"{rel}:{i}"
                        if is_env:
                            ttl, sv, note = f"{title} in env file", "info", "Fine if the env file is not committed or served (see check 7)."
                            if tracked is not None and rel in tracked:
                                sv, note = "high", "This env file is committed. Treat the key as leaked and rotate it."
                            s.add(3, ttl, sv, where, note, redact(m.group(0)), "confirmed")
                        else:
                            sv = sev if client else ("high" if sev == "high" else sev)
                            note = ("Shipped to the browser. Move the call server-side and ROTATE the key." if client
                                    else "Hardcoded secret in source. Move to a server-only env var and rotate it.")
                            s.add(3, title + (" in client code" if client else " hardcoded"), sv, where, note, redact(m.group(0)), "confirmed")
                for m in JWT_RE.finditer(chunk):
                    try:
                        import base64
                        pl = m.group(1) + "=" * (-len(m.group(1)) % 4)
                        payload = json.loads(base64.urlsafe_b64decode(pl))
                    except Exception:
                        continue
                    if payload.get("role") == "service_role":
                        s.add(3, "Supabase service_role key" + (" in client code" if client else ""), "high", f"{rel}:{i}",
                              "service_role bypasses all RLS. Never ship it. Rotate it (Settings > API).", redact(m.group(0)), "confirmed")
                if client and not is_env:
                    for m in CLIENT_ENV_SECRET.finditer(chunk):
                        s.add(3, "Secret env var read in browser code", "high", f"{rel}:{i}",
                              "Client code shouldn't touch this. Move the call server-side.", m.group(0), "confirmed")
                for m in PUBLIC_ENV_SECRET.finditer(chunk):
                    s.add(3, "Secret-looking env var with a public prefix", "high", f"{rel}:{i}",
                          "Public-prefixed env vars are bundled into the browser.", m.group(0), "confirmed")

        if minified:
            continue

        # ---- code patterns
        for i, line in enumerate(lines, 1):
            if len(line) > 600:
                continue
            for check, title, rx, sev, note in P:
                if check in PRESENCE:
                    continue  # handled as presence below
                if client and check in SERVER_ONLY:
                    continue  # these attacks only matter in server code
                if rx.search(line):
                    s.add(check, title, sev, f"{rel}:{i}", note, line.strip())

        # ---- presence markers
        lower_rel = rel.lower()
        for k, rx in HAS.items():
            if rx.search(text) or (k in ("auth_route", "admin") and rx.search(lower_rel)):
                flags[k].append(rel)
        for check, title, rx, sev, note in P:
            if check in PRESENCE and not (client and check in SERVER_ONLY):
                m = rx.search(text)
                if m:
                    ln = text[:m.start()].count("\n") + 1
                    s.add(check, title, sev, f"{rel}:{ln}", note, lines[ln - 1].strip() if ln <= len(lines) else "")

        # ---- B5: cookies set without HttpOnly/Secure/SameSite
        if not client:
            for m in COOKIE_SET.finditer(text):
                window = text[m.start():m.start() + 400].lower()
                miss = [f for f in ("httponly", "secure", "samesite") if f not in window]
                if miss:
                    ln = text[:m.start()].count("\n") + 1
                    s.add(205, "Cookie set without " + "/".join(miss), "medium", f"{rel}:{ln}",
                          "Session cookies need HttpOnly, Secure and SameSite=Lax (or Strict).", lines[ln - 1].strip() if ln <= len(lines) else "")
        if not client and SERVER_FILE.search(rel) and re.search(r"\.(js|ts|mjs|cjs|py|rb|php|go)$", rel):
            server_files.append(rel)

        # ---- check 9: SQL tables without RLS
        if ext == ".sql":
            for m in SQL_VIEW.finditer(text):
                stmt = text[m.start():m.start() + 400].split(";")[0]
                if "security_invoker" not in stmt.lower():
                    sql_views.setdefault(m.group(1).lower(), f"{rel}:{text[:m.start()].count(chr(10)) + 1}")
            for m in SQL_VIEW_FIX.finditer(text):
                sql_view_fixed.add(m.group(1).lower())
            for m in SQL_CREATE.finditer(text):
                sql_created.setdefault(m.group(1).lower(), f"{rel}:{text[:m.start()].count(chr(10)) + 1}")
            for m in SQL_RLS.finditer(text):
                sql_rls.add(m.group(1).lower())

    # ---- repo-level conclusions
    for t, where in sql_created.items():
        if t not in sql_rls:
            s.add(9, f"Table '{t}' created without enabling RLS", "high", where,
                  "If this is Supabase/Postgres exposed via an API, anyone can read/write it. Add: alter table ... enable row level security; plus policies.",
                  kind="confirmed")

    for v, where in sql_views.items():
        if v not in sql_view_fixed:
            s.add(9, f"View '{v}' skips RLS", "high", where,
                  "Views run with their creator's rights and bypass RLS. Add with (security_invoker = true) (Postgres 15+) or move it out of the exposed schema.",
                  kind="confirmed")

    if server_files:
        if not flags["validation"]:
            s.add(203, "No server-side validation library found", "medium", server_files[0],
                  "Validate every API input with a schema (zod, pydantic, etc.): type, length, range, required fields.")
        sess = [f for f in flags["cookie_session"] if f in server_files or SERVER_FILE.search(f)]
        if sess and not flags["csrf"]:
            s.add(206, "Cookie sessions with no visible CSRF protection", "medium", sess[0],
                  "Add the framework's CSRF protection or an Origin check on state-changing routes, plus SameSite cookies.")
        if not flags["headers_set"]:
            s.add(208, "No security headers configured in code", "low", server_files[0],
                  "Set CSP, HSTS, X-Content-Type-Options, frame-ancestors and Referrer-Policy where the stack sets headers (or confirm the host does).")
    if manifests:
        s.add(210, "Run the dependency audit", "info", manifests[0],
              "npm audit --omit=dev / pnpm audit --prod / pip-audit / bundle audit. The scanner can't check versions against advisories.")
    auth_files = [f for f in flags["auth_route"] if f in server_files]
    if auth_files and not flags["logger"]:
        s.add(212, "Auth code with no logger or error tracker", "low", auth_files[0],
              "Log failed logins, resets, admin actions and 403s (never secrets), and alert on spikes.")

    for f in [x["where"].split(":")[0] for x in s.findings if x["check"] == 111]:
        if f not in flags["origin_check"]:
            s.add(111, "WebSocket handshake with no Origin check", "medium", f,
                  "Check the Origin header and require a per-session token on the handshake.")

    code_auth = [f for f in flags["auth_route"] if re.search(r"\.(js|ts|tsx|jsx|py|rb|php|go|mjs)$", f) and re.search(r"api|server|route|auth|login|views|controllers", f, re.I)]
    if code_auth and not flags["rate_limit"]:
        hosted = bool(flags["hosted_auth"])
        s.add(6, "Auth code found but no rate limiting", "low" if hosted else "high", code_auth[0],
              "Hosted auth has built-in limits (confirm they're on); custom login/reset/OTP routes need a rate limiter." if hosted
              else "Add a rate limiter to login, signup, reset and OTP routes.")

    if flags["username"] and code_auth and not flags["normalize"]:
        s.add(15, "Usernames/handles without Unicode normalization", "medium", flags["username"][0],
              "Normalize (NFKC + lowercase) and enforce uniqueness on the normalized value.")

    no_atomic = [f for f in flags["coupon"] if f not in flags["atomic"] and re.search(r"api|server|functions|routes|controllers|actions|views|models|services|lib/db|supabase|prisma|\.sql$|\.py$|\.rb$|\.php$|\.go$", f, re.I) and re.search(r"\.(js|ts|py|rb|php|go|sql|mjs)$", f)]
    if no_atomic:
        s.add(10, "Coupon/credit/balance logic without an obvious atomic guard", "medium", no_atomic[0],
              "Check for read-then-write. Use a unique constraint, conditional update, or transaction. Other files: "
              + ", ".join(no_atomic[1:5]))

    llm_files = [f["where"].split(":")[0] for f in s.findings if f["check"] == 11]
    if llm_files and flags["llm_untrusted"]:
        s.add(11, "LLM plus untrusted documents/web content", "medium", flags["llm_untrusted"][0],
              "Untrusted text reaches a model. Limit the model's tools/data and confirm side-effect actions.")

    up_files = [f["where"].split(":")[0] for f in s.findings if f["check"] == 12]
    for f in up_files:
        if f not in flags["upload_validate"]:
            s.add(12, "Upload without visible type/size validation", "high", f, "Add type allow-list (magic bytes), size cap, random names.")

    for f in flags["admin"][:5]:
        s.add(2, "Admin area found", "info", f, "Confirm every admin page AND its API routes check role on the server.")
    if flags["user_lookup_early_return"]:
        s.add(16, "Distinct 'user not found' message", "medium", flags["user_lookup_early_return"][0],
              "Use one generic error and a dummy hash compare so timing and text don't reveal which emails exist.")

    if tracked is not None and (tracked or os.path.isdir(os.path.join(root, ".git"))):
        if not re.search(r"^\s*\.env", gitignore, re.M):
            s.add(7, ".gitignore does not ignore .env files", "medium", ".gitignore",
                  "Add .env* (and !.env.example) to .gitignore before anyone creates one.", kind="confirmed")


# ---------- git history (B11) ----------
def scan_git_history(root, s, max_commits=3000, max_bytes=150_000_000):
    if not os.path.isdir(os.path.join(root, ".git")):
        return
    try:
        added = subprocess.run(["git", "-C", root, "log", "--all", "--diff-filter=A", "--name-only", "--pretty=format:%h"],
                               capture_output=True, text=True, timeout=120).stdout
    except Exception:
        added = ""
    commit = ""
    tracked = git_tracked(root) or set()
    for line in added.splitlines():
        if re.fullmatch(r"[0-9a-f]{7,12}", line):
            commit = line
            continue
        nm = os.path.basename(line)
        if nm.startswith(".env") and not nm.endswith((".example", ".sample", ".template")) and line not in tracked:
            s.add(211, ".env file in git history", "high", f"{line} (added in {commit})",
                  "Deleted now, but every key in it is still readable in history. Rotate them all (leaked-key plan).", kind="confirmed")
    try:
        proc = subprocess.Popen(["git", "-C", root, "log", "--all", "-p", "--no-color", "--unified=0", "-n", str(max_commits),
                                 "--pretty=format:@@COMMIT %h"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except Exception:
        return
    commit, path, read, seen = "", "", 0, set()
    # keys still in the current files are already reported by check 3
    current = {(f["evidence"], f["where"].rsplit(":", 1)[0]) for f in s.findings if f["check"] == 3}
    for raw in proc.stdout:
        read += len(raw)
        if read > max_bytes:
            s.add(211, "Git history scan stopped early", "info", root, "History is very large. Run gitleaks for a full scan.")
            break
        line = raw.decode("utf-8", "ignore")
        if line.startswith("@@COMMIT "):
            commit = line.split()[1]
            continue
        if line.startswith("+++ "):
            path = line[6:].strip() if line.startswith("+++ b/") else ""
            continue
        if not line.startswith("+") or not path or any(f"/{d}/" in f"/{path}" for d in ("node_modules", "vendor", ".venv")):
            continue
        if path.endswith((".example", ".sample", ".template")):
            continue
        for title, rx, sev in SECRETS:
            for m in re.finditer(rx, line):
                key = (m.group(0), path)
                if key in seen or (redact(m.group(0)), path) in current:
                    continue
                seen.add(key)
                s.add(211, title + " in git history", "high" if sev == "high" else sev, f"{path} (commit {commit})",
                      "Anyone with the repo can read old commits. Treat as leaked: follow the leaked-key plan, then consider gitleaks in CI.",
                      redact(m.group(0)), "confirmed")
    try:
        proc.kill()
    except Exception:
        pass


# ---------- live probe ----------
def _hdrs(h):
    if not h:
        return {}
    d = dict(h)
    try:
        cookies = h.get_all("Set-Cookie") or []
        if cookies:
            d["Set-Cookie"] = "\n".join(cookies)
    except Exception:
        pass
    return d


def http(url, ctx, method="GET", limit=400_000, headers=None):
    hd = {"User-Agent": "mitchell-strategies-app-security-audit/1.0"}
    hd.update(headers or {})
    req = urllib.request.Request(url, method=method, headers=hd)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=ctx))
    try:
        r = opener.open(req, timeout=15)
        return r.status, _hdrs(r.headers), r.read(limit).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        try:
            body = e.read(limit).decode("utf-8", "ignore")
        except Exception:
            body = ""
        return e.code, _hdrs(e.headers), body
    except Exception as e:
        return None, {}, str(e)


def probe(url, s):
    ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE") or None)
    base = url.rstrip("/")
    st, hdr, home = http(base + "/", ctx)
    if st is None:
        s.add(0, "Could not reach live URL", "info", base, home)
        return
    # catch-all detection: a random path that returns 200 means 200s mean nothing
    rst, _, rbody = http(base + "/zz-not-a-real-page-7731", ctx)
    spa = rst == 200

    for path in ["/.env", "/.env.local", "/.env.production", "/.env.development", "/.git/config", "/.git/HEAD",
                 "/.DS_Store", "/config.json", "/backup.zip", "/backup.sql", "/database.sql", "/.vscode/sftp.json"]:
        st2, _, body = http(base + path, ctx, limit=20000)
        if st2 != 200 or (spa and body[:200] == rbody[:200]):
            continue
        if path.startswith("/.env") and re.search(r"^[A-Z_][A-Z0-9_]*\s*=", body, re.M):
            s.add(7, f"{path} is publicly downloadable", "critical", base + path,
                  "Every key in this file is stolen. Rotate all of them today, then block the file.", kind="confirmed")
        elif path.startswith("/.git") and ("[core]" in body or body.startswith("ref:")):
            s.add(7, ".git folder is served", "critical", base + path,
                  "Your whole source history can be downloaded, including any old secrets.", kind="confirmed")
        elif path == "/.DS_Store" and body[:8].encode("latin-1", "ignore").find(b"Bud1") >= 0 or path == "/.DS_Store" and "Bud1" in body[:16]:
            s.add(0, ".DS_Store is served", "low", base + path, "Leaks file and folder names. Delete it and stop deploying it.", kind="confirmed")
        elif path not in ("/.DS_Store",):
            s.add(7, f"{path} returns 200", "medium", base + path, "Open it and check what it exposes.")

    for path in ["/admin", "/admin/", "/api/admin", "/dashboard", "/wp-admin"]:
        st2, h2, body = http(base + path, ctx, limit=50000)
        if st2 == 200 and not (spa and body[:200] == rbody[:200]):
            looks_login = re.search(r"type=['\"]?password|sign ?in|log ?in", body, re.I)
            s.add(2, f"{path} loads without a redirect", "low" if looks_login else "high", base + path,
                  "Shows a login form; confirm the API behind it checks role." if looks_login
                  else "Admin page loads for a stranger. Check it shows nothing and its API routes require an admin.")
        elif st2 == 200 and spa:
            s.add(2, f"{path} served by SPA catch-all", "info", base + path,
                  "Can't tell from outside. The page's data calls must require an admin on the server.")

    # security headers
    lh = {k.lower(): v for k, v in hdr.items()}
    if base.startswith("https://") and "strict-transport-security" not in lh:
        s.add(204, "No Strict-Transport-Security header", "low", base, "Add HSTS so browsers never fall back to plain HTTP.", kind="confirmed")
    if base.startswith("https://"):
        hst, hh, _ = http("http://" + base[len("https://"):] + "/", ctx, limit=2000)
        loc = {k.lower(): v for k, v in hh.items()}.get("location", "")
        if hst == 200:
            s.add(204, "HTTP is served without redirecting to HTTPS", "high", "http://" + base[8:],
                  "Redirect every http:// request to https://.", kind="confirmed")
        elif hst in (301, 302, 303, 307, 308) and not loc.startswith("https://"):
            s.add(204, "HTTP redirects somewhere other than HTTPS", "medium", "http://" + base[8:], "Location: " + loc[:100], kind="confirmed")
    for c in [x for x in lh.get("set-cookie", "").split("\n") if x.strip()]:
        lc = c.lower()
        miss = [f for f in ("httponly", "secure", "samesite") if f not in lc]
        if miss:
            s.add(205, "Live cookie without " + "/".join(miss), "medium", base, "Check whether this is a session cookie; if so, add the missing flags.",
                  c.split(";")[0].split("=")[0] + "=****", "confirmed")
    for path in ("/", "/api", "/api/health", "/api/user"):
        cst, ch, _ = http(base + path, ctx, limit=2000, headers={"Origin": "https://evil.example"})
        lch = {k.lower(): v for k, v in ch.items()}
        acao, acac = lch.get("access-control-allow-origin", ""), lch.get("access-control-allow-credentials", "").lower() == "true"
        if acao == "https://evil.example":
            s.add(207, "CORS reflects any origin" + (" with credentials" if acac else ""), "high" if acac else "medium", base + path,
                  "Allow-list your own domains only.", kind="confirmed")
            break
        elif acao == "*" and acac:
            s.add(207, "CORS * with credentials", "high", base + path, "Never combine a wildcard origin with credentials.", kind="confirmed")
            break
    if re.search(r"Traceback \(most recent call last\)|at Object\.<anonymous>|node_modules/|SQLSTATE|Exception in thread|Stack trace:", rbody or ""):
        s.add(209, "Stack trace shown on an error page", "medium", base + "/zz-not-a-real-page-7731",
              "Show a generic error page; keep details in logs.", kind="confirmed")
    missing = [h for h in ("content-security-policy", "x-content-type-options", "referrer-policy") if h not in lh]
    if "x-frame-options" not in lh and "frame-ancestors" not in lh.get("content-security-policy", ""):
        missing.append("x-frame-options / frame-ancestors")
    if missing:
        s.add(208, "Missing security headers", "low", base, "Missing: " + ", ".join(missing) + ". CSP is the main XSS backstop.", kind="confirmed")

    # scripts shipped to the browser: scan for secrets
    srcs = re.findall(r"<script[^>]+src=['\"]([^'\"]+)['\"]", home, re.I)
    srcs += re.findall(r"<link[^>]+href=['\"]([^'\"]+\.js)['\"]", home, re.I)
    host = urllib.parse.urlparse(base).netloc
    bodies = [(base + "/", home)]
    for src in srcs[:40]:
        u = urllib.parse.urljoin(base + "/", src)
        if urllib.parse.urlparse(u).netloc != host:
            continue
        st3, _, js = http(u, ctx, limit=MAX_BYTES)
        if st3 == 200:
            bodies.append((u, js))
    for u, body in bodies:
        for title, rx, sev in SECRETS:
            for m in re.finditer(rx, body):
                s.add(3, title + " served to browsers", "critical" if sev == "high" else sev, u,
                      "Live in your site's files. Rotate it now and move the call server-side.", redact(m.group(0)), "confirmed")
        for m in JWT_RE.finditer(body):
            try:
                import base64
                pl = m.group(1) + "=" * (-len(m.group(1)) % 4)
                if json.loads(base64.urlsafe_b64decode(pl)).get("role") == "service_role":
                    s.add(3, "Supabase service_role key served to browsers", "critical", u,
                          "Anyone can bypass RLS on your whole database. Rotate it now.", redact(m.group(0)), "confirmed")
            except Exception:
                pass
        if re.search(r"sourceMappingURL=", body) and u.endswith(".js"):
            s.add(0, "Source maps referenced in production", "info", u, "Your original source may be readable. Fine if no secrets are in it.")


SERVER_ONLY = {5, 8, 13, 16, 101, 104, 108, 109, 110, 112, 201, 202, 207, 209}
PRESENCE = {11, 12, 103, 105, 106, 107, 111, 113}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--url", help="live site to probe")
    ap.add_argument("--out", help="write JSON here")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    s = Scan()
    scan_repo(root, s)
    scan_git_history(root, s)
    if a.url:
        probe(a.url, s)
    s.findings.sort(key=lambda f: (SEV_ORDER[f["severity"]], f["check"] or 99, f["where"]))

    by_check = {c: [f for f in s.findings if f["check"] == c] for c in CHECKS}
    print(f"Scanned {root}" + (f" + {a.url}" if a.url else ""))
    print(f"{len(s.findings)} leads. Every one needs a human look.\n")
    for c in list(range(1, 17)) + [0]:
        fs = by_check[c]
        worst = fs[0]["severity"] if fs else "-"
        print(f"{c:>2}. {CHECKS[c]:<44} {len(fs):>3} leads  worst: {worst}")
    print("\nBaseline (always):")
    for c in range(201, 213):
        fs = by_check[c]
        worst = fs[0]["severity"] if fs else "-"
        print(f"    {CHECKS[c]:<56} {len(fs):>3} leads  worst: {worst}")
    print("\nAdvanced tier (only matters if the app has the feature):")
    for c in range(101, 114):
        fs = by_check[c]
        worst = fs[0]["severity"] if fs else "-"
        print(f"    {CHECKS[c]:<56} {len(fs):>3} leads  worst: {worst}")
    print()
    for f in s.findings:
        if f["severity"] in ("critical", "high"):
            lab = f"B{f['check'] - 200}" if f["check"] > 200 else (f"A{f['check'] - 100}" if f["check"] > 100 else f"#{f['check']}")
            print(f"[{f['severity'].upper()}] {lab} {f['title']} @ {f['where']}")
            if f["evidence"]:
                print(f"    {f['evidence']}")
    if a.out:
        with open(a.out, "w") as fh:
            json.dump({"root": root, "url": a.url, "checks": CHECKS, "findings": s.findings}, fh, indent=2)
        print(f"\nJSON: {a.out}")


if __name__ == "__main__":
    main()
