# Nano Banana 3 专题页英文文案（用户 2026-12-10 审过中文页后补）。被 nano_banana_copy_en.build('nano-banana-3') 调用。
# 键和 nano_banana_copy_zh3.build() 完全相同。本地化改写，不是逐句翻译；事实只用 zh3 文案和 drafts/nano-banana-3/official.json 里有的。
# 英文页口径：币种美元；AnyAIGC 价只写模型广场最低价（from $0.0133 / image），模型广场没有分档美元价，所以不写 2K / 4K / 8K 的 AnyAIGC 美元价，
# 也不把人民币价折成美元；Google 官方价写四档。不写并发不限。企业接入、支付方式、信任版块、赠送额度表由 overseas.py / payments.py / trust.py / gift_tables.py 加。
# FAQ 里的发票和对公转账两条直接用 nano_banana_copy_en.COMMON_FAQ（overseas.py 会改写发票那条、删掉对公转账那条），
# 「国内能直接调用吗」那条英文页不写。
from decimal import Decimal

from nano_banana_data import USD, USD_TIERS, OFFICIAL, MODELS, RATIOS_14, PRICING, DOCS_GEMINI, GOOGLE_DOC, S3, save
import nano_banana_layout as G
import nano_banana_copy_en as E
import nano_banana_copy_zh3 as Z3

SLUG = S3
M = MODELS[SLUG]
MID = M['ids'][0]
FROM = E.usd(SLUG)            # $0.0133（模型广场最低价）
SAVE = E.off_save(SLUG)       # 相对 Google 1K 官方价节省的百分比，页面上所有百分比都用这个数
TIERS = ('1K', '2K', '4K', '8K')
IMAGE_DOC = Z3.IMAGE_DOC


def official_str():
    """Google list prices for the four tiers, e.g. $0.0336 / $0.0504 / $0.113 / $0.3402"""
    return ' / '.join(f'${OFFICIAL[SLUG][r]}' for r in TIERS)


def google_1k(n):
    """Google 1K list price for n images, e.g. $33.60"""
    return f'${Decimal(OFFICIAL[SLUG]["1K"]) * n:,.2f}'


def tier_str():
    """1K $0.0133, 2K $0.0199, 4K $0.0449 and 8K $0.0673（模型广场最低价分组的分辨率档位价，2026-12-11 读取）"""
    t = USD_TIERS[SLUG]
    return ', '.join(f'{r} ${p}' for r, p in t[:-1]) + f' and {t[-1][0]} ${t[-1][1]}'


def tier_save(res):
    """某一档相对 Google 同档官方价节省的百分比"""
    return save(dict(USD_TIERS[SLUG])[res], OFFICIAL[SLUG][res])


def tier_cell(slug):
    """对比表里的分档价：相邻且价格相同的档位合并，例如 Pro 的「1K / 2K $0.0340」"""
    out = []
    for r, p in USD_TIERS[slug]:
        if out and out[-1][1] == p:
            out[-1][0].append(r)
        else:
            out.append(([r], p))
    return '<br>'.join(f'{" / ".join(rs)} <strong>${p}</strong>' for rs, p in out)


def cost_tier(n, res):
    """(calculation, total) at one resolution's price"""
    p = dict(USD_TIERS[SLUG])[res]
    return f'{res}, {n:,} × ${p}', f'${Decimal(p) * n:,.2f}'


def google_tier(n, res):
    return f'${Decimal(OFFICIAL[SLUG][res]) * n:,.2f}'


def price_str():
    return (f'by output resolution: {tier_str()} (the lowest prices in the model catalog; live prices are shown in the '
            f'<a href="{PRICING}">model catalog</a>)')


# ---------------------------------------------------------------- hero videos and demos
HERO_ALT = {
    'nb3-hero-main': 'Official Nano Banana 3 hero video: a red vase and orchids appear on a desert tabletop, snack bowl contents and a hanging fabric pattern are swapped, and the rest of the scene stays the same',
    'nb3-hero-a': 'Official Nano Banana 3 demo (adaptive lighting): a floor lamp in a blue room is selected and dragged, and the light, wall shading and floor reflections follow while the armchair, side table and window stay put',
    'nb3-hero-b': 'Clip from the official Nano Banana 3 film: a finished watercolor cactus painting splits into a stack of translucent layers',
}

DEMO_EN = {
    'nb3-demo-precision': (
        'Multi-turn editing, one change at a time',
        'Official Google demo (Nano Banana 2.1 on the left, Nano Banana 3 on the right): over several turns, the background painting, the coat pattern and the ottoman pattern are changed one after another. Google says the rest of the image stays consistent when a single element is adjusted.'),
    'nb3-demo-poster-edit': (
        'Select one line of text, change only that line',
        'The edit view in the Gemini app (Google says the experiences in the image gallery and editor are unlocked by Nano Banana 3): select the location line on a poster and type NEW YORK. Only that line changes, while the title, date and artwork stay the same.'),
    'nb3-demo-brand': (
        'Set the font and the color',
        'The same record sleeve, with only the title font changed, or only the sleeve color changed. The hand, the background and the record rack stay the same. Assembled from results Google generated in advance, shown in sequence for illustration only.'),
}


def hero_videos():
    """首屏右侧的三个视频：和中文页同一份 nano_banana_hero.json（name 不变），alt 换成英文。三个 mp4 都已转码才启用，否则返回 None（页面退回图片拼图）。"""
    import io
    import json
    import os
    p = os.path.join(Z3.HERE, 'nano_banana_hero.json')
    if not os.path.isfile(p):
        return None
    with io.open(p, encoding='utf-8') as f:
        slots = json.load(f)['slots']
    if len(slots) != 3 or not all(Z3.have_video(sl['name']) for sl in slots):
        return None
    return [(sl['name'], HERO_ALT[sl['name']]) for sl in slots]


# ---------------------------------------------------------------- code sample
def code_alpha():
    return '''import base64
import os
import requests

API_KEY = os.environ["ANYAIGC_API_KEY"]
MODEL = "gemini-nano-banana-3"

resp = requests.post(
    f"https://anyaigc.ai/v1beta/models/{MODEL}:generateContent",
    headers={"Authorization": "Bearer " + API_KEY},
    json={
        "contents": [{"role": "user", "parts": [{"text": "A brass steampunk compass game icon with a sharp outline, no white fringe, outer glow or drop shadow"}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            # background is new in Nano Banana 3 (imageConfig.background in Google's docs) and works on v1beta only.
            # Values: AUTO (default), TRANSPARENT, OPAQUE. Transparent output must be PNG
            "imageConfig": {"aspectRatio": "1:1", "imageSize": "1K", "background": "TRANSPARENT"},
        },
    },
    timeout=300,
)
resp.raise_for_status()

for part in resp.json()["candidates"][0]["content"]["parts"]:
    if "inlineData" in part:
        # Check mimeType before choosing the extension: a transparent image should be image/png
        ext = part["inlineData"]["mimeType"].split("/")[-1]
        with open("icon." + ext, "wb") as f:
            f.write(base64.b64decode(part["inlineData"]["data"]))
        print("Saved icon." + ext)'''


def codes():
    py, curl, edit, chat = E.codes(MID, '16:9', '2K')
    alpha = ('alpha', 'Transparent background', f'Python · {MID} transparent PNG', code_alpha())
    return [py, alpha, curl, edit, chat]


QS_NOTE = ('Authenticate with <code>Authorization: Bearer &lt;API Key&gt;</code>. <code>imageConfig.imageSize</code> accepts <code>1K</code>, <code>2K</code>, <code>4K</code> or <code>8K</code> and defaults to 1K. '
           '<code>response_format</code> is a platform extension: set it to <code>url</code> to get a temporary <code>fileData.fileUri</code> link (non-streaming only); leave it out to get base64. '
           'New Nano Banana 3 fields such as <code>imageConfig.background</code> and <code>imageConfig.task</code> come from the '
           f'<a href="{IMAGE_DOC}" target="_blank" rel="noopener">Google docs</a> and work on v1beta only. Follow the Google docs for exact usage. The AnyAIGC API docs currently list only the general fields, so test a small batch the first time you use them. '
           'When a request is blocked by safety filters, <code>finishReason</code> is <code>SAFETY</code> or <code>PROHIBITED_CONTENT</code> and no image is returned. Transparent-background images are blocked more often than regular ones.')

CALLOUT = ('Layer decomposition, SVG layering and 8K output can take several minutes, so set the request timeout to 300 seconds or more. '
           'Keep every turn of a multi-turn edit on the same model: Nano Banana 3 conversation history cannot be mixed with earlier Gemini image models.')

BILLING = [('Per image', 'Flat price per image, tiered by output resolution'), ('4 resolution tiers', '1K, 2K, 4K and 8K'),
           ('From price', f'from {FROM} / image'), ('Shared balance', 'One balance covers 300+ models')]


# ---------------------------------------------------------------- pricing and comparison
PRICE_HEAD = [('Resolution', False), ('Model ID', False), ('AnyAIGC price (per image)', True), ('Google list price (per image)', True)]


def price_table():
    ids = '<br>'.join(f'<code>{i}</code>' for i in M['ids'])
    rows = [(f'<th scope="row">{r} output<small>Save {tier_save(r)}% vs Google {r}</small></th><td>{ids}</td>'
             f'<td class="o-num o-hl">${p} / image</td><td class="o-num nb-off">${OFFICIAL[SLUG][r]}</td>') for r, p in USD_TIERS[SLUG]]
    return G.table('Nano Banana 3 per-image pricing by resolution (USD)', PRICE_HEAD, [(None, rows)])


PRICE_NOTE = ('Prices are in USD. The AnyAIGC price for each resolution is the lowest price in the model catalog; '
              f'live rates are in the <a href="{PRICING}">model catalog</a>. You are billed per successful request, and prompts and reference images are not charged separately. '
              'Google list prices are Standard-tier USD rates from the '
              '<a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noopener">Gemini API pricing page</a>, for reference only.')


def compare_table():
    cols = [SLUG, 'nano-banana-2.1', 'nano-banana-pro']

    def cls(s):
        return ' class="nb-cur"' if s == SLUG else ''
    head = [('', False)] + [(f'<a href="/en/models/{s}">{MODELS[s]["name"]}</a>' if s != SLUG else MODELS[s]['name'], False) for s in cols]

    def row(label, vals):
        return f'<th scope="row">{label}</th>' + ''.join(f'<td{cls(s)}>{v}</td>' for s, v in zip(cols, vals))
    rows = [
        row('AnyAIGC model ID', ['<br>'.join(f'<code>{i}</code>' for i in MODELS[s]['ids']) for s in cols]),
        row('Google name', [MODELS[s]['google'] for s in cols]),
        row('Positioning', ['Precise local edits, with native transparent backgrounds, layer decomposition and object segmentation',
                            'Upgrade to Nano Banana 2 with better image quality, text and multi-turn consistency',
                            'Reasoning-driven, pro-grade images for complex layouts and retouching']),
        row('Output resolution', ['1K / 2K / 4K / 8K', '1K / 2K / 4K', '1K / 2K / 4K']),
        row('Aspect ratios', ['14, including 1:4, 4:1, 1:8, 8:1', '14, including 1:4, 4:1, 1:8, 8:1', '10 (1:1 to 21:9)']),
        row('Reference images (up to 14)', ['10 object + 4 character', '10 object + 4 character', '6 object + 5 character + 3 style']),
        row('Google Search grounding', ['Web + image search', 'Web + image search', 'Web search']),
        row('Thinking', ['minimal / medium (default) / high', 'minimal / medium (default) / high', 'On by default, cannot be turned off']),
        row('AnyAIGC price', [tier_cell(s) for s in cols]),
        row('Google list price', [' · '.join(f'{r} ${v}' for r, v in OFFICIAL[s].items()) for s in cols]),
        row('Release', ['GA on 2026-12-08', 'Released 2026-10-06', 'Preview 2025-11-20, GA 2026-05-28']),
    ]
    return G.table('Nano Banana 3, Nano Banana 2.1 and Nano Banana Pro specs compared', head, [(None, rows)], cls='nb-compare')


COMPARE_NOTE = (f'Specs are from the <a href="{Z3.GOOGLE_MODEL_PAGE}" target="_blank" rel="noopener">Nano Banana 3 model page</a>, '
                f'the <a href="{GOOGLE_DOC["en"]}" target="_blank" rel="noopener">Gemini API image generation docs</a> and the pricing page (read 2026-12-10). '
                'Google list prices are Standard-tier USD rates. '
                f'Request fields follow the <a href="{DOCS_GEMINI}" target="_blank" rel="noopener">AnyAIGC API docs</a>.')

USES = [
    ('E-commerce', 'Product cutouts and new backgrounds', 'Pull a single product out of a photo as a transparent PNG, or change only its material or color while the packaging and text stay as they are.'),
    ('Design', 'Split a design into layers, then edit', 'Split a poster into background, element and text layers, export them as transparent PNGs, and keep editing in your design tool.'),
    ('Brand', 'Set exact colors and fonts', 'Recolor an object with a hex code and restyle text by naming a font, so a whole batch follows one brand guide.'),
    ('Games', 'Transparent icons and stickers', 'Generate icons, stickers and assets directly on a transparent background, with no cutout step. When you change a material, the outline and the transparency stay.'),
    ('Print', 'Large-format, high-resolution print', 'For artwork that gets enlarged to a large format, pick the 4K or 8K tier. At 16:9, 8K outputs 10880×6120.'),
    ('Social', 'Every platform ratio', 'Render one concept at 1:1, 4:5, 9:16 and 16:9, and also at the ultra-wide and ultra-tall 1:8 and 8:1 ratios.'),
]

def faqs():
    return [
        ('How much does the Nano Banana 3 API cost?',
         f'On AnyAIGC, Nano Banana 3 is billed per image {price_str()}. Google lists it at {official_str()} per image for 1K / 2K / 4K / 8K (Standard tier), '
         f'so the 1K price is about {SAVE}% below the Google 1K list price and the 8K price is about {tier_save("8K")}% below the Google 8K list price. You are billed per successful request.'),
        ('What is Nano Banana 3 and when was it released?',
         'Nano Banana 3 (Gemini Nano Banana 3, model ID gemini-nano-banana-3) is an image generation and editing model Google released on December 8, 2026. '
         'Google says it adds native alpha transparency, layer decomposition and object segmentation, so you can pick out an object in an image and edit it while the rest of the scene stays intact. '
         'Output is available at 1K, 2K, 4K and 8K. On the Gemini API it is generally available (GA) on the paid tier only, with no free tier.'),
        ('How is Nano Banana 3 different from Nano Banana 2.1?',
         'Google recommends Nano Banana 3 for new projects that need native alpha transparency, layer decomposition or object segmentation. Nano Banana 2.1 keeps working, and Google has not announced a shutdown date. '
         'Nano Banana 3 adds the 8K output tier. The two models share the same reference image limits (10 object + 4 character), the same 14 aspect ratios and the same thinking levels (minimal / medium / high, default medium). '
         f'To migrate from 2.1, change <code>model</code> to <code>{MID}</code> and test a small batch first. Do not switch models in the middle of a multi-turn edit.'),
        ('How do I generate a transparent PNG with Nano Banana 3?',
         'Add <code>"background": "TRANSPARENT"</code> to <code>imageConfig</code> (options: AUTO, TRANSPARENT, OPAQUE; default AUTO) and the model returns a PNG with an alpha channel. '
         'Transparent output must be PNG: asking for TRANSPARENT together with image/jpeg returns a 400 error. The field works on v1beta only. '
         'If you upload an existing transparent PNG, the model keeps the alpha channel while it changes material, color, lighting and style. It can also pull a subject out of an existing image. '
         'Google notes that semi-transparent materials give softer edges, and that transparent-background images are blocked by safety filters more often.'),
        ('Can Nano Banana 3 split an image into layers or return an editable SVG?',
         'In the Google docs, layer decomposition returns 3 to 6 full-canvas PNG layers in one request. Layer 0 is the background with the foreground removed and filled in, '
         'and the other layers are the foreground elements on transparent backgrounds, at the same position and scale as the original. These layers are raster images, not vectors. '
         'For editable vectors, set <code>imageConfig.task</code> to <code>SVG_LAYERING</code>. It returns an SVG with editable text and elements grouped together, plus a flattened PNG preview, and it supports single-turn requests only. '
         'Complex splits can take several minutes, so set the request timeout to 300 seconds or more. The number of images returned and the charge appear in the usage log in your console.'),
        ('Can Nano Banana 3 edit just one object in an image?',
         'Yes. Describe the object in text, or mark it on the image with a box or a scribble, and the model edits only that object while the rest of the scene stays the same. '
         'It can output one or more objects as transparent PNGs. For hard mask editing, Google supports a binary mask (white pixels are editable). '
         'The output size is then fixed to the base image size, and requesting 4K or 8K returns a 400 error. '
         'When a scene is crowded or has similar objects, send a second copy of the image with a red box around the target so the model does not pick the wrong one.'),
        ('Does Nano Banana 3 support 8K? Which aspect ratios?',
         'Yes. <code>imageConfig.imageSize</code> accepts <code>1K</code> (default), <code>2K</code>, <code>4K</code> or <code>8K</code>, with an uppercase K. '
         '8K is defined by pixel area: at 16:9, 8K output is 10880×6120 (about 66.6 million pixels, roughly the same area as 8192×8192). '
         f'<code>imageConfig.aspectRatio</code> supports 14 ratios: {", ".join(RATIOS_14)}. '
         'Google\'s blog calls 4K and 8K upscale options, while the Gemini API lists them as <code>imageSize</code> values with their own per-image prices. AnyAIGC follows the API tiers. '
         '8K files are large: Google says a transparent 8K PNG can reach 80 to 155 MB, so set the request timeout to 300 seconds or more.'),
        ('How many reference images does Nano Banana 3 accept, and how do I set thinking?',
         'Up to 14 reference images per request: up to 10 object images and 4 character images. There is no separate style reference slot (Nano Banana Pro has 3 style references). '
         'Set thinking with <code>generationConfig.thinkingConfig.thinkingLevel</code>: MINIMAL, MEDIUM (default) or HIGH. MINIMAL gives the lowest latency but does not turn thinking off. '
         'Use HIGH for dense layouts, multi-object segmentation and complex layer splits.'),
        *E.COMMON_FAQ,
        E.LICENSE_FAQ,
    ]


CREDIT = (f'Sample images and demo animations come from <a href="{Z3.DEEPMIND_PAGE}" target="_blank" rel="noopener">Google DeepMind</a>, '
          f'the <a href="{Z3.BLOG_PAGE}" target="_blank" rel="noopener">official Google blog</a> and the '
          f'<a href="{IMAGE_DOC}" target="_blank" rel="noopener">Gemini API docs</a> (docs content is licensed CC BY 4.0, credited here). '
          'They were generated with Nano Banana 3 and are © Google. Google\'s interactive editing demos are pre-generated results, shown for illustration only. '
          'The demo videos on this page are cut and cropped from Google\'s official videos, with a fade at the start and end. Some animations are assembled from Google\'s pre-generated images in sequence, and the text labels were added by AnyAIGC.')


def build():
    zc = Z3.build()   # 只取和语言无关的键（资源版本号、素材清单），保证和中文页同步
    dc = Z3.demo_conf()
    c = dict(
        name=zc['name'], crumb=zc['crumb'], sku=zc['sku'], currency='USD', docs=zc['docs'],
        product=f'{M["name"]} API (AnyAIGC)',
        offers=[(f'{M["name"]} {r} (per image)', p) for r, p in USD_TIERS[SLUG]],
        billing=BILLING, billing_label='Billing basics', price_tables=price_table(), price_note=PRICE_NOTE,
        costs_h3='Cost examples', costs_lead='Calculated at the price for each resolution. Check live rates in the model catalog.',
        compare_h2='Nano Banana 3 vs 2.1 and Pro', compare_lead='Resolution, capabilities, reference images and list prices in one table.',
        compare_table=compare_table(), compare_note=COMPARE_NOTE,
        uses_h2='Nano Banana 3 API use cases', uses=USES,
        qs_h2='Get started with the Nano Banana 3 API', steps=E.steps(MID), qs_note=QS_NOTE,
        family_h2='Other Nano Banana models', family_lead='Same API; change <code>model</code> to switch.',
        faq_h2='Nano Banana 3 API FAQ',
        quote='Change one thing, keep the rest.<span>Pick any object in the image and edit just that. Transparent backgrounds and layers come straight from the model.</span>',
        ver=zc['ver'], sb_ver=zc['sb_ver'],
        title=f'Nano Banana 3 API Pricing & Access | From {FROM} - AnyAIGC',
        desc=f'Nano Banana 3 API ({MID}) from {FROM} per image: transparent backgrounds, layer decomposition, 8K output and self-service invoices.',
        og_desc=f'Google Nano Banana 3 API from {FROM} per image: edit one object, transparent backgrounds, layer decomposition, up to 8K output.',
        og_alt='AnyAIGC Nano Banana 3 API pricing and access',
        keywords='Nano Banana 3 API,Nano Banana 3 API pricing,gemini-nano-banana-3,Gemini Nano Banana 3 API,Nano Banana 3 API access,Nano Banana 3 transparent background,Nano Banana 3 layer decomposition,Nano Banana 3 8K,Nano Banana 3 vs 2.1,Nano Banana 3 API key,Nano Banana 3 API for business,Nano Banana API for business,AnyAIGC',
        product_desc=f'Access Google Nano Banana 3 ({MID}) image generation and editing through AnyAIGC, billed per image and compatible with Gemini generateContent.',
        eyebrow='Google · Nano Banana 3', h1=f'Nano Banana 3 API<small>{MID}</small>',
        lead=f"<strong>From {FROM} per image</strong>, about {SAVE}% below Google's 1K list price.",
        lead_sub='Pick any object in the image and edit just that, while the rest stays the same. Native transparent backgrounds, layer decomposition and output up to 8K. Flat per-image pricing by resolution, so costs are easy to plan.',
        facts=[('From', f'{FROM} / image'), ('vs Google 1K', f'Save {SAVE}%'), ('Output', 'Up to 8K'), ('Transparent', 'Alpha PNG'), ('Enterprise', 'Self-service invoices')],
        hero_imgs=zc['hero_imgs'],
        about_h2='What is Nano Banana 3',
        about_ps=['Nano Banana 3 is an image generation and editing model Google released on December 8, 2026. Its official name is Gemini Nano Banana 3. This generation focuses on precise editing: pick any object in the image and edit just that, while the rest stays intact. '
                  'It also adds native transparent backgrounds, layer decomposition and object segmentation, with output up to 8K.',
                  f'On AnyAIGC the model ID is <code>{MID}</code>, billed per image by output resolution: {tier_str()}. Live prices are in the <a href="{PRICING}">model catalog</a>.'],
        spec=[('Model ID', f'<code>{MID}</code>'), ('Output', '1K / 2K / 4K / 8K (default 1K)'), ('Aspect ratios', '14, including 1:4, 4:1, 1:8, 8:1'),
              ('References', 'Up to 14 (10 object + 4 character)'), ('Thinking', 'minimal / medium (default) / high'),
              ('New in 3', 'Transparent background · Layer decomposition · Object segmentation · SVG layering'),
              ('Endpoints', 'generateContent · chat/completions')],
        features_h2='What Nano Banana 3 can do',
        features=[
            Z3.feature('edit', 'Edit one object, leave the rest alone',
                       'Select one object by tapping it, drawing a box or describing it in one line, and change only that. Lighting, background and other objects stay as they were, and you can keep editing over several turns.', 'nb3-edit-frog'),
            Z3.feature('transparent', 'Native transparent backgrounds',
                       'Generate PNG stickers, icons and assets with an alpha channel straight from a prompt, or pull the subject out of an existing image. When you change material or color, the outline and the transparency stay.', 'nb3-doc-compass', doc=True),
            Z3.feature('layers', 'Split one image into layers',
                       'Split a poster or design into full-canvas background, element and text layers. The hidden background is filled in, and every layer can be moved, deleted or exported on its own.', 'nb3-doc-layers-kyoto', doc=True),
        ],
        price_h2='Nano Banana 3 API pricing',
        price_lead=f"Billed per image by output resolution: {tier_str()}. Against Google's list price, that is about {SAVE}% less at 1K, 2K and 4K and about {tier_save('8K')}% less at 8K. Live prices are in the model catalog.",
        costs=[('1,000 product shots', *cost_tier(1000, '1K'), f'Google 1K list price: {google_tier(1000, "1K")}'),
               ('200 transparent-background assets', *cost_tier(200, '2K'), 'PNG output, no cutout step'),
               ('20 8K images', *cost_tier(20, '8K'), f'Google 8K list price: {google_tier(20, "8K")}')],
        gallery_h2='Nano Banana 3 samples', gallery_lead='These samples were published by Google on its official pages and in its docs, and were generated with Nano Banana 3.',
        gallery=zc['gallery'],
        codes=codes(), callout=CALLOUT, faqs=faqs(),
        final_h2='Start building with Nano Banana 3',
        final_p=f'Sign up for 5 million free tokens. From {FROM} per image, with transparent backgrounds, layer decomposition and 8K all on one key.',
        credit=CREDIT,
        extra_css=zc['extra_css'], extra_js=zc['extra_js'],
    )
    hv = hero_videos()
    if hv:
        c['hero_videos'] = hv
    if dc.get('demos'):
        c['demos'] = [(n, *DEMO_EN[n], None, wide) for n, _t, _d, _p, wide in dc['demos'] if Z3.have_video(n)]
        c['demos_h2'] = 'Editing demos'
        c['demos_lead'] = 'Animated demos published by Google. Each one shows a single element changing while the rest of the image stays the same.'
    return c
