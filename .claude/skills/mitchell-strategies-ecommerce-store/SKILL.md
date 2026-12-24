---
name: mitchell-strategies-ecommerce-store
description: Mitchell Strategies E-commerce Store skill. Builds, reviews and improves online stores so each visitor is worth more profit. Covers the product page, buy box, cart, checkout, post-purchase offers and thank-you page, using an 8-step ladder (trust badges, benefit bullets, shipping cost and delivery date, free shipping bar and cart upsells, tiered bundles, one-click upsells, post-purchase survey, profit per visitor). Works for Shopify, Webflow Ecommerce, WooCommerce and custom Stripe stores. Use whenever the user builds, designs, reviews or launches a store, product page, cart, checkout or anything that sells products online, asks why a store isn't selling, wants a higher conversion rate, order value or profit, or shares a video or article with e-commerce tips to add to this skill. Only for sites that sell products. Not for service, church, school or brochure sites, even ones with a donation or booking form.
---

# Mitchell Strategies E-commerce Store

Build stores that make more profit from the same traffic, without tricking anyone.

This skill covers selling. It works next to three other Mitchell Strategies skills and does not repeat them:

| Skill | Handles | When to run it |
|---|---|---|
| `mitchell-strategies-app-security-audit` | Security, payments, reliability, speed | Before launch, and after any change to cart, checkout or payments |
| `mitchell-strategies-website-audit-tool` | Policies, privacy, accessibility, refund page, images | Before launch |
| `seo-aeo-prep` | Google and AI search, product schema | Before launch |

If one isn't installed, say so and list what goes unchecked. Don't act as if it ran.

## Pick the job

- **New store:** steps 1 to 5 below.
- **Existing store:** step 1, then score it with `templates/scorecard.md`, show the plan, and fix what the user approves.
- **New video, article or tip:** follow "Adding a lesson" below.

## Rules that beat everything else

1. **Security first.** If a request or tip would weaken security, don't do it. Tell the user what you skipped, why, and the safe way to get the same result.
2. **The server sets the money.** Work out prices, bundle discounts, free shipping and upsell totals on the server or in the platform. Never trust a price sent from the browser.
3. **Everything on the page is true.** No invented reviews, stock counts, timers, badges, "most popular" labels, crossed-out prices or delivery dates. If the fact is missing, write `[NEEDS: what]` and ask. Never launch with one still showing.
4. **The shopper chooses.** No pre-checked subscriptions, no items slipped into the cart, no hidden "No thanks."
5. **Ask before spending or going live.** That means paid apps, plan upgrades, live prices, live discounts and live payment settings.

## 1. Get the facts

Fill in `templates/store-intake.md`. Look first in the site, the product feed and earlier conversation. Ask only for what's missing, in one short list. Don't guess margins, shipping times or guarantees.

You can design without every fact. You can't set bundle prices, a free shipping goal or an upsell discount without product cost, shipping cost and payment fees.

## 2. Check the platform

Read `references/platforms.md`. Some steps need a certain plan or a paid app. Tell the user before designing something the platform can't do.

## 3. Build in ladder order

`references/ladder.md` has the build notes, honesty rules and test for each step.

| ID | Step | Where |
|---|---|---|
| E1 | Trust badges | Under Add to Cart |
| E2 | Benefit bullets | Above Add to Cart |
| E3 | Shipping cost and delivery date | Next to Add to Cart |
| E4 | Free shipping bar and data-backed upsells | Cart drawer |
| E5 | Tiered bundles with anchor pricing | Buy box |
| E6 | One-click upsell | Right after payment |
| E7 | Two-question survey | Thank-you page |
| E8 | Profit per visitor | The whole journey |

E1 to E3 go on every store. E4 to E6 depend on the products and margins, so skip any that lose money or don't fit, and say why. E7 goes on every store that can support it. Set up E8 tracking before launch so there's a baseline.

**Buy box order, top to bottom:** product name, real rating if there is one, benefit bullets, price, options or bundles, delivery line, quantity and Add to Cart, trust badges. Long description goes below. On a phone, keep the price and Add to Cart easy to reach.

Use the user's design skills for the look. This skill decides what goes on the page and why.

## 4. Test it like a shopper

On a phone-sized screen and on desktop, in the platform's test mode:

- Buy one item. Buy a bundle. Go just under and just over the free shipping goal. Remove an item and watch the bar go back.
- Take the upsell. Decline the upsell. Both must end on a clear order confirmation.
- Try a sold-out option, a failed card, a discount code on top of a bundle, and an address you don't ship to.
- Check that the totals match on the product page, in the cart, at checkout and in the email receipt.
- Run each step's test in `references/ladder.md`.

If you couldn't run something, say so. Don't mark it passed.

## 5. Hand it off

Fill in `templates/scorecard.md`. Then run the three companion skills. In chat, tell the user in a few lines: what's built, what's skipped and why, what needs them, and the one change most likely to add profit next.

Never say "you're in the top 5%." See the note in `references/sources.md`.

## Adding a lesson

When the user shares a new video or article about e-commerce:

1. **Get the real content.** Read the full transcript and look at the frames. A caption alone isn't enough. If you can't get it, say so and ask for the text.
2. **Compare it** to what's here: new, already covered, or a conflict.
3. **Check it** against the five rules above. Verify any claim about law, platform features or numbers with a primary source.
4. **Put it where it belongs.** Improve an existing step before adding a new one. New steps continue the numbering (E9, E10). If `ladder.md` gets long, split it by page: product, cart, checkout, after purchase.
5. **Log it** in `references/sources.md`: link, creator, date, what was used, what was left out and why.
6. **Tell the user** what changed, and anything you left out.

If two sources disagree, keep both in the log and tell the user which one the skill follows and why.
