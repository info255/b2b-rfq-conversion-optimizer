---
name: b2b-rfq-conversion-optimizer
description: Audit, diagnose, and optimize B2B export standalone website inquiry funnels — including RFQ forms, product-page CTAs, floating WhatsApp/email widgets, trust microcopy near forms, thank-you pages, auto-responder emails, and GA4/GTM generate_lead conversion tracking. Make sure to use this skill whenever the user asks to improve B2B website conversion rate, increase inquiries/RFQs, redesign a Contact Us or Request a Quote form, fix low inquiry volume despite traffic, rewrite weak CTA buttons, set up thank-you page redirects, or track B2B leads in GA4/Google Ads — even if they don't explicitly mention "RFQ" or "CRO".
---

# B2B RFQ Conversion Optimizer

A conversion-rate optimization (CRO) workflow built specifically for **B2B export & manufacturing standalone websites** (WordPress / Elementor / WPForms / CF7 / Fluent Forms, Shopify B2B, Webflow, or custom HTML).

Most B2B export sites invest heavily in Google SEO and Ads, earn qualified traffic, and then silently lose 60–80% of buyers at the last mile: bloated 12-field forms, generic "Submit" buttons, missing response-time SLAs, unbranded `@gmail.com` links, broken WhatsApp handoffs, and dead-end "Thanks for your message" alerts with no GA4 `generate_lead` tracking.

This skill turns any B2B landing, product, category, or contact page into a measurable, high-converting inquiry funnel.

## Bundled Resources

Load these only when relevant to the user's request:
- `scripts/audit_rfq_page.py` — Zero-dependency Python 3 diagnostic script. Parses a live URL or local HTML file and scores forms, field friction, CTA microcopy, WhatsApp/email channels, trust/SLA signals, and GA4/GTM tracking.
- `references/rfq-form-benchmarks.md` — B2B form architecture rules: optimal field count, high-intent vs. high-friction fields, single-step vs. two-step quote flows, drawing/BOM upload handling, and spam protection without UX-killing CAPTCHAs.
- `references/cta-and-trust-microcopy.md` — Industry-tested B2B CTA copy formulas (by page type and buyer intent), form-adjacent trust proof, response-time SLA patterns, and WhatsApp/Email pre-filled handoff templates.
- `references/thankyou-and-ga4-tracking.md` — High-converting Thank-You page blueprint, instant auto-responder email template, hidden UTM/page-context capture, and GA4 `generate_lead` + GTM + Google Ads conversion tracking setup.

## Workflow

Follow these 5 phases in order. Skip Phase 1 only if the user is designing a brand-new site from scratch with no live URL or HTML yet.

### Phase 1: Automated Diagnostic Audit

If the user provides a URL or local HTML file, run the bundled audit script first to get objective baseline data before making recommendations:

```bash
python3 scripts/audit_rfq_page.py --url "<TARGET_URL>" --format markdown
```

Or for a local HTML export:

```bash
python3 scripts/audit_rfq_page.py --file "<LOCAL_HTML>" --format markdown
```

Review the scorecard output across 5 dimensions:
1. **Form Friction** — Total fields, required fields, phone/address/fax traps, missing drawing/spec upload, missing hidden UTM/source fields.
2. **CTA Specificity** — Generic buttons (`Submit`, `Send`, `Contact Us`) vs. outcome-oriented B2B CTAs (`Get Wholesale Quote in 24h`, `Request Sample & Spec Sheet`).
3. **Instant Contact Channels** — Branded domain email vs. free webmail (`@gmail.com`/`@qq.com`), WhatsApp link with pre-filled context (`?text=...`) vs. bare number.
4. **Trust & Risk Reversal** — Response SLA, NDA/privacy reassurance, factory/MOQ clarity placed *immediately adjacent* to the form button.
5. **Conversion Tracking** — Presence of GTM, GA4, Google Ads, or ad pixels; whether the form redirects to a dedicated `/thank-you/` URL or relies on fragile AJAX-only messages.

If the URL blocks automated fetching (403/Cloudflare), ask the user to paste the page HTML or form fields and score manually using the same 5 dimensions.

### Phase 2: Funnel & Page-Type Mapping

Do not put the same generic "Contact Us" form everywhere. Match the inquiry mechanism to buyer intent on each page type:

| Page Type | Buyer Mindset | Primary Conversion Mechanism | Secondary Fallback |
| :--- | :--- | :--- | :--- |
| **Product Detail Page** | Evaluating specs, MOQ, unit price, customization | Inline or slide-out **Product-Bound RFQ** (auto-captures product name/SKU + URL) | Download Spec Sheet / WhatsApp with pre-filled SKU |
| **Category / Solution Page** | Comparing models, checking supplier capability | **Guided Quote CTA** ("Tell us your application — get model recommendation") | Catalog download or sticky bottom bar on mobile |
| **OEM / ODM / Custom Page** | Has drawings, BOM, or private-label requirements | **2-Step Project RFQ** with file upload (PDF/STEP/DXF/JPG) + NDA assurance | Schedule 15-min engineering call |
| **Contact Page** | Ready to reach out or verify legitimacy | **Compact 4–5 field RFQ** + direct sales email + WhatsApp + factory address/hours | Map + response SLA |
| **Blog / Buying Guide** | Researching technical specs or supplier selection | **Contextual Mid-Article & End-of-Article CTA** (e.g. "Need a spec comparison sheet?") | Sticky sidebar mini-RFQ |

### Phase 3: Form, CTA & Microcopy Redesign

Read `references/rfq-form-benchmarks.md` and `references/cta-and-trust-microcopy.md` before rewriting.

Deliver concrete, copy-paste-ready assets rather than vague advice:
1. **Exact Field Specification Table** — Field label, input type, required/optional, placeholder text, and why it earns its place. Keep initial visible fields to **4–5 max** (Work Email, Name, Quantity/Requirement, optional Phone/WhatsApp, optional File Upload). Always specify hidden fields (`page_url`, `product_name`, `utm_source`, `utm_medium`, `utm_campaign`, `gclid`).
2. **Rewritten Copy Pack**:
   - Form headline + 1-line subheadline with concrete response SLA (e.g., *"Reply within 12 business hours with MOQ, lead time & FOB pricing"*).
   - Primary CTA button text (specific value + low friction).
   - 3 form-adjacent trust bullets (e.g., *"NDA signed on request"*, *"Direct factory — no trading markup"*, *"Samples ship in 5–7 days"*).
   - Privacy/anti-spam microcopy below the button.
   - Pre-filled WhatsApp URL (`https://wa.me/<number>?text=...`) tailored to the page's product/category.
3. **Platform Implementation Notes** — Tailor field mapping and spam setup (Cloudflare Turnstile / honeypot instead of intrusive reCAPTCHA image puzzles) to the user's stack (WPForms, Contact Form 7, Fluent Forms, Elementor Pro Form, or Shopify).

### Phase 4: Thank-You Page, Auto-Responder & GA4 Tracking

Read `references/thankyou-and-ga4-tracking.md` when designing post-submission flows or analytics.

Never leave a buyer on a bare green `"Thank you for your message"` banner:
1. **Dedicated `/thank-you/` Page** — Set `noindex, nofollow` on `/thank-you/`, confirm receipt with exact next steps, offer immediate value (company profile PDF, factory tour video, or WhatsApp fast-track for urgent orders).
2. **Instant Auto-Responder Email** — Send within 60 seconds from a real sales person's branded email (not `noreply@`), confirming their inquiry details, response timeline, and attaching a lightweight capability brochure link.
3. **Clean Conversion Measurement** — Configure a reliable `generate_lead` event in GA4 + GTM (triggered on verified form submission or `/thank-you/` with deduplication) and pass `value` / `currency` / `form_location` / `product_category` so Google Ads Smart Bidding optimizes for real inquiries, not button clicks.

### Phase 5: Structured Deliverable Output

ALWAYS structure the final optimization report with these exact sections:

```markdown
# B2B RFQ Conversion Optimization Plan — [Site / Page Name]

## 1. Executive Diagnosis & Scorecard
- Overall Score: XX / 100 (if audited)
- Top 3 Conversion Leaks (ranked by inquiry impact)

## 2. Prioritized Action Plan (P0 / P1 / P2)
| Priority | Issue | Why It Costs Inquiries | Concrete Fix | Effort |

## 3. Redesigned RFQ Form Blueprint
- Visible fields table (max 4–5 fields)
- Hidden tracking fields (UTM, page URL, product SKU)
- Anti-spam recommendation

## 4. Ready-to-Use Copy Pack
- Form Header & SLA Subhead
- Primary & Secondary CTA Buttons
- Form-Adjacent Trust Microcopy
- Pre-filled WhatsApp Link

## 5. Post-Submission & Tracking Setup
- Thank-You Page Structure (`/thank-you/`)
- Instant Auto-Responder Email Template
- GA4 `generate_lead` & GTM Event Spec
```

## Guardrails

- **No fabricated claims**: Never invent certifications (ISO 9001, CE, UL), response times ("2 hours"), MOQs, or factory years. Mark unknown business facts with clear placeholders like `[X hours]` or `[MOQ]` and prompt the user to fill them with verified numbers.
- **No spam-prone UX regressions**: Never recommend removing all spam protection; replace high-friction CAPTCHAs with invisible Cloudflare Turnstile + honeypot + time-trap checks.
- **Separate conversion clicks from real leads**: Clicking a `wa.me` or `mailto:` link is a *micro-conversion* (`contact_click`), never equal to a verified form submission (`generate_lead`). Keep them as distinct events in GA4 so ad algorithms are not polluted.
- **Mobile-first B2B reality**: Over 40–55% of initial B2B discovery happens on mobile (trade shows, factory floors, LinkedIn/WhatsApp shares). Always verify single-column form layout, `inputmode="email"` / `tel`, and a non-obtrusive sticky mobile CTA bar.
