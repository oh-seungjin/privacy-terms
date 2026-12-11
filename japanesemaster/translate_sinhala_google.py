#!/usr/bin/env python3
"""Translate the public English policy source to Sinhala with Google Translate."""
import json
import urllib.parse
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
source = json.loads((root / "en.json").read_text(encoding="utf-8"))

def tr(text: str) -> str:
    query = urllib.parse.urlencode({"client": "gtx", "sl": "en", "tl": "si", "dt": "t", "q": text})
    req = urllib.request.Request("https://translate.googleapis.com/translate_a/single?" + query, headers={"User-Agent": "Mozilla/5.0"})
    result = json.loads(urllib.request.urlopen(req, timeout=30).read())
    return "".join(part[0] for part in result[0])

result = {key: tr(source[key]) for key in ("language", "privacy_title", "terms_title", "effective", "privacy_intro", "terms_intro")}
result["privacy"] = [[tr(heading), tr(text)] for heading, text in source["privacy"]]
result["terms"] = [[tr(heading), tr(text)] for heading, text in source["terms"]]
(root / "si.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
