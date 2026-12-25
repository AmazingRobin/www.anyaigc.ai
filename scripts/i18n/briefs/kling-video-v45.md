# Kling Video 4.5 Preview 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的 Kling Video 4.5 Preview 专题页。这是 Kling AI（快手可灵）2026-12-14 发布的视频生成模型**预览版**，AnyAIGC 上的模型名 `kling-video-v4.5-preview`。读者是开发者，要看价格、接口、怎么接入。
- 功能：文生视频、图生视频（首帧，可加尾帧）、单次 3–45 秒、480p 样片先验证再生成 1080p 正片、音画同出、数十种语言的对白、按秒计费。
- 源文是**英文页** `en/models/kling-video-v4.5.html`（已本地化，已是海外口径），不是中文页。英文文案出自 `scripts/kling_video_v45_en.py`。

## 先读已复核的同类译文，用词必须一致
`{ja,ko,es,de}/models/kling-video-v4-flash.html`、`kling-video-v4.html`、`kling-image-v4.html`（同厂商）和 `seedance-2-6` 系列（样片/草稿用词）。记忆库在 `drafts/i18n/*/tm-<lang>.json`，`tm-fill` 会自动命中同厂商的大部分句子。冲突时：同厂商兄弟页 > Seedance 页 > 各页多数写法。

| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| text-to-video | テキストから動画 | 텍스트→비디오 | de texto a vídeo | Text-zu-Video |
| image-to-video | 画像から動画 | 이미지→비디오 | de imagen a vídeo | Bild-zu-Video |
| draft（480p） | ドラフト | 초안 | borrador | Entwurf |
| draft mode | ドラフトモード | 초안 모드 | modo borrador | Entwurfsmodus |
| final（1080p）/ final render | 本番動画 | 최종 영상 | versión final | finale Version |
| draft to final | ドラフトから本番動画へ | 초안에서 최종 영상으로 | de borrador a versión final | vom Entwurf zur finalen Version |
| first frame / last frame | 最初のフレーム / 最後のフレーム | 첫 프레임 / 마지막 프레임 | primer fotograma / último fotograma | erstes Frame / letztes Frame |
| native audio | ネイティブ音声 | 네이티브 오디오 | audio nativo | natives Audio |
| multilingual dialogue | 多言語の会話音声 | 다국어 대사 | diálogo multilingüe | mehrsprachige Dialoge |
| accent | アクセント | 억양 | acento | Akzent |
| aspect ratio | アスペクト比 | 화면 비율 | relación de aspecto | Seitenverhältnis |
| resolution | 解像度 | 해상도 | resolución | Auflösung |
| per second（计费） | 1秒あたり | 초당 | por segundo | pro Sekunde |
| asynchronous task | 非同期タスク | 비동기 작업 | tarea asíncrona | asynchrone Aufgabe |
| task query / poll | タスク照会 / ポーリング | 작업 조회 / 폴링 | consulta de tareas / sondeo | Aufgabenabfrage / per Polling abfragen |
| callback URL | コールバックURL | 콜백 URL | URL de callback | Callback-URL |
| preview（版本） | プレビュー版 | 프리뷰 | versión preliminar | Vorschauversion |
| reference image / video | 参照画像 / 参照動画 | 참조 이미지 / 참조 비디오 | imagen / vídeo de referencia | Referenzbild / Referenzvideo |
| subject | 被写体 | 피사체 | sujeto | Motiv |
| voice | 音声 | 음성 | voz | Stimme |
| omni reference | オムニ参照 | 옴니 레퍼런스 | referencia omni | Omni-Referenz |
| camera / shot | カメラ / ショット | 카메라 / 샷 | cámara / plano | Kamera / Einstellung |
| self-service invoices | 請求書をセルフサービスで発行 | 인보이스 직접 발급 | facturas en autoservicio | Rechnungen im Self-Service |
| trial credit / refund | トライアル枠 / 返金 | 체험 크레딧 / 환불 | crédito de prueba / reembolso | Testguthaben / Erstattung |
| request / call | リクエスト / 呼び出し | 요청 / 호출 | petición / llamada | Anfrage / Aufruf |

视频用词沿用 kling-video-v4-flash 页：ja 動画、ko 비디오、es vídeo（带重音）、de Video。

## 必须原样保留
- 品牌与产品名：AnyAIGC、Kling、Kling Video 4.5 Preview、Kling Video V4、Kling 4.5 Preview（官方叫法，在引用官方页面时出现）、Kuaishou、Kling AI。西语名称写「API de Kling Video 4.5 Preview」，其余三种写「Kling Video 4.5 Preview API」。
- `kling-video-v4.5-preview`、`kling-4.5-preview`、`/kling/v1/videos/text2video`、`/image2video`、`/draft2video`、`ANYAIGC_API_KEY`。
- 参数名和取值：`model_name`、`prompt`、`duration`、`resolution`（`480p` `1080p`）、`aspect_ratio`、`image`、`image_tail`、`draft_id`、`task_id`、`task_status`（`submitted` `processing` `succeed` `failed`）、`task_result`、`mode`、`dynamic_range`、`sound`、`multi_shot`、`camera_control`、`voice_list`、`element_list`、`video_list`、`callback_url`、`400`。
- 价格（`$0.0785` `$0.2927`、成本示例 `$0.3925` `$1.856` `$2.927`）、数字、画幅比、`2500`、`10 MB`、`300 px`、URL、所有代码块和行内 `<code>`。小数用小数点；千分位 ja/ko 用逗号，es/de 用句点。
- 代码块里的注释和示例提示词：英文原样保留（英文页的代码示例是英文）。
- 官方语言名单（Chinese, English, … Filipino (Tagalog)）：翻成各语言的语言名，顺序不变，一个不增不减。

## 口径（用户 2026-11-17 确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」。不写增值税、专票、对公转账、合同、SLA、可用率、中国大陆可访问、令牌分组或分组名称。支付方式只写微信支付、支付宝、USDT、信用卡（韩语用 WeChat Pay、Alipay），保留「专属客服与技术对接」。
- 不写与官方价的折扣对比，不写并发数字。英文源里没有的承诺、数字、功能一个都不要加，也不要扩写。
- 500 万试用 tokens 只出现在标准的信任版块和 FAQ，照记忆库原样用，不要在标题、描述、正文里突出，不要把「免费」当卖点。

## 容易出错的地方
1. FAQ 的问题和答案出现两次（可见 `<details>` 和 JSON-LD `FAQPage`），两处译法必须一致。
2. **预览版**：「Preview」是官方叫法，标题、H1、模型名里保留；正文说它是预览版，官方说正式版仍在迭代，参数和能力以官方和接口文档为准。不要写成「正式版」「最新」。
3. **能力边界不能淡化**：4.5 Preview 没有参考图、参考视频、主体、音色、全能参考、多关键帧，没有 720p、4K、HDR；这些写在「没有的能力」段落和 FAQ 里，按原意译，不要加「将来会支持」「基本可以」这类缓冲，也不要补任何没有的能力。
4. **音频**：官方介绍对白、音乐、音效随画面同出，支持「数十种语言」（dozens of languages）。**不要出现数字 26 或 18**。AnyAIGC 接口里 `sound` 参数不可用，传 `sound=on` 返回 400，声音和台词写在提示词里——这句如实译，不要改成「支持声音开关」。
5. **「面向所有创作者开放体验」**是官方发布说明里的话，只能译成「发布说明写明…」，不要译成 API 对所有人开放。
6. **样片和正片是两次独立提交，各自计费**；样片有有效期，过期后不能再生成正片；英文源没有写具体天数，译文也不要写。
7. 商用写成「以 Kling 官方条款为准」，不要写「可以商用」。示例视频版权归原权利人。
8. 首屏示例视频的说明是「官方功能页的示例视频」，不要译成「由 4.5 生成」。
9. **德语试用额度**一律写「5 Millionen」，不是 2 Millionen（旧德语页有这个错误）。`batch.py validate` 拦不住，tm-fill 后要 grep `2 Millionen`。
10. 视频能力页和其他 Kling 页的链接文字、`<code>` 保持，只翻译文字。

## 语气与长度
- 日语：です・ます；数字与英文之间不加空格；APIキー。韩语：합니다体，敬体「~하세요」，疑问「~입니까/합니까」。西语：通用西语，tú，请求统一 petición，vídeo 带重音。德语：统一 Sie，Anfrage 统一，按钮和短标签 ≤ 28 个字符。
- `title`：ja/ko 显示宽度 ≤ 64（汉字假名谚文算 2），es/de ≤ 65 个字符（转义后计）。英文源 `Kling Video 4.5 Preview API Pricing | From $0.0785/s - AnyAIGC`；各语言写法参照 kling-video-v4-flash 页（ja「… API 料金 | …」，ko「… API 가격 | …」，es「Precio de la API de …」，de「… API Preise | …」）。
- `meta description`：ja/ko 60–240，es/de 120–160 字符。英文源 158 字符；es/de 不能逐句对应，少列一两个能力，保留起步价和自助开票。
- 搜索词（放进 keywords，模型名原样；「for business」对应 ja 法人向け，ko 기업용，es para empresas，de für Unternehmen）：
  - ja：Kling Video 4.5 Preview API、Kling 4.5 API、Kling 動画生成 API、Kling 4.5 API 料金、ドラフトモード 動画生成
  - ko：Kling Video 4.5 Preview API、Kling 4.5 API、Kling 비디오 생성 API、Kling 4.5 API 가격、초안 모드 비디오 생성
  - es：API de Kling Video 4.5 Preview、API de Kling 4.5、API de generación de vídeo、precio API de Kling 4.5、clave de API de Kling
  - de：Kling Video 4.5 Preview API、Kling 4.5 API、Videogenerierung API Preise、Kling API-Schlüssel、Entwurfsmodus Video

## 页面之外还要译的（译者另写 `drafts/i18n/kling-video-v45/extras-<lang>.json`，和翻译块放同一目录）
| 键 | 英文源 | 沿用线上写法 |
| :--- | :--- | :--- |
| `fam_name` | Kling Video 4.5 Preview | 原样，不译 |
| `fam_sub`（Kling 系列列表副标题） | 英文页 `fam_sub` | 同列表其他条目是名词短语、不加句号；分隔符「 · 」保留 |
| `card_desc`（Kling 总览页卡片和专题首页卡片共用） | 英文页 `hub_desc` | 句式参考同厂商卡片：ja「Kling 4.0 の軽量動画モデル：…」（全角冒号），ko/es/de 半角冒号 |
| `card_tags` | 英文页 `hub_tags` | 第一个标签沿用：ja 動画，ko 비디오，es Vídeo，de Video |
| `card_price`（`{p}` 是 `$0.0785`） | From {p} / second | ja「1秒 {p} から」，ko「초당 {p}부터」，es「Desde {p} / segundo」，de「ab {p} / Sekunde」 |
| `choose_new`（总览页选型句） | Start with Kling Video, Kling 3.0 Turbo, Kling Video V4 or Kling Video 4.5 Preview for video generation; … | 从各语言 `kling.html` 现有的选型句出发，只在 V4 后加 4.5 Preview，其余原样 |
| `og_sub`（分享图副标题，一行） | 3–45 s, native audio, draft to final. | 与英文图同款，长度相近 |
| `og_cap`（分享图能力标签，≤ 28 个字符） | 480p → 1080p | 数字原样 |
| `og_tags`（分享图标签，2–3 个） | Multilingual dialogue, First & last frame | 按上表术语 |
| `og_draft` / `og_final`（分享图卡片小标题） | Draft / Final | 按上表：ドラフト / 本番動画，초안 / 최종 영상，Borrador / Versión final，Entwurf / Finale Version |

不用重译：「View guide →」= ja「ガイドを見る →」，ko「가이드 보기 →」，es「Ver guía →」，de「Anleitung ansehen →」；卡片厂商行「Kling · kling-video-v4.5-preview」；分享图脚本 `scripts/og_kling_video_v45.py` 里的 `FOOT`、`UNIT` 已有四种语言。
