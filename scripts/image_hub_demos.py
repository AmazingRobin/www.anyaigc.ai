# -*- coding: utf-8 -*-
"""图片能力页「过程演示」素材：各厂商官网上的前后对比 / 多轮编辑 / 透明素材 / 图层拆分动图。

官网原件多是 8 到 190 MB 的 GIF，不能直接引用，也不能让访客的浏览器去拉。这里把原件（drafts/image-hub/anim/raw/，被 .gitignore 忽略）
转成 720 宽以内的 H.264 循环视频（不带声音）和一张封面 webp，放进 assets/models/image-hub/，再写出 scripts/image_hub_copy/demos.json。
非中国厂商的素材（Grok、Muse）一律下载后放在站内（用户 2026-12-08 要求）；Seedream 的原件太大，同样转码后放站内。
OpenAI 的动图复用 assets/models/gpt-image/ 里已有的 mp4。

用法：python scripts/image_hub_demos.py      （重复运行结果不变，已转好的文件不会重做）
原件来源（2026-12-08 在浏览器里逐个看过画面）：
  Seedream 5.5   https://seed.bytedance.com/zh/seedream5_5（「多轮编辑，始终如一」「透明素材，一步生成」）
  Seedream 5.0 Pro   https://seed.bytedance.com/zh/seedream5_0_pro（「交互式精准编辑」）
  GPT Image 2.6   https://openai.com/index/introducing-images-2-6/
  Grok Imagine Image 2.0   https://x.ai/news/grok-imagine-image-2（media.x.ai 的官方介绍视频，截取编辑演示的一段）
  Muse Image   https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/（Flipbook Animation、前后对比图）
没有找到类似动图的：Nano Banana（DeepMind 和 Google 博客页只有宣传视频）、Qwen Image、Midjourney 文档里的动图是视频动效、可灵和 Vidu 文档页没有。
"""
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'drafts', 'image-hub', 'anim', 'raw')
OUT = os.path.join(ROOT, 'assets', 'models', 'image-hub')
DEST = os.path.join(ROOT, 'scripts', 'image_hub_copy', 'demos.json')
SD55 = 'https://seed.bytedance.com/zh/seedream5_5'
SDPRO = 'https://seed.bytedance.com/zh/seedream5_0_pro'
OAI = 'https://openai.com/index/introducing-images-2-6/'
GROK = 'https://x.ai/news/grok-imagine-image-2'
MUSE = 'https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/'

# id（也是文案 clips 里的键）、family、slug（页面里标明的型号，标不出的为空）、label、原件、来源页、截取区间
ITEMS = [
    ('sd55-edit-room', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-e01c-82a14c50.gif', SD55, None),
    ('sd55-edit-dream', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-e02c-81f62174.gif', SD55, None),
    ('sd55-edit-still', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-e04c-11c52018.gif', SD55, None),
    ('sd55-edit-portrait', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-e05c-3b26ab45.gif', SD55, None),
    ('sd55-edit-vase', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-e06c-1d0fd793.gif', SD55, None),
    ('sd55-alpha-runner', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-r01zc-f71df658.gif', SD55, None),
    ('sd55-alpha-stickers', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-r02zc-0e366699.gif', SD55, None),
    ('sd55-alpha-flamingo', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-r03zc-34532bd0.gif', SD55, None),
    ('sd55-alpha-characters', 'seedream', 'seedream-5.5', 'Seedream 5.5', 'sd55-r05zc-d14ae933.gif', SD55, None),
    ('sd50pro-layers', 'seedream', 'seedream-5.0-pro', 'Seedream 5.0 Pro', 'sd50pro-interactive.gif', SDPRO, None),
    ('grok2-precise-edit', 'grok', 'grok-imagine-image-2.0', 'Grok Imagine Image 2.0', 'grok2-precise-editing.mp4', GROK, (10.0, 25.5)),
    ('muse-flipbook', 'muse', 'muse-image', 'Muse Image', 'muse-flipbook.gif', MUSE, None),
]
# 封面取视频的哪个位置（默认 40%）：开头是输入框或空白画面的，取靠后的帧
POSTER_AT = {'sd55-alpha-stickers': 0.8, 'sd55-alpha-runner': 0.72, 'sd55-edit-vase': 0.92, 'sd55-alpha-characters': 0.62, 'sd55-edit-still': 0.9}
# 版块里的分组（文案 demo_groups 的键）：edit 多轮编辑和前后对比，alpha 透明素材，layers 图层拆分和交互编辑，anim 动图和逐帧动画
GROUP = {'sd55-edit-room': 'edit', 'sd55-edit-dream': 'edit', 'sd55-edit-still': 'edit', 'sd55-edit-portrait': 'edit', 'sd55-edit-vase': 'edit',
         'grok2-precise-edit': 'edit', 'muse-before-after': 'edit',
         'sd55-alpha-runner': 'alpha', 'sd55-alpha-stickers': 'alpha', 'sd55-alpha-flamingo': 'alpha', 'sd55-alpha-characters': 'alpha',
         'sd50pro-layers': 'layers', 'gpt26-owl-gif': 'anim', 'gpt26-gif-montage': 'anim', 'muse-flipbook': 'anim'}
LOCAL = [   # 仓库里已有的 mp4 + 封面（assets/models/gpt-image/）：页面标明由 GPT Image 2.6 生成，没有区分 Sunburst 或 Flare，slug 留空
    ('gpt26-owl-gif', 'gpt', '', 'GPT Image 2.6', '/assets/models/gpt-image/i26-owl.mp4', '/assets/models/gpt-image/i26-owl.webp', OAI),
    ('gpt26-gif-montage', 'gpt', '', 'GPT Image 2.6', '/assets/models/gpt-image/i26-gif-montage.mp4', '/assets/models/gpt-image/i26-gif-montage.webp', OAI),
]
STILL = [   # 静态的前后对比图（下载后放站内）
    ('muse-before-after', 'muse', 'muse-image', 'Muse Image', 'muse-beforeafter.webp', MUSE),
]


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                   '-show_entries', 'format=duration', '-of', 'json', path])
    j = json.loads(out)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


def convert(cid, src, trim, at=0.4):
    mp4 = os.path.join(OUT, cid + '.mp4')
    if not os.path.isfile(mp4):
        vf = "scale='trunc(min(720,iw)/2)*2':'trunc(ih*min(720,iw)/iw/2)*2':flags=lanczos,fps=15,format=yuv420p"
        pre = ['-ss', str(trim[0]), '-t', str(trim[1] - trim[0])] if trim else []
        run(['ffmpeg', '-v', 'error', '-y'] + pre + ['-i', src, '-vf', vf, '-c:v', 'libx264', '-crf', '29', '-preset', 'slow', '-an', '-movflags', '+faststart', mp4])
    w, h, d = probe(mp4)
    poster = os.path.join(OUT, cid + '.webp')
    if not os.path.isfile(poster):
        png = os.path.join(OUT, cid + '.tmp.png')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{d * at:.2f}', '-i', mp4, '-frames:v', '1', png])
        from PIL import Image
        im = Image.open(png).convert('RGB')
        im.thumbnail((640, 640))
        im.save(poster, 'WEBP', quality=72, method=6)
        os.remove(png)
    return w, h, d


def main():
    os.makedirs(OUT, exist_ok=True)
    out, miss = [], []
    for cid, fam, slug, label, fn, src_page, trim in ITEMS:
        src = os.path.join(RAW, fn)
        if not os.path.isfile(src):
            miss.append(fn)
            continue
        w, h, d = convert(cid, src, trim, POSTER_AT.get(cid, 0.4))
        out.append({'id': cid, 'family': fam, 'slug': slug, 'label': label, 'type': 'video', 'video': f'/assets/models/image-hub/{cid}.mp4',
                    'poster': f'/assets/models/image-hub/{cid}.webp', 'source_page': src_page, 'width': w, 'height': h, 'seconds': round(d, 1)})
    for cid, fam, slug, label, video, poster, src_page in LOCAL:
        w, h, d = probe(os.path.join(ROOT, video.lstrip('/')))
        out.append({'id': cid, 'family': fam, 'slug': slug, 'label': label, 'type': 'video', 'video': video, 'poster': poster,
                    'source_page': src_page, 'width': w, 'height': h, 'seconds': round(d, 1)})
    for cid, fam, slug, label, fn, src_page in STILL:
        src = os.path.join(RAW, fn)
        if not os.path.isfile(src):
            miss.append(fn)
            continue
        from PIL import Image
        dst = os.path.join(OUT, cid + '.webp')
        if not os.path.isfile(dst):
            im = Image.open(src).convert('RGB')
            im.thumbnail((1400, 1400))
            im.save(dst, 'WEBP', quality=80, method=6)
        im = Image.open(dst)
        out.append({'id': cid, 'family': fam, 'slug': slug, 'label': label, 'type': 'image', 'file': f'/assets/models/image-hub/{cid}.webp',
                    'source_page': src_page, 'width': im.width, 'height': im.height})
    for x in out:
        x['group'] = GROUP[x['id']]
    io.open(DEST, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f'demos.json：{len(out)} 项；assets/models/image-hub/ 共 {total / 1e6:.1f} MB')
    for m in miss:
        print('SKIP 缺原件', m)
    if miss:
        sys.exit(1)


if __name__ == '__main__':
    main()
