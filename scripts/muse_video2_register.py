# 把 Muse Video 2.0 注册到 zh/en 专题首页（卡片 + JSON-LD ItemList）和 sitemap.xml。
# 用法：python scripts/muse_video2_register.py   （重复运行结果不变）
# 只处理 Muse Video 2.0 一个条目：卡片复制 Muse Video（1.0）的那一张，换文字和 logo 渐变 id；
# 不要用 muse_image_register.py，它会把 Muse 版块里的 1.0 卡片整块替换掉。
# ja/ko/es/de：卡片复制各语言自己的 Muse Video 1.0 卡片，说明和标签读 scripts/muse_video2_hub_cards.json（译者译、复核者复核），
#   价格数字换成 2.0 的，其余文字（单位、「查看专题」）沿用 1.0 卡片。不走 batch.py render hub：那会把整页重渲染，
#   覆盖掉 jev-1.16.0 等已直接写入各语言首页、记忆库里还没有的卡片。
# 用法：python scripts/muse_video2_register.py [lang ...]   默认 zh en；加 ja ko es de 补新语言卡片
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'muse-video-2-0'
AFTER = 'muse-video'          # 紧跟在 1.0 之后
TODAY = '2026-12-23'
GRAD = 'hubmetav2-'           # 新卡片 logo 渐变 id 前缀，避免和 1.0 卡片的 hubmetav- 冲突
CARD = {
    'zh': dict(name='Muse Video 2.0 API', cat='Meta · muse-video-2.0',
               desc='Meta 超级智能实验室的视频生成与编辑模型，文字、参考图、参考视频生成带声音的 720P 视频，4–30 秒。',
               tags=['720P', '带声音', '参考视频'], price='<span><strong>¥0.28</strong> / 秒</span>', go='查看专题 →'),
    'en': dict(name='Muse Video 2.0 API', cat='Meta · muse-video-2.0',
               desc="Meta Superintelligence Labs' video generation and editing model: text, reference images and reference video to 720p video with sound, 4–30 seconds.",
               tags=['720P', 'Native audio', 'Reference video'], price='<span><strong>$0.0412</strong> / second</span>', go='View guide →'),
}
LIST_NAME = {'zh': 'Muse Video 2.0 API', 'en': 'Muse Video 2.0 API', 'ja': 'Muse Video 2.0 API', 'ko': 'Muse Video 2.0 API',
             'es': 'API de Muse Video 2.0', 'de': 'Muse Video 2.0 API'}
NEWLANG = ('ja', 'ko', 'es', 'de')
USD_PRICE = '0.0412'
OLD_PRICE = '0.0397'   # 1.0 卡片上的价格，复制后换成 2.0 的


def newlang_card(lang):
    d = json.load(io.open(os.path.join(ROOT, 'scripts', 'muse_video2_hub_cards.json'), encoding='utf-8'))[lang]
    return dict(name=d['name'], cat='Meta · muse-video-2.0', desc=d['desc'], tags=d['tags'], price=None, go=None)


def read(p):
    return io.open(os.path.join(ROOT, p), encoding='utf-8').read()


def write(p, s):
    io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)


def hub(lang):
    p = f'{lang}/models/index.html'
    s = read(p)
    c = CARD[lang] if lang in CARD else newlang_card(lang)
    url = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
    if f'href="/{lang}/models/{SLUG}"' in s:
        card_done = True
    else:
        card_done = False
        k = s.find(f'href="/{lang}/models/{AFTER}"')
        a = s.rfind('<li class="af-model">', 0, k)
        b = s.find('</li>', s.find('</div>', s.find('<div class="af-model-foot">', k))) + 5
        old = s[a:b]
        new = re.sub(r'hubmetav-(\d+)', GRAD + r'\1', old)
        new = new.replace(f'/{lang}/models/{AFTER}"', f'/{lang}/models/{SLUG}"')
        new = re.sub(r'(<h3><a [^>]*>)[^<]*(</a></h3>)', lambda m: m.group(1) + c['name'] + m.group(2), new)
        new = re.sub(r'(<span class="af-model-cat">)[^<]*(</span>)', lambda m: m.group(1) + c['cat'] + m.group(2), new)
        new = re.sub(r'(</div>\s*</div>\s*<p>)[^<]*(</p>)', lambda m: m.group(1) + c['desc'] + m.group(2), new, count=1)
        tags = ''.join(f'\n            <li>{t}</li>' for t in c['tags'])
        new = re.sub(r'(<ul class="af-tags">).*?(\n          </ul>)', lambda m: m.group(1) + tags + m.group(2), new, count=1, flags=re.S)
        if c['price'] is None:   # 新语言：只换价格数字，单位和「查看专题」沿用 1.0 卡片
            assert new.count(OLD_PRICE) == 1, '1.0 卡片价格不是 ' + OLD_PRICE
            new = new.replace(OLD_PRICE, USD_PRICE)
        else:
            new = re.sub(r'<span><strong>[^<]*</strong>[^<]*</span>', lambda m: c['price'], new, count=1)
            new = re.sub(r'(<span class="af-model-go" aria-hidden="true">)[^<]*(</span>)', lambda m: m.group(1) + c['go'] + m.group(2), new)
        assert new.count('af-model-foot') == 1 and SLUG in new
        s = s[:b] + '\n        ' + new + s[b:]
    # JSON-LD：在 1.0 之后插入，后面的 position 顺延，numberOfItems + 1
    if f'"url": "{url}"' not in s:
        m = re.search(r'(\{\s*"@type": "ListItem",\s*"position": )(\d+)(,\s*"name": "[^"]*",\s*"url": "https://www\.anyaigc\.ai/%s/models/%s"\s*\})' % (lang, AFTER), s)
        assert m, 'ItemList 里找不到 ' + AFTER
        pos = int(m.group(2)) + 1
        entry = (',\n        {\n          "@type": "ListItem",\n          "position": %d,\n          "name": "%s",\n          "url": "%s"\n        }' % (pos, LIST_NAME[lang], url))
        head, tail = s[:m.end()], s[m.end():]
        tail = re.sub(r'("position": )(\d+)', lambda x: x.group(1) + str(int(x.group(2)) + 1) if int(x.group(2)) >= pos else x.group(0), tail)
        s = head + entry + tail
        s = re.sub(r'("numberOfItems": )(\d+)', lambda x: x.group(1) + str(int(x.group(2)) + 1), s, count=1)
    write(p, s)
    return card_done


def sitemap():
    s = read('sitemap.xml')
    if f'/zh/models/{SLUG}<' in s:
        return False
    k = s.find(f'<loc>https://www.anyaigc.ai/en/models/{AFTER}</loc>')
    b = s.find('</url>', k) + 6

    def url(lang):
        loc = f'https://www.anyaigc.ai/{lang}/models/{SLUG}'
        return ('\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
                '    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://www.anyaigc.ai/zh/models/%s"/>\n'
                '    <xhtml:link rel="alternate" hreflang="en" href="https://www.anyaigc.ai/en/models/%s"/>\n'
                '    <xhtml:link rel="alternate" hreflang="x-default" href="https://www.anyaigc.ai/en/models/%s"/>\n  </url>') % (loc, TODAY, SLUG, SLUG, SLUG)
    s = s[:b] + url('zh') + url('en') + s[b:]
    # 专题首页 lastmod
    for lang in ('zh', 'en'):
        s = re.sub(r'(<loc>https://www\.anyaigc\.ai/%s/models/</loc>\s*<lastmod>)[^<]*(</lastmod>)' % lang, r'\g<1>' + TODAY + r'\2', s, count=1)
    write('sitemap.xml', s)
    return True


def main():
    import sys
    langs = sys.argv[1:] or ['zh', 'en']
    for lang in langs:
        print(lang, 'card already there' if hub(lang) else 'card added')
    if not sys.argv[1:]:
        print('sitemap', 'updated' if sitemap() else 'already there')


if __name__ == '__main__':
    main()
