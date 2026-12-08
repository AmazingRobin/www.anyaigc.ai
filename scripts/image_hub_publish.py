# -*- coding: utf-8 -*-
"""把图片能力页的调研结果并入仓库：
  drafts/image-hub/research/<family>.json（已被 .gitignore 忽略，调研代理 + 复核代理写出）
    -> scripts/image_hub_copy/data.json（进仓库：能力、出处、引文；页面生成器只读它）
  drafts/image-hub/inventory/<group>.json（盘点仓库里各型号专题页已有的官方示例图）
    -> scripts/image_hub_copy/local_images.json（进仓库：示例图的型号、能力、来源、尺寸）

示例图只用仓库里已有的（各型号专题页展示过的官方示例，用户已同意复用）：不下载新图，不用标不出型号的图，
带第三方商标、真人肖像、版权不明（盘点的 issues 非空）的不用。
用法：PYTHONIOENCODING=utf-8 python scripts/image_hub_publish.py [--per-model N]
重复运行结果不变。
"""
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH = os.path.join(ROOT, 'drafts', 'image-hub', 'research')
INVENTORY = os.path.join(ROOT, 'drafts', 'image-hub', 'inventory')
COPY = os.path.join(ROOT, 'scripts', 'image_hub_copy')
# 盘点备注里出现这些说法的图不发布：第三方商标和品牌、合作方 / 社区作者作品（版权不属于厂商）、输入图和对比图、缩略素材、视频封面帧。
# 「AI 生成的人物」「提示词页面未给出」之类只是备注，不拦截。
BLOCK = re.compile(r'商标|logo|Logo|LOGO|品牌名|合作方|社区作者|不是[^，。；]{0,8}官方示例|输入图|输入草图|不是生成结果|不是[^，。；]{0,10}出图|缩略|封面帧|对比图|版权明显|版权不明|损坏|SPACEX|真人肖像|参照真人|第三方')
# 不收录的型号：模型广场里筛不出 wan2.7-image-pro 和 kling 图片型号（2026-12-07 浏览器验证，「去使用」会落空，待用户确认广场上的名称）；官方已退役（grok-imagine-image-quality 的请求改由 2.0 low 画质处理）、官方资料没有读到任何能力（qwen-image-max）。
DROP = {'grok-imagine-image-quality', 'qwen-image-max', 'wan2.7-image-pro', 'kling-image-3.0'}
ORDER = ['gpt', 'nano', 'seedream', 'qwen', 'grok', 'midjourney', 'muse', 'kling', 'vidu']
CAP_KEYS = ['t2i', 'i2i', 'multi_reference', 'inpaint', 'text_render', 'hires', 'multi_output', 'grounding', 'vary_upscale']
LABEL = {   # 示例图卡片上的型号名（slug -> 显示名）；slug 为空的归到系列名
    'gpt': 'GPT Image', 'nano': 'Nano Banana', 'seedream': 'Seedream', 'qwen': 'Qwen Image', 'grok': 'Grok Imagine Image',
    'midjourney': 'Midjourney', 'muse': 'Muse Image', 'kling': 'Kling Image', 'vidu': 'Vidu Q2 Image',
}


def sanitize_model(m):
    """补齐缺的能力键（按 unknown 处理），去掉 detail / strengths 里混进来的内部备注字样。"""
    for k in CAP_KEYS:
        m.setdefault('caps', {}).setdefault(k, {'state': 'unknown', 'detail': '', 'quote': '', 'source_url': ''})
        if m['caps'][k].get('state') not in ('yes', 'no', 'unknown'):
            m['caps'][k]['state'] = 'unknown'
    m.setdefault('clips', [])
    return m


def merge_data():
    fams, notes = [], []
    for key in ORDER:
        p = os.path.join(RESEARCH, key + '.json')
        if not os.path.isfile(p):
            notes.append(f'{key}: 没有调研结果')
            continue
        r = json.load(io.open(p, encoding='utf-8'))
        r['models'] = [m for m in r['models'] if m['site_slug'] not in DROP]
        if not r['models']:
            notes.append(f'{key}: 型号都不收录，整个厂商不放进页面')
            continue
        for m in r['models']:
            sanitize_model(m)
        fams.append({'key': key, 'checked_on': r['checked_on'], 'models': r['models'], 'gaps': r.get('gaps', [])})
    data = {'checked_on': max((f['checked_on'] for f in fams), default=''), 'families': fams}
    os.makedirs(COPY, exist_ok=True)
    io.open(os.path.join(COPY, 'data.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    print(f'data.json：{len(fams)} 个厂商，{sum(len(f["models"]) for f in fams)} 个型号')
    for n in notes:
        print('SKIP', n)
    return data


def merge_local(data, per_model):
    items = []
    for p in sorted(glob.glob(os.path.join(INVENTORY, '*.json'))):
        items += json.load(io.open(p, encoding='utf-8'))
    slugs = {m['site_slug'] for f in data['families'] for m in f['models']}
    out, skipped, count = [], [], {}
    seen = set()
    for x in items:
        f = x['file']
        if f in seen:
            continue
        seen.add(f)
        path = os.path.join(ROOT, f.replace('/', os.sep))
        if not os.path.isfile(path):
            skipped.append(f'{f}: 文件不存在')
            continue
        if BLOCK.search(x.get('issues', '')):
            skipped.append(f'{f}: {x["issues"][:60]}')
            continue
        if not x.get('slug') and not x.get('family'):
            continue
        slug = x.get('slug', '')
        if slug and slug not in slugs:
            slug = ''   # 型号不在本页清单里（如 Seedream 4.0），归到系列
        fam = x['family']
        k = slug or fam
        if count.get(k, 0) >= per_model:
            continue
        count[k] = count.get(k, 0) + 1
        label = next((m['name'] for ff in data['families'] for m in ff['models'] if m['site_slug'] == slug), None) or LABEL[fam]
        out.append({'family': fam, 'label': label, 'slug': slug, 'capability': x['capability'], 'caption_zh': x['caption_zh'],
                    'prompt': x.get('prompt', ''), 'file': '/' + f, 'source_page': x.get('source_page', ''),
                    'width': int(x['width']), 'height': int(x['height'])})
    io.open(os.path.join(COPY, 'local_images.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f'local_images.json：{len(out)} 张示例图（盘点 {len(items)} 条）')
    for s in skipped:
        print('SKIP', s)


def main():
    per_model = 4
    if '--per-model' in sys.argv:
        per_model = int(sys.argv[sys.argv.index('--per-model') + 1])
    data = merge_data()
    merge_local(data, per_model)


if __name__ == '__main__':
    main()
