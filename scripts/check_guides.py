# 迁移指南页自检：python scripts/check_guides.py
# 检查 <lang>/switch/*.html（目前只有 zh/switch/openrouter），以及独立单页 <lang>/enterprise.html（对外地址 SITE/<lang>/enterprise，没有 slug）。
# 复用 check_topics.py 的函数，check_topics.py 本身不改。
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
SINGLES = ('enterprise', 'video-api', 'image-api', 'chat-api')   # 独立单页：<lang>/<name>.html（video-api 是视频生成 API 能力分类页，scripts/video_hub_page.py）
# 企业页专用：可见文字（含 FAQ）里不能出现这些说法（用户明确不写 SLA、7×24 客服、专属线路/分组、中转）
SINGLE_BANNED = re.compile(r'(?<![A-Za-z])SLA(?![A-Za-z])|7\s*[×xX*]\s*24|24\s*小时|中转|专属线路|专属分组')


def page_url(lang, slug):
    return f'{ct.SITE}/{lang}/{SECTION}/{slug}'


def single_url(lang, name):
    return f'{ct.SITE}/{lang}/{name}'


def check(lang, slug):
    """迁移页 <lang>/switch/<slug>.html"""
    present = [l for l in DIRS if os.path.isfile(os.path.join(ct.ROOT, l, SECTION, slug + '.html'))]
    check_page(lang, f'{lang}/{SECTION}/{slug}.html', {l: page_url(l, slug) for l in present})


def check_single(lang, name):
    """独立单页 <lang>/<name>.html"""
    present = [l for l in DIRS if os.path.isfile(os.path.join(ct.ROOT, l, name + '.html'))]
    check_page(lang, f'{lang}/{name}.html', {l: single_url(l, name) for l in present}, single=True)


def check_page(lang, rel, urls, single=False):
    """urls：磁盘上实际存在的各语言版本 -> 对外地址；single=True 时按独立单页（企业页）加检查。"""
    s = ct.read(rel)
    tag = f'[{rel}]'
    me = urls[lang]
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
    want = {ct.LANGS[l]: u for l, u in urls.items()}
    want['x-default'] = urls['en' if 'en' in urls else 'zh']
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
    n0 = len(errors)
    ct.check_enterprise(tag, lang, s)
    if single:
        # 企业页本身就是企业接入页，导航里不必再指向自己的 #enterprise 锚点
        errors[n0:] = [e for e in errors[n0:] if '导航缺少指向 #enterprise' not in e]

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

    faq_visible = len(re.findall(r'<details(?![^>]*(?:lang-menu|ch-more))', s))   # 语言菜单和对话页「展开其余型号」的折叠不是 FAQ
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
    if single:
        m2 = SINGLE_BANNED.search(visible)
        if m2:
            errors.append(f'{tag} 企业页不能出现「{m2.group(0)}」（SLA / 7×24 / 24 小时 / 中转 / 专属线路 / 专属分组）')
        for sec in ('enterprise', 'faq'):
            if not re.search(rf'<section\b[^>]*\sid="{sec}"', s):
                errors.append(f'{tag} 缺少 <section id="{sec}">')
    else:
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
    singles = {}
    for name in SINGLES:
        have = [l for l in DIRS if os.path.isfile(os.path.join(ct.ROOT, l, name + '.html'))]
        if not have:
            continue
        miss = [l for l in DIRS if l not in have]
        if miss:
            warns.append(f'{name} 缺少语言版本：{", ".join(miss)}')
        for lang in have:
            check_single(lang, name)
        singles[name] = have
    if singles:
        desc = ', '.join(n + ':' + ','.join(v) for n, v in singles.items())
        print(f'检查了 {sum(len(v) for v in singles.values())} 个独立单页（{desc}）')
    for w in warns:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    print(f'\n检查完成：{len(errors)} 个错误，{len(warns)} 个警告')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
