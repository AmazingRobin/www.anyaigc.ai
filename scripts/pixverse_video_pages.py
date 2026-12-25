"""生成 PixVerse 通用专题页 pixverse-video（V3.5–V6）。

运行：PYTHONIOENCODING=utf-8 python scripts/pixverse_video_pages.py
  生成中文页 zh/models/pixverse-video.html 和英文页 en/models/pixverse-video.html；重复运行结果不变。
  EN_READY=True 时两页互相声明 hreflang、显示语言切换链接。页面里已有的 <!-- related-models --> 块会原样保留。
  英文页是海外口径：只写自助开票，不写增值税、专票、对公转账、合同；文案读 pixverse_data.EN_STD。

事实出处（本脚本不另写价格、端点、文案常量，全部读 pixverse_data.py）：
  价格     scripts/pixverse_data.py 的 GEN_PER_SECOND、GEN_PER_CALL_V55
           （模型广场弹窗，drafts/pixverse/pricing.md，2026-12-25 核实）
  折扣     GEN_DISCOUNT_ZH「约官方 9.5 折」，依据 1 积分 $0.00422 ÷ 官方 $0.004444 = 0.9495；
           页面只写折扣，不印官方原价，说明依据时只写「按 PixVerse 官方 API 定价对比」
  接口     docs.anyaigc.ai（drafts/pixverse/docs-notes.md 第 2、3 节）
  返回字段 PixVerse 上游文档（status 1/5/7/8、Resp.video_id、Resp.url、ErrCode），见 pixverse_data.RESP；
           AnyAIGC 文档只有占位示例，没有做真实调用
  官方资料 drafts/pixverse/official-notes.md（只用来核对版本和时长，页面不引用营销数字）
  企业、支付、信任、固定 FAQ、页脚声明 pixverse_data.ZH_STD

口径（用户 2026-12-25 确认）：
  - 并发写「不限」；不写官方渠道、授权、合作；不写 V7 对谁开放；不写拍我AI、附属型号、分组名
  - V5.6、C1、V6 Max 的价格不写；title 里不同时出现「PixVerse API」和「V7」
  - 中文页写增值税发票、对公转账、合同；信任版块不写「官方模型渠道」，所以不要运行 trust.py

写完之后协调者会按顺序补跑（带 slug，别不带参数运行）：
  python scripts/payments.py pixverse-video
  seo_*.py（AGENTS.md 的顺序；跑前做文件哈希快照，跑完 diff，只允许动 pixverse 页）
  python scripts/related_models.py      （没有 slug 参数，跑完核对 git status）
  python scripts/aff_links.py --check
  python scripts/sitemap_lastmod.py
  python scripts/check_topics.py
  这些脚本改过页面之后，不要再运行本脚本（会把它们加的内容覆盖掉）。
"""

import json
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import icons  # noqa: E402
import pixverse_data as D  # noqa: E402
import pixverse_render as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SLUG = D.GEN["slug"]
MODEL = D.GEN["model"]
V7_SLUG = D.V7["slug"]
V7_URL = f"/zh/models/{V7_SLUG}"
EN_READY = True         # 英文页已做好：两页互相声明 hreflang、显示语言切换链接

# ---------------------------------------------------------------- 价格（全部读 pixverse_data）
SEC = D.GEN_PER_SECOND
CALL = D.GEN_PER_CALL_V55
RES_SEC = ["360p", "540p", "720p", "1080p"]
CALL_RES = ["360p/540p", "720p", "1080p"]
CALL_DUR = [5, 8, 10]
START = D.GEN_LOWEST
assert SEC["360p"][0] == START, "起步价应是 V6 360p 无声"


def money(rate, n):
    """rate × n，去掉多余的 0，至少保留两位小数（0.1900 → 0.19）。"""
    s = format((Decimal(rate) * n).normalize(), "f")
    if "." not in s:
        return s + ".00"
    return s + "0" if len(s.split(".")[1]) < 2 else s


def res_label(r):
    return r.replace("/", " / ")


# ---------------------------------------------------------------- 图标（渐变 id 必须全页唯一）
def icon(cls, size, prefix=None):
    s = icons.svg("pixverse-color", cls=cls, size=size)
    return s.replace("lobe-icons-pix-verse-", prefix) if prefix else s


EYEBROW = icon("pv-mark", 20, prefix="pv-eyebrow-") + "PixVerse · AI 视频"
HERO_ART = ('<div class="pv-orb" aria-hidden="true">' + icon("pv-orb-logo", 72) +
            "".join(f'<span class="pv-chip">{c}</span>' for c in ["360p", "540p", "720p", "1080p", "首尾帧", "延长"]) +
            "</div>")

# ---------------------------------------------------------------- 价格表和 JSON-LD offers（同一份数据）
price_tables = [
    ("V6 · 按秒计费（文生 / 图生 / 首尾帧 / 延长）",
     ["分辨率", "模型名", "无声（USD / 秒）", "有声（USD / 秒）"],
     [[r, f"<code>{MODEL}</code> · v6", f"${SEC[r][0]}", f"${SEC[r][1]}"] for r in RES_SEC]),
    ("V5.5 单镜头 · 按次计费（文生 / 图生 / 首尾帧 / 延长）",
     ["分辨率", "时长", "模型名", "无声（USD / 次）", "有声（USD / 次）"],
     [[res_label(r), f"{d} 秒", f"<code>{MODEL}</code> · v5.5"] +
      ([f"${CALL[(r, d)][0]}", f"${CALL[(r, d)][1]}"] if (r, d) in CALL else ["不支持", "不支持"])
      for r in CALL_RES for d in CALL_DUR]),
]
offers = []
for r in RES_SEC:
    offers.append((f"{MODEL} · V6 {r} 无声（每秒）", SEC[r][0]))
    offers.append((f"{MODEL} · V6 {r} 有声（每秒）", SEC[r][1]))
for r in CALL_RES:
    for d in CALL_DUR:
        if (r, d) in CALL:
            offers.append((f"{MODEL} · V5.5 {res_label(r)} {d} 秒 无声（每次）", CALL[(r, d)][0]))
            offers.append((f"{MODEL} · V5.5 {res_label(r)} {d} 秒 有声（每次）", CALL[(r, d)][1]))

# ---------------------------------------------------------------- 代码示例
BODY_T2V = json.dumps(D.PAYLOAD_GEN_T2V, ensure_ascii=False, indent=2)
BODY_I2V = json.dumps(D.PAYLOAD_GEN_I2V, ensure_ascii=False, indent=2)
BODY_TRANSITION = json.dumps(
    {"model": "v6", "prompt": "The cat runs from the grass onto the road", "first_frame_img": 123456,
     "last_frame_img": 123457, "duration": 5, "quality": "720p"}, ensure_ascii=False, indent=2)

CURL = (f'curl --request POST "{D.API_BASE}{D.EP["text"]}" \\\n'
        '  --header "Authorization: Bearer $ANYAIGC_API_KEY" \\\n'
        '  --header "Content-Type: application/json" \\\n'
        f"  --data '{BODY_T2V}'\n\n"
        "# 用返回的 Resp.video_id 查询，每 3–5 秒一次\n"
        f'curl "{D.API_BASE}/openapi/v2/video/result/$VIDEO_ID" \\\n'
        '  --header "Authorization: Bearer $ANYAIGC_API_KEY"')

PYTHON = '''import json
import os
import time
import urllib.request

BASE = "https://anyaigc.ai"
HEADERS = {
    "Authorization": "Bearer " + os.environ["ANYAIGC_API_KEY"],
    "Content-Type": "application/json",
}


def call(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload else None
    request = urllib.request.Request(BASE + path, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


payload = __BODY__

# 提交任务：ErrCode 非 0 是请求错误，HTTP 200 不等于成功
created = call("POST", "/openapi/v2/video/text/generate", payload)
if created.get("ErrCode") != 0:
    raise RuntimeError(created)
video_id = created["Resp"]["video_id"]

# 每 5 秒查询一次：status 为 1 且 url 可访问才算完成
for _ in range(120):
    result = call("GET", f"/openapi/v2/video/result/{video_id}")
    if result.get("ErrCode") != 0:
        raise RuntimeError(result)
    resp = result["Resp"]
    if resp.get("status") == 1 and resp.get("url"):
        print(resp["url"])
        break
    if resp.get("status") in (7, 8):  # 7 内容审核失败，8 生成失败
        raise RuntimeError(f"生成失败，status={resp['status']}")
    time.sleep(5)
else:
    raise TimeoutError(video_id)'''.replace("__BODY__", json.dumps(D.PAYLOAD_GEN_T2V, ensure_ascii=False, indent=4))

AUTH_HEADER = "Authorization: Bearer $ANYAIGC_API_KEY"
I2V = ("# 第一步：上传图片（multipart/form-data），取响应里的 Resp.img_id，上传不收费\n"
       f"POST {D.API_BASE}{D.EP['upload_image']}\n{AUTH_HEADER}\nContent-Type: multipart/form-data\n\n"
       "# 第二步：用 img_id 提交图生视频（img_id 123456 是占位值，换成上传返回的值）\n"
       f"POST {D.API_BASE}{D.EP['image']}\n{AUTH_HEADER}\nContent-Type: application/json\n\n{BODY_I2V}")
TRANSITION = ("# first_frame_img、last_frame_img 都是上传图片得到的 img_id（123456、123457 是占位值）\n"
              f"POST {D.API_BASE}{D.EP['transition']}\n{AUTH_HEADER}\nContent-Type: application/json\n\n{BODY_TRANSITION}")

# ---------------------------------------------------------------- 版本对照（extra_sections，取自 docs-notes 第 3 节）
VERSION_ROWS = [
    ["v3.5 / v4 / v4.5 / v5", "5 或 8 秒", "不支持"],
    ["v5.5", "5、8、10 秒（1080p 不含 10 秒）", "支持开关"],
    ["v6", "1–15 秒", "支持开关"],
]
VERSION_TABLE = (
    '<div class="pv-table-wrap"><h3>model 取值与时长</h3><div class="pv-scroll"><table><thead><tr>'
    "<th>model</th><th>时长</th><th>声音（generate_audio_switch）</th></tr></thead><tbody>" +
    "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in VERSION_ROWS) +
    "</tbody></table></div></div>")
EXTRA = (
    '<section class="pv-section" id="versions"><p class="pv-kicker">VERSIONS</p><h2>PixVerse API 版本怎么选</h2>'
    f"<p>同一个模型名 <code>{MODEL}</code>，在请求体里用 <code>model</code> 选版本，可选 v3.5、v4、v4.5、v5、v5.5、v6。</p>" +
    VERSION_TABLE +
    f'<p class="pv-note">时长和参数组合以接口文档为准。需要 3–60 秒或 2K，见 <a href="{V7_URL}">PixVerse V7 API（60 秒 / 2K）</a>。</p></section>\n')

# ---------------------------------------------------------------- FAQ
V7_LINK_TEXT = "PixVerse V7 API 专题页"


def per_sec(i):
    return "、".join(f"{r} ${SEC[r][i]}" for r in ["360p", "720p", "1080p"])


FAQ = [
    ("PixVerse API 怎么收费？按秒还是按次？",
     "看版本：V6 按秒计费，价格随分辨率和是否带声音而不同；V5.5 及更早的版本按次计费，价格随时长和分辨率而不同。"
     "有声和无声分开计价，余额通用。具体单价见本页价格表，实时价格以模型广场为准。"),
    ("PixVerse API 多少钱？",
     f"V6 按秒，无声：{per_sec(0)} / 秒起；有声：{per_sec(1)} / 秒。"
     f"V5.5 单镜头按次：720p 5 秒无声 ${CALL[('720p', 5)][0]} / 次。单位 USD，价格为模型广场最低价，实时价格以模型广场为准。"),
    ("PixVerse API 比官方价便宜多少？",
     f"按 PixVerse 官方 API 定价对比，{D.GEN_DISCOUNT_ZH}，以模型广场实时价格为准。"),
    ("PixVerse API key 怎么获取？",
     "注册 AnyAIGC 后在控制台创建 API Key，放进环境变量 ANYAIGC_API_KEY，请求头写 Authorization: Bearer <API Key>。"
     "新用户注册送试用额度，先测试再充值。"),
    ("PixVerse API 有哪些接口？",
     f"文生视频 POST {D.EP['text']}，图生视频 POST {D.EP['image']}，首尾帧 POST {D.EP['transition']}，"
     f"多主体（图片参考）POST {D.EP['fusion']}，延长 POST {D.EP['extend']}，查询任务 GET {D.EP['result']}，"
     f"上传图片 POST {D.EP['upload_image']}。API 域名为 {D.API_BASE}，请求头 Authorization: Bearer <API Key>，"
     "生成接口用 application/json，上传接口用 multipart/form-data。"),
    ("model 参数怎么选版本？",
     "请求体的 model 可选 v3.5、v4、v4.5、v5、v5.5、v6，文档示例用 v5.5。v3.5 到 v5 的时长为 5 或 8 秒，"
     "v5.5 为 5、8、10 秒（1080p 不含 10 秒），v6 为 1–15 秒；画质 quality 可选 360p、540p、720p、1080p。"),
    ("音频要另外收费吗？",
     f"有声和无声分开计价。V6 开启声音后每秒更贵，例如 720p 无声 ${SEC['720p'][0]} / 秒，有声 ${SEC['720p'][1]} / 秒；"
     f"V5.5 单镜头 720p 5 秒无声 ${CALL[('720p', 5)][0]}，有声 ${CALL[('720p', 5)][1]}。"
     "在请求里把 generate_audio_switch 设为 true 即可开启声音，v5.5 起支持，v5 及更早的版本不支持。"),
    ("PixVerse API 是异步的吗？怎么查询结果？",
     f"是异步接口。提交后从返回的 Resp.video_id 取任务 ID，再 GET {D.EP['result']}，建议每 3–5 秒轮询一次。"
     "Resp.status 为 1 且 Resp.url 可访问才算完成，5 表示生成中，7 是内容审核失败，8 是生成失败。"
     "ErrCode 非 0 表示请求出错，HTTP 200 不等于成功。返回字段和状态值以接口文档为准。"),
    ("并发限制是多少？", "并发不限。"),
    ("图生视频、首尾帧和多主体怎么传图片？",
     f"先 POST {D.EP['upload_image']} 上传图片（multipart/form-data），从响应的 Resp.img_id 拿到图片 ID，上传不收费。"
     "图生视频传 img_id；首尾帧用 first_frame_img 和 last_frame_img 分别传首帧和尾帧的 img_id；"
     "多主体用 image_references 数组，每项含 img_id 和 ref_name，在提示词里用 @ref_name 引用，v4.5 和 v5 还要为每张图标注 type（subject 或 background）。"
     "上传和生成请用同一个 API Key。"),
    ("V7 和 V6 有什么区别？",
     f"V7 支持 3–60 秒、最高 2K 和参考生视频，V6 最长 15 秒、最高 1080p，另有首尾帧和延长；V7 的价格和用法见{V7_LINK_TEXT}。"),
    ("生成的视频可以商用吗？",
     "生成内容的使用权和内容政策以 PixVerse 官方条款为准。使用参考图、人物照片或其他素材时，你应拥有相应的使用权利。"),
] + D.ZH_STD["faq_fixed"]

# ---------------------------------------------------------------- 文案字典
S = D.ZH_STD
T = dict(
    title=f"PixVerse API 价格与接入｜{D.GEN_DISCOUNT_ZH} - AnyAIGC",
    desc=(f"PixVerse API（模型名 {MODEL}，V3.5–V6）：V6 按秒计费 ${START}/秒起，{D.GEN_DISCOUNT_ZH}，"
          "支持文生、图生、首尾帧、多主体和延长，并发不限，支持对公转账和增值税专票。"),
    keywords=("PixVerse API,PixVerse API 价格,PixVerse API 接入,PixVerse API key,PixVerse V6 API,PixVerse 图生视频 API,"
              "PixVerse 文生视频 API,PixVerse 首尾帧 API,PixVerse 视频延长 API,PixVerse API 每秒价格,pixverse-video,"
              "PixVerse API 企业,PixVerse API 发票"),
    h1="PixVerse API",
    eyebrow=EYEBROW,
    lead=(f"PixVerse API 提供文生视频、图生视频、首尾帧、多主体（图片参考）和视频延长，请求体里用 model 选择 V3.5 到 V6 的版本。"
          f"在 AnyAIGC 上模型名为 <code>{MODEL}</code>，V6 按秒计费，360p 无声 <strong>${START} / 秒起</strong>，"
          f"按 PixVerse 官方 API 定价对比，{D.GEN_DISCOUNT_ZH}，并发不限。"),
    cta="获取 API Key",
    price_head="价格",
    facts=[("模型", f"<code>{MODEL}</code>"), ("起步价", f"${START} / 秒"), ("折扣", D.GEN_DISCOUNT_ZH),
           ("并发", "不限"), ("对公 · 专票", "支持")],
    cap_kicker="CAPABILITIES",
    cap_h2="PixVerse API 支持的能力",
    cap_p="以下按 AnyAIGC 接口文档整理，各版本支持的参数组合以文档为准。",
    caps=[
        ("文生视频", f"POST {D.EP['text']}，传 model、prompt、duration、quality 和 aspect_ratio 提交，用提示词描述画面和镜头。"),
        ("图生视频", "先上传图片拿到 img_id，再用 img_id 加提示词提交，让静态图动起来。上传不收费。"),
        ("首尾帧", "转场接口用 first_frame_img 和 last_frame_img 指定首帧和尾帧（都是上传图片得到的 img_id），生成从首帧过渡到尾帧的视频。"),
        ("多主体（图片参考）", "fusion 接口传入多张参考图并用 ref_name 命名，在提示词里用 @ref_name 引用，让同一个角色或物体出现在新画面里。v4.5 和 v5 最多 3 张，v5.5 最多 7 张，v6 最多 10 张。"),
        ("视频延长", "extend 接口对已经生成的视频继续向后延长。可用版本和时长以文档为准。"),
        ("有声视频", "v5.5 起用 generate_audio_switch 开关声音，v6 同样支持；v5 及更早的版本不支持。有声和无声分开计价。"),
        ("多版本选择", "同一个模型名下，model 可选 v3.5、v4、v4.5、v5、v5.5、v6。v3.5 到 v5 为 5 或 8 秒，v5.5 为 5、8、10 秒，v6 为 1–15 秒。"),
        ("分辨率与画幅", "quality 可选 360p、540p、720p、1080p，v5.5 的 1080p 不支持 10 秒。画幅有 16:9、9:16、1:1、4:3、3:4，v6 另有 2:3、3:2、21:9。"),
        ("异步任务", "提交后返回 video_id，轮询查询接口，status 为 1 且 url 可访问即完成；7 是内容审核失败，8 是生成失败。"),
    ],
    use_h2="适用场景",
    uses=[
        ("短视频与社媒内容", "用文生视频按提示词批量出片，按秒计费，先用 360p 低价试效果，再用 720p 或 1080p 出终稿。"),
        ("商品图转视频", "把商品图、海报或人像上传后用图生视频动起来，用于电商展示和广告素材。"),
        ("转场与变身", "用首尾帧指定开头和结尾画面，做场景过渡、变装和产品前后对比。"),
        ("角色与产品保持一致", "用多主体参考图让同一个角色或商品出现在不同镜头里，需要续写时再用延长接口往后接。"),
    ],
    price_h2="PixVerse API 价格",
    billing=[("V6 按秒计费", "V5.5 及更早的版本按次计费"), ("并发不限", "提交任务没有并发上限"),
             ("有声无声分开计价", "按是否开启声音选择对应价格"), ("余额通用", "一个 Key 调用 300+ 模型"),
             ("其他组合", "V5 及更早的版本、多主体和参考视频等组合的价格，以模型广场详情为准")],
    price_tables=price_tables,
    note=(f"{D.GEN_DISCOUNT_ZH}，按 PixVerse 官方 API 定价对比。单位 USD，价格为模型广场最低价，实时价格以模型广场为准。"),
    cost_h2="成本示例",
    costs=[
        ("V6 · 720p 无声 · 5 秒", f"5 × ${SEC['720p'][0]}", f"${money(SEC['720p'][0], 5)}"),
        ("V6 · 1080p 有声 · 8 秒", f"8 × ${SEC['1080p'][1]}", f"${money(SEC['1080p'][1], 8)}"),
        ("V5.5 · 720p 无声 · 5 秒（单次）", f"1 次 × ${CALL[('720p', 5)][0]}", f"${CALL[('720p', 5)][0]}"),
    ],
    catalog="在模型广场查看",
    qs_h2="PixVerse API 接入教程",
    steps=["注册 AnyAIGC 并创建 API Key，放进环境变量 ANYAIGC_API_KEY",
           f"POST {D.EP['text']} 提交任务，从返回里取 Resp.video_id",
           f"GET {D.EP['result']}，每 3–5 秒轮询，Resp.status 为 1 且 Resp.url 可访问即完成"],
    qs_note=("请求头用 Authorization: Bearer <API Key>，请求体里 model 填 v3.5、v4、v4.5、v5、v5.5 或 v6。"
             "ErrCode 非 0 表示请求出错，HTTP 200 不等于成功；Resp.status 为 7 是内容审核失败，8 是生成失败。"
             "图生视频、首尾帧要先上传图片，上传和生成请用同一个 API Key。返回字段和状态值以接口文档为准。"),
    doc_links=[("文生视频文档", D.docs_url("text")), ("图生视频文档", D.docs_url("image")),
               ("首尾帧文档", D.docs_url("transition")), ("多主体文档", D.docs_url("fusion")),
               ("延长文档", D.docs_url("extend")), ("查询任务文档", D.docs_url("result")),
               ("上传图片文档", D.docs_url("upload_image"))],
    code_tabs=[("cURL：文生视频并查询结果", CURL), ("Python：提交并轮询", PYTHON),
               ("图生视频：先上传图片，再提交", I2V), ("首尾帧：请求体示例", TRANSITION)],
    ent_h2="企业接入 PixVerse API",
    ent_p="面向采购、财务、法务和技术团队提供清晰的企业服务流程。",
    ent=S["ent"], pay_label=S["pay_label"], pay=S["pay"], sales=S["sales"], trial=S["trial"],
    trust_h2=S["trust_h2"], trust=S["trust"], trust_cta=S["trust_cta"],
    fam_h2="同系列模型", fam_p="V3.5–V6 覆盖首尾帧、延长和多主体，V7 支持 3–60 秒和 2K。按需要的版本和能力选择。",
    fam_kicker="PIXVERSE MODELS", fam_items=D.FAMILY,
    faq_h2="PixVerse API 常见问题", faq=FAQ,
    final_h2="开始调用 PixVerse API", final_p="注册即送 500 万 Token 试用额度。",
    links=[("全部模型专题", "/zh/models/"), ("PixVerse V7 API（60 秒 / 2K）", V7_URL), ("模型广场", D.PRICING),
           ("API 文档", D.docs_url("text")), ("视频生成 API 对比", "/zh/video-api")],
    nav=S["nav"], foot_brand=S["foot_brand"],
    foot=[(S["foot_groups"][0], [("模型专题", "/zh/models/"), ("模型广场", D.PRICING), ("控制台", D.CONSOLE)]),
          (S["foot_groups"][1], [("API 文档 ↗", D.docs_url("text")), ("联系我们", D.SUPPORT)]),
          (S["foot_groups"][2], [("隐私政策", "/privacy"), ("服务条款", "/terms")])],
    legal=S["legal"],
    crumbs=["首页", "模型专题", "PixVerse"],
    offers=offers, brand_alt="AnyAIGC PixVerse API",
    extra_sections=EXTRA, hero_art=HERO_ART,
)


# ================================================================ English page (overseas wording)
# 本地化改写，不是逐句翻译；事实与中文页逐条对应。海外口径：只写自助开票，不写增值税、专票、对公转账、合同。
# 企业、支付、信任、固定 FAQ、页脚声明读 D.EN_STD，系列列表读 D.FAMILY_EN。
V7_URL_EN = f"/en/models/{V7_SLUG}"
V7_LINK_TEXT_EN = "PixVerse V7 API page"
SE = D.EN_STD

EYEBROW_EN = icon("pv-mark", 20, prefix="pv-eyebrow-") + "PixVerse · AI Video"
HERO_ART_EN = ('<div class="pv-orb" aria-hidden="true">' + icon("pv-orb-logo", 72) +
               "".join(f'<span class="pv-chip">{c}</span>' for c in ["360p", "540p", "720p", "1080p", "First/last frame", "Extend"]) +
               "</div>")

price_tables_en = [
    ("V6 · billed per second (text / image / first-last frame / extend)",
     ["Resolution", "Model", "No audio (USD / second)", "With audio (USD / second)"],
     [[r, f"<code>{MODEL}</code> · v6", f"${SEC[r][0]}", f"${SEC[r][1]}"] for r in RES_SEC]),
    ("V5.5 single shot · billed per request (text / image / first-last frame / extend)",
     ["Resolution", "Duration", "Model", "No audio (USD / request)", "With audio (USD / request)"],
     [[res_label(r), f"{d} s", f"<code>{MODEL}</code> · v5.5"] +
      ([f"${CALL[(r, d)][0]}", f"${CALL[(r, d)][1]}"] if (r, d) in CALL else ["Not supported", "Not supported"])
      for r in CALL_RES for d in CALL_DUR]),
]
offers_en = []
for r in RES_SEC:
    offers_en.append((f"{MODEL} · V6 {r} no audio (per second)", SEC[r][0]))
    offers_en.append((f"{MODEL} · V6 {r} with audio (per second)", SEC[r][1]))
for r in CALL_RES:
    for d in CALL_DUR:
        if (r, d) in CALL:
            offers_en.append((f"{MODEL} · V5.5 {res_label(r)} {d} s no audio (per request)", CALL[(r, d)][0]))
            offers_en.append((f"{MODEL} · V5.5 {res_label(r)} {d} s with audio (per request)", CALL[(r, d)][1]))

CURL_EN = (f'curl --request POST "{D.API_BASE}{D.EP["text"]}" \\\n'
           '  --header "Authorization: Bearer $ANYAIGC_API_KEY" \\\n'
           '  --header "Content-Type: application/json" \\\n'
           f"  --data '{BODY_T2V}'\n\n"
           "# Query with the returned Resp.video_id, every 3–5 seconds\n"
           f'curl "{D.API_BASE}/openapi/v2/video/result/$VIDEO_ID" \\\n'
           '  --header "Authorization: Bearer $ANYAIGC_API_KEY"')

PYTHON_EN = (PYTHON
             .replace("# 提交任务：ErrCode 非 0 是请求错误，HTTP 200 不等于成功",
                      "# Submit the task: a non-zero ErrCode is a request error, and HTTP 200 does not mean success")
             .replace("# 每 5 秒查询一次：status 为 1 且 url 可访问才算完成",
                      "# Poll every 5 seconds: the task is done when status is 1 and url is available")
             .replace("# 7 内容审核失败，8 生成失败", "# 7 content moderation failed, 8 generation failed")
             .replace('f"生成失败，status={resp[\'status\']}"', 'f"Generation failed, status={resp[\'status\']}"'))
assert not re.search(r"[\u4e00-\u9fff]", PYTHON_EN), "Python 示例里还有中文"

I2V_EN = ("# Step 1: upload the image (multipart/form-data) and read Resp.img_id from the response. Uploads are free\n"
          f"POST {D.API_BASE}{D.EP['upload_image']}\n{AUTH_HEADER}\nContent-Type: multipart/form-data\n\n"
          "# Step 2: submit image-to-video with the img_id (123456 is a placeholder; use the value the upload returned)\n"
          f"POST {D.API_BASE}{D.EP['image']}\n{AUTH_HEADER}\nContent-Type: application/json\n\n{BODY_I2V}")
TRANSITION_EN = ("# first_frame_img and last_frame_img are img_ids from uploaded images (123456 and 123457 are placeholders)\n"
                 f"POST {D.API_BASE}{D.EP['transition']}\n{AUTH_HEADER}\nContent-Type: application/json\n\n{BODY_TRANSITION}")

VERSION_ROWS_EN = [
    ["v3.5 / v4 / v4.5 / v5", "5 or 8 seconds", "Not supported"],
    ["v5.5", "5, 8 or 10 seconds (no 10 s at 1080p)", "Switch supported"],
    ["v6", "1–15 seconds", "Switch supported"],
]
VERSION_TABLE_EN = (
    '<div class="pv-table-wrap"><h3>model values and durations</h3><div class="pv-scroll"><table><thead><tr>'
    "<th>model</th><th>Duration</th><th>Audio (generate_audio_switch)</th></tr></thead><tbody>" +
    "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in VERSION_ROWS_EN) +
    "</tbody></table></div></div>")
EXTRA_EN = (
    '<section class="pv-section" id="versions"><p class="pv-kicker">VERSIONS</p><h2>Choosing a PixVerse API version</h2>'
    f"<p>One model name, <code>{MODEL}</code>. Pick the version with <code>model</code> in the request body: v3.5, v4, v4.5, v5, v5.5 or v6.</p>" +
    VERSION_TABLE_EN +
    f'<p class="pv-note">Parameter combinations follow the API reference. For 3–60 second clips or 2K, see the <a href="{V7_URL_EN}">PixVerse V7 API (60 s / 2K)</a> page.</p></section>\n')

FAQ_EN = [
    ("How is the PixVerse API priced, per second or per request?",
     "It depends on the version. V6 is billed per second, and the price varies with resolution and whether audio is on. V5.5 and earlier versions are billed per request, "
     "and the price varies with duration and resolution. Audio and silent output are priced separately and share one balance. "
     "See the price tables on this page for exact rates. The model catalog has the live price."),
    ("How much does the PixVerse API cost?",
     f"V6, per second, no audio: {per_sec(0).replace('、', ', ')} per second. With audio: {per_sec(1).replace('、', ', ')} per second. "
     f"V5.5 single shot, per request: ${CALL[('720p', 5)][0]} for a 5-second 720p clip without audio. "
     "Prices are in USD and are the lowest listed in the model catalog. The model catalog has the live price."),
    ("How does the price compare with PixVerse's official price?",
     f"Compared with PixVerse's official API pricing, AnyAIGC is about 5% lower ({D.GEN_DISCOUNT_EN}). The model catalog has the live price."),
    ("How do I get a PixVerse API key?",
     "Sign up for AnyAIGC, create an API key in the console and set it as the ANYAIGC_API_KEY environment variable. "
     "Send it in the header as Authorization: Bearer <API Key>. New accounts get trial credit, so you can test before you top up."),
    ("Which endpoints does the PixVerse API have?",
     f"Text-to-video is POST {D.EP['text']}, image-to-video is POST {D.EP['image']}, first and last frames is POST {D.EP['transition']}, "
     f"multi-subject (image reference) is POST {D.EP['fusion']}, extend is POST {D.EP['extend']}, task query is GET {D.EP['result']}, "
     f"and image upload is POST {D.EP['upload_image']}. The API host is {D.API_BASE} and the header is Authorization: Bearer <API Key>. "
     "Generation endpoints take application/json and upload endpoints take multipart/form-data."),
    ("How does the model parameter choose a version?",
     "model in the request body can be v3.5, v4, v4.5, v5, v5.5 or v6, and the documentation example uses v5.5. v3.5 to v5 run 5 or 8 seconds, "
     "v5.5 runs 5, 8 or 10 seconds (no 10 seconds at 1080p), and v6 runs 1–15 seconds. quality can be 360p, 540p, 720p or 1080p."),
    ("Is audio billed separately?",
     f"Yes. Audio and silent output are priced separately. On V6, turning audio on costs more per second, for example 720p is ${SEC['720p'][0]} / second without audio and ${SEC['720p'][1]} / second with audio. "
     f"On V5.5 single shot, a 5-second 720p clip is ${CALL[('720p', 5)][0]} without audio and ${CALL[('720p', 5)][1]} with audio. "
     "Set generate_audio_switch to true to turn audio on. It works from v5.5, and v5 and earlier versions do not support it."),
    ("Is the PixVerse API asynchronous? How do I get the result?",
     f"Yes. A submission returns the task ID in Resp.video_id. Poll GET {D.EP['result']} every 3–5 seconds. "
     "The task is done when Resp.status is 1 and Resp.url is available. 5 means generating, 7 means content moderation failed and 8 means generation failed. "
     "A non-zero ErrCode means the request failed, and HTTP 200 does not mean success. Response fields and status values follow the API reference."),
    ("What are the concurrency limits?", "Concurrency is unlimited."),
    ("How do I send images for image-to-video, first and last frames and multi-subject?",
     f"First POST {D.EP['upload_image']} (multipart/form-data) and read the image ID from Resp.img_id in the response. Uploads are free. "
     "Image-to-video takes img_id. First and last frames take first_frame_img and last_frame_img, each an img_id. "
     "Multi-subject takes an image_references array where each item has img_id and ref_name, and you refer to an image in the prompt as @ref_name. v4.5 and v5 also need a type (subject or background) for each image. "
     "Use the same API key for uploading and generating."),
    ("What is the difference between V7 and V6?",
     f"V7 supports 3–60 seconds, up to 2K and reference-to-video. V6 runs up to 15 seconds at up to 1080p and also has first and last frames and extend. See the {V7_LINK_TEXT_EN} for V7 prices and usage."),
    ("Can I use the generated videos commercially?",
     "Usage rights and the content policy are subject to PixVerse's official terms. When you use reference images, photos of people or other material, you should own the rights to them."),
] + SE["faq_fixed"]

TE = dict(
    title=f"PixVerse API Pricing & Access | {D.GEN_DISCOUNT_EN} - AnyAIGC",
    desc=(f"PixVerse API (V3.5–V6) from ${START}/second, about 5% below official rates. Text, image, first/last frame, "
          "extend, unlimited concurrency, self-service invoices."),
    keywords=("PixVerse API,PixVerse API pricing,PixVerse API key,PixVerse V6 API,PixVerse image to video API,"
              "PixVerse text to video API,PixVerse first last frame API,PixVerse video extend API,PixVerse API price per second,"
              "pixverse-video,PixVerse API for business"),
    h1="PixVerse API",
    eyebrow=EYEBROW_EN,
    lead=("The PixVerse API covers text-to-video, image-to-video, first and last frames, multi-subject (image reference) and video extension. "
          "Choose a version from V3.5 to V6 with the model field in the request body. "
          f"On AnyAIGC the model name is <code>{MODEL}</code>. V6 is billed per second, starting at <strong>${START} / second</strong> "
          "for 360p without audio, about 5% below PixVerse's official API pricing, with unlimited concurrency."),
    cta="Get an API key",
    price_head="Pricing",
    facts=[("Model", f"<code>{MODEL}</code>"), ("From", f"${START} / second"), ("Vs. official price", D.GEN_DISCOUNT_EN),
           ("Concurrency", "Unlimited"), ("Self-service invoices", "Yes")],
    cap_kicker="CAPABILITIES",
    cap_h2="What the PixVerse API can do",
    cap_p="Organized from the AnyAIGC API reference. The parameter combinations each version supports follow the reference.",
    caps=[
        ("Text-to-video", f"POST {D.EP['text']} with model, prompt, duration, quality and aspect_ratio. Describe the scene and the camera in the prompt."),
        ("Image-to-video", "Upload an image to get an img_id, then submit it with a prompt to bring a still image to life. Uploads are free."),
        ("First and last frames", "The transition endpoint takes first_frame_img and last_frame_img (both img_ids from uploaded images) and generates a video that moves from the first frame to the last."),
        ("Multi-subject (image reference)", "The fusion endpoint takes several reference images named with ref_name. Refer to them in the prompt as @ref_name so the same character or object appears in a new scene. Up to 3 images on v4.5 and v5, 7 on v5.5 and 10 on v6."),
        ("Video extension", "The extend endpoint continues a video you already generated. Supported versions and durations follow the API reference."),
        ("Video with audio", "From v5.5, generate_audio_switch turns audio on, and v6 supports it too. v5 and earlier versions do not. Audio and silent output are priced separately."),
        ("Multiple versions", "Under one model name, model can be v3.5, v4, v4.5, v5, v5.5 or v6. v3.5 to v5 run 5 or 8 seconds, v5.5 runs 5, 8 or 10 seconds, and v6 runs 1–15 seconds."),
        ("Resolution and aspect ratio", "quality can be 360p, 540p, 720p or 1080p, and v5.5 at 1080p does not support 10 seconds. Aspect ratios are 16:9, 9:16, 1:1, 4:3 and 3:4, and v6 adds 2:3, 3:2 and 21:9."),
        ("Asynchronous tasks", "A submission returns video_id. Poll the query endpoint: status 1 with an available url means done, 7 is a content moderation failure and 8 is a generation failure."),
    ],
    use_h2="Use cases",
    uses=[
        ("Short-form and social video", "Generate clips in bulk from text prompts. Billing is per second, so try an idea at 360p for little, then render the final at 720p or 1080p."),
        ("Product images to video", "Upload a product photo, poster or portrait and animate it with image-to-video for storefronts and ad creative."),
        ("Transitions and transformations", "Pin the opening and closing frames to build scene transitions, outfit changes and before-and-after product shots."),
        ("Consistent characters and products", "Use multi-subject references to keep one character or product across different shots, then call extend to continue a clip."),
    ],
    price_h2="PixVerse API pricing",
    billing=[("V6 per second", "V5.5 and earlier versions are billed per request"), ("Unlimited concurrency", "No cap on concurrent tasks"),
             ("Audio priced separately", "Pick the price that matches whether audio is on"), ("One balance", "One key for 300+ models"),
             ("Other combinations", "Prices for V5 and earlier versions, multi-subject, reference video and similar combinations are in the model catalog details")],
    price_tables=price_tables_en,
    note=(f"{D.GEN_DISCOUNT_EN}: about 5% below PixVerse's official API pricing. Prices are in USD and are the lowest listed in the model catalog. "
          "The model catalog has the live price."),
    cost_h2="Cost examples",
    costs=[
        ("V6 · 720p, no audio · 5 seconds", f"5 × ${SEC['720p'][0]}", f"${money(SEC['720p'][0], 5)}"),
        ("V6 · 1080p, with audio · 8 seconds", f"8 × ${SEC['1080p'][1]}", f"${money(SEC['1080p'][1], 8)}"),
        ("V5.5 · 720p, no audio · 5 seconds (one request)", f"1 request × ${CALL[('720p', 5)][0]}", f"${CALL[('720p', 5)][0]}"),
    ],
    catalog="View in the model catalog",
    qs_h2="Integrate the PixVerse API",
    steps=["Sign up for AnyAIGC, create an API key and set the ANYAIGC_API_KEY environment variable",
           f"POST {D.EP['text']} to submit a task and read Resp.video_id from the response",
           f"GET {D.EP['result']} every 3–5 seconds. The task is done when Resp.status is 1 and Resp.url is available"],
    qs_note=("Send Authorization: Bearer <API Key> and set model in the request body to v3.5, v4, v4.5, v5, v5.5 or v6. "
             "A non-zero ErrCode means the request failed, and HTTP 200 does not mean success. Resp.status 7 is a content moderation failure and 8 is a generation failure. "
             "Image-to-video and first and last frames need an image upload first, and uploading and generating should use the same API key. "
             "Response fields and status values follow the API reference."),
    doc_links=[("Text-to-video reference", D.docs_url("text", "en")), ("Image-to-video reference", D.docs_url("image", "en")),
               ("First and last frame reference", D.docs_url("transition", "en")), ("Multi-subject reference", D.docs_url("fusion", "en")),
               ("Extend reference", D.docs_url("extend", "en")), ("Task query reference", D.docs_url("result", "en")),
               ("Image upload reference", D.docs_url("upload_image", "en"))],
    code_tabs=[("cURL: text-to-video and query the result", CURL_EN), ("Python: submit and poll", PYTHON_EN),
               ("Image-to-video: upload the image, then submit", I2V_EN), ("First and last frames: request body", TRANSITION_EN)],
    ent_h2="PixVerse API for teams and enterprises",
    ent_p="A clear process for procurement, finance and engineering teams.",
    ent=SE["ent"], pay_label=SE["pay_label"], pay=SE["pay"], sales=SE["sales"], trial=SE["trial"],
    trust_h2=SE["trust_h2"],
    trust=[(a, b.replace('href="/privacy"', 'href="/en/privacy"')) for a, b in SE["trust"]],
    trust_cta=SE["trust_cta"],
    fam_h2="Other PixVerse models",
    fam_p="V3.5–V6 covers first and last frames, extend and multi-subject. V7 supports 3–60 seconds and 2K. Pick by the version and capability you need.",
    fam_kicker="PIXVERSE MODELS", fam_items=D.FAMILY_EN,
    faq_h2="PixVerse API FAQ", faq=FAQ_EN,
    final_h2="Start using the PixVerse API", final_p="Sign up and get 5M trial tokens.",
    links=[("All model guides", "/en/models/"), ("PixVerse V7 API (60 s / 2K)", V7_URL_EN), ("Model catalog", D.PRICING),
           ("API docs", D.docs_url("text", "en")), ("Video generation API comparison", "/en/video-api")],
    nav=SE["nav"], foot_brand=SE["foot_brand"],
    foot=[(SE["foot_groups"][0], [("Model guides", "/en/models/"), ("Model catalog", D.PRICING), ("Console", D.CONSOLE)]),
          (SE["foot_groups"][1], [("API docs ↗", D.docs_url("text", "en")), ("Contact us", D.SUPPORT)]),
          (SE["foot_groups"][2], [("Privacy", "/en/privacy"), ("Terms", "/en/terms")])],
    legal=SE["legal"],
    crumbs=["Home", "Models", "PixVerse"],
    offers=offers_en, brand_alt="AnyAIGC PixVerse API",
    extra_sections=EXTRA_EN, hero_art=HERO_ART_EN,
)


def build_zh():
    html = R.page("zh", T, slug=SLUG, crumb_mid=[("首页", "/"), ("模型专题", "/zh/models/")],
                  pair=EN_READY, css_extra=[])
    # FAQ 里的 V7 简答带链接：渲染器会转义答案文本，所以只在可见的回答段落里换成 <a>，JSON-LD 保持纯文本
    for _, a in T["faq"]:
        if V7_LINK_TEXT in a:
            old = '<div class="pv-answer"><p>' + R.h(a) + "</p>"
            assert html.count(old) == 1, "V7 简答在页面里应出现一次"
            html = html.replace(old, old.replace(R.h(V7_LINK_TEXT), f'<a href="{V7_URL}">{R.h(V7_LINK_TEXT)}</a>'))
    return html


def build_en():
    html = R.page("en", TE, slug=SLUG, crumb_mid=[("Home", "/en/"), ("Models", "/en/models/")],
                  pair=True, css_extra=[])
    for _, a in TE["faq"]:
        if V7_LINK_TEXT_EN in a:
            old = '<div class="pv-answer"><p>' + R.h(a) + "</p>"
            assert html.count(old) == 1, "V7 简答在页面里应出现一次"
            html = html.replace(old, old.replace(R.h(V7_LINK_TEXT_EN), f'<a href="{V7_URL_EN}">{R.h(V7_LINK_TEXT_EN)}</a>'))
    return html


RELATED = re.compile(r"<!-- related-models -->.*?<!-- /related-models -->\n", re.S)


def keep_related(html, out):
    """协调者跑过 related_models.py 后页面里有「同类模型」版块；重新生成时原样带回，避免被覆盖。"""
    if not out.exists():
        return html
    m = RELATED.search(out.read_text(encoding="utf-8"))
    if not m or RELATED.search(html):
        return html
    marker = '<section class="pv-final">'
    assert html.count(marker) == 1
    return html.replace(marker, m.group(0) + marker)


def main():
    pages = [("zh", build_zh)] + ([("en", build_en)] if EN_READY else [])
    for lang, build in pages:
        out = ROOT / lang / "models" / f"{SLUG}.html"
        out.write_text(keep_related(build(), out), encoding="utf-8", newline="\n")
        print(f"写入 {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
