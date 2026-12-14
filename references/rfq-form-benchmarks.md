# B2B RFQ Form Benchmarks & Architecture Rules

Use this reference when auditing or redesigning inquiry forms on B2B export websites.

## 1. Field Count & Friction Benchmarks

Every extra required field lowers B2B form completion rate by roughly 5–12%, especially on mobile. Distinguish between **information needed to start a conversation** (collect now) and **information needed to issue a formal PI** (collect on reply or step 2).

| Field | Status | Rationale |
| :--- | :--- | :--- |
| **Work Email** | Required (Always) | Primary B2B communication channel; use `type="email"` and placeholder `name@company.com` to nudge work emails without blocking legitimate small buyers. |
| **Name** | Required (Single field) | Never split into First Name + Last Name on an initial RFQ. One "Your Name" field removes 1 unnecessary tap. |
| **Message / Project Requirements** | Required (Textarea) | Use a guiding placeholder: *"Tell us your target model, estimated quantity, customization needs, or destination port..."* |
| **Quantity / Order Volume** | Optional or Quick Select | Great for buyer qualification (e.g., dropdown: `Sample / <100 pcs`, `100–500 pcs`, `500–2,000 pcs`, `2,000+ pcs / Container`). Keep optional if it risks scaring off early-stage engineers. |
| **Phone / WhatsApp** | **Optional** | Making phone required is the #1 abandonment trigger for Western/EU B2B buyers who fear cold calls. Label it `"WhatsApp / Phone (Optional — for faster quote)"`. |
| **Company Name / Country** | Optional (or infer from email/IP) | Useful for territory routing, but never make street address, ZIP code, or fax required. |
| **File Upload (Drawing / BOM / Spec)** | Optional (Essential for OEM/ODM) | Allow `.pdf, .jpg, .png, .xlsx, .csv, .step, .stp, .dxf, .dwg, .zip` (max 10–25 MB). Mention *"NDA available upon request"* right beside the uploader. |

### High-Friction Fields to Remove Immediately
- Fax number
- Full street address / city / postal code on an initial quote form
- Annual revenue / employee count (belongs in enterprise SaaS, not factory RFQs)
- "How did you hear about us?" (replace with hidden UTM + Referrer fields)
- Re-type Email confirmation field
- Mandatory "I have read our 2,000-word Terms" checkbox (use passive notice: *"By submitting, you agree to our Privacy Policy. We never share your data."*)

## 2. Single-Step vs. Two-Step RFQ Forms

- **Use Single-Step (4–5 fields)** for:
  - Product detail pages (sidebar or inline quote box)
  - Contact Us page
  - Sticky slide-out "Quick Quote" drawer
- **Use Two-Step (Progressive Disclosure)** for:
  - Custom OEM/ODM / Contract Manufacturing pages
  - High-ticket machinery or turnkey project lines ($10k–$500k+ orders)
  - **Step 1 (Low commitment)**: Product/Application type + Estimated quantity + Customization needed? -> Button: `"Next: Get Your Estimate ->"`
  - **Step 2 (Contact details)**: Work Email + Name + Optional WhatsApp/File Upload -> Button: `"Send My Quote Request"`

## 3. Hidden Fields Every B2B Form Must Capture

Never ask the buyer *"Which product are you inquiring about?"* when they are already standing on that product page. Auto-capture these hidden fields in WPForms, Fluent Forms, Elementor Forms, or CF7:

| Hidden Field Name | Purpose |
| :--- | :--- |
| `page_url` | Exact URL where the inquiry was submitted |
| `page_title` / `product_name` | Identifies the exact SKU or product line |
| `referrer_url` | Shows organic vs. referral landing context |
| `utm_source`, `utm_medium`, `utm_campaign`, `utm_term` | Attributes inquiries to Google Ads, LinkedIn, SEO, or EDM |
| `gclid` / `fbclid` | Required for Google Ads / Meta offline conversion import |
| `submission_timestamp` | Helps audit sales response SLA |

## 4. Anti-Spam Without Killing Real Buyers

B2B export sites suffer heavy spam, but visible image-grid CAPTCHAs ("Click all traffic lights") block 8–15% of real buyers and fail frequently in corporate networks or mobile browsers.

**Recommended 3-Layer Invisible Stack:**
1. **Cloudflare Turnstile** (Invisible or Non-Interactive mode) — free, privacy-friendly, works cleanly with WordPress (Fluent Forms, WPForms, CF7, Elementor).
2. **Honeypot field** — hidden CSS field that bots fill out and humans never see.
3. **Minimum submit time check (3 seconds)** — silently drops instant bot POSTs.
4. **Server-side email domain & keyword filtering** — flag obvious spam keywords (crypto, casino, SEO link-building pitches) in CRM rather than hard-blocking legitimate buyers.

## 5. Mobile Form UX Checklist
- Single-column layout (never side-by-side inputs on `<768px` screens).
- Proper HTML5 input types: `type="email"` (`inputmode="email"`), `type="tel"` (`inputmode="tel"`).
- Minimum button height `48px`, full-width on mobile.
- Inline validation messages in plain English (never generic `"Validation error occurred"`).
- Preserve user input if validation fails so they never re-type their requirements.
