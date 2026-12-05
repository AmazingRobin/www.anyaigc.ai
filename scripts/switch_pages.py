# -*- coding: utf-8 -*-
"""迁移指南页生成器：/<lang>/switch/<来源>，目前只有「从 OpenRouter 迁移」，生成 zh en ja ko es de 六种语言。

用法：PYTHONIOENCODING=utf-8 python scripts/switch_pages.py          # 生成所有已有文案的语言，并更新 sitemap.xml
检查：PYTHONIOENCODING=utf-8 python scripts/check_guides.py
分享图：PYTHONIOENCODING=utf-8 python scripts/og_switch.py

文案来源：
  scripts/switch_copy/zh.json   中文页（用户确认的中文原稿；企业接入文案取自 trust.py / payments.py 和本文件）
  scripts/switch_copy/en.json   英文页，也是 ja ko es de 的翻译源（翻译简报 scripts/i18n/briefs/switch.md，
                                工作流 scripts/i18n/workflows/switch-i18n.js，自检 scripts/i18n/check_switch_copy.py）
  scripts/switch_copy/std.json  非中文页的企业接入、支付方式、信任与保障、5 条固定 FAQ：从已复核的 claude 专题页原样取出
                                （scripts/switch_std.py），和模型页逐字一致，不用重新翻译
  文案里的 {lang} {home} {pricing} {reg} {docs} {support} {privacy} {terms} 占位符由 fill() 按语言替换。
  代码示例（CASES）和型号对照（MODEL_ROWS）各语言共用，只有问候语 hello 和 Claude Code 的 Key 占位 cc_key 随语言。

内容原则（用户 2026-12-04 确认）：
  * 参考页是 OpenLux 的迁移页，只借用结构（三步迁移、Base URL 对照、改前改后代码、模型名对照、FAQ）。
  * 产品功能只写 zh/en 模型页里已有出处的内容；没有出处的不写，也不写「我们没有」。
    不写：令牌分组和倍率、:floor/:nitro、provider.sort、models 备选、自动换线路重试、Batch、BYOK、
    自动路由模型、免费模型、LangChain / Vercel AI SDK / Cline 等没有教程出处的集成、与 OpenRouter 的手续费对比。
  * 链接常量已带 ?aff=oOK7&channel=c_wpduopc9（scripts/aff_links.py 的规则）。
  * 中文页写增值税发票、对公转账、合同；非中文页只写「在控制台自助开具发票」（用户 2026-11-17 确认的海外口径）。
    「国内网络通常无需额外代理」只有中文页可以写。
出处（行号以 2026-12-04 的仓库为准）：
  Base URL、Bearer 鉴权、sk- 开头的 Key：en/models/gpt-5.5.html:522-523、deepseek-v4-pro.html:555-556
  Anthropic 格式 /v1/messages，base_url 不带 /v1：en/models/claude.html:304、:648
  Claude Code 的 ANTHROPIC_BASE_URL、ANTHROPIC_AUTH_TOKEN、一行安装：en/models/claude.html:344、:675-685
  GPT-6 工具调用走 /v1/responses：AGENTS.md:33；Gemini 兼容端点：en/models/gemini-3.1-pro-preview.html:523
  Claude 并发不限、提示词缓存：zh/models/claude.html:357、en/models/claude.html:609
  国内网络：zh/models/claude.html:296（只有中文页可以写）
OpenRouter 一侧的写法取自其官方文档（drafts/keywords/research-4/or-docs，2026-12-04 取回）：
  openai-sdk.md、claude-code.md、guides_routing_model-fallbacks.md（Anthropic SDK 示例）、quickstart.md。
"""
import html
import io
import json
import os
import re

import payments
import trust

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.anyaigc.ai'
AFF = '?aff=oOK7&channel=c_wpduopc9'
REG = 'https://anyaigc.ai/register' + AFF
CONSOLE = 'https://anyaigc.ai/console' + AFF
PRICING = 'https://anyaigc.ai/pricing' + AFF
SUPPORT = 'https://anyaigc.ai/customersupport' + AFF
DOCS = 'https://docs.anyaigc.ai'
DATE = '2026-12-05'   # 页面最后修改日期（JSON-LD dateModified、sitemap lastmod）；文中「2026-12-04 核对」是 OpenRouter 官方文档的核对日期，不随之改
VER = '20261205'
SB_VER = '20261125'
LM_CSS_VER = '20261123c'   # 与模型页引用的 lang-menu.css / lang-menu.js 版本保持一致
LM_JS_VER = '20261117c'
SOURCE = 'openrouter'
LANGS = ('zh', 'en', 'ja', 'ko', 'es', 'de')
HL = {'zh': 'zh-CN', 'en': 'en', 'ja': 'ja', 'ko': 'ko', 'es': 'es', 'de': 'de'}
OGL = {'zh': 'zh_CN', 'en': 'en_US', 'ja': 'ja_JP', 'ko': 'ko_KR', 'es': 'es_ES', 'de': 'de_DE'}
NATIVE = {'zh': '中文', 'en': 'English', 'ja': '日本語', 'ko': '한국어', 'es': 'Español', 'de': 'Deutsch'}
SHORT = {'zh': 'ZH', 'en': 'EN', 'ja': 'JA', 'ko': 'KO', 'es': 'ES', 'de': 'DE'}
COPY_DIR = os.path.join(ROOT, 'scripts', 'switch_copy')

H = html.escape


def hl(code):
    """⟦…⟧ 标出的是迁移时要改的片段；其余原样转义。"""
    out = H(code, quote=False)
    return out.replace('⟦', '<mark>').replace('⟧', '</mark>')


def plain(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


# ---------------------------------------------------------------- 文案
def available():
    """已有文案文件的语言（按 LANGS 顺序）。菜单、hreflang、sitemap 只列这些。"""
    return [l for l in LANGS if os.path.isfile(os.path.join(COPY_DIR, l + '.json'))]


def fill(o, lang):
    """把文案里的占位符换成这个语言的链接（递归处理字符串、列表、字典）。"""
    if isinstance(o, str):
        for k, v in (('{lang}', lang), ('{home}', '/' if lang == 'zh' else f'/{lang}/'), ('{pricing}', PRICING), ('{reg}', REG),
                     ('{docs}', DOCS), ('{support}', SUPPORT), ('{privacy}', '/privacy' if lang == 'zh' else f'/{lang}/privacy'),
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


def load_std(lang):
    return json.load(io.open(os.path.join(COPY_DIR, 'std.json'), encoding='utf-8'))[lang]


MODEL_ROWS = [
    ('anthropic/claude-opus-5.5', 'claude-opus-5-5'), ('anthropic/claude-sonnet-5.5', 'claude-sonnet-5-5'),
    ('anthropic/claude-haiku-5.5', 'claude-haiku-5-5'), ('anthropic/claude-fable-5.2', 'claude-fable-5-2'),
    ('anthropic/claude-opus-4.8', 'claude-opus-4-8'), ('anthropic/claude-sonnet-4.6', 'claude-sonnet-4-6'),
    ('openai/gpt-6.2-astra', 'gpt-6.2-astra'), ('openai/gpt-6.2-sol', 'gpt-6.2-sol'),
    ('openai/gpt-5.5', 'gpt-5.5'), ('openai/gpt-5.4-mini', 'gpt-5.4-mini'), ('openai/gpt-4o-mini', 'gpt-4o-mini'),
    ('google/gemini-3.1-pro-preview', 'gemini-3.1-pro-preview'), ('google/gemini-3.5-flash-lite', 'gemini-3.5-flash-lite'),
    ('deepseek/deepseek-v4.1-flash', 'deepseek-v4.1-flash'), ('deepseek/deepseek-v4-pro', 'deepseek-v4-pro'),
    ('x-ai/grok-4.7', 'grok-4.7'), ('moonshotai/kimi-k3', 'kimi-k3'), ('z-ai/glm-5.3', 'glm-5.3'),
    ('qwen/qwen3.8-flash', 'qwen3.8-flash'),
]

# 代码对照：⟦…⟧ 是要改的片段
CASES = [
    dict(id='openai-py',
         before='''import os
from openai import OpenAI

client = OpenAI(
    base_url="⟦https://openrouter.ai/api/v1⟧",
    api_key=os.environ["⟦OPENROUTER_API_KEY⟧"],
)
resp = client.chat.completions.create(
    model="⟦openai/gpt-5.5⟧",
    messages=[{"role": "user", "content": "@@HELLO@@"}],
)
print(resp.choices[0].message.content)''',
         after='''import os
from openai import OpenAI

client = OpenAI(
    base_url="⟦https://anyaigc.ai/v1⟧",
    api_key=os.environ["⟦ANYAIGC_API_KEY⟧"],
)
resp = client.chat.completions.create(
    model="⟦gpt-5.5⟧",
    messages=[{"role": "user", "content": "@@HELLO@@"}],
)
print(resp.choices[0].message.content)'''),
    dict(id='curl',
         before='''curl ⟦https://openrouter.ai/api/v1⟧/chat/completions \\
  -H "Authorization: Bearer $⟦OPENROUTER_API_KEY⟧" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "⟦deepseek/deepseek-v4-pro⟧",
    "messages": [{"role": "user", "content": "@@HELLO@@"}]
  }\'''',
         after='''curl ⟦https://anyaigc.ai/v1⟧/chat/completions \\
  -H "Authorization: Bearer $⟦ANYAIGC_API_KEY⟧" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "⟦deepseek-v4-pro⟧",
    "messages": [{"role": "user", "content": "@@HELLO@@"}]
  }\''''),
    dict(id='anthropic-py',
         before='''import os, anthropic

client = anthropic.Anthropic(
    base_url="⟦https://openrouter.ai/api⟧",
    api_key=os.environ["⟦OPENROUTER_API_KEY⟧"],
)
message = client.messages.create(
    model="⟦anthropic/claude-sonnet-5.5⟧",
    max_tokens=1024,
    messages=[{"role": "user", "content": "@@HELLO@@"}],
)
print(message.content[0].text)''',
         after='''import os, anthropic

client = anthropic.Anthropic(
    base_url="⟦https://anyaigc.ai⟧",
    api_key=os.environ["⟦ANYAIGC_API_KEY⟧"],
)
message = client.messages.create(
    model="⟦claude-sonnet-5-5⟧",
    max_tokens=1024,
    messages=[{"role": "user", "content": "@@HELLO@@"}],
)
print(message.content[0].text)'''),
    dict(id='claude-code',
         before='''{
  "env": {
    "ANTHROPIC_BASE_URL": "⟦https://openrouter.ai/api⟧",
    "ANTHROPIC_AUTH_TOKEN": "⟦@@CCKEY@@⟧",
    "ANTHROPIC_API_KEY": ""
  }
}''',
         after='''{
  "env": {
    "ANTHROPIC_BASE_URL": "⟦https://anyaigc.ai⟧",
    "ANTHROPIC_AUTH_TOKEN": "⟦sk-your-api-key⟧",
    "ANTHROPIC_MODEL": "claude-opus-5-5"
  }
}'''),
]


def model_link(lang, name):
    """有专题页就链到专题页，没有就只显示模型名（这几个型号在模型广场在售，但本站还没有专题页）。"""
    code = f'<code>{H(name)}</code>'
    if os.path.isfile(os.path.join(ROOT, lang, 'models', name + '.html')):
        return f'<a href="/{lang}/models/{name}">{code}</a>'
    return code


def check_content():
    """生成前的自检：对照表里的模型必须在价格快照里（模型广场在售）。快照缺失时只提示，不中断。"""
    snap = os.path.join(ROOT, 'drafts', 'pricing.json')
    if not os.path.isfile(snap):
        print('提示：没有 drafts/pricing.json，跳过对照表的在售核对')
        return
    models = json.load(io.open(snap, encoding='utf-8'))['models']
    gone = [n for _, n in MODEL_ROWS if n not in models]
    if gone:
        raise SystemExit(f'对照表里的型号不在价格快照里（可能已下线或改名）：{gone}')


def page_url(lang):
    return f'{SITE}/{lang}/switch/{SOURCE}'


def home(lang):
    return '/' if lang == 'zh' else f'/{lang}/'


def code_block(cid, caption, copy, done, text, before):
    cls = 'sw-code before' if before else 'sw-code'
    return (f'<figure class="{cls}"><figcaption><b>{H(caption)}</b>'
            f'<button class="sw-copy" type="button" aria-controls="{cid}" data-done="{H(done)}">{H(copy)}</button></figcaption>'
            f'<pre id="{cid}"><code>{hl(text)}</code></pre></figure>')


def menu(lang, kind):
    """语言下拉菜单（和模型页同一套 lang-menu 样式）。只有一种语言时不显示。"""
    others = [l for l in available() if l != lang]
    if not others:
        return ''
    items = ''.join(f'<li><a href="/{l}/switch/{SOURCE}" hreflang="{HL[l]}" lang="{HL[l]}">{NATIVE[l]}</a></li>' for l in others)
    label = NATIVE[lang] if kind == 'foot' else SHORT[lang]
    extra = ' lang-menu--foot' if kind == 'foot' else ''
    return (f'<details class="lang-menu{extra}"><summary aria-label="Language: {NATIVE[lang]}">{label}</summary>'
            f'<ul class="lang-menu-list">{items}</ul></details>')


def faq_items(c, lang):
    """[(问题, 答案 HTML)]：页面自己的问题 + 开票 / 支付方式 / 信任几条。
    中文：开票、对公转账、支付方式、信任三条取自 payments.py / trust.py；其他语言：5 条固定 FAQ 取自 std.json（和模型页一致）。"""
    own = [(q, a) for q, a in c['faq']]
    if lang == 'zh':
        own.append(('AnyAIGC 能开发票吗？支持增值税专票吗？',
                    '能。AnyAIGC 可以按实际充值金额开具增值税普通发票和增值税专用发票，开票信息提交给客服即可。'))
        own.append(('企业可以对公转账和签合同吗？',
                    '可以。支持企业对公转账充值，也可以签订服务合同，并提供专属客服和技术对接。企业采购请联系 AnyAIGC 客服。'))
        own.append((payments.Q['zh'], payments.A['zh']))
        own.extend(trust.FAQ['zh'])
    else:
        own.extend((q, H(a, quote=False)) for q, a in load_std(lang)['faq_std'])
    return own


def head(c, lang):
    me = page_url(lang)
    og = f'{SITE}/assets/og/switch-{SOURCE}-{lang}.png'
    crumbs = [(c['crumb_home'], f'{SITE}{home(lang)}'), (c['crumb_here'], me)]
    avail = available()
    alts = ''.join(f'<link rel="alternate" hreflang="{HL[l]}" href="{page_url(l)}">\n' for l in avail)
    alts += f'<link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}">\n'
    graph = [
        {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'AnyAIGC', 'url': f'{SITE}/', 'logo': f'{SITE}/assets/home/logo-512.png'},
        {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'AnyAIGC', 'publisher': {'@id': f'{SITE}/#org'}},
        {'@type': 'WebPage', '@id': me + '#webpage', 'url': me, 'name': c['title'].replace('&amp;', '&'), 'description': c['desc'],
         'inLanguage': c['html_lang'], 'isPartOf': {'@id': f'{SITE}/#website'}, 'breadcrumb': {'@id': me + '#breadcrumb'},
         'dateModified': DATE},
        {'@type': 'BreadcrumbList', '@id': me + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]},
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
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{H(c['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{H(c['title'])}">
<meta name="twitter:description" content="{H(c['desc'])}">
<meta name="twitter:image" content="{og}">
<link rel="stylesheet" href="/assets/models/scrollbar.css?v={SB_VER}">
<link rel="stylesheet" href="/assets/models/lang-menu.css?v={LM_CSS_VER}">
<link rel="stylesheet" href="/assets/models/switch.css?v={VER}">
<script type="application/ld+json">
{ld}
</script>
</head>
'''


def nav(c, lang):
    hide = lambda u: u in ('#code', '#models', DOCS)
    lis = ''.join(
        f'<li{" class=sw-hide-md" if hide(u) else ""}><a href="{u}"' + (' target="_blank" rel="noopener"' if u == DOCS else '') + f'>{H(n)}</a></li>'
        for n, u in c['nav'])
    m = menu(lang, 'nav')
    lm = f'\n      <li>{m}</li>' if m else ''
    return f'''<a class="sw-skip" href="#main">{H(c['skip'])}</a>
<header class="sw-nav">
  <div class="sw-wrap sw-nav-in">
    <a class="sw-brand" href="{home(lang)}" aria-label="{H(c['brand_aria'])}"><img src="/assets/home/logo.webp?v=20261123d" width="102" height="42" alt="AnyAIGC"></a>
    <nav aria-label="{H(c['nav_aria'])}"><ul class="sw-links">{lis}</ul></nav>
    <ul class="sw-right">{lm}
      <li><a class="sw-login" href="{CONSOLE}">{H(c['login'])}</a></li>
      <li><a class="sw-btn sw-btn-fill" href="{REG}">{H(c['get_key'])}</a></li>
    </ul>
  </div>
</header>
'''


def hero(c, lang):
    tags = ''.join(f'<li>{H(t)}</li>' for t in c['tags'])
    return f'''<main id="main">
<section class="sw-hero" aria-labelledby="h1">
  <div class="sw-wrap">
    <ol class="sw-crumb"><li><a href="{home(lang)}">{H(c['crumb_home'])}</a></li><li aria-current="page">{H(c['crumb_here'])}</li></ol>
    <ul class="sw-tags">{tags}</ul>
    <h1 id="h1">{H(c['h1'])}</h1>
    <p class="sw-lead">{c['lead']}</p>
    <div class="sw-cta"><a class="sw-btn sw-btn-fill" href="{REG}">{H(c['cta1'])}</a><a class="sw-btn sw-btn-line" href="{PRICING}">{H(c['cta2'])}</a></div>
    <p class="sw-note">{c['hero_note']}</p>
  </div>
</section>
'''


def steps(c):
    cards = ''.join(f'<li class="sw-card"><span class="no">{n}</span><h3>{H(t)}</h3><p>{d}</p></li>' for n, t, d in c['steps'])
    comp = ''.join(f'<li>{x}</li>' for x in c['compat'])
    rows = ''.join(f'<tr><td>{H(a)}</td><td>{H(b)}</td><td class="old"><code>{H(o)}</code></td><td class="new"><code>{H(n)}</code></td></tr>'
                   for a, b, o, n in c['url_rows'])
    th = ''.join(f'<th scope="col">{H(x)}</th>' for x in c['url_head'])
    return f'''<section class="sw-sec" id="steps" aria-labelledby="steps-title">
  <div class="sw-wrap">
    <h2 id="steps-title">{H(c['steps_h2'])}</h2>
    <p class="sw-sub">{c['steps_sub']}</p>
    <ol class="sw-cards" style="list-style:none;padding:0;margin:0">{cards}</ol>
  </div>
</section>
<section class="sw-sec alt" id="base-url" aria-labelledby="url-title">
  <div class="sw-wrap">
    <h2 id="url-title">{H(c['url_h2'])}</h2>
    <p class="sw-sub">{c['url_sub']}</p>
    <div class="sw-table"><table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>
    <ul class="sw-tip" style="padding-left:20px;margin-top:18px">{comp}</ul>
  </div>
</section>
'''


def code_section(c):
    titles = {x['id']: x for x in c['cases']}
    parts = []
    for cs in CASES:
        meta = titles[cs['id']]
        tip = f'<p class="sw-tip">{meta["tip"]}</p>' if meta.get('tip') else ''
        sub = lambda t: t.replace('@@HELLO@@', c['hello']).replace('@@CCKEY@@', c['cc_key'])
        parts.append(f'''    <div class="sw-case">
      <h3>{H(meta['title'])}</h3>
      <div class="sw-diff">
        {code_block('code-' + cs['id'] + '-before', c['before'], c['copy'], c['copied'], sub(cs['before']), True)}
        {code_block('code-' + cs['id'] + '-after', c['after'], c['copy'], c['copied'], sub(cs['after']), False)}
      </div>
      {tip}
    </div>''')
    return f'''<section class="sw-sec" id="code" aria-labelledby="code-title">
  <div class="sw-wrap">
    <h2 id="code-title">{H(c['code_h2'])}</h2>
    <p class="sw-sub">{c['code_sub']}</p>
{chr(10).join(parts)}
  </div>
</section>
'''


def models_section(c, lang):
    rows = ''.join(f'<tr><td class="old"><code>{H(o)}</code></td><td class="new">{model_link(lang, n)}</td></tr>'
                   for o, n in MODEL_ROWS)
    th = ''.join(f'<th scope="col">{H(x)}</th>' for x in c['models_head'])
    return f'''<section class="sw-sec alt" id="models" aria-labelledby="models-title">
  <div class="sw-wrap">
    <h2 id="models-title">{H(c['models_h2'])}</h2>
    <p class="sw-sub">{c['models_sub']}</p>
    <div class="sw-table"><table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="sw-tip"><a href="{PRICING}">{H(c['models_more'])} →</a></p>
  </div>
</section>
'''


def carry_section(c):
    cards = ''.join(f'<li class="sw-card"><strong>{H(a)}</strong><h3>{H(b)}</h3><p>{d}</p></li>' for a, b, d in c['carry'])
    return f'''<section class="sw-sec" id="features" aria-labelledby="carry-title">
  <div class="sw-wrap">
    <h2 id="carry-title">{H(c['carry_h2'])}</h2>
    <p class="sw-sub">{c['carry_sub']}</p>
    <ul class="sw-cards">{cards}</ul>
  </div>
</section>
'''


def pay_row(lang):
    if lang == 'zh':
        return payments.pay_row('zh', 'sw').rstrip()
    s = load_std(lang)
    items = ''.join(f'<li>{H(m)}</li>' for m in s['pay_methods'])
    return (f'      <div class="pay-row sw-reveal" role="group" aria-label="{H(s["pay_label"])}">'
            f'<span class="pay-label">{H(s["pay_label"])}</span><ul class="pay-list">{items}</ul></div>')


def enterprise(c, lang):
    if lang == 'zh':
        h2, sub, cards_in, b1, b2, grid = c['ent_h2'], c['ent_sub'], c['ent_cards'], c['ent_btn1'], c['ent_btn2'], 'four'
    else:   # 海外口径：只有「自助开票」和「专属对接」两张卡片，没有对公转账和合同
        s = load_std(lang)
        h2, sub, cards_in, (b1, b2), grid = s['ent_h2'], s['ent_sub'], s['ent_cards'], s['ent_btns'], 'two'
    cards = ''.join(f'<li class="sw-card"><strong>{H(a)}</strong><h3>{H(b)}</h3><p>{H(d)}</p></li>' for a, b, d in cards_in)
    return f'''<section class="sw-sec alt" id="enterprise" aria-labelledby="ent-title">
  <div class="sw-wrap">
    <h2 id="ent-title">{H(h2)}</h2>
    <p class="sw-sub">{H(sub)}</p>
    <ul class="sw-cards {grid}">{cards}</ul>
{pay_row(lang)}
    <div class="sw-ent-cta"><a class="sw-btn sw-btn-fill" href="{SUPPORT}">{H(b1)}</a><a class="sw-btn sw-btn-line" href="{REG}">{H(b2)}</a></div>
  </div>
</section>
'''


def trust_section(c, lang):
    if lang == 'zh':
        h, lead = trust.HEAD['zh']
        items = trust.ITEMS['zh']
        cta = '先注册领取 500 万 Token'
        lis = ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in items)
    else:
        s = load_std(lang)
        h, lead, cta = s['trust_h2'], s['trust_lead'], s['trust_cta']
        lis = ''.join(f'<li><h3>{H(t)}</h3><p>{d}</p></li>' for t, d in s['trust_items'])
    return f'''<section class="sw-sec" id="trust" aria-labelledby="trust-title">
  <div class="sw-wrap">
    <h2 id="trust-title">{h}</h2>
    <p class="sw-sub">{lead}</p>
    <ul class="trust-list">{lis}</ul>
    <div class="sw-ent-cta"><a class="sw-btn sw-btn-fill" href="{REG}">{H(cta)}</a></div>
  </div>
</section>
'''


def faq_section(c, lang):
    items = ''.join(f'<details><summary><h3>{H(q)}</h3></summary><div class="sw-ans"><p>{a}</p></div></details>\n' for q, a in faq_items(c, lang))
    return f'''<section class="sw-sec alt sw-faq" id="faq" aria-labelledby="faq-title">
  <div class="sw-wrap">
    <h2 id="faq-title">{H(c['faq_h2'])}</h2>
{items}  </div>
</section>
'''


def final(c):
    rel = ''.join(f'<li><a class="sw-btn sw-btn-line" href="{u}"' + (' target="_blank" rel="noopener"' if u == DOCS else '') + f'>{H(n)}</a></li>' for n, u in c['related'])
    return f'''<section class="sw-final" aria-labelledby="final-title">
  <div class="sw-wrap">
    <h2 id="final-title">{H(c['final_h2'])}</h2>
    <p class="sw-sub" style="margin-left:auto;margin-right:auto">{H(c['final_p'])}</p>
    <div class="sw-cta"><a class="sw-btn sw-btn-fill" href="{REG}">{H(c['cta1'])}</a><a class="sw-btn sw-btn-line" href="{PRICING}">{H(c['cta2'])}</a></div>
    <ul class="sw-cta" style="list-style:none;padding:0;margin-top:26px">{rel}</ul>
  </div>
</section>
</main>
'''


def footer(c, lang):
    lis = ''.join(f'<li><a href="{u}"' + (' target="_blank" rel="noopener"' if u == DOCS else '') + f'>{H(n)}</a></li>' for n, u in c['foot_links'])
    m = menu(lang, 'foot')
    lm = f'\n    <div class="sw-foot-lang">{m}</div>' if m else ''
    return f'''<footer class="sw-foot">
  <div class="sw-wrap">
    <ul>{lis}</ul>{lm}
    <p>{H(c['disclaimer'])}</p>
  </div>
</footer>
<script defer src="/assets/models/lang-menu.js?v={LM_JS_VER}"></script>
<script src="/assets/models/switch.js?v={VER}"></script>
</body>
</html>
'''


def build(lang):
    c = load_copy(lang)
    parts = [head(c, lang), '<body>\n', nav(c, lang), hero(c, lang), steps(c), code_section(c), models_section(c, lang), carry_section(c),
             enterprise(c, lang), trust_section(c, lang), faq_section(c, lang), final(c), footer(c, lang)]
    out = ''.join(parts)
    dest = os.path.join(ROOT, lang, 'switch', SOURCE + '.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    io.open(dest, 'w', encoding='utf-8', newline='\n').write(out)
    print('written', os.path.relpath(dest, ROOT), len(out), 'chars')


def sitemap_block(avail):
    alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{HL[x]}" href="{page_url(x)}"/>\n' for x in avail)
    alts += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url("en" if "en" in avail else "zh")}"/>\n'
    return ''.join(f'  <url>\n    <loc>{page_url(l)}</loc>\n    <lastmod>{DATE}</lastmod>\n{alts}  </url>\n' for l in avail)


def update_sitemap():
    """把这个页面的所有语言条目换成一组（每条带全部语言的 alternate）。没有条目就加在 </urlset> 之前。"""
    p = os.path.join(ROOT, 'sitemap.xml')
    s = io.open(p, encoding='utf-8').read()
    avail = available()
    pat = re.compile(r'[ \t]*<url>\s*<loc>' + re.escape(f'{SITE}/') + r'(?:' + '|'.join(LANGS) + r')/switch/' + re.escape(SOURCE) + r'</loc>.*?</url>\n?', re.S)
    m = pat.search(s)
    pos = m.start() if m else s.rindex('</urlset>')
    s = pat.sub('', s)
    s = s[:pos] + sitemap_block(avail) + s[pos:]
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('sitemap.xml 已更新：', ', '.join(avail))


if __name__ == '__main__':
    check_content()
    for lang in available():
        build(lang)
    update_sitemap()
