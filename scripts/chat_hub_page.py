# -*- coding: utf-8 -*-
"""「对话大模型 API」能力分类页生成器：/<lang>/chat-api（有文案文件的语言才生成）。

用法：cd scripts && PYTHONIOENCODING=utf-8 python chat_hub_page.py     # 生成所有已有文案的语言，并更新 sitemap.xml
数据：scripts/chat_hub_copy/data.json（由 scripts/chat_hub_publish.py 从 drafts/chat-hub/research/ 并入：能力、出处、引文）
文案：scripts/chat_hub_copy/<lang>.json（只有页面自己的说明文字；能力的有无来自 data.json，不手写）
样式：assets/models/enterprise.css（顶栏、卡片、FAQ、页脚、代码块）+ video-hub.css（能力表、版本对比、价格表，三个能力页共用 vh- 类名）+ chat-hub.css
企业接入、支付方式、信任与保障、开票 FAQ 直接复用 enterprise_page / switch_pages 的函数和文案，口径和其他页一致。

文案里 {n}：disc_fmt 和 official_promo 在中文页是「折」数（5 = 5 折），其他语言页是百分比（50 = 50% off），译文要写 %。

内容原则（同视频页、图片页）：
  * 能力只写官方资料读到的：yes 需要出处和引文，官方没写明就按不支持处理，页面上显示「—」，不替厂商补。
  * 不排名、不写「最强 / 第一」。
  * 价格取自各型号专题页 JSON-LD 的输入、输出价（每百万 Token，取基础档），实时价格以模型广场为准。
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enterprise_page as ep  # noqa: E402
import switch_pages as sp  # noqa: E402
from chat_hub_publish import NO_PAGE_OK  # noqa: E402

ROOT, SITE, REG, PRICING, SUPPORT, CONSOLE, DOCS = sp.ROOT, sp.SITE, sp.REG, sp.PRICING, sp.SUPPORT, sp.CONSOLE, sp.DOCS
H, plain = sp.H, sp.plain
DATE = '2026-12-09'
VER = '20261209a'
VHVER = '20261207c'   # video-hub.css 的版本号（共用 vh- 类名）；改了 video-hub.css 要同步
LANGS, HL, OGL, NATIVE, SHORT = sp.LANGS, sp.HL, sp.OGL, sp.NATIVE, sp.SHORT
NAME = 'chat-api'
SENT_SEP = {'zh': '。', 'ja': '。'}   # 句子之间的分隔：中日用「。」，其他语言用「. 」
COPY_DIR = os.path.join(ROOT, 'scripts', 'chat_hub_copy')
LOGO = ep.LOGO
CAP_KEYS = ['tools', 'structured', 'reasoning', 'vision', 'av', 'search', 'long_context', 'cache', 'coding']
ICONS = {'claude': 'claude-color.svg', 'gpt': 'openai.svg', 'gemini': 'gemini-color.svg', 'grok': 'grok.svg', 'deepseek': 'deepseek-color.svg',
         'qwen': 'qwen.svg', 'kimi': 'kimi-color.svg', 'glm': 'zhipu-color.svg', 'doubao': 'bytedance-color.svg', 'minimax': 'minimax-color.svg',
         'mimo': 'xiaomimimo.svg', 'hy4': 'hunyuan-color.svg'}


def fam_name(c, key):
    return c['family'][key]['name']


def fam_vendor(c, key):
    return c['family'][key]['vendor']


_AFF = re.compile(r'<a\b[^>]*\bhref="[^"]*[?&]aff=oOK7[^"]*"[^>]*>')


def mark_sponsored(html_):
    """带推广参数（aff=）的链接加 rel="sponsored"（Google 对联盟链接的要求）；已有 rel 的在前面补上，新开窗口的补 noopener。"""
    def fix(m):
        tag = m.group(0)
        r = re.search(r' rel="([^"]*)"', tag)
        if r:
            toks = r.group(1).split()
            if 'sponsored' in toks:
                return tag
            return tag.replace(r.group(0), ' rel="' + ' '.join(['sponsored'] + toks) + '"')
        add = 'sponsored noopener' if 'target="_blank"' in tag else 'sponsored'
        return tag[:-1] + f' rel="{add}">'
    return _AFF.sub(fix, html_)


# ---------------------------------------------------------------- 数据
def available():
    return [l for l in LANGS if os.path.isfile(os.path.join(COPY_DIR, l + '.json'))]


# 「去使用」链接：跳到模型广场按型号名筛选。默认用专题页 slug 当关键词（广场按子串匹配，doubao-seed-2-1-pro 能筛出带日期后缀的型号）；
# 专题页 slug 和广场型号名对不上的写在这里（值以 & 开头的整段追加到 PRICING 后面）。2026-12-08 在浏览器里逐个验证过。
USE_KW = {
    # 广场里没有单独的型号条目：链到同系列的筛选结果（2026-12-08 在浏览器里验证过其余型号的关键词都能筛出）
    'grok-4-20-reasoning': 'grok-4', 'doubao-seed-2-0-mini': 'doubao-seed-2-0',
}
NAME_FIX = {}


def use_url(slug):
    kw = USE_KW.get(slug, slug)
    return PRICING + (kw if kw.startswith('&') else '&keyword=' + kw)


def use_link(slug, c, cls='vh-use', name=''):
    al = f' aria-label="{H(c["use_label"])} {H(name)}"' if name else ''
    return f'<a class="{cls}" href="{H(use_url(slug))}" target="_blank" rel="noopener"{al}>{H(c["use_label"])}<span aria-hidden="true"> →</span></a>'


def load_data(c=None):
    """调研数据（data.json）。c 是某个语言的文案：能力补充说明取自 c['details']（键「slug|能力」），没写的显示「官方写明支持」一类默认说明。"""
    d = json.load(io.open(os.path.join(COPY_DIR, 'data.json'), encoding='utf-8'))
    det = (c or {}).get('details', {})
    for f in d['families']:   # 不在 AnyAIGC 上的官方型号（如 Hailuo 2.3）没有专题页和价格，不放进本页；NO_PAGE_OK 里的型号价格在广场，页面上名字不带链接
        f['models'] = [m for m in f['models'] if m['site_slug'] in NO_PAGE_OK or os.path.isfile(os.path.join(ROOT, 'zh', 'models', m['site_slug'] + '.html'))]
        for m in f['models']:
            m['name'] = NAME_FIX.get(m['site_slug'], m['name'])
            for k, v in m['caps'].items():
                v['detail'] = det.get(f"{m['site_slug']}|{k}", '')
    return d


def merged(f):
    """对话页不合并同一代的多个档位（Opus / Sonnet / Haiku 的能力、价格都不同），原样返回。"""
    return f['models']


def name_html(m, lang):
    """型号名（带专题页链接）；合并后的版本写成「前缀 + 各型号链接」。"""
    if m.get('members'):
        links = ' · '.join(f'<a href="{model_page(lang, slug)}">{H(label)}</a>' if model_page(lang, slug) else H(label) for label, slug in m['members'])
        return f'{H(m["prefix"])} {links}'
    link = model_page(lang, m['site_slug'])
    return f'<a href="{link}">{H(m["name"])}</a>' if link else H(m['name'])


def load_copy(lang):
    """企业接入、信任、FAQ 外壳等文案取自企业页文案；图片页自己的文案覆盖同名键。"""
    base = json.load(io.open(os.path.join(ep.COPY_DIR, lang + '.json'), encoding='utf-8'))
    own = json.load(io.open(os.path.join(COPY_DIR, lang + '.json'), encoding='utf-8'))
    return ep.fill({**base, **own}, lang)


def page_url(lang):
    return f'{SITE}/{lang}/{NAME}'


def og_url(lang):
    return f'{SITE}/assets/og/{NAME}-{lang}.png'


def model_page(lang, slug):
    rel = f'{lang}/models/{slug}.html'
    return f'/{lang}/models/{slug}' if os.path.isfile(os.path.join(ROOT, rel)) else None


IN_RE = re.compile(r'输入|\binput\b', re.I)      # 专题页的价格条目名有的是英文（如 Qwen3.8 Max input），中英文页都按两种写法识别
OUT_RE = re.compile(r'输出|\boutput\b', re.I)
SKIP_RE = re.compile('缓存|写入|音频|cache|cached|write|audio|image|图片', re.I)


def token_prices(slug, lang='zh'):
    """从专题页 JSON-LD 取每百万 Token 的输入价和输出价：(输入, 输出, 币种)。按「最后一个 · 之后」的文字判断是输入还是输出，
    跳过缓存、音频、图片条目；分档定价（上下文长度、输入长度分档）取第一档（基础档）。中文页读 zh 专题页，其他语言读 en 专题页。"""
    src = 'zh' if lang == 'zh' else 'en'
    t = io.open(os.path.join(ROOT, src, 'models', slug + '.html'), encoding='utf-8').read()
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))['@graph']
    offs = next(x for x in g if x.get('@type') == 'Product')['offers'].get('offers', [])
    got = {}
    for o in offs:
        name = o['name']
        if SKIP_RE.search(name):
            continue
        tail = re.split(r'[·]', name)[-1]
        kind = 'out' if OUT_RE.search(tail) else 'in' if IN_RE.search(tail) else None
        if kind and kind not in got:
            got[kind] = (o['price'], o['priceCurrency'])
    assert 'in' in got and 'out' in got, (slug, [o['name'] for o in offs])
    return got['in'][0], got['out'][0], got['in'][1]


def host(u):
    return re.sub(r'^https?://(www[.])?', '', u).split('/')[0]


def money(price, cur):
    return ('¥' if cur == 'CNY' else '$') + price


def models_flat(data):
    out = []
    for f in data['families']:
        for m in f['models']:
            out.append((f['key'], m))
    return out


def yes(m, cap):
    return m['caps'][cap]['state'] == 'yes'


# ---------------------------------------------------------------- 页面各部分
def menu(lang, kind):
    others = [l for l in available() if l != lang]
    if not others:
        return ''
    items = ''.join(f'<li><a href="/{l}/{NAME}" hreflang="{HL[l]}" lang="{HL[l]}">{NATIVE[l]}</a></li>' for l in others)
    label = NATIVE[lang] if kind == 'foot' else SHORT[lang]
    extra = ' lang-menu--foot' if kind == 'foot' else ''
    return (f'<details class="lang-menu{extra}"><summary aria-label="Language: {NATIVE[lang]}">{label}</summary>'
            f'<ul class="lang-menu-list">{items}</ul></details>')


def drawer_langs(lang):
    others = [l for l in available() if l != lang]
    if not others:
        return ''
    return '<div class="drawer-lang">' + ''.join(f'<a href="/{l}/{NAME}" hreflang="{HL[l]}" lang="{HL[l]}">{NATIVE[l]}</a>' for l in others) + '</div>'


def faq_items(c, lang):
    return sp.faq_items(c, lang)


def head(c, lang):
    me = page_url(lang)
    avail = available()
    alts = ''.join(f'<link rel="alternate" hreflang="{HL[l]}" href="{page_url(l)}">\n' for l in avail)
    alts += f'<link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}">\n'
    graph = [
        {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'AnyAIGC', 'url': f'{SITE}/', 'logo': f'{SITE}/assets/home/logo-512.png'},
        {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'AnyAIGC', 'publisher': {'@id': f'{SITE}/#org'}},
        {'@type': 'WebPage', '@id': me + '#webpage', 'url': me, 'name': c['title'], 'description': c['desc'], 'inLanguage': c['html_lang'], 'datePublished': DATE,
         'isPartOf': {'@id': f'{SITE}/#website'}, 'breadcrumb': {'@id': me + '#breadcrumb'}, 'dateModified': DATE},
        {'@type': 'BreadcrumbList', '@id': me + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': c['crumb_home'], 'item': f'{SITE}{ep.home(lang)}'},
            {'@type': 'ListItem', 'position': 2, 'name': c['crumb_here'], 'item': me}]},
        {'@type': 'FAQPage', '@id': me + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in faq_items(c, lang)]},
    ]
    items = []
    for f in load_data()['families']:
        for m in f['models']:
            if not model_page(lang, m['site_slug']):   # 没有专题页的型号（Qwen4 Max）不进结构化数据，免得列出打不开的地址
                continue
            items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': m['name'], 'url': f'{SITE}/{lang}/models/{m["site_slug"]}'})
    graph.append({'@type': 'ItemList', '@id': me + '#models', 'name': c['h1_a'] + c['h1_b'], 'numberOfItems': len(items), 'itemListElement': items})
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=2)
    return f'''<!doctype html>
<html lang="{c['html_lang']}" class="no-js" data-scrollbar="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{H(c['title'], quote=False)}</title>
<meta name="description" content="{H(c['desc'])}">
<meta name="keywords" content="{H(c['keywords'])}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#0f0b0a">
<link rel="canonical" href="{me}">
{alts}<link rel="icon" href="/favicon.ico">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AnyAIGC">
<meta property="og:locale" content="{OGL[lang]}">
<meta property="og:url" content="{me}">
<meta property="og:title" content="{H(c['title'])}">
<meta property="og:description" content="{H(c['desc'])}">
<meta property="og:image" content="{og_url(lang)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{H(c['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{H(c['title'])}">
<meta name="twitter:description" content="{H(c['desc'])}">
<meta name="twitter:image" content="{og_url(lang)}">
<link rel="stylesheet" href="/assets/models/scrollbar.css?v={sp.SB_VER}">
<link rel="stylesheet" href="/assets/models/lang-menu.css?v={sp.LM_CSS_VER}">
<link rel="stylesheet" href="/assets/models/enterprise.css?v={ep.VER}">
<link rel="stylesheet" href="/assets/models/video-hub.css?v={VHVER}">
<link rel="stylesheet" href="/assets/models/chat-hub.css?v={VER}">
<script type="application/ld+json">
{ld}
</script>
</head>
'''


def nav(c, lang):
    links = ''.join(f'<a href="{u}">{H(n)}</a>' for n, u in c['nav'])
    dl = ''.join(f'<a class="dl" href="{u}" data-close-drawer>{H(n)}</a>' for n, u in c['nav'])
    return f'''<a class="skip" href="#main">{H(c['skip'])}</a>
<nav class="nav" id="nav" aria-label="{H(c['nav_aria'])}">
  <a class="logo" href="{ep.home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC"></a>
  <div class="nav-lk">{links}<a class="nav-doc" href="{DOCS}" target="_blank" rel="noopener">{H(c['doc_link'])}</a></div>
  <div class="nav-r">
    {menu(lang, 'nav')}<a class="btn emph sm" href="{SUPPORT}">{H(c['contact'])}</a>
    <a class="btn primary sm" href="{REG}">{H(c['get_key'])}</a>
    <a class="btn ghost sm" href="{CONSOLE}">{H(c['login'])}</a>
    <button class="hamburger" id="ham" type="button" aria-label="{H(c['menu_open'])}" aria-expanded="false" aria-controls="drawer"><span></span><span></span><span></span></button>
  </div>
</nav>
<div class="drawer-mask" id="mask"></div>
<aside class="drawer" id="drawer" aria-label="{H(c['menu_lbl'])}">
  <div class="drawer-hd"><a class="logo" href="{ep.home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC"></a><button class="drawer-x" type="button" data-close-drawer aria-label="{H(c['menu_close'])}">×</button></div>
  {dl}<a class="dl" href="{DOCS}" target="_blank" rel="noopener">{H(c['doc_link'])}</a>
  <a class="btn emph" href="{SUPPORT}">{H(c['contact'])}</a>
  <a class="btn primary" href="{REG}">{H(c['get_key'])}</a>
  <a class="btn ghost" href="{CONSOLE}">{H(c['login'])}</a>
  {drawer_langs(lang)}
</aside>
'''


def hero(c, data, lang):
    ms = models_flat(data)
    long_n = sum(1 for _, m in ms if yes(m, 'long_context'))
    stats = [(str(len(ms)), c['stat_models']), (str(len(data['families'])), c['stat_vendors']), (str(len(CAP_KEYS)), c['stat_caps']),
             (str(long_n), c['stat_long']), (c['stat_key_b'], c['stat_key'])]
    st = ''.join(f'<div class="st{" hl" if i == 0 else ""}"><b>{H(b)}</b><span>{H(s)}</span></div>' for i, (b, s) in enumerate(stats))
    code = (f'<figure class="e-code"><figcaption><b>{H(c["hero_code_title"])}</b>'
            f'<button class="e-copy" type="button" aria-controls="code-hero" data-done="{H(c["copied"])}">{H(c["copy"])}</button></figcaption>'
            f'<pre id="code-hero"><code>{sp.hl(c["hero_code"])}</code></pre></figure>')
    return f'''<header class="hero vh-hero" id="top">
  <div class="wrap">
    <div class="vh-hero-grid">
      <div class="vh-hero-l">
        <nav class="vh-crumb" aria-label="breadcrumb"><a href="{ep.home(lang)}">{H(c['crumb_home'])}</a> / <span>{H(c['crumb_here'])}</span></nav>
        <span class="tag">{H(c['hero_tag'])}</span>
        <h1><span class="ent">{H(c['h1_a'])}</span>{H(c['h1_b'])}</h1>
        <p class="lead">{c['lead'].replace('{n}', str(len(ms)))}</p>
        <div class="hero-cta"><a class="btn primary" href="{REG}">{H(c['get_key'])}</a><a class="btn ghost" href="#pick">{H(c['hero_btn2'])}</a></div>
        <div class="poc-hint">{c['poc_hint']}</div>
      </div>
      <div class="ch-code">{code}<p class="vh-wall-note">{c['hero_code_note']}</p></div>
    </div>
    <div class="hero-stats">{st}</div>
  </div>
</header>
<main id="main">
'''


def strip(c, data, lang):
    """已接入的厂商：logo + 名称，点击跳到「最近两代」里对应厂商。"""
    items = ''.join(f'<a class="vh-v" href="#ver-{f["key"]}"><span class="vh-vl"><img src="/assets/icons/{ICONS[f["key"]]}" width="18" height="18" alt="" loading="lazy"></span>'
                    f'{H(fam_name(c, f["key"]))}</a>' for f in data['families'])
    return f'<section class="vh-strip ch-strip" aria-label="{H(c["strip_lbl"])}"><div class="wrap"><span class="vh-strip-l">{H(c["strip_lbl"])}</span><div class="vh-strip-i">{items}</div></div></section>\n'


# 选型卡片的人工调整（用户 2026-12-09 指定，和语言无关）：
#   PICK_EXTRA：每个厂商默认只取第一个符合的最新型号；这里写的型号紧跟在同厂商的第一个后面，也要官方写明支持这项能力才会出现。
#   PICK_SKIP：从卡片里去掉（去掉后不用同厂商的下一个型号顶上，整家厂商不出现）。
PICK_EXTRA = {'coding': ['claude-opus-5-5']}
PICK_SKIP = {'coding': {'doubao-seed-2-1-pro'}}


def picks(c, data, lang):
    """选型速查：按「你想做什么」列出官方资料写明支持该能力的各厂商最新型号（每个厂商取第一个，PICK_EXTRA 可追加），每个型号旁边「去使用」直达模型广场筛选。"""
    cards = []
    for key, title, desc in c['picks']:
        chips = []
        for f in data['families']:
            ok = [m for m in f['models'] if m['role'] == 'latest' and m.get('status', 'current') == 'current' and yes(m, key)]
            first = ok[0] if ok else None
            chosen = [first] if first and first['site_slug'] not in PICK_SKIP.get(key, ()) else []
            if first:
                chosen += [m for m in ok[1:] if m['site_slug'] in PICK_EXTRA.get(key, ())]
            for m in chosen:
                chips.append(f'<li><span>{H(m["name"])}</span>{use_link(m["site_slug"], c, name=m["name"])}</li>')
        if chips:
            cards.append(f'<article class="vh-pick"><h3>{H(title)}</h3><p>{H(desc)}</p><ul>{"".join(chips)}</ul><a class="vh-more" href="#cap-{key}">{H(c["pick_more"])}</a></article>')
    return f'''<section class="sec" id="pick" aria-labelledby="pick-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['pick_tag'])}</span><h2 class="h2" id="pick-title">{H(c['pick_h2'])}</h2><p class="sub">{H(c['pick_sub'])}</p></div>
    <div class="vh-picks">{''.join(cards)}</div>
  </div>
</section>
'''


def endpoints(c, data, lang):
    """接口怎么调：各厂商的模型走哪个接口。内容来自各型号专题页的代码示例（见 chat_hub_copy/<lang>.json 的 endpoints）。"""
    cards = ''.join(f'<article class="ch-ep"><code>{H(path)}</code><h3>{H(title)}</h3><p>{desc}</p><p class="ch-ep-m"><b>{H(c["ep_models"])}</b>{H(models)}</p></article>'
                    for path, title, desc, models in c['endpoints'])
    return f'''<section class="sec soft" id="endpoints" aria-labelledby="endpoints-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['ep_tag'])}</span><h2 class="h2" id="endpoints-title">{H(c['ep_h2'])}</h2><p class="sub">{H(c['ep_sub'])}</p></div>
    <div class="ch-eps">{cards}</div>
  </div>
</section>
'''


def cell(m, cap, c):
    st = m['caps'][cap]['state']
    if st == 'yes':
        return f'<td class="y" title="{H(m["caps"][cap].get("detail", ""))}"><span aria-label="{H(c["lg_yes"])}">✓</span></td>'
    return f'<td class="n"><span aria-label="{H(c["lg_no"])}">—</span></td>'


def matrix(c, data, lang):
    head_cells = ''.join(f'<th scope="col"><a href="#cap-{k}">{H(lab)}</a></th>' for k, lab, *_ in c['caps'])
    rows = []
    for f in data['families']:
        fam = fam_name(c, f['key'])
        rows.append(f'<tr class="fam"><th scope="rowgroup" colspan="{len(c["caps"]) + 2}">{H(fam)}</th></tr>')
        for m in merged(f):
            role = c['role_legacy'] if m.get('status') == 'legacy' else {'latest': c['role_latest'], 'previous': c['role_prev'], 'extra': ''}[m['role']]
            cells = ''.join(cell(m, k, c) for k, *_ in c['caps'])
            rows.append(f'<tr><th scope="row">{name_html(m, lang)}' + (f' <em>{H(role)}</em>' if role else '') + f'</th>{cells}<td class="u2">{use_link(m["site_slug"], c, "vh-use sm", m["name"])}</td></tr>')
    return f'''<section class="sec" id="matrix" aria-labelledby="matrix-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['matrix_tag'])}</span><h2 class="h2" id="matrix-title">{H(c['matrix_h2'])}</h2><p class="sub">{c['matrix_sub']}</p></div>
    <div class="vh-tablewrap" tabindex="0" role="region" aria-label="{H(c['matrix_h2'])}"><table class="vh-matrix">
      <thead><tr><th scope="col">{H(c['col_model'])}</th>{head_cells}<th scope="col">{H(c['col_use'])}</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table></div>
    <p class="vh-legend"><span class="y">✓</span> {H(c['lg_yes'])} · <span class="n">—</span> {H(c['lg_no'])}{SENT_SEP.get(lang, '. ')}{H(c['lg_note'])}</p>
  </div>
</section>
'''


def capability_blocks(c, data, lang):
    out = []
    ms = models_flat(data)
    for key, label, short, intro, scenes in c['caps']:
        have = [(fk, m) for fk, m in ms if yes(m, key) and m['role'] == 'latest' and m.get('status', 'current') == 'current']
        if not have:
            continue
        rows = []
        for fk, m in have:
            link = model_page(lang, m['site_slug'])
            nm = f'<a href="{link}">{H(m["name"])}</a>' if link else H(m['name'])
            d = m['caps'][key].get('detail', '')
            src = m['caps'][key].get('source_url', '')
            srca = f' <a class="vh-src" href="{H(src)}" target="_blank" rel="noopener nofollow">{H(c["src_label"])}</a>' if src else ''
            rows.append(f'<li><b>{nm}</b><span class="vh-fam">{H(fam_name(c, fk))}</span>'
                        f'<span class="vh-d">{H(d) if d else H(c["detail_none"])}{srca}</span>{use_link(m["site_slug"], c, name=m["name"])}</li>')
        first, rest = rows[:8], rows[8:]
        more = (f'<details class="ch-more"><summary>{H(c["more_lbl"].replace("{n}", str(len(rest))))}</summary><ul class="vh-models">{"".join(rest)}</ul></details>' if rest else '')
        out.append(f'''<section class="sec{' soft' if len(out) % 2 == 0 else ''}" id="cap-{key}" aria-labelledby="cap-{key}-title">
  <div class="wrap">
    <div class="vh-cap-hd"><span class="tag">{H(short)}</span><h2 class="h2 sm" id="cap-{key}-title">{H(label)}{H(c.get('cap_h2_suffix', ''))}</h2><p class="sub">{H(intro)}</p></div>
    <div class="vh-scenes"><b>{H(c['scenes_lbl'])}</b>{H(scenes)}</div>
    <ul class="vh-models">{''.join(first)}</ul>
    {more}
    <p class="vh-legend">{H(c['cap_note'])}</p>
  </div>
</section>
''')
    head_sec = f'''<section class="sec" id="capabilities" aria-labelledby="capabilities-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['capsec_tag'])}</span><h2 class="h2" id="capabilities-title">{H(c['capsec_h2'])}</h2><p class="sub">{H(c['capsec_sub'])}</p></div>
  </div>
</section>
'''
    return head_sec + ''.join(out)


def version_card(m, fk, lang, c, label):
    nm = name_html(m, lang)
    chips = ''.join(f'<li>{H(lab)}</li>' for k, lab, *_ in c['caps'] if yes(m, k))
    facts = []
    spec = (c.get('specs') or {}).get(m['site_slug'], {})
    for lab, v in ((c['col_ctx'], spec.get('ctx')), (c['col_out'], spec.get('out')), (c['col_in'], spec.get('inp'))):
        if v:
            facts.append(f'<div><dt>{H(lab)}</dt><dd>{H(v)}</dd></div>')
    # 版本卡片的文字取自文案文件的 models 键（访客文案，由调研结果改写），不直接显示调研里的原始备注；没写的字段就不显示。
    ov = (c.get('models') or {}).get(m['site_slug'], {})
    rel = f'<p class="vh-rel">{H(ov["rel"])}</p>' if ov.get('rel') else ''
    st = ''.join(f'<li>{H(x)}</li>' for x in ov.get('str', [])[:4])
    sc = ''.join(f'<li>{H(x)}</li>' for x in ov.get('scn', [])[:4])
    diff = f'<p class="vh-diff"><b>{H(ov.get("diff_lbl", c["diff_lbl"]))}</b>{H(ov["diff"])}</p>' if ov.get('diff') and label == 'latest' else ''
    srcs = list(dict.fromkeys(m.get('sources', [])))[:3]
    seen, labels = {}, []
    for u in srcs:   # 同一域名有多个页面时加序号，避免一排相同的域名
        h = host(u)
        seen[h] = seen.get(h, 0) + 1
        labels.append(h if sum(1 for x in srcs if host(x) == h) == 1 else f'{h} ({seen[h]})')
    src = ' · '.join(f'<a href="{H(u)}" target="_blank" rel="noopener nofollow">{H(lb)}</a>' for u, lb in zip(srcs, labels))
    badge = c['role_legacy'] if m.get('status') == 'legacy' else {'latest': c['role_latest'], 'previous': c['role_prev'], 'extra': ''}[label]
    return (f'<article class="vh-ver"><div class="vh-ver-hd"><span class="vh-badge {label}">{H(badge)}</span><h3>{nm}</h3></div>{rel}'
            f'<ul class="vh-chips">{chips}</ul>' + (f'<dl class="vh-facts">{"".join(facts)}</dl>' if facts else '') + diff +
            (f'<div class="vh-lists">' + (f'<div><b>{H(c["strengths_lbl"])}</b><ul>{st}</ul></div>' if st else '') + (f'<div><b>{H(c["scen_lbl"])}</b><ul>{sc}</ul></div>' if sc else '') + '</div>' if (st or sc) else '') +
            f'<div class="vh-ver-ft">{use_link(m["site_slug"], c, "vh-use", m["name"])}' + (f'<span class="vh-from">{H(c["src_from"])}{src}</span>' if src else '') + '</div></article>')


def versions(c, data, lang):
    blocks = []
    for f in data['families']:
        latest = [m for m in f['models'] if m['role'] == 'latest']
        prev = [m for m in f['models'] if m['role'] == 'previous']
        if not latest:
            continue
        fam = fam_name(c, f['key'])
        vendor = fam_vendor(c, f['key'])
        body = f'<h4 class="ch-gen">{H(c["gen_latest"])}</h4><div class="ch-vers">' + ''.join(version_card(m, f['key'], lang, c, 'latest') for m in latest) + '</div>'
        if prev:
            body += f'<h4 class="ch-gen">{H(c["gen_prev"])}</h4><div class="ch-vers">' + ''.join(version_card(m, f['key'], lang, c, 'previous') for m in prev) + '</div>'
        blocks.append(f'<div class="vh-fam-blk" id="ver-{f["key"]}"><h3 class="vh-fam-h">{H(fam)}<span>{H(vendor)}</span></h3>{body}'
                      f'<p class="vh-checked">{H(c["checked_lbl"])}{H(f["checked_on"])}</p></div>')
    return f'''<section class="sec soft" id="versions" aria-labelledby="versions-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['ver_tag'])}</span><h2 class="h2" id="versions-title">{H(c['ver_h2'])}</h2><p class="sub">{H(c['ver_sub'])}</p></div>
    {''.join(blocks)}
  </div>
</section>
'''


def load_prices():
    """官方输入价、AnyAIGC 输入价和折扣（scripts/chat_hub_prices.py 生成）。"""
    return json.load(io.open(os.path.join(COPY_DIR, 'prices.json'), encoding='utf-8'))


def price_str(x, min_dec=2):
    """价格显示：至少 min_dec 位小数，最多 4 位，去掉多余的 0（$4.00、$0.435、$0.4941）。"""
    s = f'{x:.4f}'.rstrip('0')
    whole, dec = s.split('.')
    return f'{whole}.{dec.ljust(min_dec, "0")}'


def disc_text(ratio, c, lang):
    """折扣文字。中文写「约官方 X 折」，其他语言写「Save X%」一类（文案里的 disc_fmt）。AnyAIGC 价不低于官方价时返回 None。"""
    if ratio is None or ratio >= 0.995:
        return None
    if lang == 'zh':
        n = f'{round(ratio * 10 + 1e-9, 1):.1f}'.rstrip('0').rstrip('.')
    else:
        n = str(round((1 - ratio) * 100))
    return c['disc_fmt'].replace('{n}', n)


def pricing(c, data, lang):
    prices = load_prices()['models']
    rows = []
    for f in data['families']:
        for m in f['models']:
            slug = m['site_slug']
            pr = prices[slug]
            link = model_page(lang, slug)
            nm = f'<a href="{link}">{H(m["name"])}</a>' if link else H(m['name'])
            off = pr['official']
            if off:
                sym = '¥' if off['currency'] == 'CNY' else '$'
                sub = []
                if off['currency'] == 'CNY':
                    sub.append(f'≈ ${price_str(off["usd"])}')
                if off.get('idle') is not None:
                    sub.append(c['official_idle'].replace('{p}', f'${price_str(off["idle"])}'))
                if off.get('later'):
                    sub.append(c['official_later'].replace('{d}', off['later']['date']).replace('{p}', f'${price_str(off["later"]["amount"])}'))
                pm = off.get('promo')
                if pm:
                    tpl = c['official_promo'] if pm.get('until') else c['official_promo_nodate']
                    # 中文写「X 折」；其他语言写优惠百分比（5 折 = 50% off），文案里的 {n} 在非中文页是百分比
                    n = pm['fold'] if lang == 'zh' else round(100 - pm['fold'] * 10)
                    sub.append(tpl.replace('{n}', str(n)).replace('{d}', pm.get('until', '')))
                extra = ''.join(f'<small>{H(x)}</small>' for x in sub)
                off_cell = f'<a class="ch-off" href="{H(off["url"])}" target="_blank" rel="noopener nofollow">{sym}{price_str(off["amount"])}</a>{extra}'
            else:
                off_cell = H(c['official_none'])
            d = disc_text(pr['discount'], c, lang)
            disc_cell = f'<b class="ch-disc">{H(d)}</b>' if d else H(c['disc_none'])
            rows.append(f'<tr><th scope="row">{nm}</th><td>{H(fam_name(c, f["key"]))}</td><td class="o">{off_cell}</td>'
                        f'<td class="p">${price_str(pr["ai_input"], 4)}</td><td class="d">{disc_cell}</td>'
                        f'<td>{use_link(slug, c, "vh-use sm", m["name"])}</td></tr>')
    return f'''<section class="sec" id="pricing" aria-labelledby="pricing-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['price_tag'])}</span><h2 class="h2" id="pricing-title">{H(c['price_h2'])}</h2><p class="sub">{c['price_sub']}</p></div>
    <div class="vh-tablewrap" tabindex="0" role="region" aria-label="{H(c['price_h2'])}"><table class="vh-price ch-price">
      <thead><tr><th scope="col">{H(c['col_model'])}</th><th scope="col">{H(c['col_vendor'])}</th><th scope="col">{H(c['col_official'])}</th><th scope="col">{H(c['col_ai_price'])}</th><th scope="col">{H(c['col_discount'])}</th><th scope="col">{H(c['col_use'])}</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table></div>
    <p class="vh-legend">{c['price_note']}</p>
    <div class="ent-cta"><a class="btn primary" href="{REG}">{H(c['get_key'])}</a><a class="btn ghost" href="{PRICING}">{H(c['price_btn2'])}</a></div>
  </div>
</section>
'''


def cta(c):
    return f'''<section class="cta" aria-labelledby="cta-title">
  <div class="wrap">
    <h2 id="cta-title">{H(c['cta_h2'])}</h2>
    <p>{c['cta_p']}</p>
    <div class="cta-row"><a class="btn primary" href="{REG}">{H(c['get_key'])}</a><a class="btn ghost" href="/{{lang}}/models/">{H(c['cta_hub'])}</a><a class="btn emph" href="{SUPPORT}">{H(c['contact'])}</a></div>
  </div>
</section>
</main>
'''


def footer(c, lang):
    cols = ''.join(
        f'<div><span class="fh">{H(t)}</span><ul>' + ''.join(f'<li><a href="{u}"{ep.ext(u)}>{H(n)}</a></li>' for n, u in links) + '</ul></div>'
        for t, links in c['foot_cols'])
    m = menu(lang, 'foot')
    lm = f'\n    <div class="foot-lang">{m}</div>' if m else ''
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand"><a class="logo" href="{ep.home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC" loading="lazy"></a><p>{H(c['foot_brand'])}</p></div>
      {cols}
    </div>{lm}
    <div class="foot-bot">{H(c['disclaimer'])}</div>
  </div>
</footer>
<script defer src="/assets/models/lang-menu.js?v={sp.LM_JS_VER}"></script>
<script src="/assets/models/enterprise.js?v={ep.VER}"></script>
</body>
</html>
'''


def build(lang):
    c = load_copy(lang)
    data = load_data(c)
    parts = [head(c, lang), '<body>\n', nav(c, lang), hero(c, data, lang), strip(c, data, lang), picks(c, data, lang), matrix(c, data, lang), endpoints(c, data, lang), capability_blocks(c, data, lang),
             versions(c, data, lang), pricing(c, data, lang), ep.enterprise(c, lang), ep.trust_section(c, lang), ep.faq_section(c, lang),
             cta(c).replace('{lang}', lang), footer(c, lang)]
    out = mark_sponsored(''.join(parts))
    dest = os.path.join(ROOT, lang, NAME + '.html')
    io.open(dest, 'w', encoding='utf-8', newline='\n').write(out)
    print('written', os.path.relpath(dest, ROOT), len(out), 'chars')


def sitemap_block(avail):
    alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{HL[x]}" href="{page_url(x)}"/>\n' for x in avail)
    alts += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}"/>\n'
    return ''.join(f'  <url>\n    <loc>{page_url(l)}</loc>\n    <lastmod>{DATE}</lastmod>\n{alts}  </url>\n' for l in avail)


def update_sitemap():
    p = os.path.join(ROOT, 'sitemap.xml')
    s = io.open(p, encoding='utf-8', newline='').read()
    avail = available()
    pat = re.compile(r'[ \t]*<url>\s*<loc>' + re.escape(SITE + '/') + r'(?:' + '|'.join(LANGS) + r')/' + NAME + r'</loc>.*?</url>\n?', re.S)
    m = pat.search(s)
    pos = m.start() if m else s.rindex('</urlset>')
    s = pat.sub('', s)
    io.open(p, 'w', encoding='utf-8', newline='').write(s[:pos] + sitemap_block(avail) + s[pos:])
    print('sitemap.xml 已登记：', ', '.join(avail))


if __name__ == '__main__':
    for lang in available():
        build(lang)
    update_sitemap()
