"""Share images (1200x630) for the Kling Image 4.0 page: zh, en, ja, ko, es, de.

Run:   python scripts/og_kling_image_v4.py --langs=ja,ko,es,de      (needs `python scripts/preview.py` running)
       python scripts/og_kling_image_v4.py --langs=zh,en            (re-cut the zh / en images)

Why not scripts/og_kling.py: that script puts an "Unlimited concurrency" tag on every image. The concurrency
limit of kling-image-v4 is not confirmed, so this page's images carry no concurrency claim.

Texts: zh and en are written here; ja / ko / es / de come from drafts/i18n/kling-image-v4/extras-<lang>.json
(og_sub, og_cap, og_tags). Layout check: headline, subtitle and tags must stay inside the canvas, away from the
art and from each other; the font size is reduced in 4% steps until they do, and no image is written if it never fits.
The temporary HTML is written to .playwright-mcp/og-kling4/ and removed afterwards.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://localhost:8765"
TMP = ROOT / ".playwright-mcp" / "og-kling4"
PRICE = "$0.0750"
SELF = {"zh": "对公 · 专票", "en": "Self-service invoices", "ja": "請求書を自分で発行", "ko": "인보이스 직접 발급",
        "es": "Facturas en consola", "de": "Rechnungen im Konto"}
FOOT = {"zh": "价格与接入指南", "en": "Pricing & integration", "ja": "料金と導入ガイド", "ko": "가격 및 연동 가이드",
        "es": "Precios e integración", "de": "Preise & Integration"}
UNIT = {"zh": "2K {p} / 张起", "en": "From {p} / image", "ja": "1枚 {p} から", "ko": "이미지당 {p}부터",
        "es": "Desde {p} / imagen", "de": "ab {p} / Bild"}
ZH = dict(sub="原生 8K、组图与电商长图。", cap="2K · 4K · 8K", tags=["多参考图", "组图与长图", SELF["zh"]])
EN = dict(sub="Native 8K, image sets, long images.", cap="2K · 4K · 8K", tags=["Multi-reference", "Image sets", "Long images"])
K0 = {"zh": 1.0, "en": 1.0, "ja": 0.9, "ko": 0.88, "es": 0.9, "de": 0.88}
FONTS = '"Segoe UI","Yu Gothic UI","Meiryo","Malgun Gothic","Microsoft YaHei",Arial,sans-serif'
# hero cards: zh uses the Chinese examples, every other language the English ones
ART = {"zh": ["hero-poster", "hero-manga", "hero-book", "hero-board"],
       "other": ["en-hero-2", "en-hero-1", "en-hero-3", "en-hero-4"]}

CSS = '''*{box-sizing:border-box}html,body{margin:0}
body{position:relative;width:1200px;height:630px;overflow:hidden;color:#141b2d;background:linear-gradient(135deg,#f8f8ff 0%,#eef0ff 55%,#dfe6ff 100%);font-family:__FONTS__}
body.ko,body.ko *{word-break:keep-all}
.top{position:absolute;left:64px;right:64px;top:44px;height:34px;display:flex;align-items:center;justify-content:space-between}
.brand{font-size:24px;font-weight:700;letter-spacing:-.4px}
.vendor{display:flex;align-items:center;gap:12px;font-size:22px;font-weight:700;color:#2f2a7c}
.vendor i{display:flex;width:34px;height:34px;border-radius:9px;background:#fff;align-items:center;justify-content:center}
.col{position:absolute;left:64px;top:110px;width:660px;height:345px;display:flex;flex-direction:column;justify-content:center}
.eyebrow{font-size:calc(17px*var(--k));font-weight:800;letter-spacing:3px;color:#5b5ef0;margin:0 0 calc(14px*var(--k))}
h1{margin:0;font-size:calc(72px*var(--k));line-height:1.08;font-weight:800;letter-spacing:-1.5px}
.sub{margin:calc(18px*var(--k)) 0 0;font-size:calc(30px*var(--k));line-height:1.4;color:#4a5568}
.sub b{color:#2f2a7c;font-weight:700}
.art{position:absolute;right:64px;top:100px;width:330px;height:430px}
.art img{position:absolute;display:block;width:158px;height:210px;object-fit:cover;border-radius:18px;box-shadow:0 16px 36px rgba(60,60,160,.22)}
.art .a1{left:0;top:0}.art .a2{left:172px;top:24px}.art .a3{left:0;top:222px}.art .a4{left:172px;top:246px}
.tags{position:absolute;left:64px;bottom:110px;display:flex;gap:12px;align-items:center}
.tags span{white-space:nowrap;font-size:calc(19px*var(--k));line-height:1.2;padding:calc(14px*var(--k)) calc(24px*var(--k));border:1px solid #d3d8f6;border-radius:999px;background:#fff;color:#2f2a7c}
.tags span.cap{background:#2f2a7c;border-color:#2f2a7c;color:#fff;font-weight:700}
.rule{position:absolute;left:64px;right:64px;bottom:68px;height:1px;background:#d7dbf3}
.foot{position:absolute;left:64px;right:64px;bottom:28px;display:flex;justify-content:space-between;font-size:17px;color:#6b7280}
'''.replace("__FONTS__", FONTS)

JS = r'''
window.addEventListener('load',function(){
 var root=document.documentElement, MIN=0.6, STEP=0.04;
 function R(el){var r=el.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}}
 function T(el){var g=document.createRange();g.selectNodeContents(el);var r=g.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}}
 function viol(){
  var v=[], q=function(s){return document.querySelector(s)};
  var h1=q('h1'), sub=q('.sub'), col=q('.col'), art=q('.art'), tags=[].slice.call(document.querySelectorAll('.tags span'));
  var cr=R(col), ar=R(art);
  [['h1',h1],['sub',sub]].forEach(function(p){
   var t=T(p[1]);
   if(t.l<0||t.t<0||t.r>1200||t.b>630) v.push(p[0]+' off canvas');
   if(t.r>cr.r+0.5) v.push(p[0]+' past column');
   if(t.t<R(q('.top')).b+8) v.push(p[0]+' under top bar');
  });
  if(T(sub).r>ar.l-16) v.push('sub touches art');
  var tg=R(q('.tags'));
  tags.forEach(function(s,i){
   var r=R(s);
   if(r.r>1136.5) v.push('tag'+i+' right margin');
   if(s.scrollWidth>s.clientWidth+1) v.push('tag'+i+' overflow');
   if(i>0&&r.l-R(tags[i-1]).r<8) v.push('tag'+i+' gap');
   if(!(r.r<ar.l-16||r.l>ar.r+16||r.b<ar.t-16||r.t>ar.b+16)) v.push('tag'+i+' too close to art');
  });
  if(Math.max(T(h1).b,T(sub).b)>tg.t-8) v.push('text hits tags');
  var bad=[].filter.call(document.images,function(i){return !i.complete||!i.naturalWidth}).length; if(bad) v.push('images not loaded '+bad);
  return v;
 }
 var k=parseFloat(root.dataset.k0), k0=k, v;
 for(;;){ root.style.setProperty('--k',k); v=viol(); if(!v.length||k<=MIN) break; k=Math.round((k-STEP)*100)/100; }
 window.__fit={k0:k0,k:k,viol:v};
});
'''


def kling_logo():
    svg = (ROOT / "assets" / "icons" / "kling.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<title>.*?</title>", "", svg).replace('fill="currentColor"', 'fill="#0b0b12"', 1)
    return svg.replace('height="1em"', 'height="26"').replace('width="1em"', 'width="26"')


def texts(lang):
    if lang == "zh":
        d = ZH
    elif lang == "en":
        d = EN
    else:
        ex = json.loads((ROOT / "drafts" / "i18n" / "kling-image-v4" / f"extras-{lang}.json").read_text(encoding="utf-8"))
        d = dict(sub=ex["og_sub"], cap=ex["og_cap"], tags=list(ex["og_tags"]))
    return d


def build(lang):
    from html import escape as e
    d = texts(lang)
    imgs = ART["zh" if lang == "zh" else "other"]
    art = "".join(f'<img class="a{i}" src="/assets/models/kling-image-v4/{n}.webp" alt="">' for i, n in enumerate(imgs, 1))
    price = UNIT[lang].format(p=PRICE)
    hl = {"zh": "zh-CN"}.get(lang, lang)
    return f'''<!doctype html><html lang="{hl}" data-k0="{K0[lang]}" style="--k:{K0[lang]}"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{lang}"><div class="top"><span class="brand">AnyAIGC</span><span class="vendor"><i>{kling_logo()}</i>Kling</span></div>
<div class="col"><p class="eyebrow">KLING · IMAGE API</p><h1>Kling Image 4.0 API</h1><p class="sub">{e(d["sub"])} <b>{e(price)}</b></p></div>
<div class="art">{art}</div>
<div class="tags"><span class="cap">{e(d["cap"])}</span>{"".join(f"<span>{e(t)}</span>" for t in d["tags"])}</div>
<div class="rule"></div><div class="foot"><span>www.anyaigc.ai</span><span>{e(FOOT[lang])} ↗</span></div>
<script>{JS}</script></body></html>'''


def main():
    from playwright.sync_api import sync_playwright
    args = sys.argv[1:]
    langs = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--langs=")), ["ja", "ko", "es", "de"])
    TMP.mkdir(parents=True, exist_ok=True)
    failed = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang in langs:
            (TMP / f"{lang}.html").write_text(build(lang), encoding="utf-8")
            pg = b.new_page(viewport={"width": 1200, "height": 630})
            pg.goto(f"{BASE}/.playwright-mcp/og-kling4/{lang}.html", wait_until="load")
            pg.wait_for_timeout(900)
            fit = pg.evaluate("window.__fit")
            # tags with the invoice label are not part of the extras for ja/ko/es/de: the layout check covers what is shown
            if fit["viol"]:
                failed.append((lang, fit))
                print(f"fail {lang}: shrunk to {fit['k']}, still {fit['viol']}")
            else:
                out = ROOT / "assets" / "og" / f"kling-image-v4-{lang}.png"
                pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
                print(f"ok   {lang}: k0={fit['k0']} k={fit['k']} {out.stat().st_size}B")
            pg.close()
            (TMP / f"{lang}.html").unlink(missing_ok=True)
        b.close()
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
