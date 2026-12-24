# What each platform can do

Checked December 24, 2026. Plans and features change, so check the official docs again before promising anything. Lines marked **(confirm)** come from general knowledge and weren't checked.

E1, E2, E3 and E5 are mostly page design, and work on every platform here. The differences show up in the cart, after payment and on the thank-you page.

## Shopify
- **Information, shipping and payment steps:** custom checkout blocks need Shopify Plus.
- **E6 upsell:** post-purchase extensions work on every plan except Starter. Shopify calls them beta, and a custom one needs access approval from Shopify to run on a live store. An existing upsell app may be quicker. Check its cost and which payment methods it supports.
- **E7 survey:** thank-you and order status page blocks work on every plan except Starter. Shopify has a guide to building a survey there.
- **E4 and E5:** the theme shows them, but the discount must be a real Shopify discount or app, not just text on the page. **(confirm)** the best method for the theme in use.
- Docs: https://shopify.dev/docs/apps/build/checkout/technologies

## Webflow Ecommerce
- The cart, checkout and order confirmation pages can be styled in Webflow.
- **E6:** Webflow's app listings include Flow Phantom Upsells, for post-purchase and cart offers. It isn't tested here. No built-in version was found.
- **E4, E5 and E7:** plan on custom code or an app. **(confirm)** A free shipping bar in custom code must match the shipping rules set in Webflow.
- If the store depends on E4 to E6, talk with the user about Shopify before building.
- Docs: https://help.webflow.com/hc/en-us/articles/33961364474643

## WooCommerce
- **(confirm)** Most steps are possible with plugins or custom code. One-click upsells usually need a paid plugin and a payment gateway that supports them.
- Every plugin is more to update and secure. Use few, from active makers.

## Custom site with Stripe
- Any step can be built, and all of it is yours to secure and maintain.
- **E6:** Stripe can save a payment method during the first payment so it can be charged again. Get the buyer's clear consent, and check Stripe's current rules on saved cards first. Some cards will still ask the buyer to approve the second charge, so handle that.
- Mark orders paid from a verified Stripe webhook, not from the thank-you page loading.
- Run `mitchell-strategies-app-security-audit` before launch. For a custom checkout, this isn't optional.
- Docs: https://docs.stripe.com/payments/checkout/save-during-payment

## No platform picked yet
For a store that sells physical products and wants the whole ladder, start by looking at Shopify. Most of the ladder is already supported there. Give the reason and the monthly cost, and let the user decide.
