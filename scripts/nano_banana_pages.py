# 生成 Nano Banana 系列专题页（中英文各 4 页：总览 + 2.1 / 2 / Pro）：python scripts/nano_banana_pages.py
# 只有中文页的型号（nano_banana_data.ZH_ONLY，现在是 Nano Banana 3）单独生成：python scripts/nano_banana_pages.py nano-banana-3，不会碰其他页面。
# 数据在 nano_banana_data.py，版块在 nano_banana_layout.py，文案在 nano_banana_copy_zh.py / nano_banana_copy_en.py。
# 每次整页重写，之后需重跑 scripts/payments.py 和 scripts/trust.py 补上支付方式与信任版块（两个脚本重复运行结果不变）。
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nano_banana_layout as G  # noqa: E402
from nano_banana_data import SLUGS, ZH_ONLY  # noqa: E402
import nano_banana_copy_zh  # noqa: E402
import nano_banana_copy_en  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NL = '\n'
COPY = {'zh': nano_banana_copy_zh, 'en': nano_banana_copy_en}


def page(lang, slug):
    C = COPY[lang]
    c = C.build(slug)
    G.CREDIT = c.get('credit')   # 页面自带署名（Nano Banana 3）；None 用默认署名
    out = G.head(lang, slug, c) + G.nav(lang, slug) + G.hero(lang, slug, c) + G.quote(c)
    if slug == 'nano-banana':
        out += G.models(c)
        out += G.pricing(lang, c)
        out += G.compare(c)
        out += G.gallery(lang, c)
    else:
        out += G.about(c)
        out += G.features(lang, c)
        out += G.pricing(lang, c)
        out += G.compare(c)
        out += G.demos(lang, c)
        out += G.gallery(lang, c)
    out += G.uses(c)
    out += G.quickstart(lang, c)
    out += G.enterprise(lang, c['name'])
    out += G.family(lang, slug, c.get('family_items') or C.FAMILY, c['family_h2'], c['family_lead'])
    out += G.faq(c)
    out += G.final(lang, slug, c)
    out += G.footer(lang, slug, c['docs'], c.get('extra_js', ''))
    return out


def main():
    raw = io.open(os.path.join(ROOT, 'assets/icons/nanobanana-color.svg'), encoding='utf-8').read()
    G.ICON = re.sub(r'<title>.*?</title>', '', re.search(r'<svg[^>]*>(.*)</svg>', raw, re.S).group(1), flags=re.S)
    done = []
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    langs = next((tuple(x.split('=', 1)[1].split(',')) for x in sys.argv[1:] if x.startswith('--lang=')), ('zh', 'en'))   # --lang=en：只写英文页，不碰已审查通过的中文页
    if not only and '--all' not in sys.argv:
        raise SystemExit('整体重写会覆盖 5 个型号的 zh / en 页，旧页上的后处理（海外口径、并发 FAQ、赠送额度表、版本号等）会丢。请带 slug，或确认要整体重写时加 --all。')
    if only:   # 指定型号：只生成它（只有中文页的型号只写 zh）
        for slug in only:
            for lang in (('zh',) if slug in ZH_ONLY else langs):
                p = os.path.join(ROOT, lang, 'models', slug + '.html')
                out = page(lang, slug)   # 先生成再写文件：生成中途出错时不会把已有页面清空
                io.open(p, 'w', encoding='utf-8', newline=NL).write(out)
                done.append(f'{lang}/{slug}')
        print('written:', ', '.join(done))
        return
    for lang in ('zh', 'en'):
        for slug in SLUGS:
            p = os.path.join(ROOT, lang, 'models', slug + '.html')
            io.open(p, 'w', encoding='utf-8', newline=NL).write(page(lang, slug))
            done.append(f'{lang}/{slug}')
    print('written:', ', '.join(done))


if __name__ == '__main__':
    main()
