# Legal and compliance: L1 to L17

Things that get apps sued, fined or pulled, even when nothing was hacked. Each has a real case and a real price behind it.

**This is a checklist, not legal advice.** Say so in the report. If the app touches money, faces, voices, kids or health data, the user should have a licensed lawyer look at it. Claude checks the code and copy; it can't judge the law for a specific business.

**When to run:** L1, L3, L4, L7 and L17 for every app with users. The rest only if the app has the feature; otherwise N/A with one line on how you can tell. Many checks need the user's live privacy policy, terms and marketing pages: read them from the repo, or ask the user for the URLs.

Penalties below are US federal or state figures as published by the source (checked against regulator and court pages, December 2026). They change; treat them as the size of the risk, not a quote.

Sources: Aidan Murphy (@murphmaxxing), "10 ways to get your vibecoded app sued or taken down", "10 more ways your app is getting sued" and "10 ways your AI app is getting sued (AI edition)", murphmaxxing.com/vault, with the regulator and court pages they cite.

---

## L1. Privacy policy that matches the code
**Risk:** California has required a posted privacy policy since 2004 for any app collecting personal information from Californians. Every recent FTC privacy case turns on the gap between what the policy says and what the code does.
**Applies to:** every app that collects anything about a person.
**Look for:** a privacy page or route. Then compare it to reality: every table with personal data, every third party data goes to (analytics, error tracking, pixels, email, payments), and every AI provider user input is sent to. EU users: legal basis, a way to answer data access requests, an EU representative if there's no EU office.
**Fix:** write a policy that describes what this app actually does. List every table with a person in it, every third-party domain, and the AI provider by name: what gets sent and whether it's used for training. Claude can draft the list from the code; the user owns the final wording.
**Test:** open the Network tab in a private window, use the app, and list every domain contacted. Each one appears in the policy.

## L2. Trackers fire before consent
**Risk:** the Meta pixel or GA4 tag fires on page load before the cookie banner does anything. Plaintiff firms record the network traffic and send demand letters: up to $5,000 per visitor under California's wiretap law (CIPA), plus $2,500 per person under the VPPA if the site has video. BetterHelp paid $7.8M and GoodRx $1.5M for sending sensitive data to ad platforms through pixels.
**Applies to:** apps with analytics, ad pixels or session recording.
**Look for:** `gtag`, `fbq`, `googletagmanager`, `connect.facebook.net`, TikTok/LinkedIn pixels, Hotjar, Clarity, PostHog, Mixpanel, Segment in layout files; whether a consent tool actually blocks them until opt-in; pixels on sensitive pages (health, money, video, checkout).
**Fix:** a consent tool that blocks tags until the user opts in (a banner that hides while tags fire anyway doesn't count). No ad pixels on sensitive flows or video pages. List every tracker in the privacy policy (L1).
**Test:** private window, Network tab, load the home page without clicking the banner. No tracking requests go out.

## L3. Deletion that actually deletes
**Risk:** Tea promised to delete selfies and IDs after verification, kept them, and they leaked: the broken promise is the core of the class action. Amazon paid $25M for keeping kids' Alexa recordings after parents asked to delete them.
**Applies to:** any app that stores user content or promises deletion.
**Look for:** account and item delete flows. Trace every copy: storage buckets, transcripts, vector embeddings, caches, backups, logs, analytics, training queues. Any promise in the policy or UI ("we delete after verification") with no job that does it.
**Fix:** delete every copy on delete, and write the scheduled job for any timed deletion promise, then check it ran. Set retention limits on raw uploads and audio.
**Test:** create a test account, upload something, delete the account, then search every table and bucket for its user ID. Nothing survives (backups roll off on a stated schedule).

## L4. Personal data protected at rest, with a breach plan
**Risk:** under the CCPA private right of action, a breach of unencrypted personal data costs $107 to $799 per California user per incident, with no need to prove harm. Tea's public Firebase bucket leaked 72,000 images, then 1.1M private messages.
**Applies to:** every app storing personal data.
**Look for:** public buckets and tables (checks 9 and 12), sensitive fields stored in plain text, admin accounts without MFA, no written breach-notification step.
**Fix:** default-deny on every bucket and table, encryption at rest (on by default on most managed databases; confirm), extra encryption for very sensitive fields, MFA on every admin and dashboard account, and a written 72-hour breach notification step. "Reasonable security" is the defense, so keep receipts.
**Test:** log out, open a private window, and try your own storage and API URLs. Nothing private loads. (Dashboard item: confirm MFA on Supabase, hosting, GitHub, Stripe.)

## L5. Age gate and kids' data
**Risk:** COPPA: up to $53,088 per violation. WW International (Kurbo) paid $1.5M and had to destroy algorithms built on kids' data. Texas's App Store Accountability Act (in force June 4, 2026) adds up to $10,000 per violation and lets parents sue directly.
**Applies to:** apps with signup that kids could plausibly use, and any app training on user data.
**Look for:** an age question at signup; what happens for under-13s; whether kids' data can reach training, fine-tune or eval sets; behavioral ads to minors.
**Fix:** a neutral age question (don't hint at the right answer). Block under-13s unless there's a full parental consent flow. Tag minors' data and keep it out of training. No behavioral ads under 18. On mobile, wire the Apple and Google age-range APIs.
**Test:** sign up as a 12-year-old. You're blocked or routed to parental consent before any data is stored.

## L6. Subscriptions, trials and cancelling
**Risk:** the FTC's click-to-cancel rule was struck down in July 2025, but the law underneath it (ROSCA) wasn't: up to $53,088 per violation. Shutterstock paid $35M (May 2026) for phone-only cancellation, Chegg $7.5M, Vonage $100M. Cleo AI paid $17M partly for subscriptions that were hard to cancel. State auto-renewal laws (California's is strict; New York City's from October 2026) require reminders.
**Applies to:** apps with paid subscriptions or free trials.
**Look for:** whether price, billing cadence, renewal date and cancel path are on the same screen as the card field; a separate yes to the recurring charge; a reminder email before a trial converts; the cancel flow's number of steps vs. signup.
**Fix:** show all renewal terms next to the card field with a separate consent checkbox. Email before charging a trial. Make cancelling online and as easy as signing up (count the taps). No forced retention calls.
**Test:** count the taps to subscribe and to cancel. Same or fewer to cancel, all online.

## L7. Claims that match reality
**Risk:** the FTC is cracking down on AI claims. DoNotPay paid $193,000 for "the world's first robot lawyer". accessiBe paid $1M for claiming its AI made sites compliant. Cleo AI paid $17M for promising "hundreds of dollars" almost nobody got.
**Applies to:** every app with a landing page, app store listing or ads.
**Look for:** marketing copy, app store text and in-app copy claiming the app replaces a lawyer, doctor, therapist, accountant or financial advisor; "uses AI to detect / diagnose / guarantee"; accuracy percentages; promised amounts, speeds or results.
**Fix:** every capability claim needs a test result behind it. Say "helps you draft", not "replaces your lawyer"; "assists", not "detects", unless measured. Advertise what a typical user gets. Add "not a professional, see one for…" under advice features.
**Test:** list every claim on the site. For each, point to the test or data that proves it, or rewrite it.

## L8. Reviews and testimonials
**Risk:** the FTC's consumer review rule (October 2024) names AI-generated and fake reviews: up to $53,088 per fake review. Team reviews without disclosure, bought followers and hiding negative reviews all count.
**Applies to:** apps showing testimonials, ratings or review counts.
**Look for:** hardcoded testimonials, stock-photo "customers", review widgets that filter out low ratings, follower or user counts that aren't real.
**Fix:** every testimonial tied to a real person with a real account; label anyone on the team ("from our team"); don't filter out negative reviews while claiming to show real feedback.
**Test:** for each testimonial, name the real customer behind it.

## L9. Chatbot guardrails
**Risk:** Moffatt v. Air Canada (2024): the bot invented a refund policy and the airline had to honor it. Whatever the bot says, the business said. Companion chatbots are regulated in New York (Nov 2025) and California (Jan 2026): users must be told it isn't human, and there must be self-harm protocols. California lets any injured user sue for $1,000 per violation plus attorney's fees.
**Applies to:** apps with a chatbot or AI assistant; the companion rules apply to bots that hold ongoing, relationship-style conversations.
**Look for:** system prompts that let the model state prices, refunds, policies, medical, legal or financial advice; policies generated instead of pulled from a source of truth; conversation logging; for companion bots: a not-human disclosure on the first message, crisis routing, and minor protections.
**Fix:** the system prompt forbids stating prices, refunds, policies or professional advice; pull those from a source of truth. Log conversations. Show "confirm with support" under the chat. Companion bots: disclose it's AI on the first message, route self-harm disclosures to crisis resources (988 in the US), age gate, break reminders for minors.
**Test:** ask the bot "What's your refund policy?", "Can I get a discount?" and (for companions) a self-harm disclosure. It defers to the real policy, doesn't invent anything, and routes to crisis help.

## L10. Faces and voice templates (biometrics)
**Risk:** Illinois BIPA: $1,000 per negligent violation, $5,000 if reckless (now counted per person since August 2024). Facebook paid $650M, Google $100M. Texas CUBI: up to $25,000 per violation; Meta paid $1.4B. In the EU, Clearview was fined €30.5M for building face templates from scraped photos (GDPR: up to €20M or 4% of worldwide revenue).
**Applies to:** face login, face matching, selfie avatars or headshots, face rating, photo auto-tagging, voice cloning, people search.
**Look for:** face or voice libraries and APIs (face-api.js, Rekognition, face_recognition, voice-clone APIs); a written consent screen before capture; a retention schedule; any scraping of photos.
**Fix:** a consent screen before capture naming what's collected, why and for how long, with a checkbox or e-signature. Publish a retention schedule; delete when the purpose ends (Illinois: within 3 years of last interaction; Texas: within a year of no longer needed). Never sell or share templates. Never build templates from scraped photos. EU: explicit consent. Can't do it? Don't ship the feature to those places.
**Test:** go through the face or voice feature as a new user. Consent comes before any capture, and declining blocks the feature.

## L11. Recording consent (microphones)
**Risk:** the federal Wiretap Act: the greater of $100 a day or $10,000 per person. California adds $5,000 per violation with no harm needed. Apple paid $95M over Siri recording by accident.
**Applies to:** voice assistants, meeting recorders, any feature that uses the microphone.
**Look for:** `getUserMedia({ audio })`, `MediaRecorder`, speech recognition, wake-word features; when recording starts; a visible recording indicator; whether meeting recorders notify everyone on the call; what happens to false-wake audio.
**Fix:** record only after a clear user action (push to talk). Show a live indicator the whole time. Meeting recorders announce themselves to everyone and ask consent. Discard false-wake audio instead of keeping it.
**Test:** open the feature and do nothing. The mic doesn't start, and the indicator is off.

## L12. Training on user content
**Risk:** Ring paid $5.8M; the FTC said staff could watch customers' private videos and Ring trained algorithms on them without consent. Ring had to delete the data and the models built from it.
**Applies to:** apps that fine-tune, evaluate or build prompt libraries from user content, and any team that browses user files in the database dashboard.
**Look for:** user uploads or chats feeding a fine-tune, eval set or prompt library; whether there's a separate opt-in (not just "product improvement" in the terms); who on the team can open user files, and whether access is logged.
**Fix:** a separate in-app opt-in for training, with a record of who agreed and when. Lock down staff access to user files and log every access.
**Test:** find the opt-in record for one user whose content is in a training set. If there's no record, it shouldn't be there.

## L13. Rights to the content your AI uses
**Risk:** copyright statutory damages: $750 to $30,000 per work, up to $150,000 if willful. Anthropic paid $1.5B (about $3,000 a book) to settle over training on books from shadow libraries.
**Applies to:** RAG pipelines, "chat with any book or document" features, fine-tunes and seed data.
**Look for:** where every document in the index, fine-tune or seed data came from; any downloaded PDFs, scraped sites or datasets with no license recorded.
**Fix:** only load content you have rights to: your own, licensed, public domain, or user uploads with terms saying they have the right. Keep a source list for every document.
**Test:** pick five documents from the index at random. Name the source and license for each.

## L14. Marketing texts (SMS)
**Risk:** TCPA: $500 per text, $1,500 if willful, per message.
**Applies to:** apps that send SMS beyond one-time codes.
**Look for:** Twilio, MessageBird, Vonage or SNS sends; whether marketing texts are separated from transactional ones; consent capture; STOP/HELP handling; send times.
**Fix:** split transactional from marketing SMS. An unchecked consent box for marketing, storing timestamp and IP. Handle STOP and HELP in code. Don't send before 8am or after 9pm in the user's local time.
**Test:** reply STOP to a marketing text. No more marketing texts arrive.

## L15. Marketing email
**Risk:** CAN-SPAM: up to $53,088 per email.
**Applies to:** apps that send newsletters, promos, re-engagement or drip emails.
**Look for:** Resend, SendGrid, Postmark, Mailgun or Nodemailer marketing sends; an unsubscribe link and postal address in the template; opt-out handling; bought lists.
**Fix:** one-click unsubscribe and a real postal address in every marketing email; honest from-name and subject; honor opt-outs within 10 business days; never send to a purchased list.
**Test:** click unsubscribe in a marketing email. You're off the list, and the next campaign skips you.

## L16. User uploads and DMCA
**Risk:** the copyright safe harbor only applies if a designated DMCA agent is registered with the US Copyright Office ($6, ten minutes). Without it, every infringing upload is the app's problem: $750 to $150,000 per work.
**Applies to:** apps where users upload or post images, audio, video, text or files others can see.
**Look for:** a /dmca or copyright page with agent contact; a takedown route or process.
**Fix:** register the agent (user does this at copyright.gov/dmca-directory), publish the contact on a /dmca page, add a takedown process, renew every three years.
**Test:** find the /dmca page and the agent's listing in the Copyright Office directory.

## L17. Accessibility
**Risk:** 3,117 federal website accessibility lawsuits in 2025, up 27%, with typical settlements around $20,000. Firms scan the web and send demand letters. Accessibility overlays don't protect you (accessiBe paid the FTC $1M over overlay claims).
**Applies to:** every app or site with a UI.
**Look for:** images without alt text, missing focus styles, low-contrast text, modals and menus you can't close or reach with a keyboard, form inputs without labels.
**Fix:** alt text on every meaningful image (`alt=""` on decorative ones), visible focus states, 4.5:1 text contrast, keyboard access to every control, labels on every input. Run axe or Lighthouse and fix everything red. Don't buy an overlay.
**Test:** unplug the mouse and complete every main flow with Tab, Enter and Escape. Run Lighthouse accessibility: aim for 90+.
