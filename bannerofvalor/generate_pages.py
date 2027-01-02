"""Generate Banner of Valor overview, privacy and support pages from _src/<language>.md.

Run: uv run --with markdown python bannerofvalor/generate_pages.py
"""

import re
from html import escape as esc
from pathlib import Path

from markdown import markdown

ROOT = Path(__file__).resolve().parent
SITE = "https://oh-seungjin.github.io/privacy-terms/bannerofvalor"
EMAIL = "dhalska2@gmail.com"
NAME = "Banner of Valor"
KINDS = ("index", "privacy", "support")
LANGUAGES = {
    "ko": {"label": "한국어", "nav": ["소개", "개인정보처리방침", "고객지원"], "contact": "문의", "skip": "본문으로 이동", "choose": "언어 선택",
           "tag": "푸른 깃발 아래, 부대를 이끌어라", "copyright": "© 2027 Next Studio · 넥스트 스튜디오"},
    "en": {"label": "English", "nav": ["Overview", "Privacy Policy", "Support"], "contact": "Contact", "skip": "Skip to content", "choose": "Choose language",
           "tag": "Lead your band beneath the blue banner", "copyright": "© 2027 Next Studio"},
    "ja": {"label": "日本語", "nav": ["紹介", "プライバシーポリシー", "サポート"], "contact": "お問い合わせ", "skip": "本文へ移動", "choose": "言語を選択",
           "tag": "青い旗のもと、部隊を率いよ", "copyright": "© 2027 Next Studio"},
}


def source(code):
    parts = re.split(r"<!-- (\w+) ?(.*?) -->\n", (ROOT / "_src" / f"{code}.md").read_text(encoding="utf-8"))[1:]
    return {kind: (note, body) for kind, note, body in zip(parts[::3], parts[1::3], parts[2::3])}


def html(text):
    # A line that is only bold is a heading.
    text = re.sub(r"^\*\*(.+?)\*\*$", r"\n## \1\n", text, flags=re.M)
    return markdown(text, extensions=["tables", "sane_lists"]).replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def page(code, kind, data, note, body):
    nav = "".join(f'<a href="{k}.html"' + (' aria-current="page"' if k == kind else "") + f">{esc(data['nav'][i])}</a>" for i, k in enumerate(KINDS))
    options = "".join(f'<option value="../{c}/{kind}.html"' + (" selected" if c == code else "") + f">{esc(d['label'])}</option>" for c, d in LANGUAGES.items())
    alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}/{c}/{kind}.html">' for c in LANGUAGES)
    title = data["tag"] if kind == "index" else f"{NAME} {data['nav'][KINDS.index(kind)]}"
    hero = '<img class="hero" src="../title.jpg" width="1200" height="800" alt="">' if kind == "index" else ""
    date = f'<p class="date">{esc(note)}</p>' if note else ""
    contact = "" if kind == "index" else f'<aside class="contact"><h2>{esc(data["contact"])}</h2><p>Next Studio · 넥스트 스튜디오<br><a href="mailto:{EMAIL}?subject=Banner%20of%20Valor">{EMAIL}</a></p></aside>'
    return f'''<!doctype html>
<html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{NAME} · {esc(title)} · Next Studio"><title>{esc(title if NAME in title else f"{NAME} · {title}")}</title>
<link rel="stylesheet" href="../style.css"><link rel="icon" href="../icon.png"><link rel="canonical" href="{SITE}/{code}/{kind}.html">
{alternates}<link rel="alternate" hreflang="x-default" href="{SITE}/en/{kind}.html"></head><body><a class="skip" href="#content">{esc(data["skip"])}</a><main>
<header class="top"><a class="brand" href="index.html"><img src="../icon.png" width="42" height="42" alt=""> {NAME}</a><label><span class="skip">{esc(data["choose"])}</span><select class="language" aria-label="{esc(data["choose"])}" onchange="location.href=this.value">{options}</select></label></header>
<nav aria-label="{NAME}">{nav}</nav><article id="content">{hero}<h1>{esc(title)}</h1>{date}
{html(body)}
{contact}</article><footer>{esc(data["copyright"])}<br><a href="mailto:{EMAIL}">{EMAIL}</a></footer></main></body></html>
'''


for code, data in LANGUAGES.items():
    (ROOT / code).mkdir(exist_ok=True)
    texts = source(code)
    assert tuple(texts) == KINDS, code
    for kind, (note, body) in texts.items():
        (ROOT / code / f"{kind}.html").write_text(page(code, kind, data, note, body), encoding="utf-8")

links = "".join(f'<a class="card" href="{c}/index.html" hreflang="{c}">{esc(d["label"])}</a>' for c, d in LANGUAGES.items())
(ROOT / "index.html").write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{NAME} official website"><title>{NAME} · Next Studio</title><link rel="stylesheet" href="style.css"><link rel="icon" href="icon.png"></head><body><main><header class="top"><span class="brand"><img src="icon.png" width="42" height="42" alt=""> {NAME}</span></header><article><img class="hero" src="title.jpg" width="1200" height="800" alt=""><h1>{NAME}</h1><div class="cards">{links}</div></article><footer>© 2027 Next Studio · 넥스트 스튜디오</footer></main></body></html>
''', encoding="utf-8")
