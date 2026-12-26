# -*- coding: utf-8 -*-
"""「视频生成 API」能力分类页生成器：/<lang>/video-api（有文案文件的语言才生成）。

用法：cd scripts && PYTHONIOENCODING=utf-8 python video_hub_page.py     # 生成所有已有文案的语言，并更新 sitemap.xml
数据：scripts/video_hub_copy/data.json（由 scripts/video_hub_publish.py 从 drafts/video-hub/research/ 并入：能力、出处、示例视频）
文案：scripts/video_hub_copy/<lang>.json（只有页面自己的说明文字；能力的有无、细节、示例视频全部来自 data.json，不手写）
样式：assets/models/enterprise.css（顶栏、卡片、FAQ、页脚）+ assets/models/video-hub.css（能力表、视频卡片、版本对比、价格表）
企业接入、支付方式、信任与保障、开票和对公 FAQ 直接复用 enterprise_page / switch_pages 的函数和文案，口径和其他页一致。

内容原则：
  * 能力只写官方资料读到的：yes / no 需要出处和引文，官方没写就是 unknown，页面上显示「官方未说明」，不替厂商补。
  * 不排名、不写「最强 / 第一」。示例视频是各厂商官网展示的，注明由哪个型号生成、来源页面，版权归厂商。
  * 价格取自各型号专题页 JSON-LD 的最低价，实时价格以模型广场为准。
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
DATE = '2026-12-25'
VER = '20261207c'
LANGS, HL, OGL, NATIVE, SHORT = sp.LANGS, sp.HL, sp.OGL, sp.NATIVE, sp.SHORT
NAME = 'video-api'
SENT_SEP = {'zh': '。', 'ja': '。'}   # 句子之间的分隔：中日用「。」，其他语言用「. 」
COPY_DIR = os.path.join(ROOT, 'scripts', 'video_hub_copy')
LOGO = ep.LOGO
CAP_KEYS = ['t2v', 'i2v', 'first_last_frame', 'multi_reference', 'video_edit', 'video_extend', 'native_audio', 'lip_sync', 'motion_control']
# 价格表的计价单位键（文字在各语言文案的 units 里）：mtok 百万 Token、sec 秒、call 次、clip 段、sec5 每 5 秒。
# 按各型号专题页的写法；改了专题页的计价方式要同步改这里（生成时会打印每个型号取到的最低价条目，便于核对）。
UNIT_KEY = {
    'doubao-seedance-2-6': 'mtok', 'doubao-seedance-2-6-flash': 'mtok', 'doubao-seedance-2-5': 'mtok', 'doubao-seedance-2-5-flash': 'mtok', 'doubao-seedance-2-0': 'mtok', 'doubao-seedance-2-0-fast': 'mtok',
    'doubao-seedance-2-0-mini': 'mtok',
    'kling-video-v4': 'sec', 'kling-video-v4.5': 'sec', 'kling-omni-video': 'call', 'kling-video-v4-flash': 'sec', 'kling-3.0-turbo': 'sec', 'kling-motion-control': 'sec',
    'kling-advanced-lip-sync': 'sec5',
    'viduq4-preview': 'sec', 'viduq3-pro': 'sec', 'viduq3-turbo': 'sec',
    'wan3.0-video': 'sec', 'wan2.6-i2v': 'clip', 'wan2.5-i2v-preview': 'clip',
    'happyhorse-1.1-t2v': 'sec', 'happyhorse-1.1-i2v': 'sec', 'happyhorse-1.1-r2v': 'sec',
    'happyhorse-1.0-t2v': 'sec', 'happyhorse-1.0-i2v': 'sec', 'happyhorse-1.0-r2v': 'sec', 'happyhorse-1.0-video-edit': 'sec',
    'hailuo-h3': 'sec', 'muse-video': 'sec',
    'grok-imagine-video-1.5-preview': 'sec', 'grok-imagine-video': 'sec', 'grok-imagine-video-1.5-lite': 'sec',
}


def fam_name(c, key):
    return c['family'][key]['name']


def fam_vendor(c, key):
    return c['family'][key]['vendor']


def clip_id(url):
    """示例视频在文案里的键：官方地址去掉参数后的文件名（Hailuo 之类文件名固定叫 video.mp4 的用上一级目录名）。"""
    parts = re.sub(r'[?#].*$', '', url).rstrip('/').split('/')
    return parts[-2] if parts[-1] == 'video.mp4' else re.sub(r'\.\w+$', '', parts[-1])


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


# 「去使用」链接：跳到模型广场按型号名筛选（2026-12-07 用浏览器逐个验证过，每个关键词都能筛出对应型号）。
# 值是 keyword；以 & 开头的整段追加到 PRICING 后面。Grok 视频型号在广场里目前只有 grok-1.5-video（厂商 Grok (xAI)），
# 和 Grok 专题页写的 grok-imagine-video-* 型号名对不上，所以链到该厂商下的视频筛选，型号名待用户确认。
USE_KW = {
    'doubao-seedance-2-6': 'doubao-seedance-2-6', 'doubao-seedance-2-6-flash': 'doubao-seedance-2-6-flash', 'doubao-seedance-2-5': 'doubao-seedance-2-5', 'doubao-seedance-2-5-flash': 'doubao-seedance-2-5-flash',
    'doubao-seedance-2-0': 'doubao-seedance-2-0', 'doubao-seedance-2-0-fast': 'doubao-seedance-2-0-fast', 'doubao-seedance-2-0-mini': 'doubao-seedance-2-0-mini',
    'kling-video-v4': 'kling-video-v4', 'kling-video-v4.5': 'kling-video-v4.5', 'kling-video-v4-flash': 'kling-video-v4-flash', 'kling-omni-video': 'kling-omni-video',
    'kling-3.0-turbo': 'kling-3.0-turbo', 'kling-motion-control': 'kling-motion-control', 'kling-advanced-lip-sync': 'kling-advanced-lip-sync',
    'viduq4-preview': 'viduq4-preview', 'viduq3-pro': 'viduq3-pro', 'viduq3-turbo': 'viduq3-turbo',
    'wan3.0-video': 'wan3.0-video', 'wan2.6-i2v': 'wan2.6-i2v', 'wan2.5-i2v-preview': 'wan2.5-i2v-preview',
    'happyhorse-1.1-t2v': 'happyhorse-1.1', 'happyhorse-1.1-i2v': 'happyhorse-1.1', 'happyhorse-1.1-r2v': 'happyhorse-1.1',
    'happyhorse-1.0-t2v': 'happyhorse-1.0', 'happyhorse-1.0-i2v': 'happyhorse-1.0', 'happyhorse-1.0-r2v': 'happyhorse-1.0',
    'happyhorse-1.0-video-edit': 'happyhorse-1.0-video-edit',
    'hailuo-h3': 'hailuo', 'muse-video': 'muse-video',
    'grok-imagine-video-1.5-preview': '&provider=Grok+%28xAI%29&keyword=video', 'grok-imagine-video': '&provider=Grok+%28xAI%29&keyword=video',
    'grok-imagine-video-1.5-lite': '&provider=Grok+%28xAI%29&keyword=video',
}
NAME_FIX = {'hailuo-h3': 'Hailuo H3'}
CAP_ICON = {'t2v': 'pen', 't2v_': '', 'i2v': 'image', 'first_last_frame': 'repeat', 'multi_reference': 'layers', 'video_edit': 'tool',
            'video_extend': 'trend', 'native_audio': 'headset', 'lip_sync': 'message', 'motion_control': 'target'}


def use_url(slug):
    kw = USE_KW.get(slug)
    if kw is None:
        return PRICING
    return PRICING + (kw if kw.startswith('&') else '&keyword=' + kw)


def use_link(slug, c, cls='vh-use', name=''):
    al = f' aria-label="{H(c["use_label"])} {H(name)}"' if name else ''
    return f'<a class="{cls}" href="{H(use_url(slug))}" target="_blank" rel="noopener"{al}>{H(c["use_label"])}<span aria-hidden="true"> →</span></a>'


def load_local():
    """仓库里已有的官方示例视频（video_hub_publish.build_local 生成）：用于首屏视频墙、效果墙，和没有官方外链视频的型号。"""
    p = os.path.join(COPY_DIR, 'local_clips.json')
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
    避免 T2V 型号的「图生视频」显示成不支持。"""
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
    """企业接入、信任、FAQ 外壳等文案取自企业页文案；视频页自己的文案覆盖同名键。"""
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
    """从专题页 JSON-LD 里取最低价条目：(价格, 币种, 条目名)。中文页读 zh 专题页，其他语言读 en 专题页（美元）。"""
    src = 'zh' if lang == 'zh' else 'en'
    s = io.open(os.path.join(ROOT, src, 'models', slug + '.html'), encoding='utf-8').read()
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S).group(1))['@graph']
    prod = next(x for x in g if x.get('@type') == 'Product')
    agg = prod['offers']
    # 起步价只看「生成视频」的条目：排除输入图片 / 输入视频（Hailuo 第 6 张起的参考图价）和人脸检测（Kling 口型同步的前置步骤）
    bad = re.compile(r'输入|Face detection') if src == 'zh' else re.compile(r'\binput\b|Face detection', re.I)
    offs = [o for o in agg.get('offers', []) if not bad.search(o['name'])]
    assert offs, slug
    best = min(offs, key=lambda o: float(o['price']))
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
<link rel="stylesheet" href="/assets/models/video-hub.css?v={VER}">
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


WALL = ['seedance-2-0-official.mp4', 'tiger.mp4', 'speech-1.mp4', 'blush-fizz.mp4']   # 首屏视频墙：体积小、画面清楚的官方示例，Seedance 2.0 排第一


def fam_use_url(fam):
    kw = {'seedance': '&keyword=seedance', 'kling': '&keyword=kling', 'vidu': '&provider=Vidu', 'wan': '&keyword=wan', 'hailuo': '&keyword=hailuo',
          'muse': '&keyword=muse-video', 'grok': '&provider=Grok+%28xAI%29&keyword=video', 'happyhorse': '&keyword=happyhorse'}[fam]
    return PRICING + kw


def local_card(x, c, lang, wall=False, use=True):
    """仓库里的官方示例视频卡片：preload=none + 封面，点击播放；首屏视频墙的卡片静音循环，进入视口才加载。"""
    ratio = f'{x["width"]} / {x["height"]}'
    use_href = use_url(x['slug']) if x['slug'] else fam_use_url(x['family'])
    cr = (f'<a href="{H(x["source_page"])}" target="_blank" rel="noopener nofollow">{H(c["clip_source_hh"] if x.get("external") else c["clip_source"])}</a>' if x['source_page']
          else f'<span class="vh-cr">{H(c["clip_cr"])}</span>')
    if wall:
        v = (f'<video data-auto data-src="{H(x["video"])}" poster="{H(x["poster"])}" width="{x["width"]}" height="{x["height"]}" muted loop playsinline '
             f'preload="none" aria-label="{H(x["label"])}: {H(clip_cap(c, x["video"]))}"></video>')
        return (f'<figure class="vh-wall-i">{v}<figcaption><b>{H(x["label"])}</b><a href="{H(use_href)}" target="_blank" rel="noopener" aria-label="{H(c["use_label"])} {H(x["label"])}">{H(c["use_label"])}<span aria-hidden="true"> →</span></a></figcaption></figure>')
    ext = ' referrerpolicy="no-referrer"' if x.get('external') else ''
    v = (f'<video src="{H(x["video"])}" poster="{H(x["poster"])}" width="{x["width"]}" height="{x["height"]}" style="aspect-ratio:{ratio}" controls playsinline '
         f'preload="none"{ext} aria-label="{H(x["label"])}: {H(clip_cap(c, x["video"]))}"></video>')
    return (f'<figure class="vh-clip" data-fam="{x["family"]}">{v}<figcaption><b>{H(x["label"])}</b> · {H(clip_cap(c, x["video"]))}'
            f'<span class="vh-clip-ft">{cr}' + (f'<a class="vh-use sm" href="{H(use_href)}" target="_blank" rel="noopener" aria-label="{H(c["use_label"])} {H(x["label"])}">{H(c["use_label"])}<span aria-hidden="true"> →</span></a>' if use else '') + '</span></figcaption></figure>')


def hero(c, data, lang):
    ms = models_flat(data)
    local = load_local()
    clips = sum(len(m['clips']) for _, m in ms) + len(local)
    stats = [(str(len(ms)), c['stat_models']), (str(len(data['families'])), c['stat_vendors']), (str(len(CAP_KEYS)), c['stat_caps']),
             (str(clips), c['stat_clips']), (c['stat_key_b'], c['stat_key'])]
    st = ''.join(f'<div class="st{" hl" if i == 0 else ""}"><b>{H(b)}</b><span>{H(s)}</span></div>' for i, (b, s) in enumerate(stats))
    by = {os.path.basename(x['video']): x for x in local}
    wall = ''.join(local_card(by[n], c, lang, wall=True) for n in WALL if n in by)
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
      <div class="vh-wall" aria-label="{H(c['wall_lbl'])}">{wall}<p class="vh-wall-note">{H(c['wall_note'])}</p></div>
    </div>
    <div class="hero-stats">{st}</div>
  </div>
</header>
<main id="main">
'''


def strip(c, data, lang):
    """已接入的厂商：logo + 名称，点击跳到「最近两个版本」里对应厂商。"""
    icons = {'seedance': 'bytedance-color.svg', 'kling': 'kling.svg', 'vidu': 'vidu-color.svg', 'wan': 'qwen.svg', 'happyhorse': 'qwen.svg',
             'hailuo': 'minimax-color.svg', 'muse': 'meta-color.svg', 'grok': 'grok.svg'}
    items = ''.join(f'<a class="vh-v" href="#ver-{f["key"]}"><span class="vh-vl"><img src="/assets/icons/{icons[f["key"]]}" width="18" height="18" alt="" loading="lazy"></span>'
                    f'{H(fam_name(c, f["key"]))}</a>' for f in data['families'])
    return f'<section class="vh-strip" aria-label="{H(c["strip_lbl"])}"><div class="wrap"><span class="vh-strip-l">{H(c["strip_lbl"])}</span><div class="vh-strip-i">{items}</div></div></section>\n'


def picks(c, data, lang):
    """选型速查：按「你想做什么视频」列出官方资料写明支持该能力的各厂商最新型号，每个型号旁边「去使用」直达模型广场筛选。"""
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
    """效果速览：仓库里的官方示例视频，按厂商筛选；点封面播放。"""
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
    <div class="vh-gal">{cards}</div>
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


def clip_card(cl, lang, c, model_name):
    ratio = f'{cl["width"]} / {cl["height"]}'
    audio = ''
    cap = H(clip_cap(c, cl['video']))
    ptxt = clip_prompt(c, cl['video'])
    prompt = f'<p class="vh-prompt"><b>{H(c["clip_prompt"])}</b>{H(ptxt)}</p>' if ptxt else ''
    # 示例视频直接引用厂商官网的地址（不下载、不转存）：preload=metadata + #t=0.1 让浏览器只取开头并显示首帧；
    # referrerpolicy=no-referrer 让请求不带我们的页面地址（防盗链站点常按 Referer 拦截）。
    return (f'<figure class="vh-clip"><video data-src="{H(cl["video"])}#t=0.1" width="{cl["width"]}" height="{cl["height"]}" '
            f'style="aspect-ratio:{ratio}" controls playsinline preload="none" referrerpolicy="no-referrer" '
            f'aria-label="{H(model_name)}: {cap}"></video>'
            f'<figcaption><b>{H(model_name)}</b>{audio} · {cap}{prompt}'
            f'<a href="{H(cl["source_page"])}" target="_blank" rel="noopener nofollow">{H(c["clip_source"])}</a></figcaption></figure>')


def capability_blocks(c, data, lang):
    out = []
    ms = models_flat(data)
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
        clips = [(m, cl) for _, m in have for cl in m['clips'] if cl.get('capability') == key][:3]
        slugs = {x[1]['site_slug'] for x in have} | {sl for _, m in have for _, sl in m.get('members', [])}
        fams_have = {fk for fk, _ in have}
        locs = [x for x in load_local() if x['capability'] == key and (x['slug'] in slugs or (not x['slug'] and x['family'] in fams_have))]
        clip_html = ''
        cards_html = ''.join(clip_card(cl, lang, c, m['name']) for m, cl in clips) + ''.join(local_card(x, c, lang) for x in locs[:max(0, 3 - len(clips))])
        if cards_html:
            clip_html = '<div class="vh-clips">' + cards_html + '</div>'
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
    for lab, v in ((c['col_dur'], spec.get('dur')), (c['col_res'], spec.get('res')), (c['col_ratio'], spec.get('ratio'))):
        if v:
            facts.append(f'<div><dt>{H(lab)}</dt><dd>{H(v)}</dd></div>')
    # 版本卡片的文字取自文案文件的 models 键（访客文案，由调研结果改写），不直接显示调研里的原始备注；没写的字段就不显示。
    ov = (c.get('models') or {}).get(m['site_slug'], {})
    rel = f'<p class="vh-rel">{H(ov["rel"])}</p>' if ov.get('rel') else ''
    st = ''.join(f'<li>{H(x)}</li>' for x in ov.get('str', [])[:5])
    sc = ''.join(f'<li>{H(x)}</li>' for x in ov.get('scn', [])[:5])
    diff = f'<p class="vh-diff"><b>{H(ov.get("diff_lbl", c["diff_lbl"]))}</b>{H(ov["diff"])}</p>' if ov.get('diff') and label == 'latest' else ''
    clips = ''.join(clip_card(cl, lang, c, m['name']) for cl in m['clips'][:1])
    if not clips:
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
            (f'<div class="vh-lists"><div><b>{H(c["strengths_lbl"])}</b><ul>{st}</ul></div><div><b>{H(c["scen_lbl"])}</b><ul>{sc}</ul></div></div>' if (st or sc) else '') +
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
<script defer src="/assets/models/video-hub.js?v={VER}"></script>
</body>
</html>
'''


def build(lang):
    c = load_copy(lang)
    data = load_data(c)
    parts = [head(c, lang), '<body>\n', nav(c, lang), hero(c, data, lang), strip(c, data, lang), picks(c, data, lang), gallery(c, data, lang), matrix(c, data, lang), capability_blocks(c, data, lang),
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
