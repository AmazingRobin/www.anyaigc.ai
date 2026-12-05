# -*- coding: utf-8 -*-
"""迁移指南页的分享图 1200×630：assets/og/switch-openrouter-<lang>.png。
用法：PYTHONIOENCODING=utf-8 python scripts/og_switch.py [zh ...]
配色取站点首页：底 #0f0b0a，奶油 #f6ede3，珊瑚 #f68766，青绿 #47b4b6，黄 #ffd166。文字用系统微软雅黑，不引入外部字体。
文案取自 scripts/switch_copy/<lang>.json 的 og 键。
"""
import io
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
BG, CREAM, CORAL, TEAL, YELLOW, INK = '#0f0b0a', '#f6ede3', '#f68766', '#47b4b6', '#ffd166', '#2a0d08'
# 各语言的字体（Windows 自带）：(粗体, 常规)；ttc 取第 0 个字体
FONTS = {
    'zh': ('msyhbd.ttc', 'msyh.ttc'),
    'ja': ('YuGothB.ttc', 'YuGothM.ttc'),
    'ko': ('malgunbd.ttf', 'malgun.ttf'),
    'en': ('segoeuib.ttf', 'segoeui.ttf'),
    'es': ('segoeuib.ttf', 'segoeui.ttf'),
    'de': ('segoeuib.ttf', 'segoeui.ttf'),
}
OLD, NEW = 'openrouter.ai/api/v1', 'anyaigc.ai/v1'
LANG = 'zh'


def load(lang):
    d = json.load(io.open(os.path.join(ROOT, 'scripts', 'switch_copy', lang + '.json'), encoding='utf-8'))['og']
    return dict(d, old=OLD, new=NEW)


def font(size, bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/' + FONTS[LANG][0 if bold else 1], size, index=0)


def fit(draw, text, size, maxw, bold=True):
    while size > 20:
        f = font(size, bold)
        if draw.textlength(text, font=f) <= maxw:
            return f, size
        size -= 2
    return font(20, bold), 20


def make(lang):
    global LANG
    LANG = lang
    c = load(lang)
    im = Image.new('RGB', (W, H), BG)
    # 背景光斑
    glow = Image.new('RGB', (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -320, 760, 420), fill='#3a1d14')
    gd.ellipse((760, -260, 1400, 300), fill='#10312f')
    from PIL import ImageFilter
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120)), 0.9)
    d = ImageDraw.Draw(im)
    M = 72                                  # 左右边距；顶部、底部也按这个量级留白
    DIM, LINE = '#cdbfb2', '#5a4a42'
    logo = os.path.join(ROOT, 'assets', 'home', 'logo.webp')
    if os.path.isfile(logo):
        lg = Image.open(logo).convert('RGBA')
        h = 50
        lg = lg.resize((int(lg.width * h / lg.height), h))
        im.paste(lg, (M, 48), lg)
    # 小标题 -> 标题（两行同一字号）-> 副标题
    d.text((M, 142), c['kicker'], font=font(28, True), fill=TEAL, anchor='lm')
    tsize = min(fit(d, line, 76, W - 2 * M)[1] for line in c['title'])
    tf = font(tsize, True)
    PITCH = 92                              # 标题行距固定，副标题和对照框在所有语言里高度一致
    y = 186 + PITCH // 2
    for line in c['title']:
        d.text((M, y), line, font=tf, fill=CREAM, anchor='lm')
        y += PITCH
    d.text((M, 186 + 2 * PITCH + 16), c['sub'], font=font(28), fill=DIM, anchor='la')
    # 改前 -> 改后（框内文字垂直居中）
    by, bh = 442, 64
    mid = by + bh // 2
    d.rounded_rectangle((M, by, 560, by + bh), radius=14, outline=LINE, width=2)
    d.text((M + 26, mid), c['old'], font=font(27), fill='#9a8c80', anchor='lm')
    d.text((605, mid), '→', font=font(34, True), fill=CORAL, anchor='mm')
    d.rounded_rectangle((650, by, W - M, by + bh), radius=14, fill=CORAL)
    d.text((676, mid), c['new'], font=font(27, True), fill=INK, anchor='lm')
    # 标签行（放不下就整体缩小字号）
    tsz = 24
    while tsz > 16 and sum(d.textlength(t, font=font(tsz)) + 40 + 12 for t in c['tags']) - 12 > W - 2 * M:
        tsz -= 1
    ty, th = 546, 44
    x = M
    for t in c['tags']:
        f = font(tsz)
        w = int(d.textlength(t, font=f)) + 40
        d.rounded_rectangle((x, ty, x + w, ty + th), radius=22, outline=LINE, width=2)
        d.text((x + 20, ty + th // 2), t, font=f, fill=DIM, anchor='lm')
        x += w + 12
    out = os.path.join(ROOT, 'assets', 'og', f'switch-openrouter-{lang}.png')
    im.save(out, optimize=True)
    # 数字核对：文字不能超出画面（只测量，不读图）
    widest = max(d.textlength(t, font=tf) for t in c['title'])
    print('written', os.path.relpath(out, ROOT), os.path.getsize(out) // 1024, 'KB | widest title line', int(widest), 'of', W - 2 * M, '| title size', tsize, '| tags end', int(x))


if __name__ == '__main__':
    for lg in (sys.argv[1:] or [l for l in FONTS if os.path.isfile(os.path.join(ROOT, 'scripts', 'switch_copy', l + '.json'))]):
        make(lg)
