# -*- coding: utf-8 -*-
"""检查迁移页文案 scripts/switch_copy/<lang>.json 是否和英文源 en.json 对得上。
用法：python scripts/i18n/check_switch_copy.py <lang>...        例：python scripts/i18n/check_switch_copy.py ja ko
ERROR 必须为 0；WARN 由复核人判断。检查：结构（键、数组长度）、占位符、HTML 标签、<code> 内容、URL、禁用说法
（增值税、对公转账、合同、SLA、分组、大陆等）、小数逗号、品牌名大小写、汉字/假名混入、title / description 长度、未翻译的整句。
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
HTML_LANG = {'ja': 'ja', 'ko': 'ko', 'es': 'es', 'de': 'de'}
# 允许和英文相同的键路径：页面标记、数字、型号名、URL、代码里的固定词
SAME_OK = re.compile(r'^(html_lang|brand_aria|login|copy|steps\[\d+\]\[0\]|url_rows\[\d+\]\[[23]\]|url_head\[[23]\]|'
                     r'cases\[\d+\]\.(id|title)|nav\[\d+\]\[1\]|related\[\d+\]\[1\]|foot_links\[\d+\]\[1\]|keywords|'
                     r'steps\[\d+\]\[1\]|models_head\[\d+\]|carry\[\d+\]\[0\]|related\[\d+\]\[0\]|nav\[\d+\]\[0\])$')
CODE = re.compile(r'<code[^>]*>(.*?)</code>', re.S)
URL = re.compile(r'https?://[^\s"<>　]+')


def load(lang):
    return json.load(io.open(os.path.join(ROOT, 'scripts', 'switch_copy', lang + '.json'), encoding='utf-8'))


def check(lang):
    errs, warns = [], []
    pth = os.path.join(ROOT, 'scripts', 'switch_copy', lang + '.json')
    if not os.path.exists(pth):
        return [f'{lang}: 文件不存在 {pth}'], []
    try:
        en, tr = load('en'), load(lang)
    except ValueError as ex:
        return [f'{lang}: JSON 读取失败 {ex}'], []
    ea, ta = dict(hc.walk(en)), dict(hc.walk(tr))
    miss, extra = sorted(set(ea) - set(ta)), sorted(set(ta) - set(ea))
    if miss:
        errs.append(f'缺少键 {miss[:8]}（共 {len(miss)}）')
    if extra:
        errs.append(f'多出键 {extra[:8]}（共 {len(extra)}）')
    if tr.get('html_lang') != HTML_LANG[lang]:
        errs.append(f"html_lang 应为 {HTML_LANG[lang]!r}，现在是 {tr.get('html_lang')!r}")
    for p, ev in ea.items():
        tv = ta.get(p)
        if tv is None:
            continue
        if not isinstance(tv, str) or (not tv.strip() and ev.strip()):
            errs.append(f'{p}: 空值或不是字符串')
            continue
        if sorted(re.findall(r'\{[a-z]+\}', ev)) != sorted(re.findall(r'\{[a-z]+\}', tv)):
            errs.append(f'{p}: 占位符不一致 {re.findall(r"{[a-z]+}", ev)} / {re.findall(r"{[a-z]+}", tv)}')
        # cc_key 是写进代码示例的占位符（<…>），不是 HTML；它单独检查（见下面的 hello / cc_key 一段）
        if p != 'cc_key' and [re.sub(r'\s+', ' ', t) for t in hc.tags(ev)] != [re.sub(r'\s+', ' ', t) for t in hc.tags(tv)]:
            errs.append(f'{p}: HTML 标签被改动 {hc.tags(ev)[:3]} / {hc.tags(tv)[:3]}')
        if CODE.findall(ev) != CODE.findall(tv):
            errs.append(f'{p}: <code> 里的内容必须原样保留 {CODE.findall(ev)[:3]} / {CODE.findall(tv)[:3]}')
        if sorted(URL.findall(ev)) != sorted(URL.findall(tv)):
            errs.append(f'{p}: URL 被改动 {URL.findall(ev)[:2]} / {URL.findall(tv)[:2]}')
        if re.search(r'\d,\d', tv):
            errs.append(f'{p}: 出现小数逗号，一律用小数点：{tv[:60]!r}')
        if hc.BAD.search(tv) and not hc.BAD_CASE.search(tv):
            errs.append(f'{p}: 含禁用说法 {hc.BAD.search(tv).group(0)!r}')
        if hc.BAD_CASE.search(CODE.sub('', tv)):
            errs.append(f'{p}: 品牌名大小写应为 AnyAIGC')
        if lang != 'ja' and hc.HAN.search(tv):
            errs.append(f'{p}: 含汉字（只有日语页允许）：{hc.HAN.search(tv).group(0)!r}')
        if lang != 'ja' and re.search(r'[぀-ヿ]', tv):
            errs.append(f'{p}: 含假名（只有日语页允许）')
        if lang != 'ko' and re.search(r'[가-힣]', tv):
            errs.append(f'{p}: 含韩文（只有韩语页允许）')
        if tv == ev and not SAME_OK.match(p) and len(re.findall(r'[A-Za-z]{3,}', re.sub(r'<[^>]+>', ' ', ev))) >= 4:
            warns.append(f'{p}: 和英文原文完全相同（漏译？）{ev[:50]!r}')
    # 示例代码里会被放进字符串的值：不能有引号、反斜杠、换行
    for lg in [lang]:
        v = ta.get('cc_key', '')
        if not (v.startswith('<') and v.endswith('>') and 'OpenRouter' in v):
            errs.append(f'cc_key 必须是 <…OpenRouter…> 形式的占位符：{v!r}')
        if v == en.get('cc_key'):
            errs.append('cc_key 还是英文原文，要译成本语言（保留 <> 和 OpenRouter）')
    for k in ('hello', 'cc_key'):
        v = ta.get(k, '')
        if re.search(r'["\\\n]', v):
            errs.append(f'{k}: 会被写进代码示例，不能含引号、反斜杠或换行：{v!r}')
    t, d = ta.get('title', ''), ta.get('desc', '')
    wide = lang in ('ja', 'ko')
    tl = hc.width(t) if wide else len(t)
    if tl > (64 if wide else 65):
        errs.append(f'title 太长：{tl} > {64 if wide else 65}')
    lo, hi = (60, 240) if wide else (120, 160)
    dl = hc.width(d) if wide else len(d)
    if not lo <= dl <= hi:
        errs.append(f'desc 长度 {dl} 不在 {lo}–{hi}')
    if 'OpenRouter' not in t or 'AnyAIGC' not in t:
        errs.append('title 里必须同时有 OpenRouter 和 AnyAIGC')
    if 'OpenRouter' not in ta.get('h1', ''):
        errs.append('h1 里必须有 OpenRouter')
    for i, (a, b) in enumerate(tr.get('nav', [])):
        if hc.width(a) > 20:
            warns.append(f'nav[{i}] 太长（手机顶栏很窄）：{a!r}')
    for i, (a, b) in enumerate(tr.get('foot_links', [])):
        if hc.width(a) > 28:
            warns.append(f'foot_links[{i}] 太长：{a!r}')
    return errs, warns


if __name__ == '__main__':
    langs = [x for x in sys.argv[1:] if x in HTML_LANG]
    if not langs:
        raise SystemExit('用法：python scripts/i18n/check_switch_copy.py ja ko es de')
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
