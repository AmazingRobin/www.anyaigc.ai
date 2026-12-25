# 把 PixVerse 两个专题页（pixverse-video、pixverse-video-v7）注册到专题首页和 sitemap.xml。
# 用法：python scripts/pixverse_register.py [lang ...]    默认 zh en；加 ja ko es de 补新语言卡片（译文读 scripts/pixverse_hub_cards.json）
# 重复运行结果不变。PixVerse 是新厂商：新建一个类别区块 <h3 id="cat-pixverse">、筛选链接、JSON-LD ItemList 两项。
# 类别区块放在 Meta Muse 之后、Midjourney 之前（视频厂商挨在一起）。
# 只处理 PixVerse 的条目，不整页重渲染专题首页（避免覆盖其他还没入翻译记忆库的卡片），也不跑 sitemap_lastmod.py。
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import pixverse_data as D  # noqa: E402

TODAY = D.DATE
AFTER_CAT = 'cat-midjourney'     # 新类别区块插在它前面
FILTER_AFTER = 'cat-muse'        # 筛选链接插在它后面
ICON = 'pixverse-color'
CARDS = {
    'zh': {
        'cat_name': 'PixVerse 视频系列',
        'items': [
            dict(slug='pixverse-video', name='PixVerse API', cat='PixVerse · 视频 · pixverse-video',
                 desc='拍我 AI 的 PixVerse 视频模型 V3.5–V6：文生、图生、首尾帧、多主体参考和延长，V6 起按秒计费，约官方 9.5 折。',
                 tags=['视频', '首尾帧', '延长', '带声音'], price='<span><strong>$0.0211</strong> / 秒起</span>', go='查看专题 →'),
            dict(slug='pixverse-video-v7', name='PixVerse V7 API', cat='PixVerse · 视频 · pixverse-video-v7',
                 desc='PixVerse V7：3–60 秒、最高 2K，文生、图生与参考生视频，可带音频，按秒计费。',
                 tags=['视频', '3–60 秒', '2K', '参考生视频'], price='<span><strong>$0.0479</strong> / 秒起</span>', go='查看专题 →'),
        ],
    },
    'en': {
        'cat_name': 'PixVerse video',
        'items': [
            dict(slug='pixverse-video', name='PixVerse API', cat='PixVerse · Video · pixverse-video',
                 desc="PixVerse V3.5 to V6 video models: text-to-video, image-to-video, first and last frame, multi-subject reference and extend, per-second billing from V6, about 5% below official pricing.",
                 tags=['Video', 'First/last frame', 'Extend', 'Native audio'], price='<span><strong>$0.0211</strong> / second</span>', go='View guide →'),
            dict(slug='pixverse-video-v7', name='PixVerse V7 API', cat='PixVerse · Video · pixverse-video-v7',
                 desc='PixVerse V7: 3 to 60 seconds and up to 2K, with text-to-video, image-to-video and reference-to-video, optional audio, billed per second.',
                 tags=['Video', '3–60 s', '2K', 'Reference-to-video'], price='<span><strong>$0.0479</strong> / second</span>', go='View guide →'),
        ],
    },
}
LIST_NAME = {'pixverse-video': 'PixVerse API', 'pixverse-video-v7': 'PixVerse V7 API'}
LOGO_BG = 'background:#0b0b0f;border:1px solid #2a2a35'
NEWLANG = ('ja', 'ko', 'es', 'de')
NL = '\n'


def read(p):
    return io.open(os.path.join(ROOT, p), encoding='utf-8').read()


def write(p, s):
    io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)


def logo(uid):
    """lobe-icons 彩色 PixVerse 图标，渐变 id 加前缀避免和别的卡片冲突。"""
    raw = read('assets/icons/pixverse-color.svg')
    body = re.search(r'<svg[^>]*>(.*)</svg>', raw, re.S).group(1)
    body = re.sub(r'<title>.*?</title>', '', body, flags=re.S)
    body = body.replace('lobe-icons-pix-verse-0-_R_0_', f'{uid}-0').replace('lobe-icons-pix-verse-1-_R_0_', f'{uid}-1')
    return f'<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" focusable="false">{body}</svg>'


def card(lang, c, idx):
    tags = ''.join(f'\n            <li>{t}</li>' for t in c['tags'])
    return (f'<li class="af-model">\n          <div class="af-model-head">\n'
            f'            <span class="af-model-logo" style="{LOGO_BG}" aria-hidden="true">{logo(f"hubpix-{lang}-{idx}")}</span>\n'
            f'            <div>\n              <h3><a href="/{lang}/models/{c["slug"]}">{c["name"]}</a></h3>\n'
            f'              <span class="af-model-cat">{c["cat"]}</span>\n            </div>\n          </div>\n'
            f'          <p>{c["desc"]}</p>\n          <ul class="af-tags">{tags}\n          </ul>\n'
            f'          <div class="af-model-foot">\n            {c["price"]}\n'
            f'            <span class="af-model-go" aria-hidden="true">{c["go"]}</span>\n          </div>\n        </li>')


def newlang_cards():
    p = os.path.join(ROOT, 'scripts', 'pixverse_hub_cards.json')
    return json.load(io.open(p, encoding='utf-8')) if os.path.isfile(p) else {}


def copy_for(lang):
    if lang in CARDS:
        return CARDS[lang]
    d = newlang_cards().get(lang)
    if not d:
        raise SystemExit(f'{lang}: scripts/pixverse_hub_cards.json 里没有 {lang} 的卡片文案')
    return d


def hub(lang):
    p = f'{lang}/models/index.html'
    s = read(p)
    c = copy_for(lang)
    done = True
    if 'id="cat-pixverse"' not in s:
        done = False
        k = s.find('<h3 class="af-section-head" id="%s"' % AFTER_CAT)
        assert k > 0, '找不到 ' + AFTER_CAT
        lis = (NL + '        ').join(card(lang, it, i) for i, it in enumerate(c['items']))
        block = (f'<h3 class="af-section-head" id="cat-pixverse" style="font-size:16px;margin:24px 0 12px">{c["cat_name"]}</h3>\n'
                 f'      <!-- PixVerse -->\n      <ul class="af-models">\n        {lis}\n      </ul>\n      <!-- /PixVerse -->\n\n      ')
        s = s[:k] + block + s[k:]
        # 筛选链接
        m = re.search(r'(<li><a href="#%s">[^<]*</a></li>)' % FILTER_AFTER, s)
        assert m, '找不到筛选链接 ' + FILTER_AFTER
        s = s[:m.end()] + f'\n        <li><a href="#cat-pixverse">{c["cat_name"]}</a></li>' + s[m.end():]
    # JSON-LD：紧跟 muse-video-2-0 之后插入两项，后面的 position 顺延 2，numberOfItems + 2
    first = f'https://www.anyaigc.ai/{lang}/models/{c["items"][0]["slug"]}'
    if f'"url": "{first}"' not in s:
        done = False
        m = re.search(r'(\{\s*"@type": "ListItem",\s*"position": )(\d+)(,\s*"name": "[^"]*",\s*"url": "https://www\.anyaigc\.ai/%s/models/muse-video-2-0"\s*\})' % lang, s)
        assert m, 'ItemList 里找不到 muse-video-2-0'
        pos = int(m.group(2))
        n = len(c['items'])
        ents = ''
        for i, it in enumerate(c['items'], 1):
            ents += (',\n        {\n          "@type": "ListItem",\n          "position": %d,\n          "name": "%s",\n          "url": "https://www.anyaigc.ai/%s/models/%s"\n        }'
                     % (pos + i, LIST_NAME[it['slug']], lang, it['slug']))
        head, tail = s[:m.end()], s[m.end():]
        tail = re.sub(r'("position": )(\d+)', lambda x: x.group(1) + str(int(x.group(2)) + n) if int(x.group(2)) > pos else x.group(0), tail)
        s = head + ents + tail
        s = re.sub(r'("numberOfItems": )(\d+)', lambda x: x.group(1) + str(int(x.group(2)) + n), s, count=1)
    write(p, s)
    return done


def page_exists(lang, slug):
    return os.path.isfile(os.path.join(ROOT, lang, 'models', slug + '.html'))


def sitemap():
    """按页面是否存在重建 PixVerse 的 sitemap 条目：只有中文页时条目只含 zh-CN，x-default 指向中文页；
    英文页建好后重跑，会换成 zh / en 两条、带三条 hreflang。"""
    s = read('sitemap.xml')
    before = s
    for slug in ('pixverse-video', 'pixverse-video-v7'):
        s = re.sub(r'\n  <url>\n    <loc>https://www\.anyaigc\.ai/(?:zh|en)/models/%s</loc>.*?</url>' % re.escape(slug), '', s, flags=re.S)
        langs = [l for l in ('zh', 'en') if page_exists(l, slug)]
        if not langs:
            continue
        k = s.find('<loc>https://www.anyaigc.ai/en/models/muse-video-2-0</loc>')
        assert k > 0, 'sitemap 里找不到 muse-video-2-0'
        at = s.find('</url>', k) + 6

        def url(lang, slug=slug, langs=langs):
            loc = f'https://www.anyaigc.ai/{lang}/models/{slug}'
            alts = '    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://www.anyaigc.ai/zh/models/%s"/>\n' % slug
            if 'en' in langs:
                alts += '    <xhtml:link rel="alternate" hreflang="en" href="https://www.anyaigc.ai/en/models/%s"/>\n' % slug
            dflt = 'en' if 'en' in langs else 'zh'
            alts += '    <xhtml:link rel="alternate" hreflang="x-default" href="https://www.anyaigc.ai/%s/models/%s"/>\n' % (dflt, slug)
            return '\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n%s  </url>' % (loc, TODAY, alts)
        s = s[:at] + ''.join(url(l) for l in langs) + s[at:]
    for lang in ('zh', 'en'):
        s = re.sub(r'(<loc>https://www\.anyaigc\.ai/%s/models/</loc>\s*<lastmod>)[^<]*(</lastmod>)' % lang, r'\g<1>' + TODAY + r'\2', s, count=1)
    write('sitemap.xml', s)
    return s != before


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('-')]
    langs = args or [l for l in ('zh', 'en') if all(page_exists(l, sl) for sl in ('pixverse-video', 'pixverse-video-v7'))]
    for lang in langs:
        print(lang, 'already there' if hub(lang) else 'added')
    print('sitemap', 'updated' if sitemap() else 'unchanged')


if __name__ == '__main__':
    main()
