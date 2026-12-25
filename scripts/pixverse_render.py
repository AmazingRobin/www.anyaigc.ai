"""PixVerse 专题页共用的渲染骨架：pixverse-video 和 pixverse-video-v7 两页都用它。

页面脚本（pixverse_video_pages.py、pixverse_v7_pages.py）只提供一个文案字典 T（中文或英文）和少量参数，
本模块负责 <head>、导航、版块外壳、JSON-LD、页脚。这样两页结构一致，也不会有两个代理改同一个文件。

文案字典 T 的键（页面脚本必须全部提供，缺键会 KeyError，不静默跳过）见 REQUIRED。
版块外壳和类名前缀统一用 pv-，样式在 assets/models/pixverse.css（两页共用），
V7 页另有 assets/models/pixverse-v7.css（只放 V7 独有版式）。

写页面之后的后处理顺序（都带 slug，不要不带参数运行 trust.py / payments.py）：
  python scripts/payments.py pixverse-video pixverse-video-v7
  python scripts/trust.py pixverse-video pixverse-video-v7
  python scripts/i18n/overseas.py pixverse-video     （英文页改海外口径）
  python scripts/i18n/china_faq.py pixverse-video
  python scripts/i18n/china_body.py pixverse-video
本模块已按这些脚本的识别规则输出企业接入、支付方式行和信任版块，脚本重复运行不会出现重复内容。
"""

import json
from html import escape
from pathlib import Path

import pixverse_data as D

ROOT = Path(__file__).resolve().parent.parent
LANG_ATTR = {"zh": "zh-CN", "en": "en"}
OG_LOCALE = {"zh": ("zh_CN", "en_US"), "en": ("en_US", "zh_CN")}
HOME = {"zh": "/", "en": "/en/"}
EXT = ' target="_blank" rel="noopener"'

REQUIRED = [
    "title", "desc", "keywords", "h1", "eyebrow", "lead", "cta", "facts",
    "cap_kicker", "cap_h2", "cap_p", "caps", "use_h2", "uses",
    "price_h2", "billing", "price_tables", "note", "cost_h2", "costs", "catalog",
    "qs_h2", "steps", "qs_note", "doc_links", "code_tabs",
    "ent_h2", "ent_p", "ent", "pay_label", "pay", "sales", "trial",
    "trust_h2", "trust", "trust_cta",
    "fam_h2", "fam_p", "fam_kicker", "fam_items",
    "faq_h2", "faq", "final_h2", "final_p", "links",
    "nav", "foot_brand", "foot", "legal", "crumbs", "offers", "brand_alt", "extra_sections",
    "hero_art", "price_head",
]


def h(v):
    return escape(str(v), quote=True)


def check_dict(t, slug, lang):
    miss = [k for k in REQUIRED if k not in t]
    if miss:
        raise KeyError(f"{slug} [{lang}] 文案缺少键: {', '.join(miss)}")


def page(lang, t, *, slug, crumb_mid, pair=True, css_extra=None, hero_media="", model_ld=None):
    """渲染整页。

    crumb_mid: 面包屑中间一级 [(名称, 站内路径)]，通常是首页 → 模型专题。
    css_extra: 额外的专属 CSS 文件名列表（放在 assets/models/ 下），例如 ["pixverse-v7.css"]。
    hero_media: 首屏右侧的媒体 HTML（视频或 CSS 画的装饰），由页面脚本给出。
    model_ld: JSON-LD Product 的补充字段（brand、sku 等）。
    """
    check_dict(t, slug, lang)
    other = "en" if lang == "zh" else "zh"
    me = f"{D.SITE}/{lang}/models/{slug}"
    img = f"{D.SITE}/assets/og/{slug}-{lang}.png"
    crumb_urls = [f"{D.SITE}{HOME[lang]}", f"{D.SITE}/{lang}/models/", me]
    prices = [float(p) for _, p in t["offers"]]
    offers = [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "USD", "url": me + "#pricing"}
              for n, p in t["offers"]]
    product = {"@type": "Product", "@id": me + "#product", "name": t["brand_alt"],
               "description": t["desc"], "sku": (model_ld or {}).get("sku", slug), "image": img,
               "brand": {"@type": "Brand", "name": "PixVerse"},
               "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": min(prices),
                          "highPrice": max(prices), "offerCount": len(offers), "url": me + "#pricing", "offers": offers}}
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{D.SITE}/#org", "name": "AnyAIGC", "url": "https://www.anyaigc.ai/", "logo": f"{D.SITE}/logo.webp"},
        {"@type": "WebSite", "@id": f"{D.SITE}/#website", "url": f"{D.SITE}/", "name": "AnyAIGC"},
        {"@type": "WebPage", "@id": me + "#webpage", "url": me, "name": t["title"], "description": t["desc"],
         "inLanguage": LANG_ATTR[lang], "dateModified": D.DATE},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(zip(t["crumbs"], crumb_urls), 1)]},
        product,
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
    ]}
    nav_href = [f"/{lang}/models/", D.PRICING, "#pricing", "#enterprise", t["doc_links"][0][1]]
    facts = "".join(f"<li>{k} <b>{v}</b></li>" for k, v in t["facts"])
    caps = "".join(f"<article><h3>{h(a)}</h3><p>{h(b)}</p></article>" for a, b in t["caps"])
    uses = "".join(f"<article><span>0{i}</span><h3>{h(a)}</h3><p>{h(b)}</p></article>" for i, (a, b) in enumerate(t["uses"], 1))
    billing = "".join(f"<li><strong>{h(a)}</strong> {h(b)}</li>" for a, b in t["billing"])
    costs = "".join(f"<li><strong>{h(a)}</strong><b>{h(c)}</b><span><code>{h(b)}</code></span></li>" for a, b, c in t["costs"])
    steps = "".join(f"<li><b>{i}</b>{h(s)}</li>" for i, s in enumerate(t["steps"], 1))
    code = "".join(f'<p class="pv-kicker">{h(n)}</p><pre><code>{h(c)}</code></pre>' for n, c in t["code_tabs"])
    docs = " · ".join(f'<a href="{h(u)}"{EXT}>{h(n)}</a>' for n, u in t["doc_links"])
    ent = "".join(f"<article><span>{h(a)}</span><h3>{h(b)}</h3><p>{h(c)}</p></article>" for a, b, c in t["ent"])
    pay = "".join(f"<li>{m}</li>" for m in t["pay"])
    trust = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["trust"])
    fam = "".join(
        f'<li class="{"is-current" if s == slug else ""}"><a href="/{lang}/models/{s}"><strong>{n}</strong><span>{d}</span></a></li>'
        for s, n, d in t["fam_items"])
    faq = "".join(
        f'<details><summary><h3>{h(q)}</h3></summary><div class="pv-answer"><p>{h(a)}</p></div></details>' for q, a in t["faq"])
    crumb_html = "".join(f'<li><a href="{u.removeprefix(D.SITE)}">{h(n)}</a></li>' for n, u in zip(t["crumbs"][:-1], crumb_urls[:-1])) + \
        f'<li aria-current="page">{h(t["crumbs"][-1])}</li>'
    links = "".join(f'<li><a href="{h(u)}">{h(n)}</a></li>' for n, u in t["links"])
    foot = "".join(
        f'<div><h2>{h(g)}</h2><ul>' +
        "".join(f'<li><a href="{h(u)}"{EXT if ("docs." in u or "pixverse.ai" in u) else ""}>{h(n)}</a></li>' for n, u in items) +
        "</ul></div>" for g, items in t["foot"])
    price_tables = "".join(
        f'<div class="pv-table-wrap"><h3>{h(title)}</h3><div class="pv-scroll"><table><thead><tr>' +
        "".join(f"<th>{h(c)}</th>" for c in head) + "</tr></thead><tbody>" +
        "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows) +
        f"</tbody></table></div></div>" for title, head, rows in t["price_tables"])
    css_links = "".join(f'<link rel="stylesheet" href="/assets/models/{c}?v={D.CSS_VER}">\n' for c in (css_extra or []))
    alt = (f'<link rel="alternate" hreflang="zh-CN" href="{D.SITE}/zh/models/{slug}">\n'
           f'<link rel="alternate" hreflang="en" href="{D.SITE}/en/models/{slug}">\n'
           f'<link rel="alternate" hreflang="x-default" href="{D.SITE}/en/models/{slug}">' if pair else
           f'<link rel="alternate" hreflang="zh-CN" href="{me}">\n<link rel="alternate" hreflang="x-default" href="{me}">')
    switch = (f'<a href="/{other}/models/{slug}" hreflang="{"en" if lang == "zh" else "zh-CN"}">{"English" if lang == "zh" else "中文"}</a>'
              if pair else "")
    loc, loc_alt = OG_LOCALE[lang]
    og_alt = f'\n<meta property="og:locale:alternate" content="{loc_alt}">' if pair else ""
    nav = "".join(f'<a href="{h(u)}">{n}</a>' for n, u in zip(t["nav"], nav_href))
    return f'''<!DOCTYPE html>
<html lang="{LANG_ATTR[lang]}" class="no-js" data-scrollbar="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(t["title"])}</title>
<meta name="description" content="{h(t["desc"])}">
<meta name="keywords" content="{h(t["keywords"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{me}">
{alt}
<meta property="og:type" content="website">
<meta property="og:site_name" content="AnyAIGC">
<meta property="og:locale" content="{loc}">{og_alt}
<meta property="og:url" content="{me}">
<meta property="og:title" content="{h(t["title"])}">
<meta property="og:description" content="{h(t["desc"])}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(t["brand_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{h(t["title"])}">
<meta name="twitter:description" content="{h(t["desc"])}">
<meta name="twitter:image" content="{img}">
<link rel="stylesheet" href="/assets/models/scrollbar.css?v={D.SB_VER}">
<link rel="stylesheet" href="/assets/models/pixverse.css?v={D.CSS_VER}">
{css_links}<script type="application/ld+json">
{json.dumps(graph, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<header class="pv-nav"><a class="pv-brand" href="{HOME[lang]}">AnyAIGC</a><nav>{nav}</nav><div>{switch}<a class="pv-btn" href="{h(D.REG)}">{t["cta"]}</a></div></header>
<main>
<section class="pv-hero"><div class="pv-hero-copy"><nav aria-label="breadcrumb"><ol class="pv-crumbs">{crumb_html}</ol></nav><p class="pv-eyebrow">{t["eyebrow"]}</p><h1>{h(t["h1"])}</h1><p class="pv-lead">{t["lead"]}</p><ul class="pv-facts">{facts}</ul><div class="pv-actions"><a class="pv-btn pv-btn-main" href="{h(D.REG)}">{t["cta"]}</a><a class="pv-btn pv-btn-ghost" href="#pricing">{t["price_head"]}</a></div></div><div class="pv-hero-art">{hero_media or t["hero_art"]}</div></section>
<section class="pv-section" id="capabilities"><div class="pv-intro"><p class="pv-kicker">{t["cap_kicker"]}</p><h2>{h(t["cap_h2"])}</h2><p>{h(t["cap_p"])}</p></div><div class="pv-grid pv-grid-3">{caps}</div></section>
<section class="pv-section pv-use" id="use-cases"><p class="pv-kicker">USE CASES</p><h2>{h(t["use_h2"])}</h2><div class="pv-grid pv-grid-4">{uses}</div></section>
{t["extra_sections"]}<section class="pv-section" id="pricing"><p class="pv-kicker">PRICING</p><h2>{h(t["price_h2"])}</h2><ul class="pv-billing">{billing}</ul>{price_tables}<p class="pv-note">{h(t["note"])}</p><h3>{h(t["cost_h2"])}</h3><ul class="pv-costs">{costs}</ul><div class="pv-actions"><a class="pv-btn pv-btn-main" href="{h(D.REG)}">{t["cta"]}</a><a class="pv-link" href="{h(D.PRICING)}">{t["catalog"]}</a></div></section>
<section class="pv-section" id="quickstart"><p class="pv-kicker">QUICKSTART</p><h2>{h(t["qs_h2"])}</h2><ol class="pv-steps">{steps}</ol><div class="pv-api-note"><p>{h(t["qs_note"])}</p><p>{docs}</p></div><div class="pv-code">{code}</div></section>
<section class="pv-section pv-enterprise" id="enterprise"><div class="pv-intro"><p class="pv-kicker">ENTERPRISE</p><h2>{h(t["ent_h2"])}</h2><p>{h(t["ent_p"])}</p></div><div class="pv-grid pv-grid-ent">{ent}</div><div class="pay-row pv-reveal" role="group" aria-label="{h(t["pay_label"])}"><span class="pay-label">{t["pay_label"]}</span><ul class="pay-list">{pay}</ul></div><div class="pv-actions"><a class="pv-btn pv-btn-main" href="{D.SUPPORT}">{t["sales"]}</a><a class="pv-btn pv-btn-ghost" href="{h(D.REG)}">{t["trial"]}</a></div></section>
<!-- TRUST -->
<section class="pv-section" id="trust" aria-labelledby="trust-title"><p class="pv-kicker">TRUST</p><h2 id="trust-title">{h(t["trust_h2"])}</h2><ul class="trust-list">{trust}</ul><div class="pv-actions"><a class="pv-btn pv-btn-main" href="{h(D.REG)}">{t["trust_cta"]}</a></div></section>
<!-- /TRUST -->
<section class="pv-section pv-family" id="family"><p class="pv-kicker">{t["fam_kicker"]}</p><h2>{h(t["fam_h2"])}</h2><p class="pv-note">{h(t["fam_p"])}</p><ul>{fam}</ul></section>
<section class="pv-section" id="faq"><p class="pv-kicker">FAQ</p><h2>{h(t["faq_h2"])}</h2><div class="pv-faq">{faq}</div></section>
<section class="pv-final"><h2>{h(t["final_h2"])}</h2><p>{h(t["final_p"])}</p><a class="pv-btn pv-btn-main" href="{h(D.REG)}">{t["cta"]}</a><ul class="pv-final-links">{links}</ul></section>
</main>
<footer class="pv-footer"><div class="pv-footer-inner"><div class="pv-footer-top"><div class="pv-footer-brand"><a class="pv-brand" href="{HOME[lang]}">AnyAIGC</a><p>{h(t["foot_brand"])}</p></div><div class="pv-footer-cols">{foot}</div></div><p class="pv-legal">{h(t["legal"])}</p></div></footer>
</body>
</html>
'''
