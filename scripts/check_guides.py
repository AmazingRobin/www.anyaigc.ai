# 迁移指南页自检：python scripts/check_guides.py
# 检查 <lang>/switch/*.html（目前只有 zh/switch/openrouter）。复用 check_topics.py 的函数，check_topics.py 本身不改。
# 和模型页的区别：没有 Product 价格 JSON-LD、没有专题首页卡片、样式用 switch.css；
# 企业接入、信任与保障、支付方式、禁用词、分组词、推广参数、FAQ 条数、站内链接、注册链接都沿用模型页的规则。
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_topics as ct  # noqa: E402

errors, warns = ct.errors, ct.warns
SECTION = 'switch'
DIRS = ('zh', 'en', 'ja', 'ko', 'es', 'de')


def page_url(lang, slug):
    return f'{ct.SITE}/{lang}/{SECTION}/{slug}'


def check(lang, slug):
    rel = f'{lang}/{SECTION}/{slug}.html'
    s = ct.read(rel)
    tag = f'[{rel}]'
    me = page_url(lang, slug)
    ct.check_sections(tag, s)

    if not re.search(rf'<html lang="{ct.LANGS[lang]}"', s):
        errors.append(f'{tag} <html lang> 应为 {ct.LANGS[lang]}')
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', s)
    if not t:
        errors.append(f'{tag} 缺少 <title>')
    else:
        w = ct.width(t.group(1)) if lang in ('zh', 'ja', 'ko') else len(t.group(1))
        if w > ct.TITLE_MAX[lang]:
            warns.append(f'{tag} title 宽度 {w}，建议 ≤ {ct.TITLE_MAX[lang]}')
        if '中转' in t.group(1):
            errors.append(f'{tag} 标题里不写「中转」（AGENTS.md 标题卖点规则）')
    if not d:
        errors.append(f'{tag} 缺少 meta description')
    else:
        lo, hi = ct.DESC_RANGE[lang]
        w = ct.width(d.group(1)) if lang in ('ja', 'ko') else len(d.group(1))
        if not lo <= w <= hi:
            warns.append(f'{tag} description 宽度 {w}，建议 {lo}–{hi}')

    if len(re.findall(r'<h1[\s>]', s)) != 1:
        errors.append(f'{tag} 必须且只能有一个 <h1>')
    canon = re.findall(r'rel="canonical" href="([^"]+)"', s)
    if canon != [me]:
        errors.append(f'{tag} canonical 应为 {me}，实际 {canon}')

    # hreflang：声明磁盘上实际存在的语言版本；有 en 页时 x-default 指向 en，否则指向 zh
    present = [l for l in DIRS if os.path.isfile(os.path.join(ct.ROOT, l, SECTION, slug + '.html'))]
    want = {ct.LANGS[l]: page_url(l, slug) for l in present}
    want['x-default'] = page_url('en' if 'en' in present else 'zh', slug)
    hl = dict(re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', s))
    if hl != want:
        miss = sorted(set(want) - set(hl))
        extra = sorted(set(hl) - set(want))
        errors.append(f'{tag} hreflang 不对：缺 {miss}，多 {extra}' if (miss or extra) else f'{tag} hreflang 地址不对：{hl}')

    for prop in ('og:title', 'og:description', 'og:image', 'og:url'):
        if f'property="{prop}"' not in s:
            errors.append(f'{tag} 缺少 {prop}')
    og = re.search(r'property="og:image" content="([^"]+)"', s)
    if og and og.group(1).startswith(ct.SITE) and not ct.local_exists(og.group(1)[len(ct.SITE):]):
        errors.append(f'{tag} og:image 文件不存在：{og.group(1)}')
    if 'name="twitter:card"' not in s:
        errors.append(f'{tag} 缺少 twitter:card')
    if '/assets/models/scrollbar.css' not in s:
        errors.append(f'{tag} 未引入 /assets/models/scrollbar.css')
    ct.check_scrollbar(tag, s)
    ct.check_enterprise(tag, lang, s)

    types = []
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            data = json.loads(m)
        except ValueError as e:
            errors.append(f'{tag} JSON-LD 解析失败：{e}')
            continue
        for g in data.get('@graph', [data]):
            types.append(g.get('@type'))
    for n in ('BreadcrumbList', 'WebPage', 'FAQPage'):
        if n not in types:
            errors.append(f'{tag} JSON-LD 缺少 {n}')
    if 'Product' in types:
        errors.append(f'{tag} 迁移页不是商品页，JSON-LD 不要写 Product')

    faq_visible = len(re.findall(r'<details(?![^>]*lang-menu)', s))
    faq_ld = len(ct.faq_questions(s))
    if faq_visible != faq_ld:
        errors.append(f'{tag} 可见 FAQ {faq_visible} 条，JSON-LD FAQ {faq_ld} 条，必须一致')

    for h in sorted(set(re.findall(r'(?:href|src)="(/[^"]*)"', s))):
        if not ct.local_exists(h):
            errors.append(f'{tag} 站内链接失效：{h}')
    for h in re.findall(r'href="(/[^"]*\.html)"', s):
        warns.append(f'{tag} 站内链接带 .html（Cloudflare 会 308 跳转）：{h}')
    if re.search(r'(?:href|src)="(?!/|https?:|#|mailto:|data:)[^"]+"', s):
        errors.append(f'{tag} 存在相对路径资源/链接，必须用以 / 开头的绝对路径')
    for r in re.findall(r'https://anyaigc\.ai/register[^"\s<]*', s):
        if r.replace('&amp;', '&') != ct.REGISTER:
            errors.append(f'{tag} 注册链接应为 {ct.REGISTER}，实际 {r}')
    ct.check_aff(tag, s)

    body = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', s, flags=re.S)
    visible = re.sub(r'<[^>]+>', ' ', body) + ' '.join(q['name'] + ' ' + q['acceptedAnswer']['text'] for q in ct.faq_questions(s))
    if re.search(r'分组|\bgroups?\b', visible, re.I):
        errors.append(f'{tag} 页面不能出现令牌分组信息（分组/group）')
    if '500+' in s:
        errors.append(f'{tag} 平台模型数应写 300+，发现 500+')
    # 迁移页自己的口径：不替 OpenRouter 的专有功能下断言，也不写我们没有出处的功能
    if re.search(r':floor|:nitro|provider\.sort|BYOK|自带 ?Key|Batch API', visible, re.I):
        errors.append(f'{tag} 出现了没有出处的功能说法（:floor/:nitro/provider.sort/BYOK/Batch）')

    # sitemap 登记
    sm = ct.read('sitemap.xml')
    if f'<loc>{me}</loc>' not in sm:
        warns.append(f'{tag} 还没有登记到 sitemap.xml')


def main():
    pages = {}
    for lang in DIRS:
        d = os.path.join(ct.ROOT, lang, SECTION)
        pages[lang] = sorted(f[:-5] for f in os.listdir(d) if f.endswith('.html')) if os.path.isdir(d) else []
    all_slugs = sorted(set(sum(pages.values(), [])))
    for slug in all_slugs:
        miss = [l for l in DIRS if slug not in pages[l]]
        if miss:
            warns.append(f'{SECTION}/{slug} 缺少语言版本：{", ".join(miss)}')
        for lang in DIRS:
            if slug in pages[lang]:
                check(lang, slug)
    print(f'检查了 {sum(len(v) for v in pages.values())} 个迁移页（{", ".join(f"{l}:{len(pages[l])}" for l in DIRS if pages[l])}）')
    for w in warns:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    print(f'\n检查完成：{len(errors)} 个错误，{len(warns)} 个警告')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
