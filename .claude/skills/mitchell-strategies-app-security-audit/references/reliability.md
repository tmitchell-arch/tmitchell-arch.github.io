# Reliability: R1 to R11

Things that break real apps on real phones and networks, even when every feature "works" on the builder's laptop and Wi-Fi. Run these for any app with users and network calls. Mark N/A for a static site with no API calls.

Most bugs here aren't in a single line of code. They're missing states: no loading state, no error state, no retry, no timeout. So read every screen that loads data or submits something, not just the API code.

**How to test without a phone:** Chrome DevTools → Network → throttling (Slow 3G, Offline) and "Block request URL". In Playwright: `context.setOffline(true)`, `page.route(url, r => r.abort())`, or `page.route(url, async r => { await new Promise(x => setTimeout(x, 30000)); r.continue(); })`. On a real phone, test on cellular data and in airplane mode too.

Source: Arshan Adili (@arshan.adili), "Make sure these don't break your app".

---

## R1. Switching from Wi-Fi to data (or going offline)
**What breaks:** a request in flight dies mid-switch. The app shows a spinner forever, loses what the user typed, or logs them out.
**Look for:** what happens when a request fails with a network error. Is there an offline banner? Is form input kept? Do in-flight uploads resume or clearly fail?
**Fix:** catch network errors everywhere data loads or saves. Keep unsaved input (state or local storage) and let the user retry. Never put passwords, card numbers, tokens or sensitive personal data in local storage, and clear saved drafts on logout. Show an offline banner (`navigator.onLine` plus failed requests). Retry idempotent reads automatically with backoff; never auto-retry payments.
**Test:** start a save, then switch to Offline in DevTools. The app tells you, keeps your input, and the save works when you go back online.

## R2. Slow network (3G)
**What breaks:** blank screens for 10+ seconds, buttons that look dead, users tapping three times.
**Look for:** loading states on every screen and button; huge bundles or images on first load; requests that run one after another instead of in parallel.
**Fix:** skeletons or spinners on every data load; buttons show "Saving…" and disable while pending; compress and lazy-load images; split big bundles.
**Test:** DevTools → Slow 3G, hard refresh, use the main flow. Every wait shows feedback, and nothing is double-submitted.

## R3. The network blocks your API (hotel or office Wi-Fi)
**What breaks:** captive portals and firewalls block your API or a third-party domain (Supabase, a CDN, an AI provider). The app fails silently or shows a cryptic error.
**Look for:** errors from blocked or failed requests surfacing as blank screens; the whole app depending on a single third-party domain to render at all.
**Fix:** a clear "Can't reach the server. Check your connection" message with a retry button. Non-critical third parties (analytics, chat widgets, fonts) must never block the page from loading.
**Test:** DevTools → Network → block the API domain, then reload and use the app. You get a clear message and a retry, not a blank page.

## R4. Your API takes 30 seconds
**What breaks:** no timeout, so the user waits forever; or the request times out on the host (Vercel/Netlify function limits) and the UI never finds out.
**Look for:** server and client `fetch`/`axios` calls to your API and third parties with no timeout; long jobs (AI, file processing, exports) done inside a single request.
**Fix:** set timeouts (`AbortSignal.timeout(15000)`, axios `timeout`) and show a message when one hits. Move long work to a background job with status polling or streaming. Let the user cancel.
**Test:** delay one API route by 30 seconds (Playwright route delay or a temporary sleep). The UI shows progress, then a clear timeout message, and can retry.

## R5. Your AI provider goes down
**What breaks:** OpenAI/Anthropic/etc. returns 500, 429 or times out. The feature hangs, shows raw errors, or still charges the user a credit.
**Look for:** every LLM call: is there a timeout, error handling, a user-facing message? Is the user's credit or usage only counted after a successful response?
**Fix:** timeout plus retry with backoff on 429/5xx (a couple of tries, not forever). Friendly "AI is busy, try again" message. Count usage only on success, or refund on failure. Consider a fallback model. Watch the provider's status page.
**Test:** point the AI key at an invalid value or block the provider's domain in a dev build. The feature fails gracefully and no credit is used.

## R6. The same request hits twice
**What breaks:** double taps, retries on flaky networks, or a webhook delivered twice create duplicate orders, charges, posts or emails.
**Look for:** create/submit/pay endpoints with no idempotency; buttons that stay enabled while submitting; webhook handlers that don't check whether an event was already processed.
**Fix:** disable the button while pending. Send an idempotency key from the client and store it with a unique constraint. Pass `idempotencyKey` to Stripe calls. Record processed webhook event IDs and skip repeats. (Related: check 10, race conditions.)
**Test:** fire the same submit twice quickly (double-click, or two identical curls with the same key). Exactly one record is created. Replay a Stripe webhook event: nothing happens twice.

## R7. Login expires mid-session
**What breaks:** the token expires while the user is writing something. The next save fails, the user is dumped at the login page, and their work is gone.
**Look for:** token refresh (Supabase `autoRefreshToken`, NextAuth session refresh, custom refresh logic); what happens to a 401 on save.
**Fix:** refresh tokens in the background (keep refresh tokens in HttpOnly cookies or the auth library's secure storage, not local storage). Don't "fix" this by making sessions last longer or never expire. On a 401, keep the unsaved input, prompt to sign in (modal or redirect with a return URL), then retry the save.
**Test:** shorten the session lifetime in dev (or delete the session cookie), then save. You're asked to sign in, come back to the same place, and your input is still there.

## R8. The image never loads
**What breaks:** a broken image icon, layout jumps, or a blank card when an image 404s, loads slowly, or is blocked.
**Look for:** `<img>` without width/height (layout shift), without alt text, without a fallback for errors; user avatars and uploaded images with no placeholder.
**Fix:** set dimensions or aspect ratio, add alt text, show a placeholder or initials on error (`onError`), lazy-load below the fold. Framework image components (`next/image`) handle most of this.
**Test:** block the image domain in DevTools. Every screen still looks intentional, with placeholders and no layout jumps.

## R9. The server says error and the app shows nothing
**What breaks:** a 500 or bad JSON leaves a blank screen, an endless spinner, or a white page from a crashed React tree.
**Look for:** `fetch` results used without checking `res.ok`; no error state in data-loading components; no error boundary (`error.tsx` in Next.js, `ErrorBoundary` in React); empty lists with no empty state.
**Fix:** every data screen has three states: loading, error (with retry), and empty. Add a top-level error boundary that shows a friendly page and reports the error. Check `res.ok` before parsing.
**Test:** make one API route return 500 and another return an empty list. You see a friendly error with retry, and a real empty state, never a blank page.

## R10. A notification or link to something that was deleted
**What breaks:** a push notification, email link or bookmark opens an item that no longer exists, and the app crashes or shows a broken screen.
**Look for:** detail pages and deep-link handlers that assume the record exists; notifications not cleaned up when their item is deleted.
**Fix:** handle "not found" on every detail page with a friendly message and a way back. Cancel or ignore notifications for deleted items. Check permission too: a link to something the user lost access to shows the same not-found page (see check 4).
**Test:** create an item, copy its link (or trigger its notification), delete it, then open the link. You see a clean "this no longer exists" page.

## R11. Losing signal right after paying
**What breaks:** the payment goes through, but the phone drops before the success page loads. The order never gets created, or the user pays again because they think it failed.
**Look for:** orders created on the success-page redirect instead of from the payment webhook; no way for the user to see their order status after reconnecting.
**Fix:** the signed payment webhook creates the order (see check 5). The app looks up order status on load and shows "payment received" even if the success page never loaded. Use idempotency keys so a retry can't double-charge (R6). Send a receipt email.
**Test:** in Stripe test mode, pay, then go Offline before the redirect lands. Reopen the app: the order exists and shows as paid, and paying again isn't offered.
