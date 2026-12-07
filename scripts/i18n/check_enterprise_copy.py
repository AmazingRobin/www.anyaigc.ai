# -*- coding: utf-8 -*-
"""检查企业接入页文案 scripts/enterprise_copy/<lang>.json 是否和英文源 en.json 对得上。
用法：python scripts/i18n/check_enterprise_copy.py <lang>...        例：python scripts/i18n/check_enterprise_copy.py ja ko
lang 取 ja ko es de；也可以传 en：en 不和自己比，而是对 zh.json 做结构自检
（键结构、固定键、占位符、标签、<code>、长度和口径；zh.json 里的 ent_cards 等六个键和 faq 除外）。
ERROR 必须为 0；WARN 由复核人判断。

检查内容：结构（键、数组长度，缺键多键都是 ERROR）、html_lang、占位符多重集、HTML 标签序列、<code> 内容、URL、HTML 实体、
必须与英文完全相同的键（nav 链接、why 的图标和色类、STEP 序号和链接、tab id、场景图标、页脚链接、示例代码）、
禁用说法（增值税、对公转账、合同、SLA、分组、大陆等；沿用 check_home_copy.BAD，但 VAT 加了词边界，避免误伤 private / innovation 等词）、
24/7 一类英文源文没有的客服承诺、小数逗号、品牌名大小写、汉字/假名/韩文混入、title / desc 长度、og 文字长度、hello 的字符、
和英文完全相同的值（漏译）、导航和页脚栏目名过长。
测试时可以用环境变量 ENTERPRISE_COPY_DIR 指向别的目录（默认 scripts/enterprise_copy）。
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_home_copy as hc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
COPY_DIR = os.path.abspath(os.environ.get('ENTERPRISE_COPY_DIR') or os.path.join(ROOT, 'scripts', 'enterprise_copy'))
LANGS = ('ja', 'ko', 'es', 'de')
ALL = LANGS + ('en',)
WIDE = ('ja', 'ko')

# en.json 没有的键（非中文页的企业接入卡片、按钮、信任版块按钮来自 scripts/switch_copy/std.json）；en 自检时从 zh.json 里去掉
EN_LACKS = ('ent_cards', 'ent_h2', 'ent_sub', 'ent_btn1', 'ent_btn2', 'trust_cta')
PLACEHOLDERS = {'lang', 'support', 'reg', 'console', 'pricing', 'docs', 'privacy', 'terms'}

# 必须和英文完全相同的键路径
MUST_SAME = re.compile(
    r'^(nav\[\d+\]\[1\]|why\[\d+\]\[[01]\]|steps\[\d+\]\[[04]\]|tabs\[\d+\]\[0\]|scenes\.tabs\[\d+\]\[0\]|'
    r'scenes\.data\.[^.\[\]]+\[\d+\]\.icon|mmore_links\[\d+\]\[1\]|foot_cols\[\d+\]\[1\]\[\d+\]\[1\]|code|code_title)$')
# 不做「和英文相同」提示的键：页面标记和数字
SAME_OK = re.compile(r'^(html_lang|stats\[\d+\]\[[01]\])$')
# en 自检时允许为空的键：stats 的第二项（zh 里的「万」「起充」英文可以没有）
SAME_EMPTY_OK = re.compile(r'^stats\[\d+\]\[[01]\]$')

CODE = re.compile(r'<code[^>]*>(.*?)</code>', re.S)
URL = re.compile(r'https?://[^\s"<>　⟧]+')
ENTITY = re.compile(r'&[a-zA-Z]+;|&#\d+;')
PH = re.compile(r'\{[a-z]+\}')
BRAND_WORDS = re.compile(r'AnyAIGC|OpenAI|Anthropic|OpenRouter|Claude|Gemini|GPT[-\w.]*|WeChat|Alipay|USDT|Python|Text2SQL|SDK|API|URL|RAG|Tokens?|Key|Base|Agent|Pay|STEP|Code|Review|SQL|BI', re.I)

# 沿用 check_home_copy.BAD，VAT 加词边界（否则 private、innovation、Privat 都会被误判）
BAD = re.compile(hc.BAD.pattern.replace('|VAT|', r'|\bVAT\b|'), hc.BAD.flags)
# 英文源文没有的客服时间承诺（不写 24/7 客服）
SUPPORT247 = re.compile(r'24\s*/\s*7|7\s*[×xX]\s*24|24\s*時間|24時間|年中無休|24\s*시간|연중무휴|24\s*horas|24\s*Stunden|rund um die Uhr', re.I)

# 长度限制：日韩按显示宽度（假名、汉字、谚文计 2），西德英按字符数
LIM = {
    'title': {True: 64, False: 65},
    'og_title_line': {True: 32, False: 32},
    'og_tag': {True: 16, False: 22},
    'og_sub': {True: 46, False: 64},
    'nav': {True: 20, False: 22},
}
DESC = {True: (60, 240), False: (120, 160)}
INVOICE_FALLBACK = {'ja': ('請求書', 'インボイス', '領収書'), 'ko': ('인보이스', '청구서', '영수증', '세금계산서'),
                    'es': ('factura',), 'de': ('rechnung',), 'en': ('invoic',)}


def invoice_words(lang):
    if lang == 'en':
        return INVOICE_FALLBACK['en']
    try:
        sys.path.insert(0, os.path.join(ROOT, 'scripts'))
        import check_topics as ct  # noqa: WPS433
        return tuple(ct.LOCAL_KEYS[lang]['invoice'])
    except Exception:  # noqa: BLE001
        return INVOICE_FALLBACK[lang]


def load(name):
    pth = os.path.join(COPY_DIR, name + '.json')
    if not os.path.exists(pth):
        raise FileNotFoundError(pth)
    return json.load(io.open(pth, encoding='utf-8'))


def under(path, key):
    return path == key or path.startswith(key + '.') or path.startswith(key + '[')


def norm_tags(s):
    return [re.sub(r'\s+', ' ', t) for t in hc.tags(s)]


def visible_latin(s):
    s = CODE.sub(' ', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = PH.sub(' ', s)
    s = BRAND_WORDS.sub(' ', s)
    return re.findall(r'[A-Za-z]{3,}', s)


def check(lang):
    errs, warns = [], []
    en_mode = lang == 'en'
    wide = lang in WIDE
    W = hc.width if wide else len
    try:
        src = load('zh' if en_mode else 'en')
    except FileNotFoundError as ex:
        return [f'{lang}: 源文不存在 {ex}'], []
    try:
        tr = load(lang)
    except FileNotFoundError as ex:
        return [f'{lang}: 文件不存在 {ex}'], []
    except ValueError as ex:
        return [f'{lang}: JSON 读取失败 {ex}'], []

    ea, ta = dict(hc.walk(src)), dict(hc.walk(tr))
    if en_mode:  # zh.json 比 en.json 多的六个键；faq 内容不同，只检查它自己
        ea = {p: v for p, v in ea.items() if not any(under(p, k) for k in EN_LACKS) and not under(p, 'faq')}
        ta_cmp = {p: v for p, v in ta.items() if not under(p, 'faq')}
    else:
        ta_cmp = ta
    miss, extra = sorted(set(ea) - set(ta_cmp)), sorted(set(ta_cmp) - set(ea))
    if miss:
        errs.append(f'缺少键 {miss[:8]}（共 {len(miss)}）')
    if extra:
        errs.append(f'多出键 {extra[:8]}（共 {len(extra)}）')
    if en_mode:
        faq = tr.get('faq')
        if not isinstance(faq, list) or not faq:
            errs.append('faq 必须是非空数组')
        else:
            for i, it in enumerate(faq):
                if not (isinstance(it, list) and len(it) == 2 and all(isinstance(x, str) and x.strip() for x in it)):
                    errs.append(f'faq[{i}] 必须是 [问题, 回答] 两个非空字符串')

    if tr.get('html_lang') != lang:
        errs.append(f"html_lang 应为 {lang!r}，现在是 {tr.get('html_lang')!r}")

    # ---- 逐值检查：只看译文自身 ----
    for p, tv in ta.items():
        if not isinstance(tv, str):
            errs.append(f'{p}: 值必须是字符串，现在是 {type(tv).__name__}')
            continue
        if re.search(r'\d,\d', tv):
            errs.append(f'{p}: 出现小数逗号，一律用小数点：{tv[:60]!r}')
        m = BAD.search(tv)
        if m:
            errs.append(f'{p}: 含禁用说法 {m.group(0)!r}：{tv[:50]!r}')
        if p != 'code' and hc.BAD_CASE.search(CODE.sub('', tv)):  # code 里的 ANYAIGC_API_KEY 是环境变量名
            errs.append(f'{p}: 品牌名大小写应为 AnyAIGC')
        if lang != 'ja' and hc.HAN.search(tv):
            errs.append(f'{p}: 含汉字（只有日语页允许）：{hc.HAN.search(tv).group(0)!r}')
        if lang != 'ja' and re.search(r'[぀-ヿ]', tv):
            errs.append(f'{p}: 含假名（只有日语页允许）')
        if lang != 'ko' and re.search(r'[가-힣]', tv):
            errs.append(f'{p}: 含韩文（只有韩语页允许）')
        bad_ph = sorted(set(x[1:-1] for x in PH.findall(tv)) - PLACEHOLDERS)
        if bad_ph:
            errs.append(f'{p}: 未知占位符 {bad_ph}')
        m247 = SUPPORT247.search(tv)
        if m247:
            ev = ea.get(p)
            if p.startswith('scenes.'):  # 场景里写「机器人全天响应」不是 AnyAIGC 的客服承诺，只提醒
                if not (isinstance(ev, str) and SUPPORT247.search(ev)):
                    warns.append(f'{p}: 出现 {m247.group(0)!r}，确认说的是业务场景而不是 AnyAIGC 客服：{tv[:40]!r}')
            elif not (isinstance(ev, str) and SUPPORT247.search(ev)):
                errs.append(f'{p}: 不写 24/7 客服，英文源文也没有这类承诺 {m247.group(0)!r}')

    # ---- 和源文对比 ----
    for p, ev in ea.items():
        tv = ta.get(p)
        if not isinstance(ev, str) or not isinstance(tv, str):
            continue
        if en_mode:
            # 源是中文：en 的措辞、数字写法（"万" 对 ""）、行内加粗本来就可以不同，
            # 只比对「必须相同」的键、占位符、<code> 和 URL；标签差异给 WARN
            if MUST_SAME.match(p):
                if tv != ev:
                    errs.append(f'{p}: 必须与 zh 完全相同 {ev[:50]!r} / {tv[:50]!r}')
                continue
            if not tv.strip() and not SAME_EMPTY_OK.match(p):
                errs.append(f'{p}: 空值')
            if sorted(PH.findall(ev)) != sorted(PH.findall(tv)):
                errs.append(f'{p}: 占位符与 zh 不一致 {PH.findall(ev)} / {PH.findall(tv)}')
            if CODE.findall(ev) != CODE.findall(tv):
                errs.append(f'{p}: <code> 里的内容与 zh 不一致 {CODE.findall(ev)[:3]} / {CODE.findall(tv)[:3]}')
            if sorted(URL.findall(ev)) != sorted(URL.findall(tv)):
                errs.append(f'{p}: URL 与 zh 不一致 {URL.findall(ev)[:2]} / {URL.findall(tv)[:2]}')
            if norm_tags(ev) != norm_tags(tv):
                warns.append(f'{p}: HTML 标签与 zh 不同（en 可以不同，确认是有意的）{hc.tags(ev)[:3]} / {hc.tags(tv)[:3]}')
            continue
        if not ev.strip():
            if tv.strip():
                errs.append(f'{p}: 源文是空的，这里也必须留空：{tv[:40]!r}')
            continue
        if not tv.strip():
            errs.append(f'{p}: 空值')
            continue
        if MUST_SAME.match(p):
            if tv != ev:
                errs.append(f'{p}: 必须与{"zh" if en_mode else "英文"}完全相同 {ev[:50]!r} / {tv[:50]!r}')
            continue
        if sorted(PH.findall(ev)) != sorted(PH.findall(tv)):
            errs.append(f'{p}: 占位符不一致 {PH.findall(ev)} / {PH.findall(tv)}')
        if norm_tags(ev) != norm_tags(tv):
            errs.append(f'{p}: HTML 标签被改动 {hc.tags(ev)[:3]} / {hc.tags(tv)[:3]}')
        if CODE.findall(ev) != CODE.findall(tv):
            errs.append(f'{p}: <code> 里的内容必须原样保留 {CODE.findall(ev)[:3]} / {CODE.findall(tv)[:3]}')
        if sorted(URL.findall(ev)) != sorted(URL.findall(tv)):
            errs.append(f'{p}: URL 被改动 {URL.findall(ev)[:2]} / {URL.findall(tv)[:2]}')
        if sorted(ENTITY.findall(ev)) != sorted(ENTITY.findall(tv)):
            errs.append(f'{p}: HTML 实体被改动 {ENTITY.findall(ev)[:3]} / {ENTITY.findall(tv)[:3]}')
        if p == 'gv.t' and 'AnyAIGC' in ev and 'AnyAIGC' not in tv:
            errs.append(f'{p}: 必须保留 AnyAIGC 字样：{tv[:50]!r}')
        if not en_mode:
            if tv == ev and not SAME_OK.match(p) and visible_latin(ev):
                warns.append(f'{p}: 和英文原文完全相同（漏译？）{ev[:50]!r}')
            elif p != 'gv.t' and CODE.sub('', ev).count('AnyAIGC') > CODE.sub('', tv).count('AnyAIGC'):
                warns.append(f'{p}: 英文里的 AnyAIGC 字样在译文里少了：{tv[:50]!r}')

    # ---- 示例代码字符串 ----
    hv = ta.get('hello')
    if isinstance(hv, str):
        if not hv.strip():
            errs.append('hello 不能为空')
        if re.search(r'["\\\n\r]', hv):
            errs.append(f'hello: 会被写进代码示例，不能含引号、反斜杠或换行：{hv!r}')

    # ---- title / desc ----
    t, d = ta.get('title', ''), ta.get('desc', '')
    if isinstance(t, str) and isinstance(d, str):
        tl = W(t)
        if tl > LIM['title'][wide]:
            errs.append(f'title 太长：{tl} > {LIM["title"][wide]}')
        if 'AnyAIGC' not in t:
            errs.append('title 里必须有 AnyAIGC')
        lo, hi = DESC[wide]
        dl = W(d)
        if not lo <= dl <= hi:
            errs.append(f'desc 长度 {dl} 不在 {lo}–{hi}')
        if not any(w.lower() in d.lower() for w in invoice_words(lang)):
            errs.append(f'desc 没有提到自助开票（应含 {" / ".join(invoice_words(lang))}）')

    # ---- 分享图文字 ----
    og = tr.get('og')
    if isinstance(og, dict):
        for i, line in enumerate(og.get('title') or []):
            if isinstance(line, str) and W(line) > LIM['og_title_line'][wide]:
                errs.append(f'og.title[{i}] 太长：{W(line)} > {LIM["og_title_line"][wide]}：{line!r}')
        for i, tag in enumerate(og.get('tags') or []):
            if isinstance(tag, str) and W(tag) > LIM['og_tag'][wide]:
                errs.append(f'og.tags[{i}] 太长：{W(tag)} > {LIM["og_tag"][wide]}：{tag!r}')
        sub = og.get('sub')
        if isinstance(sub, str) and W(sub) > LIM['og_sub'][wide]:
            errs.append(f'og.sub 太长：{W(sub)} > {LIM["og_sub"][wide]}：{sub!r}')

    # ---- 导航和页脚栏目名（手机上很窄）----
    for i, pair in enumerate(tr.get('nav') or []):
        if isinstance(pair, list) and pair and isinstance(pair[0], str) and W(pair[0]) > LIM['nav'][wide]:
            warns.append(f'nav[{i}][0] 太长（手机顶栏很窄）：{pair[0]!r}')
    for i, col in enumerate(tr.get('foot_cols') or []):
        if isinstance(col, list) and col and isinstance(col[0], str) and W(col[0]) > LIM['nav'][wide]:
            warns.append(f'foot_cols[{i}][0] 太长：{col[0]!r}')
    return errs, warns


if __name__ == '__main__':
    langs = sys.argv[1:]
    if not langs or any(x not in ALL for x in langs):
        raise SystemExit('用法：python scripts/i18n/check_enterprise_copy.py ja ko es de   （en 只做结构自检）')
    bad = 0
    for lang in langs:
        e, w = check(lang)
        for x in e:
            print('ERROR', f'[{lang}]', x)
        for x in w:
            print('WARN ', f'[{lang}]', x)
        print(f'[{lang}] {len(e)} 个错误，{len(w)} 个警告')
        bad += len(e)
    sys.exit(1 if bad else 0)
