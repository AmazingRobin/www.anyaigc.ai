# 对话大模型 API 能力页翻译简报（en / ja / ko / es / de）

## 这是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型，OpenAI 协议兼容）的「对话大模型 API」能力分类页 `/<lang>/chat-api`。访客是做应用的开发者和产品：他们按需求（工具调用、深度思考、百万上下文、看图、听音频看视频、联网搜索、编程）挑对话模型，对比各厂商最近两代，看官方原价和 AnyAIGC 价，再点「去使用」跳到模型广场。页面结构：首屏（标题、示例代码、数字）→ 厂商条 → 按需求选型 → 能力总表 → 接口怎么调 → 按能力分块 → 最近两代 → 价格 → 企业接入 → 信任与保障 → FAQ → 底部 CTA → 页脚。

中文源文：`scripts/chat_hub_copy/zh.json`，已拆成几块放在 `drafts/chat-hub/i18n/parts/<块名>.zh.json`（`python scripts/i18n/chat_hub_split.py split` 生成，别改它）。你负责其中一块：译成 `drafts/chat-hub/i18n/<lang>/<块名>.json`。生成器是 `scripts/chat_hub_page.py`（想知道某个键显示在哪里就读它），中文成品页是 `zh/chat-api.html`，姊妹页 `<lang>/image-api.html`（图片页，已复核）可以参考版式和用词。
企业接入、支付方式、信任与保障、开票 FAQ 不在文案里：生成器取自已复核的 `scripts/enterprise_copy/<lang>.json` 和 `scripts/switch_copy/std.json`，**不要翻译**。另有 36 个静态键（`reuse`，见 `parts/map.json`）直接复用图片页已复核的译文，也不用翻。

## 块和铁律
- 块：`static`（页面说明文字，另外还要写 `entries.json`，见下）、`models-a`、`models-b`（型号卡片）、`texts`（能力补充说明和规格，键是 d001…、s01…，同一句话只翻一次）。
- **结构必须和中文块完全一致**：同样的键、同样的数组长度、同样的顺序。只翻译字符串的值，键名（型号 slug、d001、s01）一个字不改。写完用 `python scripts/i18n/chat_hub_split.py check <lang> <块名>` 检查，ERROR 必须为 0，WARN 逐条看。
- 事实和数字不能改：型号、版本、日期、上下文长度、最大输出、张数、价格、百分比。拿不准就保持中文意思，不要补充、不要推测。

## 不翻译、原样复制
- `html_lang` 按下表；`nav[i][1]`（锚点）、`caps[i][0]`、`picks[i][0]`（能力键）、`foot_cols[i][1][j][1]`（链接）、`stat_key_b`。
- 型号和产品名：GPT、Claude、Gemini、Grok、DeepSeek、Qwen、Kimi、GLM、Doubao Seed、MiniMax、MiMo、Hy4、AnyAIGC、OpenAI、Anthropic、Google、xAI；`family.<key>.name` 不变（`doubao` 的「豆包 Seed」写 `Doubao Seed`，非中文页都这样写）。`family.<key>.vendor`：深度求索→DeepSeek，阿里云→Alibaba Cloud，月之暗面→Moonshot AI，智谱→Zhipu AI，字节跳动→ByteDance，小米→Xiaomi，腾讯→Tencent，其余不变。
- `endpoints[i][0]` 接口路径：`/v1/messages` 等原样；中文里的 `<型号>` 换成目标语言的占位词（en `<model>`，ja `<モデル>`，ko `<모델>`，es `<modelo>`，de `<Modell>`）。
- 占位符 `{n}` `{p}` `{d}` `{pricing}` 原样保留，数量和中文一致；HTML 标签和属性原样保留，只翻译标签之间的文字。`<code>` 里的内容（`base_url`、`model`、API 路径）不翻。
- `hero_code`：是一段 Python 示例，**只翻译 `messages` 里 `content` 的提示词**（「用三句话解释什么是 MoE 模型」译成目标语言的同义提示词），其余字符一个都不改，保留 `⟦deepseek-v4.1-flash⟧` 标记。
- 平台名：百炼 → en/es/de `Alibaba Cloud Model Studio`（ja/ko 同写英文名）；火山方舟 → `Volcano Engine Ark`；腾讯云 → `Tencent Cloud`；开放平台、模型广场 → 沿用图片页和企业页里对应语言的叫法（读 `scripts/image_hub_copy/<lang>.json` 的 `price_btn2`、`scripts/enterprise_copy/<lang>.json`）。厂商或模型在 `<lang>/models/<slug>.html` 里怎么写，这里就怎么写（先 grep 一下，别自己造译名）。
- 数字写法：「100 万 Token」en `1M tokens`，ja `100万トークン`，ko `100만 토큰`，es `1 millón de tokens`，de `1 Mio. Tokens`；「128K Token」en `128K tokens`。千分位：en/ja/ko 用逗号（131,072），**es/de 用点（131.072、1.050.000），小数一律用点（0.5），不能出现数字里的逗号**（检查脚本会拦）。日期按目标语言习惯写，数字不变。

## 海外口径（非中文页，用户 2026-11-17 确认，检查脚本会拦）
- 只写「在控制台自助开具发票」和「专属客服和技术对接」。**不写**增值税、专票、对公转账、合同、service agreement、VAT、bank transfer，不写「中国大陆可访问」，不写 SLA、可用率承诺、企业专属线路。
- `desc` 里的「支持对公转账和专票」改成「支持自助开票」（目标语言的 invoices 一类说法）。
- **页面可见文字里不能出现 group / groups（及各语言的分组、グループ分け）**：用 family、series、vendor 代替。
- 价格：`price_note` 里「豆包官方按人民币标价，折扣按 6.7 的汇率折成美元」保留这层意思（豆包官方原价显示人民币和折合美元）；其余价格都是美元。
- 折扣文案（`disc_fmt`、`official_promo`、`official_promo_nodate`）：**中文的 {n} 是「折」数，非中文页的 {n} 是节省或优惠的百分比**（页面会填 75、50 这样的数）。`disc_fmt` 写成 en `Save {n}%`、ja `{n}%お得`、ko `{n}% 저렴`、es `Ahorra {n} %`、de `{n} % sparen` 这一类；`official_promo` 写成「官方限时优惠 {n}%，至 {d}」；`price_note`、`price_sub`、FAQ 里讲「约官方 X 折」的地方改成讲「省多少百分比」。**必须带 %**。
- 不排名、不写「最强 / 第一 / 领先」。「—」表示不支持（官方文档没有写明支持就按不支持处理），不要翻成「未知」。

## 页面文字对访客说话
不要写「本页怎么组织、资料怎么来」。保持中文源的语气：直接告诉访客能做什么、怎么选、点哪里。能力说明（`details`、`models` 里的 `str`、`scn`）是官方资料的事实，保持事实，写成目标语言产品页里自然的短句，不要机翻腔。

## 几个特殊键
- `h1_a` + `h1_b` 拼成一个 H1（`h1_a` 带渐变色）。`cap_h2_suffix` 拼在每个能力名（`caps[i][1]`）后面组成 H2，例如 en：`Tool calling` + ` API: models compared`；拼起来必须通顺，且含 API。
- `caps[i]` = [键, 短名, 板块标签, 一句话说明, 适合场景]。**短名**是总表的列标题，要很短（en ≤ 20 个字符，de/es ≤ 22，ja/ko ≤ 10 个字）；板块标签是 H2 上方的小标签，可以长一点。
- `picks[i]` = [键, 卡片标题, 一句话]。`faq[i]` = [问题, 答案]，答案可含 HTML。
- `title` 必须含 AnyAIGC：en/es/de ≤ 65 个字符，ja/ko 显示宽度 ≤ 64；`desc`：en/es/de 120–160 个字符，ja/ko 60–240；`keywords`：目标语言的搜索关键词（逗号分隔）加英文型号名，英文页用美国用户的搜索说法：LLM API、chat API、AI model API、Claude API、GPT API、Gemini API、DeepSeek API、Kimi API、Qwen API、LLM API pricing 等。
- `og`：分享图文字，`title` 两行各不超过 34 个字符（ja/ko 26），`sub` 是一行厂商名，`tags` 是 4 个短标签。

## entries.json（只有写 `static` 块的译者写，放在 `drafts/chat-hub/i18n/<lang>/entries.json`）
站内入口用的几句短文案，结构固定：
```json
{"hub": ["前半句", "链接文字", "后半句"], "related": ["卡片名", "查看按钮文字"], "foot": "首页页脚链接文字"}
```
- `hub`：专题首页（所有模型专题的列表页）顶部的一句提示，意思是「想按工具调用、深度思考、百万上下文、编程等能力挑对话模型？看〔对话大模型 API〕能力对比。」中间的链接文字就是页面名。参照 `scripts/image_entry_hub.py` 的 `COPY`（图片页同类句子）的句式和语气，只换主题。
- `related`：各模型专题页「相关推荐」末尾的卡片，名字是页面名，按钮文字沿用 `scripts/related_models.py` 里 `IMAGE_HUB` 同语言的写法（en `View guide`、ja `ガイドを見る`、ko `가이드 보기`、es `Ver guía`、de `Anleitung ansehen`）。
- `foot`：首页页脚链接，和图片页同类（`scripts/home_copy/<lang>.json` 的 `foot.links` 里「图片生成 API」那一项）一样短，和 `crumb_here` 用同一个叫法。

## 语气（按语言）
| lang | html_lang | 语气和写法 |
| :--- | :--- | :--- |
| en | en | 美式英语，直接、技术文档语气；标题用句首大写；「深度思考」thinking / reasoning，「工具调用」tool calling，「结构化输出」structured output，「上下文缓存」context caching，「联网搜索」web search，「百万上下文」1M-token context |
| ja | ja | 敬体（です・ます）；「ツール呼び出し」「構造化出力」「思考モード」「コンテキストキャッシュ」「Web 検索」；API キー不带空格；数字和英文之间不加空格 |
| ko | ko | 합니다体技术文档语气；「도구 호출」「구조화 출력」「사고 모드」「컨텍스트 캐싱」「웹 검색」 |
| es | es | 专业、统一用 tú 或无人称；通用西语不限地区；「llamada a herramientas」「salida estructurada」「razonamiento」「caché de contexto」「búsqueda web」；vídeo 带重音 |
| de | de | 统一用 Sie；复合词连写；「Tool-Aufrufe」「strukturierte Ausgabe」「Reasoning」「Kontext-Caching」「Websuche」；按钮和短标签不超过 28 个字符 |

## 交付前自检
`python scripts/i18n/chat_hub_split.py check <lang> <块名>`：ERROR 必须为 0。全部块写完后由复核人合并、生成页面并通读。
