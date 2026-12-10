# Site Audit Checklist

Last reviewed: November 2026. Items marked **(verify)** cite dates, dollar figures, or rules that change. Check them for updates if this file is more than 6 months old.

This is not legal advice. It's a build-team checklist for catching common risks before launch. Anything marked **Lawyer** needs a qualified attorney in the client's jurisdiction.

How to use it: run every **core** section (P, T, A, W, C, I, B, F, S) on every site. Fix steps for each check are in `remediation.md`. Run **E** if the site sells anything. Run the matching **X** industry module.

---

## P. Privacy and data collection (core)

| ID | Check | Notes |
|---|---|---|
| P1 | A privacy policy exists and is linked in the footer of every page | California's CalOPPA requires one for any commercial site that collects personal info from California residents. In practice, that's nearly every site with a form or analytics. |
| P2 | The policy matches reality | List every collector: each form, analytics, pixels, chat, embeds, newsletter tool, payment processor. The policy has to name the categories of data and why. A policy that's wrong is worse than a vague one. |
| P3 | Forms collect only what's needed | Cut fields that aren't used. Fewer fields means less risk and better conversions. |
| P4 | State privacy laws checked | About 20 US states have broad privacy laws (verify). Most apply above revenue or volume limits. California applies at over ~$25M revenue (inflation-adjusted, verify), or 100,000+ consumers, or 50%+ of revenue from selling or sharing data. Texas and Nebraska apply to most businesses that aren't SBA small businesses. If the site "sells or shares" data (ad pixels count), it may need a "Do Not Sell or Share My Personal Information" link. **Lawyer** to confirm which laws apply. |
| P5 | Global Privacy Control (GPC) honored if a state law applies | California, Colorado, and several other states require honoring the GPC browser signal as an opt-out. Most consent tools support it. |
| P6 | GDPR / UK GDPR if targeting EU/UK visitors | Needs a lawful basis, opt-in for non-essential cookies, data subject rights, and a DPA with processors. |
| P7 | Canada if targeting Canadians | PIPEDA. Quebec's Law 25 adds consent and privacy-officer requirements. |
| P8 | Children | If the site is aimed at kids under 13 or knowingly collects their data: COPPA applies. Verifiable parental consent is needed. Avoid collecting kids' data at all if possible. |
| P9 | Where do form submissions go? | Know the tool (Formspree, HubSpot, email, etc.), who gets them, how long they're kept, and whether there's a data processing agreement. |
| P10 | No sensitive data over plain forms | SSN, account numbers, card numbers, health details, and student records shouldn't go through a basic contact form or email. Use a secure portal or a compliant tool. |

## T. Tracking, cookies, and third-party embeds (core)

| ID | Check | Notes |
|---|---|---|
| T1 | Inventory every third-party script, pixel, iframe, and font | The scanner lists them. Check the live site in browser dev tools (Network tab) too, since tag managers load more tools later. |
| T2 | Consent setup matches the audience | EU/UK visitors: opt-in before any non-essential cookie or tracker loads. US: at minimum, disclosure and an opt-out for ad pixels in states with privacy laws. A consent banner that doesn't actually block scripts is a liability, not protection. |
| T3 | Session replay and chat widgets | Tools like Hotjar, Microsoft Clarity, FullStory, LogRocket, and many chat widgets record what visitors type and do. They're a top target for California Invasion of Privacy Act (CIPA) and wiretap class actions, at up to $5,000 per violation (verify). Disclose clearly and get consent, or remove them. |
| T4 | Ad pixels on sensitive pages | Meta Pixel, TikTok, LinkedIn Insight, and Google Ads tags on pages about health, money, kids, or video viewing drive lawsuits: VPPA (video), HIPAA (health), GLBA (finance), and state laws like Washington's My Health My Data Act, which lets people sue directly. Keep pixels off these pages, or use a server-side setup reviewed by a lawyer. |
| T5 | Video embeds in privacy mode | YouTube: use `youtube-nocookie.com`. Vimeo: add `dnt=1`. Better still: click-to-load. |
| T6 | Fonts | Google Fonts loaded from Google's servers send visitor IPs to Google. A German court fined a site for this in 2022. For EU audiences, self-host the fonts. |
| T7 | Maps and social embeds | Google Maps, Instagram, Facebook, and X embeds set cookies. Use click-to-load or a static image with a link for EU audiences. |
| T8 | Cookie policy | Needed when trackers or non-essential cookies exist. Lists each cookie or tool, its purpose, and how long it lasts. A consent tool can generate this list automatically. |
| T9 | Analytics set up conservatively | Limit data retention, turn off Google Signals and ad personalization unless needed, don't send personal info (emails, names) in URLs or events. Consider cookieless analytics (Plausible, Fathom) to avoid consent issues entirely. |
| T10 | Google Consent Mode v2 | Required if the client runs Google Ads to EEA/UK users. |

## A. Accessibility, WCAG 2.2 AA (core)

Why it matters: thousands of ADA website lawsuits are filed every year in the US, mostly against small and mid-size businesses. California's Unruh Act adds $4,000 minimum damages per violation. New York sees a lot of these suits too. Public entities (public schools, public colleges, state and local government) have a DOJ rule requiring WCAG 2.1 AA, with deadlines in April 2026 for entities serving 50,000+ people and April 2027 for smaller ones (verify, since DOJ has considered changes). Sites selling to EU consumers fall under the European Accessibility Act (since June 2025). Federal agencies follow Section 508.

| ID | Check | Notes |
|---|---|---|
| A1 | `<html lang="en">` (or correct language) on every page | |
| A2 | Every page has a unique, descriptive `<title>` | |
| A3 | Every meaningful image has alt text that says what matters. Decorative images use `alt=""`. | Alt like "image", "photo", or a filename counts as missing. Images of text need the text in the alt. Logos: "[Company] logo" or the destination if linked. |
| A4 | Color contrast | Normal text at least 4.5:1. Large text (24px, or 18.66px bold) at least 3:1. Buttons, form borders, and icons at least 3:1. Check text over images and on hover/focus states. |
| A5 | Keyboard | Everything works with Tab, Shift+Tab, Enter, Space, and Esc. Focus is always visible. No keyboard traps. Menus, modals, and carousels work. Add a "Skip to content" link. |
| A6 | Forms | Every field has a visible label tied to it (placeholder text is not a label). Required fields are marked in text, not just color. Errors are described in text and announced. Use `autocomplete` on name, email, phone, and address fields. |
| A7 | Buttons and links have clear names | No empty links or icon-only buttons without an `aria-label`. Avoid "click here" and "read more" unless the context is clear. |
| A8 | Headings | One `<h1>` per page. Don't skip levels. Headings describe sections. |
| A9 | Landmarks | Use `<header>`, `<nav>`, `<main>`, and `<footer>`. |
| A10 | Media | Videos have captions. Audio has transcripts. Nothing plays sound automatically. Motion lasting over 5 seconds can be paused. |
| A11 | Reduced motion | Respect `prefers-reduced-motion` for big animations and parallax. |
| A12 | Zoom and reflow | Works at 200% zoom and 320px wide with no sideways scrolling. Never use `user-scalable=no` or `maximum-scale=1`. |
| A13 | Target size | Clickable targets at least 24x24px (new in WCAG 2.2). |
| A14 | Documents | PDFs and downloads are accessible, or there's an accessible alternative. |
| A15 | Accessibility statement | A page stating the standard you aim for (WCAG 2.2 AA), known issues, and a way to report problems. It shows good faith. |
| A16 | No overlay widgets | See tools.md. |
| A17 | Color isn't the only signal | Links in body text are underlined or otherwise marked. Charts and status messages don't rely on color alone. |
| A18 | Iframes have a `title` | |
| A19 | Test by hand. A perfect automated score is not a pass. | Automated tools catch only some issues. Do a keyboard-only walkthrough of every page template and form (Tab, Shift+Tab, Enter, Space, Esc), then a screen reader pass. Log it in the fix log. |
| A20 | Test with a screen reader | VoiceOver (Mac/iPhone) or NVDA (Windows) on the main flows: home, contact form, checkout or donation. |

## W. Performance and page weight (core)

Slow sites lose visitors and rank lower in search. Heavy pages also cost mobile visitors data. Google uses Core Web Vitals (loading speed, layout shift, responsiveness) as a ranking signal.

| ID | Check | Notes |
|---|---|---|
| W1 | No oversized images | Flag anything over 300 KB, and treat over 1 MB as urgent. Most web images should be under 200 KB and no wider than 2000px. |
| W2 | Images in a modern format | WebP is usually 25 to 35% smaller than JPG or PNG. Use SVG for logos and icons. Replace animated GIFs with `<video>`. |
| W3 | Images have `width` and `height` | Prevents the page from jumping as images load. |
| W4 | Lazy loading below the fold | `loading="lazy"` on images past the first screen. Not on the hero. |
| W5 | Fonts are lean | Self-hosted, only the weights used, `font-display: swap`. |
| W6 | Scripts don't block the page | `defer` where possible, unused libraries removed, no dev-only CDNs in production. |
| W7 | Lighthouse performance score | Aim for 90+ on mobile. Run it on the home page and the heaviest page. |

## C. Claims, reviews, and advertising (core)

| ID | Check | Notes |
|---|---|---|
| C1 | No fake, invented, AI-written, anonymous, or placeholder reviews or testimonials | The FTC's rule on fake reviews (effective October 2024) allows penalties over $50,000 per violation (verify). Applies to made-up reviews, reviews from insiders without disclosure, and buying reviews. Stock "John D." testimonials in a template count. |
| C2 | Real testimonials are documented | Keep written permission and the original source. If results aren't typical, say what typical results are. |
| C3 | Endorsements disclosed | Reviews or endorsements from employees, family, friends, or anyone who got a payment, discount, or gift must disclose the connection clearly. |
| C4 | No unsupported claims | "#1," "best," "guaranteed," "100%," "proven," "award-winning," and statistics all need proof on file before launch. Rewrite or cite the source. |
| C5 | Health, financial, and earnings claims | The highest-risk claims. Avoid "cures," "treats," "guaranteed returns," and income promises unless the client has solid substantiation and legal review. |
| C6 | Pricing is accurate and complete | Show all mandatory fees in the advertised price. California requires all-in pricing (SB 478), and the FTC's fee rule covers event tickets and short-term lodging (verify). "Free" means free, with no hidden conditions. |
| C7 | Awards, certifications, partner and client logos | Real, current, and used with permission. |
| C8 | Stock photos aren't passed off as real staff, clients, or locations | |
| C9 | AI images of people | Don't imply real people, real customers, or real results. Don't create anything resembling a real person or brand without rights. |

## I. Intellectual property (core)

| ID | Check | Notes |
|---|---|---|
| I1 | Every image has a known source and license | Fill in the `image-license-log.csv` from the scanner. "Found it on Google" isn't a license. Stock agencies and their collection firms send bills for unlicensed images. Save license proof (receipt, license page screenshot). |
| I2 | Fonts are licensed for web use | Desktop font licenses often don't cover web embedding. Adobe Fonts only works while the subscription is active. Google Fonts are free (open license). |
| I3 | Icons and illustrations | Check the license. Some free sets require attribution. |
| I4 | Client, partner, and award logos used with permission | |
| I5 | Music, video, and stock footage licensed for web and commercial use | Church livestreams need a streaming license (e.g., CCLI Streaming License) for worship music. |
| I6 | Copy is original | Not copied from competitors or templates without rights. Run a quick plagiarism check on key pages. |
| I7 | AI-generated assets | Check the tool's commercial-use terms. Avoid lookalikes of trademarks, characters, or real people. |
| I8 | Copyright notice in footer, current year | |
| I9 | Trademarks used correctly | ® only for registered marks. A quick trademark search on the business name and logo is a client or lawyer task. |
| I10 | User uploads or comments | If visitors can post content, register a DMCA agent with the US Copyright Office and add a takedown process. |

## B. Business details and trust (core)

| ID | Check | Notes |
|---|---|---|
| B1 | Legal business name and real contact info | Email, phone, and mailing address. Sites targeting Germany or Austria need a full Impressum. |
| B2 | Required licenses and registrations shown | Examples: contractor license numbers (some states), NMLS IDs (mortgage), real estate brokerage, attorney ad rules, insurance licenses. See the industry modules. |
| B3 | Copyright year current, no "lorem ipsum," no "TODO," no placeholder pages | |
| B4 | No broken links or dead buttons (`href="#"`) | |
| B5 | The client owns the domain, hosting, and accounts | Registered in the client's name, not the builder's. Document it in the handoff. |
| B6 | Terms of use | Recommended for most sites. Required in practice for sites with accounts, user content, sales, or tools. |

## F. Forms and communications (core)

| ID | Check | Notes |
|---|---|---|
| F1 | Marketing consent is separate and unchecked by default | Applies to every form that collects contact info: contact, newsletter, discount and coupon sign-ups, popups, downloads, and checkout. Never pre-check a newsletter or SMS box. Never make marketing consent required to submit a contact form. Don't add contact-form users to the email list unless they opted in. |
| F2 | A privacy link sits next to each form | "We'll use this to respond to your message. See our [Privacy Policy]." |
| F3 | SMS consent (TCPA) | If the site collects phone numbers for texts: clear written consent, program name, message frequency, "Msg & data rates may apply," "Reply STOP to opt out, HELP for help," a link to the terms and privacy policy, and a note that consent isn't required to buy. Register the number for 10DLC. TCPA suits run $500 to $1,500 per text. See `templates/form-consent-language.md`. |
| F4 | Email marketing | CAN-SPAM: a working unsubscribe link and a physical address in every email. Canada (CASL) needs express consent. |
| F5 | Spam protection is accessible | Use invisible methods (honeypot, Cloudflare Turnstile) over image CAPTCHAs. |
| F6 | Forms submit over HTTPS | |
| F7 | File uploads | Restrict file types and size. Know where files are stored and who can see them. |
| F8 | Clear confirmation | Success and error messages are visible and announced to screen readers. |

## S. Security and hygiene (core)

| ID | Check | Notes |
|---|---|---|
| S1 | HTTPS everywhere, no mixed content (`http://` resources) | |
| S2 | No secrets in code | API keys, tokens, private keys, passwords. Public-by-design keys (like a restricted Google Maps key or Stripe publishable key) are fine if restricted by domain. |
| S3 | No stray files published | `.env`, `.DS_Store`, `* 2.html`, `copy` files, backups, zips, SQL dumps, drafts, internal notes |
| S4 | Third-party scripts are from trusted sources, pinned to versions, with `integrity` (SRI) where possible | |
| S5 | `rel="noopener"` on `target="_blank"` links | |
| S6 | Security headers where the host allows | HSTS, CSP, X-Content-Type-Options. Check with Mozilla HTTP Observatory. |
| S7 | Dependencies, plugins, and CMS up to date | |
| S8 | Staging, prototypes, and unreleased client work aren't public or indexed | Password-protect or `noindex` them. Get client permission before showing their work in a portfolio. |
| S9 | Business email authentication | SPF, DKIM, and DMARC on the client's domain, so form notifications and newsletters land in inboxes and the domain can't be easily spoofed. |
| S10 | Backups and access | The client knows who has admin access. Remove the builder's access at handoff if agreed. |

## E. Commerce, donations, and subscriptions (if the site takes money)

| ID | Check | Notes |
|---|---|---|
| E1 | Refund and return policy, visible before purchase | |
| E2 | Terms of sale | Ordering, payment, shipping, liability limits, disputes. **Lawyer** |
| E3 | Subscriptions and auto-renewal | The FTC's "click to cancel" rule was struck down in July 2025 (verify), but California and many other states have automatic renewal laws. Show the terms clearly before purchase, get affirmative consent, send a confirmation, and make cancellation as easy as signing up. |
| E4 | Shipping times are honest | FTC Mail Order Rule: ship when promised or notify the buyer. |
| E5 | Prices include mandatory fees | See C6. |
| E6 | Card data never touches the site | Use hosted checkout (Stripe Checkout, Square, PayPal). This keeps PCI scope small. |
| E7 | Sales tax | Out of scope for the build. Flag it for the client's accountant. |
| E8 | Recurring donations | Clear opt-in, the amount and frequency stated, and an easy way to cancel. |

---

## X. Industry modules

### X1. Credit unions and banks
- Official advertising statement ("Federally insured by NCUA" or FDIC equivalent) where required. Check current NCUA/FDIC rules on official signs and digital channels (verify).
- Equal Housing Opportunity or Equal Housing Lender logo and statement on pages advertising home loans.
- Truth in Lending (Reg Z): if a loan ad states a rate, payment, or term, it triggers more disclosures, including APR.
- Truth in Savings (Reg DD): deposit rate ads must use APY correctly.
- GLBA privacy notice for members.
- NMLS IDs for mortgage loan officers where shown.
- A "you are leaving our site" notice for third-party links is a common practice. Confirm with the client's compliance team.
- No ad pixels on account, application, or loan pages (T4).
- **Have the client's compliance officer sign off on every rate, product, and disclosure.**

### X2. Schools
- **Public schools**: the DOJ ADA Title II rule (WCAG 2.1 AA) applies. See section A.
- FERPA: student names, photos, and work only with directory-information policy compliance or consent. Respect parent opt-outs.
- COPPA if any feature collects data from kids under 13.
- Photo and media releases on file for every student shown.
- Federally funded schools: nondiscrimination notices (Title IX, Section 504) and a Title IX coordinator's contact info.
- **Private schools**: publish the racially nondiscriminatory policy required for tax-exempt status (IRS Rev. Proc. 75-50). Confirm the method with the school's counsel.
- Admissions and tuition info accurate and current.

### X3. Churches and faith organizations
- Photo consent, especially for minors. Avoid naming children.
- Livestream and recorded worship music: streaming license (CCLI Streaming License or equivalent).
- Donation language: "contributions are tax-deductible to the extent allowed by law." Don't promise specific tax outcomes.
- Online giving through a reputable processor (E6, E8).

### X4. Nonprofits
- Accurate 501(c)(3) statement and EIN where appropriate.
- Many states require specific charitable solicitation disclosure language on donation pages (for example: Florida, Maryland, New York, North Carolina, Pennsylvania, Virginia, Washington). **Lawyer** or the client's registration service to confirm.
- Donor privacy: say whether donor info is ever shared or sold.
- Impact claims and statistics need sources (C4).

### X5. Health, wellness, and medical
- HIPAA covered entities: no tracking pixels on patient portals, appointment pages, or symptom/condition pages. HHS guidance was partly struck down in 2024 for public pages (verify), but these pages remain high risk.
- No health details through plain contact forms (P10). Use a HIPAA-compliant form tool with a BAA.
- Washington's My Health My Data Act and similar laws (Nevada, Connecticut) cover consumer health data even for businesses that aren't HIPAA entities.
- FTC Health Breach Notification Rule for health apps and connected tools.
- No disease claims ("cures," "treats," "prevents") without substantiation.

### X6. Government and public agencies
- DOJ Title II rule (WCAG 2.1 AA). See section A.
- Section 508 if federally funded or required by contract.
- Plain-language content. Translations for the community's main languages.
- Public records and retention rules may apply to form submissions.

### X7. Licensed professions (legal, real estate, financial advisors, insurance, contractors)
- License numbers and required disclosures shown.
- Follow the profession's advertising rules (state bar rules, SEC/FINRA marketing rule, real estate commission rules).
- No guaranteed outcomes.

### X8. Selling to the EU or UK
- GDPR (P6), cookie opt-in (T2), self-hosted fonts (T6).
- European Accessibility Act for e-commerce and certain services (micro-enterprises are exempt).
- EU consumer rights: 14-day withdrawal right for most online sales.
