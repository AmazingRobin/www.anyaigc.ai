"""PixVerse 两个专题页（pixverse-video、pixverse-video-v7）共用的事实和常量。

页面生成脚本只读这个模块，不要在页面脚本里另写价格、模型名、文档链接，避免两页不一致。
所有事实的出处在 drafts/pixverse/ 下：
  pricing.md       模型广场弹窗价（2026-12-25 用浏览器读弹窗核实，不用 /api/pricing 快照）
  docs-notes.md    docs.anyaigc.ai 接口文档（JSON 接口拉取）
  official-notes.md PixVerse 官方资料（版本、官方价、示例视频）
  style-notes.md   官网风格
  seo-notes.md     关键词与 FAQ 候选

用户 2026-12-25 确认的口径：
  - 不写「官方渠道」「授权」「合作」。
  - pixverse-video 标题和正文写「约官方 9.5 折」。
  - 并发写「不限」。
  - 页脚商标声明不写公司名。
  - 返回字段用 PixVerse 上游文档（status 1/5/7/8、Resp.video_id、Resp.url），不做真实调用。
  - 不写 V7 对谁开放、是否 Preview 需开通。
  - 不写「拍我AI」，不做 9 个附属型号，不做系列总览页。
"""

SITE = "https://www.anyaigc.ai"
REG = "https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9"
SUPPORT = "https://anyaigc.ai/customersupport?aff=oOK7&channel=c_wpduopc9"
CONSOLE = "https://anyaigc.ai/console?aff=oOK7&channel=c_wpduopc9"
PRICING = "https://anyaigc.ai/pricing?aff=oOK7&channel=c_wpduopc9"
DATE = "2026-12-25"
CSS_VER = "20261225"
SB_VER = "20261125"          # scrollbar.css 版本号，沿用 kling_video_v45.py 的 VER

API_BASE = "https://anyaigc.ai"

# ---------------------------------------------------------------- 通用页 pixverse-video
GEN = dict(
    slug="pixverse-video",
    model="pixverse-video",            # AnyAIGC 模型名
    name="PixVerse",                   # 页面显示名，H1 写 "PixVerse API"
    versions="V3.5–V6",
    version_enum=["v3.5", "v4", "v4.5", "v5", "v5.5", "v6"],   # 请求体 model 字段枚举（文档原文）
    default_example="v5.5",            # 文档示例默认值
)
# 页面价格表。每秒：V6（按秒，1 积分 = $0.00422，弹窗价）；每次：V5.5 单镜头（无声）。
# 单位：USD。弹窗价，不要四舍五入改写。
GEN_PER_SECOND = {            # V6，USD / 秒（不带声音, 带声音）
    "360p": ("0.0211", "0.0295"),
    "540p": ("0.0295", "0.0380"),
    "720p": ("0.0380", "0.0506"),
    "1080p": ("0.0760", "0.0971"),
}
GEN_PER_CALL_V55 = {          # V5.5 单镜头，USD / 次（不带声音, 带声音）
    ("360p/540p", 5): ("0.1899", "0.2321"),
    ("360p/540p", 8): ("0.3798", "0.4220"),
    ("360p/540p", 10): ("0.4178", "0.4600"),
    ("720p", 5): ("0.2532", "0.2954"),
    ("720p", 8): ("0.5064", "0.5486"),
    ("720p", 10): ("0.5570", "0.5992"),
    ("1080p", 5): ("0.5064", "0.5486"),
    ("1080p", 8): ("1.013", "1.055"),
    # 1080p 没有 10 秒（官方：V5.5 的 1080p 不支持 10 秒）
}
GEN_LOWEST = "0.0211"         # 最低价：V6，360p，不带声音，每秒
# 折扣依据：1 积分 AnyAIGC $0.00422 ÷ 官方 $0.004444（225 积分 = $1）= 0.9495，V6 八档比值 0.9482–0.9500。
GEN_DISCOUNT_ZH = "约官方 9.5 折"
GEN_DISCOUNT_EN = "Save 5%"

# ---------------------------------------------------------------- V7 页 pixverse-video-v7
V7 = dict(
    slug="pixverse-video-v7",
    model="pixverse-video-v7",
    name="PixVerse V7",
    request_model="v7",                # 请求体 model 字段取 "v7"
    duration_range=(3, 60),            # 整数秒
    qualities=["480p", "720p", "1080p", "2k"],       # quality 枚举（文档原文，k 小写）
    aspect_ratios=["16:9", "4:3", "3:2", "21:9", "1:1", "9:16", "3:4", "2:3"],
    refs=dict(images=30, videos=5, audios=5),         # 融合视频（参考生视频）上限，文档原文
)
V7_PER_SECOND = {             # USD / 秒，有声无声同价，弹窗价（0.001 × 分辨率倍率 × 1.33）
    "480p": "0.0479",
    "720p": "0.0944",
    "1080p": "0.1889",
    "2k": "0.3551",
}
V7_LOWEST = "0.0479"
# V7 比官方价贵约 33%，所以 V7 页不写折扣、不印官方价，只写起步价。

# ---------------------------------------------------------------- 接口（AnyAIGC 文档，POST/GET 都走 https://anyaigc.ai）
EP = dict(
    text="/openapi/v2/video/text/generate",
    image="/openapi/v2/video/img/generate",
    transition="/openapi/v2/video/transition/generate",
    fusion="/openapi/v2/video/fusion/generate",
    extend="/openapi/v2/video/extend/generate",
    result="/openapi/v2/video/result/{video_id}",
    upload_image="/openapi/v2/image/upload",
    upload_media="/openapi/v2/media/upload",
)
# 文档页链接：leaf 取侧边栏 apifoxApiId（去掉 g: 前缀），platform 为 pixverse（查询接口为 ali-pix）
_DOC = "https://docs.anyaigc.ai"
DOCS_LEAF = dict(text="461278739", image="461514629", transition="461552497", fusion="461587752",
                 extend="461572845", result="461280674", upload_image="461746750", upload_media="461746956")
DOCS_PATH = dict(text="pixverse/openapi/v2/video/text/generate", image="pixverse/openapi/v2/video/img/generate",
                 transition="pixverse/openapi/v2/video/transition/generate", fusion="pixverse/openapi/v2/video/fusion/generate",
                 extend="pixverse/openapi/v2/video/extend/generate", result="ali-pix/openapi/v2/video/result/%7Bvideo_id%7D",
                 upload_image="pixverse/openapi/v2/image/upload", upload_media="pixverse/openapi/v2/media/upload")


def docs_url(key, lang="zh"):
    prefix = _DOC + ("/en" if lang != "zh" else "")
    return f"{prefix}/reference/{DOCS_PATH[key]}?leaf={DOCS_LEAF[key]}"


# 返回字段：用 PixVerse 上游文档（用户 2026-12-25 同意）。AnyAIGC 文档只有占位示例，页面代码里写这些字段，交付时说明出处。
RESP = dict(
    ok_field="ErrCode",            # 0 表示请求成功；HTTP 200 不等于成功
    id_field="Resp.video_id",
    url_field="Resp.url",
    status_done=1, status_running=5, status_moderation_failed=7, status_failed=8,
    poll_seconds="3–5",
)

# 请求示例（文档示例值）
PAYLOAD_GEN_T2V = {"model": "v5.5", "prompt": "A cat running on grass", "duration": 5, "quality": "720p", "aspect_ratio": "16:9"}
PAYLOAD_GEN_I2V = {"model": "v5.5", "img_id": 123456, "prompt": "A cat running on grass", "duration": 5, "quality": "720p"}
PAYLOAD_V7_T2V = {"model": "v7", "prompt": "A cat running on grass at sunset", "duration": 10, "quality": "720p",
                  "aspect_ratio": "16:9", "generate_audio_switch": True}

# ---------------------------------------------------------------- 官方示例视频（只引用官方地址，不下载；V7 页用）
V7_SOURCE = "https://pixverse.ai/en/model/pixverse-v7"
V7_CLIPS = [
    ("https://media.pixverse.ai/asset/media/continuous-take.mp4", "PixVerse V7 60-second continuous scene"),
    ("https://media.pixverse.ai/asset/media/timeline-dance.mp4", "PixVerse V7 timed dance music video"),
    ("https://media.pixverse.ai/asset/media/camera-skateboard.mp4", "PixVerse V7 New York skateboard tracking shot"),
    ("https://media.pixverse.ai/asset/media/audio-french.mp4", "PixVerse V7 French scarf product presentation"),
]
# pixverse-video 页：官方只有 V6 模型页给出标明型号的视频，但本页写 V3.5–V6 合集，不放示例视频，避免型号对不上。

# ---------------------------------------------------------------- 两页互链（section#family）
FAMILY = [
    ("pixverse-video", "PixVerse", "V3.5–V6 · 文生 / 图生 / 首尾帧 / 延长"),
    ("pixverse-video-v7", "PixVerse V7", "3–60 秒 · 2K · 参考生视频"),
]
FAMILY_EN = [
    ("pixverse-video", "PixVerse", "V3.5–V6 · text, image, first/last frame, extend"),
    ("pixverse-video-v7", "PixVerse V7", "3–60 s · 2K · reference-to-video"),
]


# ---------------------------------------------------------------- 两页共用的标准文案（企业接入、支付、信任、固定 FAQ）
# 口径来自 CLAUDE.md「企业接入」「支付方式」「信任与保障」。与标准版本的唯一差别：
#   信任清单和「是否掺假」FAQ 去掉了「官方模型渠道」（用户 2026-12-25：不写「官方渠道」「授权」「合作」）。
#   所以这两页不能运行 scripts/trust.py（它会整体替换信任版块，把「官方渠道」写回去）；
#   信任版块由 pixverse_render.page() 直接输出，格式与 trust.py 一致（<!-- TRUST --> 包裹，ul.trust-list）。
PRIVACY = "/privacy"
ZH_STD = dict(
    ent=[("增值税发票", "普票、专票都能开", "按实际充值金额开具增值税普通发票或增值税专用发票，方便企业报销和抵扣。"),
         ("对公转账", "公司账户直接付款", "支持企业对公转账充值，无需个人垫付，账目清晰。"),
         ("签订合同", "满足采购与法务流程", "可与 AnyAIGC 签订服务合同，适配企业内部的采购审批要求。"),
         ("专属对接", "客服与技术支持", "提供专属客服和技术对接，协助完成接入、迁移和日常问题排查。")],
    pay_label="支持的支付方式",
    pay=["微信支付", "支付宝", "USDT", "信用卡", "对公转账"],
    sales="联系企业客服",
    trial="先注册试用",
    trust_h2="为什么可以放心用 AnyAIGC",
    trust=[("注册送 500 万 Token", "新用户注册即送试用额度，先测效果再充值。"),
           ("$1 起充，余额可退", "最低 1 美元起充，未使用余额可申请退款，不收手续费。"),
           ("不掺假，不降智", "不用低配或逆向模型冒充。"),
           ("内容不留存、不训练", f'除法律法规要求外，不对你的输入输出做持久化存储，也不用于训练。详见<a href="{PRIVACY}">隐私政策</a>。'),
           ("账单透明，可设额度", "控制台可查每次调用的 Token 与扣费明细，可给每个 API Key 设置额度上限。"),
           ("7×24 客服", f'随时<a href="{SUPPORT}">联系客服</a>，接入、计费和故障问题都有人响应。')],
    trust_cta="先注册领取 500 万 Token",
    # 固定 FAQ（顺序：开票、对公转账、支付方式放前面，试用、退款、数据放最后，和 trust.py / payments.py 的位置习惯一致）
    faq_fixed=[
        ("AnyAIGC 能开发票吗？支持增值税专票吗？", "支持。可按实际充值金额开具增值税普通发票和增值税专用发票，联系企业客服办理即可。"),
        ("企业可以对公转账和签合同吗？", "可以。支持企业对公转账充值，可签订服务合同，并提供专属客服与技术对接。"),
        ("支持哪些支付方式？", "支持微信支付、支付宝、USDT 和信用卡充值，企业还可以对公转账，并开具增值税普通发票或专用发票。余额按美元计价，对平台所有模型通用。"),
        ("新用户有免费试用额度吗？", "有。新用户注册后赠送 500 万 Token 的试用额度，可以先测试效果再决定是否充值。最低 1 美元起充。"),
        ("余额可以退款吗？", "可以。未使用的余额可以申请退款，不收取手续费。具体流程请联系客服。"),
        ("会不会用低配模型冒充？我的数据安全吗？", "不用低配或逆向模型冒充。除法律法规要求外，我们不会对你的输入输出内容做持久化存储，也不会用于训练模型；控制台可以查看每次调用的 Token 与扣费明细。"),
    ],
    nav=["模型专题", "模型广场", "价格", "企业接入", "API 文档"],
    foot_brand="一个 Base URL、一个 API Key，统一调用 300+ 模型。",
    foot_groups=("产品", "资源", "条款"),
    legal=("© 2026 AnyAIGC。PixVerse 是其权利人的商标。示例视频来自 PixVerse 官方网站，版权归其权利人所有。"
           "AnyAIGC 是独立 API 服务商，与 PixVerse 无隶属关系。商用以 PixVerse 官方条款为准。"),
)
EN_STD = dict(
    ent=[("Self-service invoices", "Issue them yourself", "Issue an invoice in the console for the amount you actually topped up, whenever you need one."),
         ("Dedicated support", "Account and technical contact", "A dedicated support and technical contact to help with integration, migration and routine troubleshooting.")],
    pay_label="Payment methods",
    pay=["WeChat Pay", "Alipay", "USDT", "Credit card"],
    sales="Talk to sales",
    trial="Start with a free account",
    trust_h2="Why teams trust AnyAIGC",
    trust=[("5M free tokens to start", "New accounts get trial credit, so you can test before you top up."),
           ("Top up from $1, refundable", "Top up from $1. Unused balance can be refunded with no fee."),
           ("Real models, no substitutes", "Never cheaper or reverse-engineered substitutes."),
           ("No retention, no training", f'Unless the law requires it, your prompts and outputs are not persistently stored or used for training. See the <a href="{PRIVACY}">privacy policy</a>.'),
           ("Transparent billing, spend caps", "See tokens and cost for every request in the console, and set a quota on each API key."),
           ("24/7 support", f'<a href="{SUPPORT}">Contact support</a> any time about integration, billing or incidents.')],
    trust_cta="Sign up for 5M free tokens",
    faq_fixed=[
        ("Can I get an invoice from AnyAIGC?", "Yes. You can issue invoices yourself in the console, for the amount you actually topped up."),
        ("Which payment methods are supported?", "You can top up with WeChat Pay, Alipay, USDT or a credit card. Your balance is in USD and works across every model on the platform. Invoices can be issued in the console for the amount you topped up."),
        ("Is there free trial credit for new users?", "Yes. New accounts get 5 million tokens of trial credit, so you can test before deciding to top up. Top-ups start at $1."),
        ("Can I get a refund on my balance?", "Yes. Unused balance can be refunded with no fee. Contact support to start a refund."),
        ("Are these the real models? Is my data safe?", "Requests never go to cheaper or reverse-engineered substitutes. Unless the law requires it, we do not persistently store your prompts or outputs or use them for training, and the console shows tokens and cost for every request."),
    ],
    nav=["Models", "Model catalog", "Pricing", "Enterprise", "API docs"],
    foot_brand="API access to 300+ models through one Base URL and one API key.",
    foot_groups=("Product", "Resources", "Legal"),
    legal=("© 2026 AnyAIGC. PixVerse is a trademark of its owner. Sample videos come from PixVerse's official website and belong to their rights holders. "
           "AnyAIGC is an independent API provider and is not affiliated with PixVerse. Commercial use is subject to PixVerse's official terms."),
)
