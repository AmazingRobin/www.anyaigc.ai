# -*- coding: utf-8 -*-
"""对话大模型 API 能力页（/<lang>/chat-api）的翻译分块工具：把中文源 scripts/chat_hub_copy/zh.json 拆成几块让多个译者并行翻，译完再合并。

用法（都在仓库根目录运行，PYTHONIOENCODING=utf-8）：
  python scripts/i18n/chat_hub_split.py split                 生成 drafts/chat-hub/i18n/parts/*.zh.json 和 map.json（改了 zh.json 后重跑，会覆盖）
  python scripts/i18n/chat_hub_split.py check <lang> [part]   检查某个语言的译文块（缺省检查全部块）：结构一致 + check_chat_hub_copy.check_values 的逐键规则
  python scripts/i18n/chat_hub_split.py merge <lang> [--force]  合并成 scripts/chat_hub_copy/<lang>.json；文件已存在时要 --force（复核人改过的文件别覆盖）
  python scripts/i18n/chat_hub_split.py facts <lang>          列出译文里丢了的数字和英文词（型号名、产品名、术语），给复核人逐条看

块（译者写 drafts/chat-hub/i18n/<lang>/<块名>.json，结构和 parts/<块名>.zh.json 完全一致）：
  static    页面说明文字：标题、导航、说明、FAQ、接口说明、选型卡片、列标题、折扣文案……（和图片页中文完全相同的 37 个键直接复用图片页已复核的译文，不在这一块里）
  models-a  型号卡片（发布说明、相比上一版、特点、场景）前半
  models-b  型号卡片后半
  texts     能力补充说明（details）和规格（specs）的去重文本：键是 d001…、s01…，同一句话只翻一次，合并时按 map.json 还原到每个「型号|能力」
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_chat_hub_copy as cc  # noqa: E402

ROOT = cc.ROOT
COPY = os.path.join(ROOT, 'scripts', 'chat_hub_copy')
IMG = os.path.join(ROOT, 'scripts', 'image_hub_copy')
WORK = os.path.join(ROOT, 'drafts', 'chat-hub', 'i18n')
PARTS = os.path.join(WORK, 'parts')
PART_NAMES = ('static', 'models-a', 'models-b', 'texts')
BIG = ('models', 'details', 'specs')


def rd(p):
    with io.open(p, encoding='utf-8') as f:
        return json.load(f)


def wr(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(o, ensure_ascii=False, indent=1) + '\n')


def reuse_keys(z):
    """和图片页中文源完全相同的静态键：直接取图片页已复核的译文。"""
    iz = rd(os.path.join(IMG, 'zh.json'))
    # cap_h2_suffix 拼在每个能力名后面组成 H2，图片页的能力名和对话页不同，必须让译者重新定
    return [k for k in z if k not in BIG and k != 'cap_h2_suffix' and k in iz and iz[k] == z[k]]


def split():
    z = rd(os.path.join(COPY, 'zh.json'))
    reuse = reuse_keys(z)
    static = {k: v for k, v in z.items() if k not in BIG and k not in reuse}
    # models 按字数对半分（保持原顺序，同一个厂商尽量在同一块）
    slugs = list(z['models'])
    sizes = [len(json.dumps(z['models'][s], ensure_ascii=False)) for s in slugs]
    half, acc, cut = sum(sizes) / 2, 0, len(slugs)
    for i, n in enumerate(sizes):
        acc += n
        if acc >= half:
            cut = i + 1
            break
    a, b = slugs[:cut], slugs[cut:]
    # details / specs 去重
    d_ids, dmap, dtexts = {}, {}, {}
    for key, v in z['details'].items():
        if v not in d_ids:
            d_ids[v] = f'd{len(d_ids) + 1:03d}'
            dtexts[d_ids[v]] = v
        dmap[key] = d_ids[v]
    s_ids, smap, stexts = {}, {}, {}
    for slug, sub in z['specs'].items():
        smap[slug] = {}
        for f, v in sub.items():
            if v not in s_ids:
                s_ids[v] = f's{len(s_ids) + 1:02d}'
                stexts[s_ids[v]] = v
            smap[slug][f] = s_ids[v]
    wr(os.path.join(PARTS, 'static.zh.json'), static)
    wr(os.path.join(PARTS, 'models-a.zh.json'), {'models': {s: z['models'][s] for s in a}})
    wr(os.path.join(PARTS, 'models-b.zh.json'), {'models': {s: z['models'][s] for s in b}})
    wr(os.path.join(PARTS, 'texts.zh.json'), {'details': dtexts, 'specs': stexts})
    wr(os.path.join(PARTS, 'map.json'), {'reuse': reuse, 'models_a': a, 'models_b': b, 'details': dmap, 'specs': smap})
    print(f'static {len(static)} 个键（另有 {len(reuse)} 个键复用图片页译文）；models-a {len(a)} 个型号、models-b {len(b)} 个型号；'
          f'texts：details {len(dtexts)} 条（原 {len(dmap)} 个键）、specs {len(stexts)} 条')


def part_flat(part, tree):
    return cc.flat(tree)


def check_part(lang, part):
    zp = os.path.join(PARTS, part + '.zh.json')
    tp = os.path.join(WORK, lang, part + '.json')
    errs, warns = [], []
    if not os.path.isfile(tp):
        return [f'文件不存在：{os.path.relpath(tp, ROOT)}'], []
    z, t = rd(zp), rd(tp)
    if cc.shape(z) != cc.shape(t):
        fz, ft = cc.flat(z), cc.flat(t)
        for k in sorted(set(fz) | set(ft)):
            if (k in fz) != (k in ft):
                errs.append(f'结构：{"缺少" if k in fz else "多出"} {k}')
        if not errs:
            errs.append('结构不一致（数组长度或类型不同）')
    cc.check_values(lang, cc.flat(z), cc.flat(t), errs, warns)
    return errs, warns


def merge(lang, force=False):
    out_p = os.path.join(COPY, lang + '.json')
    if os.path.isfile(out_p) and not force:
        sys.exit(f'{out_p} 已存在（可能已被复核人改过）；确定要用译文块覆盖它就加 --force')
    z = rd(os.path.join(COPY, 'zh.json'))
    mp = rd(os.path.join(PARTS, 'map.json'))
    got = {}
    for part in PART_NAMES:
        errs, _ = check_part(lang, part)
        if errs:
            sys.exit(f'[{lang}] {part} 块有 {len(errs)} 个错误，先改完再合并：\n  ' + '\n  '.join(errs[:10]))
        got[part] = rd(os.path.join(WORK, lang, part + '.json'))
    img = rd(os.path.join(IMG, lang + '.json'))
    models = {}
    models.update(got['models-a']['models'])
    models.update(got['models-b']['models'])
    out = {}
    for k in z:
        if k == 'models':
            out[k] = {s: models[s] for s in z['models']}
        elif k == 'details':
            out[k] = {key: got['texts']['details'][i] for key, i in mp['details'].items()}
        elif k == 'specs':
            out[k] = {slug: {f: got['texts']['specs'][i] for f, i in sub.items()} for slug, sub in mp['specs'].items()}
        elif k in mp['reuse']:
            out[k] = img[k]
        else:
            out[k] = got['static'][k]
    wr(out_p, out)
    print(f'已合并 -> {os.path.relpath(out_p, ROOT)}')


ASCII_TOK = None


def facts(lang):
    import re
    z = cc.flat(rd(os.path.join(COPY, 'zh.json')))
    t = cc.flat(rd(os.path.join(COPY, lang + '.json')))
    tok = re.compile(r'[A-Za-z][A-Za-z0-9._\-/]*')
    thou = re.compile(r'(?<=\d)[,.](?=\d{3}(?!\d))')
    n_out = 0
    for k, zv in z.items():
        v = t.get(k)
        if v is None or k.startswith(('hero_code',)):
            continue
        zt = {x.rstrip('.-_/') for x in tok.findall(re.sub(r'<[^>]+>', ' ', zv))}
        miss = sorted(x for x in zt if len(x) > 1 and x.lower() not in v.lower() and x.lower().rstrip('s') not in v.lower())
        zn = sorted(set(cc.NUM.findall(thou.sub('', re.sub(r'<[^>]+>', '', zv)))))
        vn = set(cc.NUM.findall(thou.sub('', re.sub(r'<[^>]+>', '', v))))
        nm = [x for x in zn if x not in vn] if not re.search(r'[万亿]|百万|\d{4}[.\-]\d{1,2}[.\-]\d{1,2}|月|日', zv) else []
        if miss or nm:
            n_out += 1
            print(f'{k}\n   中文：{zv[:110]}\n   译文：{v[:110]}\n   缺英文词：{miss}  缺数字：{nm}')
    print(f'\n共 {n_out} 个键有差异（译文里丢了中文里的英文词或数字；日期、百万/万 的写法差异已跳过，仍要人看一眼）')


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('split', 'check', 'merge', 'facts'):
        print(__doc__)
        sys.exit(2)
    if a[0] == 'split':
        split()
        return
    lang = a[1] if len(a) > 1 else ''
    if lang not in cc.LANGS:
        sys.exit('lang 必须是 ' + ' '.join(cc.LANGS))
    if a[0] == 'check':
        bad = 0
        for part in ([a[2]] if len(a) > 2 and not a[2].startswith('--') else PART_NAMES):
            errs, warns = check_part(lang, part)
            for e in errs:
                print(f'ERROR [{lang}/{part}] {e}')
            for w in warns:
                print(f'WARN  [{lang}/{part}] {w}')
            print(f'[{lang}/{part}] {len(errs)} 个错误，{len(warns)} 个警告')
            bad += len(errs)
        sys.exit(1 if bad else 0)
    if a[0] == 'merge':
        merge(lang, '--force' in a)
    if a[0] == 'facts':
        facts(lang)


if __name__ == '__main__':
    main()
