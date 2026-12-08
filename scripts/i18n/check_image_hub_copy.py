# -*- coding: utf-8 -*-
"""检查图片生成 API 能力页文案 scripts/image_hub_copy/<lang>.json 是否和中文源 zh.json 对得上。
用法：python scripts/i18n/check_image_hub_copy.py <lang>...        lang 取 en ja ko es de
测试或评审草稿时可以用环境变量 IMAGE_HUB_COPY_DIR 指向别的目录（默认 scripts/image_hub_copy）。
ERROR 必须为 0；WARN 由复核人判断。

检查内容：结构（键、数组长度、details / specs / clips / models 的键完全一致）、html_lang、必须与中文相同的键（锚点、能力键、链接、型号 slug）、
英文原文不翻译的值（示例视频提示词里的英文原句）、占位符和 HTML 标签序列、非中文页的禁用说法（增值税、对公转账、合同、SLA、分组等）、
汉字或假名或谚文混入、小数逗号（西德语页数字一律用小数点）、数字对不上（WARN）、title / desc 长度、短标签过长、og 文字长度、
和中文完全相同的值（漏译）。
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
COPY_DIR = os.path.abspath(os.environ.get('IMAGE_HUB_COPY_DIR') or os.path.join(ROOT, 'scripts', 'image_hub_copy'))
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
DEC = re.compile(r'(?<![\w.,])(\d+),(\d+)(?!\d|,\d)')
# 路径里必须和中文完全相同的键
MUST_SAME = re.compile(
    r'^(nav\[\d+\]\[1\]|caps\[\d+\]\[0\]|picks\[\d+\]\[0\]|foot_cols\[\d+\]\[1\]\[\d+\]\[1\]|stat_key_b|'
    r'og\.tags\[\d+\]\.__none__)$')
# 英文原文不翻译：中文源里这些值不含汉字时，译文必须原样复制
KEEP_IF_NO_HAN = re.compile(r'^clips\.[^.]+\.prompt$|^family\.[^.]+\.name$')
SHORT = re.compile(r'^(col_\w+|role_\w+|use_label|stat_\w+|gal_all|lg_yes|lg_no|pick_more|strip_lbl|clip_source\w*|clip_cr|clip_prompt|src_label|src_from|checked_lbl)$')
SAME_OK = re.compile(r'^(html_lang|stat_key_b|family\.[^.]+\.(name|vendor)|specs\..*|clips\.[^.]+\.prompt|units\..*|details\..*|og\.title\[\d+\]|keywords)$')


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


def check(lang):
    errs, warns = [], []
    z = load(os.path.join(ROOT, 'scripts', 'image_hub_copy', 'zh.json'))
    t = load(os.path.join(COPY_DIR, lang + '.json'))
    fz, ft = flat(z), flat(t)
    if shape(z) != shape(t):
        for k in sorted(set(fz) | set(ft)):
            if (k in fz) != (k in ft):
                errs.append(f'结构：{"缺少" if k in fz else "多出"} {k}')
        if not errs:
            errs.append('结构不一致（数组长度或类型不同）')
    for k, zv in fz.items():
        if k not in ft:
            continue
        v = ft[k]
        if k == 'html_lang':
            if v != HL[lang]:
                errs.append(f'html_lang 应为 {HL[lang]}')
            continue
        if MUST_SAME.match(k) and v != zv:
            errs.append(f'{k} 必须和中文相同：{zv!r}，实际 {v!r}')
        if KEEP_IF_NO_HAN.match(k) and not HAN.search(zv) and v != zv:
            errs.append(f'{k} 是官方原文，不翻译，必须原样复制')
        if PH.findall(zv) != PH.findall(v) and sorted(PH.findall(zv)) != sorted(PH.findall(v)):
            errs.append(f'{k} 占位符不一致：{PH.findall(zv)} / {PH.findall(v)}')
        if [x for x in TAG.findall(zv)] != [x for x in TAG.findall(v)]:
            errs.append(f'{k} HTML 标签序列不一致')
        if hc.BAD.search(v):
            errs.append(f'{k} 含禁用说法：{hc.BAD.search(v).group(0)}')
        if hc.BAD_CASE.search(v):
            errs.append(f'{k} 品牌名大小写不对')
        # 文字混入
        if lang != 'ja' and lang != 'ko' and (HAN.search(v) or KANA.search(v) or HANGUL.search(v)):
            errs.append(f'{k} 混入东亚文字：{v[:40]!r}')
        if lang == 'ja' and HANGUL.search(v):
            errs.append(f'{k} 混入韩文')
        if lang == 'ko' and (KANA.search(v) or HAN.search(v)):
            errs.append(f'{k} 混入汉字或假名：{v[:40]!r}')
        if lang in ('es', 'de') and DEC.search(v):
            errs.append(f'{k} 用了小数逗号，西德语页数字统一写小数点：{DEC.search(v).group(0)}')
        if v == zv and HAN.search(zv) and not SAME_OK.match(k):
            errs.append(f'{k} 和中文完全相同（漏译）：{v[:30]!r}')
        elif v == zv and not HAN.search(zv) and len(zv) > 24 and not SAME_OK.match(k):
            warns.append(f'{k} 和中文源相同（中文源是英文原文？）：{v[:40]!r}')
        if SHORT.match(k.split('[')[0]) and len(v) > (24 if lang == 'de' else 30):
            warns.append(f'{k} 太长（{len(v)}）：{v!r}')
        zn, vn = sorted(NUM.findall(TAG.sub('', zv))), sorted(NUM.findall(TAG.sub('', v)))
        if zn != vn and not SAME_OK.match(k) and k not in ('stat_key_b',):
            warns.append(f'{k} 数字对不上：中文 {zn} / 译文 {vn}')
    # title / desc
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
    # 口径：非中文页只写自助开票，所以这里不允许出现发票以外的企业承诺；foot_brand 里常见错误单独提示
    for k in ('foot_brand', 'poc_hint'):
        if k in ft and re.search(r'invoice|factura|Rechnung|請求書|インボイス|인보이스', ft[k], re.I) is None and k == 'foot_brand':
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
