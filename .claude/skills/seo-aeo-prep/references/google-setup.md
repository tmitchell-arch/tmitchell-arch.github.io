# Account setup hand-off

These need the owner's login. Fill in the client's details and give this to them, or do it on a call with them sharing screen. Set up every account under the CLIENT's Google account and add the agency as a user. Never own client accounts yourself.

## 1. Google Search Console
Shows how Google sees the site: what's indexed, what people search to find it, errors.
1. Go to search.google.com/search-console, click Add property.
2. Pick **Domain** and enter `{{domain}}` (covers www, non-www, http, https).
3. Copy the TXT record. Add it at the domain registrar's DNS ({{registrar}}). Click Verify. DNS can take up to an hour.
   - Can't reach DNS? Use a **URL prefix** property and the HTML tag method instead. Send the `<meta name="google-site-verification">` tag to the agency to install.
4. Sitemaps > submit `https://{{domain}}/sitemap.xml`.
5. URL Inspection > paste the home page > Request indexing. Repeat for top service pages.
6. Settings > Users and permissions > add the agency email as Full.
7. Check back in a week: Pages report for errors, Performance for queries.

## 2. Google Analytics 4
Shows who visits and what they do.
1. analytics.google.com > Admin > Create > Account, then Property (`{{business_name}}`), set time zone and currency.
2. Data streams > Web > enter the URL. Copy the Measurement ID (`G-XXXXXXX`). Send it to the agency.
3. Agency installs the tag (Webflow: Site settings > Apps & integrations > Google Analytics; static: gtag snippet in `<head>`).
4. Enhanced measurement: leave on (scrolls, outbound clicks, form interactions).
5. Admin > Events: mark `generate_lead` or form submit, phone clicks and email clicks as **key events**.
6. Admin > Product links > Search Console > link the property from step 1.
7. Admin > Property access management > add the agency as Editor.
8. If they get EU/UK traffic, add a consent banner with Consent Mode v2.

## 3. Google Business Profile
Drives the map pack and local AI answers. Only for businesses with a location or a service area they visit.
1. business.google.com > Add business. Search first in case a profile already exists; if so, request access instead of making a duplicate.
2. Name: the real business name only. No keywords stuffed in (Google suspends for this).
3. Primary category: the most specific one that fits ({{primary_category}}). Add a few secondary.
4. Address or service area. Hide the address if they work from home.
5. Phone and website, exactly matching the site footer.
6. Verify. Usually a video recording of the location, signage and proof of management. Follow the prompts.
7. Fill everything: hours, holiday hours, description (750 chars, lead with what they do and where), services with descriptions, products, attributes, opening date.
8. Photos: logo, cover, exterior, interior, team, work samples. Add new ones monthly.
9. Turn on messaging if someone will answer.
10. Ask happy customers for reviews with the review link. Reply to every review.
11. Post an update every week or two (offer, event, news).
12. Add the agency as a Manager.
13. Copy the profile URL into the site's schema `sameAs`.

## 4. Bing Webmaster Tools
Feeds Bing, Copilot and ChatGPT search. Takes five minutes.
1. bing.com/webmasters > sign in > Import from Google Search Console. Done.
2. Confirm the sitemap is listed.
3. Optional: turn on IndexNow so new pages get picked up fast (Webflow and many hosts support it).

## 5. Other listings (one afternoon)
Same name, address, phone, description, logo on each: Apple Business Connect, Bing Places (imports from GBP), Facebook page, LinkedIn company page, Yelp, BBB, plus two or three industry directories.
