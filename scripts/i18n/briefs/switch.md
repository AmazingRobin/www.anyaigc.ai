# 迁移页翻译简报（ja / ko / es / de）

## 这是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型，OpenAI 协议兼容）的「从 OpenRouter 迁移」指南页。读者是正在用 OpenRouter、想换到 AnyAIGC 的开发者和团队。页面结构：三步迁移、Base URL 对照表、改前改后代码、模型名对照表、迁移后可用的能力、企业接入、信任与保障、FAQ。

文案文件：`scripts/switch_copy/en.json` 是源文，译成 `scripts/switch_copy/<lang>.json`。**结构必须和 en.json 完全一致**：同样的键、同样的数组长度、同样的顺序。只翻译字符串的值，键名一个字都不改。企业接入、信任与保障、支付方式、五条固定 FAQ 不在这个文件里（由生成器取自已复核的模型页），不要翻译、不要添加。

## 不翻译、原样复制的内容
- `html_lang` 按下表填；`brand_aria`、`login` 之外的键都要翻译；`nav[*][1]`、`related[*][1]`、`foot_links[*][1]` 是链接，原样保留。
- `cases[*].id` 原样；`cases[*].title` 里的产品名和技术词（OpenAI SDK、Anthropic SDK、Python、cURL、Claude Code、settings.json）原样，括号里的说明翻译。
- `steps[*][0]`（序号）、`url_rows` 的第 3、4 项（URL）、`url_head` 的第 3、4 项（OpenRouter、AnyAIGC）、`models_head`（OpenRouter model ID 的写法按固定译法表，AnyAIGC 同）。
- `<code>…</code>` 里的内容一个字符都不能改（域名、路径、环境变量、模型名、`vendor/`）。`{pricing}` `{reg}` `{docs}` `{support}` `{lang}` `{home}` `{privacy}` `{terms}` 占位符原样保留。`&lt;Key&gt;` 这类实体原样保留。HTML 标签和属性原样保留，只翻译标签之间的文字。
- 品牌与技术词：AnyAIGC、OpenRouter、OpenAI、Anthropic、Claude、Claude Code、Gemini、GPT、OpenAI SDK、Anthropic SDK、Base URL、Chat Completions、Responses API、Messages、stream、cache_control、model、sk-。
- 数字：300+、5M、2026-12-04、USD。「300+」按各语言习惯写：日语「300以上」、韩语「300개 이상」、西语「más de 300」、德语「über 300」。「5M free tokens」：日语「500万トークン」、韩语「500만 토큰」、西语「5 millones de tokens」、德语「5 Mio. Tokens」。

| lang | html_lang |
| :--- | :--- |
| ja | ja |
| ko | ko |
| es | es |
| de | de |

## 特殊键
- `hello`：代码示例里发给模型的问候语，会被放进字符串。译成该语言最自然的一句简短问候（日语「こんにちは」、韩语「안녕하세요」、西语「Hola」、德语「Hallo」），不能含引号、反斜杠、换行。
- `cc_key`：Claude Code 配置里「改前」的 Key 占位，英文是 `<your OpenRouter key>`。译成该语言的「<你的 OpenRouter 密钥>」写法，尖括号保留，OpenRouter 保留，不能含引号、反斜杠。
- `title`、`desc` 有长度限制（见下），title 要同时含 OpenRouter 和 AnyAIGC，h1 要含 OpenRouter。标题、h1、desc 里要有当地开发者会搜的词（OpenRouter の代替 / 대안 / alternativa a OpenRouter / OpenRouter-Alternative 等），不要写「中转」类说法。
- `og.*`：分享图上的文字，不是网页文字。`og.title` 两行都要短（每行日韩 ≤ 16 个字、西德 ≤ 28 个字符），`og.tags` 每项日韩 ≤ 10 个字、西德 ≤ 22 个字符，`og.sub` 日韩 ≤ 30 个字、西德 ≤ 60 个字符。

## 固定译法（与已复核的模型页和首页一致）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| Model Guides | モデルガイド | 모델 가이드 | Guías de modelos | Modellguides |
| API Docs | APIドキュメント | API 문서 | Documentación de la API | API-Doku |
| Contact support | サポートに問い合わせる | 고객 지원 | Contacta con soporte | Support kontaktieren |
| Privacy Policy | プライバシーポリシー | 개인정보 처리방침 | Política de privacidad | Datenschutzerklärung |
| Terms of Service | 利用規約 | 이용약관 | Términos del servicio | Nutzungsbedingungen |
| Model Catalog | 以对应语言 `{lang}/models/claude.html` 里指向 pricing 的链接文字为准（先 grep 再用，全文统一） | 同左 | 同左 | 同左 |
| API key | APIキー | API 키 | clave de API | API-Schlüssel |

其他名词（token、console、top up、quota、balance、streaming、prompt caching、concurrency）以对应语言的 `{lang}/models/claude.html` 和 `{lang}/index.html` 里已有的写法为准，不要另造。

## 口径（必须遵守）
- 只写英文源文已有的事实、数字和功能。不添加承诺、数字、功能，不添加「我们没有 / 不支持」。
- 不出现：增值税、专票、对公转账、签订合同、SLA、可用性承诺、令牌分组、国内直连、中国大陆。
- 发票只在固定部分出现，本文件里的 `tags[3]`（Self-service invoices）对应「在控制台自助开具发票」。
- 与 OpenRouter 的关系：本页对照的 OpenRouter 写法取自它的官方文档，AnyAIGC 是独立服务商，与 OpenRouter 没有隶属关系。不评价 OpenRouter，不做优劣对比。

## 长度
- title：日韩宽度 ≤ 64（汉字、假名、韩文按 2 计），西德字符数 ≤ 65。
- desc：日韩宽度 60–240，西德字符数 120–160。
- `nav[*][0]` 每项日韩宽度 ≤ 20，西德 ≤ 18 个字符（手机顶栏很窄）；`foot_links[*][0]` 宽度 ≤ 28。

## 风格
- 像当地开发者写的技术文档，不是逐词直译。日语敬体（です・ます）；韩语 합니다体（疑问句 「~입니까」，祈使 「~하세요」）；西语统一用 tú 或无人称；德语统一用 Sie。
- 同一概念全文只用一个词。短标签（`carry[*][0]`、`tags`、按钮）要短。
- 小数点一律用点（不用小数逗号）；JSON 里的双引号要转义成 `\"`，译文里不要出现未转义的英文引号。
