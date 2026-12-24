# The ladder: E1 to E8

The steps come from source V1 in `sources.md`. The honesty rules, math and tests were added for this skill.

## E1. Trust badges
**Build:** a row of three short promises right under Add to Cart, each with a simple icon. Example from the video: Lifetime Warranty, Free Shipping, 30-Day Return Guarantee.
- Answer the shopper's real fears: Will it last? What does shipping cost? Can I send it back?
- Link each one to the policy that backs it up.

**Keep it honest:** only promises the store really keeps. Don't use security seals, press logos or certifications the store hasn't earned.
**Test:** every badge matches the written policy, word for word on the terms. "Free Shipping" isn't shown if there's a minimum, unless the badge says so.

## E2. Benefit bullets
**Build:** three to five bullets right above the buy button, in place of a wall of text. Pattern: **bold benefit**, then the feature that makes it true. "**Stays sharp:** 67 layers of Damascus steel."
- Lead with what the buyer gets. One line each on desktop, two at most on a phone.
- Move the long description below the buy box.

**Keep it honest:** health, safety, "best" and "#1" claims need proof. Flag them for the user.
**Test:** read only the bullets. Can a stranger say what it does and why they'd want it?

## E3. Shipping cost and delivery date
**Build:** one line next to Add to Cart with both facts. "Get it by Thu, Dec 31, with free shipping."
- Work the date out from the order cutoff time, handling days, carrier days, weekends and holidays, and the shopper's area if known.
- If you can't be exact, show a range. "Arrives Dec 29 to Jan 2. Shipping is $5.95."
- If shipping depends on the address, say "Shipping from $X" and give an estimate before checkout.

**Keep it honest:** build the date from real shipping history, not hope. In the US, the FTC's Mail, Internet, or Telephone Order Merchandise Rule says a seller needs a reasonable basis for the ship time it promises. If it can't make that time, it has to get the buyer's OK for the delay or refund them.
**Test:** try an order before cutoff, after cutoff, on a Friday night and before a holiday. Is the date still right? Is the shipping cost the same at checkout?

## E4. Free shipping bar and data-backed upsells
**Build:** in the cart drawer.
- **Bar:** "You're $14 away from free shipping," with a progress line that updates right away. At the goal: "You've got free shipping."
- **More rewards (optional):** the video shows a store with more goals after free shipping, like a gift at a higher total. Start with one goal. Add more only if the margin covers them.
- **Upsells:** two or three add-ons that go with what's in the cart, each with a one-tap add button.

**Set the goal:** start a little above the typical order. Use the median, since a few big orders pull the average up. Then check the math: the profit on the extra items must cover the shipping you're giving away. If it doesn't, raise the goal or skip it.

**"Data-backed" means:** pick add-ons from real orders, meaning what people buy together. A new store has no data. Pick by common sense (refill, accessory, matching item), label them "Goes well with," and swap in real data later. Don't write "Frequently bought together" until it's true.

**Test:** add and remove items around the goal, with and without a discount code. The bar, the cart and checkout must agree. The add-ons never include something sold out or already in the cart. The drawer works with a keyboard and closes with Escape.

## E5. Tiered bundles with anchor pricing
**Build:** usually three choices in the buy box. Example: 1, 3 and 5 units.
- Show the total, the price per unit and the savings on each one. The per-unit price is what makes the bigger pack an easy yes.
- Highlight one tier, often the middle one.
- Best for things people use up, wear often or give as gifts. Skip it for one-time buys, like a mattress.

**Check the margin on every tier:** `tier price - product cost - shipping - payment fees - pick and pack`. A bigger pack should make more total profit than a smaller one. If it doesn't, change the price or drop the tier.

**Keep it honest:**
- Compare the bundle to the real one-unit price. A crossed-out price must be one the store really charged for a reasonable time (FTC Guides Against Deceptive Pricing, 16 CFR Part 233).
- "Most Popular" only if sales show it. Before that, use "Best value" if the per-unit price is the lowest, or "Our pick."
- Preselecting a tier can work, but it must be obvious, and the button should show the total. Default to one unit if you're unsure.
- A subscribe-and-save option starts off. Next to it, show the price, how often it bills and how to cancel. Have the user check current subscription law where they sell.

**Test:** do the percentages by hand. Does each tier charge the exact price shown? Does stock drop by the right number of units?

## E6. One-click upsell after checkout
**Build:** one offer between payment and the thank-you page. The first order is already placed, so this can't cost you that sale.
- One product that fits what they just bought. Say why: "Goes with your Barrier Cream. Ships in the same box."
- Show the price, the savings and any extra shipping or tax. Two clear choices: "Add to my order" and "No thanks."
- One offer to start. A chain of offers wears people out.

**Work out the profit:** `take rate x (offer price - product cost - fees - added shipping)`. That's the extra profit on each order.

**Keep it honest and safe:**
- Say plainly that the order is confirmed, and that tapping the button charges the same payment method for the amount shown.
- Charge through the platform or payment processor. Never store or handle card numbers.
- A double tap must charge once. Use an idempotency key on custom builds.
- The server checks the product, price and order. Send an updated receipt.

**Test:** accept, decline, double tap, close the tab and use a card that fails on the second charge. The first order must survive every one of these.

## E7. Post-purchase survey
**Build:** two questions on the thank-you page, below the order confirmation. One tap each.
1. **What made you buy today?** The reviews / It was on sale / The money-back guarantee / I ran out of my old one / Something else
2. **What almost stopped you?** The shipping cost / Not sure it would work / The price / I wanted to compare / Nothing

Change the answers to fit the store. Always leave room for a typed answer.

**Use the answers.** This is the point of the survey:

| They say | Do this |
|---|---|
| Reviews made me buy | Move reviews closer to the buy button |
| Guarantee made me buy | Make it the first badge (E1) |
| Shipping cost almost stopped me | Show it sooner (E3), test the free shipping goal (E4) |
| Not sure it would work | Rewrite the bullets (E2), add proof or a demo |
| Price almost stopped me | Test bundles (E5), explain the value better |

Look at the answers monthly. With only a few, treat them as hints.

**Keep it honest:** it's optional and never blocks the order details. Don't ask for sensitive information. Mention it in the privacy policy.
**Test:** submit it, skip it, reload the page. Do the answers save with the order and product?

## E8. Profit per visitor
**The number:** `profit per visitor = conversion rate x profit per order`

The video's example, with the same 1,000 visitors:

| | Conversion rate | Profit per order | Profit per visitor |
|---|---|---|---|
| Chasing conversion | 4% | $15 | $0.60 |
| Built for profit | 3% | $40 | $1.20 |

Fewer sales, twice the profit. A discount can lift conversion and still lose money.

**Profit per order:** `revenue after discounts and refunds - product cost - shipping - payment fees - pick and pack`. Leave sales tax out. Then compare profit per visitor to what a visitor costs in ads. If a click costs more than it earns, more traffic makes it worse.

**Set up before launch:** track product view, add to cart, checkout started, purchase, upsell shown, upsell accepted and survey answered. Respect cookie consent. Store product cost where reports can use it.

**Improve it:** change one thing at a time. Write down the guess, the change and the result. Judge it on profit per visitor. Also watch refunds and complaints, since a pushy offer can win the sale and lose the customer. Small stores rarely have the traffic for a real A/B test, so compare longer periods and don't claim proof.

**Test:** place one order and work out its profit by hand. Does the report match?
