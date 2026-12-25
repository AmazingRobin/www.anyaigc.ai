# PixVerse 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的两个 **PixVerse** 视频模型专题页：

- `pixverse-video`：PixVerse API 通用页。请求体 `model` 取 `v3.5` 到 `v6`，文生视频、图生视频、首尾帧、多主体（图片参考）、延长；V6 起按秒计费，V5.5 及更早按次计费；约比 PixVerse 官方 API 定价低 5%（英文写 `Save 5%`、`about 5% below official rates`）。
- `pixverse-video-v7`：PixVerse V7 专页。请求体 `model` 取 `v7`，3–60 秒、最高 2K，文生、图生、参考生视频（图 ≤30、视频 ≤5、音频 ≤5），可带原生音频，按秒计费；**这一页不写任何折扣，也不要翻译出折扣、「更便宜」之类的意思**。

- 源文是**英文页**（已本地化改写，已改成海外口径），不是中文页。
- 同类视频专题页（Kling、Vidu、Muse、Seedance、HappyHorse）已有 ja / ko / es / de 译文，记忆库里的大量句子会直接命中。**用词必须和它们一致**：先读 `drafts/i18n/muse-video-2/out/<lang>-all.json`、`drafts/i18n/kling-video-v45/out/<lang>-all.json`。
- 页面里有一个 V7 与 V6 的对比表、4 个官方示例视频的说明（视频地址不翻译，说明文字翻译）、FAQ（每条在可见 `<details>` 和 JSON-LD `FAQPage` 里各出现一次，两处译文必须一致）。

## 术语表（和已复核的视频页保持一致，冲突时以已复核译文为准）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| text-to-video | テキストから動画 | 텍스트로 비디오 생성 | texto a vídeo | Text-zu-Video |
| image-to-video | 画像から動画 | 이미지로 비디오 생성 | imagen a vídeo | Bild-zu-Video |
| reference-to-video | 参照から動画 | 참조→비디오 | vídeo a partir de referencias | Video aus Referenzen |
| first and last frame | 最初と最後のフレーム | 첫 프레임과 마지막 프레임 | primer y último fotograma | erstes und letztes Bild |
| extend / video extension | 動画の延長 | 비디오 연장 | ampliar / extensión de vídeo | Video verlängern / Verlängerung |
| multi-subject reference | 複数被写体の参照 | 다중 피사체 참조 | referencia de varios sujetos | Mehrfach-Motivreferenz |
| reference image / video / audio | 参照画像 / 参照動画 / 参照音声 | 참조 이미지 / 참조 비디오 / 참조 오디오 | imagen / vídeo / audio de referencia | Referenzbild / Referenzvideo / Referenzaudio |
| native audio | ネイティブ音声 | 네이티브 오디오 | audio nativo | nativer Ton |
| with sound / without sound | 音声あり / 音声なし | 소리 포함 / 소리 없음 | con sonido / sin sonido | mit Ton / ohne Ton |
| per second / per call | 1 秒あたり / 1 回あたり | 초당 / 회당 | por segundo / por llamada | pro Sekunde / pro Aufruf |
| official rates / list price | 公式料金（公式の定価） | 공식 정가 | tarifas oficiales | offizielle Preise |
| unlimited concurrency | 同時実行数の制限なし | 동시 요청 제한 없음 | concurrencia ilimitada | unbegrenzte Parallelität |
| timestamp cues (0.1 s) | タイムスタンプ指示（0.1 秒刻み） | 타임스탬프 지시(0.1초 단위) | indicaciones de tiempo (0.1 s) | Zeitmarken (0.1 s) |
| polling | ポーリング | 폴링 | sondeo (polling) | Polling |
| self-service invoices | コンソールでの請求書セルフ発行 | 콘솔에서 인보이스 직접 발행 | facturas autoservicio en la consola | Rechnungen selbst in der Konsole erstellen |

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、PixVerse、PixVerse V7、V3.5、V4、V4.5、V5、V5.5、V6、V7。
- 模型 ID 与接口：`pixverse-video`、`pixverse-video-v7`、`POST /openapi/v2/video/text/generate`、`img/generate`、`transition/generate`、`fusion/generate`、`extend/generate`、`GET /openapi/v2/video/result/{video_id}`。
- 参数名与取值：`model`、`prompt`、`duration`、`quality`、`aspect_ratio`、`generate_audio_switch`、`img_id`、`first_frame_img`、`last_frame_img`、`ref_name`、`image_references`、`video_references`、`audio_references`、`ErrCode`、`Resp.video_id`、`Resp.status`、`Resp.url`、`v7`、`480p`、`720p`、`1080p`、`2k`、`360p`、`540p`、`400`。
- 所有代码块、URL、环境变量 `ANYAIGC_API_KEY`、数字、价格（`$0.0211`、`$0.0479` 等）、百分比（`5%`）、示例提示词。
- 货币保持 USD / `$`；**小数一律用小数点**（`0.0479`），西语、德语也不用逗号。

## 口径（用户确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」；不写增值税、专票、对公转账、签合同、service agreement、中国大陆可访问、国内直连、海外信用卡。
- 保留 WeChat Pay、Alipay、USDT、信用卡；保留「专属客服与技术对接」。
- 英文源里没有的承诺、数字、功能，一个都不要加；也不要为了凑长度扩写。
- 「Save 5%」「about 5% below official rates」这类百分比保留英文页的数字，**不要换算成「N 折」**。V7 页没有这类句子，也不要新增。
- 并发：页面写「并发不限」，不写 RPM。
- 不写「最强、第一、最快」；不写令牌分组；不写 SLA；不写「官方渠道」「授权」「合作」；不写公司名。
- 商用授权句：「以 PixVerse 官方条款为准」，不要改成别的意思。

## 语气
- 日语：敬体（です・ます）；数字与英文之间不加空格；APIキー（不带空格）；英文没有 about / ~ 的地方不要加「約」。
- 韩语：합니다体技术文档语气；敬体统一「~하세요」，疑问句统一「~입니까/합니까」；list price 译「공식 정가」。
- 西语（通用）：专业、无人称或统一 tú；Business=Negocios；请求统一 petición；vídeo 带重音。
- 德语（通用）：统一 Sie；复合词连写；Anfrage 全文统一；按钮和短标签不超过 28 个字符。
- 译文要像当地开发者文档，不是英文的逐词对应。

## 容易出错的地方
1. FAQ 的问题和答案在页面里出现两次（可见 `<details>` 和 JSON-LD），两处译文必须一致。
2. `title` 不超过 65 个字符（HTML 转义后计；ja / ko 按显示宽度 ≤ 64），meta description 120–160 字符（ja / ko 可更短，60–240）；title 里的 `&amp;` 照原样保留。V7 页的 title 里是 `PixVerse V7 API`，不要同时写成「PixVerse API」。
3. `og:image:alt`、`twitter:*`、`alt`、`aria-label` 都要翻译。
4. V7 对比表里 V6 一列写「有声比无声贵」、V7 一列写「有声无声同价」，不要译反。
5. 「首尾帧、延长、多段转场传 v7 会返回 400」要保留，且链接到通用页 `pixverse-video` 的说明不能丢。
6. 示例视频说明里的画面描述（60 秒连续场景、0.1 秒时间提示舞蹈 MV、纽约街头滑板跟拍、法语围巾讲解）按字面译，不要加原文没有的细节；「官方展示」不要译成「AnyAIGC 生成」。
7. 英文页里没有「PixVerse 公司 / 开放范围 / Preview」的任何说法，译文也不能出现。

## 2026-12-25 译后核对得出的统一口径（复核者按这一节统一，与已复核页面一致）
- 韩语：video 一律「비디오」（不用「영상」），与 muse2、kling-video-v45、seedance26 一致；reference-to-video 写「참조→비디오」。
- 德语：first and last frame 在已复核页面里「erstes und letztes Frame」「erstes und letztes Bild」各出现 2 次、没有统一。本批统一写「erstes und letztes Frame」（PixVerse 的接口字段名也是 frame）；single shot 统一「Einzelaufnahme」，不要「Einzel-Shot」，multi-shot 保留「Multi-Shot」。
- 西语：polling 统一「sondeo」，首次出现可写「sondeo (polling)」，其后只写「sondeo」；「5 %」百分号前加空格；single shot 统一「plano único」。
- 日语：「Save 5%」写「5%オフ」，「about 5% below official rates」写「公式料金より約5%低価格」；两处意思都是「比官方价低约 5%」，不要换算成「N 折」，不要写成「5% 割引キャンペーン」。
- 四种语言：链接 /en/models/pixverse-video-v7 保持原样，渲染时会改成各语言自己的路径。
- 四种语言：V7 页（`pixverse-video-v7`）任何单元都不能出现「折扣、便宜、比官方低、Save、5%」。只有通用页（`pixverse-video`）有 5%。
