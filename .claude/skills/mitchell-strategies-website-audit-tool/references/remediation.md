# Remediation Playbook

How to fix each check. Organized by check ID from `checklist.md`.

Each entry says what to **Do** (fix it yourself), what to **Ask** (prepare it, then confirm), and what to **Hand off** (needs a person). Ready-made code lives in `assets/snippets/`.

After fixing, re-run `scripts/audit_site.py` to confirm the finding is gone.

---

## Accessibility (A)

**A1 lang.** Do: add `lang="en"` (or the right code) to `<html>` on every page. For a shared template, fix it once at the source.

**A2 title.** Do: write a unique title per page: `Page Name | Business Name`. Keep it under 60 characters.

**A3 alt text.** Do: open or view each image and write alt text.
- Say what the image communicates in context, not just what's in it. A team photo on an About page: "The Clarke team gathered outside the Northampton campus."
- Decorative images (textures, dividers, background flourishes): `alt=""`.
- Linked images and logos: describe the destination. "Clarke home."
- Images of text: put the text in the alt.
- Charts and infographics: a short alt plus the full data in nearby text or a table.
- Keep it under about 150 characters. Don't start with "image of."
- Hand off: images of real people where you can't tell who they are. Use a general description, and ask the client for names if they matter.

**A4 contrast.** Do: fix the failing pair.
- Normal text needs 4.5:1. Large text (24px, or 18.66px bold) and UI parts need 3:1.
- Darken the text or lighten the background, moving as little as possible. Keep hue and saturation, shift lightness only.
- If a brand color fails as text, keep it for large headings or backgrounds and use a darker shade for body text and links.
- Text over photos: add a dark overlay (`linear-gradient(rgba(0,0,0,.55), rgba(0,0,0,.55))`) or a solid panel behind the text.
- Ask: if the change is noticeable in the brand palette. Show the before and after hex values.

**A5 keyboard and focus.** Do: add `assets/snippets/skip-link-and-focus.html`. Remove `outline: none` unless it's replaced with a visible `:focus-visible` style. Make custom menus, modals, accordions, and carousels work with Tab, Enter, Space, and Esc. Use real `<button>` elements for actions, not `<div onclick>`.

**A6 forms.** Do: use `assets/snippets/accessible-form.html`. Every field gets a visible `<label for>`. Mark required fields in text. Add `autocomplete`. Make error messages text, linked to the field with `aria-describedby`, and announced with `role="alert"`.

**A7 names.** Do: icon-only buttons and links get `aria-label="What it does"`. Replace "click here" with descriptive text, or add a visually hidden span: `Read more<span class="visually-hidden"> about our admissions process</span>`.

**A8 headings.** Do: one `<h1>` per page. Fix skipped levels. Keep the look with CSS classes instead of changing heading levels for size.

**A9 landmarks.** Do: wrap content in `<header>`, `<nav>`, `<main id="main">`, `<footer>`.

**A10 media.** Do: remove `autoplay` from anything with sound. Background videos: `autoplay muted loop playsinline` plus a visible pause button. Add `<track kind="captions">`. Hand off: caption files. YouTube's auto-captions need a human edit, or the client can use a captioning service (Rev, 3Play, Descript).

**A11 reduced motion.** Do: add `assets/snippets/reduced-motion.css`.

**A12 zoom.** Do: replace the viewport tag with `<meta name="viewport" content="width=device-width, initial-scale=1">`. Fix any layout that breaks at 320px wide.

**A13 target size.** Do: make tap targets at least 24x24px. Add padding to small icon links.

**A14 documents.** Hand off: tag PDFs for accessibility (Adobe Acrobat's accessibility checker) or publish the content as an HTML page. Do: add the file type and size to download links: "Annual Report (PDF, 2 MB)."

**A15 accessibility statement.** Do: create the page from `templates/accessibility-statement.md`, styled to match the site. List real known issues. Link it in every footer.

**A16 overlays.** Ask: remove the overlay script. Then fix the real issues it was hiding.

**A17 color alone.** Do: underline body-text links. Add icons or text to color-coded states ("Error:" not just red).

**A18 iframe titles.** Do: `title="Map to our office"`, `title="Video: 2025 Annual Meeting highlights"`.

**A19 hands-on keyboard test.** Do, if you can drive a browser (Playwright is often available): tab through every page template and form, confirm focus is always visible, every control works with the keyboard, and forms can be filled in and sent. Log what you tested. Hand off: if you can't drive a browser, ask the user or client to do a 5-minute keyboard-only pass and report back.

**A20 screen reader test.** Do, if you can drive a browser: run axe or pa11y on the main pages. Hand off: a real VoiceOver or NVDA pass on the home page, main form, and checkout or donation flow.

## Performance (W)

**W1 oversized images. W2 not WebP.** Do: run

```bash
python3 <skill-folder>/scripts/optimize_images.py <site-folder> --max-width 2000 --quality 80 --update-html
```

- Makes a `.webp` copy next to each JPG/PNG, resized to the max width if larger. Originals stay.
- `--update-html` swaps `src` references in HTML and CSS to the new `.webp` files when the WebP is smaller. Run without it first to preview the savings.
- Add `--site-url https://clientsite.com` if the pages use full URLs to their own images.
- Use `--dry-run` to preview the savings without writing anything. Big sites take a few minutes.
- Skips files where WebP isn't smaller, plus SVGs and GIFs (animated GIFs should become `<video>` instead, which is a manual fix).
- Keep logos and icons as SVG where possible.
- After converting, confirm the site still looks right, then ask the client before deleting the originals.
- WebP works in all current browsers. If the client needs very old browser support, use a `<picture>` element with the original as a fallback.

**W3 missing dimensions.** Do: add `width` and `height` to every `<img>` to stop layout shift. The optimizer prints the dimensions.

**W4 lazy loading.** Do: add `loading="lazy"` and `decoding="async"` to images below the first screen. Never lazy-load the hero image. Give it `fetchpriority="high"` instead.

**W5 fonts.** Do: self-host fonts (also fixes T6). Limit to the weights actually used. Use `font-display: swap`. Preload the main font file.

**W6 scripts.** Do: add `defer` to scripts that don't need to run first. Remove unused libraries. Replace the Tailwind Play CDN with a built CSS file.

## Privacy (P)

**P1 privacy policy.** Do: create the page from `templates/privacy-policy.md`. Fill in every tool the scanner found and every form on the site. Style it like the site. Link it in every footer. Hand off: lawyer review, client confirms data practices.

**P2 policy matches reality.** Do: compare the scanner's third-party list and the forms to the policy. Add anything missing. Remove anything the site doesn't do.

**P3 data minimization.** Ask: remove form fields that aren't needed. Propose the shorter form.

**P4 / P5 state laws and GPC.** Do: if ad pixels stay, add a "Your Privacy Choices" footer link to a page or consent tool that offers the opt-out. Set up GPC honoring in the consent tool. Hand off: a lawyer confirms which laws apply.

**P8 children.** Hand off: COPPA review if the site serves kids under 13. Do: remove any feature collecting kids' data until that review happens.

**P10 sensitive data.** Do: add the sensitive-info warning to the form. Ask: remove the sensitive field, or move it to a secure tool (HIPAA-compliant form with a BAA for health, a secure portal for finance).

## Tracking (T)

**T2 consent.** Pick the lightest fix that works:
1. Remove trackers that aren't used. Ask first.
2. Switch to cookieless analytics (Plausible, Fathom), which usually removes the need for a banner. Ask first.
3. US-only audience with light tracking: use `assets/snippets/consent-banner.html`, which blocks tagged scripts until the visitor accepts.
4. EU/UK audience, ad pixels, or many tools: recommend a consent manager (CookieYes, Cookiebot, Osano). Add its script and tag the trackers. Ask first, since it costs money.

Either way, test with consent declined and confirm the trackers don't load (browser Network tab).

**T3 session replay and chat.** Ask: remove it, or keep it with disclosure in the privacy policy, consent gating, and all form fields masked in the tool's settings.

**T4 ad pixels on sensitive pages.** Ask: remove pixels from health, finance, application, account, and video pages. Hand off: lawyer review if the client wants to keep them anywhere sensitive.

**T5 video.** Do: `youtube.com/embed/ID` becomes `youtube-nocookie.com/embed/ID`. Vimeo: add `?dnt=1`. Better: a click-to-load thumbnail.

**T6 Google Fonts.** Do: download the fonts (google-webfonts-helper, or the font's GitHub release), put them in `/fonts/`, write `@font-face` rules, and remove the Google Fonts `<link>` tags.

**T7 maps and social embeds.** Do: replace with a static image linking to the map or post, or wrap in click-to-load. Add them to the privacy policy.

**T8 cookie policy.** Do: create it from `templates/cookie-policy.md`, filled with the scanner's tool list. Link it in the footer next to the privacy policy.

## Claims and reviews (C)

**C1 reviews.** Do: replace placeholder or invented testimonials with a clearly marked slot: `[CLIENT: add a real testimonial with permission]`. Ask: about any testimonial you can't verify. Hand off: the client keeps written permission for each one.

**C4 / C5 claims.** Do: rewrite unsupported claims into true, specific statements. "The best hearing clinic in Massachusetts" becomes "Hearing care from licensed audiologists since 1867." Keep the original in the report. Ask: the client confirms the rewrite, or provides proof for the original.

**C6 pricing.** Do: show the total price with mandatory fees. Hand off: the client confirms all fees.

**C8 / C9 stock and AI images.** Do: remove captions or nearby text implying stock people are real staff or clients. Ask: swap in real photos when the client has them.

## Intellectual property (I)

**I1 image licenses.** Do: fill in `image-license-log.csv` for everything you can identify (images you generated, stock you downloaded with a license, client-supplied files). Run a reverse image search (TinEye, Google Lens) on anything unknown. Hand off: the client confirms the rest. Replace anything without a license with licensed stock or AI-generated images.

**I2 fonts.** Do: switch unlicensed web fonts to close Google Fonts or licensed alternatives. Hand off: the client owns any paid font licenses.

**I8 copyright year.** Do: update it, or use `<span id="year"></span>` with `document.getElementById('year').textContent = new Date().getFullYear()`.

## Business details (B)

**B1 contact info.** Do: add the footer block from `assets/snippets/footer-legal.html` with placeholders for anything you don't have.

**B3 placeholder content.** Do: replace lorem ipsum with real or realistic draft copy based on the client's content. Mark it `[CLIENT: confirm]` if unsure.

**B4 broken and dead links.** Do: fix paths. Point dead links at real pages, or remove them. Turn `href="#"` buttons into `<button>`.

**B6 terms.** Do: create the page from `templates/terms-of-use.md`. Hand off: lawyer review.

## Forms (F)

**F1 consent on every form.** Do: remove `checked` from consent and marketing checkboxes. Add an unchecked opt-in to newsletter, discount, popup, and download forms that feed an email list. Hand off: the client confirms contact-form users aren't added to the email list without opting in.

**F2 privacy note.** Do: add the note from `templates/form-consent-language.md` next to the submit button.

**F3 SMS.** Do: if texting is planned, add the SMS consent checkbox and create an SMS terms section. Hand off: 10DLC registration through the client's texting provider.

**F5 CAPTCHA.** Do: switch to a honeypot field or Cloudflare Turnstile.

## Security (S)

**S1 mixed content.** Do: change `http://` to `https://`. If the resource doesn't support HTTPS, self-host it or remove it.

**S2 secrets.** Do: remove the key from the code right away. Hand off, urgently: the client or developer rotates the key at the provider. Removing it from code doesn't help if it was already published, and git history still has it.

**S3 stray files.** Do: delete duplicates (`* 2.html`, `copy` files), `.DS_Store`, backups, and logs. Add a `.gitignore` with `.DS_Store`, `.env*`, `*.log`, `.audit/`. Ask: before deleting anything that might be a real working file.

**S4 CDN integrity.** Do: add `integrity` and `crossorigin="anonymous"` (cdnjs shows the hash), or self-host the file.

**S5 noopener.** Do: add `rel="noopener"` to every `target="_blank"` link.

**S8 prototypes.** Do: add `<meta name="robots" content="noindex">` to prototypes and staging pages. Ask: client permission to show their work in a portfolio.

## Commerce (E)

**E1 refund policy.** Do: create the page from `templates/refund-policy.md` with every term as a placeholder. Link it in the footer and next to the checkout button. Hand off: the client supplies the terms. Don't launch the store until they do.

**E3 auto-renewal.** Do: add clear renewal terms next to the subscribe button, plus an unchecked consent box. Hand off: lawyer review for state auto-renewal laws.

**E6 checkout.** Ask: move any on-site card fields to hosted checkout (Stripe Checkout, Square, PayPal).
