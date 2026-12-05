# -*- coding: utf-8 -*-
"""迁移指南页的固定文案：从已经复核过的 claude 专题页（en ja ko es de）里原样取出，写入 scripts/switch_copy/std.json。
内容：企业接入（H2 里的 Claude 换成 AnyAIGC、副标题、2 张卡片、2 个按钮）、支付方式行、信任与保障版块、5 条固定 FAQ
（发票、支付方式、试用额度、退款、真实性与数据）。迁移页和模型页因此逐字一致，不用重新翻译。
中文页不走这里：直接用 scripts/trust.py 和 scripts/payments.py（和模型页同一份源）。

用法：PYTHONIOENCODING=utf-8 python scripts/switch_std.py            # 重新抽取并写入
      PYTHONIOENCODING=utf-8 python scripts/switch_std.py --check    # 只核对 std.json 和 claude 页面是否一致（check_guides.py 也会调用）
"""
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'scripts', 'switch_copy', 'std.json')
LANGS = ('en', 'ja', 'ko', 'es', 'de')
EN_Q = ['Can I get an invoice from AnyAIGC?', 'Which payment methods are supported?', 'Is there free trial credit for new users?',
        'Can I get a refund on my balance?', 'Are these the real models? Is my data safe?']


def txt(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s))).strip()


def inner(s, tag):
    return re.findall(r'<%s\b[^>]*>(.*?)</%s>' % (tag, tag), s, re.S)


def faqs(s):
    g = json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', s, re.S).group(1))
    for n in g['@graph']:
        if n.get('@type') == 'FAQPage':
            return [(q['name'], q['acceptedAnswer']['text']) for q in n['mainEntity']]


def section(s, sid):
    return re.search(r'<section[^>]*id="%s".*?</section>' % sid, s, re.S).group(0)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()


def extract():
    en_f = faqs(read('en/models/claude.html'))
    idx = [[q for q, _ in en_f].index(x) for x in EN_Q]
    out = {}
    for lang in LANGS:
        s = read(f'{lang}/models/claude.html')
        ent = section(s, 'enterprise')
        h2 = txt(inner(ent, 'h2')[0])
        assert 'Claude' in h2, (lang, h2)
        cards = [[txt(inner(li, 'strong')[0]), txt(inner(li, 'h3')[0]), txt(inner(li, 'p')[0])]
                 for li in re.findall(r'<li class="o-card[^"]*">(.*?)</li>', ent, re.S)]
        pay = re.search(r'<div class="pay-row[^>]*aria-label="([^"]*)"><span class="pay-label">(.*?)</span><ul class="pay-list">(.*?)</ul>', ent, re.S)
        btns = [txt(t) for t in re.findall(r'<a class="o-btn[^"]*" href="[^"]+">(.*?)</a>', ent, re.S)]
        tr = section(s, 'trust')
        ul = re.search(r'<ul class="trust-list">(.*?)</ul>', tr, re.S).group(1)
        items = [[txt(inner(li, 'h3')[0]), re.sub(r'\s+', ' ', inner(li, 'p')[0]).strip()] for li in re.findall(r'<li[^>]*>(.*?)</li>', ul, re.S)]
        cta = txt(re.findall(r'<a class="[^"]*" href="https://anyaigc\.ai/register[^"]*">(.*?)</a>', tr, re.S)[-1])
        f = faqs(s)
        out[lang] = {
            'ent_h2': h2.replace('Claude', 'AnyAIGC'),
            'ent_sub': txt(inner(ent, 'p')[0]),
            'ent_cards': cards,
            'ent_btns': btns,
            'pay_label': txt(pay.group(2)),
            'pay_methods': [txt(x) for x in inner(pay.group(3), 'li')],
            'trust_h2': txt(inner(tr, 'h2')[0]),
            'trust_lead': txt(inner(tr, 'p')[0]),
            'trust_items': items,
            'trust_cta': cta,
            'faq_std': [[f[i][0], f[i][1]] for i in idx],
        }
    return out


if __name__ == '__main__':
    new = extract()
    if '--check' in sys.argv:
        old = json.load(io.open(OUT, encoding='utf-8'))
        bad = [l for l in LANGS if old.get(l) != new[l]]
        print('std.json 与 claude 专题页一致' if not bad else f'std.json 与 claude 专题页不一致：{bad}（重新运行 python scripts/switch_std.py）')
        sys.exit(1 if bad else 0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(new, ensure_ascii=False, indent=1) + '\n')
    for l in LANGS:
        d = new[l]
        print(l, 'cards', len(d['ent_cards']), 'btns', len(d['ent_btns']), 'methods', d['pay_methods'], 'trust items', len(d['trust_items']), 'faq_std', len(d['faq_std']))
