# -*- coding: utf-8 -*-
"""独立的「企业接入」页面生成器：/<lang>/enterprise，zh en ja ko es de（有文案文件的语言才生成）。

用法：cd scripts && PYTHONIOENCODING=utf-8 python enterprise_page.py   # 生成所有已有文案的语言，并更新 sitemap.xml
检查：PYTHONIOENCODING=utf-8 python scripts/check_guides.py          # 迁移页和企业页共用的检查脚本
分享图：PYTHONIOENCODING=utf-8 python scripts/og_enterprise.py
翻译：scripts/i18n/briefs/enterprise.md、scripts/i18n/workflows/enterprise-i18n.js、scripts/i18n/check_enterprise_copy.py

文案：scripts/enterprise_copy/<lang>.json（占位符 {lang} {support} {reg} {console} {pricing} {docs} {privacy} {terms} 由 fill() 替换）。
  zh.json 是中文原稿；en.json 是 ja ko es de 的翻译源；scenes（22 张场景卡片）在各语言文件的 scenes 键里；
  matrix.json 是模型矩阵（厂商 logo 在 assets/icons，name_en 是非中文页的厂商名）。
  非中文页的企业接入卡片、支付方式、信任与保障、5 条固定 FAQ 来自 scripts/switch_copy/std.json（从已复核的 claude 页原样取出，
  海外口径：只写自助开票和专属对接，不写增值税、专票、对公转账、合同），不在 enterprise_copy 里翻译。

版式（用户 2026-12-05 要求「除了配色，UI 和布局完全复刻」千匠星枢的企业页 token.qianjiangcloud.com/paas/token-platform）：
  固定顶栏（滚动后加底线）→ 首屏（徽标、大标题、副标题、按钮、5 个数字）→ 示意图 → 信任条 → 提示横幅 → 核心能力 6 卡片
  → 模型矩阵（标签页 + 4 列卡片，厂商 logo）→ 深色区（对比两栏 + 4 步接入 + 代码）→ 企业接入（卡片 + 支付方式）→ 企业场景（标签页）
  → 信任与保障 → FAQ（手风琴）→ 底部 CTA → 多栏页脚。样式 assets/models/enterprise.css，脚本 assets/models/enterprise.js，
  配色换成站点的暖黑（底 #0f0b0a，奶油字，珊瑚、青绿、黄）。
内容原则：
  * 参考页没有出处的内容：用户 2026-12-05 要求照搬网关示意图（智能路由、跨厂商容灾、配额与预算、审计留痕）和「企业场景」，
    站内没有出处（drafts/enterprise/provenance.json 标为 UNSUPPORTED），是否属实由用户负责。仍然不写：SLA / 99.9%、网关延迟、
    成本降低百分比、等保三级 / ISO27001、私有化部署、免费 POC、400 电话和「1 个工作日内联系」。成本治理版块没有做。
  * 不写「7×24 / 24/7 客服」：公开的联系我们页写的是周一至周日 10:00-24:00，与「7×24」矛盾。所以信任版块去掉
    trust.ITEMS / std.json 里的 24/7 那一项，其余原样。要不要把全站的「7×24」改掉，等用户决定。
  * 不写价格折扣数字：型号链接到专题页，实时价格以模型广场为准。
  * 中文页写增值税发票、对公转账、合同；非中文页只写「在控制台自助开具发票」（用户 2026-11-17 确认的海外口径）。
  * 链接常量带 ?aff=oOK7&channel=c_wpduopc9（scripts/aff_links.py 的规则）。
"""
import io
import json
import os
import re

import payments
import switch_pages as sp
import trust

ROOT = sp.ROOT
SITE, REG, PRICING, SUPPORT, CONSOLE, DOCS = sp.SITE, sp.REG, sp.PRICING, sp.SUPPORT, sp.CONSOLE, sp.DOCS
H, plain, hl = sp.H, sp.plain, sp.hl
DATE = sp.DATE
VER = '20261205h'
LANGS, HL, OGL, NATIVE, SHORT = sp.LANGS, sp.HL, sp.OGL, sp.NATIVE, sp.SHORT
LOGO = '/assets/home/logo.webp?v=20261123d'
COPY_DIR = os.path.join(ROOT, 'scripts', 'enterprise_copy')
TAB_CAT = {'t': '文本与推理', 'i': '图像', 'v': '视频', 'a': '音频与音乐'}   # matrix.json 里的类别名（中文，内部键）
ENT_ICONS = [('file', ''), ('headset', 't')]   # 非中文页两张卡片：自助开票、专属对接
LM_CSS_VER, LM_JS_VER = sp.LM_CSS_VER, sp.LM_JS_VER

# 线性图标（24×24，描边）：内联 SVG，不引入图标库
ICONS = {
    'file': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    'card': '<rect x="1" y="4" width="22" height="16" rx="2" ry="2"/><line x1="1" y1="10" x2="23" y2="10"/>',
    'layers': '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    'code': '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    'chart': '<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/>',
    'shield': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    'headset': '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/>',
    'terminal': '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>',
    'users': '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    'repeat': '<polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/>',
    'image': '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>',
    'video': '<polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/>',
    'message': '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    'book': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    'trend': '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    'pen': '<path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>',
    'building': '<rect x="4" y="2" width="16" height="20" rx="2" ry="2"/><line x1="9" y1="22" x2="9" y2="18"/><line x1="15" y1="22" x2="15" y2="18"/><line x1="9" y1="6" x2="9.01" y2="6"/><line x1="15" y1="6" x2="15.01" y2="6"/><line x1="9" y1="10" x2="9.01" y2="10"/><line x1="15" y1="10" x2="15.01" y2="10"/><line x1="9" y1="14" x2="9.01" y2="14"/><line x1="15" y1="14" x2="15.01" y2="14"/>',
    'shieldcheck': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    'cart': '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>',
    'target': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    'star': '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    'align': '<line x1="17" y1="10" x2="3" y2="10"/><line x1="21" y1="6" x2="3" y2="6"/><line x1="21" y1="14" x2="3" y2="14"/><line x1="17" y1="18" x2="3" y2="18"/>',
    'bulb': '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.74V17h8v-2.26A7 7 0 0 0 12 2z"/>',
    'checksq': '<polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    'search': '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    'tool': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    'eye': '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
    'truck': '<rect x="1" y="3" width="15" height="13"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
    'zap': '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    'cpu': '<rect x="4" y="4" width="16" height="16" rx="2" ry="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
}


def ico(name, size=24):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


# ---------------------------------------------------------------- 文案
def available():
    """有文案文件的语言（按 LANGS 顺序）。语言菜单、hreflang、sitemap 只列这些。"""
    return [l for l in LANGS if os.path.isfile(os.path.join(COPY_DIR, l + '.json'))]


def fill(o, lang):
    if isinstance(o, str):
        for k, v in (('{lang}', lang), ('{support}', SUPPORT), ('{reg}', REG), ('{console}', CONSOLE), ('{pricing}', PRICING),
                     ('{docs}', DOCS), ('{privacy}', '/privacy' if lang == 'zh' else f'/{lang}/privacy'),
                     ('{terms}', '/terms' if lang == 'zh' else f'/{lang}/terms')):
            o = o.replace(k, v)
        return o
    if isinstance(o, list):
        return [fill(x, lang) for x in o]
    if isinstance(o, dict):
        return {k: fill(v, lang) for k, v in o.items()}
    return o


def load_copy(lang):
    return fill(json.load(io.open(os.path.join(COPY_DIR, lang + '.json'), encoding='utf-8')), lang)


def page_url(lang):
    return f'{SITE}/{lang}/enterprise'


def og_url(lang):
    return f'{SITE}/assets/og/enterprise-{lang}.png'


def home(lang):
    return '/' if lang == 'zh' else f'/{lang}/'


def ext(u):
    return ' target="_blank" rel="noopener"' if u == DOCS else ''


def faq_items(c, lang):
    """页面自己的问题 + 开票 / 对公（中文）或 5 条固定 FAQ（其他语言，取自 std.json）。"""
    return sp.faq_items(c, lang)


def menu(lang, kind):
    """语言下拉菜单（和模型页、迁移页同一套 lang-menu 样式）。"""
    others = [l for l in available() if l != lang]
    if not others:
        return ''
    items = ''.join(f'<li><a href="/{l}/enterprise" hreflang="{HL[l]}" lang="{HL[l]}">{NATIVE[l]}</a></li>' for l in others)
    label = NATIVE[lang] if kind == 'foot' else SHORT[lang]
    extra = ' lang-menu--foot' if kind == 'foot' else ''
    return (f'<details class="lang-menu{extra}"><summary aria-label="Language: {NATIVE[lang]}">{label}</summary>'
            f'<ul class="lang-menu-list">{items}</ul></details>')


def drawer_langs(lang):
    others = [l for l in available() if l != lang]
    if not others:
        return ''
    return '<div class="drawer-lang">' + ''.join(f'<a href="/{l}/enterprise" hreflang="{HL[l]}" lang="{HL[l]}">{NATIVE[l]}</a>' for l in others) + '</div>'


# ---------------------------------------------------------------- 页面各部分
def head(c, lang):
    me = page_url(lang)
    avail = available()
    alts = ''.join(f'<link rel="alternate" hreflang="{HL[l]}" href="{page_url(l)}">\n' for l in avail)
    alts += f'<link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}">\n'
    graph = [
        {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'AnyAIGC', 'url': f'{SITE}/', 'logo': f'{SITE}/assets/home/logo-512.png'},
        {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'AnyAIGC', 'publisher': {'@id': f'{SITE}/#org'}},
        {'@type': 'WebPage', '@id': me + '#webpage', 'url': me, 'name': c['title'], 'description': c['desc'],
         'inLanguage': c['html_lang'], 'isPartOf': {'@id': f'{SITE}/#website'}, 'breadcrumb': {'@id': me + '#breadcrumb'},
         'dateModified': DATE},
        {'@type': 'BreadcrumbList', '@id': me + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': c['crumb_home'], 'item': f'{SITE}{home(lang)}'},
            {'@type': 'ListItem', 'position': 2, 'name': c['crumb_here'], 'item': me}]},
        {'@type': 'FAQPage', '@id': me + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in faq_items(c, lang)]},
    ]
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
<link rel="stylesheet" href="/assets/models/lang-menu.css?v={LM_CSS_VER}">
<link rel="stylesheet" href="/assets/models/enterprise.css?v={VER}">
<script type="application/ld+json">
{ld}
</script>
</head>
'''


def nav(c, lang):
    links = ''.join(f'<a href="{u}">{H(n)}</a>' for n, u in c['nav'])
    dl = ''.join(f'<a class="dl" href="{u}" data-close-drawer>{H(n)}</a>' for n, u in c['nav'])
    m = menu(lang, 'nav')
    return f'''<a class="skip" href="#main">{H(c['skip'])}</a>
<nav class="nav" id="nav" aria-label="{H(c['nav_aria'])}">
  <a class="logo" href="{home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC"></a>
  <div class="nav-lk">{links}<a class="nav-doc" href="{DOCS}" target="_blank" rel="noopener">{H(c['doc_link'])}</a></div>
  <div class="nav-r">
    {m}<a class="btn emph sm" href="{SUPPORT}">{H(c['contact'])}</a>
    <a class="btn primary sm" href="{REG}">{H(c['get_key'])}</a>
    <a class="btn ghost sm" href="{CONSOLE}">{H(c['login'])}</a>
    <button class="hamburger" id="ham" type="button" aria-label="{H(c['menu_open'])}" aria-expanded="false" aria-controls="drawer"><span></span><span></span><span></span></button>
  </div>
</nav>
<div class="drawer-mask" id="mask"></div>
<aside class="drawer" id="drawer" aria-label="{H(c['menu_lbl'])}">
  <div class="drawer-hd"><a class="logo" href="{home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC"></a><button class="drawer-x" type="button" data-close-drawer aria-label="{H(c['menu_close'])}">×</button></div>
  {dl}<a class="dl" href="{DOCS}" target="_blank" rel="noopener">{H(c['doc_link'])}</a>
  <a class="btn emph" href="{SUPPORT}">{H(c['contact'])}</a>
  <a class="btn primary" href="{REG}">{H(c['get_key'])}</a>
  <a class="btn ghost" href="{CONSOLE}">{H(c['login'])}</a>
  {drawer_langs(lang)}
</aside>
'''


def hero(c):
    stats = ''.join(
        f'<div class="st{" hl" if i == 0 else ""}"><b>{H(b)}' + (f'<em>{H(e)}</em>' if e else '') + f'</b><span>{H(s)}</span></div>'
        for i, (b, e, s) in enumerate(c['stats']))
    g = c['gv']
    left = ''.join(f'<div class="gv-chip">{H(x)}</div>' for x in g['l'])
    right = ''.join(f'<div class="gv-chip good">{H(x)}</div>' for x in g['r'])
    badges = ''.join(f'<span>{H(x)}</span>' for x in g['b'])
    bar = ''.join(f'<div class="ti">{H(x)}</div>' for x in c['trust_bar'])
    return f'''<header class="hero" id="top">
  <div class="wrap hero-in">
    <span class="tag">{H(c['hero_tag'])}</span>
    <h1><span class="ent">{H(c['h1_a'])}</span>{H(c['h1_b'])}</h1>
    <p class="hero-h2">{H(c['hero_h2_a'])}<span class="grad">{H(c['hero_h2_b'])}</span></p>
    <p class="lead">{c['lead']}</p>
    <div class="hero-cta"><a class="btn emph" href="{SUPPORT}">{H(c['contact'])}</a><a class="btn ghost" href="{REG}">{H(c['reg_try'])}</a></div>
    <div class="poc-hint">{c['poc_hint']}</div>
    <div class="hero-stats">{stats}</div>
  </div>
  <div class="gwvis"><div class="gwvis-in"><div class="gwvis-row">
    <div class="gv-col"><div class="gv-lab">{H(g['l_lab'])}</div>{left}<div class="gv-more">······</div></div>
    <div class="gv-arr" aria-hidden="true">→</div>
    <div class="gv-mid"><div class="t">{H(g['t'])}</div><div class="s">{H(g['s'])}</div><div class="gv-badges">{badges}</div></div>
    <div class="gv-arr" aria-hidden="true">→</div>
    <div class="gv-col"><div class="gv-lab">{H(g['r_lab'])}</div>{right}<div class="gv-more">······</div></div>
  </div></div></div>
  <div class="trust-bar"><div class="wrap trust-in">{bar}</div></div>
  <div class="poc"><div class="wrap poc-in"><div class="poc-l">{c['banner']}</div><a class="btn emph sm" href="{REG}">{H(c['banner_btn'])}</a></div></div>
</header>
<main id="main">
'''


def features(c):
    cards = ''.join(f'<div class="card"><div class="ci {k}">{ico(i)}</div><h3>{H(t)}</h3><p>{d}</p></div>' for i, k, t, d in c['why'])
    return f'''<section class="sec" id="features" aria-labelledby="features-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['why_tag'])}</span><h2 class="h2" id="features-title">{H(c['why_h2'])}</h2><p class="sub">{H(c['why_sub'])}</p></div>
    <div class="grid3">{cards}</div>
  </div>
</section>
'''


def models(c, lang):
    matrix = json.load(io.open(os.path.join(COPY_DIR, 'matrix.json'), encoding='utf-8'))
    tabs = ''.join(
        f'<button class="mtab{" on" if i == 0 else ""}" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-t="{tid}">{H(label)}</button>'
        for i, (tid, label) in enumerate(c['tabs']))
    panes = []
    for i, (tid, label) in enumerate(c['tabs']):
        cards = []
        for v in [x for x in matrix if x['category'] == TAB_CAT[tid]]:
            name = v['vendor'] if lang == 'zh' else v['name_en']
            chips = ''.join(f'<a class="mt" href="/{lang}/models/{m["slug"]}">{H(m["name"])}</a>' for m in v['models'])
            cards.append(f'<div class="mcard"><div class="mh"><span class="ml"><img src="/assets/icons/{v["icon"]}" width="20" height="20" alt="" loading="lazy"></span>'
                         f'<h4>{H(name)}</h4></div><div class="mts">{chips}</div></div>')
        panes.append(f'<div class="mpane{" on" if i == 0 else ""}" data-p="{tid}"><h3 class="mpane-h">{H(label)}</h3><div class="mgrid">{"".join(cards)}</div></div>')
    more = ' · '.join(f'<a href="{u}">{H(n)}</a>' for n, u in c['mmore_links'])
    return f'''<section class="sec soft" id="models" aria-labelledby="models-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['models_tag'])}</span><h2 class="h2" id="models-title">{H(c['models_h2a'])}<em>{H(c['models_h2b'])}</em></h2><p class="sub">{H(c['models_sub'])}</p></div>
    <div class="mtabs" role="tablist" aria-label="{H(c['mtabs_aria'])}">{tabs}</div>
    {''.join(panes)}
    <div class="mmore">{H(c['mmore'])} {more}</div>
  </div>
</section>
'''


def gateway(c):
    bad = ''.join(f'<div class="pitem"><span class="pin" aria-hidden="true">✕</span>{H(x)}</div>' for x in c['bad'])
    good = ''.join(f'<div class="pitem"><span class="pin" aria-hidden="true">✓</span>{H(x)}</div>' for x in c['good'])
    steps = ''.join(
        f'<div class="step"><div class="sn">{H(sn)}</div><h3>{H(t)}</h3><p>{d}</p><a class="sl" href="{u}"{ext(u)}>{H(label)}</a></div>'
        for sn, t, d, label, u in c['steps'])
    code = c['code'].replace('@@HELLO@@', c['hello'])
    block = (f'<figure class="e-code"><figcaption><b>{H(c["code_title"])}</b>'
             f'<button class="e-copy" type="button" aria-controls="code-enterprise" data-done="{H(c["copied"])}">{H(c["copy"])}</button></figcaption>'
             f'<pre id="code-enterprise"><code>{hl(code)}</code></pre></figure>')
    return f'''<section class="sec dark" id="gateway" aria-labelledby="gateway-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['gw_tag'])}</span><h2 class="h2" id="gateway-title">{H(c['gw_h2'])}</h2><p class="sub">{H(c['gw_sub'])}</p></div>
    <div class="split">
      <div class="panel bad"><h3>{H(c['bad_h'])}</h3><div class="plist">{bad}</div></div>
      <div class="panel good"><h3>{H(c['good_h'])}</h3><div class="plist">{good}</div></div>
    </div>
    <div class="steps-wrap" id="steps">
      <div class="center"><span class="tag">{H(c['steps_tag'])}</span><h2 class="h2">{H(c['steps_h2'])}</h2><p class="sub">{H(c['steps_sub'])}</p></div>
      <div class="steps">{steps}</div>
      <div class="code-wrap"><h3>{H(c['code_h2'])}</h3><p class="sub">{c['code_sub']}</p>{block}</div>
      <div class="center steps-note"><p class="sub">{H(c['steps_note'])}</p></div>
    </div>
  </div>
</section>
'''


def pay_row(lang):
    if lang == 'zh':
        label, methods = payments.LABEL['zh'], payments.METHODS['zh']
    else:
        s = sp.load_std(lang)
        label, methods = s['pay_label'], s['pay_methods']
    items = ''.join(f'<li>{H(m)}</li>' for m in methods)
    return (f'      <div class="pay-row e-reveal" role="group" aria-label="{H(label)}">'
            f'<span class="pay-label">{H(label)}</span><ul class="pay-list">{items}</ul></div>')


def enterprise(c, lang):
    if lang == 'zh':
        h2, sub, b1, b2 = c['ent_h2'], c['ent_sub'], c['ent_btn1'], c['ent_btn2']
        cards_in, grid = c['ent_cards'], 'g4'
    else:   # 海外口径：只有「自助开票」和「专属对接」两张卡片，没有对公转账和合同
        s = sp.load_std(lang)
        h2, sub, (b1, b2) = s['ent_h2'], s['ent_sub'], s['ent_btns']
        cards_in = [[ENT_ICONS[i][0], ENT_ICONS[i][1], t, sub_, d] for i, (t, sub_, d) in enumerate(s['ent_cards'])]
        grid = 'g2'
    cards = ''.join(
        f'<div class="card"><div class="ci {k}">{ico(i)}</div><h3>{H(t)}</h3><span class="csub">{H(s_)}</span><p>{H(d)}</p></div>'
        for i, k, t, s_, d in cards_in)
    return f'''<section class="sec" id="enterprise" aria-labelledby="ent-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['ent_tag'])}</span><h2 class="h2" id="ent-title">{H(h2)}</h2><p class="sub">{H(sub)}</p></div>
    <div class="grid3 {grid}">{cards}</div>
{pay_row(lang)}
    <div class="ent-cta"><a class="btn emph" href="{SUPPORT}">{H(b1)}</a><a class="btn ghost" href="{REG}">{H(b2)}</a></div>
  </div>
</section>
'''


def scenes(c):
    d = c['scenes']
    tabs = ''.join(
        f'<button class="stab{" on" if i == 0 else ""}" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-s="{k}">{H(label)}</button>'
        for i, (k, label) in enumerate(d['tabs']))
    panes = []
    for i, (k, label) in enumerate(d['tabs']):
        cards = ''.join(
            f'<div class="sc"><div class="sci {("", "t", "y")[j % 3]}">{ico(x["icon"])}</div><h3>{H(x["t"])}</h3><p>{H(x["d"])}</p>'
            f'<div class="hl">{ico("zap", 13)}<span>{H(x["h"])}</span></div></div>' for j, x in enumerate(d['data'][k]))
        panes.append(f'<div class="spane{" on" if i == 0 else ""}" data-sp="{k}"><h3 class="spane-h">{H(label)}</h3><div class="scgrid">{cards}</div></div>')
    return f'''<section class="sec soft" id="scene" aria-labelledby="scene-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['sc_tag'])}</span><h2 class="h2" id="scene-title">{H(c['sc_h2'])}</h2><p class="sub">{H(c['sc_sub'])}</p></div>
    <div class="stabs" role="tablist" aria-label="{H(c['stabs_aria'])}">{tabs}</div>
    {''.join(panes)}
  </div>
</section>
'''


def trust_section(c, lang):
    """信任与保障：去掉「7×24 / 24/7 客服」那一项（与公开客服页的每天 10:00-24:00 矛盾），其余原样。"""
    if lang == 'zh':
        h, lead = trust.HEAD['zh']
        items, cta = trust.ITEMS['zh'], c['trust_cta']
    else:
        s = sp.load_std(lang)
        h, lead, cta = s['trust_h2'], s['trust_lead'], s['trust_cta']
        items = s['trust_items']
    kept = [(t, d) for t, d in items if not re.search(r'7\s*[×xX*]\s*24|24\s*/\s*7|24시간|24\s*[Hh]\b|24 Stunden', t)]
    assert len(kept) == len(items) - 1, f'{lang}: 信任项里应当正好有一项 24/7：{[t for t, _ in items]}'
    lis = ''.join(f'<li><h3>{H(t) if lang != "zh" else t}</h3><p>{d}</p></li>' for t, d in kept)
    return f'''<section class="sec" id="trust" aria-labelledby="trust-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['trust_tag'])}</span><h2 class="h2" id="trust-title">{H(h)}</h2><p class="sub">{H(lead)}</p></div>
    <ul class="trust-list">{lis}</ul>
    <div class="ent-cta"><a class="btn primary" href="{REG}">{H(cta)}</a></div>
  </div>
</section>
'''


def faq_section(c, lang):
    items = ''.join(
        f'<details class="fq"><summary><span class="sum-l"><span class="qn" aria-hidden="true">Q{i}</span><h3>{H(q)}</h3></span><span class="pm" aria-hidden="true">+</span></summary>'
        f'<div class="fq-b"><p>{a}</p></div></details>\n' for i, (q, a) in enumerate(faq_items(c, lang), 1))
    return f'''<section class="sec soft" id="faq" aria-labelledby="faq-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['faq_tag'])}</span><h2 class="h2" id="faq-title">{H(c['faq_h2'])}</h2></div>
    <div class="faq">
{items}    </div>
  </div>
</section>
'''


def cta(c):
    return f'''<section class="cta" aria-labelledby="cta-title">
  <div class="wrap">
    <h2 id="cta-title">{H(c['cta_h2'])}</h2>
    <p>{c['cta_p']}</p>
    <div class="cta-row"><a class="btn emph" href="{SUPPORT}">{H(c['contact'])}</a><a class="btn ghost" href="{REG}">{H(c['reg_try'])}</a><span class="tel">{c['cta_note']}</span></div>
  </div>
</section>
</main>
'''


def footer(c, lang):
    cols = ''.join(
        f'<div><span class="fh">{H(t)}</span><ul>' + ''.join(f'<li><a href="{u}"{ext(u)}>{H(n)}</a></li>' for n, u in links) + '</ul></div>'
        for t, links in c['foot_cols'])
    m = menu(lang, 'foot')
    lm = f'\n    <div class="foot-lang">{m}</div>' if m else ''
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand"><a class="logo" href="{home(lang)}" aria-label="AnyAIGC"><img src="{LOGO}" width="102" height="42" alt="AnyAIGC" loading="lazy"></a><p>{H(c['foot_brand'])}</p></div>
      {cols}
    </div>{lm}
    <div class="foot-bot">{H(c['disclaimer'])}</div>
  </div>
</footer>
<script defer src="/assets/models/lang-menu.js?v={LM_JS_VER}"></script>
<script src="/assets/models/enterprise.js?v={VER}"></script>
</body>
</html>
'''


def build(lang):
    c = load_copy(lang)
    parts = [head(c, lang), '<body>\n', nav(c, lang), hero(c), features(c), models(c, lang), gateway(c), enterprise(c, lang), scenes(c),
             trust_section(c, lang), faq_section(c, lang), cta(c), footer(c, lang)]
    out = ''.join(parts)
    dest = os.path.join(ROOT, lang, 'enterprise.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    io.open(dest, 'w', encoding='utf-8', newline='\n').write(out)
    print('written', os.path.relpath(dest, ROOT), len(out), 'chars')


def sitemap_block(avail):
    alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{HL[x]}" href="{page_url(x)}"/>\n' for x in avail)
    alts += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}"/>\n'
    return ''.join(f'  <url>\n    <loc>{page_url(l)}</loc>\n    <lastmod>{DATE}</lastmod>\n{alts}  </url>\n' for l in avail)


def update_sitemap():
    """把这个页面所有语言的条目换成一组（每条带全部语言的 alternate）。"""
    p = os.path.join(ROOT, 'sitemap.xml')
    s = io.open(p, encoding='utf-8', newline='').read()
    avail = available()
    pat = re.compile(r'[ \t]*<url>\s*<loc>' + re.escape(SITE + '/') + r'(?:' + '|'.join(LANGS) + r')/enterprise</loc>.*?</url>\n?', re.S)
    m = pat.search(s)
    pos = m.start() if m else s.rindex('</urlset>')
    s = pat.sub('', s)
    io.open(p, 'w', encoding='utf-8', newline='').write(s[:pos] + sitemap_block(avail) + s[pos:])
    print('sitemap.xml 已登记：', ', '.join(avail))


if __name__ == '__main__':
    for lang in available():
        build(lang)
    update_sitemap()
