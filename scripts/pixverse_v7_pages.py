"""生成 PixVerse V7 专题页 pixverse-video-v7（中文页 + 英文页）。

运行：PYTHONIOENCODING=utf-8 python scripts/pixverse_v7_pages.py
  生成 zh/models/pixverse-video-v7.html 和 en/models/pixverse-video-v7.html，重复运行结果不变。
  EN_READY = True：两页互相声明 hreflang、显示语言切换链接。
  英文页是「本地化改写」，价格、模型名、接口、代码结构与中文页一致，用海外口径（pixverse_data.EN_STD）：
  企业接入只有自助开票和专属对接两张卡片，不写增值税、对公转账、合同。

事实出处（本脚本不另写价格、端点、文案常量，全部读 pixverse_data.py）：
  价格     pixverse_data.V7_PER_SECOND（模型广场弹窗，drafts/pixverse/pricing.md，2026-12-25 核实）
  接口     docs.anyaigc.ai（drafts/pixverse/docs-notes.md 第 2、3.4、3.6–3.8、7.2 节）：
           文生 / 图生 / 融合（参考生视频）三个接口，model 传 "v7"；首尾帧、延长、多段转场传 v7 返回 400
  返回字段 PixVerse 上游文档（Resp.video_id、Resp.status 1/5/7/8、Resp.url、ErrCode），见 pixverse_data.RESP；
           AnyAIGC 文档只有占位示例，没有做真实调用
  官方资料 drafts/pixverse/official-notes.md 1.3、2.1、2.2、3、5.1 节（V7 发布稿、官方模型页）；
           0.1 秒时间提示、原生音频只按官方原文写，页面不引用官方营销数字和第三方榜单
  示例视频 pixverse_data.V7_CLIPS（官方地址，只引用不下载，用 data-src 懒加载）
  企业、支付、信任、固定 FAQ、页脚声明 pixverse_data.ZH_STD

口径（用户 2026-12-25 确认）：
  - V7 的 AnyAIGC 价约为官方价的 1.33 倍：不写折扣、不写「便宜」、不印官方价，只写起步价
  - 并发写「不限」；不写官方渠道、授权、合作；不写 V7 对谁开放、是否 Preview；不写拍我AI、附属型号、分组名
  - title 里不同时出现「PixVerse API」和「V7」
  - 中文页写增值税发票、对公转账、合同；信任版块不写「官方模型渠道」，所以不要运行 trust.py

写完之后协调者会按顺序补跑（带 slug，别不带参数运行）：
  python scripts/payments.py pixverse-video-v7
  seo_*.py（AGENTS.md 的顺序；跑前做文件哈希快照，跑完 diff，只允许动 pixverse 页）
  python scripts/related_models.py      （没有 slug 参数，跑完核对 git status）
  python scripts/aff_links.py --check
  python scripts/sitemap_lastmod.py
  python scripts/check_topics.py
  这些脚本改过页面之后，不要再运行本脚本（会把它们加的内容覆盖掉）。

页面里用到的 V7 专属类名（样式在 assets/models/pixverse-v7.css，由样式代理维护）：
  pv7-new（H1 旁角标）、pv7-glow / pv7-timeline / pv7-tick / pv7-mark（首屏时间轴装饰）、
  pv7-specs（V7 与 V6 对比表）、pv7-demos / pv7-demo / pv7-frame / pv7-load（官方示例视频；
  .pv7-load 带 hidden 属性，只有开了省流量或减少动效时才由 JS 显示）。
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
SLUG = D.V7["slug"]
MODEL = D.V7["model"]
REQ = D.V7["request_model"]
GEN_SLUG = D.GEN["slug"]
GEN_URL = f"/zh/models/{GEN_SLUG}"
GEN_URL_EN = f"/en/models/{GEN_SLUG}"
EN_READY = True         # 英文页已实现；改成 False 会退回只生成中文页

# ---------------------------------------------------------------- 价格（全部读 pixverse_data）
PS = D.V7_PER_SECOND
QUAL = D.V7["qualities"]                       # 480p 720p 1080p 2k
LABEL = {"480p": "480p", "720p": "720p", "1080p": "1080p", "2k": "2K"}
START = D.V7_LOWEST
assert PS[QUAL[0]] == START, "起步价应是 480p"
DUR_LO, DUR_HI = D.V7["duration_range"]
REFS = D.V7["refs"]
ASPECTS = "、".join(D.V7["aspect_ratios"])


def money(rate, n):
    """rate × n，去掉多余的 0（0.4790 → 0.479）。"""
    return format((Decimal(rate) * n).normalize(), "f")


def per_sec_text():
    return "，".join(f"{LABEL[q]} ${PS[q]} / 秒" for q in QUAL)


# ---------------------------------------------------------------- 图标（渐变 id 必须全页唯一）
def icon(cls, size, prefix):
    return icons.svg("pixverse-color", cls=cls, size=size).replace("lobe-icons-pix-verse-", prefix)


EYEBROW = icon("pv-mark", 22, "pv7-eyebrow-") + "PixVerse · AI 视频"
# 首屏右侧装饰：0.1 秒时间轴（刻度 + 事件标记），纯装饰，读屏忽略
HERO_ART = (
    '<div class="pv7-glow" aria-hidden="true"><div class="pv7-timeline">'
    + "".join(f'<i class="pv7-tick" style="--t:{t}"></i>' for t in ("0.1", "0.3", "0.5", "0.7", "0.9"))
    + '<span class="pv7-mark" style="--t:0.3">[0.5s]</span><span class="pv7-mark" style="--t:0.7">0.1s</span>'
    + "</div></div>")

# ---------------------------------------------------------------- 价格表、JSON-LD offers（同一份数据）
price_tables = [
    ("按秒计费（文生 / 图生 / 参考生视频，有声无声同价）",
     ["分辨率", "模型名", "单价（USD / 秒）"],
     [[LABEL[q] if q != "2k" else "2K（quality 取 <code>2k</code>）", f"<code>{MODEL}</code>", f"${PS[q]}"] for q in QUAL]),
]
offers = [(f"{MODEL} · {LABEL[q]}（每秒）", PS[q]) for q in QUAL]

COSTS = [
    ("480p · 10 秒", f"10 × ${PS['480p']}", f"${money(PS['480p'], 10)}"),
    ("720p · 10 秒", f"10 × ${PS['720p']}", f"${money(PS['720p'], 10)}"),
    ("1080p · 60 秒", f"60 × ${PS['1080p']}", f"${money(PS['1080p'], 60)}"),
    ("720p · 输出 10 秒 + 参考视频 5.3 秒（合计向上取整为 6 秒）", f"(6 + 10) × ${PS['720p']}", f"${money(PS['720p'], 16)}"),
]
assert [c[2] for c in COSTS] == ["$0.479", "$0.944", "$11.334", "$1.5104"], [c[2] for c in COSTS]

# ---------------------------------------------------------------- 代码示例
BODY_T2V = json.dumps(D.PAYLOAD_V7_T2V, ensure_ascii=False, indent=2)
BODY_I2V = json.dumps({"model": REQ, "img_id": 123456, "prompt": "The cat turns its head and smiles",
                       "duration": 8, "quality": "1080p", "generate_audio_switch": False}, ensure_ascii=False, indent=2)
BODY_FUSION = json.dumps({
    "model": REQ,
    "prompt": "Use @subject as the main subject, follow the camera movement in @motion and the sound in @sound .",
    "duration": 5, "quality": "720p", "aspect_ratio": "16:9", "generate_audio_switch": True,
    "image_references": [{"img_id": 123456789, "ref_name": "subject"}],
    "video_references": [{"video_media_id": 123456790, "ref_name": "motion"}],
    "audio_references": [{"audio_media_id": 123456791, "ref_name": "sound"}],
}, ensure_ascii=False, indent=2)

AUTH = '  --header "Authorization: Bearer $ANYAIGC_API_KEY"'
JSON_HDR = '  --header "Content-Type: application/json"'


def curl_json(path, body):
    return (f'curl --request POST "{D.API_BASE}{path}" \\\n{AUTH} \\\n{JSON_HDR} \\\n'
            f"  --data '{body}'")


CURL = (curl_json(D.EP["text"], BODY_T2V) + "\n\n"
        "# 用返回的 Resp.video_id 查询，每 3–5 秒一次\n"
        f'curl "{D.API_BASE}/openapi/v2/video/result/$VIDEO_ID" \\\n{AUTH}')

I2V = ("# 第一步：上传图片（multipart/form-data），取响应里的 Resp.img_id，上传不收费\n"
       f'curl --request POST "{D.API_BASE}{D.EP["upload_image"]}" \\\n{AUTH} \\\n  --form "image=@./cat.jpg"\n\n'
       "# 第二步：用 img_id 提交图生视频（123456 是占位值，换成上传返回的值）。\n"
       "# V7 的 prompt 可以不传，画幅跟随输入图片，不用传 aspect_ratio\n" +
       curl_json(D.EP["image"], BODY_I2V))

FUSION = ("# 参考图片用 /openapi/v2/image/upload 上传（Resp.img_id），参考视频和参考音频用 /openapi/v2/media/upload 上传（Resp.media_id）。\n"
          "# 下面的 ID 都是占位值；上传和生成请用同一个 API Key。\n"
          "# 参考图片、参考视频、参考音频三种至少带一种，可以组合；在 prompt 里用 @ref_name 加一个空格引用\n" +
          curl_json(D.EP["fusion"], BODY_FUSION))


def py_literal(obj):
    """JSON 缩进文本转成 Python 字典字面量（true/false 换成 True/False）。"""
    s = json.dumps(obj, ensure_ascii=False, indent=4)
    return s.replace(": true", ": True").replace(": false", ": False")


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
for _ in range(180):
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
    raise TimeoutError(video_id)'''.replace("__BODY__", py_literal(D.PAYLOAD_V7_T2V))
compile(PYTHON, "<pixverse-v7-python-example>", "exec")      # 示例必须是合法的 Python

# ---------------------------------------------------------------- 「V7 与 V6」对比（extra_sections，出处 official-notes 第 3 节、docs-notes 第 3 节）
SPEC_ROWS = [
    ("单次时长", "1–15 秒", f"{DUR_LO}–{DUR_HI} 整数秒"),
    ("分辨率（quality）", "360p、540p、720p、1080p", "、".join(QUAL)),
    ("参考生视频的素材", "图片最多 10 张，视频最多 2 段",
     f"图片最多 {REFS['images']} 张，视频最多 {REFS['videos']} 段，音频最多 {REFS['audios']} 段"),
    ("声音与计费", "按秒计费，有声比无声贵", "按秒计费，有声无声同价"),
    ("首尾帧、视频延长", "支持", "不支持，传 v7 返回 400"),
]
SPEC_TABLE = (
    '<div class="pv-table-wrap pv7-specs"><div class="pv-scroll"><table><thead><tr>'
    f"<th>项目</th><th>V6（<code>{D.GEN['model']}</code>）</th><th>V7（<code>{MODEL}</code>）</th></tr></thead><tbody>" +
    "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in SPEC_ROWS) +
    "</tbody></table></div></div>")

# ---------------------------------------------------------------- 官方示例视频（只引用官方地址，不下载；没有 src，由内联 JS 懒加载）
DEMO_COPY = [
    ("60 秒连续场景", "官方展示的 60 秒连续场景，用来说明单次生成的长时长。"),
    ("0.1 秒时间提示：舞蹈音乐视频", "官方用舞蹈音乐视频展示 0.1 秒时间提示，让动作、运镜和音乐落在同一条时间线上。"),
    ("运镜跟拍：纽约街头滑板", "官方用纽约街头的滑板跟拍展示运镜，镜头随主体连续移动。"),
    ("原生音频：法语产品讲解", "官方用法语围巾产品讲解展示原生音频，画面和法语语音一起生成。"),
]
assert [u.rsplit("/", 1)[-1] for u, _ in D.V7_CLIPS] == [
    "continuous-take.mp4", "timeline-dance.mp4", "camera-skateboard.mp4", "audio-french.mp4"], "示例视频顺序变了，要同步改 DEMO_COPY"


def demo_figure(url, title, text, lang="zh"):
    if lang == "en":
        aria = f"Official PixVerse V7 sample: {title}"
        load = "Tap to load and play"
        credit = (f'Official PixVerse V7 sample from the <a href="{D.V7_SOURCE}"{R.EXT}>official PixVerse V7 page</a>. '
                  "Copyright belongs to its rights holder.")
    else:
        aria = f"PixVerse V7 官方示例：{title}"
        load = "点击加载并播放"
        credit = f'PixVerse 官方 V7 示例，来自 <a href="{D.V7_SOURCE}"{R.EXT}>PixVerse 官方 V7 页面</a>，版权归其权利人所有。'
    return ('<figure class="pv7-demo"><div class="pv7-frame">'
            f'<video controls playsinline preload="none" data-src="{R.h(url)}" aria-label="{R.h(aria)}"></video>'
            f'<button type="button" class="pv7-load" hidden>{load}</button></div>'
            f"<figcaption><strong>{R.h(title)}</strong><span>{R.h(text)}</span>{credit}</figcaption></figure>")


# 小段内联脚本：滚到视口附近（提前 400px）才写入 src；离开视口暂停；
# 省流量（saveData）或「减少动效」时不自动加载，改为点按钮才加载并播放
DEMO_JS = '''<script>
(function () {
  var vids = [].slice.call(document.querySelectorAll(".pv7-demos video[data-src]"));
  if (!vids.length) return;
  var mq = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  var conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  var manual = (mq && mq.matches) || (conn && conn.saveData) || !("IntersectionObserver" in window);
  function load(v) {
    if (!v.getAttribute("src")) { v.setAttribute("src", v.getAttribute("data-src")); v.load(); }
  }
  vids.forEach(function (v) {
    var b = v.parentNode.querySelector(".pv7-load");
    if (!b) return;
    if (manual) b.hidden = false;
    b.addEventListener("click", function () {
      load(v);
      b.hidden = true;
      var p = v.play();
      if (p && p.catch) p.catch(function () {});
    });
  });
  if (!("IntersectionObserver" in window)) return;
  if (!manual) {
    var near = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { load(e.target); near.unobserve(e.target); } });
    }, { rootMargin: "400px 0px" });
    vids.forEach(function (v) { near.observe(v); });
  }
  var away = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (!e.isIntersecting && !e.target.paused) e.target.pause(); });
  }, { threshold: 0 });
  vids.forEach(function (v) { away.observe(v); });
})();
</script>'''

EXTRA = (
    # --- V7 与 V6
    '<section class="pv-section" id="v7-vs-v6"><p class="pv-kicker">V7 VS V6</p><h2>PixVerse V7 和 V6 有什么区别</h2>'
    f"<p>两个版本共用 <code>/openapi/v2/video</code> 这一批接口，请求体里 <code>model</code> 传 <code>{REQ}</code> 走 V7，"
    f"传 v3.5 到 v6 则走 <code>{D.GEN['model']}</code>。</p>" +
    SPEC_TABLE +
    f'<p class="pv-note">V7 不支持首尾帧、视频延长和多段转场，这些接口传 v7 会返回 400。需要首尾帧或延长，请使用 '
    f'<a href="{GEN_URL}">{D.GEN["model"]}（PixVerse API 专题页）</a>，model 选 v6 或更早版本。'
    "需要 15 秒以上、2K，或要把图片、视频、音频一起当参考时，选 V7。</p></section>\n"
    # --- 官方示例视频
    '<section class="pv-section" id="v7-demos"><p class="pv-kicker">SAMPLES</p><h2>PixVerse V7 官方示例视频</h2>'
    "<p>以下视频是 PixVerse 官方展示的 V7 示例，不是用 AnyAIGC 生成的。视频文件较大，滚动到这里才开始加载，使用移动网络时请留意流量。</p>"
    '<div class="pv7-demos">' +
    "".join(demo_figure(u, t, x) for (u, _), (t, x) in zip(D.V7_CLIPS, DEMO_COPY)) +
    "</div>" + DEMO_JS + "</section>\n")

# ---------------------------------------------------------------- FAQ
GEN_LINK_TEXT = "PixVerse API 专题页"       # 可见回答里换成链接，JSON-LD 保持纯文本

FAQ = [
    ("PixVerse V7 API 多少钱？按秒还是按次？",
     f"按秒计费，有声和无声同价：{per_sec_text()}。扣费 = 每秒价 × 计费秒数；不带参考视频时，提交即按请求时长一次扣清，任务失败全额退。"
     "单位 USD，价格为模型广场最低价，实时价格以模型广场为准。"),
    ("V7 和 V6 有什么区别？该选哪个？",
     f"V7 单次 {DUR_LO}–{DUR_HI} 秒，V6 为 1–15 秒；V7 分辨率为 {'、'.join(QUAL)}，V6 为 360p、540p、720p、1080p。"
     f"参考生视频方面，V6 最多 10 张图和 2 段视频，V7 最多 {REFS['images']} 张图、{REFS['videos']} 段视频和 {REFS['audios']} 段音频。"
     "V6 的有声视频比无声贵，V7 有声无声同价。V6 支持首尾帧和视频延长，V7 不支持。官方发布稿还提到 V7 新增了 0.1 秒粒度的时间提示。"
     f"原生音频不是 V7 独有，V6 同样支持。选择上：需要 15 秒以上、2K 或混合参考素材时用 V7；需要首尾帧、延长、360p 或 540p 时用 V6（见{GEN_LINK_TEXT}）。"),
    ("PixVerse V7 一次最长能生成多少秒？分辨率最高到多少？",
     f"duration 取 {DUR_LO}–{DUR_HI} 的整数秒，quality 可选 {'、'.join(QUAL)}（k 小写，对应 2K）。"
     f"aspect_ratio 有 {ASPECTS} 共 {len(D.V7['aspect_ratios'])} 种，文生视频必填，图生视频不用传，画幅跟随输入图片。"
     "时长和分辨率的具体组合以接口文档和实际返回为准。"),
    ("V7 参考生视频怎么用？最多能传几个素材？",
     f"调用融合接口 POST {D.EP['fusion']}，model 传 v7。参考图片最多 {REFS['images']} 张，参考视频最多 {REFS['videos']} 段，参考音频最多 {REFS['audios']} 段，"
     "三种至少带一种，可以组合。图片先用 /openapi/v2/image/upload 上传，取 Resp.img_id；视频和音频用 /openapi/v2/media/upload 上传，取 Resp.media_id。"
     "给素材起 ref_name，在 prompt 里用 @ref_name 加一个空格引用。每段视频或音频 3–30 秒，视频合计不超过 30 秒，音频另算、合计也不超过 30 秒。"
     "上传和生成请用同一个 API Key。"),
    ("V7 的音频要另外收费吗？怎么开启声音？",
     "不另外收费，有声和无声同价。在请求里把 generate_audio_switch 设为 true，就会生成带声音的视频。"
     "这个开关控制的是输出视频是否有声，和是否传参考音频无关。参考音频、参考图片和上传本身也不收费。"),
    ("带参考视频时怎么计费？",
     "计费秒数 = 参考视频秒数合计（合计后向上取整一次）+ 输出秒数，再乘以每秒价。例如 720p 输出 10 秒，参考视频 5.3 秒，计费秒数为 6 + 10 = 16 秒。"
     "带参考视频时，提交时先按 30 秒加输出秒数预扣，按实际秒数结算后退回多扣的部分。参考图片、参考音频和上传不收费，任务失败全额退。"),
    ("V7 能做首尾帧和视频延长吗？",
     f"不能。V7 只有文生、图生和参考生视频三个接口，首尾帧、视频延长和多段转场接口传 v7 会返回 400。"
     f"需要首尾帧或延长，请用 pixverse-video，model 选 v6 或更早版本，详见{GEN_LINK_TEXT}。"),
    ("V7 是异步的吗？怎么查询结果？",
     f"是异步接口。提交后从返回的 Resp.video_id 取任务 ID，再 GET {D.EP['result']}，建议每 3–5 秒轮询一次。"
     "Resp.status 为 1 且 Resp.url 可访问才算完成，5 表示生成中，7 是内容审核失败，8 是生成失败。"
     "ErrCode 非 0 表示请求出错，HTTP 200 不等于成功。返回字段和状态值以接口文档为准。"),
    ("并发限制是多少？", "并发不限，可以同时提交多个任务。"),
    ("生成的视频可以商用吗？",
     "生成内容的使用权和内容政策以 PixVerse 官方条款为准。使用参考图、人物照片、参考视频或参考音频时，你应拥有相应的使用权利。"),
    ("模型名是什么？请求里的 model 怎么填？",
     f"AnyAIGC 上的模型名是 {MODEL}，请求体里 model 填 {REQ}。文生、图生和融合（参考生视频）三个接口通用；"
     f"model 填 v3.5 到 v6 时按 {D.GEN['model']} 计费，详见{GEN_LINK_TEXT}。"),
    ("V7 图生视频怎么传图片？",
     f"先 POST {D.EP['upload_image']} 上传图片（multipart/form-data），从响应的 Resp.img_id 取图片 ID，上传不收费；"
     f"再 POST {D.EP['image']}，传 model（v7）、img_id、duration 和 quality。V7 的 prompt 可以不传，也不用传 aspect_ratio，画幅跟随输入图片。"
     "上传和生成请用同一个 API Key。"),
] + D.ZH_STD["faq_fixed"]

# ---------------------------------------------------------------- 文案字典
S = D.ZH_STD
T = dict(
    title=f"PixVerse V7 API 价格与接入｜${START}/秒起 - AnyAIGC",
    desc=(f"PixVerse V7 API（模型名 {MODEL}）：按秒计费 ${START}/秒起，单次 {DUR_LO}–{DUR_HI} 秒、最高 2K，"
          "支持参考生视频和原生音频，并发不限，支持对公转账和增值税专票。"),
    keywords=("PixVerse V7 API,PixVerse V7 API 价格,PixVerse V7 60 秒,PixVerse V7 2K,PixVerse V7 参考生视频,PixVerse V7 原生音频,"
              "PixVerse V7 文生视频 API,PixVerse V7 图生视频 API,PixVerse V7 API 每秒价格,pixverse-video-v7,"
              "PixVerse V7 API 企业,PixVerse V7 API 发票"),
    h1="PixVerse V7 API",
    eyebrow=EYEBROW,
    lead=(f"PixVerse V7 API 支持文生视频、图生视频和参考生视频，单次生成 {DUR_LO}–{DUR_HI} 秒，最高 2K，可带原生音频。"
          f"在 AnyAIGC 上模型名为 <code>{MODEL}</code>，请求体 model 填 <code>{REQ}</code>，按秒计费，"
          f"480p <strong>${START} / 秒起</strong>，并发不限。"),
    cta="获取 API Key",
    price_head="价格",
    facts=[("模型", f"<code>{MODEL}</code>"), ("起步价", f"${START} / 秒"), ("时长", f"{DUR_LO}–{DUR_HI} 秒"),
           ("分辨率", "最高 2K"), ("并发", "不限"), ("对公 · 专票", "支持")],
    cap_kicker="CAPABILITIES",
    cap_h2="PixVerse V7 API 支持的能力",
    cap_p="以下按 AnyAIGC 接口文档整理，参数组合以文档为准。0.1 秒时间提示取自 PixVerse 官方对 V7 的介绍。",
    caps=[
        ("文生视频", f"POST {D.EP['text']}，model 传 v7，必填 prompt、duration、quality 和 aspect_ratio，用提示词描述画面、镜头和声音。"),
        ("图生视频", "先上传图片拿到 img_id，再用 img_id 提交，让静态图动起来。prompt 可以不传，画幅跟随输入图片。上传不收费。"),
        ("参考生视频",
         f"融合接口最多接收 {REFS['images']} 张参考图、{REFS['videos']} 段参考视频和 {REFS['audios']} 段参考音频，三种至少带一种，"
         "用 ref_name 命名后在提示词里用 @ref_name 引用。"),
        (f"{DUR_LO}–{DUR_HI} 秒整数时长", f"duration 取 {DUR_LO}–{DUR_HI} 的整数秒，一次生成较长的连续内容，省去多段拼接。"),
        ("480p 到 2K", "quality 可选 480p、720p、1080p、2k（k 小写），按分辨率分档按秒计价。"),
        ("原生音频", "generate_audio_switch 设为 true 即生成带声音的视频，有声和无声同价。"),
        ("0.1 秒时间提示",
         "官方介绍：可以在提示词里用 [0.5s] 这样的时间标记，精确到 0.1 秒，把转场、动作、对白、音乐和特效排在同一条时间线上。"
         "它写在 prompt 里，是对生成的指示，不保证逐帧精确；接口字段以文档为准。"),
        (f"{len(D.V7['aspect_ratios'])} 种画幅", f"{ASPECTS}。文生视频必填；参考生视频带参考图片或视频时也可传 auto。"),
        ("异步任务", "提交后返回 video_id，轮询查询接口，status 为 1 且 url 可访问即完成；7 是内容审核失败，8 是生成失败。"),
    ],
    use_h2="适用场景",
    uses=[
        ("长内容与连续叙事", f"单次最长 {DUR_HI} 秒，适合需要在同一段生成里铺开起承转合的故事、预告和讲解，不必逐段拼接。"),
        ("广告与商品视频", "用参考图固定商品和人物，再配参考视频和音频，按秒计费，先用 480p 试效果，再用 1080p 或 2K 出终稿。"),
        ("多语言口播", "原生音频随画面一起生成，官方示例包含法语产品讲解。对外发布前，请由母语者核对发音、口型和含义。"),
        ("音乐 MV 与节奏视频", "用 0.1 秒时间提示把动作和运镜安排在节拍上，官方示例是舞蹈音乐视频。"),
    ],
    price_h2="PixVerse V7 API 价格（按秒）",
    billing=[("按秒计费", "输出秒数 × 每秒价"),
             ("带参考视频", "参考视频秒数（合计向上取整）也计入计费秒数"),
             ("不收费", "参考图片、参考音频和上传"),
             ("失败全额退", "任务失败退回已扣费用"),
             ("并发不限", "可同时提交多个任务"),
             ("余额通用", "一个 Key 调用 300+ 模型")],
    price_tables=price_tables,
    note="单位 USD，有声和无声同价。价格为模型广场最低价，实时价格以模型广场为准。",
    cost_h2="成本示例",
    costs=COSTS,
    catalog="在模型广场查看",
    qs_h2="PixVerse V7 API 快速开始",
    steps=["注册 AnyAIGC 并创建 API Key，放进环境变量 ANYAIGC_API_KEY",
           f"POST {D.EP['text']}，model 传 v7，从返回里取 Resp.video_id",
           f"GET {D.EP['result']}，每 3–5 秒轮询，Resp.status 为 1 且 Resp.url 可访问即完成"],
    qs_note=(f"请求体里 model 填 {REQ}，AnyAIGC 模型名为 {MODEL}。必填 prompt、duration、quality 和 aspect_ratio。"
             "ErrCode 非 0 表示请求出错，HTTP 200 不等于成功；Resp.status 为 7 是内容审核失败，8 是生成失败。"
             "首尾帧、延长和多段转场接口不支持 v7，传 v7 会返回 400。图生视频和参考生视频要先上传素材，上传和生成请用同一个 API Key。"
             "返回字段和状态值以接口文档为准。"),
    doc_links=[("文生视频文档", D.docs_url("text")), ("图生视频文档", D.docs_url("image")),
               ("参考生视频文档", D.docs_url("fusion")), ("查询任务文档", D.docs_url("result")),
               ("上传图片文档", D.docs_url("upload_image")), ("上传媒体文档", D.docs_url("upload_media"))],
    code_tabs=[("cURL：文生视频并查询结果", CURL), ("Python：提交并轮询", PYTHON),
               ("图生视频：先上传图片，再提交", I2V), ("参考生视频：图片、视频、音频一起参考", FUSION)],
    ent_h2="企业接入 PixVerse V7 API",
    ent_p="面向采购、财务、法务和技术团队提供清晰的企业服务流程。",
    ent=S["ent"], pay_label=S["pay_label"], pay=S["pay"], sales=S["sales"], trial=S["trial"],
    trust_h2=S["trust_h2"], trust=S["trust"], trust_cta=S["trust_cta"],
    fam_h2="同系列模型",
    fam_p="V7 支持 3–60 秒、2K 和参考生视频；V3.5–V6 覆盖首尾帧、延长和多主体。按需要的版本和能力选择。",
    fam_kicker="PIXVERSE MODELS", fam_items=D.FAMILY,
    faq_h2="PixVerse V7 API 常见问题", faq=FAQ,
    final_h2="开始调用 PixVerse V7 API", final_p="注册即送 500 万 Token 试用额度。",
    links=[("全部模型专题", "/zh/models/"), ("PixVerse API（V3.5–V6 / 首尾帧 / 延长）", GEN_URL), ("模型广场", D.PRICING),
           ("API 文档", D.docs_url("text")), ("视频生成 API 对比", "/zh/video-api")],
    nav=S["nav"], foot_brand=S["foot_brand"],
    foot=[(S["foot_groups"][0], [("模型专题", "/zh/models/"), ("模型广场", D.PRICING), ("控制台", D.CONSOLE)]),
          (S["foot_groups"][1], [("API 文档 ↗", D.docs_url("text")), ("PixVerse 官方 V7 页面 ↗", D.V7_SOURCE), ("联系我们", D.SUPPORT)]),
          (S["foot_groups"][2], [("隐私政策", "/privacy"), ("服务条款", "/terms")])],
    legal=S["legal"],
    crumbs=["首页", "模型专题", "PixVerse V7"],
    offers=offers, brand_alt="AnyAIGC PixVerse V7 API",
    extra_sections=EXTRA, hero_art=HERO_ART,
)


# ================================================================ 英文页（海外口径，本地化改写）
# 价格、模型名、接口、代码结构和中文页一致；企业、支付、信任、固定 FAQ、页脚声明读 pixverse_data.EN_STD。
GEN_LINK_TEXT_EN = "PixVerse API guide"       # 可见回答里换成链接，JSON-LD 保持纯文本
ASPECTS_EN = ", ".join(D.V7["aspect_ratios"])


def per_sec_text_en():
    return ", ".join(f"{LABEL[q]} ${PS[q]} / second" for q in QUAL)


EYEBROW_EN = icon("pv-mark", 22, "pv7-eyebrow-") + "PixVerse · AI video"

price_tables_en = [
    ("Per-second billing (text, image and reference-to-video, same price with or without sound)",
     ["Resolution", "Model", "Price (USD / second)"],
     [[LABEL[q] if q != "2k" else "2K (set quality to <code>2k</code>)", f"<code>{MODEL}</code>", f"${PS[q]}"] for q in QUAL]),
]
offers_en = [(f"{MODEL} · {LABEL[q]} (per second)", PS[q]) for q in QUAL]
assert [p for _, p in offers_en] == [p for _, p in offers], "英文 offers 价格要和中文页一致"
assert [r[2] for r in price_tables_en[0][2]] == [r[2] for r in price_tables[0][2]], "英文价格表要和中文页一致"

COSTS_EN = [
    ("480p · 10 seconds", f"10 × ${PS['480p']}", f"${money(PS['480p'], 10)}"),
    ("720p · 10 seconds", f"10 × ${PS['720p']}", f"${money(PS['720p'], 10)}"),
    ("1080p · 60 seconds", f"60 × ${PS['1080p']}", f"${money(PS['1080p'], 60)}"),
    ("720p · 10 s output + 5.3 s reference video (6 s in total after rounding up)", f"(6 + 10) × ${PS['720p']}", f"${money(PS['720p'], 16)}"),
]
assert [c[1:] for c in COSTS_EN] == [c[1:] for c in COSTS], "英文成本示例要和中文页一致"

# ---------------------------------------------------------------- 代码示例（结构、字段、数值与中文页一致，只换注释和提示语）
CURL_EN = (curl_json(D.EP["text"], BODY_T2V) + "\n\n"
           "# Query with the returned Resp.video_id, once every 3–5 seconds\n"
           f'curl "{D.API_BASE}/openapi/v2/video/result/$VIDEO_ID" \\\n{AUTH}')

I2V_EN = ("# Step 1: upload the image (multipart/form-data) and read Resp.img_id from the response. Uploads are free\n"
          f'curl --request POST "{D.API_BASE}{D.EP["upload_image"]}" \\\n{AUTH} \\\n  --form "image=@./cat.jpg"\n\n'
          "# Step 2: submit image-to-video with the img_id (123456 is a placeholder, use the value the upload returned).\n"
          "# For V7 the prompt is optional, and the aspect ratio follows the input image, so do not send aspect_ratio\n" +
          curl_json(D.EP["image"], BODY_I2V))

FUSION_EN = ("# Upload reference images with /openapi/v2/image/upload (Resp.img_id), and reference videos and audio with /openapi/v2/media/upload (Resp.media_id).\n"
             "# All IDs below are placeholders. Use the same API key to upload and to generate.\n"
             "# Send at least one of reference images, videos and audio, and you can mix them. In the prompt, refer to a file as @ref_name followed by a space\n" +
             curl_json(D.EP["fusion"], BODY_FUSION))

PYTHON_EN = PYTHON
for _zh, _en in [
    ("# 提交任务：ErrCode 非 0 是请求错误，HTTP 200 不等于成功", "# Submit the task. A non-zero ErrCode is a request error, and HTTP 200 does not mean success"),
    ("# 每 5 秒查询一次：status 为 1 且 url 可访问才算完成", "# Query every 5 seconds. The task is done when status is 1 and the url is reachable"),
    ("# 7 内容审核失败，8 生成失败", "# 7 means content moderation failed, 8 means generation failed"),
    ('f"生成失败，status={resp[\'status\']}"', 'f"Generation failed, status={resp[\'status\']}"'),
]:
    assert PYTHON_EN.count(_zh) == 1, _zh
    PYTHON_EN = PYTHON_EN.replace(_zh, _en)
assert not re.search(r"[\u4e00-\u9fff]", PYTHON_EN), "英文 Python 示例里不应有中文"
compile(PYTHON_EN, "<pixverse-v7-python-example-en>", "exec")
for _name, _code in (("CURL_EN", CURL_EN), ("I2V_EN", I2V_EN), ("FUSION_EN", FUSION_EN)):
    assert not re.search(r"[\u4e00-\u9fff]", _code), f"{_name} 里不应有中文"

# ---------------------------------------------------------------- V7 与 V6 对比、官方示例视频
SPEC_ROWS_EN = [
    ("Clip length", "1–15 seconds", f"{DUR_LO}–{DUR_HI} whole seconds"),
    ("Resolution (quality)", "360p, 540p, 720p, 1080p", ", ".join(QUAL)),
    ("Reference-to-video inputs", "Up to 10 images and 2 videos",
     f"Up to {REFS['images']} images, {REFS['videos']} videos and {REFS['audios']} audio clips"),
    ("Sound and billing", "Per second, sound costs more than silent", "Per second, same price with or without sound"),
    ("First and last frames, video extend", "Supported", "Not supported, v7 returns 400"),
]
SPEC_TABLE_EN = (
    '<div class="pv-table-wrap pv7-specs"><div class="pv-scroll"><table><thead><tr>'
    f"<th>Item</th><th>V6 (<code>{D.GEN['model']}</code>)</th><th>V7 (<code>{MODEL}</code>)</th></tr></thead><tbody>" +
    "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in SPEC_ROWS_EN) +
    "</tbody></table></div></div>")
assert len(SPEC_ROWS_EN) == len(SPEC_ROWS)

DEMO_COPY_EN = [
    ("60-second continuous scene", "An official 60-second continuous scene that shows the long single-pass length."),
    ("0.1-second timing hints: dance music video",
     "PixVerse uses a dance music video to show 0.1-second timing hints, which put movement, camera work and music on one timeline."),
    ("Camera tracking: skateboarding in New York",
     "PixVerse uses a skateboard tracking shot on a New York street to show camera movement that follows the subject continuously."),
    ("Native audio: French product presentation",
     "PixVerse uses a French scarf product presentation to show native audio, with the picture and French speech generated together."),
]
assert len(DEMO_COPY_EN) == len(D.V7_CLIPS) == len(DEMO_COPY)

EXTRA_EN = (
    '<section class="pv-section" id="v7-vs-v6"><p class="pv-kicker">V7 VS V6</p><h2>What is the difference between PixVerse V7 and V6?</h2>'
    f"<p>Both versions share the <code>/openapi/v2/video</code> endpoints. Set <code>model</code> to <code>{REQ}</code> in the request body for V7, "
    f"or to v3.5 through v6 for <code>{D.GEN['model']}</code>.</p>" +
    SPEC_TABLE_EN +
    '<p class="pv-note">V7 does not support first and last frames, video extend or multi-segment transitions, and those endpoints return 400 when you send v7. '
    f'For first and last frames or extend, use <a href="{GEN_URL_EN}">{D.GEN["model"]} ({GEN_LINK_TEXT_EN})</a> and set model to v6 or earlier. '
    "Choose V7 when you need clips longer than 15 seconds, 2K, or images, videos and audio together as references.</p></section>\n"
    '<section class="pv-section" id="v7-demos"><p class="pv-kicker">SAMPLES</p><h2>Official PixVerse V7 sample videos</h2>'
    "<p>These videos are official PixVerse V7 samples, not generated with AnyAIGC. The files are large and only start loading "
    "when you scroll here, so keep an eye on your data on mobile networks.</p>"
    '<div class="pv7-demos">' +
    "".join(demo_figure(u, t, x, "en") for (u, _), (t, x) in zip(D.V7_CLIPS, DEMO_COPY_EN)) +
    "</div>" + DEMO_JS + "</section>\n")

# ---------------------------------------------------------------- FAQ（12 条产品问题与中文页逐条对应 + EN_STD 固定 5 条，最后一条是「是否掺假、数据安全」）
FAQ_EN = [
    ("How much does the PixVerse V7 API cost? Is it billed per second?",
     f"It is billed per second, and sound costs the same as silent video: {per_sec_text_en()}. The charge is the per-second price × the billed seconds. "
     "Without a reference video, the full requested duration is charged when you submit, and a failed task is refunded in full. "
     "Prices are in USD and are the lowest listed in the model catalog. The model catalog has the live price."),
    ("What is the difference between PixVerse V7 and V6?",
     f"A V7 clip runs {DUR_LO}–{DUR_HI} seconds and a V6 clip 1–15 seconds. V7 offers {', '.join(QUAL)}, and V6 offers 360p, 540p, 720p and 1080p. "
     f"For reference-to-video, V6 takes up to 10 images and 2 videos, while V7 takes up to {REFS['images']} images, {REFS['videos']} videos and {REFS['audios']} audio clips. "
     "On V6 a video with sound costs more than a silent one, and on V7 the price is the same. V6 supports first and last frames and video extend, and V7 does not. "
     "PixVerse's release note also says V7 adds timing hints at 0.1-second granularity. Native audio is not exclusive to V7, because V6 supports it too. "
     f"To choose: use V7 for clips over 15 seconds, 2K, or mixed reference material, and use V6 for first and last frames, extend, 360p or 540p (see the {GEN_LINK_TEXT_EN})."),
    ("How long can a PixVerse V7 video be, and what is the highest resolution?",
     f"duration is a whole number of seconds from {DUR_LO} to {DUR_HI}, and quality can be {', '.join(QUAL)} (lowercase k, meaning 2K). "
     f"aspect_ratio has {len(D.V7['aspect_ratios'])} options: {ASPECTS_EN}. It is required for text-to-video and not needed for image-to-video, "
     "where the aspect ratio follows the input image. The exact combinations of duration and resolution follow the API reference and the actual response."),
    ("How does V7 reference-to-video work, and how many reference files can I send?",
     f"Call the fusion endpoint POST {D.EP['fusion']} with model set to v7. It accepts up to {REFS['images']} reference images, {REFS['videos']} reference videos and {REFS['audios']} reference audio clips, "
     "and you must send at least one type, but you can mix them. Upload images with /openapi/v2/image/upload and read Resp.img_id. "
     "Upload videos and audio with /openapi/v2/media/upload and read Resp.media_id. "
     "Give each file a ref_name and refer to it in the prompt as @ref_name followed by a space. Each video or audio clip is 3–30 seconds long, "
     "videos add up to at most 30 seconds, and audio is counted separately, also at most 30 seconds in total. Use the same API key to upload and to generate."),
    ("Is audio billed separately? How do I turn sound on?",
     "No. Videos with sound and silent videos cost the same. Set generate_audio_switch to true in the request to get a video with sound. "
     "This switch controls whether the output video has sound, and it has nothing to do with whether you send reference audio. "
     "Reference audio, reference images and uploads are not charged either."),
    ("How is a request with a reference video billed?",
     "Billed seconds = the total seconds of reference video (rounded up once after adding them) + the output seconds, multiplied by the per-second price. "
     "For example, 10 seconds of 720p output with 5.3 seconds of reference video bills 6 + 10 = 16 seconds. "
     "With a reference video, submission first holds 30 seconds plus the output seconds, then settles on the actual seconds and refunds the difference. "
     "Reference images, reference audio and uploads are not charged, and a failed task is refunded in full."),
    ("Does V7 support first and last frames or video extend?",
     "No. V7 has only text-to-video, image-to-video and reference-to-video endpoints, and the first and last frame, video extend and multi-segment transition endpoints return 400 when you send v7. "
     f"For first and last frames or extend, use pixverse-video with model set to v6 or earlier, as described in the {GEN_LINK_TEXT_EN}."),
    ("Is the V7 API asynchronous? How do I get the result?",
     f"Yes. After you submit, read the task ID from Resp.video_id, then GET {D.EP['result']}, polling every 3–5 seconds. "
     "A task is done when Resp.status is 1 and Resp.url is reachable. 5 means generating, 7 means content moderation failed and 8 means generation failed. "
     "A non-zero ErrCode means the request itself failed, and HTTP 200 does not mean success. Response fields and status values follow the API reference."),
    ("What is the concurrency limit?", "Concurrency is unlimited, so you can submit several tasks at the same time."),
    ("Can I use the generated videos commercially?",
     "Commercial use is subject to PixVerse's official terms, which also cover the content policy. "
     "When you use reference images, photos of people, reference videos or reference audio, you should own the rights to them."),
    ("What is the model name, and how do I get an API key?",
     f"The AnyAIGC model name is {MODEL}, and the model field in the request body is {REQ}. Sign up, create an API key and send it as Authorization: Bearer <API Key>. "
     f"The text, image and fusion (reference-to-video) endpoints all work this way. A model value from v3.5 to v6 is billed as {D.GEN['model']}, as described in the {GEN_LINK_TEXT_EN}."),
    ("How do I send an image for V7 image-to-video?",
     f"First POST {D.EP['upload_image']} to upload the image (multipart/form-data) and read the image ID from Resp.img_id in the response. Uploads are free. "
     f"Then POST {D.EP['image']} with model (v7), img_id, duration and quality. For V7 the prompt is optional and you do not need aspect_ratio, "
     "because the aspect ratio follows the input image. Use the same API key to upload and to generate."),
] + D.EN_STD["faq_fixed"]
assert len(FAQ_EN) - len(D.EN_STD["faq_fixed"]) == len(FAQ) - len(D.ZH_STD["faq_fixed"]), "产品问题条数要和中文页一致"
assert FAQ_EN[-1][0].startswith("Are these the real models"), "「是否掺假、数据安全」必须是最后一条"

# ---------------------------------------------------------------- 文案字典
E = D.EN_STD
# EN_STD 里隐私政策链接是 /privacy（中文原文页），英文页要指向 /en/privacy
TRUST_EN = [(a, b.replace('href="/privacy"', 'href="/en/privacy"')) for a, b in E["trust"]]
TE = dict(
    title=f"PixVerse V7 API Pricing & Access | From ${START}/s - AnyAIGC",
    desc=(f"PixVerse V7 API ({MODEL}) from ${START}/second: {DUR_LO}–{DUR_HI} s clips up to 2K, reference-to-video, "
          "unlimited concurrency. Self-service invoices."),
    keywords=("PixVerse V7 API,PixVerse V7 API pricing,PixVerse V7 60 second video API,PixVerse V7 2K,"
              "PixVerse V7 reference to video API,PixVerse V7 native audio,PixVerse V7 text to video API,"
              "PixVerse V7 image to video API,PixVerse V7 API per second price,PixVerse V7 API key,pixverse-video-v7,"
              "PixVerse V7 API for business"),
    h1="PixVerse V7 API",
    eyebrow=EYEBROW_EN,
    lead=(f"PixVerse V7 API covers text-to-video, image-to-video and reference-to-video, with clips of {DUR_LO}–{DUR_HI} seconds, "
          f"up to 2K, and optional native audio. On AnyAIGC the model name is <code>{MODEL}</code> and the request body sets model to "
          f"<code>{REQ}</code>. It is billed per second, from <strong>${START} / second</strong> at 480p, with unlimited concurrency."),
    cta="Get an API key",
    price_head="Pricing",
    facts=[("Model", f"<code>{MODEL}</code>"), ("Starting price", f"${START} / second"), ("Length", f"{DUR_LO}–{DUR_HI} s"),
           ("Resolution", "Up to 2K"), ("Concurrency", "Unlimited"), ("Self-service invoices", "Yes")],
    cap_kicker="CAPABILITIES",
    cap_h2="What the PixVerse V7 API can do",
    cap_p=("Based on the AnyAIGC API reference, and parameter combinations follow the reference. "
           "The 0.1-second timing hints come from PixVerse's own description of V7."),
    caps=[
        ("Text-to-video",
         f"POST {D.EP['text']} with model set to v7. Send prompt, duration, quality and aspect_ratio, and describe the picture, the camera and the sound in the prompt."),
        ("Image-to-video",
         "Upload an image to get an img_id, then submit with it to animate a still image. The prompt is optional and the aspect ratio follows the input image. Uploads are free."),
        ("Reference-to-video",
         f"The fusion endpoint takes up to {REFS['images']} reference images, {REFS['videos']} reference videos and {REFS['audios']} reference audio clips. "
         "Send at least one type, name each file with ref_name, and refer to it in the prompt as @ref_name."),
        (f"{DUR_LO}–{DUR_HI} second clips",
         f"duration is a whole number of seconds from {DUR_LO} to {DUR_HI}, so one request can cover a long continuous piece with no stitching."),
        ("480p to 2K", "quality can be 480p, 720p, 1080p or 2k (lowercase k), and each tier has its own per-second price."),
        ("Native audio", "Set generate_audio_switch to true to get a video with sound. Sound costs the same as silent video."),
        ("0.1-second timing hints",
         "As PixVerse describes it, you can put time markers such as [0.5s] in the prompt, down to 0.1 seconds, to line up transitions, actions, dialogue, music and effects on one timeline. "
         "The markers are instructions in the prompt and do not guarantee frame-exact results. Request fields follow the API reference."),
        (f"{len(D.V7['aspect_ratios'])} aspect ratios",
         f"{ASPECTS_EN}. Required for text-to-video. Reference-to-video with reference images or videos also accepts auto."),
        ("Asynchronous tasks",
         "A submission returns a video_id. Poll the result endpoint, and the task is done when status is 1 and url is reachable. 7 means content moderation failed and 8 means generation failed."),
    ],
    use_h2="Use cases",
    uses=[
        ("Long-form and continuous storytelling",
         f"Up to {DUR_HI} seconds in one clip suits stories, trailers and explainers that need a full arc in a single generation, with no stitching between segments."),
        ("Ads and product videos",
         "Pin the product and people with reference images, add reference video and audio, and pay per second. Test at 480p, then render the final at 1080p or 2K."),
        ("Multilingual voiceover",
         "Native audio is generated together with the picture, and the official samples include a French product presentation. Have a native speaker check pronunciation, lip movement and meaning before you publish."),
        ("Music videos and rhythm-driven clips",
         "Use 0.1-second timing hints to place movement and camera work on the beat. The official sample is a dance music video."),
    ],
    price_h2="PixVerse V7 API pricing (per second)",
    billing=[("Per second", "Output seconds × price per second"),
             ("With a reference video", "Reference video seconds (rounded up in total) also count"),
             ("Not charged", "Reference images, reference audio and uploads"),
             ("Full refund on failure", "A failed task is refunded"),
             ("Unlimited concurrency", "Submit several tasks at once"),
             ("One balance", "One key for 300+ models")],
    price_tables=price_tables_en,
    note="Prices are in USD, with or without sound, and are the lowest listed in the model catalog. The model catalog has the live price.",
    cost_h2="Cost examples",
    costs=COSTS_EN,
    catalog="View in the model catalog",
    qs_h2="PixVerse V7 API quickstart",
    steps=["Sign up for AnyAIGC, create an API key and set it in the ANYAIGC_API_KEY environment variable",
           f"POST {D.EP['text']} with model set to v7, and read Resp.video_id from the response",
           f"GET {D.EP['result']} every 3–5 seconds. The task is done when Resp.status is 1 and Resp.url is reachable"],
    qs_note=(f"Set model in the request body to {REQ}. The AnyAIGC model name is {MODEL}. Text-to-video requires prompt, duration, quality and aspect_ratio. "
             "A non-zero ErrCode means the request failed, and HTTP 200 does not mean success. A Resp.status of 7 means content moderation failed and 8 means generation failed. "
             "The first and last frame, extend and multi-segment transition endpoints do not support v7 and return 400. "
             "Image-to-video and reference-to-video need uploads first, and you should use the same API key to upload and to generate. "
             "Response fields and status values follow the API reference."),
    doc_links=[("Text-to-video docs", D.docs_url("text", "en")), ("Image-to-video docs", D.docs_url("image", "en")),
               ("Reference-to-video docs", D.docs_url("fusion", "en")), ("Task query docs", D.docs_url("result", "en")),
               ("Image upload docs", D.docs_url("upload_image", "en")), ("Media upload docs", D.docs_url("upload_media", "en"))],
    code_tabs=[("cURL: text-to-video and query the result", CURL_EN), ("Python: submit and poll", PYTHON_EN),
               ("Image-to-video: upload the image first, then submit", I2V_EN),
               ("Reference-to-video: images, videos and audio as references", FUSION_EN)],
    ent_h2="PixVerse V7 API for teams and enterprises",
    ent_p="A clear process for procurement, finance and engineering teams.",
    ent=E["ent"], pay_label=E["pay_label"], pay=E["pay"], sales=E["sales"], trial=E["trial"],
    trust_h2=E["trust_h2"], trust=TRUST_EN, trust_cta=E["trust_cta"],
    fam_h2="PixVerse models",
    fam_p="V7 supports 3–60 second clips, 2K and reference-to-video. V3.5–V6 cover first and last frames, extend and multi-subject. Pick the version and capability you need.",
    fam_kicker="PIXVERSE MODELS", fam_items=D.FAMILY_EN,
    faq_h2="PixVerse V7 API FAQ", faq=FAQ_EN,
    final_h2="Start using the PixVerse V7 API", final_p="Sign up and get 5M trial tokens.",
    links=[("All model guides", "/en/models/"), ("PixVerse API (V3.5–V6, first and last frames, extend)", GEN_URL_EN),
           ("Model catalog", D.PRICING), ("API docs", D.docs_url("text", "en")), ("Video generation API comparison", "/en/video-api")],
    nav=E["nav"], foot_brand=E["foot_brand"],
    foot=[(E["foot_groups"][0], [("Models", "/en/models/"), ("Model catalog", D.PRICING), ("Console", D.CONSOLE)]),
          (E["foot_groups"][1], [("API docs ↗", D.docs_url("text", "en")), ("Official PixVerse V7 page ↗", D.V7_SOURCE), ("Contact us", D.SUPPORT)]),
          (E["foot_groups"][2], [("Privacy", "/en/privacy"), ("Terms", "/en/terms")])],
    legal=E["legal"],
    crumbs=["Home", "Models", "PixVerse V7"],
    offers=offers_en, brand_alt="AnyAIGC PixVerse V7 API",
    extra_sections=EXTRA_EN, hero_art=HERO_ART,
)
assert len(TE["title"].replace("&", "&amp;")) <= 65, len(TE["title"])
assert 120 <= len(TE["desc"]) <= 160, len(TE["desc"])
assert set(TE) == set(T), set(TE) ^ set(T)


def finish(html, t, gen_url, gen_link_text):
    """渲染器输出之后的两处补丁：H1 旁的 NEW 角标；FAQ 可见回答里的指向通用页链接（JSON-LD 保持纯文本）。"""
    # H1 旁的 NEW 角标（渲染器会转义 h1 文案，所以在这里补）
    old_h1 = f"<h1>{R.h(t['h1'])}</h1>"
    assert html.count(old_h1) == 1, "H1 应出现一次"
    html = html.replace(old_h1, f'<h1>{R.h(t["h1"])} <span class="pv7-new">NEW</span></h1>')
    # FAQ 里指向通用页的简答带链接：渲染器会转义答案文本，所以只在可见回答里换成 <a>，JSON-LD 保持纯文本
    for _, a in t["faq"]:
        if gen_link_text in a:
            old = '<div class="pv-answer"><p>' + R.h(a) + "</p>"
            assert html.count(old) == 1, "带链接的回答在页面里应出现一次"
            html = html.replace(old, old.replace(R.h(gen_link_text), f'<a href="{gen_url}">{R.h(gen_link_text)}</a>'))
    return html


def build_zh():
    html = R.page("zh", T, slug=SLUG, crumb_mid=[("首页", "/"), ("模型专题", "/zh/models/")],
                  pair=EN_READY, css_extra=["pixverse-v7.css"])
    return finish(html, T, GEN_URL, GEN_LINK_TEXT)


def build_en():
    html = R.page("en", TE, slug=SLUG, crumb_mid=[("Home", "/en/"), ("Models", "/en/models/")],
                  pair=EN_READY, css_extra=["pixverse-v7.css"])
    return finish(html, TE, GEN_URL_EN, GEN_LINK_TEXT_EN)


def main():
    outs = [("zh", build_zh())]
    if EN_READY:
        outs.append(("en", build_en()))
    for lang, html in outs:
        out = ROOT / lang / "models" / f"{SLUG}.html"
        out.write_text(html, encoding="utf-8", newline="\n")
        print(f"写入 {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
