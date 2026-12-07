# 企业接入页翻译简报（ja / ko / es / de）

## 这是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型，OpenAI 协议兼容）的「企业接入」单页 `/<lang>/enterprise`。读者是想给团队或公司采购大模型 API 的采购、财务和研发负责人。页面结构：首屏（要点、网关示意图、信任条）、核心能力、模型矩阵、统一接入对比、4 步接入加代码示例、企业接入、企业场景（22 张卡片、6 个行业标签）、信任与保障、FAQ、结尾 CTA、页脚。

文案文件：`scripts/enterprise_copy/en.json` 是源文，译成 `scripts/enterprise_copy/<lang>.json`。**结构必须和 en.json 完全一致**：同样的键、同样的数组长度、同样的顺序。只翻译字符串的值，键名一个字都不改。

en.json 里没有这几个键，你的文件里也不要加：`ent_cards`、`ent_h2`、`ent_sub`、`ent_btn1`、`ent_btn2`、`trust_cta`，另有一个本页没有的键 `cc_key`（迁移页才有）。企业接入卡片、支付方式、信任与保障版块、5 条固定 FAQ 由生成器取自已翻译好的 `scripts/switch_copy/std.json`，不要翻译、不要补。`faq` 只有本页自己的 6 条问题，照译。

## 不翻译、原样复制的内容
下面这些值必须与英文**完全相同**（检查脚本会报 ERROR）：
- `html_lang` 按下表填；
- `nav[i][1]`（锚点）、`mmore_links[i][1]`、`foot_cols[i][1][j][1]`（链接）；
- `why[i][0]`、`why[i][1]`（图标名和色类）；
- `steps[i][0]`（`STEP 01` 这类序号）、`steps[i][4]`（链接）；
- `tabs[i][0]`、`scenes.tabs[i][0]`（标签 id）；
- `scenes.data.<行业>[j].icon`（图标名）；
- `code`（示例代码，含 `⟦…⟧` 标记和 `@@HELLO@@`）、`code_title`。

其余原样保留的内容：
- `<code>…</code>` 里的内容一个字符都不能改（`model`、`base_url`、`https://anyaigc.ai/v1`、`Authorization: Bearer`、`sk-`、`/v1/messages`、`/v1/responses`）。
- 占位符 `{lang}` `{support}` `{reg}` `{console}` `{pricing}` `{docs}` `{privacy}` `{terms}` 原样保留，数量和英文一致。HTML 标签（`<b>`、`<a href="…">`）和属性原样保留，只翻译标签之间的文字；`\"` 转义原样保留。
- 厂商和型号名、技术词：AnyAIGC、OpenAI、Anthropic、Claude、GPT-6、OpenRouter、OpenAI SDK、Base URL、Python、RAG、Text2SQL、BI、SOP、CI、Agent、Chat Completions、Responses API、function calling（日韩西德按各语言习惯，但不要改写成别的概念）、WeChat Pay、Alipay、USDT。
- `gv.t`（`AnyAIGC · Enterprise gateway`）要保留 AnyAIGC 字样，后半句翻译。
- 数字：300+、5M、$1。「300+」：日语「300以上」、韩语「300개 이상」、西语「más de 300」、德语「über 300」。「5M free tokens」：日语「500万トークン」、韩语「500만 토큰」、西语「5 millones de tokens」、德语「5 Mio. Tokens」。价格和小数一律用小数点。
- `stats[i][0]` 和 `stats[i][1]`（大字数字和后缀，如 `300` `+`、`$1` ` min`、`5M`）可以按语言习惯改写（如 5M 写成「500万」），但不要丢空格语义；`stats[i][2]` 必须翻译。

| lang | html_lang |
| :--- | :--- |
| ja | ja |
| ko | ko |
| es | es |
| de | de |

## 特殊键
- `hello`：代码示例里发给模型的问候语，会被放进字符串。译成该语言最自然的一句简短问候（日语「こんにちは」、韩语「안녕하세요」、西语「Hola」、德语「Hallo」），不能含引号、反斜杠、换行。
- `title`、`desc` 有长度限制（见下）。title 要含 AnyAIGC；desc 要提到「在控制台自助开具发票」（ja「請求書」、ko「인보이스」、es「factura」、de「Rechnung」）。标题、h1、desc、keywords 里要有当地开发者和采购会搜的词（企業向け AI API / 기업용 AI API / API de IA para empresas / KI-API für Unternehmen 这一类），不要写「中转」类说法。
- `h1_a`、`h1_b`：标题的两行，`h1_b` 会渲染成渐变高亮；每行日韩 ≤ 14 个字，西德 ≤ 28 个字符。`h1_b` 英文开头有空格，是为了和 `h1_a` 连读，译文是否保留空格按该语言排版习惯（日韩不需要空格）。`hero_h2_a` / `hero_h2_b`、`models_h2a` / `models_h2b` 同理，两段拼起来要通顺。
- `og.*`：分享图上的文字，不是网页文字。`og.kicker` 一个短词；`og.title` 两行，每行日韩宽度 ≤ 32（约 16 个字）、西德 ≤ 32 个字符；`og.tags` 4 项，每项日韩宽度 ≤ 16（约 8 个字）、西德 ≤ 22 个字符；`og.sub` 日韩宽度 ≤ 46、西德 ≤ 64 个字符。
- `og_alt`：分享图的替代文字，一句话，含 AnyAIGC。
- `crumb_here` 与导航的「企业接入」同义，`hero_tag`、`ent_tag`、`trust_tag` 是小标签，要短。
- `skip`、`nav_aria`、`menu_*`、`mtabs_aria`、`stabs_aria` 是无障碍和菜单文字，翻译。

## 企业场景（scenes）：本页新增的内容
`scenes` 的 22 张卡片（`t` 标题、`d` 说明、`h` 一句亮点）和 6 个行业标签（精选方案、金融、电商零售、内容传媒、软件研发、智能制造）是本页新增的内容，**不是逐词翻译**。请按当地开发者和企业采购读到的说法来写，像当地一家 API 服务商写的行业方案：
- 行业标签用当地常用的行业名（例：日语「金融」「EC・小売」「メディア・コンテンツ」「ソフトウェア開発」「製造」；其他语言自行选定后全文统一）。
- 卡片标题用当地企业里实际会叫的场景名，例如 Customer support 在日语用「カスタマーサポート」、西语用「Atención al cliente」、德语用「Kundenservice」，不要生硬照字面译。
- 每张卡片 `d` 是一两句话的说明，`h` 是一句亮点，句式在各语言里自然即可，不必保持英文的名词堆叠。
- 只写英文源文已有的事实，不添加客户案例、数字、效果承诺。
- 英文里的 legal documents（金融场景「合规审查辅助」）译成「法律文書 / 법률 문서 / documentos legales / Rechtsdokumente」这类说法。**不要**写成「契約書、계약서、contrato、Vertrag」，这些词会被检查脚本的禁用词拦住（本站不写签订合同）。
- 「全天响应」「all-day replies」说的是机器人的行为，可以照译，但不要写成 AnyAIGC 客服 24/7。
- 本页没有 `cc_key` 这个键。

## 口径（必须遵守）
- 只写英文源文已有的事实、数字和功能。不添加承诺、数字、功能，不添加「我们没有 / 不支持」。
- 不出现：增值税、专票、对公转账、签订合同、SLA、可用性承诺、令牌分组、国内直连、中国大陆、bank transfer、VAT。
- 发票只写「在控制台自助开具发票，按实际充值金额开具」。
- 不写 24/7 / 全天候 / 年中無休 一类的 AnyAIGC 客服承诺。FAQ 里的客服渠道（WeChat、QQ、Telegram）照英文译，不加在线时间。
- 不评价竞品、不做优劣对比。OpenRouter 只在迁移指南链接处出现，照英文译。
- 支付方式只有 WeChat Pay、Alipay、USDT、信用卡（クレジットカード / 신용카드 / tarjeta de crédito / Kreditkarte）。

## 固定译法
先用 `grep` 在 `{lang}/models/claude.html`、`{lang}/index.html`、`{lang}/switch/openrouter.html` 和 `scripts/switch_copy/<lang>.json`、`scripts/home_copy/<lang>.json` 里查已有译法，再用。下表是已确认的写法，全文统一：

| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| Model Guides | モデルガイド | 모델 가이드 | Guías de modelos | Modellguides |
| Model Catalog（指向 pricing 的链接） | モデル一覧 | 모델 카탈로그 | Catálogo（长句里「catálogo de modelos」） | Katalog（长句里「Modellkatalog」） |
| API Docs | APIドキュメント | API 문서 | Documentación de la API（导航里「Docs de API」） | API-Doku |
| Contact support | サポートに問い合わせる | 고객 지원 | Contacta con soporte | Support kontaktieren |
| Privacy Policy | プライバシーポリシー | 개인정보 처리방침 | Política de privacidad | Datenschutzerklärung |
| Terms of Service | 利用規約 | 이용약관 | Términos del servicio | Nutzungsbedingungen |
| Enterprise / for teams（导航、小标签） | 法人向け | 기업용 | Empresas | Unternehmen |
| Quick start | クイックスタート | 빠른 시작 | Inicio rápido | Schnellstart |
| Log in | ログイン | 로그인 | Iniciar sesión | Anmelden |
| Get API key | APIキーを取得 | API 키 받기 | Obtener clave de API | API-Schlüssel holen |
| Start with a free account | 無料アカウントで始める | 무료 계정으로 시작 | Empieza con una cuenta gratuita | Mit kostenlosem Konto starten |
| Talk to sales / Contact support（本页按钮） | 営業に問い合わせる | 영업팀 문의 | Hablar con ventas | Vertrieb kontaktieren |
| Self-service invoices | 請求書を自分で発行 | 인보이스 직접 발급 | Facturas en consola | Rechnungen im Konto |
| Payment methods | お支払い方法 | 결제 수단 | Métodos de pago | Zahlungsmethoden |
| API key | APIキー | API 키 | clave de API | API-Schlüssel |
| tokens | トークン | 토큰 | tokens | Tokens |
| model ID | モデルID | 모델 ID | ID de modelo | Modell-ID |
| console | コンソール | 콘솔 | consola | Konsole |
| top up | チャージ | 충전 | recargar saldo | Guthaben aufladen |
| quota（API key 的额度上限） | 上限額 / 利用上限（以已有页面为准） | 한도（以已有页面为准） | límite de gasto（以已有页面为准） | Limit（以已有页面为准） |
| FAQ | よくある質問 | 자주 묻는 질문 | Preguntas frecuentes | FAQ |
| Copy / Copied | コピー / コピーしました | 복사 / 복사됨 | Copiar / Copiado | Kopieren / Kopiert |
| Skip to content | コンテンツへスキップ | 본문으로 건너뛰기 | Saltar al contenido principal | Zum Hauptinhalt springen |
| Main navigation | メインナビゲーション | 주요 내비게이션 | Navegación principal | Hauptnavigation |
| Home | ホーム | 홈 | Inicio | Startseite |
| Migrate from OpenRouter | 迁移页导航里的写法为准（grep `{lang}/switch/openrouter.html`） | 同左 | 同左 | 同左 |

本页新出现的词（Features、Model matrix、One integration、Use cases、Enterprise gateway、Itemized billing、Official model channels、Refundable balance、Procurement 等）：先在上面五个文件里 grep，已有就用已有的；没有就按当地开发者文档的写法定，全文统一，并在最后的 notes 里写明。

## 长度
- title：日韩显示宽度 ≤ 64（汉字、假名、韩文按 2 计），西德字符数 ≤ 65。
- desc：日韩宽度 60–240，西德字符数 120–160。
- `nav[i][0]`：日韩宽度 ≤ 20，西德 ≤ 22 个字符；`foot_cols[i][0]` 同；手机顶栏很窄，越短越好。
- `login`、`get_key`、`reg_try`、`contact`、`banner_btn` 是按钮，不超过 20 个字符（日韩宽度不超过 24）。
- og 文字见「特殊键」。

## 风格
- 像当地开发者和采购读得懂的技术文档，不是逐词直译。日语敬体（です・ます）；韩语 합니다体（祈使 「~하세요」）；西语统一用 tú 或无人称；德语统一用 Sie。
- 同一概念全文只用一个词。短标签和按钮要短。
- 中文页的「对公转账」「增值税」「合同」在英文源文里已经没有了，译文里也不会出现；如果觉得句子里「少了点什么」，不要补回去。
- JSON 里的双引号要转义成 `\"`；译文里不要出现未转义的英文引号；日语用「」，韩语用 '' 或「」均可，西德用 «» 或不加引号。
