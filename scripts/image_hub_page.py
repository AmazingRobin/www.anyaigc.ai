# -*- coding: utf-8 -*-
"""「图片生成 API」能力分类页生成器：/<lang>/image-api（有文案文件的语言才生成）。

用法：cd scripts && PYTHONIOENCODING=utf-8 python image_hub_page.py     # 生成所有已有文案的语言，并更新 sitemap.xml
数据：scripts/image_hub_copy/data.json（由 scripts/image_hub_publish.py 从 drafts/image-hub/research/ 并入：能力、出处、引文）
示例图：scripts/image_hub_copy/local_images.json（仓库里各型号专题页已有的官方示例图，由 image_hub_publish.py 从 drafts/image-hub/inventory/ 筛选）
文案：scripts/image_hub_copy/<lang>.json（只有页面自己的说明文字；能力的有无来自 data.json，不手写）
样式：assets/models/enterprise.css（顶栏、卡片、FAQ、页脚）+ video-hub.css（能力表、版本对比、价格表，两个能力页共用 vh- 类名）+ image-hub.css（图片卡片）
企业接入、支付方式、信任与保障、开票 FAQ 直接复用 enterprise_page / switch_pages 的函数和文案，口径和其他页一致。

内容原则（同视频页）：
  * 能力只写官方资料读到的：yes 需要出处和引文，官方没写明就按不支持处理，页面上显示「—」，不替厂商补。
  * 不排名、不写「最强 / 第一」。示例图是仓库里各型号专题页已有的官方示例，注明由哪个型号生成。
  * 价格取自各型号专题页 JSON-LD（PRICE_PICK 指定取哪一条），实时价格以模型广场为准。
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enterprise_page as ep  # noqa: E402
import switch_pages as sp  # noqa: E402

ROOT, SITE, REG, PRICING, SUPPORT, CONSOLE, DOCS = sp.ROOT, sp.SITE, sp.REG, sp.PRICING, sp.SUPPORT, sp.CONSOLE, sp.DOCS
H, plain = sp.H, sp.plain
DATE = '2026-12-07'
VER = '20261208b'
VHVER = '20261207c'   # video-hub.css 的版本号（共用 vh- 类名）；改了 video-hub.css 要同步
LANGS, HL, OGL, NATIVE, SHORT = sp.LANGS, sp.HL, sp.OGL, sp.NATIVE, sp.SHORT
NAME = 'image-api'
SENT_SEP = {'zh': '。', 'ja': '。'}   # 句子之间的分隔：中日用「。」，其他语言用「. 」
COPY_DIR = os.path.join(ROOT, 'scripts', 'image_hub_copy')
LOGO = ep.LOGO
CAP_KEYS = ['t2i', 'i2i', 'multi_reference', 'inpaint', 'text_render', 'hires', 'multi_output', 'grounding', 'vary_upscale']
# 价格表的计价单位键（文字在各语言文案的 units 里）：img 张、mtok 百万输出 Token、call 次（一次操作）、unit 计费单位。
UNIT_KEY = {
    'gpt-image-2.6-sunburst': 'mtok', 'gpt-image-2.6-flare': 'mtok', 'gpt-image-2.5-sunburst': 'mtok', 'gpt-image-2.5-flare': 'mtok', 'gpt-image-2': 'mtok',
    'nano-banana-3': 'img', 'nano-banana-2.1': 'img', 'nano-banana-2': 'img', 'nano-banana-pro': 'img',
    'seedream-5.5': 'img', 'seedream-5.0-pro': 'img', 'seedream-5.0-lite': 'img', 'seedream-4.5': 'img',
    'qwen-image-3.0': 'img', 'qwen-image-3.0-pro': 'img', 'qwen-image-2.0-2026-03-03': 'img', 'qwen-image-max': 'call', 'z-image-turbo': 'call',
    'wan2.7-image-pro': 'img',
    'grok-imagine-image-2.0': 'img', 'grok-imagine-image': 'img', 'grok-imagine-image-quality': 'img',
    'midjourney': 'call', 'muse-image': 'img', 'kling-image-3.0': 'img', 'vidu-image-q2': 'img',
}
# 价格表取专题页 JSON-LD 里的哪一条：'min' 取最低价；整数取第几条（0 起）。GPT Image 按 Token 计费，取「图片输出」（第 3 条）；
# Midjourney 取 Imagine（第 1 条），最低的是上传参考图（$0.000595），不是出图价。
PRICE_PICK = {
    'gpt-image-2.6-sunburst': 2, 'gpt-image-2.6-flare': 2, 'gpt-image-2.5-sunburst': 2, 'gpt-image-2.5-flare': 2, 'gpt-image-2': 2,
    'midjourney': 0,
}

# 专题页只写「计费基价 × 倍率」的型号（Qwen Image 3.0 / 3.0 Pro），价格表改写专题页示例里算好的「1 张输出」价：(中文页价格, 币种, 英文页美元价)。
# 3.0：基价 × 18；3.0 Pro：1K 输出基价 × 25（专题页「1 张输出，无参考图」示例）。改了专题页的倍率或汇率要同步改这里。
PRICE_FIX = {'qwen-image-3.0': ('0.19', 'CNY', '0.02862'), 'qwen-image-3.0-pro': ('0.27', 'CNY', '0.03975')}


def fam_name(c, key):
    return c['family'][key]['name']


def fam_vendor(c, key):
    return c['family'][key]['vendor']


def clip_id(path):
    """示例图在文案里的键：文件名去掉扩展名。"""
    return re.sub(r'\.\w+$', '', os.path.basename(path))


def clip_cap(c, url):
    return c['clips'][clip_id(url)]['cap']


def clip_prompt(c, url):
    return c['clips'][clip_id(url)].get('prompt', '')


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


# 「去使用」链接：跳到模型广场按型号名筛选（keyword 取模型广场里的真实型号名；2026-12-07 按价格快照核对型号名，浏览器验证见交付说明）。
# 值是 keyword；以 & 开头的整段追加到 PRICING 后面。广场里没有单独型号的（grok-imagine-image-2.0、wan2.7-image-pro、kling 图片）链到厂商筛选。
USE_KW = {
    'gpt-image-2.6-sunburst': 'gpt-image-2.6-sunburst', 'gpt-image-2.6-flare': 'gpt-image-2.6-flare', 'gpt-image-2.5-sunburst': 'gpt-image-2.5-sunburst',
    'gpt-image-2.5-flare': 'gpt-image-2.5-flare', 'gpt-image-2': 'gpt-image-2',
    'nano-banana-3': 'gemini-nano-banana-3', 'nano-banana-2.1': 'gemini-nano-banana-2.1', 'nano-banana-2': 'gemini-3.1-flash-image', 'nano-banana-pro': 'gemini-3-pro-image',
    'seedream-5.5': 'doubao-seedream-5-5', 'seedream-5.0-pro': 'doubao-seedream-5-0-pro', 'seedream-5.0-lite': 'doubao-seedream-5-0-260128',
    'seedream-4.5': 'doubao-seedream-4-5',
    'qwen-image-3.0': 'qwen-image-3.0', 'qwen-image-3.0-pro': 'qwen-image-3.0-pro', 'qwen-image-2.0-2026-03-03': 'qwen-image-2.0',
    'qwen-image-max': 'qwen-image-max', 'z-image-turbo': 'z-image-turbo', 'wan2.7-image-pro': '&provider=Qwen&keyword=image',
    'grok-imagine-image-2.0': 'grok-imagine-image', 'grok-imagine-image': 'grok-imagine-image',
    'grok-imagine-image-quality': '&provider=Grok+%28xAI%29&keyword=image',
    'midjourney': 'mj_imagine', 'muse-image': 'muse-image', 'kling-image-3.0': '&keyword=kling-image', 'vidu-image-q2': 'vidu-image-q2',
}
NAME_FIX = {}
def use_url(slug):
    kw = USE_KW.get(slug)
    if kw is None:
        return PRICING
    return PRICING + (kw if kw.startswith('&') else '&keyword=' + kw)


def use_link(slug, c, cls='vh-use', name=''):
    al = f' aria-label="{H(c["use_label"])} {H(name)}"' if name else ''
    return f'<a class="{cls}" href="{H(use_url(slug))}" target="_blank" rel="noopener"{al}>{H(c["use_label"])}<span aria-hidden="true"> →</span></a>'


def load_local():
    """仓库里各型号专题页已有的官方示例图（image_hub_publish.py 从盘点结果筛选）：首屏图片墙、效果速览、版本卡片、能力分块都用它。"""
    p = os.path.join(COPY_DIR, 'local_images.json')
    return json.load(io.open(p, encoding='utf-8')) if os.path.isfile(p) else []


def local_for(local, slugs):
    return [x for x in local if x['slug'] and x['slug'] in slugs]


def load_data(c=None):
    """调研数据（data.json）。c 是某个语言的文案：能力补充说明取自 c['details']（键「slug|能力」），没写的显示「官方写明支持」一类默认说明。"""
    d = json.load(io.open(os.path.join(COPY_DIR, 'data.json'), encoding='utf-8'))
    det = (c or {}).get('details', {})
    for f in d['families']:   # 不在 AnyAIGC 上的官方型号（如 Hailuo 2.3）没有专题页和价格，不放进本页
        f['models'] = [m for m in f['models'] if os.path.isfile(os.path.join(ROOT, 'zh', 'models', m['site_slug'] + '.html'))]
        for m in f['models']:
            m['name'] = NAME_FIX.get(m['site_slug'], m['name'])
            for k, v in m['caps'].items():
                v['detail'] = det.get(f"{m['site_slug']}|{k}", '')
    return d


def merge_models(ms):
    """同一厂商、同一档位（latest / previous）下的多个型号（如 HappyHorse 1.1 的 T2V / I2V / R2V）合成一行：
    能力取并集（任一型号 yes 即 yes；全部 no 才是 no；其余 unknown）。总表和版本对比按「版本」展示，
    避免只开放部分操作的型号（如 GPT Image 的 Sunburst / Flare）把另一项能力显示成不支持。"""
    toks = [m['name'].split() for m in ms]
    n = 0
    while all(len(t) > n + 1 for t in toks) and len({t[n] for t in toks}) == 1:
        n += 1
    prefix = ' '.join(toks[0][:n])
    members = [(' '.join(t[n:]), m['site_slug']) for t, m in zip(toks, ms)]
    caps = {}
    for k in CAP_KEYS:
        cs = [m['caps'][k] for m in ms]
        ys = [c for c in cs if c['state'] == 'yes']
        if ys:
            caps[k] = {'state': 'yes', 'detail': next((c.get('detail', '') for c in ys if c.get('detail')), ''),
                       'source_url': ys[0].get('source_url', ''), 'quote': ys[0].get('quote', '')}
        elif all(c['state'] == 'no' for c in cs):
            caps[k] = dict(cs[0])
        else:
            caps[k] = {'state': 'unknown', 'detail': '', 'source_url': cs[0].get('source_url', '')}
    first = ms[0]

    def uniq(key):
        return list(dict.fromkeys(x for m in ms for x in m.get(key, [])))
    return {'name': prefix + ' (' + ' / '.join(x for x, _ in members) + ')', 'prefix': prefix, 'members': members,
            'site_slug': first['site_slug'], 'role': first['role'], 'caps': caps,
            'max_duration_s': first.get('max_duration_s', ''), 'max_resolution': first.get('max_resolution', ''),
            'aspect_ratios': first.get('aspect_ratios', ''), 'official_release_note': first.get('official_release_note', ''),
            'diff_vs_previous': next((m['diff_vs_previous'] for m in ms if m.get('diff_vs_previous')), ''),
            'strengths_official': uniq('strengths_official'), 'scenarios': uniq('scenarios'), 'sources': uniq('sources'),
            'clips': [c for m in ms for c in m['clips']]}


def merged(f):
    """按「版本」合并后的型号列表：同一档位（latest / previous）有多个型号就合成一个，extra 保持独立。"""
    groups = {}
    for m in f['models']:
        if m['role'] in ('latest', 'previous'):
            groups.setdefault(m['role'], []).append(m)
    out, done = [], set()
    for m in f['models']:
        r = m['role']
        if r in groups and len(groups[r]) > 1:
            if r not in done:
                done.add(r)
                out.append(merge_models(groups[r]))
        else:
            out.append(m)
    return out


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


def cheapest(slug, lang='zh'):
    """从专题页 JSON-LD 里取价格条目：(价格, 币种, 条目名)。中文页读 zh 专题页，其他语言读 en 专题页（美元）。取哪一条见 PRICE_PICK。"""
    src = 'zh' if lang == 'zh' else 'en'
    t = io.open(os.path.join(ROOT, src, 'models', slug + '.html'), encoding='utf-8').read()
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))['@graph']
    prod = next(x for x in g if x.get('@type') == 'Product')
    offs = prod['offers'].get('offers', [])
    assert offs, slug
    if slug in PRICE_FIX:
        zp, zc, ep_ = PRICE_FIX[slug]
        return (zp, zc, 'output x1') if lang == 'zh' else (ep_, 'USD', 'output x1')
    pick = PRICE_PICK.get(slug, 'min')
    best = min(offs, key=lambda o: float(o['price'])) if pick == 'min' else offs[pick]
    return best['price'], best['priceCurrency'], best['name']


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
<link rel="stylesheet" href="/assets/models/image-hub.css?v={VER}">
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


WALL = ['typography-poster.webp', 'indie-film-posters.webp', '5.5-h-type.webp', 'hero-37.webp']   # 首屏图片墙：GPT Image 2、Nano Banana、Seedream 5.5、Grok Imagine Image 2.0 各一张，画面清楚、带文字


def fam_use_url(fam):
    kw = {'gpt': '&keyword=gpt-image', 'nano': '&keyword=gemini', 'seedream': '&keyword=seedream', 'qwen': '&provider=Qwen&keyword=image', 'grok': '&keyword=grok-imagine-image',
          'midjourney': '&keyword=mj_', 'muse': '&keyword=muse-image', 'kling': '&provider=Kling', 'vidu': '&keyword=vidu-image'}[fam]
    return PRICING + kw


def local_card(x, c, lang, wall=False, use=True, first=False):
    """仓库里的官方示例图卡片：首屏图片墙的卡片显示图片 + 型号名 + 「去使用」；其余卡片带说明、提示词、来源。"""
    use_href = use_url(x['slug']) if x['slug'] else fam_use_url(x['family'])
    cap = clip_cap(c, x['file'])
    alt = f'{x["label"]}: {cap}'
    prio = ' fetchpriority="high"' if first else ' loading="lazy"'
    img = f'<img src="{H(x["file"])}" width="{x["width"]}" height="{x["height"]}" alt="{H(alt)}" decoding="async"{prio}>'
    if wall:
        return (f'<figure class="vh-wall-i">{img}<figcaption><b>{H(x["label"])}</b><a href="{H(use_href)}" target="_blank" rel="noopener" '
                f'aria-label="{H(c["use_label"])} {H(x["label"])}">{H(c["use_label"])}<span aria-hidden="true"> →</span></a></figcaption></figure>')
    cr = (f'<a href="{H(x["source_page"])}" target="_blank" rel="noopener nofollow">{H(c["clip_source"])}</a>' if x['source_page']
          else f'<span class="vh-cr">{H(c["clip_cr"])}</span>')
    ptxt = clip_prompt(c, x['file'])
    prompt = f'<p class="vh-prompt"><b>{H(c["clip_prompt"])}</b>{H(ptxt)}</p>' if ptxt else ''
    link = (f'<a class="vh-use sm" href="{H(use_href)}" target="_blank" rel="noopener" aria-label="{H(c["use_label"])} {H(x["label"])}">'
            f'{H(c["use_label"])}<span aria-hidden="true"> →</span></a>') if use else ''
    return (f'<figure class="vh-clip ih-img" data-fam="{x["family"]}">{img}<figcaption><b>{H(x["label"])}</b> · {H(cap)}{prompt}'
            f'<span class="vh-clip-ft">{cr}{link}</span></figcaption></figure>')


def hero(c, data, lang):
    ms = models_flat(data)
    local = load_local()
    stats = [(str(len(ms)), c['stat_models']), (str(len(data['families'])), c['stat_vendors']), (str(len(CAP_KEYS)), c['stat_caps']),
             (str(len(local)), c['stat_clips']), (c['stat_key_b'], c['stat_key'])]
    st = ''.join(f'<div class="st{" hl" if i == 0 else ""}"><b>{H(b)}</b><span>{H(s)}</span></div>' for i, (b, s) in enumerate(stats))
    by = {os.path.basename(x['file']): x for x in local}
    pick = [by[n] for n in WALL if n in by] or local
    wall = ''.join(local_card(x, c, lang, wall=True, first=(i == 0)) for i, x in enumerate(pick[:4]))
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
      <div class="vh-wall ih-wall" aria-label="{H(c['wall_lbl'])}">{wall}<p class="vh-wall-note">{H(c['wall_note'])}</p></div>
    </div>
    <div class="hero-stats">{st}</div>
  </div>
</header>
<main id="main">
'''


def strip(c, data, lang):
    """已接入的厂商：logo + 名称，点击跳到「最近两个版本」里对应厂商。"""
    icons = {'gpt': 'openai.svg', 'nano': 'nanobanana-color.svg', 'seedream': 'bytedance-color.svg', 'qwen': 'qwen.svg', 'grok': 'grok.svg',
             'midjourney': 'midjourney.svg', 'muse': 'meta-color.svg', 'kling': 'kling.svg', 'vidu': 'vidu-color.svg'}
    items = ''.join(f'<a class="vh-v" href="#ver-{f["key"]}"><span class="vh-vl"><img src="/assets/icons/{icons[f["key"]]}" width="18" height="18" alt="" loading="lazy"></span>'
                    f'{H(fam_name(c, f["key"]))}</a>' for f in data['families'])
    return f'<section class="vh-strip ih-strip" aria-label="{H(c["strip_lbl"])}"><div class="wrap"><span class="vh-strip-l">{H(c["strip_lbl"])}</span><div class="vh-strip-i">{items}</div></div></section>\n'


def picks(c, data, lang):
    """选型速查：按「你想做什么图」列出官方资料写明支持该能力的各厂商最新型号，每个型号旁边「去使用」直达模型广场筛选。"""
    cards = []
    for key, title, desc in c['picks']:
        chips = []
        for f in data['families']:
            for m in merged(f):
                if m['role'] == 'latest' and yes(m, key):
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


def gallery(c, data, lang):
    """效果速览：仓库里的官方示例图，按厂商筛选。"""
    local = load_local()
    fams = []
    for x in local:
        if x['family'] not in fams:
            fams.append(x['family'])
    tabs = f'<button class="vh-ft on" type="button" data-f="all">{H(c["gal_all"])}</button>' + ''.join(
        f'<button class="vh-ft" type="button" data-f="{k}">{H(fam_name(c, k))}</button>' for k in fams)
    cards = ''.join(local_card(x, c, lang) for x in local)
    return f'''<section class="sec soft" id="gallery" aria-labelledby="gallery-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['gal_tag'])}</span><h2 class="h2" id="gallery-title">{H(c['gal_h2'])}</h2><p class="sub">{H(c['gal_sub'])}</p></div>
    <div class="vh-ftabs" role="group" aria-label="{H(c['gal_tag'])}">{tabs}</div>
    <div class="vh-gal ih-gal">{cards}</div>
  </div>
</section>
'''


def load_demos():
    '''过程演示素材（image_hub_demos.py 转码后放进 assets/models/image-hub/）：多轮编辑、前后对比、透明素材、图层拆分、动图。'''
    p = os.path.join(COPY_DIR, 'demos.json')
    return json.load(io.open(p, encoding='utf-8')) if os.path.isfile(p) else []


def demo_card(x, c, lang):
    cl = c['clips'][x['id']]
    cap, ptxt = cl['cap'], cl.get('prompt', '')
    use_href = use_url(x['slug']) if x['slug'] else fam_use_url(x['family'])
    alt = f'{x["label"]}: {cap}'
    if x['type'] == 'video':
        # 视频进入视口才加载并静音循环播放（image-hub.js）；封面是几十 KB 的 webp
        media = (f'<video data-src="{H(x["video"])}" poster="{H(x["poster"])}" width="{x["width"]}" height="{x["height"]}" muted loop playsinline '
                 f'preload="none" aria-label="{H(alt)}"></video>')
    else:
        media = f'<img src="{H(x["file"])}" width="{x["width"]}" height="{x["height"]}" alt="{H(alt)}" loading="lazy" decoding="async">'
    prompt = f'<p class="vh-prompt"><b>{H(c["clip_prompt"])}</b>{H(ptxt)}</p>' if ptxt else ''
    return (f'<figure class="vh-clip ih-demo"><div class="ih-demo-m" style="aspect-ratio:{x["width"]} / {x["height"]}">{media}</div>'
            f'<figcaption><b>{H(x["label"])}</b> · {H(cap)}{prompt}<span class="vh-clip-ft"><a href="{H(x["source_page"])}" target="_blank" rel="noopener nofollow">{H(c["clip_source"])}</a>'
            f'<a class="vh-use sm" href="{H(use_href)}" target="_blank" rel="noopener" aria-label="{H(c["use_label"])} {H(x["label"])}">{H(c["use_label"])}<span aria-hidden="true"> →</span></a></span></figcaption></figure>')


def demos(c, data, lang):
    '''过程演示：各厂商官网上的多轮编辑、前后对比、透明素材、图层拆分、动图。素材都下载后放在站内（assets/models/image-hub/）。'''
    items = load_demos()
    if not items:
        return ''
    blocks = []
    for key, (title, desc) in c['demo_groups'].items():
        cards = ''.join(demo_card(x, c, lang) for x in items if x['group'] == key)
        if cards:
            blocks.append(f'<div class="ih-demo-g"><h3>{H(title)}</h3><p>{H(desc)}</p><div class="ih-demos">{cards}</div></div>')
    return f'''<section class="sec" id="demos" aria-labelledby="demos-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['demo_tag'])}</span><h2 class="h2" id="demos-title">{H(c['demo_h2'])}</h2><p class="sub">{H(c['demo_sub'])}</p></div>
    {''.join(blocks)}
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
            role = {'latest': c['role_latest'], 'previous': c['role_prev'], 'extra': ''}[m['role']]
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
    local = load_local()
    for key, label, short, intro, scenes in c['caps']:
        have = [(fk, m) for fk, m in ms if yes(m, key)]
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
        slugs = {x[1]['site_slug'] for x in have} | {sl for _, m in have for _, sl in m.get('members', [])}
        fams_have = {fk for fk, _ in have}
        locs = [x for x in local if x['capability'] == key and (x['slug'] in slugs or (not x['slug'] and x['family'] in fams_have))]
        cards_html = ''.join(local_card(x, c, lang) for x in locs[:3])
        clip_html = f'<div class="vh-clips ih-clips">{cards_html}</div>' if cards_html else ''
        out.append(f'''<section class="sec{' soft' if len(out) % 2 == 0 else ''}" id="cap-{key}" aria-labelledby="cap-{key}-title">
  <div class="wrap">
    <div class="vh-cap-hd"><span class="tag">{H(short)}</span><h2 class="h2 sm" id="cap-{key}-title">{H(label)}{H(c.get('cap_h2_suffix', ''))}</h2><p class="sub">{H(intro)}</p></div>
    <div class="vh-scenes"><b>{H(c['scenes_lbl'])}</b>{H(scenes)}</div>
    <ul class="vh-models">{''.join(rows)}</ul>
    {clip_html}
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
    for lab, v in ((c['col_res'], spec.get('res')), (c['col_ratio'], spec.get('ratio')), (c['col_n'], spec.get('n'))):
        if v:
            facts.append(f'<div><dt>{H(lab)}</dt><dd>{H(v)}</dd></div>')
    # 版本卡片的文字取自文案文件的 models 键（访客文案，由调研结果改写），不直接显示调研里的原始备注；没写的字段就不显示。
    ov = (c.get('models') or {}).get(m['site_slug'], {})
    rel = f'<p class="vh-rel">{H(ov["rel"])}</p>' if ov.get('rel') else ''
    st = ''.join(f'<li>{H(x)}</li>' for x in ov.get('str', [])[:5])
    sc = ''.join(f'<li>{H(x)}</li>' for x in ov.get('scn', [])[:5])
    diff = f'<p class="vh-diff"><b>{H(ov.get("diff_lbl", c["diff_lbl"]))}</b>{H(ov["diff"])}</p>' if ov.get('diff') and label == 'latest' else ''
    slugs = {m['site_slug']} | {sl for _, sl in m.get('members', [])}
    clips = ''.join(local_card(x, c, lang, use=False) for x in local_for(load_local(), slugs)[:1])
    srcs = list(dict.fromkeys(m.get('sources', [])))[:3]
    seen, labels = {}, []
    for u in srcs:   # 同一域名有多个页面时加序号，避免一排相同的域名
        h = host(u)
        seen[h] = seen.get(h, 0) + 1
        labels.append(h if sum(1 for x in srcs if host(x) == h) == 1 else f'{h} ({seen[h]})')
    src = ' · '.join(f'<a href="{H(u)}" target="_blank" rel="noopener nofollow">{H(lb)}</a>' for u, lb in zip(srcs, labels))
    badge = {'latest': c['role_latest'], 'previous': c['role_prev'], 'extra': ''}[label]
    return (f'<article class="vh-ver"><div class="vh-ver-hd"><span class="vh-badge {label}">{H(badge)}</span><h3>{nm}</h3></div>{rel}'
            f'<ul class="vh-chips">{chips}</ul>' + (f'<dl class="vh-facts">{"".join(facts)}</dl>' if facts else '') + diff +
            (f'<div class="vh-lists">' + (f'<div><b>{H(c["strengths_lbl"])}</b><ul>{st}</ul></div>' if st else '') + (f'<div><b>{H(c["scen_lbl"])}</b><ul>{sc}</ul></div>' if sc else '') + '</div>' if (st or sc) else '') +
            clips + f'<div class="vh-ver-ft">{use_link(m["site_slug"], c, "vh-use big", m["name"])}' + (f'<p class="vh-from">{H(c["src_from"])}{src}</p>' if src else '') + '</div></article>')


def versions(c, data, lang):
    blocks = []
    for f in data['families']:
        ms = merged(f)
        latest = [m for m in ms if m['role'] == 'latest']
        prev = [m for m in ms if m['role'] == 'previous']
        if not latest:
            continue
        fam = fam_name(c, f['key'])
        vendor = fam_vendor(c, f['key'])
        cards = ''.join(version_card(m, f['key'], lang, c, 'latest') for m in latest[:1])
        cards += ''.join(version_card(m, f['key'], lang, c, 'previous') for m in prev[:1])
        two = ' two' if prev else ''
        blocks.append(f'<div class="vh-fam-blk" id="ver-{f["key"]}"><h3 class="vh-fam-h">{H(fam)}<span>{H(vendor)}</span></h3><div class="vh-vers{two}">{cards}</div>'
                      f'<p class="vh-checked">{H(c["checked_lbl"])}{H(f["checked_on"])}</p></div>')
    return f'''<section class="sec soft" id="versions" aria-labelledby="versions-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['ver_tag'])}</span><h2 class="h2" id="versions-title">{H(c['ver_h2'])}</h2><p class="sub">{H(c['ver_sub'])}</p></div>
    {''.join(blocks)}
  </div>
</section>
'''


def pricing(c, data, lang):
    rows = []
    cur_line = []
    for f in data['families']:
        for m in f['models']:
            slug = m['site_slug']
            if not os.path.isfile(os.path.join(ROOT, 'zh', 'models', slug + '.html')):
                continue   # 不在 AnyAIGC 上的官方上一版（如 Hailuo 2.3）没有价格，只出现在能力对比里
            price, cur, item = cheapest(slug, lang)
            unit = c['units'][UNIT_KEY[slug]]
            link = model_page(lang, slug)
            nm = f'<a href="{link}">{H(m["name"])}</a>' if link else H(m['name'])
            rows.append(f'<tr><th scope="row">{nm}</th><td>{H(fam_name(c, f["key"]))}</td><td class="p">{H(money(price, cur))} / {H(unit)}</td><td>{use_link(slug, c, "vh-use sm", m["name"])}</td></tr>')
            cur_line.append(f'{slug}: {price} {cur} ← {item}')
    print('\n'.join(cur_line))
    return f'''<section class="sec" id="pricing" aria-labelledby="pricing-title">
  <div class="wrap">
    <div class="center"><span class="tag">{H(c['price_tag'])}</span><h2 class="h2" id="pricing-title">{H(c['price_h2'])}</h2><p class="sub">{c['price_sub']}</p></div>
    <div class="vh-tablewrap" tabindex="0" role="region" aria-label="{H(c['price_h2'])}"><table class="vh-price">
      <thead><tr><th scope="col">{H(c['col_model'])}</th><th scope="col">{H(c['col_vendor'])}</th><th scope="col">{H(c['col_from'])}</th><th scope="col">{H(c['col_use'])}</th></tr></thead>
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
<script defer src="/assets/models/image-hub.js?v={VER}"></script>
</body>
</html>
'''


def build(lang):
    c = load_copy(lang)
    data = load_data(c)
    parts = [head(c, lang), '<body>\n', nav(c, lang), hero(c, data, lang), strip(c, data, lang), picks(c, data, lang), gallery(c, data, lang), demos(c, data, lang), matrix(c, data, lang), capability_blocks(c, data, lang),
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


def copy_ready(lang):
    """文案里是否有所有已收录型号的 models / specs 条目。新增型号后其他语言的文案还没翻译时，这个语言先跳过，已有页面保持不变（不覆盖、不改 sitemap）。"""
    c = json.load(io.open(os.path.join(COPY_DIR, lang + '.json'), encoding='utf-8'))
    # 直接读 data.json：load_data 会按「中文专题页存在」过滤型号，新型号的专题页还没建好时检查不到缺文案
    d = json.load(io.open(os.path.join(COPY_DIR, 'data.json'), encoding='utf-8'))
    slugs = [m['site_slug'] for f in d['families'] for m in f['models']]
    missing = [s for s in slugs if s not in c.get('models', {})]
    if missing:
        print(f'{lang}: 文案里没有 {", ".join(missing)}，跳过（先翻译），页面保持不变')
        return False
    return True


if __name__ == '__main__':
    ready = [lang for lang in available() if copy_ready(lang)]
    for lang in ready:
        build(lang)
    if len(ready) == len(available()):
        update_sitemap()
    else:
        print('有语言被跳过：sitemap.xml 保持不变（翻译补齐后重新运行）')
