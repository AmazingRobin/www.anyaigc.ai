"""Muse Image / Muse Video 分享图（1200×630）。

assets/og/muse-{image,video}-{zh,en}.png 最初是随专题页一起提交的（提交 4d136ae9、5b4eb3c9），没有生成脚本；
本脚本按那两张英文图复刻配色与版式（白底、Meta 蓝 #0064e0、深色徽章、右侧素材拼图），并修正版面：
标签固定单行（和原图一致），撞到右侧图块或越界时由自检缩小标签字号，不再换行挤到副标题。素材是页面自己的示例图/视频封面，logo 读 assets/icons/meta-color.svg。

用法（需先 python scripts/preview.py）：
    python scripts/og_muse.py                              只写 zh/en 的临时 HTML，不截图
    python scripts/og_muse.py --langs=ja,ko,es,de [--only=muse-image]
    python scripts/og_muse.py --langs=en                   只重出英文图
    python scripts/og_muse.py --only=muse-video-2-0        Muse Video 2.0 的 zh + en 两张，直接截图（加 --html-only 只写临时 HTML）
    python scripts/og_muse.py --langs=ja,ko,es,de --only=muse-video-2-0   Muse Video 2.0 的四种新语言，只出这 4 张（新页的 --langs 只接受 ja/ko/es/de，不会碰 zh/en）
旧页的 zh 图不在这里重出；muse-video-2-0 登记在 NEW_PAGES，不进 PAGES，所以上面几条旧用法（含 --langs 批量）的行为不变。截图前量 DOM 自检，越界/重叠自动缩小字号，仍违例不出图。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import og_newlang as nl  # noqa: E402
from og_newlang import L  # noqa: E402
from icons import svg as icon_svg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.playwright-mcp', 'og-muse')
BRAND = 'AnyAIGC'  # 区分大小写，不要转大写

# 图块：(素材路径, 左, 上, 宽, 高)。image 两列四张竖图，video 两列四张 16:9 封面（带播放键）
TILES = {
    'muse-image': [('muse-image/poster-state-tech', 682, 62, 228, 262), ('muse-image/fashion-mondrian', 682, 338, 228, 262),
                   ('muse-image/matcha-ad', 924, 40, 228, 262), ('muse-image/polaroid-big-sur', 924, 316, 228, 262)],
    'muse-video': [('muse-video/blush-fizz', 672, 134, 233, 131), ('muse-video/otter', 672, 279, 233, 131),
                   ('muse-video/panda', 919, 110, 233, 131), ('muse-video/juggler', 919, 255, 233, 131)],
    # 2.0 只有 3 张官方示例封面（c21 / c30-clay / c30-plot，来自 Meta 官方页；t-badnews 是创作者作品，不用）：上一大下两小
    'muse-video-2-0': [('muse-video-2-0/c30-plot', 672, 100, 480, 240), ('muse-video-2-0/c21', 672, 354, 233, 131),
                       ('muse-video-2-0/c30-clay', 919, 354, 233, 131)],
}

# 每页：标题、英文副标题（价格取自页面 og:description）、英文标签（与现有英文图一致，没有企业标签，不新加）
PAGES = {
    'muse-image': dict(name='Muse Image API', price='0.00596', unit='image', tags=['Precise edits', 'Multi-image', 'Unlimited concurrency'],
                       sub={'zh': 'Meta 的生图模型，¥0.04 / 张', 'en': "Meta's image model, $0.00596 / image"},
                       tags_zh=['精准改图', '多图合成', '并发不限']),
    'muse-video': dict(name='Muse Video API', price='0.0397', unit='second', tags=['Native audio', '720p · 4–30 s', 'Unlimited concurrency'],
                       sub={'zh': 'Meta 的视频模型，¥0.27 / 秒', 'en': "Meta's video model, $0.0397 / second"},
                       tags_zh=['原生音频', '720p · 4–30 秒', '并发不限']),
}

# 新页面单独登记（不进 PAGES，避免无参数运行和 --langs 批量出图把它带上）。zh / en 文案写在 sub / tags 里，
# ja / ko / es / de 用 price + SUB_I18N['save_second'] + TXT 查词表（缺词直接 KeyError）。
# 价格与折扣文案由用户给定（约官方 5.2 折 / Save 48%，$0.0412 = ¥0.28 / 秒）；改价要和专题页的标题、description 一起改。
NEW_PAGES = {
    'muse-video-2-0': dict(name='Muse Video 2.0 API', price='0.0412', save='48',
                           sub={'zh': '约官方 5.2 折 · ¥0.28 / 秒', 'en': 'Save 48% · $0.0412 / second'},
                           tags={'zh': ['参考视频', '视频续写', '带声音', '4–30 秒'],
                                 'en': ['Reference video', 'Video extension', 'Native audio', '4–30 s']}),
}

# 新语言副标题模板：{p} 为已带 $ 的价格；缺词直接 KeyError，不回退英文
SUB_I18N = {
    'image': L('Meta の画像モデル、1枚 {p}', 'Meta의 이미지 모델, 이미지당 {p}', 'El modelo de imágenes de Meta, {p} por imagen', 'Metas Bildmodell, {p} pro Bild'),
    'second': L('Meta の動画モデル、1秒 {p}', 'Meta의 비디오 모델, 초당 {p}', 'El modelo de vídeo de Meta, {p} por segundo', 'Metas Videomodell, {p} pro Sekunde'),
    # 比官方标价低 {n}% · 每秒 {p}；「比官方低 N%」的措辞同 og_minimax.py 的 Save {p}% vs. official
    'save_second': L('公式価格より{n}%オフ · 1秒 {p}', '공식가 대비 {n}% 할인 · 초당 {p}',
                     '{n} % menos que el precio oficial · {p} por segundo', '{n} % günstiger als offiziell · {p} pro Sekunde'),
}
TXT = {
    'Precise edits': L('精密な編集', '정밀 편집', 'Edición precisa', 'Präzise Bearbeitung'),
    'Multi-image': L('複数画像', '멀티 이미지', 'Varias imágenes', 'Mehrere Bilder'),
    '720p · 4–30 s': L('720p · 4〜30秒', '720p · 4–30초', '720p · 4–30 s', '720p · 4–30 s'),
    # Muse Video 2.0：参考视频 / 续写沿用 video_hub_copy 里 multi_reference / video_extend 的译法，Native audio 用 og_newlang.WORDS
    'Reference video': L('参照動画', '참조 비디오', 'Vídeo de referencia', 'Referenzvideo'),
    'Video extension': L('動画の続きを生成', '비디오 이어서 생성', 'Continuación de vídeo', 'Videofortsetzung'),
    '4–30 s': L('4〜30秒', '4–30초', '4–30 s', '4–30 s'),
}

TPL = '''<!doctype html><html lang="@LANG"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}
html,body{margin:0;width:1200px;height:630px;overflow:hidden}
body{position:relative;background:#fff;color:#1c2b33;font-family:Arial,"Helvetica Neue","Microsoft YaHei",sans-serif}
.brand{position:absolute;left:72px;top:76px;display:flex;align-items:center;gap:14px;font-size:26px;font-weight:700;letter-spacing:-.01em}
.brand svg{width:54px;height:54px;flex:none}
.badge{position:absolute;left:72px;top:162px;padding:8px 18px;border-radius:999px;background:#1c2b33;color:#fff;font-size:16px;font-weight:700;letter-spacing:.2em;white-space:nowrap}
h1{position:absolute;left:72px;top:212px;width:560px;margin:0;font-size:84px;line-height:1.08;font-weight:400;letter-spacing:-.01em}
p{position:absolute;left:72px;top:412px;width:560px;margin:0;font-size:32px;line-height:1.3;color:#465a69}
.tags{position:absolute;left:72px;bottom:64px;display:flex;flex-wrap:nowrap;gap:12px}
.tags span{padding:11px 20px;border-radius:999px;background:#f1f4f7;font-size:22px;white-space:nowrap;color:#1c2b33}
.tags span:first-child{background:#0064e0;color:#fff;font-weight:700}
.tile{position:absolute;border-radius:16px;overflow:hidden;background:#dee3e9 center/cover no-repeat;box-shadow:0 2px 10px rgba(28,43,51,.14)}
.play{position:absolute;left:12px;bottom:12px;width:30px;height:30px;border-radius:50%;background:rgba(28,43,51,.72)}
.play:after{content:"";position:absolute;left:11px;top:8px;border-left:10px solid #fff;border-top:7px solid transparent;border-bottom:7px solid transparent}
.n p{font-size:28px}.n h1{font-size:80px}.n .tags span{font-size:20px;padding:10px 16px}
</style></head><body>
<div class="brand">@ICON@BRAND</div><div class="badge">META · MUSE</div>
<h1>@NAME</h1><p>@SUB</p><div class="tags">@CHIPS</div>
@TILES</body></html>'''


def card(slug, lang):
    """返回一张图的 HTML。新语言逐项查词表，不回退英文。"""
    pg = NEW_PAGES.get(slug) or PAGES[slug]
    if slug in NEW_PAGES and lang in nl.NEW:
        sub = SUB_I18N['save_second'][lang].format(n=pg['save'], p=nl.money(pg['price'], lang))
        tags = [nl.word(t, lang, TXT) for t in pg['tags']['en']]
    elif slug in NEW_PAGES:
        sub, tags = pg['sub'][lang], pg['tags'][lang]
    elif lang in nl.NEW:
        sub = SUB_I18N[pg['unit']][lang].format(p=nl.money(pg['price'], lang))
        tags = [nl.word(t, lang, TXT) for t in pg['tags']]
    elif lang == 'zh':
        sub, tags = pg['sub']['zh'], pg['tags_zh']
    else:
        sub, tags = pg['sub']['en'], pg['tags']
    tiles = ''.join(
        f'<div class="tile" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background-image:url(/assets/models/{src}.webp)">'
        + ('<i class="play"></i>' if slug.startswith('muse-video') else '') + '</div>\n'
        for src, x, y, w, h in TILES[slug])
    chips = ''.join(f'<span>{t}</span>' for t in tags)
    return (TPL.replace('@LANG', nl.LANGATTR[lang]).replace('@ICON', icon_svg('meta-color', size=54, evenodd=False))
            .replace('@BRAND', BRAND).replace('@NAME', pg['name']).replace('@SUB', sub).replace('@CHIPS', chips).replace('@TILES', tiles))


# 版面自检：文字和标签不能压到右侧图块，不能越出画面
CFG = {'scale': ['h1', 'p'], 'chips': ['.tags span'], 'check': ['h1', 'p', '.brand', '.badge'], 'obst': ['.tile'], 'max': [1200, 630]}


def main():
    if any(a.startswith('--only=') and set(a.split('=', 1)[1].split(',')) & set(NEW_PAGES) for a in sys.argv[1:]):
        # 新页：只出 --only 指定的页面，不碰旧图。不带 --langs 出 zh + en；带 --langs 只接受 ja/ko/es/de（zh/en 已做好，不重出）
        langs, only, html_only = nl.parse_args(sys.argv, {**PAGES, **NEW_PAGES})
        if any(s not in NEW_PAGES for s in only):
            raise SystemExit('--only 里的新页（%s）不能和旧页混用' % ','.join(NEW_PAGES))
        if langs and any(l not in nl.NEW for l in langs):
            raise SystemExit('新页的 --langs 只接受 ja,ko,es,de；zh/en 不带 --langs 重出')
        jobs = [(slug, lang, card(slug, lang)) for slug in only for lang in (langs or ('zh', 'en'))]
        nl.shoot(jobs, ROOT, OUT, '.playwright-mcp/og-muse', CFG, html_only)
        return
    langs, only, html_only = nl.parse_args(sys.argv, PAGES)
    if langs:
        jobs = [(slug, lang, card(slug, lang)) for lang in langs for slug in PAGES if only is None or slug in only]
        nl.shoot(jobs, ROOT, OUT, '.playwright-mcp/og-muse', CFG, html_only)
        return
    os.makedirs(OUT, exist_ok=True)
    for lang in ('zh', 'en'):
        for slug in PAGES:
            with open(os.path.join(OUT, f'{slug}-{lang}.html'), 'w', encoding='utf-8') as f:
                f.write(card(slug, lang))
            print(f'{slug}-{lang}.html')


if __name__ == '__main__':
    main()
