# Seedance 2.6 flash 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的 **Seedance 2.6 flash** 专题页（`doubao-seedance-2-6-flash`）。Seedance 2.6 flash 是字节跳动豆包团队 Seedance 2.6 系列里「速度更快、价格更低」的型号（模型 ID `doubao-seedance-2-6-flash-261215`）。这一批同时包含 Seedance 概览页和其他 Seedance 页里新增的 flash 句子（同系列型号列表、价格行）。

- 源文是**英文页**（已改成海外口径），不是中文页。
- 同系列 Seedance 2.6 / 2.5 / 2.5 flash / 2.0 / Fast / mini 页已有 ja / ko / es / de 译文，记忆库里的大量句子已经命中。**用词必须和它们一致**：先读 `drafts/i18n/seedance26/out/<lang>-all.json`（2.6 页，同样的句式很多）、`drafts/i18n/doubao-seedance-2-5-flash/<lang>.json` 和 `scripts/video_hub_copy/<lang>.json` 里已有 Seedance 的译文。
- 2.6 flash 与 2.6 的差别（FAQ 和对比句里反复出现，译法要前后一致）：flash 提供 480p / 720p / 1080p、**不支持 4K**；2.6 提供 720p / 1080p / 4K、**不提供 480p**。flash 参考素材上限 10 张图片、5 段视频、5 段音频；2.6 是 30 张、10 段、10 段。两者都不支持样片模式（draft mode）。
- 页面有「规格」版块：几条事实来自火山方舟官方文档，数字、语言数、24 小时保存期原样保留。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、ByteDance、Doubao、Seedance、Seedance 2.6 flash、Seedance 2.6、Seedance 2.5、Volcengine、Volcengine Ark。**`flash` 保持小写原样，不翻译。**
- 模型 ID 与接口：`doubao-seedance-2-6-flash-261215`、`doubao-seedance-2-6`、`POST /api/v3/contents/generations/tasks`。
- 参数名和取值：`content[]`、`model`、`resolution`、`480p`、`720p`、`1080p`、`4K`、`duration`、`-1`、`generate_audio`、`ratio`、`adaptive`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`、`21:9`。
- 所有代码块、URL、数字、价格（`$2.975`、`$6.188` 等）、`H.265 / HEVC`、`10-bit`、`8-bit`。
- 货币保持 USD / `$`；小数一律用小数点（`2.975`），西语、德语也不用逗号。
- 11 种语言的名单（Chinese, English, Spanish, Indonesian, Malay, Thai, Arabic, Portuguese, Vietnamese, Japanese and Korean）要译成对应语言里的语言名，数量 11 不能变，顺序保持。
- `meta:keywords` 里的中文词（「企业」「发票」）要换成目标语言里当地开发者会搜的词，格式照 `doubao-seedance-2-6` 页现有 keywords（见 `<lang>/models/doubao-seedance-2-6.html` 的 `<meta name="keywords">`），把「2.6」换成「2.6 flash」。

## 口径（用户 2026-11-17 确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」；不写增值税、专票、对公转账、签合同、中国大陆可访问、国内直连、海外信用卡。
- 保留微信支付、支付宝、USDT、信用卡（韩语写 WeChat Pay、Alipay）；保留「专属客服与技术对接」。
- 英文源里没有的承诺、数字、功能，一个都不要加；也不要为了凑长度扩写。
- **并发**：2.6 flash 页没有写并发。译文里不要自己加「并发不限」。其他 Seedance 页里有「Unlimited concurrency」「high-frequency workloads」的句子，译法照已有译文。
- 不写「最强、第一、旗舰领先」这类绝对化说法；英文源写 faster / lower-priced 的地方照译，不要加强成「最快」「最便宜」。
- 不写令牌分组、SLA。

## 术语（先沿用同系列已有译文，没有时用下表）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| reference video | 参照動画 | 참조 비디오 | vídeo de referencia | Referenzvideo |
| reference image | 参照画像 | 참조 이미지 | imagen de referencia | Referenzbild |
| video editing / extension | 動画の編集・延長 | 영상 편집·연장 | edición y extensión de vídeo | Videobearbeitung und -verlängerung |
| draft mode | ドラフトモード | 초안 모드 | modo borrador | Entwurfsmodus |
| video with sound | 音声付き動画 | 소리 포함 영상 | vídeo con sonido | Video mit Ton |
| tier | 解像度ティア | 해상도 구간 | nivel de resolución | Auflösungsstufe |
| async task | 非同期タスク | 비동기 작업 | tarea asíncrona | asynchrone Aufgabe |

## 语气
- 日语：敬体（です・ます）；数字与英文之间不加空格；APIキー（不带空格）；英文没有 about / ~ 的地方不要加「約」。
- 韩语：합니다体技术文档语气；敬体统一「~하세요」，疑问句统一「~입니까/합니까」。
- 西语（通用）：专业、无人称或统一 tú；请求统一 petición；vídeo 带重音。
- 德语（通用）：统一 Sie；复合词连写；Anfrage 全文统一；按钮和短标签不超过 28 个字符。
- 译文要像当地开发者文档，不是英文的逐词对应。

## 容易出错的地方
1. FAQ 的问题和答案在页面里出现两次（可见 `<details>` 和 JSON-LD `FAQPage`），两处译文必须一致。
2. `title` 不超过 65 个字符（HTML 转义后计；ja / ko 按显示宽度 ≤ 64），meta description 120–160 字符（ja / ko 可更短，60–240）；title 里的 `&amp;` 照原样保留。
3. 分享图 `og:image:alt`、`twitter:*`、`alt`、`aria-label` 都要翻译。
4. 「Seedance 2.6 flash has no 4K tier. The 480p, 720p and 1080p rates differ」要保留两个事实：没有 4K、三档单价各不相同；不要写成优惠或促销，也不要写「分辨率越高越贵」之类英文里没有的话。
5. 「Volcengine Ark positions flash as a faster, lower-priced model」是引述官方定位，译成陈述句，不要改成 AnyAIGC 自己的评价。
6. 英文里的 HTML 标签、`<code>`、`<small>`、`<strong>`、`<a href>` 和占位符原样保留，位置和数量与原文一致。
7. 「Choose doubao-seedance-2-6 if you need 4K output or more reference material (30 images, 10 videos and 10 audio clips)」里的链接和 `<code>` 保持，只翻译文字。
8. 价格行如 `$4.256 / 1M tokens, from` 沿用同系列页面里已有的同类句式译法（例如 `$3.451 / 1M tokens, from` 在 2.5 页里的译文），只换数字。
