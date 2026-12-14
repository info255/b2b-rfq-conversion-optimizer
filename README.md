# b2b-rfq-conversion-optimizer

An Agent Skill for **B2B Export & Manufacturing Standalone Websites** (WordPress / Elementor / WPForms / CF7 / Fluent Forms / Shopify B2B / Custom HTML) to diagnose and fix inquiry conversion leaks — from bloated RFQ forms and weak CTAs to WhatsApp handoffs, Thank-You pages, auto-responders, and GA4 `generate_lead` tracking.

专为**外贸独立站 / B2B 工厂官网**打造的询盘转化优化（CRO）Agent Skill：自动诊断独立站询盘漏斗，输出高转化表单设计、CTA 文案、信任背书、WhatsApp 预设话术、Thank-You 页与 GA4 `generate_lead` 转化埋点方案。

---

## Why This Skill? / 为什么需要它？

Most B2B export websites spend heavily on Google SEO and Ads, get qualified traffic, and still lose **60–80% of potential buyers** at the inquiry step due to:
- 10+ field forms requiring phone numbers, street addresses, or fax numbers
- Generic `"Submit"` / `"Contact Us"` buttons with no response-time SLA
- Unbranded `@gmail.com` / `@qq.com` email addresses or blank WhatsApp links
- Image-puzzle CAPTCHAs that block mobile and corporate-network buyers
- Dead-end `"Thanks for your message"` banners with no `/thank-you/` page and broken GA4 / Google Ads tracking

---

## What's Inside / 目录结构

```text
b2b-rfq-conversion-optimizer/
├── SKILL.md                               # Core 5-phase B2B CRO workflow
├── scripts/
│   └── audit_rfq_page.py                  # Zero-dependency Python 3 HTML/URL RFQ diagnostic tool
└── references/
    ├── rfq-form-benchmarks.md             # Field count limits, 2-step flows, hidden UTMs, Turnstile anti-spam
    ├── cta-and-trust-microcopy.md         # B2B CTA library, form-adjacent trust proof, WhatsApp/Email templates
    └── thankyou-and-ga4-tracking.md       # /thank-you/ blueprint, auto-responder email, GA4 generate_lead & GTM
```

---

## Installation / 安装方法

### Option 1: Install via `skills` CLI (Recommended)

```bash
npx skills add info255/b2b-rfq-conversion-optimizer
```

### Option 2: Clone directly into your skills directory

```bash
git clone https://github.com/info255/b2b-rfq-conversion-optimizer.git ~/.agents/skills/b2b-rfq-conversion-optimizer
```

Compatible with **Antigravity**, **Claude Code**, **Codex**, **Cursor**, and any Agent Skills-compatible client.

---

## Quick Start / 使用示例

### 1. Ask your AI agent directly

> "帮我诊断一下我们外贸独立站的产品页 `https://example.com/product/cnc-part/` 为什么有流量但询盘少，重构一下询盘表单、CTA、WhatsApp 链接和 GA4 埋点。"

> "Audit `https://example.com/contact/` for B2B RFQ conversion leaks and rewrite the form fields, CTA copy, thank-you page, and GA4 `generate_lead` tracking."

### 2. Run the standalone diagnostic script

No `pip install` required (uses Python 3 standard library only):

```bash
# Audit a live URL
python3 scripts/audit_rfq_page.py --url https://example.com/contact/ --format markdown

# Audit a saved local HTML file (useful if Cloudflare blocks direct fetch)
python3 scripts/audit_rfq_page.py --file ./contact-page.html --format json
```

The script outputs a **0–100 RFQ Conversion Readiness Score** and prioritized **P0 / P1 / P2** action items covering form friction, CTA specificity, instant contact channels, trust/SLA signals, anti-spam UX, and analytics stack detection.

---

## License

MIT License — see [LICENSE](LICENSE).
