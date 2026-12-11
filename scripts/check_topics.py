# 专题页自检：python scripts/check_topics.py
# 检查每个 zh/models 与 en/models 页面的 SEO 必备项、站内链接、中英对应和注册情况（专题首页、sitemap）。
import io
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.anyaigc.ai'
LANGS = {'zh': 'zh-CN', 'en': 'en', 'ja': 'ja', 'ko': 'ko', 'es': 'es', 'de': 'de'}
CORE = ('zh', 'en')                 # 每个专题都必须有的语言
# 中文页待审的专题（用户先审中文，通过后再做英文和 ja/ko/es/de，不是只做中文）。不算「中英不对称」错误，但每次运行都会警告提醒；
# 这些页面的 hreflang 只声明 zh-CN，x-default 指向自己。做完英文页后必须从这里删掉（同时从 scripts/nano_banana_data.py 的 ZH_ONLY 去掉）。
# 现在是空集（Nano Banana 3 的英文页 2026-12-11 做完）；下次有新型号先做中文页待审时再往里加。
ZH_ONLY_PENDING = set()
NEW_LANGS = ('ja', 'ko', 'es', 'de')  # 按系列分批新增：页面存在才检查，存在就必须被 zh/en 页声明为 hreflang
# 标题显示宽度上限、description 范围：日韩按显示宽度（全角计 2），西德按字符数
TITLE_MAX = {'zh': 64, 'en': 65, 'ja': 64, 'ko': 64, 'es': 65, 'de': 65}
DESC_RANGE = {'zh': (60, 120), 'en': (120, 160), 'ja': (60, 240), 'ko': (60, 240), 'es': (120, 160), 'de': (120, 160)}
# 新语言页里必须出现的词（发票、支付方式、试用额度、退款）：用来确认企业/支付/信任版块和 FAQ 没有被漏掉
LOCAL_KEYS = {
    'ja': dict(invoice=('請求書', 'インボイス', '領収書'), pay=('支払い方法', '決済方法', '支払方法'),
               trial=('無料', '試用', 'トライアル'), refund=('返金',)),
    'ko': dict(invoice=('인보이스', '청구서', '영수증', '세금계산서'), pay=('결제 수단', '결제 방법', '결제수단'),
               trial=('무료', '체험', '트라이얼'), refund=('환불',)),
    'es': dict(invoice=('factura',), pay=('métodos de pago', 'formas de pago'),
               trial=('gratis', 'prueba', 'gratuito'), refund=('reembolso', 'devol')),
    'de': dict(invoice=('rechnung',), pay=('zahlungsmethoden', 'zahlungsarten'),
               trial=('kostenlos', 'testguthaben', 'testen'), refund=('erstatt', 'rückerstattung')),
}
REGISTER = 'https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9'
errors, warns = [], []


class SectionParser(HTMLParser):
    """Parse section tags so damaged opening tags cannot pass a text search."""

    def __init__(self):
        super().__init__()
        self.depth = 0
        self.unmatched_closing = []

    def handle_starttag(self, tag, attrs):
        if tag == 'section':
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == 'section':
            if self.depth:
                self.depth -= 1
            else:
                self.unmatched_closing.append(self.getpos()[0])


def check_sections(tag, source):
    parser = SectionParser()
    parser.feed(source)
    for line in parser.unmatched_closing:
        errors.append(f'{tag} 第 {line} 行 </section> 缺少对应的开始标签')
    if parser.depth:
        errors.append(f'{tag} 有 {parser.depth} 个 <section> 未闭合')


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def width(text):
    # 搜索结果按像素截断：汉字/全角约等于两个英文字符宽
    return sum(2 if ord(c) > 0x2e7f else 1 for c in text)


def faq_questions(html):
    # 从 JSON-LD 里取出所有 FAQ 问题（兼容单行和缩进两种 JSON 写法）
    out = []
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            data = json.loads(m)
        except ValueError:
            continue
        for g in data.get('@graph', [data]):
            if g.get('@type') == 'FAQPage':
                out += [q for q in g.get('mainEntity', []) if q.get('@type') == 'Question']
    return out


def local_exists(url):
    u = url.split('#')[0].split('?')[0]
    if u in ('', '/'):
        return True
    p = os.path.join(ROOT, u.lstrip('/').replace('/', os.sep))
    return os.path.isfile(p) or os.path.isfile(p + '.html') or os.path.isfile(os.path.join(p, 'index.html'))


SB_VARS = ('--sb-track', '--sb-thumb', '--sb-thumb-bg', '--sb-thumb-hover')


def check_scrollbar(tag, html):
    # 专题页必须在自己的 CSS 里把滚动条换成该模型的品牌色
    links = re.findall(r'<link rel="stylesheet" href="(/assets/models/[^"?]+\.css)(?:\?[^"]*)?"', html)
    own = [l for l in links if not l.endswith(('/scrollbar.css', '/hub.css'))]
    if not own:
        errors.append(f'{tag} 没有引入专题自己的 CSS（/assets/models/<slug>.css）')
        return
    css = ''.join(read(l.lstrip('/')) for l in own if local_exists(l))
    css += ''.join(re.findall(r'<style[^>]*>(.*?)</style>', html, re.S))
    dark = 'data-scrollbar="dark"' in html.split('>', 2)[1] if '<html' in html else False
    sel = r':root\[data-scrollbar="dark"\]' if dark else r':root'
    blocks = ''.join(re.findall(sel + r'\s*\{([^}]*)\}', css))
    missing = [v for v in SB_VARS if re.search(re.escape(v) + r'\s*:', blocks) is None]
    if missing:
        where = ':root[data-scrollbar="dark"]' if dark else ':root'
        errors.append(f'{tag} 专题 CSS 的 {where} 里未设置滚动条品牌色：{", ".join(missing)}')
    if re.search(r'scrollbar-color\s*:', css):
        errors.append(f'{tag} 专题 CSS 里不要设置 scrollbar-color（Chrome 121+ 会忽略自定义滚动条）')


ENT = {
    'zh': ('增值税', '专票', '对公转账', '合同', '专属'),
    # 非中文页面（2026-11-17 起）：发票在控制台自助开具，不写增值税/对公转账/合同
    'en': ('invoice', 'dedicated'),
}
# 非中文页面不应再出现的中国开票/对公转账说法
NON_ZH_FORBIDDEN = re.compile(r'\bVAT\b|bank transfer|wire transfer|corporate (?:bank|account)|special invoice|service agreement|sign a contract', re.I)


def check_enterprise(tag, lang, html):
    # 每个专题页都必须有企业接入版块，并在 description 和 FAQ 里写明开票/对公转账
    if 'id="enterprise"' not in html:
        errors.append(f'{tag} 缺少企业接入版块（section id="enterprise"）')
    if 'href="#enterprise"' not in html:
        errors.append(f'{tag} 导航缺少指向 #enterprise 的入口')
    m = re.search(r'id="enterprise".*?</section>', html, re.S)
    body = m.group(0) if m else ''
    low = body.lower()
    miss = [k for k in ENT.get(lang, ()) if k.lower() not in low]
    if m and miss:
        errors.append(f'{tag} 企业接入版块缺少要点：{", ".join(miss)}')
    if m and 'https://anyaigc.ai/customersupport' not in body:
        errors.append(f'{tag} 企业接入版块缺少联系客服按钮')
    d = re.search(r'<meta name="description" content="(.*?)"', html)
    questions = ' | '.join(q['name'] for q in faq_questions(html))
    if lang in LOCAL_KEYS:
        # 新语言页：按本地关键词检查发票、支付方式、试用额度、退款这四条 FAQ
        lk = LOCAL_KEYS[lang]
        low_q = questions.lower()
        for name, words in lk.items():
            if not any(w.lower() in low_q for w in words):
                errors.append(f'{tag} FAQ 缺少关于「{name}」的问题（应含：{" / ".join(words)}）')
        if d and not any(w.lower() in d.group(1).lower() for w in lk['invoice']):
            warns.append(f'{tag} meta description 未提及发票')
        if 'class="pay-row' not in body:
            errors.append(f'{tag} 企业接入版块缺少支付方式行（scripts/payments.py）')
        if 'id="trust"' not in html or 'class="trust-list"' not in html:
            errors.append(f'{tag} 缺少「信任与保障」版块（scripts/trust.py）')
        check_forbidden(tag, lang, html)
        return
    key = ('对公', '专票', '发票') if lang == 'zh' else ('invoic', 'bank transfer', 'contract')  # 未转换的 en 页沿用旧写法
    if d and not any(k in d.group(1).lower() for k in key):
        errors.append(f'{tag} meta description 未提及企业开票/对公转账')
    faq_key = ('专票', '对公转账') if lang == 'zh' else ('invoice',)
    for k in faq_key:
        if k.lower() not in questions.lower():
            errors.append(f'{tag} FAQ 缺少关于「{k}」的问题')
    if not any(k in questions for k in ('支付方式', 'payment methods', 'Payment methods')):
        errors.append(f'{tag} FAQ 缺少「支持哪些支付方式」的问题')
    if 'class="pay-row' not in body:
        errors.append(f'{tag} 企业接入版块缺少支付方式行（scripts/payments.py）')
    if 'id="trust"' not in html or 'class="trust-list"' not in html:
        errors.append(f'{tag} 缺少「信任与保障」版块（scripts/trust.py）')
    for k in (('试用额度', '退款') if lang == 'zh' else ('trial credit', 'refund')):
        if k.lower() not in questions.lower():
            errors.append(f'{tag} FAQ 缺少关于「{k}」的问题（scripts/trust.py）')
    check_forbidden(tag, lang, html)
    if re.search(r'联系客服确认发票方案|contact support about invoicing', html, re.I):
        errors.append(f'{tag} 仍有含糊的开票说法，应改为明确支持对公转账和增值税发票')


def check_forbidden(tag, lang, html):
    # 只拦截 SLA / 可用率承诺本身；基准成绩里的 99.9% 之类不算
    if re.search(r'\bSLA\b|可用率|可用性\s*\d|uptime|99\.9+\s*%\s*(?:可用|在线|uptime|availability)', re.sub(r'<script\b.*?</script>', '', html, flags=re.S), re.I):
        errors.append(f'{tag} 不能写 SLA / 可用率承诺')
    # 非中文页面不写中国开票/对公转账说法。en 页面按系列分批转换：只检查 overseas_done.json 里登记过的前缀；新语言页一律检查
    slug_m = re.search(r'/models/([^\]]+)\.html', tag)
    slug = slug_m.group(1) if slug_m else ''
    # 2026-11-24 起全部英文页都已转成海外口径，不再按系列前缀分批，所有非中文页一律检查
    strict = lang != 'zh'
    if strict:
        vis = re.sub(r'<style\b.*?</style>', ' ', html, flags=re.S)
        vis = re.sub(r'<(?!script)[^>]+>', ' ', vis)
        m2 = NON_ZH_FORBIDDEN.search(vis)
        if m2:
            errors.append(f'{tag} 非中文页面不应出现中国开票/对公转账说法：{m2.group(0)}')


def page_url(lang, slug):
    return f'{SITE}/{lang}/models/' + ('' if slug == 'index' else slug)


def check_aff(tag, html):
    # 指向平台主站 https://anyaigc.ai 的 <a href> 链接必须带推广参数（<pre>/<code>/<script>/<style> 里的接口地址和 JSON-LD 不算）
    # 漏了就运行 python scripts/aff_links.py；生成器里的链接常量已经带参数，新写的链接也要带
    body = re.sub(r'<(pre|code|script|style)\b[^>]*>.*?</\1>', ' ', html, flags=re.S | re.I)
    for h in sorted(set(re.findall(r'<a\b[^>]*?\shref="(https://anyaigc\.ai(?![\w.-])[^"]*)"', body))):
        u = h.replace('&amp;', '&')
        if 'aff=oOK7' not in u or 'channel=c_wpduopc9' not in u:
            errors.append(f'{tag} 平台链接缺少推广参数 aff/channel（python scripts/aff_links.py）：{h}')


def check_aggregate_offers(tag, data):
    """Catch omitted price bounds, including nested JSON-LD offers."""
    if isinstance(data, list):
        for node in data:
            check_aggregate_offers(tag, node)
        return
    if not isinstance(data, dict):
        return
    node_types = data.get('@type', [])
    if isinstance(node_types, str):
        node_types = [node_types]
    if 'AggregateOffer' in node_types:
        bounds = {}
        for field in ('lowPrice', 'highPrice'):
            value = data.get(field)
            if value is None or value == '':
                errors.append(f'{tag} AggregateOffer 缺少 {field}（offers 中）')
                continue
            try:
                amount = Decimal(str(value))
            except InvalidOperation:
                errors.append(f'{tag} AggregateOffer.{field} 不是有效价格：{value!r}')
                continue
            if not amount.is_finite() or amount < 0:
                errors.append(f'{tag} AggregateOffer.{field} 必须是非负有限数字')
                continue
            bounds[field] = amount
        if len(bounds) == 2 and bounds['highPrice'] < bounds['lowPrice']:
            errors.append(f'{tag} AggregateOffer.highPrice 不能小于 lowPrice')
    for value in data.values():
        check_aggregate_offers(tag, value)


def check(lang, slug):
    rel = f'{lang}/models/{slug}.html'
    s = read(rel)
    tag = f'[{rel}]'
    me = page_url(lang, slug)
    check_sections(tag, s)

    if not re.search(rf'<html lang="{LANGS[lang]}"', s):
        errors.append(f'{tag} <html lang> 应为 {LANGS[lang]}')
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', s)
    if not t:
        errors.append(f'{tag} 缺少 <title>')
    else:
        w = width(t.group(1)) if lang in ('zh', 'ja', 'ko') else len(t.group(1))
        if w > TITLE_MAX[lang]:
            warns.append(f'{tag} title 宽度 {w}，建议 ≤ {TITLE_MAX[lang]}')
    if not d:
        errors.append(f'{tag} 缺少 meta description')
    else:
        lo, hi = DESC_RANGE[lang]
        w = width(d.group(1)) if lang in ('ja', 'ko') else len(d.group(1))
        if not lo <= w <= hi:
            warns.append(f'{tag} description 宽度 {w}，建议 {lo}–{hi}')

    if len(re.findall(r'<h1[\s>]', s)) != 1:
        errors.append(f'{tag} 必须且只能有一个 <h1>')
    canon = re.findall(r'rel="canonical" href="([^"]+)"', s)
    if canon != [me]:
        errors.append(f'{tag} canonical 应为 {me}，实际 {canon}')
    hl = dict(re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', s))
    present = [l for l in LANGS if os.path.isfile(os.path.join(ROOT, l, 'models', slug + '.html'))]
    want = {LANGS[l]: page_url(l, slug) for l in present}
    want['x-default'] = page_url('en', slug)
    if slug in ZH_ONLY_PENDING and present == ['zh']:
        want['x-default'] = page_url('zh', slug)
    if lang in NEW_LANGS:
        want = {LANGS[l]: page_url(l, slug) for l in LANGS}      # 新语言页：六种语言全部声明
        want['x-default'] = page_url('en', slug)
    if hl != want:
        miss = sorted(set(want) - set(hl))
        extra = sorted(set(hl) - set(want))
        errors.append(f'{tag} hreflang 不对：缺 {miss}，多 {extra}' if (miss or extra) else f'{tag} hreflang 地址不对：{hl}')
    for prop in ('og:title', 'og:description', 'og:image', 'og:url'):
        if f'property="{prop}"' not in s:
            errors.append(f'{tag} 缺少 {prop}')
    og = re.search(r'property="og:image" content="([^"]+)"', s)
    if og and og.group(1).startswith(SITE) and not local_exists(og.group(1)[len(SITE):]):
        errors.append(f'{tag} og:image 文件不存在：{og.group(1)}')
    if 'name="twitter:card"' not in s:
        errors.append(f'{tag} 缺少 twitter:card')
    if '/assets/models/scrollbar.css' not in s:
        errors.append(f'{tag} 未引入 /assets/models/scrollbar.css')
    if slug != 'index':
        check_scrollbar(tag, s)
        check_enterprise(tag, lang, s)

    types = []
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            data = json.loads(m)
        except ValueError as e:
            errors.append(f'{tag} JSON-LD 解析失败：{e}')
            continue
        check_aggregate_offers(tag, data)
        for g in data.get('@graph', [data]):
            types.append(g.get('@type'))
    need = ['BreadcrumbList'] + (['ItemList'] if slug == 'index' else ['Product', 'FAQPage'])
    for n in need:
        if n not in types:
            errors.append(f'{tag} JSON-LD 缺少 {n}')

    if slug != 'index':
        faq_visible = len(re.findall(r'<details(?![^>]*lang-menu)', s))
        faq_ld = len(faq_questions(s))
        if faq_visible != faq_ld:
            errors.append(f'{tag} 可见 FAQ {faq_visible} 条，JSON-LD FAQ {faq_ld} 条，必须一致')

    for h in sorted(set(re.findall(r'(?:href|src)="(/[^"]*)"', s))):
        if not local_exists(h):
            errors.append(f'{tag} 站内链接失效：{h}')
    for h in re.findall(r'href="(/[^"]*\.html)"', s):
        warns.append(f'{tag} 站内链接带 .html（Cloudflare 会 308 跳转）：{h}')
    if re.search(r'(?:href|src)="(?!/|https?:|#|mailto:|data:)[^"]+"', s):
        errors.append(f'{tag} 存在相对路径资源/链接，专题页必须用以 / 开头的绝对路径')
    for ol in LANGS:
        if ol != lang and os.path.isfile(os.path.join(ROOT, ol, 'models', slug + '.html'))                 and not re.search(rf'href="/{ol}/models/{"" if slug == "index" else slug}"', s):
            errors.append(f'{tag} 缺少切换到 {ol} 版本的链接')
    for r in re.findall(r'https://anyaigc\.ai/register[^"\s<]*', s):
        if r.replace('&amp;', '&') != REGISTER:
            errors.append(f'{tag} 注册链接应为 {REGISTER}，实际 {r}')
    check_aff(tag, s)
    # 只看可见文字和 JSON-LD 文本，忽略标签属性（如 class="s-group"、scope="rowgroup"）
    body = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', s, flags=re.S)
    visible = re.sub(r'<[^>]+>', ' ', body) + ' '.join(q['name'] + ' ' + q['acceptedAnswer']['text'] for q in faq_questions(s))
    if re.search(r'分组|\bgroups?\b', visible, re.I):
        errors.append(f'{tag} 页面不能出现令牌分组信息（分组/group）')
    if '500+' in s:
        errors.append(f'{tag} 平台模型数应写 300+，发现 500+')


def main():
    slugs = {}
    for lang in LANGS:
        d = os.path.join(ROOT, lang, 'models')
        slugs[lang] = sorted(f[:-5] for f in os.listdir(d) if f.endswith('.html')) if os.path.isdir(d) else []
    for s in set(slugs['zh']) ^ set(slugs['en']):
        if s in ZH_ONLY_PENDING and s in slugs['zh'] and s not in slugs['en']:
            warns.append(f'[zh/models/{s}.html] 中文页待用户审查，英文版和 ja/ko/es/de 审完后再做（做完从 ZH_ONLY_PENDING 删掉）')
            continue
        errors.append(f'中英文不对称：{s}.html 只存在于一种语言')
    for lang in NEW_LANGS:
        for s in set(slugs[lang]) - set(slugs['en']):
            errors.append(f'{lang}/models/{s}.html 没有对应的英文页（新语言以英文页为源）')
    # 新增型号后很容易漏掉日韩西德版本：不是错误（可以按系列分批做），但要明确提醒，不能静默通过
    for lang in NEW_LANGS:
        missing = sorted(set(slugs['en']) - set(slugs[lang]) - {'index'})
        if missing:
            warns.append(f'[{lang}/models/] 缺少 {len(missing)} 个专题页的{lang}版本：{", ".join(missing[:6])}{" …" if len(missing) > 6 else ""}'
                         f'（流程见 AGENTS.md「新语言（ja/ko/es/de）」）')
    sitemap = read('sitemap.xml')
    for lang in LANGS:
        if not slugs[lang]:
            continue
        hub_path = os.path.join(ROOT, lang, 'models', 'index.html')
        hub = read(f'{lang}/models/index.html') if os.path.isfile(hub_path) else None
        if hub is None:
            warns.append(f'[{lang}/models/] 还没有专题首页（新语言按系列分批上线，最后统一补）')
        for slug in slugs[lang]:
            check(lang, slug)
            if slug == 'index':
                continue
            if hub is not None:
                if f'href="/{lang}/models/{slug}"' not in hub:
                    errors.append(f'[{lang}/models/index.html] 专题首页未加入 {slug} 的卡片')
                if f'"{page_url(lang, slug)}"' not in hub:
                    errors.append(f'[{lang}/models/index.html] JSON-LD ItemList 未加入 {slug}')
            if f'<loc>{page_url(lang, slug)}</loc>' not in sitemap:
                errors.append(f'[sitemap.xml] 未加入 {page_url(lang, slug)}')
        if hub is None:
            continue
        # 卡片 + 分类标题里链接的系列总览页（如 Claude 系列标题链接到 /models/claude）
        cards = len(re.findall(r'<li class="af-model[ "]', hub)) + len(re.findall(r'<h3 class="af-section-head"[^>]*><a [^>]*href="/' + lang + r'/models/', hub))
        m = re.search(r'"numberOfItems": (\d+)', hub)
        if m and int(m.group(1)) != len(slugs[lang]) - 1:
            errors.append(f'[{lang}/models/index.html] numberOfItems={m.group(1)}，实际专题数 {len(slugs[lang]) - 1}')
        if cards != len(slugs[lang]) - 1:
            warns.append(f'[{lang}/models/index.html] 卡片 {cards} 张，专题页 {len(slugs[lang]) - 1} 个')

    for w in warns:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    print(f'\n检查完成：{len(errors)} 个错误，{len(warns)} 个警告')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
