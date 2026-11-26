# Report Template

Use this structure for every audit so clients get the same format every time. Keep the language plain. The client should understand every line without a glossary.

Save it privately. Never publish it on the site.

---

```markdown
# Website Audit: [Client name]

**Site:** [URL or project]
**Audited:** [date]
**Audited by:** [name / team]
**Mode:** [Code scan + manual review | Manual review only | Live site tools]
**Modules checked:** Core, [Commerce], [Industry: credit union / school / ...]

> This audit lowers risk. It doesn't guarantee legal compliance or prevent lawsuits.
> Items marked "Lawyer" need review by a qualified attorney.

## Summary

[2 to 4 sentences. What we found, what we fixed, and what's left for the client or lawyer.]

| Severity | Found | Fixed | Open |
|---|---|---|---|
| Critical | | | |
| High | | | |
| Medium | | | |
| Low | | | |

**Launch recommendation:** [Ready | Ready after the open Critical/High items are done | Not ready]

## What we fixed

| ID | Fix | Where |
|---|---|---|
| A3 | Wrote alt text for [N] images | [pages] |
| W2 | Converted [N] images to WebP | Site-wide |
| P1 | Created privacy policy page (draft, needs lawyer review) | /privacy.html |

**Before and after**

| Measure | Before | After |
|---|---|---|
| Critical + High findings | | |
| Total image weight | | |
| Lighthouse accessibility (home) | | |
| Lighthouse performance (home, mobile) | | |

## What's still open

[Everything not fixed, in the format below. Each says who owns it and what we already prepared for them.]

## Findings

### Critical

#### [ID] [Short title]
- **Where:** [file:line or URL]
- **Why it matters:** [one plain line]
- **Fix:** [what to do]
- **Owner:** [Build | Client | Lawyer | Specialist]
- **Status:** [Fixed | Drafted | Needs input | Open]

### High
...

### Medium
...

### Low
...

## Third-party tools on the site

| Tool | What it does | Pages | Risk notes | In privacy policy? |
|---|---|---|---|---|

## Documents

| Document | Status | Notes |
|---|---|---|
| Privacy policy | [Exists / Drafted / Missing / Not needed] | |
| Terms of use | | |
| Cookie policy | | |
| Accessibility statement | | |
| Refund / return policy | | |
| Form and SMS consent language | | |

## Questions for the client

1. ...

## Lawyer review packet

Send the attorney:
- [Drafted documents]
- This report

Ask them:
1. Which state, federal, and international privacy laws apply to this business?
2. Does the privacy policy accurately cover [list the tools and data]?
3. [Industry-specific questions, e.g., "Are our rate ads compliant with Reg Z/Reg DD?"]
4. Are our testimonials, claims, and endorsements compliant?
5. Do our terms limit liability as far as allowed?

## Recommended tools

- [Tool]: [why, for this client]

## What we couldn't check

[e.g., live site behavior behind a login, image licenses the client must confirm, screen reader test not yet done]

## Next audit

[Date, or "after [planned change]"]. Re-audit any time a tracking tool, form, payment flow, or new market is added.
```
