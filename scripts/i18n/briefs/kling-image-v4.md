# Kling Image 4.0 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型）的 Kling Image 4.0 专题页。Kling Image 4.0 是快手可灵（Kuaishou Kling）的图像生成模型，AnyAIGC 上的模型名 `kling-image-v4`，API 2026-11-17 上线。读者是开发者，要看价格、接口、怎么接入。
- 功能：文生图、图生图、最多 10 个参考（`@id` 引用）、图片组（series 模式，2–10 张或 auto）、原生 2K/4K/8K 档位、单张图最多 2,000 个字符的文字渲染、电商详情页长图和网页设计长图、异步任务（轮询查询或回调）。
- 源文是**英文页** `en/models/kling-image-v4.html`（已本地化，已是海外口径），不是中文页。英文文案出自 `scripts/kling_image_v4_en.py`，8 组官方示例的标题、说明、图注在 `drafts/kling-image-v4/en-examples.json`。示例图片文件名和 `src` 原样保留，只译 `alt`、图注、标题、说明。

## 先读已复核的同类译文，用词必须一致
`{ja,ko,es,de}/models/kling-image-3.0.html`（同厂商图片页）、`kling-video-v4-flash.html`、`nano-banana-3.html`，以及 `scripts/image_hub_copy/<lang>.json` 的 `caps`（能力名）。记忆库在 `drafts/i18n/*/tm-<lang>.json`。下表每项都对过这些来源，`*` 是此前没有译法、本批新定的。冲突时的优先级：image_hub_copy 的能力名 > 同厂商兄弟页 > 各页多数写法。image_hub 的列标题缩写（es「Proporción」「Resolución máx.」）不算术语。

| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| image generation | 画像生成 | 이미지 생성 | generación de imágenes | Bildgenerierung |
| text-to-image | テキストから画像 | 텍스트→이미지 | de texto a imagen | Text-zu-Bild |
| image-to-image | 画像から画像 | 이미지→이미지 | de imagen a imagen | Bild-zu-Bild |
| reference image | 参照画像 | 참조 이미지 | imagen de referencia | Referenzbild |
| multiple references | 複数参照 | 다중 참조 | multirreferencia | Mehrfachreferenz |
| subject（可复用元素） | 被写体 | 피사체 | sujeto | Motiv |
| image set | 画像セット | 이미지 세트 | conjunto de imágenes | Bildserie |
| series / single mode * | シリーズモード / シングルモード | 시리즈 모드 / 싱글 모드 | modo serie / modo individual | Serienmodus / Einzelmodus |
| single image（一张图） | 1枚の画像 | 이미지 1장 | una sola imagen | Einzelbild |
| native 8K | ネイティブ8K | 네이티브 8K | 8K nativo | Natives 8K |
| resolution tier (2K/4K/8K) | 解像度の段階 | 해상도 단계 | nivel de resolución | Auflösungsstufe |
| aspect ratio | アスペクト比 | 화면 비율 | relación de aspecto | Seitenverhältnis |
| text rendering | 文字レンダリング | 텍스트 렌더링 | texto en imagen | Textdarstellung |
| typography / font | タイポグラフィ / フォント | 타이포그래피 / 폰트 | tipografía | Typografie / Schriftart |
| poster | ポスター | 포스터 | póster | Poster |
| storyboard | ストーリーボード | 스토리보드 | storyboard | Storyboard |
| character sheet | キャラクターシート | 캐릭터 시트 | hoja de personaje | Charakterbogen |
| three-view sheet * | 三面図のキャラクターシート | 3면 캐릭터 시트 | hoja de personaje con tres vistas | Charakterbogen mit drei Ansichten |
| product image set * | ECの商品画像セット | 이커머스 상품 이미지 세트 | conjunto de imágenes de producto | Produktbildserie |
| e-commerce detail page | ECの商品詳細ページ | 이커머스 상세 페이지 | página de detalle de producto | Produktdetailseite |
| web page design * | Webページのデザイン | 웹 페이지 디자인 | diseño de página web | Webseitendesign |
| long image | 長尺画像 | 긴 이미지 | imagen alargada | langes Bild |
| one complete image per call | 1回の呼び出しで完成した1枚を返す | 호출 한 번에 완성된 이미지 1장 반환 | cada llamada devuelve una imagen completa | ein Aufruf liefert ein vollständiges Bild |
| inpainting / mask | インペイント / マスク | 인페인팅 / 마스크 | inpainting / máscara | Inpainting / Maske |
| asynchronous task | 非同期タスク | 비동기 작업 | tarea asíncrona | asynchrone Aufgabe |
| task query / poll | タスク照会 / ポーリング | 작업 조회 / 폴링 | consulta de tareas / sondeo | Aufgabenabfrage / per Polling abfragen |
| callback URL | コールバックURL | 콜백 URL | URL de callback | Callback-URL |
| watermark | 透かし | 워터마크 | marca de agua | Wasserzeichen |
| links expire, download promptly | 有効期限があるため早めにダウンロード | 만료되므로 바로 다운로드 | caducan, descárgalos cuanto antes | laufen ab, zeitnah herunterladen |
| per image（计费） | 1枚あたり | 이미지당 | por imagen | pro Bild |
| reference input（计费） | 参照入力 | 참조 입력 | entradas de referencia * | Referenzeingabe |
| failed requests are not billed | 失敗したリクエストは課金されません | 실패한 요청은 과금되지 않습니다 | las peticiones fallidas no se facturan | fehlgeschlagene Anfragen werden nicht berechnet |
| request / call | リクエスト / 呼び出し | 요청 / 호출 | petición / llamada | Anfrage / Aufruf |
| prompt / original prompt * | プロンプト / 元のプロンプト | 프롬프트 / 원본 프롬프트 | prompt / prompt original | Prompt / Original-Prompt |
| proofread | 校正する | 교정하다 | revisar | korrigieren |
| official example | 公式サンプル | 공식 예시 | ejemplo oficial | offizielles Beispiel |
| scrollable | スクロール可能 | 스크롤 가능 | con desplazamiento | scrollbar |
| concurrency | 同時実行数 | 동시 실행 | concurrencia | Parallelität |
| self-service invoices | 請求書をセルフサービスで発行 | 인보이스 직접 발급 | facturas en autoservicio | Rechnungen im Self-Service |
| trial credit / refund | トライアル枠 / 返金 | 체험 크레딧 / 환불 | crédito de prueba / reembolso | Testguthaben / Erstattung |

**旧页之间不一致、本批已定的：**
- 日语文字渲染：文字描画 5 页、テキスト描画 5 页，平局，用 image_hub 的 文字レンダリング。
- 西语文字渲染：Renderizado de texto 在 15 页和记忆库里，但 image_hub 能力名是 Texto en imagen，按优先级用后者。记忆库回填「Text rendering」会给出旧译，tm-fill 后要查一遍。
- 西语海报：póster（image_hub、Kling Image 3.0 页）与 cartel（24 页，含 nano-banana-3）并存，用 póster。
- 多参考：Kling Image 3.0 页写 複数画像の参照 / 다중 이미지 참조 / referencia multimagen / Mehrbild-Referenz，本批用 image_hub 的，因为 4.0 的参考还包括主体，不只是图。
- 韩语画幅：종횡비 16 页、화면 비율 15 页、가로세로 비율 13 页，用 화면 비율（image_hub 和 kling-video-v4-flash）。记忆库对单独的「Aspect ratio」会回填 종횡비，要改。
- 韩语电商：이커머스（35 页）而不是 전자상거래（6 页）。
- **德语试用额度**：138 个德语页（和记忆库）的 FAQ 写「2 Millionen Tokens」，英文源、其他三种语言和德语信任版块都是 500 万。本批一律写 **5 Millionen**。`batch.py validate` 只查小数，拦不住，tm-fill 后要 grep `2 Millionen`。

## 必须原样保留
- 品牌与产品名：AnyAIGC、Kling、Kling Image 4.0、Kling Image 3.0、Kuaishou（日韩也写拉丁字母）、Creative Studio、Nano Banana。西语名称写「API de Kling Image 4.0」，其余三种写「Kling Image 4.0 API」。
- `kling-image-v4`、`/kling/image-generation/kling-4.0`、`/kling/long-image-generation/kling-4.0`、`/kling/tasks`。
- 参数名和取值：`contents`、`settings`、`result_type`（`single` `series`）、`series_amount`、`auto`、`n`、`resolution`（`1k` `2k` `4k` `8k` 小写）、`aspect_ratio`、`skill`（`ecommerce` `webpage`）、`length`（`short` `medium` `long`）、`refer_image`、`style_refer_image`、`subject_refer_image`、`element`、`options`、`callback_url`、`external_task_id(s)`、`watermark_info`、`watermark_url`、`task_ids`、`data.id`、`data[].outputs[].url`、`status` 的取值（`submitted` `processing` `succeeded` `failed`）、`@id`、`@heroine` `@hero` `@ref_1` `@ref_2` 等。正文里的档位写大写「2K / 4K / 8K」。
- 价格（`$0.0750` `$0.1119` `$0.1868` `$0.00357`，长图 `$0.2797` 到 `$1.026`）、数字、画幅比、`30 MB`、`300 px`、URL、`ANYAIGC_API_KEY`、所有代码块和行内 `<code>`。小数用小数点；千分位 ja/ko 用逗号（2,000），es/de 用句点（2.000）。
- **官方示例提示词**在代码块里，保持英文原样，含字体名（Font: Nova Grid）和示例里的品牌名；只译提示词外面的标题、说明、图注。

## 口径（用户 2026-11-17 确认，非中文页）
- 发票只写「在控制台自助开具，按实际充值金额」。不写增值税、专票、对公转账、合同、SLA 或可用率、中国大陆可访问、令牌分组或分组名称（resolution tier 不在此列）。支付方式只写微信支付、支付宝、USDT、信用卡（韩语用 WeChat Pay、Alipay），保留「专属客服与技术对接」。
- 不写「旗舰」，不写与官方价的折扣对比，不写并发数字。英文源里没有的承诺、数字、功能一个都不要加，也不要扩写。
- 500 万试用 tokens 只出现在标准的信任版块和 FAQ，照记忆库原样用，不要在标题、描述、正文里突出，不要把「免费」当卖点。

## 语气与长度
- 日语：です・ます；数字与英文之间不加空格；APIキー。韩语：합니다体，敬体「~하세요」，疑问「~입니까/합니까」。西语：通用西语，tú，请求统一 petición，vídeo 带重音。德语：统一 Sie，Anfrage 统一，按钮和短标签 ≤ 28 个字符。
- `title`：ja/ko 显示宽度 ≤ 64（汉字假名谚文算 2），es/de ≤ 65 个字符（转义后计）。已核对的参考写法：ja「Kling Image 4.0 API 料金 | ネイティブ8K・画像セット - AnyAIGC」（61），ko「Kling Image 4.0 API 가격 | 네이티브 8K·이미지 세트 - AnyAIGC」（60），es「API de Kling Image 4.0: precio, 8K y conjuntos | AnyAIGC」（56），de「Kling Image 4.0 API Preise | Natives 8K, Bildserien - AnyAIGC」（61）。
- `meta description`：ja/ko 60–240，es/de 120–160 字符。**英文源现在 176 个字符，超过 160**。es/de 不能逐句对应，少列一两个能力，保留起步价和自助开票；英文最好先压到 160 以内。
- 搜索词（放进 keywords，模型名原样；「for business」对应 ja 法人向け，ko 기업용，es para empresas，de für Unternehmen）：
  - ja：Kling Image 4.0 API、Kling 画像生成 API、画像生成 API 料金、画像セット 生成 API、EC商品画像 生成 API
  - ko：Kling Image 4.0 API、Kling 이미지 생성 API、이미지 생성 API 가격、8K 이미지 생성 API、이커머스 상세 페이지 이미지 생성
  - es：API de Kling Image 4.0、API de generación de imágenes、precio API de Kling Image、clave de API de Kling、API de imágenes 8K
  - de：Kling Image 4.0 API、Bildgenerierung API Preise、Kling API-Schlüssel、Bildgenerierung API 8K、Produktbilder per API erzeugen

## 容易出错的地方
1. FAQ 的问题和答案出现两次（可见 `<details>` 和 JSON-LD `FAQPage`），两处译法必须一致。
2. **能力边界不能淡化**：官方接口没有蒙版、局部重绘、对象选择参数；参考图生成是按提示词重新生成，不保证原图像素级无损；文字编辑和图层拆分只在 Kling 的 Creative Studio 应用里，API 不返回可编辑文件。按原意译，不要加「将来会支持」「基本可以」这类缓冲。长图同理：返回一张图，不是切片、不是 HTML、不是可编辑设计文件。
3. **8K 是清晰度档位，不是像素尺寸**：Kling 没公布像素宽高，不要补任何像素数字。
4. 商用写成「以快手可灵（Kuaishou Kling）官方条款为准」，不要写「可以商用」。示例图版权归原权利人；电商详情页里的价格、规格、品牌说法要用户自己核对，这两句都保留。
5. `alt` 按画面描述译，不要加英文没有的评价。前缀「Kling official example: …」译成「Kling 公式サンプル：…」「Kling 공식 예시: …」「Ejemplo oficial de Kling: …」「Offizielles Kling-Beispiel: …」。
6. 图注格式（新定）：「Frame 1 of 9」ja「カット 1 / 9」，ko「컷 1 / 9」，es「Plano 1 de 9」，de「Bild 1 von 9」；「Page 1」ja「ページ1」，ko「1페이지」，es「Página 1」，de「Seite 1」；「Result」「Reference image」「Result (scrollable)」按上表译；「@ref_1 · Male model」只译角色词，`@ref_1 ·` 保留。
7. 文字渲染支持的 7 种语言（简体中文、繁体中文、英语、日语、韩语、西班牙语、葡萄牙语）出自 Kling 发布文章，顺序和范围不改；「生成后校对专有名词、数字、标点、小字」和「不要承诺长段文字零错误」都要保留。
8. 「Failed requests are free / Task queries are free」只按原意译成不计费，不扩写。本页不写与 3.0 的对比句。

## 页面之外还要译的（译者另写 `<lang>-extras.json`，和翻译块放同一目录）
| 键 | 英文源 | 沿用线上写法 |
| :--- | :--- | :--- |
| `fam_sub`（Kling 系列列表副标题） | Native 8K · image sets and long images | 同列表其他条目是名词短语、不加句号（如 ja「ロングテイク、キーフレーム、豊富な参照」）；分隔符「 · 」保留 |
| `card_desc`（Kling 总览页卡片和专题首页卡片共用） | Kling's next-generation image model: native 8K, multi-reference, image sets and e-commerce long images | 句式参考同厂商卡片：ja「Kling 4.0 の軽量動画モデル：…」（全角冒号），ko/es/de 半角冒号 |
| `hub_tags` | ["Image", "Native 8K", "Image sets", "E-commerce long image"] | 第一个标签沿用：ja 画像，ko 이미지，es Imagen，de Bild；其余按上表 |
| `hub_price`（`{p}` 是 `$0.0750`） | from {p} / image | ja「{p} / 枚から」，ko「{p} / 이미지부터」，es「Desde {p} por imagen」，de「ab {p} / Bild」，与线上「$0.2532 / 5秒から」「Desde $0.2532 por 5 segundos」「ab $0.2532 / 5 Sekunden」同款。总览页卡片用「/」写法（es「$0.00169 / imagen」），专题首页卡片 es 用「por imagen」，各沿各的 |
| `og_sub`（分享图副标题，一行） | Kuaishou Kling image model, native 8K and image sets. | 与 3.0 同款，ja「Kuaishou の Kling 画像モデル。2K / 4K をネイティブ出力。」，长度相近 |
| `og_cap`（分享图能力标签，≤ 28 个字符） | Image sets & long images | 3.0 的是「テキスト・画像から画像」「텍스트·이미지→이미지」「De texto y de imagen a imagen」「Text- und Bild-zu-Bild」 |

不用重译：「View guide →」= ja「ガイドを見る →」，ko「가이드 보기 →」，es「Ver guía →」，de「Anleitung ansehen →」；卡片厂商行「Kling · kling-image-v4」；分享图价格句式 `UNIT['image']` 和 `TAG_INV` 在 `scripts/og_kling.py` 里已有四种语言。注意 `og_kling.py` 会给每张图打「Unlimited concurrency」标签（`TAG_CONC`），本页英文源没有并发说法，出图时要去掉，译者不用处理。
