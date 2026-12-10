# 专题首页（zh en ja ko es de 的 /<lang>/models/）的「按能力对比选模型」板块：视频、图片、对话三张卡片。可重复运行，结果不变。
#   位置：首屏（.af-hero）后面、「全部模型专题」列表前面，一个独立的 <section class="af-section af-guides">，标记 <!-- capability-guides --> … <!-- /capability-guides -->
#   卡片内容全部取自三个能力页自己的文案（scripts/{video,image,chat}_hub_copy/<lang>.json）：页面名 = crumb_here，厂商列表 = og.sub，能力标签 = caps 里挑 4 个的短名；
#   只有板块标题、说明和卡片底部按钮文字是这里写的（COPY）。样式写在 assets/models/hub.css 末尾，页面里的 hub.css 版本号改成 CSS_V。
#   取代了原来的 video_entry_hub.py / image_entry_hub.py / chat_entry_hub.py（首屏按钮下面叠三条文字提示，用户 2026-12-09 说位置和样式都不好看）；
#   本脚本会把那三个脚本留下的区块和样式清掉。
# 重新渲染专题首页（batch.py render hub <lang> index）或重跑 hub_dark.py 后要重跑一次本脚本。
# 用法：python scripts/hub_guides_entry.py [--check]
import html
import io
import json
import re
import sys

CSS_V = '20261209'
START = '<!-- capability-guides -->'
END = '<!-- /capability-guides -->'
OLD_BLOCKS = [('<!-- %s-api-entry -->' % n, '<!-- /%s-api-entry -->' % n) for n in ('video', 'image', 'chat')]
CSS_START = '/* 按能力对比选模型（scripts/hub_guides_entry.py 维护） */'
OLD_CSS_STARTS = ['/* 视频生成 API 能力页入口（scripts/video_entry_hub.py 维护） */', '/* 图片生成 API 能力页入口（scripts/image_entry_hub.py 维护） */']
LANGS = ('zh', 'en', 'ja', 'ko', 'es', 'de')

# 三张卡片：(能力页名, 图标, 要列的 4 个能力键)
GUIDES = [
    ('video', '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="M16 10l5-3v10l-5-3z"/>', ['t2v', 'i2v', 'multi_reference', 'native_audio']),
    ('image', '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-8 9"/>', ['t2i', 'i2i', 'inpaint', 'text_render']),
    ('chat', '<path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-5.8A8 8 0 1 1 21 12z"/><path d="M8.5 11h7M8.5 14.5h4"/>', ['tools', 'reasoning', 'long_context', 'coding']),
]

# (板块标题, 板块说明, 卡片底部按钮)
COPY = {
    'zh': ('按能力对比选模型', '不确定该用哪个模型？先看能力对比，再进专题页看价格和接入。', '查看能力对比'),
    'en': ('Compare models by capability', 'Not sure which model to use? Start with a capability comparison, then open the guide for pricing and setup.', 'Compare capabilities'),
    'ja': ('機能でモデルを比較', 'どのモデルを使うか迷ったら、まず機能比較で絞り込み、各モデルのガイドで料金と接続方法を確認できます。', '機能比較を見る'),
    'ko': ('기능별 모델 비교', '어떤 모델을 쓸지 고민된다면 기능 비교로 먼저 추리고, 모델 가이드에서 가격과 연동 방법을 확인하세요.', '기능 비교 보기'),
    'es': ('Compara modelos por capacidades', '¿No sabes qué modelo usar? Empieza por la comparativa de capacidades y abre la guía para ver precios y conexión.', 'Ver comparativa'),
    'de': ('Modelle nach Funktionen vergleichen', 'Unsicher, welches Modell passt? Starten Sie mit dem Funktionsvergleich und öffnen Sie danach die Anleitung für Preise und Anbindung.', 'Funktionen vergleichen'),
}

CSS = """/* 按能力对比选模型（scripts/hub_guides_entry.py 维护） */
.af-guides{padding-bottom:0}
.af-guides .af-section-head{margin-top:0}
.af-guides-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:20px 0 0;padding:0;list-style:none}
.af-guide{position:relative;display:flex;flex-direction:column;min-width:0;background:var(--s1);border:1px solid var(--line);border-radius:var(--r);padding:20px;transition:border-color .25s ease,background-color .25s ease,transform .25s ease}
.af-guide:hover{transform:translateY(-2px);border-color:var(--line2);border-top-color:var(--te);background:var(--s2)}
.af-guide-head{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.af-guide-head>div{min-width:0}
.af-guide-ic{flex:0 0 auto;width:44px;height:44px;border-radius:10px;display:grid;place-items:center;color:var(--te);background:rgba(71,180,182,.12);box-shadow:0 0 0 1px rgba(71,180,182,.3)}
.af-guide-ic svg{width:22px;height:22px}
.af-guide h3{margin:0;font-size:18px;line-height:1.3;font-weight:650;overflow-wrap:break-word}
.af-guide h3 a{color:var(--tx);text-decoration:none}
.af-guide h3 a::after{content:"";position:absolute;inset:0;border-radius:var(--r)}
.af-guide h3 a:focus-visible{outline:none}
.af-guide:has(h3 a:focus-visible){outline:2px solid var(--te);outline-offset:2px}
.af-guide-sub{display:block;margin-top:3px;font:500 12px/1.5 var(--mono);color:var(--mu);overflow-wrap:anywhere}
.af-guide .af-tags{margin:0 0 16px}
.af-guide-cta{display:flex;align-items:baseline;gap:6px;margin-top:auto;padding-top:14px;border-top:1px solid var(--line);font-size:14px;font-weight:600;color:var(--te)}
.af-guide-arrow{display:inline-block;transition:transform .2s ease}
.af-guide:hover .af-guide-arrow{transform:translateX(3px)}
@media (max-width:980px){.af-guides-grid{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.af-guide:hover,.af-guide:hover .af-guide-arrow{transform:none}}
"""


def esc(s):
    return html.escape(s, quote=True)


def read_copy(hub, lang):
    with io.open(f'scripts/{hub}_hub_copy/{lang}.json', encoding='utf-8') as f:
        return json.load(f)


def block(lang):
    h2, sub, cta = COPY[lang]
    cards = []
    for hub, icon, keys in GUIDES:
        c = read_copy(hub, lang)
        names = {x[0]: x[1] for x in c['caps']}
        tags = ''.join(f'<li>{esc(names[k])}</li>' for k in keys)
        cards.append(
            '          <li class="af-guide">'
            f'<div class="af-guide-head"><span class="af-guide-ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{icon}</svg></span>'
            f'<div><h3><a href="/{lang}/{hub}-api">{esc(c["crumb_here"])}</a></h3><span class="af-guide-sub">{esc(c["og"]["sub"])}</span></div></div>'
            f'<ul class="af-tags">{tags}</ul>'
            f'<span class="af-guide-cta">{esc(cta)}<span class="af-guide-arrow" aria-hidden="true">→</span></span></li>')
    return (f'{START}\n'
            '    <section class="af-section af-guides" aria-labelledby="guides-title">\n'
            f'      <div class="af-section-head"><h2 id="guides-title">{esc(h2)}</h2><p>{esc(sub)}</p></div>\n'
            '      <ul class="af-guides-grid">\n' + '\n'.join(cards) + '\n      </ul>\n'
            '    </section>\n'
            f'    {END}')


def patch_html(lang, s):
    for a, b in OLD_BLOCKS:   # 旧的三条文字提示
        s = re.sub(r'\n[ \t]*' + re.escape(a) + r'.*?' + re.escape(b), '', s, flags=re.S)
    # 连区块前后的空行一起删，还原成「</section>\n\n    <section …」，重跑不会越积越多空行
    s = re.sub(r'\n+[ \t]*' + re.escape(START) + r'.*?' + re.escape(END) + r'\n*', '\n\n', s, flags=re.S)
    m = re.search(r'<section class="af-hero">.*?</section>', s, flags=re.S)
    if not m:
        raise SystemExit(f'{lang}: 找不到 .af-hero')
    s = s[:m.end()] + '\n\n    ' + block(lang) + s[m.end():]
    s = re.sub(r'(/assets/models/hub\.css\?v=)[0-9a-z]+', r'\g<1>' + CSS_V, s)
    return s


def patch_css(css):
    nl = '\r\n' if '\r\n' in css else '\n'
    cut = min([i for i in (css.find(m) for m in OLD_CSS_STARTS + [CSS_START]) if i >= 0] or [len(css)])
    base = css[:cut].rstrip('\r\n')
    return base + nl + nl + CSS.replace('\n', nl).rstrip(nl) + nl


def main():
    check = '--check' in sys.argv
    dirty = False
    p = 'assets/models/hub.css'
    with io.open(p, encoding='utf-8', newline='') as f:
        css = f.read()
    new_css = patch_css(css)
    if new_css != css:
        dirty = True
        if not check:
            with io.open(p, 'w', encoding='utf-8', newline='') as f:
                f.write(new_css)
    print('hub.css', 'changed' if new_css != css else 'same')
    for lang in LANGS:
        p = f'{lang}/models/index.html'
        with io.open(p, encoding='utf-8', newline='') as f:
            s = f.read()
        crlf = '\r\n' in s
        t = patch_html(lang, s.replace('\r\n', '\n'))
        if crlf:
            t = t.replace('\n', '\r\n')
        if t != s:
            dirty = True
            if not check:
                with io.open(p, 'w', encoding='utf-8', newline='') as f:
                    f.write(t)
        print(lang, 'changed' if t != s else 'same')
    if check and dirty:
        sys.exit(1)


if __name__ == '__main__':
    main()
