# 把 Seedance 2.6 注册到各语言专题首页（卡片 + JSON-LD ItemList）和 sitemap.xml，并把 2.5 卡片的起步价改成 $3.451。
# 只处理这一个条目，重复运行结果不变。不要用 seedance_register.py：它会把 ItemList 整个重编号并把 lastmod 倒退。
#
# 用法：
#   python scripts/seedance26_register.py                              # zh en：加 2.6 卡片、ItemList 条目、sitemap，改 2.5 价格
#   python scripts/seedance26_register.py --langs=ja,ko,es,de --price-only   # 只把 2.5 卡片价格改成 $3.451，不新增卡片
#   python scripts/seedance26_register.py --langs=ja,ko,es,de          # 译文填好并复核后：加 2.6 卡片和 ItemList 条目
#   python scripts/seedance26_register.py --check [--langs=...]        # 只校验，不写文件
#
# 卡片复制该语言页面里已有的 Seedance 2.5 卡片（logo、类名、「最低/From」「查看专题」等单位文字原样沿用），
# 只换链接、名称里的 2.5、模型 ID、说明、标签、价格。说明和标签读 scripts/seedance_26_hub_cards.json，
# 值为 null（还没翻译）的语言跳过并提示。并发 2026-12-26 已确认不限，第三个标签和 2.5 一样写并发。
# ja/ko/es/de 的 2.6 页面 html 不存在时也不加卡片和 ItemList 条目（链接会 404）。
# sitemap：只给 zh、en 新增 2.6 条目（3 条 xhtml:link），ja/ko/es/de 由 scripts/i18n/register.py 补成 6 语言。
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'doubao-seedance-2-6'
OLD_SLUG = 'doubao-seedance-2-5'   # 2.6 卡片插在它前面
OLD_ID = 'doubao-seedance-2-5-260628'
NEW_ID = 'doubao-seedance-2-6-261215'
NEW_PRICE = '3.808'    # 2.6 起步价（seedance_data.MODELS['doubao-seedance-2-6']['min']）
OLD_FIX = '3.451'      # 2.5 补 4K 行后的起步价（seedance_data.MODELS['doubao-seedance-2-5']['min']），旧值 7.616
TODAY = '2026-12-26'
ALL_LANGS = ('zh', 'en', 'ja', 'ko', 'es', 'de')
CARDS_JSON = os.path.join(ROOT, 'scripts', 'seedance_26_hub_cards.json')


def read(p):
    with io.open(os.path.join(ROOT, p), encoding='utf-8', newline='') as f:
        return f.read()


def write(p, s):
    with io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def seedance_block(s, lang):
    a = s.index('<!-- Seedance -->')
    b = s.index('<!-- /Seedance -->')
    return a, b


def card_span(s, slug, lang, lo, hi):
    """返回 slug 卡片在 s 里的 (起, 止)：起在 <li class="af-model"> 处，止在 </li> 之后。"""
    k = s.find(f'href="/{lang}/models/{slug}"', lo, hi)
    if k < 0:
        return None
    a = s.rfind('<li class="af-model">', lo, k)
    foot = s.index('<div class="af-model-foot">', k)
    b = s.index('</li>', s.index('</div>', foot)) + 5
    return a, b


PRICE_RE = re.compile(r'<strong>\$[\d.]+</strong>')


def fix_price(card):
    """把卡片里唯一的价格换成 OLD_FIX；返回新卡片。"""
    assert len(PRICE_RE.findall(card)) == 1, '2.5 卡片里的价格不是一处'
    return PRICE_RE.sub(f'<strong>${OLD_FIX}</strong>', card, count=1)


def build_card(card25, lang, c):
    """由 2.5 卡片生成 2.6 卡片。"""
    new = card25
    assert new.count(f'/{lang}/models/{OLD_SLUG}"') == 1
    new = new.replace(f'/{lang}/models/{OLD_SLUG}"', f'/{lang}/models/{SLUG}"')
    assert new.count(OLD_ID) == 1
    new = new.replace(OLD_ID, NEW_ID)
    new, n = re.subn(r'(<h3><a [^>]*>)([^<]*)(</a></h3>)',
                     lambda m: m.group(1) + m.group(2).replace('2.5', '2.6') + m.group(3), new, count=1)
    assert n == 1 and 'Seedance 2.6' in new
    new, n = re.subn(r'(<p>)[^<]*(</p>)', lambda m: m.group(1) + html.escape(c['desc'], quote=False) + m.group(2), new, count=1)
    assert n == 1
    old_tags = re.search(r'<ul class="af-tags">(.*?)</ul>', new, re.S).group(1)
    tags = ''.join(f'<li>{html.escape(t, quote=False)}</li>' for t in c['tags'])
    new = new.replace(old_tags, tags, 1)
    new, n = re.subn(PRICE_RE, f'<strong>${NEW_PRICE}</strong>', new, count=1)
    assert n == 1
    old_li = re.findall(r'<li>([^<]*)</li>', old_tags)
    assert len(old_li) == 3
    assert new.count('af-model-foot') == 1 and 'seedance-2-5' not in new and 'Seedance 2.5' not in new
    return new


def itemlist_span(s):
    """ItemList 的 itemListElement 数组内部 (起, 止)。"""
    k = s.index('"@type": "ItemList"')
    a = s.index('"itemListElement": [', k) + len('"itemListElement": [')
    b = re.compile(r'\n      \]').search(s, a).start()
    return a, b


def update_itemlist(s, lang):
    """已有 2.6 条目则不重复加；然后把全部 position 重编号为 1..N，更新 numberOfItems。返回 (新 s, 是否新增)。"""
    url = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
    a, b = itemlist_span(s)
    body = s[a:b]
    added = False
    if f'"url": "{url}"' not in body:
        pat = re.compile(r'\{\s*"@type": "ListItem",\s*"position": \d+,\s*"name": "([^"]*)",\s*"url": "https://www\.anyaigc\.ai/%s/models/%s"\s*\}' % (lang, OLD_SLUG))
        m = pat.search(body)
        assert m, 'ItemList 里找不到 ' + OLD_SLUG
        entry = ('{\n          "@type": "ListItem",\n          "position": 0,\n          "name": "%s",\n          "url": "%s"\n        }'
                 % (m.group(1).replace('2.5', '2.6'), url))
        body = body[:m.start()] + entry + ',\n        ' + body[m.start():]
        added = True
    counter = iter(range(1, 100000))
    body = re.sub(r'("position": )\d+', lambda m: m.group(1) + str(next(counter)), body)
    n = len(re.findall(r'"@type": "ListItem"', body))
    s = s[:a] + body + s[b:]
    s, k = re.subn(r'("numberOfItems": )\d+', lambda m: m.group(1) + str(n), s, count=1)
    assert k == 1
    return s, added


def hub(lang, price_only):
    p = f'{lang}/models/index.html'
    s0 = read(p)
    s = s0
    lo, hi = seedance_block(s, lang)
    span = card_span(s, OLD_SLUG, lang, lo, hi)
    assert span, f'{p}: 找不到 Seedance 2.5 卡片'
    a, b = span
    card25 = s[a:b]
    msgs = []
    # b. 2.5 价格
    fixed = fix_price(card25)
    if fixed != card25:
        s = s[:a] + fixed + s[b:]
        msgs.append('2.5 price -> $' + OLD_FIX)
    else:
        msgs.append('2.5 price already $' + OLD_FIX)
    if not price_only:
        cards = json.load(io.open(CARDS_JSON, encoding='utf-8'))
        c = cards.get(lang)
        page = os.path.join(ROOT, lang, 'models', SLUG + '.html')
        lo, hi = seedance_block(s, lang)
        if card_span(s, SLUG, lang, lo, hi):
            a, b = card_span(s, SLUG, lang, lo, hi)
            card = s[a:b]
            if c is not None:
                fresh = re.sub(r'(<p>)[^<]*(</p>)', lambda m: m.group(1) + html.escape(c['desc'], quote=False) + m.group(2), card, count=1)
                old_tags2 = re.search(r'<ul class="af-tags">(.*?)</ul>', fresh, re.S).group(1)
                fresh = fresh.replace(old_tags2, ''.join(f'<li>{html.escape(t, quote=False)}</li>' for t in c['tags']), 1)
                fresh = PRICE_RE.sub(f'<strong>${NEW_PRICE}</strong>', fresh, count=1)
                if fresh != card:
                    s = s[:a] + fresh + s[b:]
                    msgs.append('2.6 card refreshed')
                else:
                    msgs.append('2.6 card already there')
            else:
                msgs.append('2.6 card already there')
        elif c is None:
            msgs.append(f'SKIP 2.6 card: {lang} 的 desc/tags 还是 null，等翻译、复核后填进 scripts/seedance_26_hub_cards.json')
        elif not os.path.exists(page):
            msgs.append(f'SKIP 2.6 card: {lang}/models/{SLUG}.html 还不存在')
        else:
            a, b = card_span(s, OLD_SLUG, lang, lo, hi)
            new = build_card(s[a:b], lang, c)
            s = s[:a] + new + '\n        ' + s[a:]
            msgs.append('2.6 card added')
        # c. ItemList：只有 2.6 页面存在且卡片已在页面里才加
        lo, hi = seedance_block(s, lang)
        if card_span(s, SLUG, lang, lo, hi):
            s, added = update_itemlist(s, lang)
            msgs.append('ItemList 2.6 added' if added else 'ItemList 2.6 already there')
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
            k = s.index(f'<loc>https://www.anyaigc.ai/en/models/{OLD_SLUG}</loc>')
            b = s.index('</url>', k) + 6
            entry = ('\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
                     '    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://www.anyaigc.ai/zh/models/%s"/>\n'
                     '    <xhtml:link rel="alternate" hreflang="en" href="https://www.anyaigc.ai/en/models/%s"/>\n'
                     '    <xhtml:link rel="alternate" hreflang="x-default" href="https://www.anyaigc.ai/en/models/%s"/>\n  </url>') % (loc, TODAY, SLUG, SLUG, SLUG)
            # zh 在 en 之前：第一次循环（zh）插在 2.5 en 条目后，第二次（en）插在刚加的 zh 条目后
            if lang == 'en':
                k = s.index(f'<loc>https://www.anyaigc.ai/zh/models/{SLUG}</loc>') if f'<loc>https://www.anyaigc.ai/zh/models/{SLUG}</loc>' in s else k
                b = s.index('</url>', k) + 6
            s = s[:b] + entry + s[b:]
            msgs.append(f'{lang} url added')
        s, n = re.subn(r'(<loc>https://www\.anyaigc\.ai/%s/models/</loc>\s*<lastmod>)[^<]*(</lastmod>)' % lang,
                       lambda m: m.group(1) + TODAY + m.group(2), s, count=1)
        assert n == 1
    if s != s0:
        write('sitemap.xml', s)
    return msgs


# ---------------------------------------------------------------- 校验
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
    lo, hi = seedance_block(s, lang)
    c25 = card_span(s, OLD_SLUG, lang, lo, hi)
    c26 = card_span(s, SLUG, lang, lo, hi)
    if not c25 or f'<strong>${OLD_FIX}</strong>' not in s[c25[0]:c25[1]]:
        errs.append(f'{p}: 2.5 卡片价格不是 ${OLD_FIX}')
    if '7.616' in s:
        errs.append(f'{p}: 页面里还有 7.616')
    in26 = f'https://www.anyaigc.ai/{lang}/models/{SLUG}' in urls
    if bool(c26) != in26:
        errs.append(f'{p}: 2.6 卡片（{bool(c26)}）和 ItemList 条目（{in26}）不一致')
    if c26:
        t = s[c26[0]:c26[1]]
        if f'<strong>${NEW_PRICE}</strong>' not in t or NEW_ID not in t:
            errs.append(f'{p}: 2.6 卡片价格或模型 ID 不对')
        if c26[0] > c25[0]:
            errs.append(f'{p}: 2.6 卡片不在 2.5 前面')
    info = {'items': len(items), 'card26': bool(c26), 'item26': in26, 'dateModified': re.search(r'"dateModified": "([^"]*)"', s).group(1)}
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
        if f'<lastmod>{TODAY}</lastmod>' not in blk or blk.count('xhtml:link') not in (3, 7):  # 3 = 只有 zh/en（注册脚本写的），7 = i18n/register.py 补成 6 语言之后
            errs.append(f'sitemap: {lang} 2.6 条目 lastmod 或 link 数不对')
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
    price_only = '--price-only' in args
    for lang in langs:
        for m in hub(lang, price_only):
            print(lang, m)
    if not price_only:
        for m in sitemap(langs):
            print('sitemap', m)


if __name__ == '__main__':
    main()
