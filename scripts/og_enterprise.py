# -*- coding: utf-8 -*-
"""企业接入页的分享图 1200×630：assets/og/enterprise-<lang>.png（zh en ja ko es de）。
用法：PYTHONIOENCODING=utf-8 python scripts/og_enterprise.py [zh en ...]
不带参数：生成 scripts/enterprise_copy/<lang>.json 已存在的全部语言；带参数：只生成指定语言。
文案取自 scripts/enterprise_copy/<lang>.json 的 og 键：{"kicker": str, "title": [两行], "sub": str, "tags": [4 个]}。
版式沿用 og_switch.py（配色、背景光斑、Logo、边距 M=72、固定行距 PITCH=92、各语言字体），只是内容换成企业接入。
"""
import io
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import og_switch as base  # noqa: E402

ROOT = base.ROOT
W, H = base.W, base.H
BG, CREAM, TEAL = base.BG, base.CREAM, base.TEAL
LANGS = list(base.FONTS)  # zh ja ko en es de
COPY_DIR = os.path.join(ROOT, 'scripts', 'enterprise_copy')


def load(lang):
    with io.open(os.path.join(COPY_DIR, lang + '.json'), encoding='utf-8') as f:
        return json.load(f)['og']


def make(lang, c=None, out=None):
    """c：文案字典（默认读 enterprise_copy/<lang>.json）；out：输出路径（默认 assets/og/enterprise-<lang>.png）。"""
    base.LANG = lang
    font, fit = base.font, base.fit
    c = c or load(lang)
    im = Image.new('RGB', (W, H), BG)
    glow = Image.new('RGB', (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -320, 760, 420), fill='#3a1d14')
    gd.ellipse((760, -260, 1400, 300), fill='#10312f')
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120)), 0.9)
    d = ImageDraw.Draw(im)
    M = 72
    AVAIL = W - 2 * M
    DIM, LINE = '#cdbfb2', '#5a4a42'
    logo = os.path.join(ROOT, 'assets', 'home', 'logo.webp')
    if os.path.isfile(logo):
        lg = Image.open(logo).convert('RGBA')
        h = 50
        lg = lg.resize((int(lg.width * h / lg.height), h))
        im.paste(lg, (M, 48), lg)
    d.text((M, 142), c['kicker'], font=font(28, True), fill=TEAL, anchor='lm')
    # 两行同一字号：取两行各自能放下的最大字号里较小的那个（上限 76，超出可用宽度就自动缩小）
    tsize = min(fit(d, line, 76, AVAIL)[1] for line in c['title'])
    tf = font(tsize, True)
    PITCH = 92
    y = 186 + PITCH // 2
    for line in c['title']:
        d.text((M, y), line, font=tf, fill=CREAM, anchor='lm')
        y += PITCH
    # 副标题：默认 28，放不下就缩小
    ssz = 28
    while ssz > 16 and d.textlength(c['sub'], font=font(ssz)) > AVAIL:
        ssz -= 1
    d.text((M, 186 + 2 * PITCH + 16), c['sub'], font=font(ssz), fill=DIM, anchor='la')
    # 4 个描边标签，一排，放不下就整体缩小字号
    tsz, gap, padx = 28, 16, 28

    def tags_w():
        return sum(d.textlength(t, font=font(tsz)) + 2 * padx for t in c['tags']) + gap * (len(c['tags']) - 1)
    while tsz > 16 and tags_w() > AVAIL:
        tsz -= 1
    # 字号到 16 仍放不下：先收紧内边距和间距，最后才继续缩小字号（保证不超出右边距）
    while padx > 14 and tags_w() > AVAIL:
        padx -= 1
        gap = max(10, gap - 1)
    while tsz > 12 and tags_w() > AVAIL:
        tsz -= 1
    ty, th = 478, 64
    x = M
    for t in c['tags']:
        f = font(tsz)
        w = int(d.textlength(t, font=f)) + 2 * padx
        d.rounded_rectangle((x, ty, x + w, ty + th), radius=th // 2, outline=LINE, width=2)
        d.text((x + padx, ty + th // 2), t, font=f, fill=DIM, anchor='lm')
        x += w + gap
    out = out or os.path.join(ROOT, 'assets', 'og', f'enterprise-{lang}.png')
    im.save(out, optimize=True)
    widest = max(d.textlength(t, font=tf) for t in c['title'])
    tags_end = x - gap
    warn = ''
    if widest > AVAIL or tags_end > W - M or d.textlength(c['sub'], font=font(ssz)) > AVAIL:
        warn = ' | WARNING: overflow'
    print(lang, 'written', os.path.relpath(out, ROOT), os.path.getsize(out) // 1024, 'KB | widest title line', int(widest), 'of', AVAIL,
          '| title size', tsize, '| sub size', ssz, '| tag size', tsz, '| tags end', tags_end, 'of', W - M, warn)
    return dict(widest=int(widest), tsize=tsize, tsz=tsz, tags_end=tags_end)


if __name__ == '__main__':
    todo = sys.argv[1:] or [lg for lg in LANGS if os.path.isfile(os.path.join(COPY_DIR, lg + '.json'))]
    for lg in todo:
        make(lg)
