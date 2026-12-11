# Nano Banana 3 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的 Nano Banana 3 专题页，外加四个旧型号页（总览、2.1、2、Pro）和专题首页里新增的 Nano Banana 3 内容。读者是开发者，要看价格、接口、怎么接入。
- **Nano Banana 3**（`gemini-nano-banana-3`，Google 官方名 Gemini Nano Banana 3，2026-12-08 发布）：只改选中的物体、原生透明背景（RGBA PNG）、图层拆分（一次返回 3 到 6 张整画幅 PNG）、对象分割、分层 SVG、最高 8K 出图。按张计费。
- 源文是**英文页**（已本地化改写，已改成海外口径），不是中文页。
- 页面里有三个首屏视频、两个特性视频和「编辑过程演示」版块：视频文件名、`data-src`、`poster` 原样保留，只翻译 `alt` / `aria-label` / 说明文字。暂停按钮的 `data-pause-label`、`data-play-label` 也要翻译（短，不超过 24 个字符）。

## 先读已经复核过的同类译文，用词必须一致
`scripts/image_hub_copy/<lang>.json` 里 `models["nano-banana-3"]`、`details["nano-banana-3|*"]`、`specs["nano-banana-3"]` 是同一个型号的已复核译文，术语、日期写法、句式照它们来。同系列旧页（nano-banana-2.1 等）的已有译文见记忆库（`drafts/i18n/*/tm-<lang>.json`）。下表是已定的译法：

| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| transparent background | 透明背景 | 투명 배경 | fondo transparente | transparenter Hintergrund |
| alpha channel | alphaチャンネル | alpha 채널 | canal alpha | Alphakanal |
| layer decomposition | レイヤー分割 | 레이어 분리 | separación de capas | Ebenentrennung |
| layers | レイヤー | 레이어 | capas | Ebenen |
| object segmentation | 物体のセグメンテーション | 객체 분할 | segmentación de objetos | Objektsegmentierung |
| upscale | 拡大 | 업스케일 | ampliar | hochskalieren |
| reference images | 参照画像 | 참조 이미지 | imágenes de referencia | Referenzbilder |
| thinking level | 思考レベル | 사고 수준 | nivel de pensamiento | Denkstufe |
| mask / binary mask | マスク / 二値マスク | 마스크 / 이진 마스크 | máscara / máscara binaria | Maske / binäre Maske |
| multi-turn editing | 複数回の編集 | 여러 차례 편집 | edición en varias rondas | mehrere Bearbeitungsrunden |
| grounding with Google Search | Google検索との連携 | Google 검색 연동 | búsqueda de Google como fuente | Anbindung an die Google-Suche |
| per image / from price | 1枚あたり / 最低価格 | 이미지당 / 최저가 | por imagen / precio desde | pro Bild / ab-Preis |

「対象分割 / 객체 분할」等和 image_hub_copy 里已用的词不一致时，**以 image_hub_copy 里的为准**。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、Nano Banana、Nano Banana 2.1 / 2 / Pro / 3、Google、Gemini、Gemini Nano Banana 3、Gemini 3.6 Flash、Gemini 3 Pro Image、Gemini 3.1 Flash Image、SynthID、Google AI Studio、Vertex AI。
- 模型 ID 与接口路径：`gemini-nano-banana-3`、`gemini-nano-banana-2.1`、`gemini-3.1-flash-image`、`gemini-3-pro-image`、`/v1beta/models/...:generateContent`、`/v1/chat/completions`。
- 参数名和取值：`imageConfig.background`、`imageConfig.imageSize`（`1K` `2K` `4K` `8K`，K 大写）、`aspectRatio`、`task`、`SVG_LAYERING`、`thinkingLevel`（`MINIMAL` `MEDIUM` `HIGH` 及小写 minimal / medium / high）、`responseModalities`、`finishReason`（`SAFETY`、`PROHIBITED_CONTENT`）、`response_format`、`fileData.fileUri`、`v1beta`。
- 所有代码块（`<pre><code>` 里的东西整体不翻译，页面切分已处理；行内 `<code>` 同理）、URL、环境变量、数字、价格（`$0.0133`）、百分比、分辨率（10880×6120）、宽高比（16:9、1:8）、日期。
- 货币保持 USD / `$`；小数一律用小数点（`0.0133`），西语、德语也不用逗号。

## 口径（用户 2026-11-17 确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」；不写增值税、专票、对公转账、签合同、service agreement、中国大陆可访问、国内直连、海外信用卡、SLA、可用率、企业专属分组或线路、令牌分组。
- 保留微信支付、支付宝、USDT、信用卡（韩语写 WeChat Pay、Alipay）；保留「专属客服与技术对接」。
- 英文源里没有的承诺、数字、功能，一个都不要加；也不要为了凑长度扩写。
- 「Save 60%」「约 60%」这类百分比保留英文页数字，不换算成「N 折」。
- 并发：页面不写「并发不限」以外的数字，不写 RPM。

## 语气
- 日语：敬体（です・ます）；数字与英文之间不加空格；APIキー（不带空格）；英文没有 about / ~ 的地方不要加「約」。
- 韩语：합니다体技术文档语气；敬体统一「~하세요」，疑问句统一「~입니까/합니까」；list price 译「공식 정가」；「~12%」用「약」。
- 西语（通用）：专业、无人称或统一 tú；Business=Negocios，Enterprise=Empresas；请求统一 petición；vídeo 带重音。
- 德语（通用）：统一 Sie；复合词连写；Anfrage 全文统一；按钮和短标签不超过 28 个字符。
- 译文要像当地开发者文档，不是英文的逐词对应。

## 容易出错的地方
1. FAQ 的问题和答案在页面里出现两次（可见 `<details>` 和 JSON-LD `FAQPage`），两处译文必须一致（流水线按单元回填，译者只要保证同一句话译法一样）。
2. `title` 不超过 65 个字符（HTML 转义后计），meta description 120–160 字符（ja / ko 可更短，60–240）；title 里的 `&amp;` 照原样保留。
3. 分享图 `og:image:alt`、`twitter:*`、`alt`、`aria-label`、`data-pause-label`、`data-play-label` 都要翻译。
4. 「4K / 8K 蒙版编辑返回 400」「SVG_LAYERING 只支持单轮」「透明背景只能 PNG」这些限制，是官方原话的转述，必须保留，不能淡化。
5. 「Google recommends Nano Banana 3 for new projects」是官方建议，译成「Google は〜を推奨」一类陈述，不要写成 AnyAIGC 自己的承诺或排名。

## 专题首页「按能力比较模型」那一块：沿用线上已有译文
待译条目里有一批只出现在专题首页（`pages` 为 1）的句子：Compare models by capability、Not sure which model to use?…、Video generation API、Image generation API、LLM API、各类模型名列表、Multi-reference、Image to image、Reasoning、Compare capabilities→ 等。这些在线上的 `<lang>/models/index.html` 里**已经有译文**（只是没进记忆库）。**必须原样沿用线上译文，不要重新翻译**：用 Grep 在 `<lang>/models/index.html` 的 `id="guides-title"` 附近找到对应位置，逐字照抄（含标点、箭头和 `<span>` 标签）。
注意「Image generation API」那一行的模型名列表，英文源是 `GPT Image · Nano Banana · Seedream · Qwen Image · Midjourney`，线上德语页多了 Grok Imagine，以英文源为准，只翻译需要翻译的词，产品名原样。
