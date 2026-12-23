# Gemini Helium 翻译简报（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台）的 Google 模型专题页 `en/models/gemini-helium.html`（Gemini Helium，模型 ID `gemini-helium`）。读者是开发者，要看价格、接口、怎么接入。这个型号是 Gemini Hydrogen 的后继，面向高吞吐业务、并行子 Agent 和日常编码，上下文 100 万 Token，按 Token 计费，价格约为 Google 官方标准价的 20%（节省约 80%）。翻译记忆库里已有 Gemini 4 Hydrogen / Carbon / Argon / 3.8 Flash 页的已复核译文，同样的句子由记忆库直接回填，这批只翻译新增或改动的句子。

## 这个型号的特别之处（理解上下文用，别扩写）
- 官方名是 **Gemini Helium**，不带「4」。同系列旧型号写 Gemini 4 Hydrogen、Gemini 4 Carbon。FAQ 里有一条专门说明模型 ID 是 `gemini-helium`，不是 `gemini-4-helium`，这句要译清楚。
- 思考级别五档：minimal / low / medium / high（默认）/ xhigh；minimal 是它新增的最低档。这些档位名是接口参数值，**原样保留，不翻译**。
- 视频输入默认自动处理（automatic video processing，参数 `processing` 默认 `auto`）：短视频静态处理，长视频按需分步查看。写成 Google 的说法，不要写成 AnyAIGC 的功能。
- 缓存只有隐式缓存（implicit caching），不支持显式缓存（`cachedContents`）。
- 基准表来自 Google DeepMind 模型卡，包含和 Gemini Hydrogen、GPT-6.1 Terra、Claude Sonnet 5.5 的对比。Terminal-Bench 4.1 一行 Claude Sonnet 5.5 高于 Helium，页面如实写出。**不要写成「全面领先」「最强」**，原文怎么写就怎么译。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、Google、Gemini、Gemini Helium、Gemini Hydrogen、Gemini Neon、Gemini Carbon、Gemini 3.8 Flash、Google DeepMind、Antigravity、Claude Sonnet 5.5、GPT-6.1 Terra
- 基准名：AA Index v5.1、SWE-sweep、mini-SWE、Antigravity CLI、Terminal-Bench 4.1、Agents’ Last Exam v1.1、ALE Claw、AutomationBench v1.5、Pass^5、MKA、Climb WSR、Video-MME-v2、GraphWalks、BFS F1、Terminal-Bench Science 0.1、HLE-Diamond
- 模型 ID 与接口路径：`gemini-helium`、`gemini-4-hydrogen`、`gemini-4-carbon`、`/v1beta/models/gemini-helium:generateContent`、`:streamGenerateContent?alt=sse`、`/v1/chat/completions`；所有参数与字段名：`thinkingLevel`、`thinkingConfig`、`generationConfig`、`contents`、`systemInstruction`、`functionDeclarations`、`cachedContents`、`maxOutputTokens`、`temperature`、`topP`、`topK`、`processing`、`model`、`base_url`、`stream`
- 思考档位值：minimal、low、medium、high、xhigh
- 所有代码、命令、JSON 字段、URL、请求头、环境变量（`ANYAIGC_API_KEY`）；价格、百分比、数字（$0.3016、$1.5080、$0.0151、$1.50、$7.50、$0.075、约 80%、20%、40%、88%、1,048,576、65,536、4,096）一个都不能改；货币保持 USD / $；小数一律用小数点，西语、德语也不用逗号

## 已确认的译法（四种语言都要遵守）
- 不写 SLA、可用率、企业专属线路；不写中国大陆访问、海外信用卡；不写增值税、专票、对公转账、合同。发票只写「在控制台自助开具，按实际充值金额」。原文没有的承诺、数字、功能一律不加。
- 折扣写英文页的百分比（80% off / save about 80%），不换算成「N 折」「N割」。
- **韩语**：합니다体，疑问句「~입니까/합니까」；WeChat Pay、Alipay 写英文名；list price 译「공식 정가」；「300+」译「300개 이상」；「~80%」用「약」。
- **日语**：です・ます体；APIキー（不带空格）；英文原文没有 about / ~ 的地方不加「約」，原文有的才用「約」；「1M context」写「コンテキスト長1M」。
- **西语**：通用西语；请求统一 petición（不用 solicitud）；统一 tú 或无人称，全文一致；**video 不带重音**（Gemini 系列已复核的 Hydrogen、Carbon、3.8 Flash 西语页都写 video，记忆库回填的句子也是这个写法，同一页要一致；其他系列页用 vídeo 不管）；「~80%」译「aproximadamente el 80 %」，不要丢掉「约」；computer use 译「uso del ordenador」或保留英文时前后一致，全文统一。
- **德语**：统一 Sie；复合词连写；Anfrage 全文统一；「~80%」译「rund 80 %」；按钮和短标签 ≤ 28 个字符（手机 390px 宽下太长会把页面撑宽）。

## 术语（与前几批已复核译文一致，全文只用一个词）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| tokens | トークン | 토큰 | tokens | Tokens |
| per 1M tokens | 100万トークンあたり | 100만 토큰당 | por millón de tokens | pro 1 Mio. Tokens |
| context window | コンテキスト長 | 컨텍스트 길이 | ventana de contexto | Kontextfenster |
| API key | APIキー | API 키 | clave de API | API-Schlüssel |
| list price（官方标准价） | 公式の定価 | 공식 정가 | precio de lista | Listenpreis |
| thinking level | 思考レベル | 사고 수준 | nivel de razonamiento (thinking) | Denkstufe (thinking level) |
| thinking tokens | 思考トークン | 사고 토큰 | tokens de razonamiento | Denk-Tokens |
| reasoning | 推論 | 추론 | razonamiento | Reasoning |
| agent / sub-agent | エージェント / サブエージェント | 에이전트 / 서브 에이전트 | agente / subagente | Agent / Sub-Agent |
| tool calling / function calling | ツール呼び出し / 関数呼び出し | 도구 호출 / 함수 호출 | llamada a herramientas / llamada a funciones | Tool-Aufrufe / Funktionsaufrufe |
| structured output | 構造化出力 | 구조화된 출력 | salida estructurada | strukturierte Ausgabe |
| implicit caching / explicit caching | 暗黙的キャッシュ / 明示的キャッシュ | 암시적 캐시 / 명시적 캐시 | caché implícita / caché explícita | implizites Caching / explizites Caching |
| cache hit | キャッシュヒット | 캐시 히트 | acierto de caché | Cache-Treffer |
| concurrency / unlimited | 同時実行数 / 上限なし | 동시 실행 / 제한 없음 | concurrencia / sin límite | Parallelität / unbegrenzt |
| high-volume workloads | 大量処理のワークロード | 대량 처리 워크로드 | cargas de trabajo de alto volumen | Workloads mit hohem Durchsatz |
| latency-sensitive | レイテンシに敏感な | 지연 시간에 민감한 | sensibles a la latencia | latenzkritisch |
| successor (to Hydrogen) | 後継 | 후속 | sucesor | Nachfolger |
| output tokens | 出力トークン | 출력 토큰 | tokens de salida | Output-Tokens |
| long output / long decode | 長い出力 | 긴 출력 | salida larga | lange Ausgabe |
| benchmark | ベンチマーク | 벤치마크 | prueba de rendimiento (benchmark) | Benchmark |
| top up | チャージ | 충전 | recargar saldo | Guthaben aufladen |
| model catalog / marketplace | モデル一覧 | 모델 카탈로그 | catálogo de modelos | Modellkatalog |
| Stable（官方稳定版标注） | 安定版 | 안정 버전 | versión estable | stabile Version |

## 风格
- 开发者文档语气：直接、具体、短句。不要营销腔，不要原文没有的夸张词（「最强」「业界领先」「best-in-class」都不要加）。
- Google 的说法保留「Google says / 官方称」的归属，别把官方说法改写成事实陈述。
- 标题和描述里要有当地开发者会搜的词：日语「Gemini Helium API 料金」、韩语「Gemini Helium API 가격」、西语「API de Gemini Helium precio」、德语「Gemini Helium API Preise」。保留「型号名 + API + 价格 + 折扣」这个核心。
- <title> 显示宽度 ≤ 64（日韩汉字假名谚文各算 2）或 ≤ 65 字符（西德）；meta description 日韩 60–240 宽度、西德 120–160 字符，并提到发票（自助开票）。
- 原文里残留的中文（例如 meta keywords 里的「企业」「发票」）：译成目标语言里当地开发者会搜的词（法人向け / 기업용 / para empresas / für Unternehmen、請求書 / 인보이스 / factura / Rechnung），不要保留中文。

## 日本（ja）
敬体（です・ます）。「トークン」「コンテキスト」已是通用说法，不必再解释。

## 韩国（ko）
합니다体，技术文档语气。价格、计费用「요금」「과금」。

## 西班牙（es）
通用西班牙语，不用西班牙或拉美特有说法。

## 德国（de）
标准德语，用 "Sie"。价格用「Preis」，计费用「Abrechnung」。
