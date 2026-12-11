#!/usr/bin/env python3
"""Generate localized Japanese Master privacy and terms pages.

Translations are produced from the reviewed English source into JSON files by
the local offline Hy-MT2 helper. The generated HTML is deterministic.
"""

from __future__ import annotations

import argparse
import html
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://oh-seungjin.github.io/privacy-terms/japanesemaster"
EMAIL = "dhalska2@gmail.com"
EFFECTIVE = "December 11, 2026"

EN = {
    "language": "English",
    "privacy_title": "Japanese Master Privacy Policy",
    "terms_title": "Japanese Master Terms of Use",
    "effective": f"Effective {EFFECTIVE}",
    "privacy_intro": "Japanese Master is a JLPT and JPT study app provided by Next Studio. Free learning uses an anonymous Supabase account; email registration is not required.",
    "privacy": [
        ["Data we process", "We process an anonymous user identifier, app language, questions assigned to you, selected answers, grading results, study and mock-exam progress, and problem reports you submit. On your device, the app stores language and app preferences."],
        ["Subscriptions", "Apple App Store or Google Play processes payment. We do not receive card details. To verify and restore Premium, our server processes the store, product, transaction or purchase token, app-account token, subscription status, expiry, renewal, cancellation and refund events."],
        ["Audio, images and permissions", "Listening audio and question images are learning content delivered by the service. The app does not record your microphone, upload your contacts, or access your photos for this service."],
        ["Service providers and transfers", "Supabase provides anonymous authentication, database, Edge Functions and content delivery. Apple and Google provide store products, payment, transaction verification and server notifications. Data may be processed outside your country under those providers' safeguards."],
        ["Purpose and sharing", "We use data only to provide and secure learning, grade answers, maintain progress, answer problem reports, verify subscriptions, prevent purchase theft and comply with store or legal obligations. We do not sell personal information, show personalized ads or track you across other companies' apps."],
        ["Retention and deletion", "Learning records remain while the anonymous account exists. Reinstalling may create a new anonymous identifier. Store-linked billing and audit records may be retained as needed for restoration, fraud prevention and legal obligations. To request access or deletion, email Next Studio with the app name and any identifier available in the app; we will verify the request before acting. Deleting app data does not cancel a store subscription."],
        ["Security and choices", "Private explanations and billing records are protected by server access controls. You can change language in the app, manage or cancel a subscription in the store, and use Restore Purchases. Cross-account restoration may require additional confirmation to prevent another person from taking a subscription."],
        ["Children, changes and contact", "Japanese Master is a general study service and is not directed to children. We do not knowingly request children's identifying information. We will update this page and its effective date when this policy materially changes. Contact: dhalska2@gmail.com."],
    ],
    "terms_intro": "These terms govern Japanese Master, provided by Next Studio. By using the app, you agree to these terms.",
    "terms": [
        ["Service", "Japanese Master provides original JLPT and JPT practice questions, explanations, listening and image content, study history and mock exams. It is not affiliated with or endorsed by the organizations that administer JLPT or JPT, and it does not guarantee an exam result."],
        ["Free use and Premium", "Free learning is available with an anonymous account. Premium monthly and three-month plans provide the same Premium features and differ only in duration. The price and currency shown by the App Store or Google Play at purchase apply."],
        ["Automatic renewal, cancellation and refunds", "Subscriptions renew automatically unless canceled in your store account within the period stated by the store. The store handles billing, cancellation and refunds. Premium may be revoked after expiry, cancellation, chargeback or refund. Canceling does not delete study records."],
        ["Restoration and anonymous accounts", "Use Restore Purchases with the same store account. Reinstalling may create a new anonymous app account. Restoration is completed only after store and server verification, and additional confirmation may be required. A receipt or purchase token alone does not entitle a different person to take ownership."],
        ["Acceptable use and content", "Do not attack the service, bypass access controls, automate bulk extraction, redistribute questions, explanations, images or audio, manipulate purchases, or use another person's subscription. Japanese Master content may be used only for personal study unless Next Studio gives written permission."],
        ["Availability, liability and law", "Features and content may change, be corrected or be temporarily unavailable. To the extent permitted by law, Next Studio is not liable for indirect loss or guaranteed exam outcomes. These terms are governed by the laws of the Republic of Korea. Contact: dhalska2@gmail.com."],
    ],
}

LANGS = {
    "ko": ("Korean", "한국어", "ko"),
    "en": ("English", "English", "en"),
    "zh-hans": ("Simplified Chinese", "简体中文", "zh-Hans"),
    "zh-hant": ("Traditional Chinese", "繁體中文", "zh-Hant"),
    "my": ("Burmese", "မြန်မာ", "my"),
    "vi": ("Vietnamese", "Tiếng Việt", "vi"),
    "id": ("Indonesian", "Bahasa Indonesia", "id"),
    "th": ("Thai", "ไทย", "th"),
    "bn": ("Bengali", "বাংলা", "bn"),
    "si": ("Sinhala using Sinhala script only; never use Kannada or any other Indian script", "සිංහල", "si"),
}


def translate(code: str, language: str) -> None:
    if code == "en":
        (ROOT / "en.json").write_text(json.dumps(EN, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    def request(source: dict) -> dict:
        prompt = (
            f"Translate the following JSON values into {language}. Output only valid JSON with exactly the same keys and array structure. "
            "Keep Japanese Master, Next Studio, JLPT, JPT, Supabase, Premium, App Store, Google Play, email addresses, and technical meanings accurate. "
            "Use clear formal legal language. Do not add or remove claims.\n\n" + json.dumps(source, ensure_ascii=False)
        )
        body = json.dumps({"model": "local", "messages": [{"role": "user", "content": prompt}], "temperature": 0.25, "top_p": 0.6, "top_k": 20, "repeat_penalty": 1.05, "max_tokens": 3000}).encode()
        req = urllib.request.Request("http://127.0.0.1:8099/v1/chat/completions", data=body, headers={"Content-Type": "application/json"})
        result = json.loads(urllib.request.urlopen(req, timeout=900).read())
        text = result["choices"][0]["message"]["content"].strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(text)
    def request_text(value: str) -> str:
        prompt = (
            f"Translate the following text into {language}. Output only the translated result, no extra explanation. "
            "Keep Japanese Master, Next Studio, JLPT, JPT, Supabase, Premium, App Store, Google Play, and email addresses unchanged.\n\n" + value
        )
        body = json.dumps({"model": "local", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "top_p": 0.6, "top_k": 20, "repeat_penalty": 1.05, "max_tokens": 900}).encode()
        req = urllib.request.Request("http://127.0.0.1:8099/v1/chat/completions", data=body, headers={"Content-Type": "application/json"})
        result = json.loads(urllib.request.urlopen(req, timeout=900).read())
        return result["choices"][0]["message"]["content"].strip()
    if code == "si":
        translated = {
            key: request_text(EN[key])
            for key in ("language", "privacy_title", "terms_title", "effective", "privacy_intro", "terms_intro")
        }
        translated["privacy"] = [[request_text(h), request_text(t)] for h, t in EN["privacy"]]
        translated["terms"] = [[request_text(h), request_text(t)] for h, t in EN["terms"]]
        (ROOT / f"{code}.json").write_text(json.dumps(translated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    metadata = request({key: EN[key] for key in ("language", "privacy_title", "terms_title", "effective", "privacy_intro", "terms_intro")})
    privacy_a = request({"privacy": EN["privacy"][:4]})["privacy"]
    privacy_b = request({"privacy": EN["privacy"][4:]})["privacy"]
    terms_a = request({"terms": EN["terms"][:3]})["terms"]
    terms_b = request({"terms": EN["terms"][3:]})["terms"]
    translated = metadata | {"privacy": privacy_a + privacy_b, "terms": terms_a + terms_b}
    if set(translated) != set(EN) or len(translated["privacy"]) != 8 or len(translated["terms"]) != 6:
        raise ValueError(f"Invalid translation structure for {code}")
    (ROOT / f"{code}.json").write_text(json.dumps(translated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def layout(code: str, kind: str, data: dict) -> str:
    title = data[f"{kind}_title"]
    intro = data[f"{kind}_intro"]
    sections = data[kind]
    _, _, html_lang = LANGS[code]
    options = "".join(f'<option value="../{c}/{kind}.html"' + (" selected" if c == code else "") + f'>{html.escape(label)}</option>' for c, (_, label, _) in LANGS.items())
    alternates = "".join(f'<link rel="alternate" hreflang="{tag}" href="{SITE}/{c}/{kind}.html">' for c, (_, _, tag) in LANGS.items())
    blocks = "".join(f"<section><h2>{i}. {html.escape(h)}</h2><p>{html.escape(t)}</p></section>" for i, (h, t) in enumerate(sections, 1))
    return f'''<!doctype html><html lang="{html_lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(title)} · Next Studio"><link rel="canonical" href="{SITE}/{code}/{kind}.html"><link rel="stylesheet" href="../style.css">{alternates}<link rel="alternate" hreflang="x-default" href="{SITE}/en/{kind}.html"></head><body><main><header class="top"><a class="brand" href="../index.html">Japanese Master</a><select aria-label="Language" onchange="location.href=this.value">{options}</select></header><nav><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a></nav><article><h1>{html.escape(title)}</h1><p class="date">{html.escape(data['effective'])}</p><p class="lead">{html.escape(intro)}</p>{blocks}<aside><strong>Next Studio · 넥스트 스튜디오</strong><br><a href="mailto:{EMAIL}">{EMAIL}</a></aside></article><footer>© 2026 Next Studio</footer></main></body></html>'''


def build() -> None:
    for code in LANGS:
        data = json.loads((ROOT / f"{code}.json").read_text(encoding="utf-8"))
        out = ROOT / code
        out.mkdir(exist_ok=True)
        for kind in ("privacy", "terms"):
            (out / f"{kind}.html").write_text(layout(code, kind, data), encoding="utf-8")
    links = "".join(f'<a href="{c}/privacy.html">{html.escape(label)}</a>' for c, (_, label, _) in LANGS.items())
    (ROOT / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Japanese Master · Legal</title><link rel="stylesheet" href="style.css"></head><body><main><header class="top"><span class="brand">Japanese Master</span></header><article><h1>Privacy Policy & Terms</h1><div class="languages">{links}</div></article><footer>© 2026 Next Studio</footer></main></body></html>', encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("translate", "build"))
    parser.add_argument("code", nargs="?")
    args = parser.parse_args()
    if args.command == "translate":
        codes = [args.code] if args.code else list(LANGS)
        for code in codes:
            translate(code, LANGS[code][0])
            print(code)
    else:
        build()
