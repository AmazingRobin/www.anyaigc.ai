# Jev 系列翻译简报：jev、jev-1.13.0、jev-1.14.0、jev-1.16.0（ja / ko / es / de）

## 这批是什么
AnyAIGC（API 聚合平台）的 Jev 系列专题页，源文是英文页。Jev 是 TypeSafe AI 的 System One 决策模型：不生成文字，对开发者写下的问题返回带校准概率的类型化答案（noul 是非概率、choice 选项、score 打分、box 图片定位）。读者是开发者，要看价格、接口、怎么接入。这一批相对上一版（2026-10 的 jev-1.13.0 / jev-1.14.0 译文）的变化：

- 新增 **jev-1.16.0**：TypeSafe 的第一个 LTSafe（长期支持）模型，24 个月生命周期，2026-12-16 发布。
- jev-1.14.0、jev-1.13.0 价格改为 $0.0353；jev-1.16.0 是 $0.0176（TypeSafe 官方限时优惠，至 2026-12-31 UTC）。
- 三个版本的规格口径统一：默认每请求 64k / 每问题 32k，加长上下文请求头后 262k；三个版本都支持图片输入（需请求头，实验性）；Box 需要 1.14 及以上。旧译文里的 256k、「1.13 只支持文本」已经不对，不要沿用。
- 翻译记忆库已经命中大部分未改动的句子；你拿到的只是新增或改写的句子。已有译文的用词（见各语言 out/*-all.json 里同系列译文）必须延续。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、TypeSafe、TypeSafe AI、Jev、System One、LTSafe、WeChat Pay、Alipay、USDT
- 型号与代号：jev-1.16.0、jev-1.14.0、jev-1.13.0
- 请求头与字段名：`TypeSafe-Danger-Zone-Long-Context: true`、`TypeSafe-Danger-Zone-Images: true`、model、state、questions、assets、instructions、criteria、noul、choice、score、box、confidence、usage、top / bottom / left / right
- 接口路径、URL、代码、JSON、环境变量；价格、日期、百分比、数字一个都不能改；货币保持 USD / $
- 规格写法：64k、32k、262k、16 MiB、280–1568 px

## 价格与数字（所有语言一致，不要重新计算）
- jev-1.16.0 输入 $0.0176 / 100 万 Token，输出免费；TypeSafe 官方限时优惠，至 2026-12-31（UTC）；之后以模型广场实时价格为准。
- jev-1.14.0、jev-1.13.0 输入 $0.0353 / 100 万 Token，输出免费。
- 成本示例：1.16 为 $5.28 / $35.20 / $0.88；1.14 与 1.13 为 $10.59 / $70.60 / $1.765。
- 价格和小数一律用小数点（0.0176），德语、西语也不用逗号。千分位按各语言习惯，但不能产生 0,0176 这类写法。
- 页面不写折扣数字。原文没有折扣百分比的地方不要加「约」「％オフ」。

## 已确认的口径与译法（四种语言都要遵守）
- **韩语**：微信支付、支付宝写英文原名 WeChat Pay、Alipay。敬体统一「~하세요」，疑问句统一「~입니까/합니까」。list price 译「공식 정가」。「300+」译「300개 이상」。
- **西语**：Business 译 Negocios，Enterprise 译 Empresas。请求统一 petición（不用 solicitud）。「300+ models」写「más de 300 modelos」。billion 写「mil millones」。
- **日语**：APIキー（不带空格）。英文没有 about / ~ 的地方不要加「約」。自助开票写「請求書をセルフサービスで発行」。「コンテキスト長262k」写法与已有译文一致。
- **德语**：统一用 Sie；复合词连写；Anfrage（请求）全文统一；按钮和短标签不超过 28 个字符。billion 写「Milliarden」。
- 不写 SLA、可用率、企业专属线路；不写中国大陆访问、海外信用卡；不写增值税、对公转账、签合同。发票只写“在控制台自助开具”。原文没有的承诺不要添加。
- 原文里如果还有中文（例如 meta keywords 的「企业」「发票」），译成当地开发者会搜的词（法人向け / 기업용 / para empresas / für Unternehmen；請求書 / 인보이스 / factura / Rechnung），不要保留中文。

## 本批新增术语（全文只用一个词，用词在各语言内自行统一）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| LTSafe (long-term support) | LTSafe（長期サポート） | LTSafe(장기 지원) | LTSafe (soporte a largo plazo) | LTSafe (Langzeitsupport) |
| guaranteed lifespan of 24 months | 24か月の提供期間を保証 | 24개월 제공 기간 보장 | vida útil garantizada de 24 meses | garantierte Laufzeit von 24 Monaten |
| at least 12 months' notice before retirement | 提供終了の12か月以上前に通知 | 종료 최소 12개월 전 공지 | aviso con al menos 12 meses de antelación antes de retirarlo | mindestens 12 Monate Vorankündigung vor der Einstellung |
| pin the model version | モデルバージョンを固定する | 모델 버전을 고정하다 | fijar la versión del modelo | die Modellversion festschreiben |
| launch promotion (TypeSafe's) | TypeSafe のリリース記念価格 | TypeSafe 출시 기념 가격 | promoción de lanzamiento de TypeSafe | Einführungsaktion von TypeSafe |
| through Dec 31, 2026 (UTC) | 2026年12月31日（UTC）まで | 2026년 12월 31일(UTC)까지 | hasta el 31 de diciembre de 2026 (UTC) | bis 31. Dezember 2026 (UTC) |
| live price on the model catalog | モデル一覧のリアルタイム価格 | 모델 카탈로그의 실시간 가격 | precio en tiempo real del catálogo de modelos | Live-Preis im Modellkatalog |
| long context (opt-in header) | 長いコンテキスト（ヘッダーで有効化） | 긴 컨텍스트(헤더로 활성화) | contexto largo (se activa con una cabecera) | langer Kontext (per Header aktivierbar) |
| experimental / Danger Zone | 実験的機能 | 실험적 기능 | función experimental | experimentelle Funktion |
| not recommended for production | 本番利用は推奨されていません | 프로덕션 사용은 권장되지 않습니다 | no se recomienda para producción | für den Produktivbetrieb nicht empfohlen |
| calibrated probabilities | キャリブレーション済みの確率 | 보정된 확률 | probabilidades calibradas | kalibrierte Wahrscheinlichkeiten |
| typed answers / decisions | 型付きの回答 / 判断 | 타입 지정 응답 / 결정 | respuestas / decisiones tipadas | typisierte Antworten / Entscheidungen |
| bounding box | バウンディングボックス | 바운딩 박스 | cuadro delimitador | Bounding Box |
| instruction hierarchy | 指示の優先順位 | 지시 계층 | jerarquía de instrucciones | Anweisungshierarchie |
| prompt injection | プロンプトインジェクション | 프롬프트 인젝션 | inyección de prompts | Prompt-Injection |
| jaggedness / uneven performance | 性能のばらつき | 성능 편차 | rendimiento irregular | uneinheitliche Leistung |
| per 1M tokens | 100万トークンあたり | 100만 토큰당 | por millón de tokens | pro 1 Mio. Tokens |
| free output | 出力は無料 | 출력 무료 | salida gratuita | Ausgabe kostenlos |
| unlimited concurrency | 同時実行数の上限なし | 동시 실행 제한 없음 | concurrencia sin límite | unbegrenzte Parallelität |
| model catalog | モデル一覧 | 모델 카탈로그 | catálogo de modelos | Modellkatalog |
| top up | チャージ | 충전 | recargar saldo | Guthaben aufladen |

## 风格
- 开发者文档语气：直接、具体、短句。不要营销腔，不要原文没有的夸张词。
- TypeSafe 对模型改进的描述（核对数字、指令层级、长上下文追踪、语境理解、视觉）原文都是「TypeSafe says / according to TypeSafe」口吻，译文保持「据 TypeSafe 称」的归属，不要变成 AnyAIGC 自己的断言。
- LTSafe 生命周期是 TypeSafe 对模型的承诺，不是 AnyAIGC 的 SLA，译文不要写成「保证可用率」「服务等级」。
- 标题和描述里要有当地开发者会搜的词：日语「Jev API 料金」「jev-1.16.0」；韩语「Jev API 가격」；西语「API de Jev precio」；德语「Jev API Preise」。
- <title> 显示宽度 ≤ 64（日韩汉字假名谚文各算 2）或 ≤ 65 字符（西德）；meta description 日韩 60–240 宽度、西德 120–160 字符，并提到发票（自助开票）。
- 按钮和短标签要短：德语按钮不要超过 28 个字符（手机 390px 宽度下太长会撑宽页面）。
