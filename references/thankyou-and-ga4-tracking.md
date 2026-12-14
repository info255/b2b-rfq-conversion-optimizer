# Thank-You Page, Auto-Responder & GA4 Lead Tracking Guide

Use this reference when building post-submission experiences and reliable conversion tracking for B2B export websites.

## 1. Dedicated Thank-You Page Blueprint (`/thank-you/`)

Never rely solely on a tiny green inline text `"Your message has been sent"`. Redirecting verified form submissions to a dedicated `/thank-you/` page delivers three major advantages:
1. Gives the buyer clear visual confirmation that their RFQ was received.
2. Keeps high-intent buyers engaged with downloadable proof while they wait.
3. Provides a clean, cross-plugin-compatible conversion verification target (when paired with proper deduplication).

### Technical SEO Rules for `/thank-you/`
- Add `<meta name="robots" content="noindex, nofollow">` (or set `Noindex` in Rank Math / Yoast).
- Exclude `/thank-you/` from XML sitemaps so Google never indexes it and organic visitors never inflate conversion counts.

### Recommended 4-Block Layout
1. **Confirmation + Exact SLA**:
   - Headline: `Quote Request Received — Thank You!`
   - Body: `Our export team has received your inquiry. Expect a detailed reply with pricing, MOQ, and lead time within [12/24] business hours.`
   - Tip: Remind them to check their Spam/Promotions folder for emails from `@yourdomain.com`.
2. **Urgent Order Fast-Track**:
   - *"Need an urgent quote today?"* -> Button: `Chat on WhatsApp Now` (with pre-filled message) + Direct Sales Email.
3. **Immediate Trust Asset (Download / Watch)**:
   - Offer 1 high-value asset without another form gate: `Download 2026 Factory Capability & Catalog (PDF)` or a 60-second factory tour video.
4. **Helpful Next Links**:
   - Link to top product categories, OEM/ODM process page, or verified case studies.

## 2. Instant Auto-Responder Email Template

Configure your form plugin (WPForms / Fluent Forms / Elementor / HubSpot) to send an instant confirmation within 60 seconds. Use a real branded sender (`Sales Team <sales@yourdomain.com>`), never `wordpress@` or `noreply@`.

```text
Subject: We received your inquiry — [Brand Name] Export Team

Hi {name},

Thank you for contacting [Brand Name]. We have received your inquiry submitted from:
{page_url}

What happens next:
1. Our export specialist is reviewing your requirements right now.
2. You will receive a tailored quotation (FOB/CIF pricing, MOQ, and production lead time) within [12/24] business hours.

Need faster support or want to send drawings/photos directly?
- Reply directly to this email with your attachments
- WhatsApp: +[CountryCode] [Number]

While you wait, here is our latest factory overview & product catalog:
[Link to Catalog PDF]

Best regards,
[Sales Manager Name]
Export Sales | [Brand Name]
[Website URL]
```

## 3. GA4 `generate_lead` & GTM Tracking Architecture

### Event Taxonomy (Never Mix Micro-Conversions with Real Leads)

| User Action | GA4 Event Name | Mark as Key Event (Conversion)? | Recommended Parameters |
| :--- | :--- | :--- | :--- |
| Verified RFQ form submit | `generate_lead` | **Yes (Primary)** | `form_id`, `form_location`, `page_path`, `product_category`, `currency`, `value` |
| WhatsApp button click | `contact_whatsapp_click` | Optional (Secondary only) | `click_location`, `page_path` |
| Email (`mailto:`) click | `contact_email_click` | Optional (Secondary only) | `click_location`, `page_path` |
| Catalog / Spec PDF download | `file_download` | Secondary | `file_name`, `page_path` |

> **Why separate them?** If you mark `wa.me` clicks as your primary Google Ads conversion, Google's Smart Bidding will chase cheap mobile accidental taps instead of real buyers who complete an RFQ form.

### Recommended `dataLayer` Push on Form Success

Fire this event **only inside the form's verified success callback** (e.g., WPForms `wpformsAjaxSubmitSuccess`, CF7 `wpcf7mailsent`, Fluent Forms `fluentform_submission_success`, Elementor `submit_success`) — never on raw submit button clicks:

```javascript
window.dataLayer = window.dataLayer || [];
window.dataLayer.push({
  event: 'generate_lead',
  form_id: 'product_rfq_main',
  form_location: 'product_page_inline',
  product_category: document.title,
  currency: 'USD',
  value: 50 // Proxy lead value based on avg deal size * close rate
});
```

### Verification Checklist (Before Declaring Tracking Done)
1. Test in **GTM Preview (Tag Assistant)** and **GA4 DebugView**.
2. Confirm an **invalid/empty form submit** does NOT fire `generate_lead`.
3. Confirm a **valid form submit** fires `generate_lead` **exactly once** (no double-firing from both AJAX listener and `/thank-you/` pageview).
4. Confirm the inquiry email actually lands in the sales inbox (verify SPF, DKIM, DMARC, and WordPress SMTP plugin like WP Mail SMTP / FluentSMTP).
