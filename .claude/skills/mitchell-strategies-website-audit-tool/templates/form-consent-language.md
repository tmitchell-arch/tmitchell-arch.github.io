# Form and Consent Language

Drop-in wording for forms. Adjust the bracketed parts. Have a lawyer review the SMS language for any client running a text program.

Rules for every form:
- Marketing checkboxes start **unchecked**.
- Marketing consent is **never required** to submit the form.
- Keep the privacy link right next to the submit button.
- Collect only the fields you actually use.

---

## Contact form

Place under the form, above or beside the submit button:

```html
<p class="form-note">
  We'll use your information to respond to your message.
  See our <a href="/privacy">Privacy Policy</a>.
</p>
```

## Newsletter opt-in on another form

```html
<label>
  <input type="checkbox" name="newsletter_opt_in" value="yes">
  Send me [monthly] emails about [news, events, offers]. Unsubscribe anytime.
</label>
```

## Newsletter-only signup

```html
<p class="form-note">
  By subscribing, you agree to get [monthly] emails from [BUSINESS NAME].
  Unsubscribe anytime. See our <a href="/privacy">Privacy Policy</a>.
</p>
```

## SMS opt-in (TCPA)

Use a separate, unchecked checkbox. Never bundle it with other consent. Don't require it to buy.

```html
<label>
  <input type="checkbox" name="sms_opt_in" value="yes">
  Yes, text me [appointment reminders / offers / updates] from [BUSINESS NAME]
  at the number above. Up to [4] msgs/month. Msg &amp; data rates may apply.
  Reply STOP to cancel, HELP for help. Consent is not a condition of purchase.
  See our <a href="/sms-terms">SMS Terms</a> and <a href="/privacy">Privacy Policy</a>.
</label>
```

Also needed for SMS:
- A separate SMS terms page or section with the program name, frequency, cost note, STOP/HELP, and support contact
- 10DLC registration through the texting provider
- A confirmation text after signup
- Records of when and how each person consented (the provider usually stores this)

## Sensitive information warning

For general contact forms, especially health, finance, legal, and school sites:

```html
<p class="form-note">
  Please don't include [medical details, account numbers, Social Security numbers,
  or student records] in this form.
</p>
```

## Donation form

```html
<p class="form-note">
  [ORGANIZATION] is a 501(c)(3) nonprofit (EIN [XX-XXXXXXX]). Contributions are
  tax-deductible to the extent allowed by law. [STATE DISCLOSURE LANGUAGE IF REQUIRED]
</p>
```

## Accessible form pattern

Every field needs a real label. Placeholder text isn't a label.

```html
<label for="email">Email <span aria-hidden="true">*</span><span class="visually-hidden">(required)</span></label>
<input id="email" name="email" type="email" autocomplete="email" required>
```
