"""Share images (1200x630) for the PixVerse model pages: pixverse-video and pixverse-video-v7.

Run:   python scripts/preview.py 8774            (background; this script reads the temporary HTML through it)
       python scripts/og_pixverse.py                                  zh + en, both pages
       python scripts/og_pixverse.py --langs=zh,en --only=pixverse-video
       python scripts/og_pixverse.py --port=8774

Output: assets/og/<slug>-<lang>.png

Look: pure black, brand gradient linear-gradient(90deg,#ffa052,#e046a4 45%,#6851eb), PixVerse colour icon from
assets/icons/pixverse-color.svg (inlined once, gradient ids renamed so they are unique in the page).
No screenshots, official artwork or third-party images: the art is CSS only.
  pixverse-video     warm gradient orb + concentric rings + 360p / 540p / 720p / 1080p tags
  pixverse-video-v7  cool glow + 0.1 s ruler timeline + "3-60s" and "2K" markers

Texts live in COPY[slug][lang]; zh and en exist today. To add ja / ko / es / de later, add the four keys per page
(sub, price, tags, foot is already below) and pass --langs=ja,ko,es,de.

Layout check: headline, subtitle, price line and tags must stay inside the canvas, inside their column and away from
the art; small chips must stay inside their panel and not overlap each other. The font scale --k starts at K0 and is
reduced in 4% steps until every rule holds; if it never fits (k < 0.6) no image is written and the script exits 1.
The temporary HTML goes to .playwright-mcp/pixverse-og/ and is removed afterwards.
"""

import glob
import html
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / ".playwright-mcp" / "pixverse-og"
OUT = ROOT / "assets" / "og"
DEFAULT_PORT = 8774

FONTS = '"Segoe UI","Microsoft YaHei",Arial,sans-serif'
GRAD = "linear-gradient(90deg,#ffa052 0%,#e046a4 45%,#6851eb 100%)"

FOOT = {"zh": "价格与接入指南", "en": "Pricing & integration", "ja": "料金と導入ガイド", "ko": "가격 및 연동 가이드",
        "es": "Precios e integración", "de": "Preise & Integration"}
K0 = {"zh": 1.0, "en": 1.0, "ja": 0.92, "ko": 0.9, "es": 0.92, "de": 0.9}

COPY = {
    "pixverse-video": {
        "title": "PixVerse API",
        "variant": "warm",
        "zh": dict(sub="V3.5–V6，首尾帧、延长、多主体参考",
                   price="$0.0211 / 秒起 · 约官方 9.5 折",
                   tags=["文生 / 图生", "首尾帧", "延长", "对公 · 专票"]),
        "en": dict(sub="V3.5–V6: first/last frame, extend, multi-subject reference",
                   price="From $0.0211 / second · Save 5%",
                   tags=["Text & image to video", "First & last frame", "Extend", "Self-service invoices"]),
        "ja": dict(sub="V3.5〜V6、最初と最後のフレーム・延長・複数被写体の参照",
                   price="1秒 $0.0211 から · 公式料金より約5%低価格",
                   tags=["テキスト・画像から動画", "最初と最後のフレーム", "延長", "請求書セルフ発行"]),
        "ko": dict(sub="V3.5~V6, 첫·마지막 프레임, 연장, 다중 피사체 참조",
                   price="초당 $0.0211부터 · 공식 요금보다 약 5% 저렴",
                   tags=["텍스트·이미지로 영상 생성", "첫·마지막 프레임", "연장", "인보이스 직접 발행"]),
        "es": dict(sub="V3.5–V6: primer y último fotograma, ampliación, referencia de varios sujetos",
                   price="Desde $0.0211 por segundo · Ahorra un 5 %",
                   tags=["Texto e imagen a vídeo", "Primer y último fotograma", "Ampliación", "Facturas autoservicio"]),
        "de": dict(sub="V3.5–V6: erstes und letztes Bild, Verlängerung, Mehrfach-Motivreferenz",
                   price="Ab $0.0211 / Sekunde · 5 % sparen",
                   tags=["Text- und Bild-zu-Video", "Erstes und letztes Bild", "Verlängerung", "Rechnungen selbst erstellen"]),
    },
    "pixverse-video-v7": {
        "title": "PixVerse V7 API",
        "variant": "cool",
        "zh": dict(sub="3–60 秒，最高 2K，参考生视频",
                   price="$0.0479 / 秒起",
                   tags=["参考生视频", "原生音频", "2K", "对公 · 专票"]),
        "en": dict(sub="3–60 s, up to 2K, reference-to-video",
                   price="From $0.0479 / second",
                   tags=["Reference-to-video", "Native audio", "2K", "Self-service invoices"]),
        "ja": dict(sub="3〜60秒、最大2K、参照から動画",
                   price="1秒 $0.0479 から",
                   tags=["参照から動画", "ネイティブ音声", "2K", "請求書セルフ発行"]),
        "ko": dict(sub="3~60초, 최대 2K, 참조 기반 영상 생성",
                   price="초당 $0.0479부터",
                   tags=["참조 기반 영상 생성", "네이티브 오디오", "2K", "인보이스 직접 발행"]),
        "es": dict(sub="3–60 s, hasta 2K, vídeo a partir de referencias",
                   price="Desde $0.0479 por segundo",
                   tags=["Vídeo a partir de referencias", "Audio nativo", "2K", "Facturas autoservicio"]),
        "de": dict(sub="3–60 s, bis 2K, Video aus Referenzen",
                   price="Ab $0.0479 / Sekunde",
                   tags=["Video aus Referenzen", "Nativer Ton", "2K", "Rechnungen selbst erstellen"]),
    },
}

CSS = '''*{box-sizing:border-box}html,body{margin:0;background:#000}
body{position:relative;width:1200px;height:630px;overflow:hidden;color:#fff;background:#000;font-family:__FONTS__;-webkit-font-smoothing:antialiased}
body.ko,body.ko *{word-break:keep-all}
.top{position:absolute;left:64px;right:64px;top:40px;height:36px;display:flex;align-items:center;justify-content:space-between}
.brand{font-size:26px;font-weight:700;letter-spacing:-.3px;color:#fff;text-transform:none}
.vendor{display:flex;align-items:center;gap:11px;font-size:24px;font-weight:700;color:#fff}
.vendor svg{display:block;width:32px;height:32px}
.col{position:absolute;left:64px;top:96px;width:640px;height:360px;display:flex;flex-direction:column;justify-content:center}
.eyebrow{display:flex;align-items:center;gap:12px;margin:0 0 calc(18px*var(--k));font-size:calc(16px*var(--k));font-weight:700;letter-spacing:.24em;color:rgba(255,255,255,.62)}
.eyebrow::before{content:"";width:26px;height:3px;border-radius:2px;background:__GRAD__;flex:none}
h1{margin:0;font-size:calc(68px*var(--k));line-height:1.1;font-weight:800;letter-spacing:-1.5px;color:#fff}
.sub{margin:calc(18px*var(--k)) 0 0;font-size:calc(28px*var(--k));line-height:1.4;color:rgba(255,255,255,.72)}
.price{align-self:flex-start;margin:calc(22px*var(--k)) 0 0;font-size:calc(30px*var(--k));line-height:1.3;font-weight:800;color:#ec5fb6;
  background:__PGRAD__;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.art{position:absolute;right:64px;top:96px;width:400px;height:366px}
.glow{position:absolute;border-radius:50%;pointer-events:none}
.chip{position:absolute;z-index:3;display:inline-flex;align-items:center;gap:9px;padding:8px 16px;border:1px solid rgba(255,255,255,.22);border-radius:999px;
  background:rgba(0,0,0,.68);font-size:20px;font-weight:600;line-height:1.2;color:#fff;white-space:nowrap;font-variant-numeric:tabular-nums}
.chip::before{content:"";width:8px;height:8px;border-radius:50%;background:__GRAD__;flex:none}
/* warm: orb */
.orb{position:absolute;left:35px;top:18px;width:330px;height:330px;border-radius:50%;isolation:isolate}
.orb .ball{position:absolute;inset:19%;z-index:1;border-radius:50%;background:radial-gradient(circle at 32% 26%,#ffe0c2 0,#ffa052 16%,#e046a4 52%,#6851eb 88%,#2d1f7a 100%)}
.orb .rings{position:absolute;inset:0;z-index:0;border-radius:50%;background:
  radial-gradient(circle closest-side,transparent 98.2%,rgba(255,255,255,.26) 98.8%,transparent 99.6%),
  radial-gradient(circle closest-side,transparent 77%,rgba(255,255,255,.2) 77.7%,transparent 78.6%),
  radial-gradient(circle closest-side,transparent 57%,rgba(255,255,255,.22) 57.8%,transparent 58.8%),
  radial-gradient(circle closest-side,rgba(224,70,164,.26),rgba(104,81,235,.1) 60%,transparent 72%)}
.play{position:absolute;left:50%;top:50%;z-index:2;width:70px;height:70px;margin:-35px 0 0 -35px;border-radius:50%;background:rgba(0,0,0,.5);border:1px solid rgba(255,255,255,.36);display:flex;align-items:center;justify-content:center}
.play svg{display:block;width:26px;height:26px;margin-left:4px}
.c1{top:9%;left:0}.c2{top:27%;right:-4%}.c3{top:58%;left:-5%}.c4{bottom:4%;right:3%}
/* cool: timeline panel */
.panel{position:absolute;left:0;top:43px;width:400px;height:280px;z-index:1;overflow:hidden;border:1px solid rgba(255,255,255,.16);border-radius:28px;
  background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.012) 60%),#07070a}
.panel .chip{font-size:21px}
.panel .hd1{top:18px;left:22px}.panel .hd2{top:18px;right:22px}
.panel .mk{padding:5px 12px;gap:7px;font-family:ui-monospace,Consolas,"SFMono-Regular","Liberation Mono",monospace;font-size:17px;font-weight:600}
.panel .mk::before{width:7px;height:7px}
.panel .mk1{top:66px;left:16px}.panel .mk2{top:102px;left:136px}
.pin{position:absolute;z-index:1;width:1px;background:linear-gradient(180deg,rgba(255,255,255,.1),rgba(255,255,255,.6))}
.pin::after{content:"";position:absolute;left:50%;bottom:-4px;width:8px;height:8px;margin-left:-4px;border-radius:2px;transform:rotate(45deg);background:linear-gradient(135deg,#ffa052,#e046a4 55%,#6851eb)}
.seg{position:absolute;height:22px;border-radius:7px;opacity:.92}
.o{background:linear-gradient(90deg,#ffa052,#ff8a6a)}.m{background:linear-gradient(90deg,#e046a4,#f06bbd)}.i{background:linear-gradient(90deg,#6851eb,#8470ff)}
.lane{position:absolute;left:24px;right:24px}
.l1{top:150px;height:22px}.l2{top:180px;height:22px}
.ruler{position:absolute;left:24px;right:24px;top:226px;height:20px;
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);
  background:
    linear-gradient(rgba(255,255,255,.4),rgba(255,255,255,.4)) 0 0/100% 1px no-repeat,
    repeating-linear-gradient(90deg,rgba(255,255,255,.7) 0 1px,transparent 1px 64px) 0 0/100% 18px no-repeat,
    repeating-linear-gradient(90deg,rgba(255,255,255,.36) 0 1px,transparent 1px 6.4px) 0 0/100% 9px no-repeat}
.playhead{position:absolute;z-index:2;left:256px;top:62px;width:2px;height:190px;margin-left:-1px;background:linear-gradient(180deg,#fff,#f678c8 12%,rgba(246,120,200,.9));border-radius:1px}
.playhead::before{content:"";position:absolute;left:50%;top:-5px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:#fff;box-shadow:0 0 14px rgba(246,120,200,.9)}
/* tags, rule, foot */
.tags{position:absolute;left:64px;top:482px;display:flex;gap:12px;align-items:center}
.tags span{display:inline-flex;align-items:center;gap:10px;white-space:nowrap;font-size:calc(20px*var(--k));line-height:1.2;padding:calc(13px*var(--k)) calc(22px*var(--k));border:1px solid rgba(255,255,255,.2);border-radius:999px;background:rgba(255,255,255,.05);color:rgba(255,255,255,.9)}
.tags span::before{content:"";width:8px;height:8px;border-radius:50%;background:__GRAD__;flex:none}
.tags span.biz{border-color:transparent;background:linear-gradient(#0a0a0c,#0a0a0c) padding-box,__GRAD__ border-box;color:#fff;font-weight:600}
.rule{position:absolute;left:64px;right:64px;top:562px;height:1px;background:rgba(255,255,255,.14)}
.foot{position:absolute;left:64px;right:64px;top:580px;display:flex;justify-content:space-between;font-size:17px;line-height:1.3;color:rgba(255,255,255,.58)}
'''

JS = r'''
window.addEventListener('load',function(){
 var root=document.documentElement, MIN=0.6, STEP=0.04, q=function(s){return document.querySelector(s)}, qa=function(s){return [].slice.call(document.querySelectorAll(s))};
 function R(el){var r=el.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}}
 function T(el){var g=document.createRange();g.selectNodeContents(el);var r=g.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}}
 function hit(a,b,m){return !(a.r+m<=b.l||a.l-m>=b.r||a.b+m<=b.t||a.t-m>=b.b)}
 function viol(){
  var v=[], col=R(q('.col')), art=R(q('.art')), top=R(q('.top')), tg=R(q('.tags')), rule=R(q('.rule'));
  [['eyebrow','.eyebrow'],['h1','h1'],['sub','.sub'],['price','.price']].forEach(function(p){
   var t=T(q(p[1]));
   if(t.l<63.5||t.t<0||t.r>1200-40||t.b>630) v.push(p[0]+' off canvas');
   if(t.r>col.r+0.5) v.push(p[0]+' past column');
   if(hit(t,art,16)) v.push(p[0]+' touches art');
   if(t.t<top.b+8) v.push(p[0]+' under top bar');
   if(t.b>tg.t-10) v.push(p[0]+' hits tags');
  });
  var tags=qa('.tags span');
  tags.forEach(function(s,i){
   var r=R(s);
   if(r.r>1136.5||r.l<63.5) v.push('tag'+i+' margin');
   if(s.scrollWidth>s.clientWidth+1) v.push('tag'+i+' overflow');
   if(i>0&&r.l-R(tags[i-1]).r<8) v.push('tag'+i+' gap');
   if(hit(r,art,12)) v.push('tag'+i+' touches art');
   if(r.b>rule.t-10) v.push('tag'+i+' hits rule');
  });
  var chips=qa('.chip');
  chips.forEach(function(c,i){
   var r=R(c), bd=R(c.closest('.bound'));
   if(r.l<bd.l+2||r.r>bd.r-2||r.t<bd.t+2||r.b>bd.b-2) v.push('chip"'+c.textContent+'" outside its box');
   if(c.scrollWidth>c.clientWidth+1) v.push('chip"'+c.textContent+'" overflow');
   for(var j=i+1;j<chips.length;j++) if(hit(r,R(chips[j]),4)) v.push('chips "'+c.textContent+'" / "'+chips[j].textContent+'" overlap');
   qa('.play,.playhead').forEach(function(a){ if(hit(r,R(a),6)) v.push('chip"'+c.textContent+'" over '+a.className); });
  });
  var tp=R(q('.top')), ft=R(q('.foot'));
  if(tp.l<0||tp.r>1200||ft.r>1200||ft.b>630) v.push('top/foot off canvas');
  return v;
 }
 var k=parseFloat(root.dataset.k0), k0=k, v;
 for(;;){ root.style.setProperty('--k',k); v=viol(); if(!v.length||k<=MIN) break; k=Math.round((k-STEP)*100)/100; }
 var m={}; ['h1','.sub','.price','.eyebrow'].forEach(function(s){var t=T(q(s)); m[s]=Math.round(t.r)+'/'+Math.round(t.b)});
 var tg=qa('.tags span'); m.tags=Math.round(R(tg[tg.length-1]).r)+'/'+Math.round(R(q('.tags')).b);
 m.col=Math.round(R(q('.col')).r)+' art.l='+Math.round(R(q('.art')).l);
 var pre=document.createElement('pre'); pre.id='fit'; pre.style.display='none';
 pre.textContent=JSON.stringify({k0:k0,k:k,viol:v,m:m});
 document.body.appendChild(pre);
});
'''

PLAY = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3.6v16.8a1 1 0 0 0 1.5.86l14-8.4a1 1 0 0 0 0-1.72l-14-8.4A1 1 0 0 0 6 3.6z" fill="#fff"/></svg>')


def logo():
    """pixverse-color.svg, inlined once; gradient ids renamed so they stay unique in the page."""
    svg = (ROOT / "assets" / "icons" / "pixverse-color.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<title>.*?</title>", "", svg)
    svg = svg.replace("lobe-icons-pix-verse-0-_R_0_", "pvg0").replace("lobe-icons-pix-verse-1-_R_0_", "pvg1")
    svg = svg.replace('height="1em"', 'height="32"').replace('width="1em"', 'width="32"')
    assert svg.count('id="pvg0"') == 1 and svg.count('id="pvg1"') == 1
    return svg


def art_warm(d):
    return ('<div class="art bound">'
            '<div class="glow" style="inset:-8% -10% 6% -6%;background:radial-gradient(circle at 52% 48%,rgba(224,70,164,.30),rgba(104,81,235,.12) 46%,rgba(0,0,0,0) 68%)"></div>'
            '<div class="glow" style="inset:-6% 24% 40% -14%;background:radial-gradient(circle at 50% 50%,rgba(255,160,82,.22),rgba(255,160,82,.06) 50%,rgba(0,0,0,0) 70%)"></div>'
            '<div class="orb"><div class="rings"></div><div class="ball"></div>'
            f'<div class="play">{PLAY}</div>'
            '<span class="chip c1">360p</span><span class="chip c2">540p</span><span class="chip c3">720p</span><span class="chip c4">1080p</span>'
            '</div></div>')


def art_cool(d):
    x = lambda t: 24 + t * 352
    return ('<div class="art">'
            '<div class="glow" style="inset:-10% 14% 18% -12%;background:radial-gradient(circle at 40% 40%,rgba(104,81,235,.5),rgba(104,81,235,.14) 48%,rgba(0,0,0,0) 70%)"></div>'
            '<div class="glow" style="inset:22% -10% -10% 20%;background:radial-gradient(circle at 55% 55%,rgba(224,70,164,.4),rgba(224,70,164,.1) 50%,rgba(0,0,0,0) 70%)"></div>'
            '<div class="panel bound">'
            '<span class="chip hd1">3–60s</span><span class="chip hd2">2K</span>'
            '<span class="chip mk mk1">[0.1s]</span><span class="chip mk mk2">[0.5s]</span>'
            f'<i class="pin" style="left:{x(.12):.0f}px;top:98px;height:48px"></i><i class="pin" style="left:{x(.46):.0f}px;top:134px;height:12px"></i>'
            '<div class="lane l1"><i class="seg o" style="left:9%;width:22%"></i><i class="seg m" style="left:34%;width:29%"></i><i class="seg i" style="left:66%;width:25%"></i></div>'
            '<div class="lane l2"><i class="seg i" style="left:17%;width:27%"></i><i class="seg o" style="left:47%;width:11%"></i><i class="seg m" style="left:61%;width:25%"></i></div>'
            '<div class="ruler"></div><i class="playhead"></i>'
            '</div></div>')


def build(slug, lang):
    from html import escape as e
    c = COPY[slug]
    if lang not in c:
        raise SystemExit(f"{slug}: no copy for '{lang}' yet; add COPY['{slug}']['{lang}']")
    d = c[lang]
    pgrad = "linear-gradient(90deg,#b3a6ff,#f06bbd)" if c["variant"] == "cool" else "linear-gradient(90deg,#ffa052,#ec5fb6)"
    css = CSS.replace("__FONTS__", FONTS).replace("__GRAD__", GRAD).replace("__PGRAD__", pgrad)
    art = art_cool(d) if c["variant"] == "cool" else art_warm(d)
    hl = {"zh": "zh-CN"}.get(lang, lang)
    tags = "".join(f'<span class="{"biz" if i == len(d["tags"]) - 1 else ""}">{e(t)}</span>' for i, t in enumerate(d["tags"]))
    return f'''<!doctype html><html lang="{hl}" data-k0="{K0[lang]}" style="--k:{K0[lang]}"><head><meta charset="utf-8"><style>{css}</style></head>
<body class="{lang}"><div class="top"><span class="brand">AnyAIGC</span><span class="vendor">{logo()}PixVerse</span></div>
<div class="col"><p class="eyebrow">VIDEO API</p><h1>{e(c["title"])}</h1><p class="sub">{e(d["sub"])}</p><p class="price">{e(d["price"])}</p></div>
{art}
<div class="tags">{tags}</div>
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
    cmd = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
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


def render(slug, lang, base):
    from PIL import Image
    TMP.mkdir(parents=True, exist_ok=True)
    hp = TMP / f"{slug}-{lang}.html"
    hp.write_text(build(slug, lang), encoding="utf-8")
    png = OUT / f"{slug}-{lang}.png"
    url = f"{base}/.playwright-mcp/pixverse-og/{slug}-{lang}.html"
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
        im = Image.open(tmp)
        if im.size[0] < 1200 or im.size[1] < 630:
            tmp.unlink()
            return False, f"截图只有 {im.size}，不足 1200x630"
        OUT.mkdir(parents=True, exist_ok=True)
        im.crop((0, 0, 1200, 630)).convert("RGB").save(png, optimize=True)
        tmp.unlink()
        return True, f"k0={fit['k0']} k={fit['k']} 右边界/下边界 {fit['m']}"
    finally:
        hp.unlink(missing_ok=True)


def verify(slug, lang, started):
    """Dark-image sanity check on the written file."""
    from PIL import Image
    png = OUT / f"{slug}-{lang}.png"
    if not png.exists():
        return False, "文件不存在"
    st = png.stat()
    im = Image.open(png).convert("RGB")
    px = im.load()
    avg = lambda cx, cy, r=3: tuple(sum(px[x, y][i] for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)) / (2 * r + 1) ** 2 for i in range(3))
    tl, ce = px[0, 0], avg(600, 315)
    small = im.resize((120, 63))
    lum = sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in small.getdata()) / (120 * 63)
    probs = []
    if im.size != (1200, 630):
        probs.append(f"尺寸 {im.size}")
    if st.st_mtime < started - 1:
        probs.append("修改时间早于本次出图（可能写回旧图）")
    if not 50_000 <= st.st_size <= 400_000:
        probs.append(f"文件大小 {st.st_size} 不在 50-400 KB")
    if min(tl) > 235 or min(ce) > 235:
        probs.append(f"左上 {tl} 或中心 {tuple(round(c) for c in ce)} 接近纯白")
    if lum >= 60:
        probs.append(f"平均亮度 {lum:.1f} >= 60")
    info = f"{im.size[0]}x{im.size[1]} {st.st_size / 1024:.0f}KB mtime={time.strftime('%H:%M:%S', time.localtime(st.st_mtime))} 左上={tl} 中心≈{tuple(round(c) for c in ce)} 平均亮度={lum:.1f}"
    return (not probs), info + ("" if not probs else " | 问题：" + "; ".join(probs))


def main():
    args = sys.argv[1:]
    opt = lambda name, default: next((a.split("=", 1)[1] for a in args if a.startswith(f"--{name}=")), default)
    langs = opt("langs", "zh,en").split(",")
    only = opt("only", "").split(",") if opt("only", "") else list(COPY)
    base = f"http://localhost:{opt('port', DEFAULT_PORT)}"
    started = time.time()
    failed = False
    for slug in only:
        if slug not in COPY:
            raise SystemExit(f"未知页面 {slug}，可选：{', '.join(COPY)}")
        for lang in langs:
            ok, msg = render(slug, lang, base)
            print(("ok   " if ok else "fail ") + f"{slug}-{lang}: {msg}")
            if ok:
                ok2, info = verify(slug, lang, started)
                print(("     " if ok2 else "WARN ") + info)
                ok = ok and ok2
            failed = failed or not ok
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
