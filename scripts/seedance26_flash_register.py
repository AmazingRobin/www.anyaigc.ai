# 把 Seedance 2.6 flash 注册到各语言专题首页（卡片 + JSON-LD ItemList）和 sitemap.xml。
# 只处理这一个条目，重复运行结果不变。不要用 seedance_register.py：它会把 ItemList 整个重编号并把 lastmod 倒退。
#
# 用法：
#   python scripts/seedance26_flash_register.py                          # zh en：加 flash 卡片、ItemList 条目、sitemap
#   python scripts/seedance26_flash_register.py --langs=ja,ko,es,de      # 译文填好并复核后：加 flash 卡片和 ItemList 条目
#   python scripts/seedance26_flash_register.py --check [--langs=...]    # 只校验，不写文件
#
# 卡片复制该语言页面里已有的 Seedance 2.6 卡片（logo、类名、「最低/From」「查看专题」等单位文字原样沿用，
# 并发标签随 2.6 卡片一起写），只换链接、名称、模型 ID、说明、标签、价格，插在 2.6 卡片之后。
# 说明和标签读 scripts/seedance_26_flash_hub_cards.json，值为 null（还没翻译）的语言跳过并提示。
# 并发 2026-12-26 已确认不限，标签和 2.6 卡片一样。
# ja/ko/es/de 的 flash 页面 html 不存在时也不加卡片和 ItemList 条目（链接会 404）。
# sitemap：只给 zh、en 新增条目（3 条 xhtml:link），ja/ko/es/de 由 scripts/i18n/register.py 补成 6 语言。
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'doubao-seedance-2-6-flash'
PREV_SLUG = 'doubao-seedance-2-6'      # flash 卡片插在它后面
PREV_ID = 'doubao-seedance-2-6-261215'
NEW_ID = 'doubao-seedance-2-6-flash-261215'
PREV_PRICE = '3.808'
NEW_PRICE = '2.975'    # flash 起步价（seedance_data.MODELS[SLUG]['min']）
TODAY = '2026-12-26'
ALL_LANGS = ('zh', 'en', 'ja', 'ko', 'es', 'de')
CARDS_JSON = os.path.join(ROOT, 'scripts', 'seedance_26_flash_hub_cards.json')
PRICE_RE = re.compile(r'<strong>\$[\d.]+</strong>')


def read(p):
    with io.open(os.path.join(ROOT, p), encoding='utf-8', newline='') as f:
        return f.read()


def write(p, s):
    with io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def seedance_block(s):
    return s.index('<!-- Seedance -->'), s.index('<!-- /Seedance -->')


def card_span(s, slug, lang, lo, hi):
    """slug 卡片在 s 里的 (起, 止)：起在 <li class="af-model"> 处，止在 </li> 之后。"""
    k = s.find(f'href="/{lang}/models/{slug}"', lo, hi)
    if k < 0:
        return None
    a = s.rfind('<li class="af-model">', lo, k)
    foot = s.index('<div class="af-model-foot">', k)
    b = s.index('</li>', s.index('</div>', foot)) + 5
    return a, b


def build_card(card_prev, lang, c):
    new = card_prev
    assert new.count(f'/{lang}/models/{PREV_SLUG}"') == 1
    new = new.replace(f'/{lang}/models/{PREV_SLUG}"', f'/{lang}/models/{SLUG}"')
    assert new.count(PREV_ID) == 1
    new = new.replace(PREV_ID, NEW_ID)
    new, n = re.subn(r'(<h3><a [^>]*>)([^<]*)(</a></h3>)',
                     lambda m: m.group(1) + m.group(2).replace('Seedance 2.6', 'Seedance 2.6 flash') + m.group(3), new, count=1)
    assert n == 1 and 'Seedance 2.6 flash' in new
    new, n = re.subn(r'(<p>)[^<]*(</p>)', lambda m: m.group(1) + html.escape(c['desc'], quote=False) + m.group(2), new, count=1)
    assert n == 1
    old_tags = re.search(r'<ul class="af-tags">(.*?)</ul>', new, re.S).group(1)
    tags = ''.join(f'<li>{html.escape(t, quote=False)}</li>' for t in c['tags'])
    new = new.replace(old_tags, tags, 1)
    new, n = re.subn(PRICE_RE, f'<strong>${NEW_PRICE}</strong>', new, count=1)
    assert n == 1
    assert new.count('af-model-foot') == 1 and 'seedance-2-5' not in new
    return new


def itemlist_span(s):
    k = s.index('"@type": "ItemList"')
    a = s.index('"itemListElement": [', k) + len('"itemListElement": [')
    b = re.compile(r'\n      \]').search(s, a).start()
    return a, b


def update_itemlist(s, lang):
    """已有 flash 条目则不重复加；全部 position 重编号为 1..N，更新 numberOfItems。返回 (新 s, 是否新增)。"""
    url = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
    a, b = itemlist_span(s)
    body = s[a:b]
    added = False
    if f'"url": "{url}"' not in body:
        pat = re.compile(r'\{\s*"@type": "ListItem",\s*"position": \d+,\s*"name": "([^"]*)",\s*"url": "https://www\.anyaigc\.ai/%s/models/%s"\s*\}' % (lang, PREV_SLUG))
        m = pat.search(body)
        assert m, 'ItemList 里找不到 ' + PREV_SLUG
        entry = ('{\n          "@type": "ListItem",\n          "position": 0,\n          "name": "%s",\n          "url": "%s"\n        }'
                 % (m.group(1).replace('Seedance 2.6', 'Seedance 2.6 flash'), url))
        body = body[:m.end()] + ',\n        ' + entry + body[m.end():]
        added = True
    counter = iter(range(1, 100000))
    body = re.sub(r'("position": )\d+', lambda m: m.group(1) + str(next(counter)), body)
    n = len(re.findall(r'"@type": "ListItem"', body))
    s = s[:a] + body + s[b:]
    s, k = re.subn(r'("numberOfItems": )\d+', lambda m: m.group(1) + str(n), s, count=1)
    assert k == 1
    return s, added


def hub(lang):
    p = f'{lang}/models/index.html'
    s0 = read(p)
    s = s0
    msgs = []
    cards = json.load(io.open(CARDS_JSON, encoding='utf-8'))
    c = cards.get(lang)
    page = os.path.join(ROOT, lang, 'models', SLUG + '.html')
    lo, hi = seedance_block(s)
    if card_span(s, SLUG, lang, lo, hi):
        # 卡片已存在：按 JSON 里的最新说明和标签刷新（文案改过之后重跑即可）
        a, b = card_span(s, SLUG, lang, lo, hi)
        card = s[a:b]
        if c is not None:
            fresh = re.sub(r'(<p>)[^<]*(</p>)', lambda m: m.group(1) + html.escape(c['desc'], quote=False) + m.group(2), card, count=1)
            old_tags = re.search(r'<ul class="af-tags">(.*?)</ul>', fresh, re.S).group(1)
            fresh = fresh.replace(old_tags, ''.join(f'<li>{html.escape(t, quote=False)}</li>' for t in c['tags']), 1)
            fresh = PRICE_RE.sub(f'<strong>${NEW_PRICE}</strong>', fresh, count=1)
            if fresh != card:
                s = s[:a] + fresh + s[b:]
                msgs.append('flash card text refreshed')
            else:
                msgs.append('flash card already there')
        else:
            msgs.append('flash card already there')
    elif c is None:
        msgs.append(f'SKIP flash card: {lang} 的 desc/tags 还是 null，等翻译、复核后填进 scripts/seedance_26_flash_hub_cards.json')
    elif not os.path.exists(page):
        msgs.append(f'SKIP flash card: {lang}/models/{SLUG}.html 还不存在')
    else:
        span = card_span(s, PREV_SLUG, lang, lo, hi)
        assert span, f'{p}: 找不到 Seedance 2.6 卡片'
        a, b = span
        new = build_card(s[a:b], lang, c)
        s = s[:b] + '\n        ' + new + s[b:]
        msgs.append('flash card added')
    lo, hi = seedance_block(s)
    if card_span(s, SLUG, lang, lo, hi):
        s, added = update_itemlist(s, lang)
        msgs.append('ItemList flash added' if added else 'ItemList flash already there')
        assert s.count('"dateModified"') == 1
        s = re.sub(r'("dateModified": ")[^"]*(")', lambda m: m.group(1) + TODAY + m.group(2), s, count=1)
    if s != s0:
        write(p, s)
    return msgs


def sitemap(langs):
    s0 = read('sitemap.xml')
    s = s0
    msgs = []
    for lang in ('zh', 'en'):
        if lang not in langs:
            continue
        loc = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
        if f'<loc>{loc}</loc>' in s:
            msgs.append(f'{lang} url already there')
        else:
            # zh 插在 2.6 en 条目之后；en 插在刚加的 zh 条目之后（i18n/register.py 之后 2.6 的 6 语言条目靠后，
            # 所以以 2.6 的 zh/en 为锚点，不依赖 ja/ko/es/de）
            anchor = (f'<loc>https://www.anyaigc.ai/zh/models/{SLUG}</loc>' if lang == 'en'
                      else f'<loc>https://www.anyaigc.ai/en/models/{PREV_SLUG}</loc>')
            k = s.index(anchor)
            b = s.index('</url>', k) + 6
            entry = ('\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
                     '    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://www.anyaigc.ai/zh/models/%s"/>\n'
                     '    <xhtml:link rel="alternate" hreflang="en" href="https://www.anyaigc.ai/en/models/%s"/>\n'
                     '    <xhtml:link rel="alternate" hreflang="x-default" href="https://www.anyaigc.ai/en/models/%s"/>\n  </url>') % (loc, TODAY, SLUG, SLUG, SLUG)
            s = s[:b] + entry + s[b:]
            msgs.append(f'{lang} url added')
        s, n = re.subn(r'(<loc>https://www\.anyaigc\.ai/%s/models/</loc>\s*<lastmod>)[^<]*(</lastmod>)' % lang,
                       lambda m: m.group(1) + TODAY + m.group(2), s, count=1)
        assert n == 1
    if s != s0:
        write('sitemap.xml', s)
    return msgs


def check(lang):
    errs = []
    p = f'{lang}/models/index.html'
    s = read(p)
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    try:
        graph = json.loads(m.group(1))
    except Exception as e:
        return [f'{p}: JSON-LD 解析失败 {e}'], {}
    node = next(n for n in graph['@graph'] if n.get('@type') == 'ItemList')
    items = node['itemListElement']
    pos = [x['position'] for x in items]
    urls = [x['url'] for x in items]
    if pos != list(range(1, len(items) + 1)):
        errs.append(f'{p}: position 不是 1..N 连续')
    if node['numberOfItems'] != len(items):
        errs.append(f'{p}: numberOfItems={node["numberOfItems"]} 但条目 {len(items)}')
    dup = sorted({u for u in urls if urls.count(u) > 1})
    if dup:
        errs.append(f'{p}: url 重复 {dup}')
    for u in urls:
        mm = re.match(r'https://www\.anyaigc\.ai/(\w+)/models/([^/]+)$', u)
        if not mm or not os.path.exists(os.path.join(ROOT, mm.group(1), 'models', mm.group(2) + '.html')):
            errs.append(f'{p}: {u} 没有对应 html')
    lo, hi = seedance_block(s)
    cprev = card_span(s, PREV_SLUG, lang, lo, hi)
    cnew = card_span(s, SLUG, lang, lo, hi)
    innew = f'https://www.anyaigc.ai/{lang}/models/{SLUG}' in urls
    if bool(cnew) != innew:
        errs.append(f'{p}: flash 卡片（{bool(cnew)}）和 ItemList 条目（{innew}）不一致')
    if cnew:
        t = s[cnew[0]:cnew[1]]
        if f'<strong>${NEW_PRICE}</strong>' not in t or NEW_ID not in t:
            errs.append(f'{p}: flash 卡片价格或模型 ID 不对')
        if cnew[0] < cprev[0]:
            errs.append(f'{p}: flash 卡片应在 2.6 卡片之后')
        pos_prev = urls.index(f'https://www.anyaigc.ai/{lang}/models/{PREV_SLUG}')
        if innew and urls.index(f'https://www.anyaigc.ai/{lang}/models/{SLUG}') != pos_prev + 1:
            errs.append(f'{p}: ItemList 里 flash 应紧跟 2.6')
    info = {'items': len(items), 'card': bool(cnew), 'item': innew, 'dateModified': re.search(r'"dateModified": "([^"]*)"', s).group(1)}
    return errs, info


def check_sitemap(langs):
    errs = []
    s = read('sitemap.xml')
    for lang in ('zh', 'en'):
        if lang not in langs:
            continue
        loc = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
        n = s.count(f'<loc>{loc}</loc>')
        if n != 1:
            errs.append(f'sitemap: {loc} 出现 {n} 次')
            continue
        k = s.index(f'<loc>{loc}</loc>')
        blk = s[k:s.index('</url>', k)]
        if f'<lastmod>{TODAY}</lastmod>' not in blk or blk.count('xhtml:link') not in (3, 7):
            errs.append(f'sitemap: {lang} flash 条目 lastmod 或 link 数不对')
        mm = re.search(r'<loc>https://www\.anyaigc\.ai/%s/models/</loc>\s*<lastmod>([^<]*)</lastmod>' % lang, s)
        if not mm or mm.group(1) != TODAY:
            errs.append(f'sitemap: {lang} 专题首页 lastmod 不是 {TODAY}')
    return errs


def main():
    args = sys.argv[1:]
    langs = ['zh', 'en']
    for a in args:
        if a.startswith('--langs='):
            langs = [x for x in a[8:].split(',') if x]
    bad = [x for x in langs if x not in ALL_LANGS]
    assert not bad, f'未知语言 {bad}'
    if '--check' in args:
        total = 0
        for lang in langs:
            errs, info = check(lang)
            print(lang, info, 'OK' if not errs else 'ERRORS')
            for e in errs:
                print('  ERROR', e)
            total += len(errs)
        errs = check_sitemap(langs)
        print('sitemap', 'OK' if not errs else 'ERRORS')
        for e in errs:
            print('  ERROR', e)
        total += len(errs)
        sys.exit(1 if total else 0)
    for lang in langs:
        for m in hub(lang):
            print(lang, m)
    for m in sitemap(langs):
        print('sitemap', m)


if __name__ == '__main__':
    main()
