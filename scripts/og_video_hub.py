# -*- coding: utf-8 -*-
"""视频生成 API 能力页的分享图 1200×630：assets/og/video-api-<lang>.png。
用法：PYTHONIOENCODING=utf-8 python scripts/og_video_hub.py [zh en ...]
文案取 scripts/video_hub_copy/<lang>.json 的 og 键；版式复用 og_enterprise.make（配色、Logo、字体、自适应缩字号）。
出图后核对修改时间（Chrome 不参与这里，用 Pillow，不会静默写回旧图）。"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import og_enterprise as oe  # noqa: E402

ROOT = oe.ROOT
COPY_DIR = os.path.join(ROOT, 'scripts', 'video_hub_copy')

if __name__ == '__main__':
    langs = sys.argv[1:] or [lg for lg in oe.LANGS if os.path.isfile(os.path.join(COPY_DIR, lg + '.json'))]
    for lg in langs:
        c = json.load(io.open(os.path.join(COPY_DIR, lg + '.json'), encoding='utf-8'))['og']
        oe.make(lg, c, os.path.join(ROOT, 'assets', 'og', f'video-api-{lg}.png'))
