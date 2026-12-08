# 图片生成 API 能力页翻译简报（en / ja / ko / es / de）

## 这是什么
AnyAIGC（API 聚合平台，一个 API Key 调用 300+ 模型，OpenAI 协议兼容）的「图片生成 API」能力分类页 `/<lang>/image-api`。访客是想做图的开发者、产品和运营：他们按需求（文生图、图生图、多图参考、局部重绘、文字渲染）挑模型，先看各家官方示例图，再点「去使用」跳到模型广场。页面结构：首屏（标题、图片墙、数字）→ 厂商条 → 按需求选型 → 效果速览 → 能力总表 → 按能力分块 → 最近两个版本对比 → 价格 → 企业接入 → 信任与保障 → FAQ → 底部 CTA → 页脚。

中文源文：`scripts/image_hub_copy/zh.json`。译成 `scripts/image_hub_copy/<lang>.json`（直接写这个文件）。生成器是 `scripts/image_hub_page.py`，想知道某个键显示在哪里就读它；中文成品页是 `zh/image-api.html`，可以打开对照。
企业接入、支付方式、信任与保障、开票 FAQ 不在这个文件里：生成器取自已复核的 `scripts/enterprise_copy/<lang>.json` 和 `scripts/switch_copy/std.json`，**不要翻译，也不要在你的文件里加这些键**（`ent_*`、`trust_*`、`poc_hint`、`skip`、`nav_aria`、`menu_*`、`doc_link`、`login`、`contact`、`get_key`、`crumb_*` 之外的键以 zh.json 为准）。

## 铁律：结构必须和 zh.json 完全一致
同样的键、同样的数组长度、同样的顺序，包括 `details`、`specs`、`clips`、`models` 里的每一个子键（键名是型号 slug 和示例图 id，一个字不改）。只翻译字符串的值。检查脚本会逐项比对。

## 不翻译、原样复制
- `html_lang` 按下表填；`nav[i][1]`（锚点）、`caps[i][0]`、`picks[i][0]`（能力键）、`foot_cols[i][1][j][1]`（链接）、`stat_key_b`。
- 型号和产品名：GPT Image、Nano Banana、Seedream、Qwen Image、Grok Imagine Image、Midjourney、Muse Image、Kling Image、Vidu Q2 Image、AnyAIGC、OpenAI、Google、xAI、Meta。
- `clips.<id>.prompt`：示例图的提示词，是厂商官网原文，页面里截断的用「……（节选）」。**中文源里不含汉字的（英文原句），必须原样复制**；中文源里是中文的（Seedream 等的中文提示词），翻成目标语言，省略号「……」改成目标语言习惯的省略号，「（节选）」译成目标语言的「摘录」说法。
- 占位符 `{docs}` `{pricing}` `{lang}` `{n}` 等原样保留，数量和中文一致。HTML 标签（`<b>`、`<a href="…">`）和属性原样保留，只翻译标签之间的文字。
- `specs.*`：分辨率、画幅、一次最多出图张数，数字和字母（4K、2K、21:9、16:9）不动，只翻译「最高」「张」「也可由模型自动选择」这类文字。
- `family.<key>.name`：中文源里「可灵 Kling Image」非中文页写 `Kling Image`，其余（GPT Image、Nano Banana、Seedream、Qwen Image、Grok Imagine Image、Midjourney、Muse Image、Vidu Q2 Image）不变。`family.<key>.vendor`：字节跳动→ByteDance，快手→Kuaishou，生数科技→Shengshu，阿里云→Alibaba Cloud，OpenAI、Google、xAI、Meta、Midjourney 不变。
- `units`：`img` 张（en image，日「枚」，韩「장」，西「imagen」，德「Bild」），`mtok` 百万输出 Token（日「百万出力トークン」，韩「백만 출력 토큰」，西「M de tokens de salida」，德「Mio. Ausgabe-Tokens」），`call` 次（一次操作），`unit` 计费单位。价格写成 `$0.0229 / image` 的格式，单位短一点。

## 海外口径（非中文页，用户 2026-11-17 确认，检查脚本会拦）
- 只写「在控制台自助开具发票」和「专属客服和技术对接」。**不写**增值税、专票、对公转账、合同、service agreement、VAT、bank transfer，不写「中国大陆可访问」，不写 SLA、可用率承诺、企业专属分组或线路。
- zh.json 里 `desc`、`foot_brand` 提到「对公转账、增值税专票」的地方，译文改成「在控制台自助开具发票」一类说法（desc 里只写 invoices 即可）；`cta_p` 里的「企业采购可以联系客服」写成「团队可以联系客服」。
- 价格：非中文页所有价格都是美元，所以 `price_sub` / `price_note` / FAQ「图片按什么计费」里关于「币种随型号不同」的话改成「价格以美元计」，其余意思不变。
- 数字：西语、德语一律用小数点（0.0596，不写 0,0596）。

## 页面文字对访客说话
不要写「本页怎么组织、资料怎么来」。保持中文源的语气：直接告诉访客能做什么、怎么选、点哪里。不写排名和「最强 / 第一」。「官方示例」类说法保持中文源的精确度：各厂商官方资料和官网里的展示图叫 official examples，示例图不是 AnyAIGC 生成的。
总表里的 `—` 表示不支持（官方文档没有写明支持就按不支持处理），和中文一致，不要翻成「未知」。

## 几个特殊键
- `h1_a` + `h1_b` 拼成一个 H1（`h1_a` 带渐变色）。`cap_h2_suffix` 拼在每个能力名（`caps[i][1]`）后面，组成 H2，例如 en：`Text to image` + ` API models compared`；拼起来必须通顺，且含 API。
- `caps[i]` = [键, 短名, 板块标签, 一句话说明, 适合场景]。**短名**是总表的列标题，要很短（en 不超过 18 个字符，de 不超过 20，ja/ko 不超过 10 个字）；板块标签 `caps[i][2]` 是 H2 上面那个小标签，可以长一点。
- `picks[i]` = [键, 卡片标题, 一句话]。
- `models.<slug>` 里 `rel`（发布 / 更新说明）、`diff`（相比上一版）、`str`（官方强调的特点，数组）、`scn`（官方提到的场景，数组）、`diff_lbl`（可选，覆盖「相比上一版：」）：保持原有事实，不要增删数字和日期，日期按目标语言习惯写，数字不变。
- `details.<slug>|<能力>`：每个型号每项能力的一句补充，短句，保持事实和数字不变。
- `clips.<id>.cap`：示例图说明，一句话，保持事实。
- `title`：必须含 AnyAIGC；`desc`：en/es/de 120–160 个字符，ja/ko 60–240；`keywords`：目标语言的搜索关键词（逗号分隔）加英文型号名，英文页用美国用户的搜索说法：image generation API、text to image API、AI image API、image editing API、GPT Image API、Nano Banana API、Seedream API 等。
- `og`：分享图文字，`title` 两行各不超过 34 个字符（ja/ko 26），`sub` 是一行型号名，`tags` 是 4 个短标签。

## 语气（按语言）
| lang | html_lang | 语气和写法 |
| :--- | :--- | :--- |
| en | en | 美式英语，直接、技术文档语气；「文生图」写 text-to-image，「图生图」image-to-image / image editing，「多图参考」multi-reference，「局部重绘」inpainting，「文字渲染」text rendering，「一次多图」multiple outputs，「联网检索」search grounding，「变体与放大」variations and upscaling；标题用句首大写（sentence case） |
| ja | ja | 敬体（です・ます）；「テキストから画像」「画像から画像」「複数参照」「インペイント」「文字レンダリング」；API キー不带空格；数字和英文之间不加空格 |
| ko | ko | 합니다体技术文档语气；「텍스트→이미지」「이미지→이미지」「다중 참조」「인페인팅」「텍스트 렌더링」；WeChat 一类原名保留 |
| es | es | 专业、统一用 tú 或无人称；通用西语不限地区；「texto a imagen」「edición de imágenes」「inpainting」；价格单位 M de tokens |
| de | de | 统一用 Sie；复合词连写；「Text-zu-Bild」「Bild-zu-Bild」「Mehrfachreferenz」「Inpainting」「Textdarstellung」；按钮和短标签不超过 28 个字符 |

## 交付前自检
`python scripts/i18n/check_image_hub_copy.py <lang>`：ERROR 必须为 0，WARN 逐条看一眼、能改就改。再用 `cd scripts && python -c "import image_hub_page as v; v.build('<lang>')"` 生成 `<lang>/image-api.html`，用 `python scripts/check_guides.py` 看这一页有没有错误（别的语言页还不存在导致的「缺少语言版本」警告忽略）。
