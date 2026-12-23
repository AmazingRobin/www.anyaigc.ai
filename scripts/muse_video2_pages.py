# 生成 Muse Video 2.0 专题页（中英文各 1 页）：python scripts/muse_video2_pages.py
# 只写 {zh,en}/models/muse-video-2-0.html，不碰 Muse Video（1.0）页：muse_video_pages.py 和这个脚本互不影响。
# 版块函数复用 scripts/muse_image_pages.py（head / nav / about / uses / why / quickstart / enterprise / faq / final / footer），
# 样式复用 assets/models/muse-image.css + muse-video.css，再加 2.0 页自己的 muse-video-2-0.css。
# 写完之后按顺序补跑（都带 slug，别不带参数运行）：
#   python scripts/payments.py muse-video-2-0 && python scripts/trust.py muse-video-2-0
#   python scripts/i18n/overseas.py muse-video-2-0 && python scripts/i18n/china_faq.py muse-video-2-0 && python scripts/i18n/china_body.py muse-video-2-0
#
# 事实出处（2026-12-23 读取）：
#   价格：AnyAIGC 模型广场弹窗 muse-video-2.0，分组价「按视频时间计费 $0.0412 / 秒」，无分档；汇率取 /api/status 的 usd_exchange_rate = 6.69152。
#         /api/pricing 把它标成 quota_type=1（按次），pricing_dump.py 因此写成「按次」，其实是每秒；以弹窗为准。
#   官方价：Meta 开发者文档 dev.meta.ai/docs/pricing-rate-limits：生成视频 $0.08 / 秒。（输入视频官方同价；AnyAIGC 是否另计未确认，页面不写）
#   接口：AnyAIGC 文档「创建视频 muse-video」POST /v1/videos、「查询视频 muse-video」GET /v1/videos/{id}。
#         字段只写文档里有的：model / prompt / seconds / size / input_reference（2.0 是参考图）/ reference_videos / resolution。
#         官方的 previous_video、reference_audios、ratio 在 AnyAIGC 文档里没有，代码示例里不写。
#   能力、规格：Meta 开发者文档 dev.meta.ai/docs/muse-video 和研究博客 research.meta.ai/blog/muse-video2-and-image2。
#   示例视频：研究博客（见 scripts/muse_video2_demos.json）；3 条外链 dev.meta.ai 模型页的固定地址，4 条转码后放 assets/models/muse-video-2-0/。
#   用户 2026-12-23 确认：标题写「约官方 5.2 折」、并发不限、能力范围和字段 AnyAIGC 都支持、示例视频 3 条外链加几条放站内。
import html
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse_image_pages as B  # noqa: E402  共用 head / nav / section / enterprise / faq / final / footer

ROOT = B.ROOT
NL = '\n'
SLUG = 'muse-video-2-0'
NAME = 'Muse Video 2.0'
MODEL = 'muse-video-2.0'
DATE = '2026-12-23'
VER = '20261223'      # 视频和封面文件版本
UI_VER = '20261223'   # muse-video.css / muse-video-2-0.css / muse-video.js 的版本
RATE = 6.69152        # /api/status usd_exchange_rate（2026-12-23）
USD = '0.0412'        # 每秒（模型广场弹窗）
OFFICIAL = '0.08'     # Meta 官方生成视频价，每秒
CNY = f'{float(USD) * RATE:.2f}'                # 0.28
OFFICIAL_CNY = f'{float(OFFICIAL) * RATE:.2f}'  # 0.54
ZHE = '5.2'           # 用户指定的写法：约官方 5.2 折
SAVE = '48'           # 英文页对应的 Save 48%
SITE, REG, PRICING, SUPPORT = B.SITE, B.REG, B.PRICING, B.SUPPORT
DOC_VIDEO = 'https://dev.meta.ai/docs/muse-video'
DOC_PRICE = 'https://dev.meta.ai/docs/pricing-rate-limits'
BLOG = 'https://research.meta.ai/blog/muse-video2-and-image2'
DOCS_CREATE = 'https://docs.anyaigc.ai/reference/v1/videos?leaf=c%3A1793756879519'

with io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'muse_video2_demos.json'), encoding='utf-8') as f:
    DEMOS = {d['id']: d for d in json.load(f)}
HERO = 'c30-clay'


def cost(sec, lang):
    v = sec * float(USD) * (RATE if lang == 'zh' else 1)
    return f'¥{v:.2f}' if lang == 'zh' else (f'${v:.3f}'.rstrip('0').rstrip('.') if v < 1 else f'${v:.2f}')


def vid(d, label, lang, eager=False, hero=False):
    """示例视频。本地的带封面和声音，外链的直接引用官方地址（preload=none，滚到附近才请求）。"""
    local = d['kind'] == 'local'
    src = f"{d['src']}?v={VER}" if local else d['src']
    poster = f"{d['poster']}?v={VER}" if local else d['poster']
    if hero:
        attrs = 'autoplay muted loop playsinline preload="auto" aria-hidden="true"'
    else:
        attrs = f'controls playsinline preload="{"metadata" if eager else "none"}" aria-label="{html.escape(label, quote=True)}"'
    return (f'<video src="{src}" poster="{poster}" width="{d["width"]}" height="{d["height"]}" {attrs}></video>')


# ---------------- 代码示例（只用 AnyAIGC 文档里有的字段） ----------------
PROMPT = {'zh': '清晨的海边小镇，一只橘猫沿着石阶慢慢走下来，海浪声和远处的海鸥叫声，电影感',
          'en': 'A small seaside town at dawn, an orange cat strolls down stone steps, sound of waves and distant gulls, cinematic'}
EDIT_PROMPT = {'zh': '把视频里的画面改成水彩风格，保持镜头运动不变', 'en': 'Restyle the video as a watercolor painting and keep the camera motion unchanged'}
CMT = {
    'zh': dict(sec='4–30 的整数，必填，按这个秒数计费；字段名是 seconds，不是 duration', size='1280x720 横屏 或 720x1280 竖屏，请明确传入',
               poll='建议每 10–20 秒查询一次', fail='失败自动退款', ref='参考图 URL：人物、产品或风格参考', vref='参考视频 URL 数组，建议只传 1 个'),
    'en': dict(sec='integer 4-30, required, billed on this value; the field is seconds, not duration', size='1280x720 landscape or 720x1280 portrait, pass it explicitly',
               poll='poll every 10-20 seconds', fail='failed tasks are refunded automatically', ref='reference image URL: a character, product or style', vref='reference video URLs, one is recommended'),
}


def code_py(lang):
    c = CMT[lang]
    return f'''import os
import time
import requests

API = "https://anyaigc.ai/v1/videos"
HEADERS = {{"Authorization": "Bearer " + os.environ["ANYAIGC_API_KEY"]}}

task = requests.post(API, headers=HEADERS, json={{
    "model": "{MODEL}",
    "prompt": "{PROMPT[lang]}",
    "seconds": 10,  # {c['sec']}
    "size": "1280x720",  # {c['size']}
}}, timeout=60).json()
print(task["id"], task["status"])  # queued

while True:
    time.sleep(15)  # {c['poll']}
    job = requests.get(f"{{API}}/{{task['id']}}", headers=HEADERS, timeout=30).json()
    print(job["status"], job.get("progress"))
    if job["status"] in ("completed", "failed"):  # {c['fail']}
        break
print(job)'''


def code_curl(lang):
    head, tail = ('# 1. 创建任务', '# 2. 用返回的 id 查询状态') if lang == 'zh' else ('# 1. Create the task', '# 2. Poll with the returned id')
    return f'''{head}
curl https://anyaigc.ai/v1/videos \\
  -H "Authorization: Bearer $ANYAIGC_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{{
    "model": "{MODEL}",
    "prompt": "{PROMPT[lang]}",
    "seconds": 10,
    "size": "1280x720"
  }}'

{tail}
curl https://anyaigc.ai/v1/videos/task_xxxxxxxx \\
  -H "Authorization: Bearer $ANYAIGC_API_KEY"'''


def code_ref(lang):
    c = CMT[lang]
    p = '让参考图里的人物走进画面，对着镜头说一句欢迎词，镜头缓慢推近' if lang == 'zh' else 'The person from the reference image walks into frame, says a short welcome to camera, and the camera slowly pushes in'
    return f'''import os
import requests

resp = requests.post(
    "https://anyaigc.ai/v1/videos",
    headers={{"Authorization": "Bearer " + os.environ["ANYAIGC_API_KEY"]}},
    json={{
        "model": "{MODEL}",
        "prompt": "{p}",
        "input_reference": "https://example.com/character.jpg",  # {c['ref']}
        "seconds": 8,
        "size": "720x1280",
    }},
    timeout=60,
)
print(resp.json())  # {{"id": "task_...", "status": "queued", ...}}'''


def code_edit(lang):
    c = CMT[lang]
    return f'''import os
import requests

resp = requests.post(
    "https://anyaigc.ai/v1/videos",
    headers={{"Authorization": "Bearer " + os.environ["ANYAIGC_API_KEY"]}},
    json={{
        "model": "{MODEL}",
        "prompt": "{EDIT_PROMPT[lang]}",
        "reference_videos": ["https://example.com/source.mp4"],  # {c['vref']}
        "seconds": 10,
        "size": "1280x720",
    }},
    timeout=60,
)
print(resp.json())'''


# ---------------- 文案 ----------------
def copy_zh():
    p = f'¥{CNY}'
    return dict(
        lang='zh-CN', og='zh_CN', og_alt='en_US', other='en', other_name='English', other_lang='en',
        title=f'Muse Video 2.0 API 价格与接入｜约官方 {ZHE} 折 - AnyAIGC',
        desc=f'Muse Video 2.0 API（muse-video-2.0）{p} / 秒，约官方 {ZHE} 折：文字、参考图和参考视频生成带声音的视频，可风格转换，4–30 秒 720P，并发不限，支持对公转账与增值税专票。',
        keywords='Muse Video 2.0 API,Muse Video 2 API,muse-video-2.0,Muse Video 2.0 API 价格,Muse Video 2.0 参考视频,Muse Video 2.0 视频续写,Muse Video 2.0 API Key,Meta 视频生成 API,Muse Video 2.0 API 企业,Muse Video 2.0 API 发票,AnyAIGC',
        og_desc=f'Meta Muse Video 2.0 API：{p} / 秒，约官方 {ZHE} 折，参考图与参考视频生成带声音的视频，4–30 秒，并发不限。',
        og_alt_txt='AnyAIGC Muse Video 2.0 API 价格与接入',
        home='首页', hub='模型专题', market='模型广场', price='价格', ent='企业接入', docs='API 文档', login='登录', signup='免费注册',
        get_key='获取 API Key', see_price='查看价格', skip='跳到主要内容', nav_label='主导航', crumbs='面包屑', facts_label='核心信息',
        home_label='AnyAIGC 首页', copy='复制', copied='已复制', code_label='代码示例',
        product='Muse Video 2.0 API（AnyAIGC）',
        product_desc='通过 AnyAIGC 调用 Meta Muse Video 2.0（muse-video-2.0）视频生成与编辑模型，按秒计费，POST /v1/videos 异步任务，720P 带音频。',
        category='视频生成 API', currency='CNY', offers=[('Muse Video 2.0（每秒）', CNY)],
        kicker='Meta 超级智能实验室 · 2026 年 12 月发布',
        h1='Muse Video 2.0 API',
        lead=f'Meta 超级智能实验室的视频生成与编辑模型（官方写作 Muse Video 2）。用文字、参考图和参考视频生成带声音的 720P 视频，最长 30 秒。在 AnyAIGC 上按秒计费 <strong>{p} / 秒</strong>，约官方 {ZHE} 折，并发不限。',
        facts=[('模型名', f'<code>{MODEL}</code>'), ('单价', f'{p} / 秒'), ('对比官方', f'约 {ZHE} 折'), ('时长', '4–30 秒'), ('画质', '720P · 带声音'), ('并发', '不限'), ('企业', '对公 · 专票')],
        hero_cap='官方示例：分镜图转黏土动画，老鼠趁猫睡觉偷奶酪（由 Muse Video 2 生成）',
        about_h2='Muse Video 2.0 是什么',
        about_ps=[
            'Muse Video 2.0 是 Meta 超级智能实验室（Meta Superintelligence Labs）在 2026 年 12 月发布的视频生成与编辑模型，官方文档里写作 Muse Video 2，API 型号是 <code>muse-video-2.0</code>。和只接受文字与首帧图的 Muse Video 相比，它能同时参考图片、视频和音频，也能直接修改已有的视频。',
            'Meta 官方文档写明的用法有四种：用文字和参考图创作；把上一段视频接着往下续写；传入一段视频，按要求改风格、增删物体或改镜头运动；传入声音或音乐片段，让声音在多段视频之间保持一致。输出是 24 fps 的 MP4，带音轨，分辨率只有 720p。',
            f'在 AnyAIGC 上，模型名是 <code>{MODEL}</code>，走 <code>POST /v1/videos</code> 异步任务接口，每秒 {p}，比 Meta 官方的 ¥{OFFICIAL_CNY} / 秒更低，约官方 {ZHE} 折。',
        ],
        spec=[('模型名', f'<code>{MODEL}</code>'), ('接口', 'POST /v1/videos'), ('时长', '4–30 秒（seconds）'),
              ('尺寸', '1280×720 / 720×1280'), ('输出', '720P MP4 · 带声音'), ('输入', '文本 · 参考图 · 参考视频')],
        features_h2='Muse Video 2.0 能做什么',
        features=[
            ('c30-clay', '分镜转动画', '把一张分镜图拍成动画。示例里一张六格分镜图，被拍成 20 秒的黏土定格动画，镜头顺序和分镜编号一致。'),
            ('c21', '视频续写', '从上一段视频的最后一帧接着生成，镜头和人物保持连贯，适合把一个镜头接成一整场戏。'),
            ('c30-plot', '首尾帧控制', '用两张图分别定下开头和结尾画面，中间的变化由模型补出来，示例是一座花园从翻土到建成的延时画面。'),
            ('t-badnews', '对白与音画同步', '在提示词里写台词，人物会开口说出来，对白和音效与画面同步生成，不用另外配音。'),
        ],
        gallery_h2='Muse Video 2.0 官方示例：编辑与改写', gallery_lead='下面三条是 Meta 官方模型页展示的视频编辑示例，上半是原视频，下半是 Muse Video 2 改写后的结果。提示词为官方原文节选，点击播放。',
        credit='示例视频来自 Meta 官方页面，由 Muse Video 2 生成，版权归 Meta 及相应创作者所有。', credit_link='查看来源',
        prompt_label='官方提示词（节选）', stack_label='对比图',
        pricing_h2='Muse Video 2.0 API 价格', pricing_lead=f'按视频秒数计费，每秒 {p}，约官方 {ZHE} 折。提交时按请求秒数预扣，失败自动退款。',
        billing=[('按秒计费', '按请求的 seconds 计费'), ('失败退款', '任务失败自动退回'), ('并发不限', '所有用户默认享有'), ('余额通用', '同一余额可调用 300+ 模型')],
        table_caption='Muse Video 2.0 API 价格（人民币）', th=('功能', '模型名', '计费方式', 'AnyAIGC 单价', 'Meta 官方价'),
        rows=[('文生视频', '只传提示词'), ('参考图生成', '传 input_reference'), ('参考视频生成与编辑', '传 reference_videos')], unit='秒', billing_word='按秒',
        price_note=f'AnyAIGC 单价为模型广场显示的价格（${USD} / 秒），按 1 美元 ≈ ¥{RATE:.2f} 换算成人民币；官方价为 Meta 开发者文档公布的生成视频价（${OFFICIAL} / 秒，<a href="{DOC_PRICE}" target="_blank" rel="noopener">查看官方定价</a>）。按提交时请求的 seconds 预扣，实时价格以<a href="{PRICING}">模型广场</a>为准。',
        costs_h3='成本示例', costs_note='按每秒单价直接相乘。',
        costs=[('一条 5 秒短视频', '5 × 每秒单价', 5, '约官方价的一半'), ('一条 10 秒广告', '10 × 每秒单价', 10, '单镜头完整叙事'),
               ('一条 30 秒长视频', '30 × 每秒单价', 30, '上限时长')],
        market_btn='在模型广场查看',
        uses_h2='Muse Video 2.0 API 使用场景',
        uses=[('广告', '改写已有素材', '把拍好的视频按新风格、新场景重做一遍，保留原来的镜头运动，不用重拍。'),
              ('电商', '产品短视频', '用产品图做参考图，生成带声音的展示视频，横屏竖屏都能出。'),
              ('影视', '预演转成片', '把粗糙的 3D 预演镜头转成接近实拍质感的成片，先对齐镜头再精修。'),
              ('动画', '分镜成片', '把分镜图直接拍成动画短片，镜头顺序按分镜编号排列。'),
              ('社媒', '竖屏短视频', '720×1280 竖屏，适合抖音、视频号、Reels 和 Shorts。'),
              ('内容', '连续剧情', '用续写把多个 30 秒以内的镜头接成更长的故事。')],
        why_h2='为什么通过 AnyAIGC 调用',
        why=[('一个 Key，300+ 模型', 'Muse Video 2.0、Muse Video、Muse Image、Seedance、Kling 等视频和图像模型共用一个 API Key 和余额。'),
             ('约官方 5.2 折', f'每秒 {p}，Meta 官方价约 ¥{OFFICIAL_CNY} / 秒，同样的视频花费约为官方的一半。'),
             ('按秒计费，失败退款', '按请求秒数预扣，生成失败自动退回。'),
             ('并发不限', '所有用户默认不限并发，批量出片不用排队申请。')],
        qs_h2='快速接入 Muse Video 2.0 API',
        steps=[f'<a href="{REG}">注册 AnyAIGC</a>，新用户送 500 万 Token 试用额度，最低 $1 起充。',
               '在<a href="https://anyaigc.ai/console?aff=oOK7&channel=c_wpduopc9">控制台</a>创建 API Key，保存到环境变量 <code>ANYAIGC_API_KEY</code>。',
               f'向 <code>POST https://anyaigc.ai/v1/videos</code> 提交任务，<code>model</code> 填 <code>{MODEL}</code>，<code>seconds</code> 必填；拿到 <code>id</code> 后用 <code>GET /v1/videos/{{id}}</code> 轮询，<code>status</code> 变成 <code>completed</code> 就完成了。'],
        tabs=[('py', 'Python', 'Python · 提交任务并轮询', code_py('zh')), ('curl', 'cURL', 'cURL · 创建与查询', code_curl('zh')),
              ('ref', '参考图', 'Python · 参考图生成（竖屏 8 秒）', code_ref('zh')), ('edit', '参考视频', 'Python · 参考视频改写', code_edit('zh'))],
        qs_note=f'状态依次是 <code>queued</code> → <code>in_progress</code> → <code>completed</code> / <code>failed</code>，渲染通常需要 1–8 分钟。失败时返回 <code>error</code>，格式是「[错误码] 说明」：<code>video_generation_failed</code> 是没产出视频（内容不合规或上游临时错误），改写提示词或稍后重试；<code>video_rejected</code> 是成片不合格被丢弃，直接重试。参数和返回字段以 <a href="{DOCS_CREATE}" target="_blank" rel="noopener">AnyAIGC 接口文档</a>为准。',
        ent_h2='企业接入 Muse Video 2.0 API',
        ent_lead='广告公司、电商团队和内容工作室可以直接走企业流程采购，财务、法务和技术对接都有对应支持。',
        ent_cards=[('增值税发票', '普票、专票都能开', '按实际充值金额开具增值税普通发票或增值税专用发票，方便企业报销和抵扣。'),
                   ('对公转账', '公司账户直接付款', '支持企业对公转账充值，无需个人垫付，账目清晰。'),
                   ('签订合同', '满足采购与法务流程', '可与 AnyAIGC 签订服务合同，适配企业内部的采购审批要求。'),
                   ('专属对接', '客服与技术支持', '提供专属客服和技术对接，协助完成接入、迁移和日常问题排查。')],
        sales='联系企业客服', trial='先注册试用',
        faq_h2='Muse Video 2.0 API 常见问题',
        faqs=[
            ('Muse Video 2.0 API 多少钱？', f'AnyAIGC 上 Muse Video 2.0（<code>{MODEL}</code>）每秒 {p}，约官方 {ZHE} 折，按请求的 <code>seconds</code> 计费：5 秒 {cost(5, "zh")}，10 秒 {cost(10, "zh")}，30 秒 {cost(30, "zh")}。提交时预扣，任务失败自动退款，实时价格以模型广场为准。'),
            ('Muse Video 2.0 是什么？', 'Muse Video 2.0 是 Meta 超级智能实验室在 2026 年 12 月发布的视频生成与编辑模型，官方文档写作 Muse Video 2。它能用文字、参考图、参考视频生成带声音的视频，也能续写和改写已有视频。'),
            ('Muse Video 2.0 和 Muse Video 有什么区别？', '主要是输入方式。Muse Video 只接受文字和首帧图；2.0 还能参考视频，把已有视频改风格、增删物体或改镜头运动，参考图在 2.0 里用来给人物、产品或风格做参考。两个型号都可以在 AnyAIGC 调用，价格以模型广场为准，按需要选择即可。'),
            ('支持多长的视频？', '<code>seconds</code> 填 4–30 的整数，2.0 必填，按填写的秒数计费。分辨率只有 720p，<code>resolution</code> 可以不传。'),
            ('支持哪些尺寸？', '<code>size</code> 请明确传入 <code>1280x720</code>（横屏）或 <code>720x1280</code>（竖屏）。输出是 MP4，带声音。'),
            ('怎么用参考图和参考视频？', '参考图传到 <code>input_reference</code>（图片 URL 或 data URL），用来给人物、产品或风格做参考；参考视频传到 <code>reference_videos</code>（视频 URL 数组，建议只传 1 个），可以和参考图同时使用。'),
            ('怎么续写视频、使用参考音频？', 'Muse Video 2.0 支持从上一段视频的最后一帧续写，也支持用参考音频让声音在多段视频之间保持一致，具体的请求写法以 <a href="' + DOCS_CREATE + '" target="_blank" rel="noopener">AnyAIGC 接口文档</a>为准。'),
            ('生成要多久？怎么拿结果？', '这是异步接口：<code>POST /v1/videos</code> 返回任务 <code>id</code>，再用 <code>GET /v1/videos/{id}</code> 查询，建议每 10–20 秒查一次，通常 1–8 分钟完成。'),
            ('生成失败会扣费吗？', '不会。任务失败自动退款，提交时预扣的金额会退回余额。'),
            ('并发有限制吗？', 'AnyAIGC 对 Muse Video 2.0 不设并发限制，所有用户默认享有。同一个 Key 还能调用平台上 300+ 其他模型。'),
            ('AnyAIGC 能开发票吗？支持增值税专票吗？', '能。AnyAIGC 可以按实际充值金额开具增值税普通发票和增值税专用发票，开票信息提交给客服即可。'),
            ('企业可以对公转账和签合同吗？', f'可以。支持企业对公转账充值，也可以签订服务合同，并提供专属客服和技术对接。企业采购请<a href="{SUPPORT}">联系 AnyAIGC 客服</a>。'),
            ('生成的视频可以商用吗？', '视频的使用权和内容政策以 Meta 官方条款为准。Meta 的内容安全检查会拦截知名人物和影视角色等内容。AnyAIGC 只提供 API 调用通道，不额外限制你对生成结果的使用。'),
        ],
        final_h2='现在开始调用 Muse Video 2.0', final_p=f'注册即送 500 万 Token 试用额度，每秒 {p}，约官方 {ZHE} 折，并发不限。',
        signup_any='免费注册 AnyAIGC', read_docs='阅读 API 文档', more='更多', all_hub='全部模型专题', in_other='Muse Video 2.0 API in English',
        sibling=[('Muse Video API', '/zh/models/muse-video'), ('Muse Image API', '/zh/models/muse-image')],
        foot_desc='国内外大模型 API 中转平台。一个 Base URL、一个 API Key，统一调用 300+ 模型。',
        foot=('产品', '资源', '条款'), foot_links=('模型专题', '模型广场', '控制台', 'API 文档 ↗', 'Meta 官方文档 ↗', '联系我们', '隐私政策', '服务条款'),
        legal='&copy; 2026 AnyAIGC。Muse、Meta 是 Meta Platforms, Inc. 的商标。AnyAIGC 是独立的 API 服务商，与 Meta 无隶属或合作关系。页面示例视频来自 Meta 官方页面，版权归 Meta 及相应创作者所有。',
    )


def copy_en():
    p = f'${USD}'
    return dict(
        lang='en', og='en_US', og_alt='zh_CN', other='zh', other_name='中文', other_lang='zh-CN',
        title=f'Muse Video 2.0 API Pricing | Save {SAVE}% - AnyAIGC',
        desc=f'Muse Video 2.0 API (muse-video-2.0) at {p}/s, {SAVE}% below list: text, reference images and video to 4-30s 720p video with sound. Self-service invoices.',
        keywords='Muse Video 2.0 API,Muse Video 2 API,muse-video-2.0,Muse Video 2.0 API pricing,Muse Video 2 reference video,Muse Video 2 edit video,Muse Video 2 API key,Meta video generation API,Muse Video 2.0 API for business,AnyAIGC',
        og_desc=f'Meta Muse Video 2.0 API at {p} per second, about {SAVE}% below list: reference images and reference video to 720p video with sound, 4-30 seconds, unlimited concurrency.',
        og_alt_txt='AnyAIGC Muse Video 2.0 API pricing and access',
        home='Home', hub='Model guides', market='Model catalog', price='Pricing', ent='Enterprise', docs='API docs', login='Log in', signup='Sign up free',
        get_key='Get an API key', see_price='See pricing', skip='Skip to main content', nav_label='Main', crumbs='Breadcrumb', facts_label='Key facts',
        home_label='AnyAIGC home', copy='Copy', copied='Copied', code_label='Code examples',
        product='Muse Video 2.0 API (AnyAIGC)',
        product_desc='Call Meta Muse Video 2.0 (muse-video-2.0) through AnyAIGC, billed per second, as an async POST /v1/videos task with 720p output and audio.',
        category='Video generation API', currency='USD', offers=[('Muse Video 2.0 (per second)', USD)],
        kicker='Meta Superintelligence Labs · December 2026',
        h1='Muse Video 2.0 API',
        lead=f'The video generation and editing model from Meta Superintelligence Labs (Meta writes it as Muse Video 2). Turn text, reference images and reference video into 720p video with sound, up to 30 seconds. On AnyAIGC it costs <strong>{p} per second</strong>, about {SAVE}% below list, with unlimited concurrency.',
        facts=[('Model', f'<code>{MODEL}</code>'), ('Price', f'{p} / second'), ('vs. list', f'about {SAVE}% less'), ('Length', '4–30 s'), ('Output', '720p · sound'), ('Concurrency', 'Unlimited'), ('Business', 'Self-service invoices')],
        hero_cap='Official sample: a storyboard becomes a claymation short of two mice stealing cheese from a sleeping cat (generated by Muse Video 2)',
        about_h2='What is Muse Video 2.0?',
        about_ps=[
            'Muse Video 2.0 is the video generation and editing model Meta Superintelligence Labs released in December 2026. Meta\'s documentation calls it Muse Video 2, and the API model ID is <code>muse-video-2.0</code>. Where Muse Video takes text and a first frame, 2.0 can also draw on images, video and audio, and it can change an existing clip.',
            'Meta documents four ways to use it: create a clip from text and reference images, continue the previous clip, pass in a video and restyle it, add or remove objects or change the camera move, and pass voice or music clips so the sound stays consistent across clips. Output is a 24 fps MP4 with an audio track, at 720p only.',
            f'On AnyAIGC the model name is <code>{MODEL}</code>. It runs as an async task on <code>POST /v1/videos</code> at {p} per second, below Meta\'s list price of ${OFFICIAL} per second, about {SAVE}% less.',
        ],
        spec=[('Model', f'<code>{MODEL}</code>'), ('Endpoint', 'POST /v1/videos'), ('Length', '4–30 s (seconds)'),
              ('Size', '1280×720 / 720×1280'), ('Output', '720p MP4 · sound'), ('Input', 'Text · reference images · reference video')],
        features_h2='What Muse Video 2.0 can do',
        features=[
            ('c30-clay', 'Storyboard to animation', 'Shoot a storyboard as a film. In the sample a six-panel storyboard becomes a 20-second claymation short, with shots in panel order.'),
            ('c21', 'Video continuation', 'Pick up from the last frame of the previous clip, keeping the camera and characters continuous, to build one shot into a whole scene.'),
            ('c30-plot', 'First and last frame control', 'Fix the opening and closing frames with two images and let the model fill in between. The sample is a garden time-lapse from bare soil to finished beds.'),
            ('t-badnews', 'Synchronized dialogue', 'Write the lines in your prompt and the character says them, with dialogue and sound effects generated in sync with the picture, so there is no separate dubbing step.'),
        ],
        gallery_h2='Official Muse Video 2.0 samples: editing and rewriting', gallery_lead='These three editing samples come from Meta\'s official model page. The top half is the original clip and the bottom half is what Muse Video 2 made from it. Prompts are excerpts of the official text; press play.',
        credit='Sample videos come from Meta\'s official pages, were generated by Muse Video 2, and are copyrighted by Meta and the respective creators.', credit_link='View source',
        prompt_label='Official prompt (excerpt)', stack_label='Before and after',
        pricing_h2='Muse Video 2.0 API pricing', pricing_lead=f'Billed per second of video at {p}, about {SAVE}% below list. The requested seconds are reserved on submit and refunded automatically if the task fails.',
        billing=[('Per second', 'Billed on the requested seconds'), ('Refund on failure', 'Failed tasks are refunded automatically'), ('Unlimited concurrency', 'On by default for every account'), ('One balance', 'Works across 300+ models')],
        table_caption='Muse Video 2.0 API pricing (USD)', th=('Feature', 'Model', 'Billing', 'AnyAIGC price', 'Meta list price'),
        rows=[('Text-to-video', 'Prompt only'), ('Reference-image generation', 'With input_reference'), ('Reference-video generation and editing', 'With reference_videos')], unit='second', billing_word='Per second',
        price_note=f'AnyAIGC prices are in USD as listed in the model catalog. The list price is the generated-video price in Meta\'s developer docs (${OFFICIAL} per second; <a href="{DOC_PRICE}" target="_blank" rel="noopener">see Meta pricing</a>). The requested seconds are reserved on submit, and live pricing is in the <a href="{PRICING}">model catalog</a>.',
        costs_h3='Cost examples', costs_note='Straight multiplication of the per-second price.',
        costs=[('A 5-second clip', '5 × per-second price', 5, 'About half the list price'), ('A 10-second ad', '10 × per-second price', 10, 'One continuous take'),
               ('A 30-second video', '30 × per-second price', 30, 'Maximum length')],
        market_btn='View in the model catalog',
        uses_h2='Muse Video 2.0 API use cases',
        uses=[('Advertising', 'Rework existing footage', 'Redo a finished video in a new style or setting while keeping the original camera motion, with no reshoot.'),
              ('E-commerce', 'Product videos', 'Use a product photo as a reference image and get a video with sound, in landscape or portrait.'),
              ('Film', 'Previs to final shot', 'Turn rough 3D previs into a shot with live-action quality, then lock framing before fine work.'),
              ('Animation', 'Storyboard to short', 'Shoot a storyboard directly as an animated short, with shots in panel order.'),
              ('Social', 'Vertical shorts', '720×1280 portrait output for TikTok, Reels and Shorts.'),
              ('Content', 'Continuous stories', 'Chain clips of up to 30 seconds with continuation to build a longer story.')],
        why_h2='Why call it through AnyAIGC',
        why=[('One key, 300+ models', 'Muse Video 2.0, Muse Video, Muse Image, Seedance, Kling and other video and image models share one API key and balance.'),
             (f'About {SAVE}% below list', f'{p} per second against Meta\'s ${OFFICIAL} list price, so the same clip costs about half.'),
             ('Per-second billing, refunds', 'Reserved on submit and refunded if generation fails.'),
             ('Unlimited concurrency', 'No concurrency cap by default, so batch jobs never wait for a quota request.')],
        qs_h2='Get started with the Muse Video 2.0 API',
        steps=[f'<a href="{REG}">Sign up for AnyAIGC</a>. New accounts get 5M free tokens, and top-ups start at $1.',
               'Create an API key in the <a href="https://anyaigc.ai/console?aff=oOK7&channel=c_wpduopc9">console</a> and save it as <code>ANYAIGC_API_KEY</code>.',
               f'Submit a task to <code>POST https://anyaigc.ai/v1/videos</code> with <code>model</code> set to <code>{MODEL}</code> and <code>seconds</code> filled in, then poll <code>GET /v1/videos/{{id}}</code> until <code>status</code> is <code>completed</code>.'],
        tabs=[('py', 'Python', 'Python · submit and poll', code_py('en')), ('curl', 'cURL', 'cURL · create and query', code_curl('en')),
              ('ref', 'Reference image', 'Python · reference-image generation (portrait, 8 s)', code_ref('en')), ('edit', 'Reference video', 'Python · rewrite a reference video', code_edit('en'))],
        qs_note=f'Status goes <code>queued</code> → <code>in_progress</code> → <code>completed</code> / <code>failed</code>, and a render usually takes 1–8 minutes. On failure you get an <code>error</code> in the form "[code] message": <code>video_generation_failed</code> means no video was produced (policy or a temporary upstream error), so rephrase or retry later; <code>video_rejected</code> means the output failed checks and was discarded, so just retry. See the <a href="{DOCS_CREATE}" target="_blank" rel="noopener">AnyAIGC API docs</a> for every field.',
        ent_h2='Muse Video 2.0 API for teams and enterprises',
        ent_lead='Ad agencies, e-commerce teams and content studios can top up through a standard business process, with a dedicated support contact.',
        ent_cards=[('Self-service invoices', 'Issue them in the console', 'Issue an invoice yourself in the console for the amount you actually topped up, whenever you need one.'),
                   ('Dedicated support', 'Account and technical contacts', 'Work with a dedicated support contact and technical engineer for onboarding, migration and troubleshooting.')],
        sales='Talk to sales', trial='Start with a free account',
        faq_h2='Muse Video 2.0 API FAQ',
        faqs=[
            ('How much does the Muse Video 2.0 API cost?', f'On AnyAIGC, Muse Video 2.0 (<code>{MODEL}</code>) costs {p} per second, about {SAVE}% below Meta\'s list price, billed on the requested <code>seconds</code>: {cost(5, "en")} for 5 seconds, {cost(10, "en")} for 10 and {cost(30, "en")} for 30. The amount is reserved on submit, failed tasks are refunded, and live pricing is in the model catalog.'),
            ('What is Muse Video 2.0?', 'Muse Video 2.0 is the video generation and editing model Meta Superintelligence Labs released in December 2026. Meta\'s documentation calls it Muse Video 2. It turns text, reference images and reference video into video with sound, and it can continue or rewrite an existing clip.'),
            ('How is Muse Video 2.0 different from Muse Video?', f'The difference is the input. Muse Video takes text and a first frame. Version 2.0 can also draw on reference video, restyle an existing clip, add or remove objects or change the camera move, and it uses reference images for characters, products or style. Both models are available on AnyAIGC, with live prices in the model catalog, so pick by what you need.'),
            ('How long can a video be?', '<code>seconds</code> takes an integer from 4 to 30 and is required for 2.0, billed on the value you send. Resolution is 720p only, and <code>resolution</code> can be omitted.'),
            ('Which sizes are supported?', 'Pass <code>size</code> explicitly as <code>1280x720</code> (landscape) or <code>720x1280</code> (portrait). Output is an MP4 with sound.'),
            ('How do I use reference images and reference video?', 'Send a reference image in <code>input_reference</code> (an image URL or data URL) for a character, product or style. Send reference video in <code>reference_videos</code> (an array of video URLs, one is recommended). The two can be used together.'),
            ('How do I continue a video or use reference audio?', f'Muse Video 2.0 can continue from the last frame of the previous clip and can use reference audio to keep a voice consistent across clips. See the <a href="{DOCS_CREATE}" target="_blank" rel="noopener">AnyAIGC API docs</a> for the request format.'),
            ('How long does it take, and how do I get the result?', 'It is asynchronous: <code>POST /v1/videos</code> returns a task <code>id</code>, then poll <code>GET /v1/videos/{id}</code> every 10–20 seconds. Most jobs finish in 1–8 minutes.'),
            ('Am I charged if generation fails?', 'No. Failed tasks are refunded automatically, and the amount reserved on submit goes back to your balance.'),
            ('Is there a concurrency limit?', 'AnyAIGC sets no concurrency limit on Muse Video 2.0 for any account. The same key also works for 300+ other models.'),
            ('Can AnyAIGC issue invoices?', 'Yes. You can issue an invoice yourself in the console for the amount you actually topped up.'),
            ('Can I use the videos commercially?', 'Usage rights and content policies follow Meta\'s official terms. Meta\'s safety checks block content such as well-known people and film characters. AnyAIGC only provides API access and places no extra limits on how you use the output.'),
        ],
        final_h2='Start building with Muse Video 2.0', final_p=f'5M free tokens to start, {p} per second, about {SAVE}% below list, unlimited concurrency.',
        signup_any='Sign up for AnyAIGC', read_docs='Read the API docs', more='More', all_hub='All model guides', in_other='Muse Video 2.0 API 中文版',
        sibling=[('Muse Video API', '/en/models/muse-video'), ('Muse Image API', '/en/models/muse-image')],
        foot_desc='An API gateway for global AI models. One base URL and one API key for 300+ models.',
        foot=('Product', 'Resources', 'Legal'), foot_links=('Model guides', 'Model catalog', 'Console', 'API docs ↗', 'Meta docs ↗', 'Contact us', 'Privacy Policy', 'Terms of Service'),
        legal='&copy; 2026 AnyAIGC. Muse and Meta are trademarks of Meta Platforms, Inc. AnyAIGC is an independent API provider and is not affiliated with Meta. Sample videos come from Meta\'s official pages and are copyrighted by Meta and the respective creators.',
    )


# ---------------- 版块 ----------------
def hero(lang, c):
    facts = ''.join(f'<li>{k} <strong>{v}</strong></li>' for k, v in c['facts'])
    return f'''  <!-- Hero -->
  <section class="mi-hero" aria-labelledby="hero-title">
    <div class="o-wrap">
      <nav aria-label="{c['crumbs']}">
        <ol class="o-crumbs">
          <li><a href="/">{c['home']}</a></li><li><a href="/{lang}/models/">{c['hub']}</a></li><li aria-current="page">{NAME}</li>
        </ol>
      </nav>
      <p class="mi-kicker">{B.logo_color(28)}<span>{c['kicker']}</span></p>
      <h1 class="mi-h1" id="hero-title">{c['h1']}</h1>
      <p class="mi-lead">{c['lead']}</p>
      <div class="o-cta">
        <a class="o-btn o-btn-dark" href="{REG}">{c['get_key']}</a>
        <a class="o-btn o-btn-light" href="#pricing">{c['see_price']}</a>
      </div>
      <ul class="o-facts" aria-label="{c['facts_label']}">{facts}</ul>
      <figure class="mv-hero-video">{vid(DEMOS[HERO], c['hero_cap'], lang, eager=True, hero=True)}<figcaption>{c['hero_cap']}</figcaption></figure>
    </div>
  </section>

'''


def features(lang, c):
    lis = ''.join(f'        <li class="mi-feature o-reveal"><div class="mi-feature-img mv-frame">{vid(DEMOS[n], h, lang)}</div>'
                  f'<div class="mi-feature-body"><h3>{h}</h3><p>{p}</p></div></li>{NL}' for n, h, p in c['features'])
    return B.section('features', c['features_h2'], f'      <ul class="mi-features mv-features-2">{NL}{lis}      </ul>{NL}', band=True)


def gallery(lang, c):
    cap_k, note_k, label_k = ('caption_zh', 'stacked_note_zh', 'label_zh') if lang == 'zh' else ('caption_en', 'stacked_note_en', 'label_en')
    lis = ''
    for n in ('s-odyssey', 'c40', 's-pool'):
        d = DEMOS[n]
        title = d[label_k]
        lis += (f'        <li class="mv-shot mv-stack o-reveal"><figure>{vid(d, d[cap_k], lang)}'
                f'<figcaption><b>{html.escape(title, quote=False)}</b>{html.escape(d[cap_k], quote=False)}'
                f'<small>{c["stack_label"]}：{html.escape(d[note_k], quote=False)}</small></figcaption></figure>'
                f'<p class="mv-prompt" lang="en"><b>{c["prompt_label"]}</b>{html.escape(d["prompt_en"], quote=False)}</p></li>{NL}')
    inner = (f'      <ul class="mv-gallery mv-gallery-3">{NL}{lis}      </ul>{NL}'
             f'      <p class="o-note">{c["credit"]} <a href="{BLOG}" target="_blank" rel="noopener">{c["credit_link"]}</a></p>{NL}')
    return B.section('gallery', c['gallery_h2'], inner, c['gallery_lead'])


def pricing(lang, c):
    bill = ''.join(f'<li><strong>{a}</strong>{b}</li>' for a, b in c['billing'])
    th = ''.join(f'<th scope="col"{" class=\"o-num\"" if i >= 3 else ""}>{t}</th>' for i, t in enumerate(c['th']))
    price = f'¥{CNY}' if lang == 'zh' else f'${USD}'
    official = f'¥{OFFICIAL_CNY}' if lang == 'zh' else f'${OFFICIAL}'
    rows = ''.join(f'            <tr><th scope="row">{a}<small>{b}</small></th><td><code>{MODEL}</code></td><td>{c["billing_word"]}</td>'
                   f'<td class="o-num o-hl">{price} / {c["unit"]}</td><td class="o-num mi-off">{official} / {c["unit"]}</td></tr>{NL}' for a, b in c['rows'])
    costs = ''.join(f'''        <li class="o-cost o-reveal">
          <h4>{h}</h4>
          <p class="o-cost-calc">{calc}</p>
          <p class="o-cost-total">{cost(sec, lang)}</p>
          <p class="o-cost-off">{off}</p>
        </li>{NL}''' for h, calc, sec, off in c['costs'])
    inner = f'''      <ul class="o-billing o-reveal" aria-label="{c['pricing_h2']}">{bill}</ul>
      <div class="o-table-wrap o-reveal">
        <table class="o-table">
          <caption class="o-sr">{c['table_caption']}</caption>
          <thead><tr>{th}</tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
      </div>
      <p class="o-note">{c['price_note']}</p>
      <h3 class="mi-h3 o-reveal">{c['costs_h3']}</h3>
      <p class="o-note">{c['costs_note']}</p>
      <ul class="o-costs">
{costs}      </ul>
      <div class="o-price-cta o-reveal">
        <a class="o-btn o-btn-dark" href="{REG}">{c['get_key']}</a>
        <a class="o-btn o-btn-light" href="{PRICING}">{c['market_btn']}</a>
      </div>
'''
    return B.section('pricing', c['pricing_h2'], inner, c['pricing_lead'])


def final(lang, c):
    s = B.final(lang, c)
    pills = ''.join(f'<li><a class="o-pill" href="{href}">{name}</a></li>\n        ' for name, href in c['sibling'])
    return s.replace('<li><a class="o-pill" href="' + PRICING + '">', pills + '<li><a class="o-pill" href="' + PRICING + '">', 1)


def footer(lang, c):
    return B.footer(lang, c).replace(B.META_DOC, DOC_VIDEO)


def page(lang):
    c = copy_zh() if lang == 'zh' else copy_en()
    B._n[0] = 0
    out = (B.head(lang, c) + B.nav(lang, c) + hero(lang, c) + B.about(c) + features(lang, c) + gallery(lang, c) + pricing(lang, c)
           + B.uses(c) + B.why(c) + B.quickstart(c) + B.enterprise(c) + B.faq(c) + final(lang, c) + footer(lang, c))
    js = f'<script src="/assets/models/{B.ASSET}.js?v={B.VER}" defer></script>'
    assert out.count(js) == 1
    out = out.replace(js, js + f'\n<script src="/assets/models/muse-video.js?v={UI_VER}" defer></script>', 1)
    css = f'<link rel="stylesheet" href="/assets/models/{B.ASSET}.css?v={B.CSS_VER}">'
    assert out.count(css) == 1
    return out.replace(css, css + f'\n<link rel="stylesheet" href="/assets/models/muse-video.css?v={UI_VER}">'
                       f'\n<link rel="stylesheet" href="/assets/models/muse-video-2-0.css?v={UI_VER}">', 1)


def main():
    assert SLUG != 'muse-video', '这个脚本不能写 Muse Video 1.0 页'
    # 把共用版块指向 Muse Video 2.0（URL、名称、日期、型号）
    B.SLUG, B.NAME, B.DATE, B.MODEL = SLUG, NAME, DATE, MODEL
    B.META_COLOR, B.META_MONO = B.icon('meta-color'), B.icon('meta')
    for lang in sys.argv[1:] or ['zh', 'en']:
        p = os.path.join(ROOT, lang, 'models', SLUG + '.html')
        assert os.path.basename(p) != 'muse-video.html'
        io.open(p, 'w', encoding='utf-8', newline=NL).write(page(lang))
        print('written:', f'{lang}/models/{SLUG}.html')


if __name__ == '__main__':
    main()
