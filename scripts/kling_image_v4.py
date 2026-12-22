"""Build the Kling Image 4.0 Chinese topic page and register it.

Run: python scripts/kling_image_v4.py   (re-running gives the same result)

Facts (checked 2026-12-22):
- Marketplace model id kling-image-v4. The card price ($0.0012) is only the
  base unit; the model detail modal has the real per-image tiers for the
  Kling-2 group (drafts/kling-image-v4/pricing-modal.txt):
  single/series 2K $0.0750, 4K $0.1119, 8K $0.1868, reference image/subject
  $0.00357, long images $0.2797-$1.026. Docs base prices x group ratio 1.19.
- Docs (leaf c:1797393439703 / c:1797399429909 / c:1797399520353):
  POST /kling/image-generation/kling-4.0, POST /kling/long-image-generation/kling-4.0,
  GET /kling/tasks?task_ids=... (free). Model is selected by the path, there is
  no model_name field. Task status: submitted / processing / succeeded / failed;
  results are in data[].outputs[].url (watermark_url when watermark enabled).
- Official Kling facts and examples (drafts/kling-image-v4/official-features.md):
  API launched 2026-11-17; standard images 2k/4k/8k; series 2-10 or auto;
  references <=10 with @id; long images are one flat image, ecommerce needs
  1-3 product images, web page allows one style + one subject reference.
  No pixel sizes, no concurrency, no inpainting, no layer/text editing via API.
  Official list price is $0.063 for a 2K image, so the marketplace price is
  NOT a discount versus official: the page must not say "约官方 X 折".
- Chinese page first (user reviews it before en/ja/ko/es/de). The slug is in
  scripts/check_topics.py ZH_ONLY_PENDING until the other languages exist.
"""

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.anyaigc.ai"
REG = "https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9"
SUPPORT = "https://anyaigc.ai/customersupport?aff=oOK7&channel=c_wpduopc9"
CONSOLE = "https://anyaigc.ai/console?aff=oOK7&channel=c_wpduopc9"
PRICING = "https://anyaigc.ai/pricing?aff=oOK7&channel=c_wpduopc9"
SLUG = "kling-image-v4"
MODEL = "kling-image-v4"
DATE = "2026-12-22"
VER = "20261106"
CSS_VER = DATE.replace("-", "") + "b"
DOC = "https://docs.anyaigc.ai/reference/kling/image-generation/kling-4.0?leaf=c%3A1797393439703"
DOC_LONG = "https://docs.anyaigc.ai/reference/kling/long-image-generation/kling-4.0?leaf=c%3A1797399429909"
DOC_QUERY = "https://docs.anyaigc.ai/reference/kling/tasks?leaf=c%3A1797399520353"
OFFICIAL = "https://www.klingai.com/document-api/api/usage-guide/kling-image-4-0"
OFFICIAL_HOME = "https://www.klingai.com/"
IMG = f"/assets/models/{SLUG}"

P2K, P4K, P8K, PREF = "0.0750", "0.1119", "0.1868", "0.00357"
LONG_ROWS = [
    ("长图 · 网页设计 1K", "0.6533"), ("长图 · 网页设计 2K", "0.7092"),
    ("长图 · 电商详情（短）1K", "0.2797"), ("长图 · 电商详情（短）2K", "0.3356"),
    ("长图 · 电商详情（中）1K", "0.5593"), ("长图 · 电商详情（中）2K", "0.6533"),
    ("长图 · 电商详情（长）1K", "0.9330"), ("长图 · 电商详情（长）2K", "1.026"),
]
OFFERS = [("单图 / 组图 2K", P2K), ("单图 / 组图 4K", P4K), ("单图 / 组图 8K", P8K)] + LONG_ROWS

TZ = dict(
    title="Kling Image 4.0 API 价格与接入｜原生 8K/组图/长图 - AnyAIGC",
    desc=("Kling Image 4.0（kling-image-v4）API：2K/4K/8K 单图与组图 $0.0750/$0.1119/$0.1868 每张，"
          "支持多参考图、中英文文字绘制、电商详情页长图，附接入示例，支持对公转账和增值税专票。"),
    keywords=("Kling Image 4.0 API,可灵图像 4.0 API,可灵图片 4.0 API,kling-image-v4,Kling Image API 价格,"
              "可灵 4.0 生图 API 价格,Kling Image 4.0 长图,可灵 电商详情页 长图 API,Kling Image 4.0 API 企业,"
              "Kling Image 4.0 API 发票,可灵 API"),
    h1="Kling Image 4.0 API",
    eyebrow="可灵 · AI 图像",
    lead=("Kling Image 4.0 是快手可灵的图像生成模型，支持文生图、图生图、多参考图、关联组图、原生 2K/4K/8K 直出，"
          "以及电商详情页和网页设计长图。在 AnyAIGC 上模型名为 <code>kling-image-v4</code>，单图/组图 2K "
          f"<strong>${P2K} / 张</strong>起，失败不收费。"),
    cta="获取 API Key",
    price_btn="价格",
    facts=[("模型", f"<code>{MODEL}</code>"), ("2K 价格", f"${P2K} / 张起"),
           ("输出", "2K · 4K · 8K"), ("对公 · 专票", "支持")],
    cap_kicker="MODEL CAPABILITIES",
    cap_h2="Kling Image 4.0 能做什么",
    cap_p="文生图、图生图、组图和长图共用同一套请求格式。清晰度按 2K、4K、8K 档位选择，官方没有公布具体像素尺寸。",
    caps=[
        ("相机级真实感", "自然光、皮肤与材质纹理、人物表情和姿势更接近实拍。适合人像、生活方式摄影和电影静帧。"),
        ("原生 8K 直出", "单图和组图支持 2k、4k、8k 三档；长图只支持 1k、2k。8K 给大幅面展示和后期裁切留出空间。"),
        ("文字排版与多语种", "单张图最多生成 2,000 个字符，可在提示词里指定标题、副标题、小字和位置，也能写「字体为：长风手书体」。"),
        ("多参考图与主体", "参考图和主体合计最多 10 个，在提示词里用 @id 指定各自用途，分别参考人物、服装、商品和风格。"),
        ("关联组图", "一个提示词生成 2–10 张内容关联、风格统一的独立图片；series_amount 也可设为 auto，由模型规划整套内容。"),
        ("电商详情页长图", "一次生成一张完整详情长图，商品图必传 1–3 张，长度可选 short、medium、long。"),
        ("网页设计长图", "一次生成一张完整网页视觉长图；可传 1 张风格参考图和 1 张主体参考图，也可只传提示词。"),
        ("图生图与风格转绘", "参考图按提示词重新生成画面，可换背景、转风格、做三视图；它不是像素级无损的原图编辑。"),
        ("异步任务与回调", "提交后返回任务 ID，可轮询，也可填写回调地址接收状态；还能用自己的订单号作任务 ID 来查询，查询免费。"),
    ],
    use_h2="适用场景",
    uses=[
        ("电商详情页与主图", "上传 1–3 张商品图，直接生成整页详情长图；也可用组图一次输出主图、细节、场景等成套素材。"),
        ("海报与品牌视觉", "指定文案、字体、位置和层级，生成中文或英文海报、促销图、贺卡。"),
        ("影视分镜与角色设定", "用系列模式保持角色、服装和场景一致，按镜头逐张描述分镜。"),
        ("绘本与演示页面", "一页一个完整画面，整套统一画风与字体，适合绘本、课程页和演示稿。"),
        ("多语言营销素材", "同一套商品和构图可按官方列出的文字语种（简体中文、繁体中文、英语、日语、韩语、西班牙语、葡萄牙语）分别出图。"),
        ("批量创意验证", "先用 2K 快速验证构图和文案，确认方向后再用 4K/8K 出最终图。"),
    ],
    price_h2="Kling Image 4.0 API 价格",
    billing=[("按张计费", "单图 / 组图同价"), ("输入参考图另计", f"每张 ${PREF}"),
             ("失败不收费", "任务查询免费"), ("余额通用", "一个 Key 调用 300+ 模型")],
    th=("功能", "模型名", "单价（USD）"),
    groups=[
        ("单图 / 组图（文生图、图生图、系列组图）", [
            ("单图 / 组图 2K", P2K),
            ("单图 / 组图 4K", P4K),
            ("单图 / 组图 8K", P8K)]),
        ("输入参考", [("参考图 / 主体（每张输入图，1 个主体按 1 张参考图计）", PREF)]),
        ("长图（每次返回 1 张完整长图）", LONG_ROWS),
    ],
    formula=("单次费用 = 输出张数 × 档位单价 + 参考图张数 × 参考图单价；组图 auto 先按 10 张预扣，完成后按实际张数结算。"
             "电商详情页必须提供 1–3 张商品图。"),
    note="价格为模型广场最低价，单位 USD，失败不收费；实时价格以模型广场为准。",
    cost_h2="成本示例",
    costs=[
        ("单次生成 4 张 2K 图", f"4 × ${P2K}", "$0.3000"),
        ("4K 单图 + 2 张参考图", f"${P4K} + 2 × ${PREF}", "$0.11904"),
        ("电商详情页 medium 2K + 1 张商品图", f"$0.6533 + ${PREF}", "$0.65687"),
    ],
    catalog="在模型广场查看",
    qs_h2="接入 Kling Image 4.0 API",
    steps=["注册 AnyAIGC 并创建 API Key，放进 ANYAIGC_API_KEY 环境变量",
           "POST /kling/image-generation/kling-4.0 提交任务，拿到 data.id",
           "GET /kling/tasks?task_ids=... 轮询，status 为 succeeded 后下载图片"],
    qs_note=("模型由接口路径选择，不需要 model_name。contents 里必须有且只有 1 条 prompt；参考图和主体用 @id 引用，合计最多 10 个。"
             "长图接口另用 skill 区分：ecommerce 必传 1–3 张商品图，webpage 最多各传 1 张风格和主体参考图。"
             "长图不支持 n、series_amount、aspect_ratio，传了会返回 400（不扣费）。结果链接有效期有限，请及时下载。"),
    doc_link="图像生成 4.0 接口文档",
    long_link="长图生成 4.0 文档",
    query_link="任务查询文档",
    prompt="一只橘猫坐在窗台上，午后阳光，胶片质感",
    poll="# 每 5 秒查询一次，status 为 succeeded 后打印图片地址",
    ent_h2="企业接入 Kling Image 4.0 API",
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
    fam_p="按任务选择模型：先确定是图片、视频生成、控制、声音还是素材资产，再比较模式和价格。",
    faq_h2="Kling Image 4.0 API 常见问题",
    faq=[
        ("Kling Image 4.0 API 多少钱？",
         f"按张计费，单图/组图 2K ${P2K}、4K ${P4K}、8K ${P8K}；参考图或主体每张 ${PREF}；"
         "电商详情页和网页设计长图按技能、长度和清晰度计价，完整价格见上方价格表。单位 USD，失败不收费，实时价格以模型广场为准。"),
        ("模型名是什么？和 Kling 4.0 视频是同一个模型吗？",
         f"AnyAIGC 模型名是 {MODEL}，调用图像接口时由路径选择模型，不需要 model_name。它和 Kling 4.0 视频模型不同："
         "图片用 /kling/image-generation/kling-4.0 和 /kling/long-image-generation/kling-4.0，视频使用另一组接口。"),
        ("单图和组图有什么区别？张数怎么设置？",
         "单图用 settings.result_type=single（默认），n 控制 1–9 张，默认 1；组图用 result_type=series，series_amount 控制 2–10 张，默认 4，"
         "也可以填 auto，由模型按内容规划数量。系列模式里 n 不生效。一张图里画三视图或四宫格仍属于单图。"),
        ("支持哪些分辨率和画幅？",
         "单图和组图支持 2k、4k、8k，默认 2k；长图支持 1k、2k，默认 1k。单图和组图的画幅为 auto 或 16:9、9:16、1:1、4:3、3:4、3:2、2:3、21:9。"
         "长图不使用 aspect_ratio。分辨率是清晰度档位，官方不公布具体像素宽高。"),
        ("最多能传几张参考图？怎么引用？",
         "参考图和主体合计最多 10 个。给每个素材设置任务内唯一的 id，在提示词里用 @id 说明用途，例如「人物参考 @person，"
         "服装参考 @outfit」。没有在提示词里显式引用的素材也会参与参考。图片支持 JPG/JPEG/PNG，单张不超过 30 MB，宽高至少 300 px，宽高比在 2:5–5:2 之间。"),
        ("文字渲染支持哪些语言？能直接出长段中文吗？",
         "官方发布说明列出简体中文、繁体中文、英语、日语、韩语、西班牙语和葡萄牙语 7 种，单张图最多 2,000 个字符。"
         "可在提示词里指定标题、副标题、小字、字体和位置。实际效果受语种、字体、文字密度和布局影响，专有名词、数字、标点和小字需要在生成后校对，不建议直接承诺长段文字零错误。"),
        ("电商详情页长图怎么生成？",
         "调用 POST /kling/long-image-generation/kling-4.0，settings.skill 填 ecommerce，并传 1–3 张商品图（type=refer_image）。"
         "length 可选 short（约 2–5 个内容模块）、medium（默认，约 6–10 个）或 long（约 11–18 个），resolution 为 1k 或 2k。"
         "每次返回 1 张完整长图，不是多张切片，也不是 HTML 或可编辑设计文件。"),
        ("网页设计长图怎么生成？",
         "同一个长图接口，settings.skill 填 webpage。可选 1 张 style_refer_image 风格参考图和 1 张 subject_refer_image 主体参考图，"
         "也可以只传提示词。网页设计不支持 length，也不使用标准单图的 n、series_amount、aspect_ratio；每次返回 1 张完整图片，不是网页代码。"),
        ("结果怎么获取？图片链接能保存多久？",
         "提交成功返回 data.id，用 GET /kling/tasks?task_ids=... 查询，也可填 options.external_task_id 后按 external_task_ids 查询，"
         "还可以配置 callback_url 接收状态变化。status 为 succeeded 时，从 data[].outputs[].url 取图片；开启水印时另有 watermark_url。"
         "链接有效期有限，请及时下载保存，不要长期依赖原链接。查询接口免费。"),
        ("组图选 auto 会怎样扣费？失败扣费吗？",
         "组图 auto 会先按 10 张预扣，任务完成后按实际生成张数结算。参考图和主体也计入费用。"
         "任务失败不收费；长图请求传入不支持的参数会返回 400，且不扣费。"),
        ("Kling Image 4.0 适合做无损局部重绘或图层编辑吗？",
         "接口文档没有提供蒙版、局部重绘或对象选择参数。参考图生成会按提示词重新生成画面，不保证原图像素级无损。"
         "官方 Creative Studio 里的文字编辑、图层拆分是创作工具功能，不是 API 返回可编辑文件；需要这些能力请在生成后另行设计制作。"),
        ("生成内容可以商用吗？",
         "生成内容的使用权和内容政策以快手可灵官方条款为准。使用商品图、人物照片或其他参考素材时，你应拥有相应权利或授权；"
         "电商详情页里的价格、规格和品牌故事需要自行核对，不能把生成文字直接当作事实。"),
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
    final_h2="开始调用 Kling Image 4.0",
    final_p="注册即送 500 万 Token 试用额度。",
    links=[("Kling 全系总览", "/zh/models/kling"), ("全部模型专题", "/zh/models/"),
           ("模型广场", PRICING), ("图片生成 API 对比", "/zh/image-api")],
    nav=["模型专题", "模型广场", "价格", "企业接入", "API 文档"],
    foot_brand="国内外大模型 API 中转平台。一个 Base URL、一个 API Key，统一调用 300+ 模型。",
    foot=[("产品", [("模型专题", "/zh/models/"), ("模型广场", PRICING), ("控制台", CONSOLE)]),
          ("资源", [("API 文档 ↗", DOC), ("Kling 官方使用手册 ↗", OFFICIAL), ("联系我们", SUPPORT)]),
          ("条款", [("隐私政策", "/privacy"), ("服务条款", "/terms")])],
    legal=("© 2026 AnyAIGC。Kling、可灵是快手的商标。示例图片来自 Kling 官方使用手册与官网，版权归其权利人所有。"
           "AnyAIGC 是独立 API 服务商，与快手可灵无隶属关系。商用授权以快手可灵官方条款为准。"),
    crumbs=["首页", "模型专题", "Kling", "Kling Image 4.0"],
    fam_name="Kling Image 4.0",
    fam_sub="原生 8K · 组图与电商长图",
    hub_desc="可灵新一代生图模型，原生 8K、多参考图、关联组图与电商长图",
    hub_tags=["图片", "原生 8K", "组图", "电商长图"],
    hub_price=f"${P2K} / 张起",
)

PROMPTS_ZH = {
    "realism": "纪实摄影，一位生活在高原或西北地区的年长亚洲男性正面肖像，皮肤呈深棕红色，脸上布满真实细密的皱纹与日晒痕迹，浓黑眉毛，眼神沉稳坚毅，嘴唇微微抿起，下巴和嘴角留有灰白色短胡茬。头戴厚实的黑白拼色羊毛毡帽，帽子体积较大，边缘毛绒质感清晰，身穿浅驼色粗呢翻领外套，内搭深色衣物。 人物直视镜头，表情克制严肃，面部几乎占满整个画面。超近距离正面特写，竖版居中构图，镜头与人物视线平齐，轻微长焦压缩感。背景为干净通透的浅蓝色天空，完全虚化，没有多余元素。强烈自然日光从侧前方照射，在鼻梁、额头和脸颊形成明显高光与阴影，强调真实皮肤纹理、毛孔、皱纹和风吹日晒的质感。",
    "poster": "画面以大面积的排版文字为视觉中心，背景为户外的沙漠风景，整体配色以棕黄色为主，呈现出构图较好的中心构图。画面正中偏下占据主要位置的是白色超大号粗体手写体中文标题\"百日出行\"与\"夏计划\"分两行居中排列，字间距和行间距紧凑，笔画边缘呈毛糙的蜡笔或粉笔质感，部分笔画有连笔和变形。主标题左侧是黄色小号粗体黑体数字日期\"07.01\"与\"08.31\"，中间有黄色横线分隔。右上角为黄色小号黑体正文\"37°C\"与\"summer\"分两行右对齐排列，下方带有一个黄色的太阳图标。画面左下角为黄色小号粗体黑体宣传标语\"我们自由\"与\"呼吸着37°C的夏天\"分两行左对齐排列。背景的沙漠在白天自然光与太阳光的45度斜侧光照射下，连绵起伏的沙丘表面带有风吹过的波浪状纹理，向阳面的亮黄色与背阴面的深棕色形成高对比度的暖色调硬光光影。画面偏左上方有一名身穿橙色上衣与深色短裤、头戴帽子的人物，双臂向两侧张开，身体向后倾斜呈站立姿态。画面右上方带有一个黄色的笑脸涂鸦图案，由一条白线连接至画面左侧。这是一张非写实、极简主义风格的数字排版拼贴艺术平面设计品牌海报。",
    "book": "生成一组四页的儿童连环画，讲述小狐狸寻找春天的故事。每页是一张独立的完整画面，不拼图、不使用四宫格。全套采用温暖清新的水彩童书插画风格，色调柔和，画面简洁，四页中的小狐狸始终保持橘红色毛发、白色胸口、绿色围巾和小挎包。每页底部留出清晰的故事概要区，文字不要遮挡主体，四页概要均使用同一种字体，字体为：长风手书体。\n第1页：早晨，小狐狸背着小挎包站在森林路口，望着远处的小山和嫩绿色树芽。页底文字：“小狐狸出发了，它想找到春天。”\n第2页：小狐狸蹲在溪水旁，观察石头边刚刚冒出的嫩芽，阳光映在水面上。页底文字：“溪水唱着歌，嫩芽探出了头。”\n第3页：小狐狸走过开满小花的草地，一只蝴蝶在它鼻尖前飞舞，小狐狸露出惊喜的表情。页底文字：“花开了，蝴蝶也来迎接它。”\n第4页：小狐狸坐在盛开的树下，与小兔一起分享野餐，远处的森林明亮而温暖。页底文字：“原来，春天就在我们的身边。”",
    "board": "生成四张连贯的写实仙侠短剧分镜，9:16 竖向，每张为独立画面，不拼图。女主参考 @heroine，男主参考 @hero，场景参考 @peach_forest，桃花外形参考 @peach_blossom。第1张：女主从桃树后探出身子，微笑看向男主。第2张：女主将一朵桃花插在男主的发饰旁。第3张：男主、女主在桃树下相握着手，轻轻对视。第4张：女主倚在男主肩旁，男主发饰上的桃花仍在。保持同一角色的五官、发型、服饰，以及桃花林场景与画面风格一致。",
    "sheet": "根据 @character 中的人物外观，生成一张纯白色背景的同一角色的标准三视图（正面全身、侧面全身、背面全身），画面左侧为角色高清面部特写，右侧整齐排列三个全身视角，角色五官、发型、服饰、外形、画面风格在所有视图中完全一致。",
    "surf": "以 @ref_2 这块复古蓝白红条纹冲浪板为主体，@ref_1 这个男人为模特，规划一组完整电商产品组图：包含纯色背景正面主图、侧面与底部结构展示、板面纹理与尾鳍细节特写、尺寸与材质信息图、冲浪者海上实拍、沙滩与车载户外场景图及配件收纳展示，整体采用清爽海岸蓝与暖沙色调，突出复古设计、轻盈耐用、稳定操控和专业运动质感。不要拼图，每一张都是单图。",
    "pot": "参考素材职责：@ref_1：红色带盖铸铁锅商品。\n给我生成一个铸铁锅的电商详情页",
    "web": "生成一个陶瓷制造商品牌网店网页",
}

EXT = ' target="_blank" rel="noopener"'

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kling_image_v4_en as EN  # noqa: E402

DOC_EN = "https://docs.anyaigc.ai/en/reference/kling/image-generation/kling-4.0?leaf=c%3A1797393439703"
DOC_LONG_EN = "https://docs.anyaigc.ai/en/reference/kling/long-image-generation/kling-4.0?leaf=c%3A1797399429909"
DOC_QUERY_EN = "https://docs.anyaigc.ai/en/reference/kling/tasks?leaf=c%3A1797399520353"
OFFICIAL_EN = "https://kling.ai/document-api/api/usage-guide/kling-image-4-0"
DOCS = {"zh": (DOC, DOC_LONG, DOC_QUERY), "en": (DOC_EN, DOC_LONG_EN, DOC_QUERY_EN)}
LANG_ATTR = {"zh": "zh-CN", "en": "en"}
OG_LOCALE = {"zh": ("zh_CN", "en_US"), "en": ("en_US", "zh_CN")}
HOME = {"zh": "/", "en": "/en/"}
BRAND_ALT = {"zh": "AnyAIGC Kling Image 4.0 API", "en": "AnyAIGC Kling Image 4.0 API"}

TEN = EN.build(SUPPORT, PRICING, DOC_EN, OFFICIAL_EN, CONSOLE, MODEL)
TEN["prompt_ex"] = "An orange cat sitting on a windowsill in afternoon light, film look"
TABLE = {"zh": TZ, "en": TEN}


def tx(lang):
    return TABLE[lang]


def h(v):
    return escape(str(v), quote=True)


def payload(lang="zh"):
    return {"contents": [{"type": "prompt", "text": tx(lang)["prompt"]}],
            "settings": {"result_type": "single", "n": 1, "resolution": "2k", "aspect_ratio": "auto"}}


def payload_series(lang="zh"):
    text = ("参考 @heroine 的人物身份和 @peach_forest 的场景，生成同一角色、同一画风的 4 张仙侠短剧分镜。"
            if lang == "zh" else tx(lang)["series_prompt"])
    return {"contents": [
        {"type": "prompt", "text": text},
        {"type": "refer_image", "url": "https://example.com/heroine.png", "id": "heroine"},
        {"type": "refer_image", "url": "https://example.com/peach-forest.png", "id": "peach_forest"}],
        "settings": {"result_type": "series", "series_amount": 4, "resolution": "2k", "aspect_ratio": "9:16"},
        "options": {"external_task_id": "my-order-001"}}


def payload_long(lang="zh"):
    text = "为这款保温杯生成电商详情页，突出保温 12 小时和轻量" if lang == "zh" else tx(lang)["long_prompt"]
    return {"contents": [
        {"type": "prompt", "text": text},
        {"type": "refer_image", "url": "https://example.com/product.png"}],
        "settings": {"skill": "ecommerce", "length": "medium", "resolution": "2k"}}


def curl(lang="zh"):
    body = json.dumps(payload(lang), ensure_ascii=False, indent=2)
    comment = "# 用返回的 data.id 查询结果" if lang == "zh" else tx(lang)["curl_comment"]
    return ('curl --request POST "https://anyaigc.ai/kling/image-generation/kling-4.0" \\\n'
            '  --header "Authorization: Bearer $ANYAIGC_API_KEY" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            f"  --data '{body}'\n\n"
            f'{comment}\n'
            'curl "https://anyaigc.ai/kling/tasks?task_ids=$TASK_ID" \\\n'
            '  --header "Authorization: Bearer $ANYAIGC_API_KEY"')


PY = '''import json
import os
import time
import urllib.parse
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


payload = __BODY__

result = call("POST", "/kling/image-generation/kling-4.0", payload)
task_id = result["data"]["id"]
print("task_id:", task_id)

__COMMENT__
for _ in range(120):
    tasks = call("GET", "/kling/tasks?" + urllib.parse.urlencode({"task_ids": task_id}))["data"]
    if tasks:
        task = tasks[0]
        if task["status"] == "succeeded":
            break
        if task["status"] == "failed":
            raise RuntimeError(task.get("message"))
    time.sleep(5)
else:
    raise TimeoutError(task_id)

for output in task["outputs"]:
    print(output["url"])'''


def python(lang="zh"):
    return PY.replace("__BODY__", json.dumps(payload(lang), ensure_ascii=False, indent=4)).replace("__COMMENT__", tx(lang)["poll"])


def json_block(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def family_items(lang):
    """Existing Kling family list (from the V4 video page of that language), new image model after 3.0."""
    src = (ROOT / lang / "models" / "kling-video-v4.html").read_text(encoding="utf-8")
    ul = re.search(r'<section class="k-section k-family" id="family">.*?<ul>(.*?)</ul>', src, re.S).group(1)
    items = re.findall(r'<li class="[^"]*"><a href="/\w+/models/([^"]+)"><strong>(.*?)</strong><span>(.*?)</span></a></li>', ul)
    items = [i for i in items if i[0] != SLUG]
    at = next(k for k, i in enumerate(items) if i[0] == "kling-image-3.0") + 1
    items.insert(at, (SLUG, tx(lang)["fam_name"], tx(lang)["fam_sub"]))
    return items


def family_html(lang, current, items):
    lis = "".join(
        f'<li class="{"is-current" if s == current else ""}"><a href="/{lang}/models/{s}"><strong>{n}</strong><span>{d}</span></a></li>'
        for s, n, d in items)
    return f"<ul>{lis}</ul>"


def image_size(src):
    try:
        from PIL import Image
        with Image.open(ROOT / "assets" / "models" / SLUG / src) as im:
            return f' width="{im.size[0]}" height="{im.size[1]}"'
    except Exception:
        return ""


def figure(src, alt, caption=""):
    cls = "k4-scroll" if src.startswith(("pot-long", "web-long", "en-ecom-long", "en-web-long")) else ""
    cap = f"<figcaption>{h(caption)}</figcaption>" if caption else ""
    return f'<figure class="{cls}"><img src="{IMG}/{src}" alt="{h(alt)}"{image_size(src)} loading="lazy" decoding="async">{cap}</figure>'


def row(group, refs=False):
    figs = "".join(figure(src, alt, cap) for src, alt, cap in group)
    cls = "k4-row k4-refs" if refs else "k4-row"
    return f'<div class="{cls}" style="--n:{len(group)}">{figs}</div>'


def example(lang, title, lead, rows, prompt, note="", wide=False):
    """rows: list of (is_reference_row, [(file, alt, caption), ...])"""
    figs = "".join(row(group, refs) for refs, group in rows)
    label = "官方示例提示词" if lang == "zh" else tx(lang)["ex_prompt_label"]
    notes = [note] if isinstance(note, str) else list(note or [])
    note_html = "".join(f'<p class="k4-note">{h(n)}</p>' for n in notes if n)
    details = (f'<div class="k4-prompt"><p class="k4-prompt-label">{label}</p><pre tabindex="0"><code>{h(prompt)}</code></pre></div>'
               if prompt else "")
    return (f'<article class="k4-example{" k4-wide" if wide else ""}"><div class="k4-example-copy"><h3>{h(title)}</h3>'
            f'<p>{h(lead)}</p>{note_html}{details}</div><div class="k4-example-media">{figs}</div></article>')


def examples_zh():
    items = [
        example("zh", "相机级真实感人像", "用提示词写清人物状态、光线和拍摄距离，生成接近实拍的纪实人像，皮肤纹理、毛发和织物细节都在画面里。",
                [(False, [("realism.webp", "可灵官方示例：高原年长男性纪实人像特写", "写实人像 · 单图")])],
                PROMPTS_ZH["realism"], "可灵官网示例，使用原提示词。"),
        example("zh", "中文文字海报", "单图生成一张以大面积中文标题为视觉中心的海报，文字和排版都在提示词里指定。",
                [(False, [("poster.webp", "可灵官方示例：沙漠中文排版海报，白色大字“百日出行 夏计划”", "文字排版 · 单图")])],
                PROMPTS_ZH["poster"], "提示词里写明了标题、日期、小字和位置。"),
        example("zh", "四张参考图生成一组分镜", "参考图分别负责角色、场景和道具，组图模式一次输出 4 张连续分镜。",
                [(True, [("board-ref-1.webp", "参考图：女主", "@heroine"), ("board-ref-2.webp", "参考图：男主", "@hero"),
                         ("board-ref-3.webp", "参考图：桃花林", "@peach_forest"), ("board-ref-4.webp", "参考图：桃花", "@peach_blossom")]),
                 (False, [("board-1.webp", "分镜第 1 张", "第 1 张"), ("board-2.webp", "分镜第 2 张", "第 2 张"),
                          ("board-3.webp", "分镜第 3 张", "第 3 张"), ("board-4.webp", "分镜第 4 张", "第 4 张")])],
                PROMPTS_ZH["board"], "series_amount=4 · resolution=2k · aspect_ratio=9:16"),
        example("zh", "指定字体的四页绘本", "系列模式让同一角色、画风和字体贯穿四页，每页都是独立完整画面，不是四宫格。",
                [(False, [("book-1.webp", "绘本第 1 页", "第 1 页"), ("book-2.webp", "绘本第 2 页", "第 2 页"),
                          ("book-3.webp", "绘本第 3 页", "第 3 页"), ("book-4.webp", "绘本第 4 页", "第 4 页")])],
                PROMPTS_ZH["book"], "提示词里写了「字体为：长风手书体」。"),
        example("zh", "角色三视图", "一张人物参考图生成面部特写和正、侧、背三个全身视角，角色服饰与画风保持一致。",
                [(True, [("sheet-ref.webp", "角色参考图", "参考图")]),
                 (False, [("sheet-out.webp", "同一角色三视图成片", "生成结果")])],
                PROMPTS_ZH["sheet"], "这是 single 单图，不是系列组图。"),
        example("zh", "电商产品组图", "商品图和模特图分别作为参考，规划主图、结构、细节、信息图和场景图。",
                [(True, [("surf-ref-1.webp", "模特参考图", "@ref_1"), ("surf-ref-2.webp", "冲浪板商品参考图", "@ref_2")]),
                 (False, [("surf-out.webp", "冲浪板电商组图成片", "生成结果")])],
                PROMPTS_ZH["surf"], "商品图和模特图用 @ref_1、@ref_2 分别引用。"),
        example("zh", "电商详情页长图", "1 张商品参考图生成一张完整的详情长图。页面里的价格、规格和文案需要你自己核对。",
                [(True, [("pot-ref.webp", "红色铸铁锅商品参考图", "参考图")]),
                 (False, [("pot-long.webp", "铸铁锅电商详情页长图，可滚动查看", "生成结果（可滚动）")])],
                PROMPTS_ZH["pot"], "skill=ecommerce · length=medium · resolution=2k，每次返回 1 张完整长图。"),
        example("zh", "网页设计长图", "只用提示词生成一张完整的品牌网页视觉长图；返回的是图片，不是 HTML。",
                [(False, [("web-long.webp", "陶瓷品牌网页设计长图，可滚动查看", "生成结果（可滚动）")])],
                PROMPTS_ZH["web"], "skill=webpage · resolution=2k，只传提示词也可生成。"),
    ]
    return "\n".join(items)


def examples_en():
    """English examples come from drafts/kling-image-v4/en-examples.json (official English manual)."""
    path = ROOT / "scripts" / "kling_image_v4_en_examples.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for ex in data:
        rows = [(bool(r["ref"]), [(i["file"], i["alt"], i["caption"]) for i in r["imgs"]]) for r in ex["rows"]]
        notes = ([ex["settings"]] if ex.get("settings") else []) + ex.get("notes", [])
        out.append(example("en", ex["title"], ex["lead"], rows, ex["prompt"], notes))
    return "\n".join(out)


# Four portrait cards (480x640) cut from the English official examples; built by scripts/kling_image_v4_hero_en.py
EN_HERO = [("en-hero-1.webp", "Official example: photo-real portrait"), ("en-hero-2.webp", "Official example: poster with English headline"),
           ("en-hero-3.webp", "Official example: picture-book page"), ("en-hero-4.webp", "Official example: storyboard frame")]
PAIR = True  # the English page exists next to the Chinese one (hreflang pair); --zh-only turns it off for the byte-compare test


def page(lang, fam):
    t = tx(lang)
    other = "en" if lang == "zh" else "zh"
    DOC_, DOC_LONG_, DOC_QUERY_ = DOCS[lang]
    me = f"{SITE}/{lang}/models/{SLUG}"
    img = f"{SITE}/assets/og/{SLUG}-{lang}.png"
    crumb_urls = [f"{SITE}/" if lang == "zh" else f"{SITE}/en/", f"{SITE}/{lang}/models/", f"{SITE}/{lang}/models/kling", me]
    unit = "张" if lang == "zh" else t["per_image"]
    offers = [{"@type": "Offer", "name": f"{MODEL} · {name}", "price": price,
               "priceCurrency": "USD", "url": me + "#pricing"} for name, price in (OFFERS if lang == "zh" else
                [("Single image or set 2K", P2K), ("Single image or set 4K", P4K), ("Single image or set 8K", P8K)] + EN.LONG_ROWS)]
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "AnyAIGC", "url": "https://www.anyaigc.ai/", "logo": f"{SITE}/logo.webp"},
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "AnyAIGC"},
        {"@type": "WebPage", "@id": me + "#webpage", "url": me, "name": t["title"], "description": t["desc"],
         "inLanguage": LANG_ATTR[lang], "dateModified": DATE},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(zip(t["crumbs"], crumb_urls), 1)]},
        {"@type": "Product", "@id": me + "#product", "name": "Kling Image 4.0 API (AnyAIGC)",
         "description": t["desc"], "sku": MODEL, "image": img, "brand": {"@type": "Brand", "name": "Kling"},
         "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": P2K,
                    "highPrice": "1.026", "offerCount": len(offers), "url": me + "#pricing", "offers": offers}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in t["faq"]]},
    ]}
    nav_href = [f"/{lang}/models/", PRICING, "#pricing", "#enterprise", DOC_]
    facts = "".join(f"<li>{k} <b>{v}</b></li>" for k, v in t["facts"])
    caps = "".join(f"<article><h3>{h(a)}</h3><p>{h(b)}</p></article>" for a, b in t["caps"])
    uses = "".join(f"<article><span>0{i}</span><h3>{h(a)}</h3><p>{h(b)}</p></article>" for i, (a, b) in enumerate(t["uses"], 1))
    billing = "".join(f"<li><strong>{h(a)}</strong> {h(b)}</li>" for a, b in t["billing"])
    rows = "".join(
        f'<tbody data-group="{h(group)}"><tr><td colspan="3">{h(group)}</td></tr>' +
        "".join(f'<tr><td>{h(a)}</td><td><code>{MODEL}</code></td><td>${p} / {unit}</td></tr>' for a, p in items) + "</tbody>"
        for group, items in t["groups"])
    costs = "".join(f"<li><strong>{h(a)}</strong><b>{h(c)}</b><span><code>{h(b)}</code></span></li>" for a, b, c in t["costs"])
    steps = "".join(f"<li><b>{i}</b>{h(s)}</li>" for i, s in enumerate(t["steps"], 1))
    if lang == "zh":
        tabs = [("cURL", curl(lang)), ("Python", python(lang)),
                ("组图 + 参考图 (JSON)", json_block(payload_series(lang))), ("电商长图 (JSON)", json_block(payload_long(lang)))]
    else:
        tabs = [("cURL", curl(lang)), ("Python", python(lang)),
                (t["series_tab"], json_block(payload_series(lang))), (t["long_tab"], json_block(payload_long(lang)))]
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
    if lang == "zh":
        hero_imgs = [("hero-poster.webp", "官方示例：中文沙漠海报"), ("hero-manga.webp", "官方示例：日系漫画发布海报"),
                     ("hero-book.webp", "官方示例：小狐狸绘本"), ("hero-board.webp", "官方示例：仙侠分镜")]
        hero_cap = (f'示例图片来自 <a href="{OFFICIAL}" target="_blank" rel="noopener">Kling 官方使用手册</a>和'
                    f'<a href="{OFFICIAL_HOME}" target="_blank" rel="noopener">可灵官网</a>，版权归原权利人。')
        ex_html = examples_zh()
        ex_head = ('<p class="k-kicker">OFFICIAL EXAMPLES</p><h2>模型特点：看官方示例怎么生成</h2>'
                   '<p>下面是可灵官方公布的示例，附提示词和参考图，可以直接对照文字、角色一致性和长图的效果。</p>')
    else:
        hero_imgs = EN_HERO
        hero_cap = t["hero_note"].replace("{OFFICIAL}", OFFICIAL_EN)
        ex_html = examples_en()
        ex_head = f'<p class="k-kicker">{t["ex_kicker"]}</p><h2>{h(t["ex_h2"])}</h2><p>{h(t["ex_p"])}</p>'
    hero = "".join(f'<img src="{IMG}/{src}" alt="{h(alt)}" width="480" height="640" decoding="async">' for src, alt in hero_imgs)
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
<link rel="stylesheet" href="/assets/models/kling.css?v={VER}">
<link rel="stylesheet" href="/assets/models/kling-image.css?v=20261127">
<link rel="stylesheet" href="/assets/models/{SLUG}.css?v={CSS_VER}">
<script type="application/ld+json">
{json.dumps(graph, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<header class="k-nav"><a class="k-brand" href="{HOME[lang]}">AnyAIGC</a><nav>{"".join(f'<a href="{h(u)}">{n}</a>' for n, u in zip(t["nav"], nav_href))}</nav><div>{switch}<a class="k-btn" href="{h(REG)}">{t["cta"]}</a></div></header>
<main>
<section class="k-hero k-hero-solo"><div class="k-hero-copy"><nav aria-label="breadcrumb"><ol class="k-crumbs">{crumbs}</ol></nav><p class="k-eyebrow"><img src="/assets/icons/kling.svg" alt="Kling" width="28" height="28"> {t["eyebrow"]}</p><h1>{t["h1"]}</h1><p class="k-lead">{t["lead"]}</p><div class="k-actions"><a class="k-btn" href="{h(REG)}">{t["cta"]}</a><a class="k-btn k-light" href="#pricing">{t["price_btn"]}</a></div><ul class="k-facts">{facts}</ul></div><figure class="k4-hero"><div class="k4-hero-art">{hero}</div><figcaption>{hero_cap}</figcaption></figure></section>
<section class="k-section" id="capabilities"><div class="k-section-intro"><p class="k-kicker">{t["cap_kicker"]}</p><h2>{h(t["cap_h2"])}</h2><p>{h(t["cap_p"])}</p></div><div class="k-detail-grid k-detail-grid-6">{caps}</div></section>
<section class="k-section k4-examples" id="examples"><div class="k-section-intro">{ex_head}</div>{ex_html}</section>
<section class="k-section k-use-cases" id="use-cases"><p class="k-kicker">USE CASES</p><h2>{h(t["use_h2"])}</h2><div class="k-use-grid">{uses}</div></section>
<section class="k-section" id="pricing"><p class="k-kicker">PRICING</p><h2>{h(t["price_h2"])}</h2><ul class="k-billing">{billing}</ul><div class="k-table-wrap"><table><thead><tr><th>{t["th"][0]}</th><th>{t["th"][1]}</th><th>{t["th"][2]}</th></tr></thead>{rows}</table></div><p class="k-note">{h(t["formula"])}</p><p class="k-note">{h(t["note"])}</p><div class="k-costs"><h3>{h(t["cost_h2"])}</h3><ul>{costs}</ul></div><div class="k-actions"><a class="k-btn" href="{h(REG)}">{t["cta"]}</a><a class="k-btn k-light" href="{PRICING}">{t["catalog"]} ↗</a></div></section>
<section class="k-section" id="quickstart"><p class="k-kicker">QUICKSTART</p><h2>{h(t["qs_h2"])}</h2><ol class="k-steps">{steps}</ol><div class="k-api-note"><p>{h(t["qs_note"])}</p><p><a href="{DOC_}">{t["doc_link"]} ↗</a> · <a href="{DOC_LONG_}">{t["long_link"]} ↗</a> · <a href="{DOC_QUERY_}">{t["query_link"]} ↗</a></p></div>{code}</section>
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
    if lang == "zh":
        return re.sub(r"(?<!\d)16 个", "17 个", s)
    return re.sub(r"(?<![\d.$])16(?= (?:image|Kling|models))", "17", s)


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
            f'<span><strong>Kling Image 4.0 API</strong><small>{h(t["hub_desc"])}</small></span><b>{t["hub_price"]}</b></a></li>')
    if f'href="/{lang}/models/{SLUG}"' not in s:
        s = s.replace('<ul class="kh-models">', '<ul class="kh-models">' + card, 1)
        s = count_fix(s, lang)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    g = json.loads(m.group(1))
    for node in g["@graph"]:
        if node.get("@type") == "ItemList":
            url = f"{SITE}/{lang}/models/{SLUG}"
            items = [i for i in node["itemListElement"] if i["url"] != url]
            items.insert(0, {"@type": "ListItem", "position": 1, "name": "Kling Image 4.0 API", "url": url})
            for i, it in enumerate(items, 1):
                it["position"] = i
            node["itemListElement"] = items
            node["numberOfItems"] = len(items)
        if node.get("@type") == "Product":
            lst = next(n for n in g["@graph"] if n.get("@type") == "ItemList")
            node["offers"]["offerCount"] = len(lst["itemListElement"])
    s = s[:m.start(1)] + json.dumps(g, ensure_ascii=False) + s[m.end(1):]
    p.write_text(s, encoding="utf-8", newline="\n")


def patch_hub(lang):
    t = tx(lang)
    p = ROOT / lang / "models" / "index.html"
    s = p.read_text(encoding="utf-8")
    url = f"/{lang}/models/{SLUG}"
    go = "查看专题 →" if lang == "zh" else "View guide →"
    card = (f'        <li class="af-model"><div class="af-model-head"><span class="af-model-logo" style="background:#fff;border:1px solid #e1e6ec" aria-hidden="true">'
            f'<img src="/assets/icons/kling.svg" width="26" height="26" alt=""></span><div><h3><a href="{url}">Kling Image 4.0 API</a></h3>'
            f'<span class="af-model-cat">Kling · {MODEL}</span></div></div><p>{h(t["hub_desc"])}</p>'
            f'<ul class="af-tags">{"".join(f"<li>{x}</li>" for x in t["hub_tags"])}</ul>'
            f'<div class="af-model-foot"><span><strong>{t["hub_price"]}</strong></span>'
            f'<span class="af-model-go" aria-hidden="true">{go}</span></div></li>\n')
    if f'href="{url}"' not in s:
        i = s.index('id="cat-kling"')
        j = s.index('<ul class="af-models">\n', i) + len('<ul class="af-models">\n')
        s = s[:j] + card + s[j:]
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    g = json.loads(m.group(1))
    for node in g.get("@graph", [g]):
        if node.get("@type") != "ItemList":
            continue
        full = SITE + url
        items = [i for i in node["itemListElement"] if i["url"] != full]
        at = next(k for k, i in enumerate(items) if i["url"].endswith("/models/kling-image-3.0"))
        items.insert(at, {"@type": "ListItem", "position": 0, "name": "Kling Image 4.0 API", "url": full})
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
PENDING_NEW = ("# 当前：kling-image-v4 中文页待用户审查（2026-12-22）。\n"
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
    fam = {lang: family_items(lang) for lang in ("zh", "en")}
    for lang in (("zh",) if zh_only else ("zh", "en")):
        (ROOT / lang / "models" / f"{SLUG}.html").write_text(page(lang, fam), encoding="utf-8", newline="\n")
    if zh_only:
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
