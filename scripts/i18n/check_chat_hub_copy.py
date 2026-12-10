# -*- coding: utf-8 -*-
"""检查对话大模型 API 能力页文案 scripts/chat_hub_copy/<lang>.json 是否和中文源 zh.json 对得上。
用法：python scripts/i18n/check_chat_hub_copy.py <lang>...        lang 取 en ja ko es de
测试或评审草稿时可以用环境变量 CHAT_HUB_COPY_DIR 指向别的目录（默认 scripts/chat_hub_copy）。
ERROR 必须为 0；WARN 由复核人判断。

检查内容：结构（键、数组长度、models / details / specs 的键完全一致）、html_lang、必须与中文相同的键（锚点、能力键、接口路径、链接）、
占位符和 HTML 标签序列、非中文页的禁用说法（增值税、对公转账、合同、SLA、分组等）、汉字或假名或谚文混入、小数逗号（西德语页数字一律用小数点）、
数字对不上（WARN）、title / desc 长度、短标签过长、og 文字长度、和中文完全相同的值（漏译）、
折扣文案里的 {n} 在非中文页是百分比（必须带 %）、示例代码骨架和中文一致。
chat_hub_split.py 的分块自检也复用本文件的 check_values。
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
COPY_DIR = os.path.abspath(os.environ.get('CHAT_HUB_COPY_DIR') or os.path.join(ROOT, 'scripts', 'chat_hub_copy'))
LANGS = ('en', 'ja', 'ko', 'es', 'de')
HL = {'en': 'en', 'ja': 'ja', 'ko': 'ko', 'es': 'es', 'de': 'de'}
TITLE_MAX = {'en': 65, 'ja': 64, 'ko': 64, 'es': 65, 'de': 65}
DESC_RANGE = {'en': (120, 160), 'ja': (60, 240), 'ko': (60, 240), 'es': (120, 160), 'de': (120, 160)}
WIDE = ('ja', 'ko')
HAN = re.compile(r'[一-鿿]')
KANA = re.compile(r'[぀-ヿ]')
HANGUL = re.compile(r'[가-힯]')
PH = re.compile(r'\{[a-z]+\}')
TAG = re.compile(r'<[^>]+>')
NUM = re.compile(r'(?<![\w.])\d+(?:\.\d+)?')
THOU = re.compile(r'(?<=\d)[,.](?=\d{3}(?!\d))')   # 千分位（131,072 / 131.072）比较数字前先去掉
DEC = re.compile(r'(?<![\w.,])(\d+),(\d+)(?!\d|,\d)')
GROUP = re.compile(r'\bgroups?\b', re.I)   # check_guides.py 对所有语言页的可见文字都拦英文 group
PCT_KEYS = re.compile(r'^(disc_fmt|official_promo|official_promo_nodate)$')   # {n} 在非中文页是百分比
# 路径里必须和中文完全相同的键
MUST_SAME = re.compile(
    r'^(nav\[\d+\]\[1\]|caps\[\d+\]\[0\]|picks\[\d+\]\[0\]|foot_cols\[\d+\]\[1\]\[\d+\]\[1\]|stat_key_b)$')
EP_PATH = re.compile(r'^endpoints\[\d+\]\[0\]$')   # 接口路径：中文里的 <型号> 在译文里写成 <model> 一类，其余必须逐字相同
# 英文原文不翻译：中文源里这些值不含汉字时，译文必须原样复制
KEEP_IF_NO_HAN = re.compile(r'^family\.[^.]+\.name$')
SHORT = re.compile(r'^(col_\w+|role_\w+|use_label|stat_\w+|lg_yes|lg_no|pick_more|strip_lbl|src_label|src_from|checked_lbl|gen_\w+|official_\w+|disc_\w+)$')
SAME_OK = re.compile(r'^(html_lang|stat_key_b|family\.[^.]+\.(name|vendor)|og\.title\[\d+\]|keywords|official_none|disc_none|hero_code_title|endpoints\[\d+\]\[0\]|'
                     r'crumb_here|specs\..*|texts\..*)$')
CODE_STR = re.compile(r'"content": "[^"]*"')


def load(path):
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def flat(o, p=''):
    """路径 -> 字符串值；数组用 [i]，字典用 .key。"""
    out = {}
    if isinstance(o, str):
        out[p] = o
    elif isinstance(o, list):
        for i, x in enumerate(o):
            out.update(flat(x, f'{p}[{i}]'))
    elif isinstance(o, dict):
        for k, v in o.items():
            out.update(flat(v, f'{p}.{k}' if p else k))
    return out


def shape(o):
    if isinstance(o, dict):
        return {k: shape(v) for k, v in o.items()}
    if isinstance(o, list):
        return [shape(x) for x in o]
    return 's'


def width(s):
    return hc.width(s)


def check_values(lang, fz, ft, errs, warns):
    """逐键检查：fz（中文）和 ft（译文）里都有的键。分块自检和整份自检共用。"""
    for k, zv in fz.items():
        if k not in ft:
            continue
        v = ft[k]
        if k == 'html_lang':
            if v != HL[lang]:
                errs.append(f'html_lang 应为 {HL[lang]}')
            continue
        if EP_PATH.match(k):
            if re.sub(r'<[^>]*>', '<>', v) != re.sub(r'<[^>]*>', '<>', zv):
                errs.append(f'{k} 接口路径除了尖括号里的占位词必须和中文相同：{zv!r}，实际 {v!r}')
            elif HAN.search(v) or KANA.search(v) or HANGUL.search(v):
                errs.append(f'{k} 尖括号里的占位词要翻译成目标语言（例如 <model>）：{v!r}')
            continue
        if MUST_SAME.match(k) and v != zv:
            errs.append(f'{k} 必须和中文相同：{zv!r}，实际 {v!r}')
        if KEEP_IF_NO_HAN.match(k) and not HAN.search(zv) and v != zv:
            errs.append(f'{k} 是产品名，不翻译，必须原样复制')
        if PH.findall(zv) != PH.findall(v) and sorted(PH.findall(zv)) != sorted(PH.findall(v)):
            errs.append(f'{k} 占位符不一致：{PH.findall(zv)} / {PH.findall(v)}')
        if [x for x in TAG.findall(zv)] != [x for x in TAG.findall(v)]:
            errs.append(f'{k} HTML 标签序列不一致')
        if hc.BAD.search(v):
            errs.append(f'{k} 含禁用说法：{hc.BAD.search(v).group(0)}')
        # 环境变量名 ANYAIGC_API_KEY（示例代码里）是代码，不受品牌名大小写限制
        if hc.BAD_CASE.search(re.sub(r'ANYAIGC_API_KEY', '', v)):
            errs.append(f'{k} 品牌名大小写不对')
        if GROUP.search(v):
            errs.append(f'{k} 含 group（页面不能出现令牌分组信息，check_guides 会拦）：{GROUP.search(v).group(0)}')
        if lang != 'ja' and lang != 'ko' and (HAN.search(v) or KANA.search(v) or HANGUL.search(v)):
            errs.append(f'{k} 混入东亚文字：{v[:40]!r}')
        if lang == 'ja' and HANGUL.search(v):
            errs.append(f'{k} 混入韩文')
        if lang == 'ko' and (KANA.search(v) or HAN.search(v)):
            errs.append(f'{k} 混入汉字或假名：{v[:40]!r}')
        if lang in ('es', 'de') and DEC.search(v):
            errs.append(f'{k} 用了小数逗号，西德语页数字统一写小数点：{DEC.search(v).group(0)}')
        if PCT_KEYS.match(k) and '%' not in v:
            errs.append(f'{k} 在非中文页要写成百分比（{{n}} 是节省或优惠的百分比，例如 50% off），缺少 %：{v!r}')
        if k == 'hero_code':
            if '⟦deepseek-v4.1-flash⟧' not in v:
                errs.append('hero_code 必须保留 ⟦deepseek-v4.1-flash⟧ 标记')
            if CODE_STR.sub('"content": ""', v) != CODE_STR.sub('"content": ""', zv):
                errs.append('hero_code 除了 messages 里的提示词（content），其余代码必须和中文完全相同')
            continue
        if v == zv and HAN.search(zv) and not SAME_OK.match(k):
            errs.append(f'{k} 和中文完全相同（漏译）：{v[:30]!r}')
        elif v == zv and not HAN.search(zv) and len(zv) > 24 and not SAME_OK.match(k):
            warns.append(f'{k} 和中文源相同（中文源是英文原文？）：{v[:40]!r}')
        lim_s = (40 if lang == 'de' else 38) if k in ('col_official', 'col_ai_price') else (24 if lang == 'de' else 30)   # 价格表的两个长列标题放宽
        if SHORT.match(k.split('[')[0]) and len(v) > lim_s:
            warns.append(f'{k} 太长（{len(v)}）：{v!r}')
        zn, vn = sorted(NUM.findall(THOU.sub('', TAG.sub('', zv)))), sorted(NUM.findall(THOU.sub('', TAG.sub('', v))))
        if zn != vn and not SAME_OK.match(k) and k not in ('stat_key_b',) and not re.search(r'[万亿]|百万', zv):
            warns.append(f'{k} 数字对不上：中文 {zn} / 译文 {vn}')


def check(lang):
    errs, warns = [], []
    z = load(os.path.join(ROOT, 'scripts', 'chat_hub_copy', 'zh.json'))
    t = load(os.path.join(COPY_DIR, lang + '.json'))
    fz, ft = flat(z), flat(t)
    if shape(z) != shape(t):
        for k in sorted(set(fz) | set(ft)):
            if (k in fz) != (k in ft):
                errs.append(f'结构：{"缺少" if k in fz else "多出"} {k}')
        if not errs:
            errs.append('结构不一致（数组长度或类型不同）')
    check_values(lang, fz, ft, errs, warns)
    if 'title' in ft:
        w = width(ft['title']) if lang in WIDE else len(ft['title'])
        if w > TITLE_MAX[lang]:
            warns.append(f'title 宽度 {w}，建议 ≤ {TITLE_MAX[lang]}')
        if 'AnyAIGC' not in ft['title']:
            errs.append('title 要含 AnyAIGC')
    if 'desc' in ft:
        lo, hi = DESC_RANGE[lang]
        w = width(ft['desc']) if lang in WIDE else len(ft['desc'])
        if not lo <= w <= hi:
            warns.append(f'desc 宽度 {w}，建议 {lo}–{hi}')
    for i, line in enumerate((t.get('og') or {}).get('title', [])):
        if len(line) > (26 if lang in WIDE else 34):
            warns.append(f'og.title[{i}] 太长（{len(line)}），分享图会自动缩字号：{line!r}')
    if len((t.get('og') or {}).get('sub', '')) > 70:
        warns.append('og.sub 太长')
    # 总表列标题（caps[i][1]）要很短，不然撑破表头
    lim = {'en': 20, 'de': 22, 'es': 22, 'ja': 20, 'ko': 20}[lang]
    for i, c in enumerate(t.get('caps', [])):
        if len(c) > 1 and width(c[1]) > lim:
            warns.append(f'caps[{i}][1] 总表列标题太长（宽度 {width(c[1])}，建议 ≤ {lim}）：{c[1]!r}')
    if 'foot_brand' in ft and re.search(r'invoice|factura|Rechnung|請求書|インボイス|인보이스', ft['foot_brand'], re.I) is None:
        warns.append('foot_brand 没提「自助开票」，核对是否和企业页口径一致')
    return errs, warns


def main():
    langs = sys.argv[1:] or list(LANGS)
    bad = 0
    for lang in langs:
        if lang not in LANGS:
            print('lang 必须是', LANGS)
            sys.exit(2)
        if not os.path.isfile(os.path.join(COPY_DIR, lang + '.json')):
            print(f'[{lang}] 文件不存在：{COPY_DIR}')
            bad += 1
            continue
        errs, warns = check(lang)
        for e in errs:
            print(f'ERROR [{lang}] {e}')
        for w in warns:
            print(f'WARN  [{lang}] {w}')
        print(f'[{lang}] {len(errs)} 个错误，{len(warns)} 个警告')
        bad += len(errs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
