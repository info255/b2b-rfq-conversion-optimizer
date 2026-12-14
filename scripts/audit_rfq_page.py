#!/usr/bin/env python3
"""
B2B RFQ Conversion Audit Script (Zero-Dependency Python 3)

Inspects a live URL or local HTML file for B2B inquiry conversion readiness:
- Form count, field count, required fields, high-friction fields (phone required, fax, address)
- File upload capability (drawings/BOM/specs) & hidden UTM/page-context fields
- Weak generic CTA button labels ("Submit", "Send", "Contact Us")
- Instant contact channels: WhatsApp (with or without pre-filled ?text=), branded vs free email, tel
- Form-adjacent trust/SLA signals (response time, NDA/confidentiality, MOQ/sample cues)
- Analytics & conversion tracking scripts (GTM, GA4, Google Ads, Meta Pixel, LinkedIn, Clarity)

Usage:
  python3 scripts/audit_rfq_page.py --url https://example.com/contact/ --format markdown
  python3 scripts/audit_rfq_page.py --file ./page.html --format json
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional


GENERIC_CTA_PATTERNS = [
    r"^submit$",
    r"^send$",
    r"^send\s+message$",
    r"^contact$",
    r"^contact\s+us$",
    r"^inquire$",
    r"^inquire\s+now$",
    r"^inquiry$",
    r"^submit\s+now$",
    r"^ok$",
    r"^go$",
]

FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "hotmail.com",
    "outlook.com",
    "live.com",
    "qq.com",
    "163.com",
    "126.com",
    "sina.com",
    "foxmail.com",
    "yeah.net",
    "aliyun.com",
    "aol.com",
    "icloud.com",
}

HIGH_FRICTION_KEYWORDS = [
    "fax",
    "street",
    "postal",
    "zip",
    "zipcode",
    "address",
    "revenue",
    "employee",
    "hear about",
    "re-enter",
    "confirm email",
]

UTM_HIDDEN_KEYWORDS = ["utm_", "gclid", "fbclid", "page_url", "referrer", "product_name", "sku"]

SLA_PATTERN = re.compile(
    r"(within\s+\d+\s*(hours?|hrs?|business\s+hours?|minutes?|mins?)|reply\s+in\s+\d+\s*(hours?|hrs?)|24\s*/\s*7|same[- ]day\s+reply|response\s+time)",
    re.IGNORECASE,
)
NDA_PATTERN = re.compile(r"\b(nda|non[- ]disclosure|confidential|never\s+share\s+your|privacy\s+protected)\b", re.IGNORECASE)
MOQ_SAMPLE_PATTERN = re.compile(r"\b(moq|minimum\s+order|free\s+sample|samples?\s+available|lead\s+time|fob|cif|ddp)\b", re.IGNORECASE)


class RFQHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.forms: List[Dict[str, Any]] = []
        self._current_form: Optional[Dict[str, Any]] = None
        self._in_button = False
        self._button_buf: List[str] = []
        self._in_label = False
        self._label_buf: List[str] = []
        self._in_script = False
        self._in_style = False
        self.links: List[Dict[str, str]] = []
        self._in_a = False
        self._a_href = ""
        self._a_buf: List[str] = []
        self.scripts_src: List[str] = []
        self.inline_scripts: List[str] = []
        self._script_buf: List[str] = []
        self.text_chunks: List[str] = []
        self.has_recaptcha = False
        self.has_turnstile = False
        self.has_hcaptcha = False

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        tag_l = tag.lower()

        if tag_l == "title":
            self._in_title = True
        elif tag_l == "script":
            self._in_script = True
            self._script_buf = []
            src = attr_map.get("src", "")
            if src:
                self.scripts_src.append(src)
                src_l = src.lower()
                if "recaptcha" in src_l:
                    self.has_recaptcha = True
                if "turnstile" in src_l or "challenges.cloudflare.com" in src_l:
                    self.has_turnstile = True
                if "hcaptcha" in src_l:
                    self.has_hcaptcha = True
        elif tag_l == "style":
            self._in_style = True
        elif tag_l == "form":
            self._current_form = {
                "id": attr_map.get("id", ""),
                "class": attr_map.get("class", ""),
                "action": attr_map.get("action", ""),
                "method": attr_map.get("method", "get").lower(),
                "visible_fields": [],
                "hidden_fields": [],
                "file_inputs": 0,
                "required_count": 0,
                "buttons": [],
                "labels": [],
                "has_honeypot": False,
            }
        elif tag_l in ("input", "textarea", "select") and self._current_form is not None:
            itype = attr_map.get("type", "text" if tag_l == "input" else tag_l).lower()
            name = attr_map.get("name", "")
            placeholder = attr_map.get("placeholder", "")
            aria_label = attr_map.get("aria-label", "")
            required = "required" in attr_map or attr_map.get("aria-required", "").lower() == "true"
            style = attr_map.get("style", "").lower()
            cls = attr_map.get("class", "").lower()

            if itype == "submit":
                val = attr_map.get("value", "").strip()
                if val:
                    self._current_form["buttons"].append(val)
            elif itype == "hidden":
                self._current_form["hidden_fields"].append(name)
            elif itype == "button" or itype == "reset":
                pass
            else:
                # Detect honeypot heuristic
                if (
                    "honeypot" in name.lower()
                    or "hp_" in name.lower()
                    or "display:none" in style.replace(" ", "")
                    or "honeypot" in cls
                    or attr_map.get("tabindex") == "-1"
                ):
                    self._current_form["has_honeypot"] = True
                    return

                if itype == "file":
                    self._current_form["file_inputs"] += 1

                field_info = {
                    "tag": tag_l,
                    "type": itype,
                    "name": name,
                    "placeholder": placeholder,
                    "aria_label": aria_label,
                    "required": required,
                }
                self._current_form["visible_fields"].append(field_info)
                if required:
                    self._current_form["required_count"] += 1
        elif tag_l == "button" and self._current_form is not None:
            self._in_button = True
            self._button_buf = []
        elif tag_l == "label" and self._current_form is not None:
            self._in_label = True
            self._label_buf = []
        elif tag_l == "a":
            self._in_a = True
            self._a_href = attr_map.get("href", "")
            self._a_buf = []

        # Check captcha widget classes/attributes on any div/span
        cls_val = attr_map.get("class", "").lower()
        if "g-recaptcha" in cls_val:
            self.has_recaptcha = True
        if "cf-turnstile" in cls_val:
            self.has_turnstile = True
        if "h-captcha" in cls_val:
            self.has_hcaptcha = True

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l == "title":
            self._in_title = False
        elif tag_l == "script":
            self._in_script = False
            if self._script_buf:
                self.inline_scripts.append("".join(self._script_buf))
        elif tag_l == "style":
            self._in_style = False
        elif tag_l == "form" and self._current_form is not None:
            self.forms.append(self._current_form)
            self._current_form = None
        elif tag_l == "button" and self._in_button:
            self._in_button = False
            text = " ".join("".join(self._button_buf).split())
            if text and self._current_form is not None:
                self._current_form["buttons"].append(text)
        elif tag_l == "label" and self._in_label:
            self._in_label = False
            text = " ".join("".join(self._label_buf).split())
            if text and self._current_form is not None:
                self._current_form["labels"].append(text)
        elif tag_l == "a" and self._in_a:
            self._in_a = False
            text = " ".join("".join(self._a_buf).split())
            if self._a_href:
                self.links.append({"href": self._a_href, "text": text})

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        elif self._in_script:
            self._script_buf.append(data)
        elif self._in_style:
            return
        else:
            if self._in_button:
                self._button_buf.append(data)
            if self._in_label:
                self._label_buf.append(data)
            if self._in_a:
                self._a_buf.append(data)
            stripped = data.strip()
            if stripped:
                self.text_chunks.append(stripped)


def fetch_html(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="replace")


def is_search_or_newsletter_form(form: Dict[str, Any]) -> bool:
    """Distinguish site search / 1-field newsletter forms from B2B RFQ forms."""
    fields = form["visible_fields"]
    if len(fields) == 0:
        return True
    if len(fields) == 1:
        f = fields[0]
        combined = f"{f['type']} {f['name']} {f['placeholder']} {form['class']} {form['id']}".lower()
        if f["type"] == "search" or "search" in combined or "newsletter" in combined or "subscribe" in combined:
            return True
    return False


def is_generic_cta(label: str) -> bool:
    cleaned = re.sub(r"[^a-zA-Z\s]", "", label).strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return any(re.match(pat, cleaned) for pat in GENERIC_CTA_PATTERNS)


def analyze_html(html: str, source: str) -> Dict[str, Any]:
    parser = RFQHTMLParser()
    parser.feed(html)

    full_text = " ".join(parser.text_chunks)
    all_script_text = " ".join(parser.scripts_src + parser.inline_scripts)

    # 1. Analyze RFQ forms
    rfq_forms = [f for f in parser.forms if not is_search_or_newsletter_form(f)]
    form_reports = []
    findings: List[Dict[str, str]] = []
    score = 100

    if not rfq_forms:
        score -= 35
        findings.append({
            "priority": "P0",
            "category": "Form Presence",
            "issue": "No B2B inquiry/RFQ form detected on this page.",
            "fix": "Add a compact 4-5 field inline or slide-out RFQ form directly on this page so buyers don't have to hunt for a Contact page.",
        })

    for idx, form in enumerate(rfq_forms, start=1):
        vfields = form["visible_fields"]
        vcount = len(vfields)
        req_count = form["required_count"]
        labels_and_names = " ".join(
            [f"{f['name']} {f['placeholder']} {f['aria_label']}" for f in vfields] + form["labels"]
        ).lower()

        phone_required = any(
            (f["type"] == "tel" or "phone" in f["name"].lower() or "tel" in f["name"].lower()) and f["required"]
            for f in vfields
        )
        friction_hits = [kw for kw in HIGH_FRICTION_KEYWORDS if kw in labels_and_names]
        hidden_utm_hits = [
            h for h in form["hidden_fields"]
            if any(k in h.lower() for k in UTM_HIDDEN_KEYWORDS)
        ]
        generic_buttons = [b for b in form["buttons"] if is_generic_cta(b)]

        form_reports.append({
            "form_index": idx,
            "id": form["id"] or "(no id)",
            "visible_field_count": vcount,
            "required_field_count": req_count,
            "has_file_upload": form["file_inputs"] > 0,
            "phone_required": phone_required,
            "high_friction_fields": friction_hits,
            "hidden_tracking_fields": hidden_utm_hits,
            "buttons": form["buttons"],
            "generic_cta_buttons": generic_buttons,
            "has_honeypot": form["has_honeypot"],
        })

        if vcount > 6:
            score -= 12
            findings.append({
                "priority": "P0",
                "category": "Form Friction",
                "issue": f"Form #{idx} has {vcount} visible fields (benchmark: 4-5 max).",
                "fix": "Cut non-essential fields (company address, fax, how-did-you-hear) or split into a 2-step quote flow.",
            })
        if phone_required:
            score -= 10
            findings.append({
                "priority": "P0",
                "category": "Form Friction",
                "issue": f"Form #{idx} marks Phone/Tel as required.",
                "fix": "Make Phone/WhatsApp optional — Western/EU B2B buyers frequently abandon forms that force a phone number.",
            })
        if friction_hits:
            score -= 6
            findings.append({
                "priority": "P1",
                "category": "Form Friction",
                "issue": f"Form #{idx} contains high-friction fields: {', '.join(friction_hits)}.",
                "fix": "Remove these fields from the initial RFQ; collect billing/shipping address only at the Proforma Invoice stage.",
            })
        if generic_buttons:
            score -= 8
            findings.append({
                "priority": "P1",
                "category": "CTA Copy",
                "issue": f"Form #{idx} uses weak generic CTA button text: {', '.join(generic_buttons)}.",
                "fix": "Replace with outcome-specific B2B copy such as 'Get Wholesale Price & MOQ' or 'Request Quote Within 24h'.",
            })
        if not hidden_utm_hits:
            score -= 5
            findings.append({
                "priority": "P1",
                "category": "Attribution",
                "issue": f"Form #{idx} lacks hidden UTM / page_url / product_name tracking fields.",
                "fix": "Add hidden fields for page_url, product_name, utm_source, utm_medium, utm_campaign, and gclid.",
            })

    # 2. Instant Contact Channels (WhatsApp, Email, Tel)
    whatsapp_links = []
    whatsapp_prefilled = False
    mailto_emails: List[str] = []
    free_emails: List[str] = []
    tel_links: List[str] = []

    for link in parser.links:
        href = link["href"].strip()
        href_l = href.lower()
        if "wa.me/" in href_l or "api.whatsapp.com" in href_l:
            whatsapp_links.append(href)
            if "text=" in href_l:
                whatsapp_prefilled = True
        elif href_l.startswith("mailto:"):
            email = href[7:].split("?")[0].strip().lower()
            if email and email not in mailto_emails:
                mailto_emails.append(email)
                domain = email.split("@")[-1] if "@" in email else ""
                if domain in FREE_EMAIL_DOMAINS:
                    free_emails.append(email)
        elif href_l.startswith("tel:"):
            tel_links.append(href)

    # Also scan plain text for free emails
    for m in re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", full_text):
        em = m.lower()
        domain = em.split("@")[-1]
        if domain in FREE_EMAIL_DOMAINS and em not in free_emails:
            free_emails.append(em)

    if free_emails:
        score -= 12
        findings.append({
            "priority": "P0",
            "category": "Brand Trust",
            "issue": f"Free webmail address detected: {', '.join(free_emails)}.",
            "fix": "Replace immediately with a branded domain email (e.g., sales@yourdomain.com) to establish factory legitimacy.",
        })

    if whatsapp_links and not whatsapp_prefilled:
        score -= 4
        findings.append({
            "priority": "P2",
            "category": "WhatsApp UX",
            "issue": "WhatsApp link found without a pre-filled ?text= message.",
            "fix": "Append ?text=Hi%2C%20I%27m%20interested%20in%20... so buyers don't face a blank chat box and sales knows the product.",
        })

    # 3. Trust & Risk-Reversal Signals
    has_sla = bool(SLA_PATTERN.search(full_text))
    has_nda = bool(NDA_PATTERN.search(full_text))
    has_moq_or_sample = bool(MOQ_SAMPLE_PATTERN.search(full_text))

    if not has_sla:
        score -= 7
        findings.append({
            "priority": "P1",
            "category": "Trust & SLA",
            "issue": "No explicit response-time SLA found (e.g., 'Reply within 12/24 business hours').",
            "fix": "Add a verified response-time commitment directly above or below the RFQ form button.",
        })
    if not has_nda:
        score -= 4
        findings.append({
            "priority": "P2",
            "category": "Trust & Privacy",
            "issue": "No confidentiality / NDA / anti-spam assurance detected near the form.",
            "fix": "Add a 1-line microcopy under the submit button (e.g., 'NDA available on request. We never share your email.').",
        })

    # 4. Anti-spam UX check
    if parser.has_recaptcha and not parser.has_turnstile:
        findings.append({
            "priority": "P2",
            "category": "Spam UX",
            "issue": "Google reCAPTCHA detected (can add friction or fail in some regions/corporate firewalls).",
            "fix": "Consider migrating to invisible Cloudflare Turnstile + honeypot for cleaner global B2B deliverability.",
        })

    # 5. Analytics & Conversion Tracking
    tracking = {
        "gtm": "googletagmanager.com/gtm.js" in all_script_text.lower() or "gtm-" in all_script_text.lower(),
        "ga4": "gtag(" in all_script_text.lower() or "g-" in all_script_text.lower() and "googletagmanager" in all_script_text.lower(),
        "google_ads": bool(re.search(r"AW-\d+", all_script_text)),
        "meta_pixel": "fbq(" in all_script_text.lower() or "connect.facebook.net" in all_script_text.lower(),
        "linkedin_insight": "_linkedin_partner_id" in all_script_text.lower(),
        "clarity_or_hotjar": "clarity.ms" in all_script_text.lower() or "hotjar.com" in all_script_text.lower(),
        "generate_lead_event": "generate_lead" in all_script_text.lower(),
    }

    if not (tracking["gtm"] or tracking["ga4"]):
        score -= 10
        findings.append({
            "priority": "P0",
            "category": "Conversion Tracking",
            "issue": "Neither Google Tag Manager (GTM) nor GA4 detected on the page.",
            "fix": "Install GTM + GA4 and track verified RFQ submissions with the standard `generate_lead` event.",
        })

    score = max(0, min(100, score))

    # Sort findings by priority
    priority_order = {"P0": 0, "P1": 1, "P2": 2}
    findings.sort(key=lambda x: priority_order.get(x["priority"], 9))

    return {
        "source": source,
        "page_title": parser.title.strip(),
        "score": score,
        "summary": {
            "total_forms_on_page": len(parser.forms),
            "rfq_forms_detected": len(rfq_forms),
            "whatsapp_links_count": len(whatsapp_links),
            "whatsapp_prefilled": whatsapp_prefilled,
            "mailto_emails": mailto_emails,
            "free_emails_detected": free_emails,
            "tel_links_count": len(tel_links),
            "has_response_sla": has_sla,
            "has_nda_or_privacy_cue": has_nda,
            "has_moq_or_sample_cue": has_moq_or_sample,
            "spam_protection": {
                "cloudflare_turnstile": parser.has_turnstile,
                "recaptcha": parser.has_recaptcha,
                "hcaptcha": parser.has_hcaptcha,
            },
            "tracking": tracking,
        },
        "forms": form_reports,
        "findings": findings,
    }


def render_markdown(report: Dict[str, Any]) -> str:
    lines = [
        f"# B2B RFQ Conversion Audit Report",
        f"",
        f"- **Source**: `{report['source']}`",
        f"- **Page Title**: {report['page_title'] or '(none)'}",
        f"- **RFQ Conversion Readiness Score**: **{report['score']} / 100**",
        f"",
        f"## 1. Quick Signal Summary",
        f"| Signal | Status |",
        f"| :--- | :--- |",
        f"| RFQ Forms Detected | {report['summary']['rfq_forms_detected']} (of {report['summary']['total_forms_on_page']} total forms) |",
        f"| WhatsApp Links | {report['summary']['whatsapp_links_count']} (Pre-filled `?text=`: {'Yes' if report['summary']['whatsapp_prefilled'] else 'No'}) |",
        f"| Branded / Mailto Emails | {', '.join(report['summary']['mailto_emails']) or 'None detected'} |",
        f"| Free Webmail Risk | {', '.join(report['summary']['free_emails_detected']) or 'None (Good)'} |",
        f"| Response-Time SLA Cue | {'Detected' if report['summary']['has_response_sla'] else 'Missing'} |",
        f"| NDA / Privacy Reassurance | {'Detected' if report['summary']['has_nda_or_privacy_cue'] else 'Missing'} |",
        f"| MOQ / Sample / Incoterm Cue | {'Detected' if report['summary']['has_moq_or_sample_cue'] else 'Missing'} |",
        f"| Tracking Stack | GTM: {report['summary']['tracking']['gtm']}, GA4: {report['summary']['tracking']['ga4']}, Google Ads: {report['summary']['tracking']['google_ads']}, Clarity/Hotjar: {report['summary']['tracking']['clarity_or_hotjar']} |",
        f"",
    ]

    if report["forms"]:
        lines.append("## 2. Detected RFQ Forms")
        lines.append("| Form # | Visible Fields | Required | File Upload | Phone Required | Buttons | Hidden UTM/Context |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :--- | :--- |")
        for f in report["forms"]:
            btns = ", ".join(f["buttons"]) or "(none)"
            utms = ", ".join(f["hidden_tracking_fields"]) or "None"
            lines.append(
                f"| #{f['form_index']} (`{f['id']}`) | {f['visible_field_count']} | {f['required_field_count']} | "
                f"{'Yes' if f['has_file_upload'] else 'No'} | {'Yes' if f['phone_required'] else 'No'} | {btns} | {utms} |"
            )
        lines.append("")

    lines.append("## 3. Prioritized Findings")
    if not report["findings"]:
        lines.append("No major conversion blockers detected in static HTML. Verify live form delivery, SMTP, and GA4 DebugView next.")
    else:
        lines.append("| Priority | Category | Issue | Recommended Fix |")
        lines.append("| :---: | :--- | :--- | :--- |")
        for item in report["findings"]:
            lines.append(f"| **{item['priority']}** | {item['category']} | {item['issue']} | {item['fix']} |")

    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a B2B export web page for RFQ conversion readiness.")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="Live URL to fetch and audit")
    group.add_argument("--file", help="Local HTML file path to audit")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format (default: markdown)")
    ap.add_argument("--timeout", type=int, default=15, help="HTTP fetch timeout in seconds")
    args = ap.parse_args()

    try:
        if args.url:
            html = fetch_html(args.url, timeout=args.timeout)
            source = args.url
        else:
            with open(args.file, "r", encoding="utf-8", errors="replace") as fh:
                html = fh.read()
            source = args.file
    except urllib.error.HTTPError as e:
        print(f"ERROR: HTTP {e.code} while fetching {args.url}. Save the page HTML locally and re-run with --file.", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"ERROR: Could not read target ({e})", file=sys.stderr)
        return 1

    report = analyze_html(html, source)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
