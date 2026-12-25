"""Build the Kling Video 4.5 Preview topic pages and register them in the Kling family.

Run (Chinese page only, for review):  python scripts/kling_video_v45.py --zh-only
Run (zh + en + registration):          python scripts/kling_video_v45.py     (re-running gives the same result)

Facts (checked 2026-12-24):
- AnyAIGC model id kling-video-v4.5-preview, per-second billing. Prices are the
  model detail modal values for the lowest group (drafts/kling-video-v4.5/pricing.json,
  6 rows checked against model_price 0.01 x kling_v45_preview_ratios x group ratio):
  480p draft $0.0785/s, 1080p final $0.2927/s, draft-to-final $0.2927/s.
  They are the official list price ($0.066 / $0.246) x 1.19, NOT a discount versus
  official, so the page must not say "约官方 X 折" and does not print official prices.
- Docs (drafts/kling-video-v4.5/docs-notes.md): POST /kling/v1/videos/text2video,
  image2video, draft2video, plus the three query endpoints. model_name is
  kling-video-v4.5-preview, resolution 480p or 1080p (mode is rejected), duration 3-45.
- Official (drafts/kling-video-v4.5/official-notes.md): official name is "Kling 4.5 Preview",
  released 2026-12-14. The page is allowed to say the release note opens it to all creators
  (user decision 2026-12-24) but the blog says API access is for select enterprise customers
  and developers, so the page never says the official API is open to everyone.
- User decisions 2026-12-24: display name "Kling Video 4.5 Preview"; native audio and
  multilingual dialogue may be written (official: "dozens of languages", never the number 26);
  the hero video is an official sample with page-level attribution only.
- Not written (official or docs do not say): concurrency, 4K, HDR, reference images/videos,
  subjects, voices, multi-keyframes, official prices, member prices, draft expiry in days.
- Chinese page first (user reviews it before en/ja/ko/es/de). The slug is in
  scripts/check_topics.py ZH_ONLY_PENDING until the other languages exist.
"""

import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

SITE = "https://www.anyaigc.ai"
REG = "https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9"
SUPPORT = "https://anyaigc.ai/customersupport?aff=oOK7&channel=c_wpduopc9"
CONSOLE = "https://anyaigc.ai/console?aff=oOK7&channel=c_wpduopc9"
PRICING = "https://anyaigc.ai/pricing?aff=oOK7&channel=c_wpduopc9"
SLUG = "kling-video-v4.5"
MODEL = "kling-video-v4.5-preview"
NAME = "Kling Video 4.5 Preview"
DATE = "2026-12-24"
VER = "20261125"
CSS_VER = DATE.replace("-", "")
P_DRAFT, P_FINAL = "0.0785", "0.2927"
DOCS = {
    "zh": {"t2v": "https://docs.anyaigc.ai/reference/v1/kling/v1/videos/text2video?leaf=c%3A1798021414469",
           "i2v": "https://docs.anyaigc.ai/reference/v1/kling/v1/videos/image2video?leaf=c%3A1798018631910",
           "d2v": "https://docs.anyaigc.ai/reference/kling/v1/videos/draft2video?leaf=c%3A1798016632221",
           "d2v_q": "https://docs.anyaigc.ai/reference/kling/v1/videos/draft2video/%7Btask_id%7D?leaf=c%3A1798016632940"},
    "en": {"t2v": "https://docs.anyaigc.ai/en/reference/v1/kling/v1/videos/text2video?leaf=c%3A1798021414469",
           "i2v": "https://docs.anyaigc.ai/en/reference/v1/kling/v1/videos/image2video?leaf=c%3A1798018631910",
           "d2v": "https://docs.anyaigc.ai/en/reference/kling/v1/videos/draft2video?leaf=c%3A1798016632221",
           "d2v_q": "https://docs.anyaigc.ai/en/reference/kling/v1/videos/draft2video/%7Btask_id%7D?leaf=c%3A1798016632940"},
}
OFFICIAL_FEATURE = "https://kling.ai/feature/kling-4-5-preview"
OFFICIAL_NOTE = {"zh": "https://klingai.com/release-note/release-notes/Kling_4_5_Preview",
                 "en": "https://kling.ai/release-note/release-notes/Kling_4_5_Preview"}
HERO_VIDEO = ("https://s16-kling.kling.ai/bs2/upload-ylab-stunt-sgp/cms-material/1797241778/ckJRVnw4NX/"
              "%E5%A4%9A%E7%B1%B3%E8%AF%BA%E9%AA%A8%E7%89%8C1080p.mp4?x-kcdn-pid=112372")
HERO_POSTER = ("https://s16-kling.kling.ai/kimg/EMXN1y8qcwoGdXBsb2FkEg55bGFiLXN0dW50LXNncBpZc3BlY2lhbC1lZmZlY3Qvb3V0cHV0L2Q2NTBmMzRkLTU0NTktNGM1Yy1hYjRm"
               "LTRiZTYwZGI2M2E2NS80NTM3NTU2NDk3MzUzMzg5MjY5L291dHB1dC5qcGc%3A1280x720.origin?x-kcdn-pid=112372")

ROWS_ZH = [("文生视频 / 图生视频 · 480p 样片（3–45 秒）", P_DRAFT),
           ("文生视频 / 图生视频 · 1080p 直出（3–45 秒）", P_FINAL),
           ("样片生成正片 · 1080p（秒数沿用样片）", P_FINAL)]

LANGS_ZH = ["中文", "英语", "日语", "韩语", "西班牙语", "德语", "葡萄牙语", "印地语", "法语", "阿拉伯语", "印尼语", "意大利语", "泰语",
            "越南语", "俄语", "土耳其语", "孟加拉语", "乌尔都语", "波斯语", "马来语", "波兰语", "荷兰语", "瑞典语", "希腊语", "泰米尔语", "菲律宾语"]

TZ = dict(
    title="Kling Video 4.5 Preview API 价格与接入｜$0.0785/秒起 - AnyAIGC",
    desc=(f"Kling Video 4.5 Preview API：480p 样片 ${P_DRAFT}/秒起，单次 3–45 秒，音画同出、多语言对白，"
          "支持首尾帧与样片转正片，支持对公转账和增值税专票。"),
    keywords=("Kling Video 4.5 Preview API,可灵 4.5 API,Kling 4.5 API,kling-video-v4.5-preview,可灵 4.5 API 价格,"
              "Kling 4.5 Preview API 价格,可灵 4.5 样片模式,Kling 4.5 API key,Kling 4.5 API 企业,Kling 4.5 API 发票,可灵 API"),
    h1="Kling Video 4.5 Preview API",
    eyebrow="可灵 · AI 视频",
    lead=("Kling Video 4.5 Preview 是可灵 AI 于 2026 年 12 月 14 日发布的视频生成模型预览版，官方发布说明写明面向所有创作者开放体验。"
          "单次生成 3–45 秒，音画同出，支持数十种语言的对白，可用 480p 样片先验证创意，再生成 1080p 正片。"
          f"在 AnyAIGC 上模型名为 <code>{MODEL}</code>，按秒计费，480p 样片 <strong>${P_DRAFT} / 秒</strong>起。"),
    cta="获取 API Key",
    price_btn="价格",
    facts=[("模型", f"<code>{MODEL}</code>"), ("样片价格", f"${P_DRAFT} / 秒起"), ("输出", "3–45 秒 · 480p / 1080p"), ("对公 · 专票", "支持")],
    cap_kicker="MODEL CAPABILITIES",
    cap_h2="Kling Video 4.5 Preview 能做什么",
    cap_p="以下按可灵官方资料和 AnyAIGC 接口文档整理。调用参数以 API 文档为准，没有写的能力不代表支持。",
    caps=[
        ("单次 3–45 秒", "文生视频和图生视频都可以一次生成 3–45 秒的整数秒时长。文档里不传 duration 时，按 30 秒生成并计费。"),
        ("音画同出", "官方介绍里，对白、音乐和音效随画面一起生成，口型随对白变化。AnyAIGC 接口里 sound 参数不可用，传 on 会返回 400，声音由提示词描述。"),
        ("多语言对白", "官方介绍支持数十种语言的对白，角色可以在对话中切换语言。可在提示词里写明每个角色的台词、语言和口音。"),
        ("480p 样片到 1080p 正片", "先用 480p 样片低成本试不同拍法，满意后用样片的 draft_id 生成 1080p 正片，提示词、素材、画幅和时长都沿用样片。"),
        ("首尾帧", "图生视频传 image 作首帧，可再传 image_tail 作尾帧；不能只传尾帧。文生视频不接受 image 和 image_tail。"),
        ("画幅", "文生视频可选 16:9、9:16、1:1、21:9；图生视频的画幅跟随首帧，传 aspect_ratio 不生效。"),
    ],
    use_h2="适用场景",
    uses=[
        ("先出样片再定稿", "广告和短剧创意先用 480p 样片对比几种拍法，只给选中的那条付 1080p 正片的钱。"),
        ("长镜头与连续叙事", "单次最长 45 秒，适合需要一镜到底、动作连贯的场景，省去多段拼接。"),
        ("多语言对白视频", "同一个脚本换语言和口音，生成不同市场的口播、剧情和产品介绍。"),
        ("首尾帧过渡", "用首帧和尾帧约束起止画面，做转场、变身和产品展示。"),
    ],
    price_h2="Kling Video 4.5 Preview API 价格",
    billing=[("按秒计费", "样片和正片分别计费"), ("480p / 1080p", "两档清晰度，不支持 4K"), ("无效请求不扣费", "不合规参数返回 400"), ("余额通用", "一个 Key 调用 300+ 模型")],
    th=("功能", "模型名", "单价（USD）"),
    rows=ROWS_ZH,
    formula=("样片和正片是两次独立提交，各自计费：样片按 480p 单价 × 时长，正片按 1080p 单价 × 样片时长。"
             "不传 resolution 时默认直出 1080p，样片不是必经步骤。"),
    note="价格为模型广场最低价，单位 USD；实时价格以模型广场为准。",
    cost_h2="成本示例",
    costs=[
        ("5 秒 480p 样片", f"5 × ${P_DRAFT}", "$0.3925"),
        ("5 秒样片再生成 1080p 正片", f"5 × ${P_DRAFT} + 5 × ${P_FINAL}", "$1.856"),
        ("10 秒 1080p 直出", f"10 × ${P_FINAL}", "$2.927"),
    ],
    catalog="在模型广场查看",
    flow_h3="样片到正片，分两步",
    flow=[("STEP 1", "提交 480p 样片", "text2video 或 image2video，resolution 传 480p。成功后保存样片任务的 task_id。", f"${P_DRAFT} / 秒"),
          ("STEP 2", "用样片生成 1080p 正片", "draft2video 只传 model_name 和 draft_id，提示词、素材、画幅、时长沿用样片。", f"${P_FINAL} / 秒")],
    flow_skip="不需要先出样片时，直接在 text2video 或 image2video 里不传 resolution（默认 1080p）或传 1080p。",
    langs_h3="官方列出的对白语言",
    langs_p="官方说明支持数十种语言的对白，下面是官方功能页列出的语言。每种语言还有口音选项，例如英语的美式、英式、印度口音。",
    langs=LANGS_ZH,
    limits_h3="和 Kling 4.0 相比没有的能力",
    limits_p=("官方资料里，4.5 Preview 不支持全能参考、参考图、参考视频、主体、音色和多关键帧，也没有 720p、4K 和 HDR。"
              "需要这些能力时，请使用同系列的 Kling Video V4。"),
    qs_h2="接入 Kling Video 4.5 Preview API",
    steps=["注册 AnyAIGC 并创建 API Key，放进 ANYAIGC_API_KEY 环境变量",
           "POST /kling/v1/videos/text2video 提交 480p 样片，拿到 task_id，轮询到成功",
           "POST /kling/v1/videos/draft2video 用 draft_id 生成 1080p 正片，再轮询取视频"],
    qs_note=("请求里 model_name 填 \"kling-video-v4.5-preview\"。质量档用 resolution（480p 或 1080p），不接受 mode，传 mode、dynamic_range=hdr、sound=on、"
             "参考图和参考视频等参数会返回 400（不扣费）。文生视频的提示词不超过 2500 字符，提交后用查询接口轮询，不要依赖 callback_url。"
             "样片有有效期，过期后不能再生成正片。"),
    doc_link="文生视频文档", doc_link2="图生视频文档", doc_link3="样片生成正片文档", doc_link4="样片任务查询文档",
    prompt="一只橘猫在窗台上伸懒腰，午后阳光，镜头缓缓推近",
    prompt_i2v="人物转身微笑",
    poll="# 每 10 秒查询一次，成功后返回结果",
    py_step1="# 第一步：提交 480p 样片，等它成功",
    py_step2="# 第二步：用样片的 task_id 当 draft_id，生成 1080p 正片",
    draft_comment="# 第二步：用样片生成 1080p 正片，只传 model_name 和 draft_id",
    choose_old="文生视频可从 Kling Video、Kling 3.0 Turbo 或 Kling Video V4 开始",
    choose_new="文生视频可从 Kling Video、Kling 3.0 Turbo、Kling Video V4 或 Kling Video 4.5 Preview 开始",
    tab_i2v="图生视频 + 首尾帧",
    tab_d2v="样片生成正片",
    ent_h2="企业接入 Kling Video 4.5 Preview API",
    ent_p="面向采购、财务、法务和技术团队提供清晰的企业服务流程。",
    ent=[("增值税发票", "普票、专票都能开", "按实际充值金额开具增值税普通发票或增值税专用发票，方便企业报销和抵扣。"),
         ("对公转账", "公司账户直接付款", "支持企业对公转账充值，无需个人垫付，账目清晰。"),
         ("签订合同", "满足采购与法务流程", "可与 AnyAIGC 签订服务合同，适配企业内部的采购审批要求。"),
         ("专属对接", "客服与技术支持", "提供专属客服和技术对接，协助完成接入、迁移和日常问题排查。")],
    pay_label="支持的支付方式",
    pay="微信支付 · 支付宝 · USDT · 信用卡 · 对公转账",
    sales="联系企业客服",
    trial="先注册试用",
    trust_h2="为什么可以放心用 AnyAIGC",
    trust=["注册送 500 万 Token 试用额度", "$1 起充，未使用余额可退款，无手续费",
           "请求走官方模型渠道，不掺假不降智",
           '除法律法规要求外，输入输出不做持久化存储、不用于训练（<a href="/privacy">隐私政策</a>）',
           "控制台可查每次调用明细，可给每个 Key 设额度上限",
           f'7×24 <a href="{SUPPORT}">客服</a>'],
    trust_cta="先注册领取 500 万 Token",
    fam_h2="同系列模型怎么选",
    fam_p="按任务选择模型：先确定是图片、视频生成、控制、声音还是素材资产，再比较模式、时长和价格。",
    faq_h2="Kling Video 4.5 Preview API 常见问题",
    faq=[
        ("Kling Video 4.5 Preview API 多少钱？",
         f"按秒计费：480p 样片 ${P_DRAFT} / 秒，1080p 正片 ${P_FINAL} / 秒，样片生成正片同为 ${P_FINAL} / 秒。"
         "单位 USD，价格为模型广场最低价，实时价格以模型广场为准。"),
        ("模型名是什么？是正式版吗？",
         f"AnyAIGC 模型名是 {MODEL}。官方只称它为 Kling 4.5 Preview，是 2026 年 12 月 14 日发布的预览版，官方说明正式版仍在迭代优化中，"
         "参数和能力后续可能有调整，以官方和接口文档为准。"),
        ("样片和正片是什么？必须先出样片吗？",
         "样片是 480p 的低成本版本，用来先验证创意；确认后用样片任务的 task_id（即 draft_id）调 draft2video 生成 1080p 正片，提示词、素材、画幅和时长沿用样片。"
         "样片不是必经步骤，不传 resolution 时默认直出 1080p。样片和正片是两次独立提交，各自计费。"),
        ("应该调用哪些接口？",
         "文生视频 POST /kling/v1/videos/text2video，图生视频 POST /kling/v1/videos/image2video，样片生成正片 POST /kling/v1/videos/draft2video。"
         "三个接口的 model_name 都填 kling-video-v4.5-preview，各自用对应的 GET 查询接口轮询。API 域名为 https://anyaigc.ai，请求头 Authorization: Bearer <API Key>。"),
        ("支持多长的视频？画幅有什么限制？",
         "duration 为 3–45 的整数秒，不传时按 30 秒生成并计费。文生视频的 aspect_ratio 可选 16:9、9:16、1:1、21:9；图生视频的画幅跟随首帧，传入不生效。"
         "清晰度用 resolution：480p 或 1080p。"),
        ("支持音频和多语言对白吗？",
         "官方介绍里，4.5 Preview 对白、音乐和音效随画面同出，支持数十种语言的对白，角色可以在对话中切换语言。"
         "在 AnyAIGC 接口里 sound 参数不可用，传 sound=on 会返回 400，声音和台词请写在提示词里，并写明每个角色的语言和口音。"),
        ("首尾帧怎么用？",
         "用图生视频接口：image 传首帧，image_tail 传尾帧，尾帧可选，不能只传尾帧。图片支持 jpg、jpeg、png，不超过 10 MB，宽高至少 300 px，宽高比在 1:2.5 到 2.5:1 之间。"
         "文生视频传非空的 image 或 image_tail 会返回 400。"),
        ("有哪些参数不支持？",
         "不接受 mode；dynamic_range=hdr、sound=on、multi_shot、camera_control、voice_list、element_list、video_list 会返回 400，且不扣费。"
         "官方资料里 4.5 Preview 也没有参考图、参考视频、主体、全能参考、4K 和 HDR，需要这些请用 Kling Video V4。"),
        ("结果怎么获取？",
         "接口是异步的：提交后返回 task_id，用对应的查询接口轮询，状态为 succeed 后，从 data.task_result.videos 里取视频地址。"
         "请用查询接口轮询取结果，不要依赖 callback_url。任务状态值和返回字段以接口文档为准。"),
        ("样片能保留多久？",
         "样片有有效期，过期后不能再用它生成正片，具体时长以官方和接口文档为准，请在样片满意后尽快生成正片。"),
        ("生成内容可以商用吗？",
         "生成内容的使用权和内容政策以可灵官方条款为准。使用参考图、人物照片或其他素材时，你应拥有相应权利或授权。"),
        ("AnyAIGC 能开发票吗？支持增值税专票吗？",
         "支持。可按实际充值金额开具增值税普通发票和增值税专用发票，联系企业客服办理即可。"),
        ("企业可以对公转账和签合同吗？",
         "可以。支持企业对公转账充值，可签订服务合同，并提供专属客服与技术对接。"),
        ("支持哪些支付方式？",
         "支持微信支付、支付宝、USDT 和信用卡充值，企业还可以对公转账，并开具增值税普通发票或专用发票。余额按美元计价，对平台所有模型通用。"),
        ("新用户有免费试用额度吗？",
         "有。新用户注册后赠送 500 万 Token 的试用额度，可以先测试效果再决定是否充值。最低 1 美元起充。"),
        ("余额可以退款吗？",
         "可以。未使用的余额可以申请退款，不收取手续费。具体流程请联系客服。"),
        ("会不会用低配模型冒充？我的数据安全吗？",
         "请求走官方模型渠道，不用低配或逆向模型冒充。除法律法规要求外，我们不会对你的输入输出内容做持久化存储，也不会用于训练模型；"
         "控制台可以查看每次调用的扣费明细。"),
    ],
    final_h2="开始调用 Kling Video 4.5 Preview",
    final_p="注册即送 500 万 Token 试用额度。",
    links=[("Kling 全系总览", "/zh/models/kling"), ("全部模型专题", "/zh/models/"), ("模型广场", PRICING), ("视频生成 API 对比", "/zh/video-api")],
    nav=["模型专题", "模型广场", "价格", "企业接入", "API 文档"],
    foot_brand="国内外大模型 API 中转平台。一个 Base URL、一个 API Key，统一调用 300+ 模型。",
    foot=[("产品", [("模型专题", "/zh/models/"), ("模型广场", PRICING), ("控制台", CONSOLE)]),
          ("资源", [("API 文档 ↗", DOCS["zh"]["t2v"]), ("Kling 4.5 官方功能页 ↗", OFFICIAL_FEATURE),
                  ("Kling 4.5 官方发布说明 ↗", OFFICIAL_NOTE["zh"]), ("联系我们", SUPPORT)]),
          ("条款", [("隐私政策", "/privacy"), ("服务条款", "/terms")])],
    legal=("© 2026 AnyAIGC。Kling、可灵是快手的商标。示例视频来自可灵官方 Kling 4.5 Preview 功能页，版权归其权利人所有。"
           "AnyAIGC 是独立 API 服务商，与快手可灵无隶属关系。商用授权以可灵官方条款为准。"),
    crumbs=["首页", "模型专题", "Kling", NAME],
    fam_name=NAME,
    fam_sub="3–45 秒 · 音画同出 · 样片转正片",
    hub_desc="可灵 4.5 预览版，3–45 秒、音画同出、多语言对白，480p 样片转 1080p 正片",
    hub_tags=["视频", "3–45 秒", "音画同出", "样片转正片"],
    hub_price=f"${P_DRAFT} / 秒起",
    media_label="可灵官方 Kling 4.5 Preview 示例视频",
    media_caption=f'官方示例视频，来自 <a href="{OFFICIAL_FEATURE}" target="_blank" rel="noopener">可灵官方 Kling 4.5 Preview 功能页</a>，版权归原权利人。',
)

EXT = ' target="_blank" rel="noopener"'
LANG_ATTR = {"zh": "zh-CN", "en": "en"}
OG_LOCALE = {"zh": ("zh_CN", "en_US"), "en": ("en_US", "zh_CN")}
HOME = {"zh": "/", "en": "/en/"}
BRAND_ALT = {"zh": f"AnyAIGC {NAME} API", "en": f"AnyAIGC {NAME} API"}
PAIR = True  # --zh-only turns it off

try:
    import kling_video_v45_en as EN  # noqa: E402
    TEN = EN.build(SUPPORT, PRICING, DOCS["en"], OFFICIAL_FEATURE, OFFICIAL_NOTE["en"], CONSOLE, MODEL, NAME, P_DRAFT, P_FINAL, HERO_VIDEO)
except ImportError:  # the English module is written after the Chinese page is reviewed
    TEN = None
TABLE = {"zh": TZ, "en": TEN}


def tx(lang):
    return TABLE[lang]


def h(v):
    return escape(str(v), quote=True)


def payload_t2v(lang="zh"):
    return {"model_name": MODEL, "prompt": tx(lang)["prompt"], "duration": 5, "resolution": "480p", "aspect_ratio": "16:9"}


def payload_i2v(lang="zh"):
    return {"model_name": MODEL, "prompt": tx(lang)["prompt_i2v"], "duration": 5, "resolution": "480p",
            "image": "https://example.com/first-frame.jpg", "image_tail": "https://example.com/last-frame.jpg"}


def payload_d2v():
    return {"model_name": MODEL, "draft_id": "<样片任务的 task_id>"}


def curl(lang="zh"):
    body = json.dumps(payload_t2v(lang), ensure_ascii=False, indent=2)
    c1 = "# 用返回的 data.task_id 查询样片" if lang == "zh" else tx(lang)["curl_c1"]
    c2 = tx(lang)["draft_comment"]
    d2v = json.dumps(payload_d2v() if lang == "zh" else {"model_name": MODEL, "draft_id": "<task_id of the draft>"}, ensure_ascii=False, indent=2)
    return ('curl --request POST "https://anyaigc.ai/kling/v1/videos/text2video" \\\n'
            '  --header "Authorization: Bearer $ANYAIGC_API_KEY" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            f"  --data '{body}'\n\n"
            f'{c1}\n'
            'curl "https://anyaigc.ai/kling/v1/videos/text2video/$TASK_ID" \\\n'
            '  --header "Authorization: Bearer $ANYAIGC_API_KEY"\n\n'
            f'{c2}\n'
            'curl --request POST "https://anyaigc.ai/kling/v1/videos/draft2video" \\\n'
            '  --header "Authorization: Bearer $ANYAIGC_API_KEY" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            f"  --data '{d2v}'")


PY = '''import json
import os
import time
import urllib.request

BASE = "https://anyaigc.ai"
HEADERS = {
    "Authorization": "Bearer " + os.environ["ANYAIGC_API_KEY"],
    "Content-Type": "application/json",
}


def call(method, path, payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload else None
    request = urllib.request.Request(BASE + path, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def wait(path, task_id):
    __COMMENT__
    for _ in range(90):
        data = call("GET", f"{path}/{task_id}")["data"]
        if data["task_status"] == "succeed":
            return data
        if data["task_status"] == "failed":
            raise RuntimeError(data.get("task_status_msg"))
        time.sleep(10)
    raise TimeoutError(task_id)


payload = __BODY__

# __STEP1__
draft_id = call("POST", "/kling/v1/videos/text2video", payload)["data"]["task_id"]
draft = wait("/kling/v1/videos/text2video", draft_id)
print("draft:", draft["task_result"]["videos"][0]["url"])

# __STEP2__
final_id = call("POST", "/kling/v1/videos/draft2video",
                {"model_name": "kling-video-v4.5-preview", "draft_id": draft_id})["data"]["task_id"]
final = wait("/kling/v1/videos/draft2video", final_id)
print("final:", final["task_result"]["videos"][0]["url"])'''


def python(lang="zh"):
    t = tx(lang)
    body = json.dumps(payload_t2v(lang), ensure_ascii=False, indent=4)
    return (PY.replace("__BODY__", body).replace("__COMMENT__", t["poll"])
            .replace("# __STEP1__", t["py_step1"]).replace("# __STEP2__", t["py_step2"]))


def json_block(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def family_items(lang):
    """Existing Kling family list (from the V4 video page of that language), this model right before V4."""
    src = (ROOT / lang / "models" / "kling-video-v4.html").read_text(encoding="utf-8")
    ul = re.search(r'<section class="k-section k-family" id="family">.*?<ul>(.*?)</ul>', src, re.S).group(1)
    items = re.findall(r'<li class="[^"]*"><a href="/\w+/models/([^"]+)"><strong>(.*?)</strong><span>(.*?)</span></a></li>', ul)
    items = [i for i in items if i[0] != SLUG]
    at = next(k for k, i in enumerate(items) if i[0] == "kling-video-v4")
    items.insert(at, (SLUG, tx(lang)["fam_name"], tx(lang)["fam_sub"]))
    return items


def family_html(lang, current, items):
    lis = "".join(
        f'<li class="{"is-current" if s == current else ""}"><a href="/{lang}/models/{s}"><strong>{n}</strong><span>{d}</span></a></li>'
        for s, n, d in items)
    return f"<ul>{lis}</ul>"


def page(lang, fam):
    t = tx(lang)
    other = "en" if lang == "zh" else "zh"
    D = DOCS[lang]
    me = f"{SITE}/{lang}/models/{SLUG}"
    img = f"{SITE}/assets/og/{SLUG}-{lang}.png"
    crumb_urls = [f"{SITE}/" if lang == "zh" else f"{SITE}/en/", f"{SITE}/{lang}/models/", f"{SITE}/{lang}/models/kling", me]
    unit = "秒" if lang == "zh" else t["per_second"]
    offers = [{"@type": "Offer", "name": f"{MODEL} · {name}", "price": price, "priceCurrency": "USD", "url": me + "#pricing"}
              for name, price in t["rows"]]
    prices = [p for _, p in t["rows"]]
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "AnyAIGC", "url": "https://www.anyaigc.ai/", "logo": f"{SITE}/logo.webp"},
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "AnyAIGC"},
        {"@type": "WebPage", "@id": me + "#webpage", "url": me, "name": t["title"], "description": t["desc"],
         "inLanguage": LANG_ATTR[lang], "dateModified": DATE},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(zip(t["crumbs"], crumb_urls), 1)]},
        {"@type": "Product", "@id": me + "#product", "name": f"{NAME} API (AnyAIGC)",
         "description": t["desc"], "sku": MODEL, "image": img, "brand": {"@type": "Brand", "name": "Kling"},
         "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": min(prices),
                    "highPrice": max(prices), "offerCount": len(offers), "url": me + "#pricing", "offers": offers}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in t["faq"]]},
    ]}
    nav_href = [f"/{lang}/models/", PRICING, "#pricing", "#enterprise", D["t2v"]]
    facts = "".join(f"<li>{k} <b>{v}</b></li>" for k, v in t["facts"])
    caps = "".join(f"<article><h3>{h(a)}</h3><p>{h(b)}</p></article>" for a, b in t["caps"])
    uses = "".join(f"<article><span>0{i}</span><h3>{h(a)}</h3><p>{h(b)}</p></article>" for i, (a, b) in enumerate(t["uses"], 1))
    billing = "".join(f"<li><strong>{h(a)}</strong> {h(b)}</li>" for a, b in t["billing"])
    rows = "".join(f'<tr><td>{h(a)}</td><td><code>{MODEL}</code></td><td>${p} / {unit}</td></tr>' for a, p in t["rows"])
    costs = "".join(f"<li><strong>{h(a)}</strong><b>{h(c)}</b><span><code>{h(b)}</code></span></li>" for a, b, c in t["costs"])
    flow = ('<li class="k45-arrow" aria-hidden="true">→</li>').join(
        f'<li><b>{h(k)}</b><strong>{h(a)}</strong><span>{h(b)}</span><em>{h(c)}</em></li>' for k, a, b, c in t["flow"])
    langs = "".join(f"<li>{h(x)}</li>" for x in t["langs"])
    steps = "".join(f"<li><b>{i}</b>{h(s)}</li>" for i, s in enumerate(t["steps"], 1))
    tabs = [("cURL", curl(lang)), ("Python", python(lang)),
            (t["tab_i2v"] + " (JSON)", json_block(payload_i2v(lang))),
            (t["tab_d2v"] + " (JSON)", json_block(payload_d2v() if lang == "zh" else {"model_name": MODEL, "draft_id": "<task_id of the draft>"}))]
    code = "".join(f'<p class="k-kicker">{h(n)}</p><pre><code>{h(c)}</code></pre>' for n, c in tabs)
    ent = "".join(f"<article><span>{h(a)}</span><h3>{h(b)}</h3><p>{h(c)}</p></article>" for a, b, c in t["ent"])
    trust = "".join(f"<li>{x}</li>" for x in t["trust"])
    faq = "".join(
        f'<details><summary><h3>{h(q)}</h3></summary><div class="k-answer"><p>{h(a)}</p></div></details>'
        for q, a in t["faq"])
    crumbs = "".join(f'<li><a href="{u.removeprefix(SITE)}">{h(n)}</a></li>' for n, u in zip(t["crumbs"][:-1], crumb_urls[:-1])) + \
        f'<li aria-current="page">{h(t["crumbs"][-1])}</li>'
    links = "".join(f'<li><a href="{h(u)}">{h(n)}</a></li>' for n, u in t["links"])
    foot = "".join(
        f'<div><h2>{h(g)}</h2><ul>' +
        "".join(f'<li><a href="{h(u)}"{EXT if ("docs." in u or "klingai.com" in u or "kling.ai" in u) else ""}>{h(n)}</a></li>' for n, u in items) +
        "</ul></div>" for g, items in t["foot"])
    art = (f'<figure class="k-official-media"><video src="{HERO_VIDEO}" poster="{HERO_POSTER}" controls playsinline preload="none" '
           f'aria-label="{h(t["media_label"])}"></video><figcaption>{t["media_caption"]}</figcaption></figure>')
    alt_links = (f'<link rel="alternate" hreflang="zh-CN" href="{SITE}/zh/models/{SLUG}">\n'
                 f'<link rel="alternate" hreflang="en" href="{SITE}/en/models/{SLUG}">\n'
                 f'<link rel="alternate" hreflang="x-default" href="{SITE}/en/models/{SLUG}">'
                 if PAIR else
                 f'<link rel="alternate" hreflang="zh-CN" href="{me}">\n<link rel="alternate" hreflang="x-default" href="{me}">')
    switch = (f'<a href="/{other}/models/{SLUG}" hreflang="{"en" if lang == "zh" else "zh-CN"}">{"English" if lang == "zh" else "中文"}</a>'
              if PAIR else "")
    loc, loc_alt = OG_LOCALE[lang]
    og_alt = f'\n<meta property="og:locale:alternate" content="{loc_alt}">' if PAIR else ""
    return f'''<!DOCTYPE html>
<html lang="{LANG_ATTR[lang]}" class="no-js">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(t["title"])}</title>
<meta name="description" content="{h(t["desc"])}">
<meta name="keywords" content="{h(t["keywords"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{me}">
{alt_links}
<meta property="og:type" content="website">
<meta property="og:site_name" content="AnyAIGC">
<meta property="og:locale" content="{loc}">{og_alt}
<meta property="og:url" content="{me}">
<meta property="og:title" content="{h(t["title"])}">
<meta property="og:description" content="{h(t["desc"])}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{BRAND_ALT[lang]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{h(t["title"])}">
<meta name="twitter:description" content="{h(t["desc"])}">
<meta name="twitter:image" content="{img}">
<link rel="stylesheet" href="/assets/models/scrollbar.css?v={VER}">
<link rel="stylesheet" href="/assets/models/kling.css?v=20261114">
<link rel="stylesheet" href="/assets/models/kling-video-v45.css?v={CSS_VER}">
<script type="application/ld+json">
{json.dumps(graph, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<header class="k-nav"><a class="k-brand" href="{HOME[lang]}">AnyAIGC</a><nav>{"".join(f'<a href="{h(u)}">{n}</a>' for n, u in zip(t["nav"], nav_href))}</nav><div>{switch}<a class="k-btn" href="{h(REG)}">{t["cta"]}</a></div></header>
<main>
<section class="k-hero"><div class="k-hero-copy"><nav aria-label="breadcrumb"><ol class="k-crumbs">{crumbs}</ol></nav><p class="k-eyebrow"><img src="/assets/icons/kling.svg" alt="Kling" width="28" height="28"> {t["eyebrow"]}</p><h1>{t["h1"]}</h1><p class="k-lead">{t["lead"]}</p><div class="k-actions"><a class="k-btn" href="{h(REG)}">{t["cta"]}</a><a class="k-btn k-light" href="#pricing">{t["price_btn"]}</a></div><ul class="k-facts">{facts}</ul></div>{art}</section>
<section class="k-section" id="capabilities"><div class="k-section-intro"><p class="k-kicker">{t["cap_kicker"]}</p><h2>{h(t["cap_h2"])}</h2><p>{h(t["cap_p"])}</p></div><div class="k-detail-grid k-detail-grid-6">{caps}</div><h3 class="k45-h3">{h(t["langs_h3"])}</h3><p class="k-note">{h(t["langs_p"])}</p><ul class="k45-langs">{langs}</ul><div class="k45-limits"><h3>{h(t["limits_h3"])}</h3><p>{h(t["limits_p"])}</p></div></section>
<section class="k-section k-use-cases" id="use-cases"><p class="k-kicker">USE CASES</p><h2>{h(t["use_h2"])}</h2><div class="k-use-grid">{uses}</div></section>
<section class="k-section" id="pricing"><p class="k-kicker">PRICING</p><h2>{h(t["price_h2"])}</h2><ul class="k-billing">{billing}</ul><h3>{h(t["flow_h3"])}</h3><ul class="k45-flow">{flow}</ul><p class="k45-skip">{h(t["flow_skip"])}</p><div class="k-table-wrap"><table><thead><tr><th>{t["th"][0]}</th><th>{t["th"][1]}</th><th>{t["th"][2]}</th></tr></thead><tbody>{rows}</tbody></table></div><p class="k-note">{h(t["formula"])}</p><p class="k-note">{h(t["note"])}</p><div class="k-costs"><h3>{h(t["cost_h2"])}</h3><ul>{costs}</ul></div><div class="k-actions"><a class="k-btn" href="{h(REG)}">{t["cta"]}</a><a class="k-btn k-light" href="{PRICING}">{t["catalog"]} ↗</a></div></section>
<section class="k-section" id="quickstart"><p class="k-kicker">QUICKSTART</p><h2>{h(t["qs_h2"])}</h2><ol class="k-steps">{steps}</ol><div class="k-api-note"><p>{h(t["qs_note"])}</p><p><a href="{D["t2v"]}">{t["doc_link"]} ↗</a> · <a href="{D["i2v"]}">{t["doc_link2"]} ↗</a> · <a href="{D["d2v"]}">{t["doc_link3"]} ↗</a> · <a href="{D["d2v_q"]}">{t["doc_link4"]} ↗</a></p></div>{code}</section>
<section class="k-section k-enterprise" id="enterprise"><div class="k-section-intro"><p class="k-kicker">ENTERPRISE</p><h2>{h(t["ent_h2"])}</h2><p>{h(t["ent_p"])}</p></div><div class="k-enterprise-grid">{ent}</div><div class="pay-row" role="group" aria-label="{t["pay_label"]}">{t["pay_label"]}：{t["pay"]}</div><div class="k-enterprise-actions"><a class="k-btn" href="{SUPPORT}">{t["sales"]}</a><a class="k-btn k-light" href="{h(REG)}">{t["trial"]}</a></div></section>
<section class="k-section" id="trust"><p class="k-kicker">TRUST</p><h2>{h(t["trust_h2"])}</h2><ul class="trust-list">{trust}</ul><div class="k-actions"><a class="k-btn" href="{h(REG)}">{t["trust_cta"]}</a></div></section>
<section class="k-section k-family" id="family"><p class="k-kicker">KLING MODEL FAMILY</p><h2>{h(t["fam_h2"])}</h2><p class="k-note">{h(t["fam_p"])}</p>{family_html(lang, SLUG, fam[lang])}</section>
<section class="k-section" id="faq"><p class="k-kicker">FAQ</p><h2>{h(t["faq_h2"])}</h2><div class="k-faq">{faq}</div></section>
<section class="k-final"><h2>{h(t["final_h2"])}</h2><p>{h(t["final_p"])}</p><a class="k-btn k-light" href="{h(REG)}">{t["cta"]}</a><ul class="k-final-links">{links}</ul></section>
</main>
<footer class="k-site-footer"><div class="k-footer-inner"><div class="k-footer-top"><div class="k-footer-brand"><a class="k-brand" href="{HOME[lang]}">AnyAIGC</a><p>{h(t["foot_brand"])}</p></div><div class="k-footer-cols">{foot}</div></div><div class="k-footer-bottom"><p>{h(t["legal"])}</p>{switch}</div></div></footer>
</body>
</html>
'''


def count_fix(s, lang):
    """Overview page: 17 -> 18 models (the numbers are all model counts, checked 2026-12-24)."""
    return re.sub(r"(?<![\d.$])17(?![\d.])", "18", s)


def patch_family(fam):
    changed = []
    for lang in ("zh", "en"):
        for p in sorted((ROOT / lang / "models").glob("kling-*.html")):
            if p.stem == SLUG:
                continue
            s = p.read_text(encoding="utf-8")
            m = re.search(r'(<section class="k-section k-family" id="family">.*?)<ul>.*?</ul>', s, re.S)
            if not m:
                continue
            new = s[:m.start()] + m.group(1) + family_html(lang, p.stem, fam[lang]) + s[m.end():]
            if new != s:
                p.write_text(new, encoding="utf-8", newline="\n")
                changed.append(f"{lang}/{p.name}")
    return changed


def patch_overview(lang):
    t = tx(lang)
    p = ROOT / lang / "models" / "kling.html"
    s = p.read_text(encoding="utf-8")
    card = (f'<li><a href="/{lang}/models/{SLUG}"><span class="kh-card-icon"><img src="/assets/icons/kling.svg" width="28" height="28" alt=""></span>'
            f'<span><strong>{NAME} API</strong><small>{h(t["hub_desc"])}</small></span><b>{t["hub_price"]}</b></a></li>')
    if f'href="/{lang}/models/{SLUG}"' not in s:
        s = s.replace('<ul class="kh-models">', '<ul class="kh-models">' + card, 1)
        s = count_fix(s, lang)
        assert t["choose_old"] in s, "overview choose sentence not found"
        s = s.replace(t["choose_old"], t["choose_new"])
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    g = json.loads(m.group(1))
    lst = next(n for n in g["@graph"] if n.get("@type") == "ItemList")
    url = f"{SITE}/{lang}/models/{SLUG}"
    items = [i for i in lst["itemListElement"] if i["url"] != url]
    at = next(k for k, i in enumerate(items) if i["url"].endswith("/models/kling-video-v4"))
    items.insert(at, {"@type": "ListItem", "position": 0, "name": f"{NAME} API", "url": url})
    for i, it in enumerate(items, 1):
        it["position"] = i
    lst["itemListElement"] = items
    lst["numberOfItems"] = len(items)
    for node in g["@graph"]:
        if node.get("@type") == "Product":
            node["offers"]["offerCount"] = len(items)
    s = s[:m.start(1)] + json.dumps(g, ensure_ascii=False) + s[m.end(1):]
    p.write_text(s, encoding="utf-8", newline="\n")


def patch_hub(lang):
    t = tx(lang)
    p = ROOT / lang / "models" / "index.html"
    s = p.read_text(encoding="utf-8")
    url = f"/{lang}/models/{SLUG}"
    go = "查看专题 →" if lang == "zh" else "View guide →"
    card = (f'        <li class="af-model"><div class="af-model-head"><span class="af-model-logo" style="background:#fff;border:1px solid #e1e6ec" aria-hidden="true">'
            f'<img src="/assets/icons/kling.svg" width="26" height="26" alt=""></span><div><h3><a href="{url}">{NAME} API</a></h3>'
            f'<span class="af-model-cat">Kling · {MODEL}</span></div></div><p>{h(t["hub_desc"])}</p>'
            f'<ul class="af-tags">{"".join(f"<li>{x}</li>" for x in t["hub_tags"])}</ul>'
            f'<div class="af-model-foot"><span><strong>{t["hub_price"]}</strong></span>'
            f'<span class="af-model-go" aria-hidden="true">{go}</span></div></li>\n')
    if f'href="{url}"' not in s:
        i = s.index('id="cat-kling"')
        j = s.index('<ul class="af-models">\n', i) + len('<ul class="af-models">\n')
        # right before the V4 card, so the newest video model sits first among the video cards
        k = s.index('<li class="af-model">', s.index('href="/%s/models/kling-video-v4"' % lang) - 600) if False else None
        s = s[:j] + card + s[j:]
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    g = json.loads(m.group(1))
    for node in g.get("@graph", [g]):
        if node.get("@type") != "ItemList":
            continue
        full = SITE + url
        items = [i for i in node["itemListElement"] if i["url"] != full]
        at = next(k for k, i in enumerate(items) if i["url"].endswith("/models/kling-video-v4"))
        items.insert(at, {"@type": "ListItem", "position": 0, "name": f"{NAME} API", "url": full})
        for k, it in enumerate(items, 1):
            it["position"] = k
        node["itemListElement"] = items
        node["numberOfItems"] = len(items)
    s = s[:m.start(1)] + json.dumps(g, ensure_ascii=False, indent=2) + s[m.end(1):]
    p.write_text(s, encoding="utf-8", newline="\n")


def patch_sitemap():
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    langs = ("zh", "en") if PAIR else ("zh",)
    for lang in langs:
        loc = f"{SITE}/{lang}/models/{SLUG}"
        alts = "".join(f'    <xhtml:link rel="alternate" hreflang="{hl}" href="{SITE}/{c}/models/{SLUG}"/>\n'
                       for c, hl in (("zh", "zh-CN"), ("en", "en")) if c in langs)
        default = f"{SITE}/en/models/{SLUG}" if PAIR else f"{SITE}/zh/models/{SLUG}"
        entry = (f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{DATE}</lastmod>\n{alts}"
                 f'    <xhtml:link rel="alternate" hreflang="x-default" href="{default}"/>\n  </url>\n')
        pat = r"  <url>\s*<loc>" + re.escape(loc) + r"</loc>.*?</url>\n"
        if re.search(pat, s, re.S):
            s = re.sub(pat, lambda _: entry, s, count=1, flags=re.S)
        else:
            s = s.replace("</urlset>", entry + "</urlset>")
    for lang in langs:
        for url in (f"{SITE}/{lang}/models/kling", f"{SITE}/{lang}/models/"):
            s = re.sub(r"(<loc>" + re.escape(url) + r"</loc>\s*<lastmod>)[^<]+", lambda m: m.group(1) + DATE, s)
    p.write_text(s, encoding="utf-8", newline="\n")


PENDING_OLD = ("# 现在是空集（Nano Banana 3 的英文页 2026-12-11 做完）；下次有新型号先做中文页待审时再往里加。\n"
               "ZH_ONLY_PENDING = set()")
PENDING_NEW = ("# 当前：kling-video-v4.5 中文页待用户审查（2026-12-24）。\n"
               f'ZH_ONLY_PENDING = {{"{SLUG}"}}  # 中文页待用户审查；英文和 ja/ko/es/de 做完后删除')


def patch_check_pending():
    """zh-only: register the slug as pending review. With the English page present: restore the empty set."""
    p = ROOT / "scripts" / "check_topics.py"
    s = p.read_text(encoding="utf-8")
    if PAIR and PENDING_NEW in s:
        p.write_text(s.replace(PENDING_NEW, PENDING_OLD, 1), encoding="utf-8", newline="\n")
    elif not PAIR and PENDING_OLD in s:
        p.write_text(s.replace(PENDING_OLD, PENDING_NEW, 1), encoding="utf-8", newline="\n")


def main():
    global PAIR
    zh_only = "--zh-only" in sys.argv
    PAIR = not zh_only
    if PAIR and TEN is None:
        sys.exit("kling_video_v45_en.py is missing: write the English copy first, or run with --zh-only")
    fam = {lang: family_items(lang) for lang in ("zh", "en") if tx(lang)}
    for lang in (("zh",) if zh_only else ("zh", "en")):
        (ROOT / lang / "models" / f"{SLUG}.html").write_text(page(lang, fam), encoding="utf-8", newline="\n")
    if zh_only:
        patch_check_pending()
        print("zh only (no registration)")
        return
    print("family updated:", len(patch_family(fam)))
    for lang in ("zh", "en"):
        patch_overview(lang)
        patch_hub(lang)
    patch_sitemap()
    patch_check_pending()
    print("done")


if __name__ == "__main__":
    main()
