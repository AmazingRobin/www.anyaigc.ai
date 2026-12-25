"""Share images (1200x630) for the Kling Video 4.5 Preview page: zh, en, ja, ko, es, de.

Run:   python scripts/og_kling_video_v45.py --langs=zh,en            (needs `python scripts/preview.py` running)
       python scripts/og_kling_video_v45.py --langs=ja,ko,es,de

Why not scripts/og_kling.py: that script puts an "Unlimited concurrency" tag on every image. The concurrency
of kling-video-v4.5-preview is not confirmed, so this page's images carry no concurrency claim.
No official poster or video frame is copied into the repo: the art is two CSS cards (480p draft -> 1080p final).

Texts: zh and en are written here; ja / ko / es / de come from drafts/i18n/kling-video-v45/extras-<lang>.json
(og_sub, og_cap, og_tags, og_draft, og_final). Layout check: headline, subtitle and tags must stay inside the
canvas and away from the art; the font size is reduced in 4% steps until they do, and no image is written if it
never fits. The temporary HTML is written to .playwright-mcp/og-kling45/ and removed afterwards.
"""

import glob
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://localhost:8765"
TMP = ROOT / ".playwright-mcp" / "og-kling45"
PRICE = "$0.0785"
PRICE_FINAL = "$0.2927"
SELF = {"zh": "对公 · 专票", "en": "Self-service invoices"}
FOOT = {"zh": "价格与接入指南", "en": "Pricing & integration", "ja": "料金と導入ガイド", "ko": "가격 및 연동 가이드",
        "es": "Precios e integración", "de": "Preise & Integration"}
UNIT = {"zh": "样片 {p} / 秒起", "en": "From {p} / second", "ja": "1秒 {p} から", "ko": "초당 {p}부터",
        "es": "Desde {p} / segundo", "de": "ab {p} / Sekunde"}
ZH = dict(sub="3–45 秒，音画同出。", cap="480p → 1080p", tags=["多语言对白", "首尾帧", SELF["zh"]],
          draft="样片", final="正片")
EN = dict(sub="3–45 s, native audio, draft to final.", cap="480p → 1080p", tags=["Multilingual dialogue", "First & last frame"],
          draft="Draft", final="Final")
K0 = {"zh": 1.0, "en": 1.0, "ja": 0.9, "ko": 0.88, "es": 0.9, "de": 0.88}
FONTS = '"Segoe UI","Yu Gothic UI","Meiryo","Malgun Gothic","Microsoft YaHei",Arial,sans-serif'

CSS = '''*{box-sizing:border-box}html,body{margin:0}
body{position:relative;width:1200px;height:630px;overflow:hidden;color:#141b2d;background:linear-gradient(135deg,#f8f8ff 0%,#eef0ff 55%,#dfe6ff 100%);font-family:__FONTS__}
body.ko,body.ko *{word-break:keep-all}
.top{position:absolute;left:64px;right:64px;top:44px;height:34px;display:flex;align-items:center;justify-content:space-between}
.brand{font-size:24px;font-weight:700;letter-spacing:-.4px}
.vendor{display:flex;align-items:center;gap:12px;font-size:22px;font-weight:700;color:#2f2a7c}
.vendor i{display:flex;width:34px;height:34px;border-radius:9px;background:#fff;align-items:center;justify-content:center}
.col{position:absolute;left:64px;top:110px;width:660px;height:345px;display:flex;flex-direction:column;justify-content:center}
.eyebrow{font-size:calc(17px*var(--k));font-weight:800;letter-spacing:3px;color:#5b5ef0;margin:0 0 calc(14px*var(--k))}
h1{margin:0;font-size:calc(64px*var(--k));line-height:1.08;font-weight:800;letter-spacing:-1.5px}
h1 em{display:block;font-style:normal;font-size:.62em;color:#4f46e5;letter-spacing:-.5px;margin-top:6px}
.sub{margin:calc(18px*var(--k)) 0 0;font-size:calc(30px*var(--k));line-height:1.4;color:#4a5568}
.sub b{color:#2f2a7c;font-weight:700}
.art{position:absolute;right:64px;top:100px;width:330px;height:430px}
.card{position:absolute;left:0;width:330px;height:170px;border-radius:22px;padding:22px 26px;display:flex;flex-direction:column;justify-content:space-between}
.card .tier{font-size:54px;font-weight:800;letter-spacing:-1.5px;line-height:1}
.card .kind{font-size:20px;font-weight:700;letter-spacing:.5px}
.card .p{font-size:22px;font-weight:700}
.a1{top:0;background:#fff;color:#2f2a7c;border:1px solid #d3d8f6;box-shadow:0 14px 32px rgba(60,60,160,.14)}
.a2{top:260px;background:linear-gradient(135deg,#4f46e5,#6366f1);color:#fff;box-shadow:0 16px 36px rgba(60,60,160,.3)}
.a2 .tier,.a2 .kind,.a2 .p{color:#fff}
.arrow{position:absolute;left:50%;top:196px;transform:translateX(-50%);width:54px;height:54px;border-radius:50%;background:#fff;border:1px solid #d3d8f6;display:flex;align-items:center;justify-content:center;font-size:28px;color:#4f46e5;box-shadow:0 8px 18px rgba(60,60,160,.16)}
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
  [].forEach.call(document.querySelectorAll('.card'),function(c,i){
   if(c.scrollWidth>c.clientWidth+1||c.scrollHeight>c.clientHeight+1) v.push('card'+i+' overflow');
  });
  if(Math.max(T(h1).b,T(sub).b)>tg.t-8) v.push('text hits tags');
  return v;
 }
 var k=parseFloat(root.dataset.k0), k0=k, v;
 for(;;){ root.style.setProperty('--k',k); v=viol(); if(!v.length||k<=MIN) break; k=Math.round((k-STEP)*100)/100; }
 var pre=document.createElement('pre'); pre.id='fit'; pre.style.display='none';
 pre.textContent=JSON.stringify({k0:k0,k:k,viol:v});
 document.body.appendChild(pre);
});
'''


def kling_logo():
    svg = (ROOT / "assets" / "icons" / "kling.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<title>.*?</title>", "", svg).replace('fill="currentColor"', 'fill="#0b0b12"', 1)
    return svg.replace('height="1em"', 'height="26"').replace('width="1em"', 'width="26"')


def texts(lang):
    if lang == "zh":
        return ZH
    if lang == "en":
        return EN
    ex = json.loads((ROOT / "drafts" / "i18n" / "kling-video-v45" / f"extras-{lang}.json").read_text(encoding="utf-8"))
    return dict(sub=ex["og_sub"], cap=ex["og_cap"], tags=list(ex["og_tags"]), draft=ex["og_draft"], final=ex["og_final"])


def build(lang):
    from html import escape as e
    d = texts(lang)
    price = UNIT[lang].format(p=PRICE)
    hl = {"zh": "zh-CN"}.get(lang, lang)
    unit = "/ 秒" if lang == "zh" else "/ s"
    art = (f'<div class="card a1"><span class="kind">{e(d["draft"])}</span><span class="tier">480p</span><span class="p">{PRICE} {unit}</span></div>'
           f'<div class="arrow">↓</div>'
           f'<div class="card a2"><span class="kind">{e(d["final"])}</span><span class="tier">1080p</span><span class="p">{PRICE_FINAL} {unit}</span></div>')
    return f'''<!doctype html><html lang="{hl}" data-k0="{K0[lang]}" style="--k:{K0[lang]}"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{lang}"><div class="top"><span class="brand">AnyAIGC</span><span class="vendor"><i>{kling_logo()}</i>Kling</span></div>
<div class="col"><p class="eyebrow">KLING · VIDEO API</p><h1>Kling Video 4.5<em>Preview API</em></h1><p class="sub">{e(d["sub"])} <b>{e(price)}</b></p></div>
<div class="art">{art}</div>
<div class="tags"><span class="cap">{e(d["cap"])}</span>{"".join(f"<span>{e(t)}</span>" for t in d["tags"])}</div>
<div class="rule"></div><div class="foot"><span>www.anyaigc.ai</span><span>{e(FOOT[lang])} ↗</span></div>
<script>{JS}</script></body></html>'''


def chrome():
    hits = sorted(glob.glob(os.path.expanduser("~/AppData/Local/ms-playwright/chromium-*/chrome-win*/chrome.exe")))
    if not hits:
        raise SystemExit("找不到 Playwright Chromium（~/AppData/Local/ms-playwright/chromium-*/chrome-win*/chrome.exe）")
    return hits[-1]


def run_chrome(args, url, tries=3):
    """Time out -> kill only this Chrome process tree, retry up to `tries` times.
    Do not add --user-data-dir: on this machine it makes headless Chrome hang."""
    cmd = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
           "--window-size=1280,800", "--virtual-time-budget=6000", *args, url]
    for _ in range(tries):
        pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            out, _e = pr.communicate(timeout=45)
            return out
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pr.pid)], capture_output=True)
            pr.communicate()
    return None


def render(lang):
    from PIL import Image
    TMP.mkdir(parents=True, exist_ok=True)
    hp = TMP / f"{lang}.html"
    hp.write_text(build(lang), encoding="utf-8")
    png = ROOT / "assets" / "og" / f"kling-video-v4.5-{lang}.png"
    url = f"{BASE}/.playwright-mcp/og-kling45/{lang}.html"
    try:
        r = run_chrome(["--dump-dom"], url)
        if r is None:
            return False, "Chrome 多次超时（量 DOM）"
        m = re.search(r'<pre id="fit"[^>]*>(.*?)</pre>', r.decode("utf-8", "replace"), re.S)
        if not m:
            return False, "页面没有返回自检结果（预览服务没跑？）"
        fit = json.loads(html.unescape(m.group(1)))
        if fit["viol"]:
            return False, f"缩到 {fit['k']} 仍违例：{'; '.join(fit['viol'])}"
        tmp = png.with_suffix(".tmp.png")
        tmp.unlink(missing_ok=True)
        run_chrome([f"--screenshot={tmp}"], url)
        if not tmp.exists():
            return False, "截图失败"
        Image.open(tmp).crop((0, 0, 1200, 630)).convert("RGB").save(png, optimize=True)
        tmp.unlink()
        return True, f"k0={fit['k0']} k={fit['k']} {png.stat().st_size}B"
    finally:
        hp.unlink(missing_ok=True)


def main():
    args = sys.argv[1:]
    langs = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--langs=")), ["zh", "en"])
    failed = False
    for lang in langs:
        ok, msg = render(lang)
        print(("ok   " if ok else "fail ") + f"{lang}: {msg}")
        failed = failed or not ok
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
