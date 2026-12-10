# Coverage Map

Every request this tool was built to handle, and where it's covered. Use it as a final pass: before you finish, confirm every row was checked, fixed, or handed off.

## The "don't get sued" prompt

These are the items from the popular vibe-coding prompt ("Hey Claude, I don't want my vibe-coded website to get sued..."). This tool covers all of them and goes further by fixing them.

| Request | Check IDs | What the tool does |
|---|---|---|
| Add a privacy policy | P1, P2 | Drafts it from the template, filled with every tool and form found. Publishes it as a page and links it in every footer. Lawyer reviews. |
| Add terms and conditions | B6, E2 | Drafts terms of use. Adds terms of sale if the site sells. Lawyer reviews. |
| Add a cookie policy | T8 | Drafts it from the scanner's tool list. Links it in the footer. |
| Check if I need cookie consent | T1, T2, T10 | Inventories every tracker. Removes what isn't needed, or adds the built-in consent banner or a consent tool. |
| Add a refund policy | E1 | Creates the page with the client's terms. Links it in the footer and at checkout. |
| Add consent on every form | F1, F2, F3, F4 | Adds the privacy note, unchecks pre-checked boxes, adds SMS and email consent wording. |
| Only collect necessary data | P3, P10 | Proposes shorter forms. Removes sensitive fields or moves them to a secure tool. |
| Check analytics tracking | T1, T3, T4, T9 | Lists every tracker. Flags session replay, chat, and ad pixels. Sets analytics up conservatively. |
| Check third-party embeds | T5, T6, T7, S4 | Video privacy mode, self-hosted fonts, click-to-load maps and social embeds, CDN integrity. |
| Make the site accessible | A1 to A20 | Fixes the code against WCAG 2.2 AA. Adds an accessibility statement. Never uses an overlay. |
| Alt text | A3 | Writes real alt text for every image. |
| Color contrast | A4 | Fixes failing colors while staying close to the brand. |
| Keyboard-friendly forms | A5, A6, A19 | Labels, focus styles, skip link, and a hands-on keyboard-only walkthrough. |
| Clear button labels | A7 | Names every button and link. |
| Remove fake reviews | C1, C2, C3 | Replaces placeholder or invented reviews. The client confirms real ones and keeps permission on file. |
| Remove unsupported claims | C4, C5, C6 | Rewrites claims into true, specific statements. The client confirms or provides proof. |
| Add business details | B1, B2 | Adds legal name, address, phone, email, and industry disclosures to the footer. |
| Check copyright on images | I1 to I7 | Builds the image license log. Reverse-searches unknown images. Replaces unlicensed ones. |
| Check applicable local laws | P4 to P8, X modules | Applies state, EU, Canada, and industry rules. Flags them for the lawyer with specific questions. |
| Flag any other legal risks | All sections | The full checklist, plus the lawyer questions. |
| "Make no mistakes" | Report | No audit is perfect. The tool re-scans after fixing, verifies findings, and is honest about what it can't confirm. |

## The "Ask Your Lawyer" checklist

Items from the lawyer checklist the reel's author sends out. All are covered.

| Item | Where it's covered |
|---|---|
| Policy pages exist and are linked in the footer | P1, B6, T8, E1 |
| Every tracking tool listed, to decide on a cookie banner | T1, T2 |
| Consent on every form, including newsletter and discount sign-ups | F1, F2 |
| Business name, address, email, phone on the site | B1 |
| Alt text, contrast, keyboard-only forms, headings, named links and buttons, zoom, visible focus | A3 to A12 |
| A perfect automated score isn't a pass. Test with a keyboard. | A19 |
| No "Anonymous" or invented reviews | C1 (the scanner flags "Anonymous") |
| Claims like "Rated #1" backed up or removed | C4 |
| Know where every photo came from | I1 |
| Client and partner logos only with permission | I4, C7 |
| Lawyer questions on privacy, forms and email, accessibility, reviews, claims, images and AI content, pricing, and other risks | `lawyer-questions.md` |
| Fix first, book the lawyer before launch, re-check after every big change | Lawyer question tips, re-audit triggers |

## Added beyond the prompt

| Item | Check IDs | Why it matters |
|---|---|---|
| Session recording and chat widgets | T3 | A leading source of wiretap (CIPA) class actions. |
| Ad pixels on sensitive pages | T4 | Drives health, finance, and video privacy lawsuits. |
| "Do Not Sell or Share" and GPC | P4, P5 | Required in several states when ad pixels are used. |
| Accessibility overlays | A16 | They don't work, and the FTC fined the biggest one. |
| Industry rules | X1 to X8 | Credit unions, schools, churches, nonprofits, health, government, licensed professions, EU sales. |
| Page speed and image weight | W1 to W7 | WebP conversion, resizing, lazy loading, lean fonts. |
| Security hygiene | S1 to S10 | Exposed keys, mixed content, stray files, email authentication. |
| Questions for the lawyer | `lawyer-questions.md` | Tailored to each site's tools, forms, and industry. |
| Client-ready report | `build_report.py` | What was fixed, what's left, who owns it, before-and-after numbers. |

## Lessons from Mitchell Strategies sites

| Lesson | Check IDs | What to do |
|---|---|---|
| Duplicate files (`* 2.html`, `copy` files, `.DS_Store`) get published on GitHub Pages | S3 | Delete them and add a `.gitignore`. |
| Portfolio sites show client prototypes publicly | S8, I4 | Get client permission. Add `noindex` to prototypes. |
| Claude Design `.dc.html` exports have unbuilt links and placeholder copy | B3, B4 | Expected in mockups. Mark "fix before launch" and re-audit the final build. |
| Homepage thumbnails were 2 MB PNGs | W1, W2 | Convert to WebP with `--site-url` when pages use full URLs. 36 MB dropped to 2.1 MB. |
| Audit reports placed in a GitHub Pages repo become public | Ground rules | Save reports outside the repo, or in `.audit/` and add `.audit/` to `.gitignore`. GitHub Pages skips dotfolders by default, but not if the site has a `.nojekyll` file. |
