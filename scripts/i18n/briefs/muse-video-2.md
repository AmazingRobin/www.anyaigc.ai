# Muse Video 2.0 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的 **Muse Video 2.0** 专题页（`muse-video-2-0`）。Muse Video 2.0 是 Meta 超级智能实验室（Meta Superintelligence Labs）2026 年 12 月发布的视频生成与编辑模型，官方文档写作 Muse Video 2，API 型号是 `muse-video-2.0`。同系列还有 Muse Video（1.0）和 Muse Image，页面里会链接它们。

- 源文是**英文页**（已本地化改写，已改成海外口径），不是中文页。
- 同系列的 Muse Video 1.0 页已经有 ja / ko / es / de 译文（记忆库里的大量句子会直接命中）。**用词必须和它一致**：native audio（原生音频）、first-frame image-to-video、unlimited concurrency 等照已有译文。先读 `scripts/video_hub_copy/<lang>.json` 里 `models["muse-video"]`、`details["muse-video|*"]` 和 `drafts/i18n/muse-video/out/<lang>-all.json`。
- 页面有一个「官方示例：编辑与改写」版块：三条对比图视频，每条下面有一段**官方英文提示词摘录**（`<p class="mv-prompt" lang="en">` 里的文字）。这段英文是 Meta 官方原文节选，**一个字都不要翻译、不要改写**，连同 `@Video1`、`Image 1` 这类标记原样保留。只翻译它上面的标签「Official prompt (excerpt)」。

## 先读已经复核过的同类译文，用词必须一致
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| reference image | 参照画像 | 참조 이미지 | imagen de referencia | Referenzbild |
| reference video | 参照動画 | 참조 비디오 | vídeo de referencia | Referenzvideo |
| reference audio | 参照音声 | 참조 오디오 | audio de referencia | Referenzaudio |
| video continuation / continue | 動画の続きを生成 / 続きを作る | 영상 이어서 생성 | continuación de vídeo / continuar | Videofortsetzung / fortsetzen |
| restyle | スタイルを変更 | 스타일 변환 | cambiar el estilo | Stil ändern |
| first and last frame | 最初と最後のフレーム | 첫 프레임과 마지막 프레임 | primer y último fotograma | erstes und letztes Bild |
| storyboard | 絵コンテ | 스토리보드 | storyboard | Storyboard |
| claymation | クレイアニメ | 클레이메이션 | animación en plastilina | Knetanimation |
| previs (3D previsualization) | プリビズ（3D プレビジュアライゼーション） | 프리비즈(3D 사전 시각화) | previsualización 3D | 3D-Previsualisierung |
| native audio / sound | ネイティブ音声 / 音声付き | 네이티브 오디오 / 소리 포함 | audio nativo / con sonido | nativer Ton / mit Ton |
| list price | 定価（Meta の定価） | 공식 정가 | precio de lista | Listenpreis |
| per second | 1 秒あたり | 초당 | por segundo | pro Sekunde |
| concurrency | 同時実行 | 동시 요청 | concurrencia | Parallelität |

和上面已有译文冲突时，**以 `video_hub_copy/<lang>.json` 和 muse-video 1.0 页的已复核译文为准**。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、Meta、Meta Superintelligence Labs、Muse、Muse Video、Muse Video 2、Muse Video 2.0、Muse Image、Seedance、Kling。
- 模型 ID 与接口：`muse-video-2.0`、`POST /v1/videos`、`GET /v1/videos/{id}`。
- 参数名、取值和错误码：`seconds`、`size`、`input_reference`、`reference_videos`、`resolution`、`720p`、`1280x720`、`720x1280`、`queued`、`in_progress`、`completed`、`failed`、`video_generation_failed`、`video_rejected`。
- 所有代码块、URL、环境变量 `ANYAIGC_API_KEY`、数字、价格（`$0.0412`）、百分比（`48%`）、官方提示词摘录（见上）。
- 货币保持 USD / `$`；小数一律用小数点（`0.0412`），西语、德语也不用逗号。

## 口径（用户 2026-11-17 确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」；不写增值税、专票、对公转账、签合同、service agreement、中国大陆可访问、国内直连、海外信用卡。
- 保留微信支付、支付宝、USDT、信用卡（韩语写 WeChat Pay、Alipay）；保留「专属客服与技术对接」。
- 英文源里没有的承诺、数字、功能，一个都不要加；也不要为了凑长度扩写。
- 「48% below list / Save 48%」这类百分比保留英文页数字，**不要换算成「N 折」**。
- 并发：页面只写「并发不限」，不写 RPM；不要提 Meta 官方的限流。
- 不写「最强、第一」；不写令牌分组；不写 SLA。

## 语气
- 日语：敬体（です・ます）；数字与英文之间不加空格；APIキー（不带空格）；英文没有 about / ~ 的地方不要加「約」。
- 韩语：합니다体技术文档语气；敬体统一「~하세요」，疑问句统一「~입니까/합니까」；list price 译「공식 정가」。
- 西语（通用）：专业、无人称或统一 tú；Business=Negocios；请求统一 petición；vídeo 带重音。
- 德语（通用）：统一 Sie；复合词连写；Anfrage 全文统一；按钮和短标签不超过 28 个字符。
- 译文要像当地开发者文档，不是英文的逐词对应。

## 容易出错的地方
1. FAQ 的问题和答案在页面里出现两次（可见 `<details>` 和 JSON-LD `FAQPage`），两处译文必须一致。
2. `title` 不超过 65 个字符（HTML 转义后计；ja / ko 按显示宽度 ≤ 64），meta description 120–160 字符（ja / ko 可更短，60–240）；title 里的 `&amp;` 照原样保留。
3. 分享图 `og:image:alt`、`twitter:*`、`alt`、`aria-label` 都要翻译。
4. 对比图说明里「Top = … Bottom = …」要保留「上半是原视频、下半是结果」的意思；示例说明里的画面描述按字面译，不要加原文没有的细节。
5. 「Meta writes it as Muse Video 2」是官方写法，译成陈述句，不要写成 AnyAIGC 自己的命名。
6. 「Both models are available on AnyAIGC」这类句子不要引入价格对比或「更便宜」。
