# Recommended Tools

Last reviewed: November 2026. Prices and features change. Check current terms before recommending one to a client.

Use this list two ways: recommend tools when code alone can't solve a problem, and set them up when the client approves. If a tool was already set up well on another Mitchell Strategies site, reuse that setup.

No tool makes a site compliant on its own. Automated accessibility testing catches roughly a third of issues. The rest needs a human check.

## Accessibility testing

| Tool | Cost | Use it for |
|---|---|---|
| WAVE (wave.webaim.org) | Free | Quick visual check of a page. Good for showing clients. |
| axe DevTools browser extension | Free tier | The most trusted automated rule engine. Run it on every page template. |
| Lighthouse (built into Chrome DevTools) | Free | Accessibility, performance, and best-practice scores in one run. |
| pa11y / pa11y-ci | Free, command line | Scan a whole site from a list of URLs. Good for re-checks. |
| Accessibility Insights (Microsoft) | Free | Guided manual tests, including keyboard and tab order. |
| WebAIM Contrast Checker | Free | Check any color pair. |
| VoiceOver (Mac/iOS) and NVDA (Windows) | Free | Real screen reader testing. Nothing replaces this. |
| Professional audit (Level Access, Deque, TPGi, or an independent CPACC/WAS-certified auditor) | Paid | For public schools, government, credit unions, health, and any client that's been sued before. |

### Avoid: accessibility overlays

Don't install accessiBe, UserWay, AudioEye's toolbar, EqualWeb, or similar "one line of code" widgets. They don't fix the underlying code. Sites using them keep getting sued. Many disabled users find them harmful. The FTC fined accessiBe $1M in 2025 for misleading claims about what it does. If a client already has one, recommend removing it and fixing the code.

## Image optimization and speed

| Tool | Cost | Use it for |
|---|---|---|
| `scripts/optimize_images.py` | Free | Converts to WebP, resizes, updates references. Built into this skill. |
| Squoosh (squoosh.app) | Free | Compare formats and quality by eye for one image. |
| PageSpeed Insights (pagespeed.web.dev) | Free | Real-world Core Web Vitals for a live URL. |
| Cloudinary, ImageKit, or the host's image CDN | Free tier | Automatic resizing and format selection for big image libraries. |

## Privacy policies and legal documents

These generators produce better drafts than a blank page. Some update automatically when laws change. A lawyer should still review the final version for any client with real risk (sales, health, finance, kids, EU).

| Tool | Notes |
|---|---|
| Termageddon | Policies update automatically when laws change. Has an agency program for web designers. |
| Termly | Policy generator plus a consent banner. |
| iubenda | Strong for EU/GDPR. Policy plus consent. |
| GetTerms | Low-cost basic policies. |

For a real lawyer review on a budget: many small-business lawyers offer flat-fee policy reviews. Nonprofits can check local bar association pro bono programs.

## Consent management (cookie banners)

Only needed if the site uses non-essential cookies or trackers. The best fix is often to remove trackers you don't need.

| Tool | Notes |
|---|---|
| CookieYes | Easy setup, free tier, scans cookies automatically. |
| Cookiebot (Usercentrics) | Strong scanning and Google Consent Mode v2 support. |
| Osano | Includes GPC support and a "no fines" pledge on paid plans. |
| Termly / iubenda | Bundled with their policy generators. |
| Complianz | WordPress plugin. |

Whatever you use: confirm it actually blocks scripts until consent (check the Network tab with consent declined).

## Privacy-friendly analytics

These avoid cookies, so you often don't need a banner just for analytics.

- Plausible
- Fathom
- Simple Analytics
- Matomo (self-hosted, configured cookieless)

## Tracker and privacy scanning

| Tool | Use it for |
|---|---|
| Blacklight (themarkup.org/blacklight) | Free. Shows trackers, session recorders, keystroke capture, and Facebook pixel on a live URL. Great for showing clients the risk. |
| Webbkoll (webbkoll.5july.net) | Free. Cookies, third-party requests, and security headers. |
| Browser DevTools, Network tab | See every request the live site makes. |

## Image and content rights

| Tool | Use it for |
|---|---|
| TinEye, Google Lens | Reverse image search to find an image's original source. |
| The scanner's `image-license-log.csv` | Track each image's source and license. Hand it to the client at launch. |
| Licensed sources | Unsplash and Pexels (free, check their licenses), Adobe Stock, Getty/iStock, Shutterstock. Keep receipts. |
| Copyscape or Grammarly plagiarism check | Make sure copy is original. |

## Security

| Tool | Use it for |
|---|---|
| Mozilla HTTP Observatory | Security headers grade. |
| SSL Labs (ssllabs.com/ssltest) | HTTPS setup. |
| securityheaders.com | Quick header check. |
| MXToolbox | SPF, DKIM, and DMARC for the client's email domain. |
| GitHub secret scanning | If the code is on GitHub, turn it on. |

## Links and quality

- W3C Link Checker (validator.w3.org/checklink)
- W3C HTML Validator (validator.w3.org)
- Dead Link Checker

## SMS and email

- Use a provider with built-in compliance: Twilio, SimpleTexting, or Klaviyo SMS for texts. Mailchimp, Constant Contact, or Klaviyo for email. They handle unsubscribes and STOP replies.
- Register SMS numbers for 10DLC through the provider.
