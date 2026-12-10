# Lawyer Questions

Questions to bring to the client's attorney before launch. `scripts/build_report.py` picks the ones that apply to each site and puts them in the report's lawyer review packet. You can also pick them by hand.

How it works: each question starts with its triggers in brackets. A question is included when any of its triggers matches the site. `always` is always included. The script reads this file, so keep the format: `- [trigger, trigger] Question text`.

Triggers come from the scan (tools found, forms, findings) and from options passed to the report builder (`--sms`, `--subscriptions`, `--kids`, `--accounts`, `--user-content`, `--eu`, `--canada`, `--email-marketing`).

Tips for the meeting:
- Fix what the audit finds first, so you're paying the lawyer for judgment calls, not for things AI could catch.
- Book the review before launch, not after.
- Send the drafted policies and the audit report ahead of time.
- Ask for a flat fee for the review if possible.
- Get the answers in writing. Update the policies and the audit record to match.

---

## Which laws apply

- [always] Based on where the business is located, where its customers are, and its revenue, which state privacy laws apply to this site? Do any of them require a "Do Not Sell or Share" link, honoring Global Privacy Control, or a privacy notice at the point of collection?
- [always] Is there anything about this business's industry or licenses that creates extra website rules we haven't covered?
- [eu] The site targets visitors in the EU or UK. What's our lawful basis for each kind of data, do we need an EU/UK representative, and are our cookie consent and data transfer setups adequate?
- [canada] The site targets Canadians. What do PIPEDA, CASL, and Quebec's Law 25 require from us?

## Privacy policy

- [always] Does the drafted privacy policy accurately describe what the site collects, why, who it's shared with, and how long it's kept? What's missing?
- [sells, always] Does the drafted privacy policy and terms match how we actually sell, including what's in our client contracts?
- [always] Does the policy give people the rights the applicable laws require (access, delete, correct, opt out), with a workable way to make a request?
- [forms] Our forms send submissions to the tools listed in the report. Do we need data processing agreements with those vendors?
- [sensitive-data] The site collects or could receive sensitive information (health, financial, student, or ID numbers). What safeguards, notices, or consents are legally required, and should we stop collecting it on the website?

## Tracking, cookies, and pixels

- [tracking] The report lists every analytics and tracking tool on the site. Does using them count as "selling" or "sharing" personal information under any state law that applies to us?
- [tracking] Is our cookie consent setup enough for our audience, or do we need opt-in before any tracking loads?
- [ad-pixel] We use advertising pixels. On which pages, if any, is that a legal risk? Should they be removed from any pages, or moved to a server-side setup?
- [session-replay] We use a session recording tool. Given the wave of wiretap (CIPA) lawsuits, should we keep it? If we do, what disclosure and consent do we need?
- [chat] We use a chat widget that may record conversations. What notice or consent do we need before a chat starts?
- [video] We embed videos. Does any tracking on pages with video create risk under the Video Privacy Protection Act?

## Accessibility

- [always] Which accessibility standard should we commit to (we recommend WCAG 2.2 AA), and should we put that commitment in writing?
- [always] We aim for WCAG 2.2 AA and published an accessibility statement. Is the statement's wording appropriate, and does it help our position if we receive a demand letter?
- [always] If we get an ADA demand letter, what should we do first, and who should handle it?
- [industry:public-school, industry:government] Does the DOJ's ADA Title II web rule apply to us, which deadline applies, and does it cover our PDFs, videos, and third-party tools?
- [eu, sells] Does the European Accessibility Act apply to our online sales to EU customers?

## Terms and liability

- [always] Is the drafted Terms of Use enforceable as written in our state? Should we add arbitration, a class action waiver, or a different liability limit?
- [accounts, user-content] Our site has user accounts or user-posted content. What terms, moderation rules, and DMCA steps do we need?
- [user-content] Should we register a DMCA agent with the US Copyright Office?

## Selling, refunds, and subscriptions

- [sells] Is the refund policy clear and legally sufficient in every state we sell to? Does any state require specific refund wording or posting?
- [sells] Do we need separate terms of sale, and what should they cover (shipping, warranties, disputes, limits of liability)?
- [sells] Are our prices, fees, and billing terms shown clearly enough and close enough to the price, including all-in pricing rules like California's?
- [sells] Do our discounts, sales, and free trials follow the rules where we sell (reference prices, trial-to-paid conversion, disclosures)?
- [subscriptions] Do our auto-renewal terms, consent checkbox, confirmation email, and cancellation process meet state automatic renewal laws?
- [donations] Does our donation page need state charitable solicitation disclosures? Is our tax-deductibility wording accurate?

## Forms, email, and text messages

- [forms] Is the consent wording on our forms enough for how we actually use the data? Should any consent be separate or more explicit?
- [forms] Can we add people who use the contact form to our email list, or do they need to opt in separately?
- [forms] What record do we need to keep that someone agreed (time, page, wording shown), and for how long?
- [forms] Our newsletter, discount, and popup sign-ups collect emails. Is the consent on each one enough?
- [sms] We collect phone numbers and may send texts. Does our SMS consent language meet the TCPA and carrier rules? What records of consent should we keep?
- [email-marketing] Do our email signup and newsletters meet CAN-SPAM, and CASL if we have Canadian subscribers?

## Children and students

- [kids] Could the site attract children under 13 or collect their information? What does COPPA require of us?
- [industry:school, industry:public-school] Do our use of student names, photos, and work on the site comply with FERPA and our directory information policy? Do we have the releases we need?
- [industry:school] As a private school, how should we publish our nondiscriminatory admissions policy?

## Claims, reviews, and content

- [testimonials] Are our testimonials and reviews compliant with the FTC's rules on reviews and endorsements? What written permissions should we keep on file?
- [testimonials] Do we need to disclose reviews from employees, friends, family, or people who got a discount, gift, or payment?
- [claims] The report lists claims that need support. Can we keep any of these as written? What counts as proof, and what should we keep on file?
- [always] Do we have the rights to use every image, font, logo, and video on the site? Which licenses should we keep on file?
- [always] Who owns the copy and images made with AI tools, and can we protect them? Does any AI tool's terms limit how we use what it made?
- [always] Is our business name and logo clear of trademark conflicts? Should we register a trademark?
- [always] Should client, partner, or award logos on the site have written permission?

## Industry-specific

- [industry:finance] Do our rate and product pages meet Reg Z (Truth in Lending), Reg DD (Truth in Savings), and fair lending advertising rules? Are our NCUA or FDIC and Equal Housing statements placed and worded correctly, including any digital-channel requirements?
- [industry:finance] Is our GLBA privacy notice current, and how should the website privacy policy relate to it?
- [industry:health] Are we a HIPAA covered entity or business associate? If so, which website tools need a BAA, and are any tracking tools on patient-facing pages a problem?
- [industry:health] Do state consumer health data laws, like Washington's My Health My Data Act, apply to us?
- [industry:health] Are any health claims on the site a problem without more substantiation?
- [industry:nonprofit, industry:church] Are we registered for charitable solicitation in the states where we ask for donations online?
- [industry:church] Do we have the right licenses to stream or post worship music and video?
- [industry:government] Do public records or retention laws apply to what people submit through the website?

## Records and response

- [always] What should we keep on file to show we made a good-faith effort (this audit report, image licenses, testimonial permissions, consent records)? For how long?
- [always] If we receive a privacy complaint, a demand letter, or a regulator inquiry about the website, who do we call, and what should we not do?
- [always] How often should we have the policies reviewed again?
- [always] Is there anything else on the site, or in how we run it, that puts us at risk?
