"""Register the Kling Video 4.5 Preview page in the ja / ko / es / de Kling pages and hubs.

Run after the translated page exists (batch.py render + register.py):
    python scripts/kling_video_v45_register_i18n.py        (same result on every run)

What it touches, per language (texts come from drafts/i18n/kling-video-v45/extras-<lang>.json):
- the "family" list in every <lang>/models/kling-*.html (new entry right before Kling Video V4)
- the Kling overview <lang>/models/kling.html: new card, ItemList in JSON-LD, 17 -> 18 model count,
  and the "where to start" sentence (JSON-LD answer and visible FAQ answer both)
- the topic hub <lang>/models/index.html: new card and JSON-LD ItemList entry
Nothing else is written. Pages for other languages are not changed.
"""

import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.anyaigc.ai"
SLUG = "kling-video-v4.5"
MODEL = "kling-video-v4.5-preview"
NAME = "Kling Video 4.5 Preview"
LANGS = ("ja", "ko", "es", "de")
GO = {"ja": "ガイドを見る →", "ko": "가이드 보기 →", "es": "Ver guía →", "de": "Anleitung ansehen →"}
TITLE = {"ja": f"{NAME} API", "ko": f"{NAME} API", "es": f"API de {NAME}", "de": f"{NAME} API"}
# overview count phrases that carry the number of Kling models (the lookbehind keeps prices and ids alone)
COUNT = {
    "ja": [(r"(?<![\d.$/])17(?=モデル)", "18"), (r"(?<![\d.$/])17(?=種)", "18")],
    "ko": [(r"(?<![\d.$/])17(?=종)", "18")],
    "es": [(r"(?<![\d.$/])17(?= modelos)", "18")],
    "de": [(r"(?<![\d.$/])17(?= (?:Bild|Kling))", "18")],
}


def h(v):
    return escape(str(v), quote=True)


def extras(lang):
    p = ROOT / "drafts" / "i18n" / "kling-video-v45" / f"extras-{lang}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def family_items(lang, ex):
    src = (ROOT / lang / "models" / "kling-video-v4.html").read_text(encoding="utf-8")
    ul = re.search(r'<section class="k-section k-family" id="family">.*?<ul>(.*?)</ul>', src, re.S).group(1)
    items = re.findall(r'<li class="[^"]*"><a href="/\w+/models/([^"]+)"><strong>(.*?)</strong><span>(.*?)</span></a></li>', ul)
    items = [i for i in items if i[0] != SLUG]
    at = next(k for k, i in enumerate(items) if i[0] == "kling-video-v4")
    items.insert(at, (SLUG, ex["fam_name"], ex["fam_sub"]))
    return items


def family_html(lang, current, items):
    lis = "".join(
        f'<li class="{"is-current" if s == current else ""}"><a href="/{lang}/models/{s}"><strong>{n}</strong><span>{d}</span></a></li>'
        for s, n, d in items)
    return f"<ul>{lis}</ul>"


def patch_family(lang, ex):
    items = family_items(lang, ex)
    changed = 0
    for p in sorted((ROOT / lang / "models").glob("kling-*.html")):
        s = p.read_text(encoding="utf-8")
        m = re.search(r'(<section class="k-section k-family" id="family">.*?)<ul>.*?</ul>', s, re.S)
        if not m:
            continue
        new = s[:m.start()] + m.group(1) + family_html(lang, p.stem, items) + s[m.end():]
        if new != s:
            p.write_text(new, encoding="utf-8", newline="\n")
            changed += 1
    return changed


def patch_overview(lang, ex):
    p = ROOT / lang / "models" / "kling.html"
    s = p.read_text(encoding="utf-8")
    price = ex["card_price"].format(p="$0.0785")
    card = (f'<li><a href="/{lang}/models/{SLUG}"><span class="kh-card-icon"><img src="/assets/icons/kling.svg" width="28" height="28" alt=""></span>'
            f'<span><strong>{h(TITLE[lang])}</strong><small>{h(ex["card_desc"])}</small></span><b>{h(price)}</b></a></li>')
    if f'href="/{lang}/models/{SLUG}"' not in s:
        s = s.replace('<ul class="kh-models">', '<ul class="kh-models">' + card, 1)
        for pat, rep in COUNT[lang]:
            s = re.sub(pat, rep, s)
    # the "where to start" sentence appears in the JSON-LD answer and in the visible FAQ answer; both must change
    old, new = ex["choose_old"], ex["choose_new"]
    if old in s:
        s = s.replace(old, new)
    elif new not in s:
        raise SystemExit(f"{lang}: overview choose sentence not found")
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    g = json.loads(m.group(1))
    url = f"{SITE}/{lang}/models/{SLUG}"
    for node in g["@graph"]:
        if node.get("@type") == "ItemList":
            items = [i for i in node["itemListElement"] if i["url"] != url]
            at = next(k for k, i in enumerate(items) if i["url"].endswith("/models/kling-video-v4"))
            items.insert(at, {"@type": "ListItem", "position": 0, "name": TITLE[lang], "url": url})
            for i, it in enumerate(items, 1):
                it["position"] = i
            node["itemListElement"] = items
            node["numberOfItems"] = len(items)
    for node in g["@graph"]:
        if node.get("@type") == "Product":
            lst = next(n for n in g["@graph"] if n.get("@type") == "ItemList")
            node["offers"]["offerCount"] = len(lst["itemListElement"])
    s = s[:m.start(1)] + json.dumps(g, ensure_ascii=False) + s[m.end(1):]
    p.write_text(s, encoding="utf-8", newline="\n")


def patch_hub(lang, ex):
    p = ROOT / lang / "models" / "index.html"
    s = p.read_text(encoding="utf-8")
    url = f"/{lang}/models/{SLUG}"
    price = ex["card_price"].format(p="$0.0785")
    card = (f'        <li class="af-model"><div class="af-model-head"><span class="af-model-logo" style="background:#fff;border:1px solid #e1e6ec" aria-hidden="true">'
            f'<img src="/assets/icons/kling.svg" width="26" height="26" alt=""></span><div><h3><a href="{url}">{h(TITLE[lang])}</a></h3>'
            f'<span class="af-model-cat">Kling · {MODEL}</span></div></div><p>{h(ex["card_desc"])}</p>'
            f'<ul class="af-tags">{"".join(f"<li>{h(x)}</li>" for x in ex["card_tags"])}</ul>'
            f'<div class="af-model-foot"><span><strong>{h(price)}</strong></span>'
            f'<span class="af-model-go" aria-hidden="true">{GO[lang]}</span></div></li>\n')
    if f'href="{url}"' not in s:
        i = s.index('id="cat-kling"')
        j = s.index('<ul class="af-models">\n', i) + len('<ul class="af-models">\n')
        s = s[:j] + card + s[j:]
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    g = json.loads(m.group(1))
    full = SITE + url
    for node in g.get("@graph", [g]):
        if node.get("@type") != "ItemList":
            continue
        items = [i for i in node["itemListElement"] if i["url"] != full]
        at = next(k for k, i in enumerate(items) if i["url"].endswith("/models/kling-video-v4"))
        items.insert(at, {"@type": "ListItem", "position": 0, "name": TITLE[lang], "url": full})
        for k, it in enumerate(items, 1):
            it["position"] = k
        node["itemListElement"] = items
        node["numberOfItems"] = len(items)
    s = s[:m.start(1)] + json.dumps(g, ensure_ascii=False, indent=2) + s[m.end(1):]
    p.write_text(s, encoding="utf-8", newline="\n")


def main():
    langs = [a for a in sys.argv[1:] if a in LANGS] or list(LANGS)
    for lang in langs:
        ex = extras(lang)
        n = patch_family(lang, ex)
        patch_overview(lang, ex)
        patch_hub(lang, ex)
        print(f"{lang}: family lists updated {n}, overview and hub registered")


if __name__ == "__main__":
    main()
