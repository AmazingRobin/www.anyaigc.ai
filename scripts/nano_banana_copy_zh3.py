# Nano Banana 3 专题页中文文案（只有中文页，用户 2026-12-10 要求先审中文再做多语言）。被 nano_banana_copy_zh.build 调用。
# 事实来源：ai.google.dev（模型页、image-generation、pricing、changelog）、deepmind.google、blog.google、cloud.google.com，
# 调研原文在 drafts/nano-banana-3/*.json（被 .gitignore 忽略）。AnyAIGC 侧：模型广场最低价与分辨率档位、docs.anyaigc.ai 通用 Gemini 图片接口页。
# 价格（用户 2026-12-10 确认）：1K / 2K / 4K 与 Nano Banana 2.1 同价，8K 每张 ¥0.45。
# 没有写的（没有出处或 AnyAIGC 是否开放没确认）：并发数、图层拆分与多图输出的计费方式、联网搜索是否透传、SLA。
import io
import json
import os

from nano_banana_data import (CNY, OFFICIAL, MODELS, SUPPORT, PRICING, DOCS_GEMINI, GOOGLE_DOC, RATIOS_14, cny_of, S3)
import nano_banana_layout as G
import nano_banana_copy_zh as Z

NL = '\n'
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = S3
M = MODELS[SLUG]
MID = M['ids'][0]
GOOGLE_MODEL_PAGE = 'https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3'
DEEPMIND_PAGE = 'https://deepmind.google/models/nano-banana/nano-banana-3/'
BLOG_PAGE = 'https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/'
IMAGE_DOC = 'https://ai.google.dev/gemini-api/docs/image-generation'


def disc(res):
    """AnyAIGC 价 ÷ Google 官方价（按 1 美元 = 6.7 元折算），写成「折」，保留 1 位小数，向「更保守」的方向进位（折数不往小取）"""
    from decimal import Decimal, ROUND_CEILING
    mine = Decimal(dict(CNY[SLUG])[res])
    off = Decimal(OFFICIAL[SLUG][res]) * Decimal('6.7')
    return str((mine / off * 10).quantize(Decimal('0.1'), rounding=ROUND_CEILING))


D1, D4, D8 = disc('1K'), disc('4K'), disc('8K')   # 3.6 / 3.7 / 2.0；2K 与 1K 相同
assert disc('2K') == D1


# ---------------------------------------------------------------- 演示视频（官方动图，由 scripts/nano_banana_demos.json 登记；没有登记就退回静态图）
def demo_conf():
    p = os.path.join(HERE, 'nano_banana_demos.json')
    if not os.path.isfile(p):
        return {'feature_video': {}, 'demos': []}
    with io.open(p, encoding='utf-8') as f:
        return json.load(f)


def have_video(name):
    return bool(name) and os.path.isfile(os.path.join(os.path.dirname(HERE), 'assets', 'models', 'nano-banana', name + '.mp4'))


def hero_videos():
    """首屏右侧的三个视频（一大两小）：scripts/nano_banana_hero.json 的 slots，三个 mp4 都已转码才启用，否则返回 None（页面退回图片拼图）。"""
    p = os.path.join(HERE, 'nano_banana_hero.json')
    if not os.path.isfile(p):
        return None
    with io.open(p, encoding='utf-8') as f:
        slots = json.load(f)['slots']
    if len(slots) != 3 or not all(have_video(sl['name']) for sl in slots):
        return None
    return [(sl['name'], sl['alt']) for sl in slots]


def feature(key, title, text, still, doc=False):
    v = demo_conf()['feature_video'].get(key)
    opt = {'doc': doc}
    if have_video(v):
        opt['video'] = v
    return (title, text, still, opt)


# ---------------------------------------------------------------- 代码示例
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
        "contents": [{"role": "user", "parts": [{"text": "一枚黄铜蒸汽朋克风格的罗盘游戏图标，轮廓锐利，没有白边、外发光和投影"}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            # background 是 Nano Banana 3 新增的字段（Google 官方文档里的 imageConfig.background），只在 v1beta 可用。
            # 取值 AUTO（默认）、TRANSPARENT、OPAQUE；透明背景只能输出 PNG
            "imageConfig": {"aspectRatio": "1:1", "imageSize": "1K", "background": "TRANSPARENT"},
        },
    },
    timeout=300,
)
resp.raise_for_status()

for part in resp.json()["candidates"][0]["content"]["parts"]:
    if "inlineData" in part:
        # 先看 mimeType 再决定扩展名：透明背景应该是 image/png
        ext = part["inlineData"]["mimeType"].split("/")[-1]
        with open("icon." + ext, "wb") as f:
            f.write(base64.b64decode(part["inlineData"]["data"]))
        print("已保存 icon." + ext)'''


def codes():
    base = Z.codes(MID, '16:9', '2K')
    py, curl, edit, chat = base
    alpha = ('alpha', '透明背景', f'Python · {MID} 透明背景 PNG', code_alpha())
    return [py, alpha, curl, edit, chat]


QS_NOTE = ('请求头用 <code>Authorization: Bearer &lt;API Key&gt;</code>。<code>imageConfig.imageSize</code> 支持 <code>1K</code>、<code>2K</code>、<code>4K</code>、<code>8K</code>，默认 1K；'
           '<code>response_format</code> 是平台扩展字段，填 <code>url</code> 时返回 <code>fileData.fileUri</code> 临时链接（仅非流式），不填默认返回 base64。'
           '<code>imageConfig.background</code>、<code>imageConfig.task</code> 这类 Nano Banana 3 新增字段来自 '
           f'<a href="{IMAGE_DOC}" target="_blank" rel="noopener">Google 官方文档</a>，只在 v1beta 可用，具体写法以官方文档为准；AnyAIGC 的接口文档目前只列出通用字段，首次使用建议先小批量测试。'
           '安全策略拦截时 <code>finishReason</code> 为 <code>SAFETY</code> 或 <code>PROHIBITED_CONTENT</code>，不返回图片，透明背景图片被拦截的概率比普通图片更高。')

CALLOUT = ('图层拆分、SVG 分层和 8K 出图都可能要几分钟，请把请求超时设成 300 秒以上。多轮编辑要始终使用同一个型号，Nano Banana 3 的多轮历史不能和更早的 Gemini 图像模型混用。')

BILLING = [('按张计费', '按出图分辨率分档，固定单价'), ('4 档分辨率', '1K、2K、4K、8K'),
           ('起步价', f'1K ¥{CNY[SLUG][0][1]} / 张'), ('余额通用', '同一余额可调用 300+ 模型')]

# ---------------------------------------------------------------- 对比表
def compare_table():
    cols = [SLUG, 'nano-banana-2.1', 'nano-banana-pro']
    cur = SLUG

    def cls(s):
        return ' class="nb-cur"' if s == cur else ''
    head = [('', False)] + [(f'<a href="/zh/models/{s}">{MODELS[s]["name"]}</a>' if s != SLUG else MODELS[s]['name'], False) for s in cols]

    def row(label, vals):
        return f'<th scope="row">{label}</th>' + ''.join(f'<td{cls(s)}>{v}</td>' for s, v in zip(cols, vals))

    def prices(s):
        return '<br>'.join(f'{r} <strong>¥{p}</strong>' for r, p in CNY[s])

    rows = [
        row('AnyAIGC 模型名', ['<br>'.join(f'<code>{i}</code>' for i in MODELS[s]['ids']) for s in cols]),
        row('Google 官方名', [MODELS[s]['google'] for s in cols]),
        row('定位', ['精准局部编辑，原生透明背景、图层拆分和物体分割', 'Flash 级速度的主力生图模型', '推理驱动的专业级生图，适合复杂排版和精修']),
        row('输出分辨率', ['1K / 2K / 4K / 8K', '1K / 2K / 4K', '1K / 2K / 4K']),
        row('宽高比', ['14 种，含 1:4、4:1、1:8、8:1', '14 种，含 1:4、4:1、1:8、8:1', '10 种（1:1 到 21:9）']),
        row('参考图（最多 14 张）', ['物体 10 张 + 角色 4 张', '物体 10 张 + 角色 4 张', '物体 6 张 + 角色 5 张 + 风格 3 张']),
        row('透明背景、图层拆分、物体分割', ['支持', '官方建议需要这些能力时改用 Nano Banana 3', '官方未列出']),
        row('Google 搜索 grounding', ['网页 + 图片搜索', '网页 + 图片搜索', '网页搜索']),
        row('思考（Thinking）', ['minimal / medium（默认）/ high', 'minimal / medium（默认）/ high', '默认开启，不可关闭']),
        row('AnyAIGC 价格', [prices(s) for s in cols]),
        row('Google 官方价', [' · '.join(f'{r} {cny_of(v)}' for r, v in OFFICIAL[s].items()) for s in cols]),
        row('发布时间', ['2026-12-08 正式版', '2026-10-06', '2025-11-20 预览，2026-05-28 正式版']),
    ]
    return G.table('Nano Banana 3、Nano Banana 2.1 与 Nano Banana Pro 参数对比', head, [(None, rows)], cls='nb-compare')


COMPARE_NOTE = (f'参数引自 Google <a href="{GOOGLE_MODEL_PAGE}" target="_blank" rel="noopener">Nano Banana 3 模型页</a>、'
                f'<a href="{IMAGE_DOC}" target="_blank" rel="noopener">Gemini API 图片生成文档</a>与定价页（2026-12-10 读取）。'
                f'Google 官方价取 Standard 档，按 1 美元 = 6.7 元折算。调用字段以 <a href="{DOCS_GEMINI}" target="_blank" rel="noopener">AnyAIGC API 文档</a>为准。')

USES = [
    ('电商', '商品抠图与换背景', '从实拍图里只抠出某一件商品，输出透明背景的 PNG；也可以只改商品的材质或颜色，包装和文字保持不变。'),
    ('设计', '拆图层再编辑', '把一张海报拆成背景、元素和文字几个图层，导出透明 PNG，在设计软件里继续移动和调整。'),
    ('品牌', '指定色值和字体', '用十六进制色值给物体换色，用字体名称改文字风格，让一批图保持同一套品牌规范。'),
    ('游戏', '透明背景图标与贴纸', '直接生成带透明背景的图标、贴纸和素材，不用再抠图；改材质时保留轮廓和透明通道。'),
    ('印刷', '大幅面与高分辨率物料', '需要放大到大幅面的画面，可以直接选 4K 或 8K 档位，8K 按 16:9 输出 10880×6120。'),
    ('社媒', '多平台比例', '同一个创意按 1:1、4:5、9:16、16:9 分别出图，也支持 1:8、8:1 的超宽超长比例。'),
]

FAMILY_ITEMS = [
    ('nano-banana', '总览', 'Nano Banana 全系', '型号的价格与参数对比'),
    (SLUG, '最新', 'Nano Banana 3', f'透明背景、图层拆分、8K · 1K ¥{CNY[SLUG][0][1]} / 张起'),
    ('nano-banana-2.1', '', 'Nano Banana 2.1', f'Nano Banana 2 的升级版 · 1K ¥{CNY["nano-banana-2.1"][0][1]} / 张'),
    ('nano-banana-pro', '专业', 'Nano Banana Pro', f'4K 精修与复杂排版 · 1K/2K ¥{CNY["nano-banana-pro"][0][1]} / 张'),
    ('nano-banana-2', '', 'Nano Banana 2', f'Gemini 3.1 Flash Image · 1K/2K ¥{CNY["nano-banana-2"][0][1]} / 张'),
]


def faqs():
    p = CNY[SLUG]
    price_line = '、'.join(f'{r} 每张 ¥{v}' for r, v in p)
    official = '、'.join(f'{r} {cny_of(OFFICIAL[SLUG][r])}' for r, _ in p)
    return [
        ('Nano Banana 3 API 多少钱？',
         f'AnyAIGC 上 Nano Banana 3 按张计费：{price_line}，1K / 2K / 4K 与 Nano Banana 2.1 同价。Google 官方价为 {official} 每张（美元价按 6.7 折算），'
         f'1K、2K 约官方 {D1} 折，4K 约官方 {D4} 折，8K 约官方 {D8} 折。按成功提交计费，实时价格以模型广场为准。'),
        ('Nano Banana 3 是什么？什么时候发布的？',
         'Nano Banana 3（Gemini Nano Banana 3，模型名 gemini-nano-banana-3）是 Google 在 2026 年 12 月 8 日发布的图像生成与编辑模型。Google 官方说明它具备原生 alpha 透明度、图层拆分和对象分割，'
         '可以选中画面里的物体单独修改而保持其余部分不变，输出支持 1K、2K、4K 和 8K。它在 Gemini API 上是正式版（GA），只有付费层，没有免费层。'),
        ('Nano Banana 3 和 Nano Banana 2.1 有什么区别？',
         'Google 官方的建议是：新项目需要原生透明背景、图层拆分或对象分割时，用 Nano Banana 3；Nano Banana 2.1 继续可用，官方没有公布停用日期。'
         'Nano Banana 3 还多了 8K 输出档位。两者在 AnyAIGC 上的 1K、2K、4K 单价相同，参考图上限（物体 10 张 + 角色 4 张）、14 种宽高比和思考档位（minimal / medium / high，默认 medium）也相同，'
         f'从 2.1 迁移时，先把 <code>model</code> 换成 <code>{MID}</code> 再小批量测试；同一段多轮编辑不要中途换型号。'),
        ('Nano Banana 3 怎么生成透明背景的 PNG？',
         '在 <code>imageConfig</code> 里加 <code>"background": "TRANSPARENT"</code>（可选 AUTO、TRANSPARENT、OPAQUE，默认 AUTO），模型会输出带 alpha 通道的 PNG。'
         '透明背景只能输出 PNG，把 TRANSPARENT 和 image/jpeg 一起请求会返回 400；这个字段只在 v1beta 可用。也可以上传已有的透明 PNG，模型改材质、颜色、光线和风格时会保留 alpha 通道，'
         '或者直接从现有图片里把主体抠出来。官方提示半透明材质的边缘会偏软，透明背景图片被安全策略拦截的概率也更高。'),
        ('Nano Banana 3 能拆图层、输出可编辑的 SVG 吗？',
         'Google 官方文档里，图层拆分一次请求返回 3 到 6 张整画幅的 PNG：第 0 层是补全后的不透明背景，其余是透明背景的前景元素，位置和比例与原图一致。这些图层是位图，不是矢量。'
         '需要可编辑的矢量时，把 <code>imageConfig.task</code> 设为 <code>SVG_LAYERING</code>，会返回文字可编辑、按元素编组的 SVG，另附一张合并后的 PNG 预览，只支持单轮请求。'
         '复杂的拆分可能要几分钟，请求超时建议设 300 秒以上。返回的图片张数和扣费以控制台的调用明细为准。'),
        ('可以只改图里的某一个物体吗？',
         '可以。用文字描述、在图上画框或涂画标记，让模型只改其中一个物体，其余画面保持不变；也可以把单个或多个物体输出成透明背景的 PNG。'
         '官方还支持用二值蒙版做硬性局部编辑（白色为可编辑区域），此时输出尺寸固定为底图尺寸，请求 4K 或 8K 会返回 400。物体相似、画面拥挤时，同时传一张带红框标记的图，能避免选错。'),
        ('Nano Banana 3 支持 8K 吗？支持哪些比例？',
         '支持。<code>imageConfig.imageSize</code> 可选 <code>1K</code>（默认）、<code>2K</code>、<code>4K</code>、<code>8K</code>，K 要大写，官方没有列 512px 档位。8K 按像素面积定义，'
         f'16:9 的 8K 输出是 10880×6120（约 6,660 万像素，面积等同 8192×8192）。<code>imageConfig.aspectRatio</code> 官方列了 14 种：{"、".join(RATIOS_14)}。'
         'Google 博客把原生输出写成 1K 和 2K、4K 和 8K 是放大选项，而 API 文档把 4K、8K 当作 imageSize 取值并按张定价，AnyAIGC 按 API 文档的档位计价。'
         '8K 文件很大，官方提到带透明通道的 8K PNG 可达 80 到 155 MB，请求超时建议设 300 秒以上。'),
        ('能上传几张参考图？思考档位怎么设？',
         '一次请求最多 14 张参考图：最多 10 张物体图和 4 张角色图，没有单独的风格参考位（Nano Banana Pro 才有 3 张风格参考）。思考档位用 <code>generationConfig.thinkingConfig.thinkingLevel</code> 设置，'
         '可选 MINIMAL、MEDIUM（默认）、HIGH：MINIMAL 延迟最低，但不会关闭思考；密集版式、多物体分割和复杂的图层拆分建议用 HIGH。'),
        ('国内能直接调用吗？需要 Google 账号吗？',
         'AnyAIGC 的接口地址是 <code>https://anyaigc.ai</code>，面向国内网络优化，通常无需额外代理，也不需要 Google 账号和海外信用卡；同一个 Key 还能调用平台上 300+ 其他模型。'),
        *Z.COMMON_FAQ,
        ('生成的图片可以商用吗？有水印吗？',
         '图片的使用权和内容政策以 Google 官方条款为准。Google 会在 Nano Banana 3 生成的图片里加入不可见的 SynthID 数字水印，并附带 C2PA 内容凭证，画面上看不到水印。'
         'AnyAIGC 只提供 API 调用通道，不额外限制你对生成结果的使用；涉及人物肖像、品牌商标等内容时，请自行确认授权。'),
    ]


CREDIT = (f'示例图和演示动画来自 <a href="{DEEPMIND_PAGE}" target="_blank" rel="noopener">Google DeepMind</a>、'
          f'<a href="{BLOG_PAGE}" target="_blank" rel="noopener">Google 官方博客</a>和 '
          f'<a href="{IMAGE_DOC}" target="_blank" rel="noopener">Gemini API 文档</a>（文档内容按 CC BY 4.0 署名），由 Nano Banana 3 生成，版权归 Google 所有。官方的交互式编辑演示是预先生成的结果，仅作示意。本页的演示视频由官方视频截取、裁剪并做了首尾淡入淡出，部分动画由官方预生成的图片按顺序拼接，文字标签为本站添加。')


def build():
    dc = demo_conf()
    price_line = '、'.join(f'{r} ¥{v}' for r, v in CNY[SLUG])
    f1 = CNY[SLUG][0][1]
    c = dict(
        name=M['name'], crumb=M['name'], sku=MID, currency='CNY', docs=DOCS_GEMINI,
        product=f'{M["name"]} API（AnyAIGC）',
        offers=[(f'{M["name"]} {r}（每张）', v) for r, v in CNY[SLUG]],
        billing=BILLING, billing_label='计费要点', price_tables=Z.price_table([SLUG]), price_note=Z.PRICE_NOTE,
        costs_h3='成本示例', costs_lead='按上表单价直接相加，不含其他费用。',
        compare_h2='Nano Banana 3 与 2.1、Pro 对比', compare_lead='分辨率、能力、参考图数量和价格放在一张表里。', compare_table=compare_table(), compare_note=COMPARE_NOTE,
        uses_h2='Nano Banana 3 API 使用场景', uses=USES,
        qs_h2='快速接入 Nano Banana 3 API', steps=Z.steps(MID), qs_note=QS_NOTE,
        family_h2='Nano Banana 系列其他型号', family_lead='接口相同，换 <code>model</code> 即可切换。', family_items=FAMILY_ITEMS,
        faq_h2='Nano Banana 3 API 常见问题',
        quote='改一处，其余不动。<span>选中画面里的任意物体单独修改，也能直接输出透明背景和图层。</span>',
        ver='20261126', sb_ver='20261125',   # 和现有 Nano Banana 页面一致（它们的资源版本号后来改过）
        title=f'Nano Banana 3 API 价格与接入｜约官方 {D1} 折 - AnyAIGC',
        desc=f'Nano Banana 3 API（{MID}）支持透明背景、图层拆分、只改选中物体和 8K 出图，1K 每张 ¥{f1}，约官方 {D1} 折，支持对公转账与增值税专票。',
        og_desc=f'Google Nano Banana 3 API：透明背景、图层拆分、只改选中物体，1K ¥{f1} / 张，约官方 {D1} 折，最高 8K 出图。',
        og_alt='AnyAIGC Nano Banana 3 API 价格与接入',
        keywords='Nano Banana 3 API,Nano Banana 3 API 价格,gemini-nano-banana-3,Nano Banana 3 接入,Nano Banana 3 透明背景,Nano Banana 3 图层拆分,Nano Banana 3 8K,Nano Banana 3 vs 2.1,Nano Banana 3 API key,Nano Banana API key 国内,Nano Banana 3 API 企业,Nano Banana 3 API 发票,Nano Banana 3 中转,AnyAIGC',
        product_desc=f'通过 AnyAIGC 调用 Google Nano Banana 3（{MID}）图像生成与编辑模型，按张计费，兼容 Gemini generateContent。',
        eyebrow='Google · Nano Banana 3', h1=f'Nano Banana 3 API<small>{MID}</small>',
        lead=f'<strong>1K 每张 ¥{f1}</strong>，约官方 {D1} 折。',
        lead_sub='选中画面里的任意物体单独修改，其余保持不变；原生透明背景、图层拆分，输出最高 8K。按分辨率固定单价，成本一眼算清。',
        facts=[('1K', f'¥{f1} / 张'), ('2K', f'¥{CNY[SLUG][1][1]}'), ('4K', f'¥{CNY[SLUG][2][1]}'), ('8K', f'¥{CNY[SLUG][3][1]}'), ('透明背景', '原生 PNG'), ('企业', '对公 · 专票')],
        hero_imgs=('nb3-edit-frog', 'nb3-layers-hat', 'nb3-resolution-peacock'),
        about_h2='Nano Banana 3 是什么',
        about_ps=['Nano Banana 3 是 Google 在 2026 年 12 月 8 日发布的图像生成与编辑模型，官方名为 Gemini Nano Banana 3。这一代把重点放在精准编辑上：选中画面里的任意物体单独修改，其余部分保持不变；'
                  '同时新增原生透明背景、图层拆分和对象分割，输出分辨率最高到 8K。',
                  f'在 AnyAIGC 上，模型名是 <code>{MID}</code>，按出图分辨率按张计费：{price_line}。1K、2K、4K 与 Nano Banana 2.1 同价，不需要 Google 账号和海外信用卡，国内网络可直接调用。'],
        spec=[('模型名', f'<code>{MID}</code>'), ('输出分辨率', '1K / 2K / 4K / 8K（默认 1K）'), ('宽高比', '14 种，含 1:4、4:1、1:8、8:1'),
              ('参考图', '最多 14 张（物体 10 + 角色 4）'), ('思考', 'minimal / medium（默认）/ high'), ('新增能力', '透明背景 · 图层拆分 · 物体分割 · SVG 分层'),
              ('接口', 'generateContent · chat/completions')],
        features_h2='Nano Banana 3 能做什么',
        features=[
            feature('edit', '只改选中的物体，其余不动',
                    '用点选、涂画、画框或一句话描述选中画面里的一个物体，只改这一处，光线、背景和其他物体保持原样；还能多轮连续修改。', 'nb3-edit-frog'),
            feature('transparent', '原生透明背景',
                    '直接生成带 alpha 通道的 PNG 贴纸、图标和素材，也能把现有图片里的主体抠出来；改材质和颜色时会保留轮廓和透明通道。', 'nb3-doc-compass', doc=True),
            feature('layers', '一张图拆成图层',
                    '把海报或设计稿拆成背景、元素和文字几个整画幅图层，被挡住的背景会补全，每一层都可以移动、删除或单独导出。', 'nb3-doc-layers-kyoto', doc=True),
        ],
        price_h2='Nano Banana 3 API 价格',
        price_lead=f'按张计费，单价按出图分辨率分为 1K、2K、4K、8K 四档，1K、2K、4K 与 Nano Banana 2.1 同价，对比 Google 官方价，1K、2K 约官方 {D1} 折，8K 约官方 {D8} 折。',
        costs=[('1,000 张商品图', f'1K，1,000 × ¥{f1}', f'¥{round(1000 * float(f1))}', '日常批量出图'),
               ('200 张透明背景素材', f'2K，200 × ¥{CNY[SLUG][1][1]}', f'¥{round(200 * float(CNY[SLUG][1][1]))}', '输出 PNG，不用再抠图'),
               ('20 张 8K 大图', f'8K，20 × ¥{CNY[SLUG][3][1]}', f'¥{round(20 * float(CNY[SLUG][3][1]))}', f'Google 官方约 ¥{round(20 * float(OFFICIAL[SLUG]["8K"]) * 6.7)}')],
        gallery_h2='Nano Banana 3 示例', gallery_lead='下面是 Google 在官方页面和文档里发布的示例图，由 Nano Banana 3 生成。',
        gallery=['nb3-layers-hat', 'nb3-transparent-stickers', 'nb3-doc-espresso', 'nb3-resolution-peacock', 'nb3-knowledge-pencil', 'nb3-brand-vinyl'],
        codes=codes(), callout=CALLOUT, faqs=faqs(),
        final_h2='现在开始调用 Nano Banana 3', final_p=f'注册即送 500 万 Token 试用额度，1K 每张 ¥{f1}，透明背景、图层拆分、8K 一个 Key 都能用。',
        credit=CREDIT,
        extra_css='<link rel="stylesheet" href="/assets/models/nano-banana-3.css?v=20261210">\n',
        extra_js='<script src="/assets/models/nano-banana-3.js?v=20261210" defer></script>\n',
    )
    hv = hero_videos()
    if hv:
        c['hero_videos'] = hv
        # 首屏大视频的封面图是页面最大的内容，提前预加载（视频本身在 JS 里设置 src，不影响首屏渲染）
        c['extra_css'] += f'<link rel="preload" as="image" href="/assets/models/nano-banana/{hv[0][0]}.webp" type="image/webp" fetchpriority="high">' + NL
    if dc.get('demos'):
        c['demos'] = [tuple(x) for x in dc['demos'] if have_video(x[0])]
        c['demos_h2'] = '编辑过程演示'
        c['demos_lead'] = '下面是 Google 官方发布的演示动画，看一眼就能明白「只改选中的部分」和透明背景、图层拆分是怎么回事。'
    return c
