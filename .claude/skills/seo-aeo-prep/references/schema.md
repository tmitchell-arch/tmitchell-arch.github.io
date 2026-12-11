# JSON-LD templates

Paste inside `<head>` as `<script type="application/ld+json">...</script>`. Replace every `{{...}}`. Delete any property you can't fill with a real fact. Use one `@graph` per page so the pieces link by `@id`.

Validate: search.google.com/test/rich-results and validator.schema.org.

## Home page

Use `ProfessionalService` (agencies, consultants), `LocalBusiness` or a more specific type (`Church`, `School`, `CreditUnion`, `Dentist`, `Restaurant`...) when it fits. Use plain `Organization` for national or online-only businesses.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "ProfessionalService",
      "@id": "https://{{domain}}/#organization",
      "name": "{{business_name}}",
      "alternateName": "{{short_name}}",
      "url": "https://{{domain}}/",
      "logo": "https://{{domain}}/{{logo_path}}",
      "image": "https://{{domain}}/{{og_image_path}}",
      "description": "{{one_sentence_what_and_who}}",
      "slogan": "{{tagline}}",
      "foundingDate": "{{year}}",
      "founder": { "@type": "Person", "@id": "https://{{domain}}/#founder", "name": "{{founder_name}}", "jobTitle": "{{title}}" },
      "telephone": "{{+1-555-555-5555}}",
      "email": "{{email}}",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "{{street}}",
        "addressLocality": "{{city}}",
        "addressRegion": "{{state}}",
        "postalCode": "{{zip}}",
        "addressCountry": "US"
      },
      "areaServed": [{ "@type": "City", "name": "{{city}}" }, { "@type": "Country", "name": "United States" }],
      "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
        "opens": "09:00", "closes": "17:00"
      }],
      "knowsAbout": ["{{topic_1}}", "{{topic_2}}", "{{topic_3}}"],
      "sameAs": [
        "{{google_business_profile_url}}",
        "{{linkedin_url}}",
        "{{facebook_url}}",
        "{{instagram_url}}",
        "{{youtube_url}}"
      ]
    },
    {
      "@type": "WebSite",
      "@id": "https://{{domain}}/#website",
      "url": "https://{{domain}}/",
      "name": "{{business_name}}",
      "publisher": { "@id": "https://{{domain}}/#organization" }
    }
  ]
}
```

Service-area business with no public address: drop `streetAddress` and `postalCode`, keep city, region, country, and list `areaServed`.

## Service page

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Service",
      "@id": "https://{{domain}}/services/{{slug}}#service",
      "name": "{{service_name}}",
      "serviceType": "{{service_type}}",
      "description": "{{two_sentences}}",
      "provider": { "@id": "https://{{domain}}/#organization" },
      "areaServed": { "@type": "Country", "name": "United States" },
      "url": "https://{{domain}}/services/{{slug}}"
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://{{domain}}/" },
        { "@type": "ListItem", "position": 2, "name": "Services", "item": "https://{{domain}}/services" },
        { "@type": "ListItem", "position": 3, "name": "{{service_name}}", "item": "https://{{domain}}/services/{{slug}}" }
      ]
    }
  ]
}
```

## FAQ block (any page with visible Q&A)

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "{{question exactly as shown on the page}}",
      "acceptedAnswer": { "@type": "Answer", "text": "{{answer exactly as shown}}" }
    }
  ]
}
```

## About page (person behind the business)

```json
{
  "@context": "https://schema.org",
  "@type": "Person",
  "@id": "https://{{domain}}/#founder",
  "name": "{{name}}",
  "jobTitle": "{{title}}",
  "worksFor": { "@id": "https://{{domain}}/#organization" },
  "image": "https://{{domain}}/{{headshot}}",
  "description": "{{bio_one_sentence}}",
  "alumniOf": "{{school}}",
  "sameAs": ["{{linkedin}}", "{{podcast_or_youtube}}"]
}
```

## Blog post / article

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "{{title under 110 chars}}",
  "description": "{{meta description}}",
  "image": "https://{{domain}}/{{image}}",
  "datePublished": "{{2026-01-15}}",
  "dateModified": "{{2026-02-01}}",
  "author": { "@type": "Person", "@id": "https://{{domain}}/#founder", "name": "{{author}}" },
  "publisher": { "@id": "https://{{domain}}/#organization" },
  "mainEntityOfPage": "https://{{domain}}/{{slug}}"
}
```

## Others worth knowing
- `Event` for church services, conferences, classes (shows in event search).
- `VideoObject` for embedded videos and podcast episodes.
- `Review` / `AggregateRating` only for real reviews shown on the page. Never self-serving reviews of your own business on your own home page; Google ignores or penalizes it.
- `Course` for masterclasses.
- `Product` with `Offer` for anything sold with a price.
