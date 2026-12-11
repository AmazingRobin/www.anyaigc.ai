# AGENTS.md

本仓库是 AnyAIGC 的官网落地页与模型专题页，纯静态 HTML/CSS/JS，部署在 Cloudflare Pages。本文件是做专题页的规则和流程，新增或修改专题页时必须遵守。

## 项目速览

- 站点域名：`https://www.anyaigc.ai`（本仓库，canonical、sitemap、og:url 都用它）
- 平台与 API 地址：`https://anyaigc.ai`（注册、控制台、模型广场、API 调用）
- API 文档：`https://docs.anyaigc.ai`
- 无构建步骤、无框架、无 npm 依赖。不要引入框架、打包工具或外部 CDN 字体/脚本。
- Cloudflare Pages 自动去掉 `.html`：`/zh/models/suno.html` 对外地址是 `/zh/models/suno`。

```
index.html                站点首页（中文），en/ ja/ ko/ es/ de/ 下各有 index.html。由 scripts/home_page.py 生成，不要手改
scripts/home_page.py      站点首页生成脚本；文案在 scripts/home_copy/<lang>.json，样式 assets/home/home.css，脚本 assets/home/home.js
zh/models/index.html      中文专题首页（所有中文专题的列表）
zh/models/<slug>.html     中文专题页
en/models/index.html      英文专题首页
en/models/<slug>.html     英文专题页
assets/models/scrollbar.css   所有专题页共用的滚动条样式（必须引入）
assets/models/hub.css         专题首页样式（与站点首页同一套暖黑配色，见下方「站点视觉」）
legal.css                     隐私政策、服务条款、404 的样式（同一套配色）
privacy.html / terms.html     隐私政策、服务协议的中文原文（法律文本，唯一的源）；en/ ja/ ko/ es/ de/ 下的同名页由 scripts/legal_pages.py 生成，不要手改
scripts/legal_copy/<lang>.json  法律页译文（src.json 是中文原文抽出的单元）；改了中文原文要先 `python scripts/legal_pages.py extract`，重新翻译变化的单元，再 `build`
assets/models/<slug>.css      每个专题页自己的样式
assets/models/<slug>.js       每个专题页自己的交互（可选）
assets/og/<slug>-zh.png       分享图 1200×630，中英各一张
sitemap.xml / robots.txt / _headers
scripts/preview.py        本地预览（模拟 Cloudflare clean URL）
scripts/check_topics.py   专题页自检
<lang>/switch/openrouter.html   「从 OpenRouter 迁移」指南页（zh en ja ko es de 各一页）。由 scripts/switch_pages.py 生成，不要手改；文案在 scripts/switch_copy/<lang>.json，样式 assets/models/switch.css，脚本 assets/models/switch.js
scripts/check_guides.py   迁移页和企业接入页自检（复用 check_topics.py 的函数，不改它）
<lang>/enterprise.html   独立的「企业接入」页（zh en ja ko es de 各一页）。由 scripts/enterprise_page.py 生成，不要手改；样式 assets/models/enterprise.css，脚本 assets/models/enterprise.js，型号矩阵 scripts/enterprise_copy/matrix.json，分享图 scripts/og_enterprise.py
```

同一厂商的系列模型共用一套样式和脚本：Claude 用 `assets/models/claude.css`、`claude.js`（总览页另加 `claude-hub.css`）；GPT 用 `assets/models/gpt.css`、`gpt.js`（OpenAI 深色风格，总览页 `/models/gpt` 也用它）。GPT 分享图用 `python scripts/og_gpt.py` 生成。GPT-6 系列在 Chat Completions 上的工具调用有限制，代码示例里工具调用一律走 `/v1/responses`；gpt-5.5-pro 只支持 Responses API。Jev（TypeSafe）系列共用 `assets/models/jev.css`、`jev.js`，分享图用 `python scripts/og_jev.py` 生成；Jev 走 `POST /v1/systemone`，不是 OpenAI 兼容接口。系列页面底部有「同系列模型」列表（`section#family`，放在 FAQ 前），新增或下线一个系列模型时，要同步更新该系列所有页面的列表、专题首页对应分类、sitemap。旧版模型（官方标为 Legacy）首屏加 `.o-notice` 提示并链接到替代型号，FAQ 加一条「停用了吗」。

Nano Banana 3（`nano-banana-3`，2026-12-10 加入）中文页 2026-12-10 经用户审查通过，2026-12-11 起六种语言都有页面（en、ja、ko、es、de 以英文页为源）。它已并进 `scripts/nano_banana_data.py` 的 `SLUGS` / `MODEL_SLUGS`，`ZH_ONLY` 和 `check_topics.py` 的 `ZH_ONLY_PENDING` 现在都是空的（下次有新型号要先做中文页待审时再往里加）；总览页、2.1、2、Pro 页的「其他型号」列表和对比表都有 3 这一列。文案在 `scripts/nano_banana_copy_zh3.py`（中文）和 `scripts/nano_banana_copy_en3.py`（英文，由 `nano_banana_copy_en.build` 分发），页面专用样式和脚本是 `assets/models/nano-banana-3.css`、`nano-banana-3.js`。**不要整体重写旧页**：`python scripts/nano_banana_pages.py` 不带 slug 会被 `--all` 拦下，因为它会把旧页的 CSS 版本号、特性图 sizes 等改回生成器的写法。单独生成要带 slug 和语言：`python scripts/nano_banana_pages.py nano-banana-3 --lang=en`，再 `payments.py nano-banana-3`、`trust.py nano-banana-3`、`seo_unique_specs.py nano-banana-3`、`gift_tables.py --lang=en nano-banana-3`，`related_models.py` 没有 slug 参数，跑完要核对 git status。不带参数运行 `trust.py` 会在 12 个旧页（`hy4`、`happyhorse` 系列、`gpt-6.2-sol` 等）里重复插入「信任」版块（2026-12-10 误跑过，已还原）；整站 `seo_*.py` 在 2026-12-11 改动过 26 个 Qwen 页（已还原），跑之前先 `git stash` 或做文件哈希快照，跑完 diff。`seo_titles_en_save.py` 的 `zh_saving` 对 `nano-banana-3` 返回 None：中文标题没有「约官方 X 折」，英文标题保持 `From $X`，否则会和正文的百分比对不上。日、韩、西、德页走「新语言」流程，系列名 `nb3a`（总览、2.1、2、Pro 四个旧页加专题首页的新增句子）和 `nb3p`（NB3 页本身），简报 `scripts/i18n/briefs/nano-banana-3.md`。首屏右侧是三个静音循环视频（一大两小），配置在 `scripts/nano_banana_hero.json`（用哪段官方素材、截取哪几秒、首尾淡入淡出多长），用 `python scripts/nano_banana_demos.py --hero` 转码；其余演示动画用 `python scripts/nano_banana_demos.py`。原片在 `drafts/nano-banana-3/anim/raw/`（被 git 忽略，丢了要重新从官网下载）。截取窗口不能跨过原片里的硬切，否则淡入淡出会把硬切挪到循环接缝处。视频没有 `src`，由 JS 在滚到附近时才加载；首屏有暂停按钮（按钮文字来自 `data-pause-label` / `data-play-label`，各语言页自己翻译），系统开了「减少动效」或浏览器开了省流量时只显示封面图。**美元价（2026-12-11 用户要求更新）**：Nano Banana 系列英文和新语言页的价格都在 `scripts/nano_banana_data.py`：`USD` 是模型广场最低价（= 1K 档），`USD_TIERS` 是模型广场详情弹窗里 Discounted-Banana-1 分组的分辨率档位价（接口 `/api/pricing` 只有基础价，档位价要用 Playwright 点开 `https://anyaigc.ai/pricing?keyword=<模型名>` 的模型弹窗读）。现价：Nano Banana 3 与 2.1 都是 1K $0.0133 / 2K $0.0199 / 4K $0.0449（3 另有 8K $0.0673），Nano Banana 2 是 $0.0170 / $0.0255 / $0.0383，Pro 是 $0.0340 / $0.0340 / $0.0609。Nano Banana 3 英文页按档位写四档价（价格表一档一行，JSON-LD 四个 offer，对比表分档列出），其他型号英文页仍写「from 1K 价」；页面上的「Save N%」都由 `off_save` / `tier_save` 按这些价格算出，不要手写。赠送额度表（`gift_tables.py`）：非中文页逐档用 `USD_TIERS` 除以 $0.5 向下取整，总览页和 Nano Banana 3 页多一列 8K（其他型号显示「–」），中文页用人民币分档价除以 ¥3.35。价格变动后的更新顺序：改 `nano_banana_data.py` → 重新生成中英文页（旧页用 `drafts/nb3-i18n/gen_tmp.py` 生成到临时目录再按 base→new 差异打补丁，不要整体重写）→ `nano_banana_register.py`（专题首页 en 卡片）→ ja/ko/es/de 专题首页卡片价格 → `batch.py prepare` + `tm-fill` 找出变化的单元，翻译、复核（不同代理）后 `render` → `gift_tables.py` → `og_nano_banana.py --langs=en,ja,ko,es,de --only=…` → `image_hub_page.py` 各语言重新生成。页面上不要写「不需要 Google 账号」（中文、英文和新语言页都一样）、「官方未列出」和「Google 没有列 512px 档位」（用户 2026-12-11 要求删掉；Nano Banana 2.1 页里「2.1 不支持 512px」是另一句，保留）；Nano Banana 2.1 的思考档位写 minimal / medium（默认）/ high。

`<slug>` 用小写短横线，和模型官方名对齐，例如 `suno`、`gpt-5`、`claude-opus-4-5`。中英文用同一个 slug。

## 固定信息（所有页面统一）

| 项 | 值 |
| :--- | :--- |
| 平台名 | AnyAIGC |
| 平台模型数 | 300+（不要写 500+ 或其他数字） |
| 注册链接 | `https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9`（所有注册按钮都用这个，参数不能丢） |
| 平台链接推广参数 | 页面里所有指向 `https://anyaigc.ai` 的 `<a href>`（控制台、模型广场、客服、根地址）都要带 `?aff=oOK7&channel=c_wpduopc9`，已有查询参数时放在最前面（例如 `/pricing?aff=…&channel=…&provider=Vidu`）。生成器里的链接常量已经带参数；新写的链接要自己带上；`<pre>`/`<code>`、JSON-LD 里的接口地址和 Offer 地址、`docs.anyaigc.ai` 不加。重新生成页面或跑完 i18n 渲染后，最后运行一次 `python scripts/aff_links.py`（重复运行结果不变，`--check` 只检查）；`check_topics.py` 会对漏掉的链接报错。隐私政策和服务条款（6 种语言）由 `legal_pages.py` 生成，暂未加。 |
| 模型广场 | `https://anyaigc.ai/pricing` |
| 价格快照 | `drafts/pricing.json`（全部模型的最低价和各分组价，已被 .gitignore 忽略）。查价格先 `python scripts/pricing_dump.py <模型名子串>`（读本地文件），数据旧了或要核对时先 `python scripts/pricing_dump.py` 重新拉取（直接调 `/api/pricing`，不用开浏览器）。两个已知差异：个别按量价第 4 位小数会比弹窗差 0.0001（例如 Codex-Gpt-2 的输出价弹窗是 $2.4710，文件里是 $2.4709），页面上以模型广场弹窗显示为准；视频和音频的分档倍率在文件的 `raw` 里。 |
| 人民币换算 | 按张价格显示人民币时 = 美元价 × 6.7（`gpt_image_data.RMB_RATE`，用户 2026-11-25 指定），标红；按量价格保持美元 |
| 控制台 / 登录 | `https://anyaigc.ai/console` |
| 联系客服 | `https://anyaigc.ai/customersupport` |
| 鉴权方式 | `Authorization: Bearer <API Key>` |
| 计价货币 | USD |
| 企业服务 | 增值税普票/专票、对公转账、签订合同、专属客服与技术对接（每个专题页必须写；不写 SLA、企业专属分组/线路） |

## 工作流程

### 1. 开工前向用户确认信息

用户通常会按 [TOPIC_BRIEF.md](TOPIC_BRIEF.md) 模板发来需求。逐项核对必填项，缺的一次性问完。以下信息不能猜，没拿到之前不要写价格和代码：

- 模型在 AnyAIGC 上的模型名（如 `suno_music_open`）
- 固定价格表：每个功能/操作的单价
- 接口路径和文档链接（`docs.anyaigc.ai` 上对应页面）
- 并发限制（RPM），以及是否所有用户默认享有
- 一次调用的产出（例如 Suno 发起创作一次返回 1 首）
- 风格参考站（通常是模型官网）和内容参考页
- 是否有特殊卖点或不能写的内容

### 2. 调研

- 风格：打开模型官网，提取配色（具体 hex）、字体、圆角、按钮、卡片、版块顺序、动效。截图存到 `.playwright-mcp/`（已在 .gitignore）。
- 内容：读参考页的完整内容，把平台换成 AnyAIGC，按我们的价格和接口重写，不要整段照抄。
- 接口：以 `docs.anyaigc.ai` 为准。文档是 JS 渲染的，WebFetch 拿不到内容时用 Playwright 读 `main.innerText`。代码示例里的路径、字段、返回格式必须和文档一致，不能沿用竞品的接口结构。
- 版本：从文档里确认支持的模型版本，写进标题和 FAQ。
- SEO：搜中英文关键词（"<模型> API"、"<模型> API 价格"、"<模型> API key"、"<model> API pricing" 等），看排名靠前的页面标题和用户常问的问题。

### 3. 写中文页 `zh/models/<slug>.html`

结构见下面的「专题页规则」。

### 4. 写英文页 `en/models/<slug>.html`

本地化改写，不是逐句翻译。价格、模型名、接口、代码结构保持一致，代码注释和示例提示词换成英文。

### 5. 注册到专题首页和 sitemap

- `zh/models/index.html` 和 `en/models/index.html`：在对应类别的 `<ul class="af-models">` 里加一张 `af-model` 卡片；没有合适类别就新建一个类别标题 + 筛选链接。
- 两个专题首页的 JSON-LD `ItemList`：加 `ListItem`，`position` 顺延，更新 `numberOfItems`。
- `sitemap.xml`：中英各加一个 `<url>`，带三条 `xhtml:link`（zh-CN / en / x-default），更新 `lastmod`。
- 专题首页本身的 `lastmod` 也改成当天。
- 日语、韩语、西班牙语、德语的专题首页和 sitemap 条目在第 8 步「新语言」里补，这里只做中英。

### 6. 分享图

做 1200×630 的 `assets/og/<slug>-zh.png` 和 `<slug>-en.png`：写一个临时 HTML，用 Playwright 截图。风格跟专题页一致，内容是模型名 + 一句卖点 + 3–4 个标签。临时 HTML 用完删掉。Claude 系列用 `python scripts/og_claude.py` 生成源文件（副标题在脚本的 `SUBS` 里维护）。

**品牌名必须写成 `AnyAIGC`（区分大小写）**，分享图、导航、页脚都一样，不要用 `text-transform:uppercase` 或写成 `ANYAIGC`。（环境变量名 `ANYAIGC_API_KEY` 是代码，不受此限制。）

### 7. 验证（必须做完再交付）

```bash
python scripts/preview.py            # http://localhost:8765/zh/models/<slug>
PYTHONIOENCODING=utf-8 python scripts/check_topics.py
```

- `check_topics.py` 必须 0 错误。它会检查 title/description、canonical、hreflang、OG、JSON-LD、FAQ 条数一致、站内链接、scrollbar.css 引入与滚动条品牌色变量、注册链接参数、企业接入版块/导航/description/FAQ、中英对称、专题首页与 sitemap 注册。
- 用 Playwright 在 1440×900 和 390×844 截全页，确认：没有 JS 报错、手机端 `scrollWidth` 不超过视口、价格表在手机上可读。
- 点一次语言切换链接，确认中英互跳正常。
- 页面写完后，按下面「SEO 后处理脚本」的顺序补跑一遍，再跑 `check_topics.py`。新页的标题、同类模型版块会由这些脚本补上，不用手写。
- 不要用 `python -m http.server` 预览，它不支持 clean URL，`/en/models/<slug>` 会 404。

### 8. 新语言（ja/ko/es/de）

中文页和英文页做完、「SEO 后处理脚本」跑完、`check_topics.py` 0 错误之后，再做日语、韩语、西班牙语、德语版本。**以英文页为源，不是中文页。** 站点已有 6 种语言（zh、en、ja、ko、es、de），新增的专题页也要补齐，否则这几种语言的用户在语言菜单里会看到页面缺失。`check_topics.py` 会对缺少新语言版本的专题页给出警告（不是错误，可以按系列分批做）：交付时要告诉用户哪些没做、打算什么时候做。

**口径（用户已确认，英文页和新语言页一样适用）：**

- 发票只写「在控制台自助开具，按实际充值金额开具」。不写增值税、专票、对公转账、签订合同、中国大陆可访问、国内直连、海外信用卡。保留微信支付、支付宝、USDT、信用卡，保留「专属客服与技术对接」。
- 价格和小数一律用小数点（`$0.0596`），德语、西语也不用逗号。
- 品牌名 `AnyAIGC`；代码、模型 ID、URL、数字原样保留，翻译只动文字。
- 翻译者和复核者必须是不同的代理；不自动 commit；用户说「暂停」之后不要自己续跑工作流。

**步骤**（S = 这批页面的 slug，P = slug 前缀；单个新型号也当作一个"系列"来做，翻译记忆库会复用已有译文，通常只剩少量待译条目。各脚本的细节和参数见 `scripts/i18n/README.md`）：

```bash
export PYTHONIOENCODING=utf-8
python scripts/i18n/overseas.py P                  # 1 英文页改成海外口径（自动登记进 overseas_done.json；不登记 check_topics 就不检查这个前缀）
python scripts/i18n/china_faq.py P                 #   删掉「能否从中国大陆调用」的 FAQ
python scripts/i18n/china_body.py P                #   删掉正文里的大陆直连说法
python scripts/check_topics.py                     #   英文页仍要 0 错误
python scripts/i18n/merge_tm.py <系列> --all       # 2 合并所有已有的翻译记忆库
python scripts/i18n/batch.py prepare <系列> S      # 3 合并去重
python scripts/i18n/batch.py tm-fill <系列> <lang> #   每种语言各跑一次，命中记忆库的直接用
python scripts/i18n/batch.py tm-chunks <系列> 11000
#   把 drafts/i18n/<系列>/chunks/*.json 复制成 todo/<lang>-<NN>.json（每种语言一份，翻译工作流读的是 todo/）
#   4 翻译：scripts/i18n/workflows/translate-group.js（args：series chunks wave brief desc refs），写出 out/<lang>-todo-<NN>.json
#   然后每种语言 python scripts/i18n/consolidate.py <系列> <lang> 合成 out/<lang>-all.json
#   复核：scripts/i18n/workflows/review-segmented.js（按 id 段并行，写 out/<lang>-rev-<seg>.json 补丁；check_patch.py 通过、补丁文件 90 秒没变化后 merge_patches.py）
#   简报：scripts/i18n/briefs/ 里按系列写一份术语表和语气（可复制最近的 batch*.md 改）
python scripts/i18n/batch.py validate <系列> <lang>   # 5 校验，ERROR 必须为 0
python scripts/i18n/batch.py render <系列> <lang> S   # 6 渲染成 <lang>/models/<slug>.html
python scripts/i18n/register.py S                  # 7 sitemap，并给中英页补 hreflang 和语言菜单
python scripts/i18n/decimal_point.py html          # 8 保证 es/de 没有小数逗号
python scripts/i18n/relink_home.py                 # 9 首页、隐私政策、服务条款的链接指向各语言自己的页面
python scripts/i18n/org_logo.py                    #   结构化数据里的 logo
python scripts/og_<系列>.py --langs=ja,ko,es,de    # 10 分享图（先给脚本加四种语言文案；出图后核对每张的修改时间，Chrome 偶发静默失败会写回旧图）
python scripts/related_models.py                   # 11 同类模型版块
python scripts/sitemap_lastmod.py
python scripts/check_topics.py                     # 12 必须 0 错误，不再有「缺少 x 版本」的警告
```

- **专题首页（4 种新语言）要补卡片：** `index` 当作一个页面走同样的流程：`batch.py prepare hub index`，`resync.py hub`，补译缺口，`render hub <lang> index`。新增型号后这一步容易漏。
- **英文页以后又改了，要重新同步：** 先 `prepare`，再 `resync.py <系列>`，补译 `todo-resync-<lang>.json`，再渲染。重新运行任何 `*_pages.py` 生成脚本后，英文页会回到旧写法：要重跑 `overseas.py`、`china_faq.py`、`china_body.py`、`relink_home.py`、`org_logo.py`。
- **版面检查：** 日语和德语各一页，在 390px 宽下量 `scrollWidth`（`scripts/i18n/mobile_probe.py`），别大量截图。
- 站点首页（`/`、`/en/` 等）、隐私政策、服务条款不是每次新增型号都要动。改它们见上面「项目速览」里的 `scripts/home_page.py` 和 `scripts/legal_pages.py`。

### 9. 交付

告诉用户改了哪些文件、需要他确认的事实（例如文档里没写清楚的返回字段）、本地预览地址。不要自动提交或推送。

## SEO 后处理脚本（生成页面后必须按顺序补跑）

各系列的生成器（`scripts/<系列>_pages.py` 等）输出的是原始页面。下面这些脚本在生成之后再改 HTML。**新增一个型号页，或重新生成某个系列之后，必须按下面的顺序补跑**，否则标题、规格版块、同类模型、结构化数据会回到生成器的旧写法。每个脚本重复运行都不会产生新改动，带 `--dry-run` 的只预演不写文件。

```bash
export PYTHONIOENCODING=utf-8
python scripts/seo_titles.py            # 1  标题补卖点；快速开始 H2；Qwen 子页关键词和 FAQ；海外模型中文关键词
python scripts/seo_overview_titles.py   # 2  系列总览页专用标题
python scripts/seo_title_selling.py     # 3  中文标题写「约官方 X 折」（读页面里已有的折扣）
python scripts/seo_titles_en_save.py    # 4  英文标题写 Save X%（折扣取自第 3 步的中文标题）
python scripts/seo_title_names.py       # 5  标题去掉 Preview、补全日期
python scripts/seo_unique.py            # 6  Qwen 对话页的规格版块
python scripts/seo_unique_media.py      # 7  Speech、HappyHorse 的规格版块和 FAQ
python scripts/seo_unique_specs.py      # 8  其余系列的规格版块（数据在 scripts/seo_specs_data.json）
python scripts/seo_overview_faq.py      # 9  Qwen、Kling 总览页的价格 FAQ
python scripts/seo_offers.py            # 10 JSON-LD 里去掉价格为 0 的免费项
python scripts/related_models.py        # 11 「同类模型 API」版块
python scripts/check_topics.py          # 12 自检，必须 0 错误
```

最后运行 `python scripts/sitemap_lastmod.py`，把 `sitemap.xml` 和内容放进同一个提交。提交前后都可以跑：正文和最新提交不同的页面，或 git 还没见过的新页面，写今天的日期；正文和最新提交一致的页面，写最后一次改动它的提交日期。只改版本号、`<head>` 或结构化数据，不算正文变化，不会改动日期。脚本要逐个页面比对提交历史，全站大约需要 2 分钟。

**顺序有依赖，不能打乱：** 第 3 步读第 1 步写好的标题；第 4 步读第 3 步的折扣，必须在它之后；第 5 步最后动标题，避免被前面的脚本改回去。Llama 的规格版块直接写在 `llama_pages.py` 里，不在上面的列表中。

### 新型号要给这些脚本提供什么

- **规格版块**：在 `scripts/seo_specs_data.json` 加一条记录（`slug`、`source` 官方链接、`facts_zh`、`facts_en`，可选 `compare_slug`/`compare_zh`/`compare_en`）。**事实只写在厂商官网读到的内容**，上下文、最大输出、参数规模这类数字必须有出处。读不到官方资料就不写，页面保持没有这个版块，不要凭记忆或第三方站点补。价格不用写，脚本从页面自己的价格表读。
- **同类模型**：新厂商或新类别要在 `scripts/related_models.py` 的 `TARGETS` 里加一项，并在 `category()` 的前缀表里归类。
- **折扣**：中文标题只在页面上已有「约官方 X 折」或「比官方便宜 X%」这类对比官方价的说法时才写折，否则保留起步价；只写「68 折」这种活动标签不算。
- 厂商文档如果已把型号标为停用或旧版，事实里不写停用日期，先问用户 AnyAIGC 是否还在提供。

### 标题卖点规则（脚本按此生成，手写标题要保持一致）

- 中文：`<模型> API 价格与接入｜约官方 X 折 - AnyAIGC`；没有对比官方价的折扣就写起步价，例如 `｜$0.0304/百万 tokens 起`。系列总览页写「最低约官方 X 折」。不在标题里写「中转」，它只放在 meta keywords。
- 英文：有折扣写 `Save X%`（不用「折」的说法），没有写 `From $X/1M tokens`。
- 标题里用常见产品名：`Gemini 3.1 Pro`，不带 `Preview`；H1、正文和代码示例保留完整模型 ID，因为调用接口要用准确的名字。模型名本身就是原始 ID（如 `doubao-seed-2-1-pro`）的不缩短。
- 英文标题 ≤ 65 字符（按转义后计），中文显示宽度 ≤ 64。放不下时脚本只压缩单位和空格（`/百万 tokens` → `/M`），不删价格。

### 已知缺口（脚本没覆盖，重新生成会丢）

- Qwen、万相、HappyHorse 页面的可见面包屑（`.q-crumb`）和可灵页面里的「Kling 系列总览」一层，是一次性补丁写入的，没有进生成器。重新生成这些系列后要补回，并让 `BreadcrumbList` JSON-LD 和可见内容一致。
- 首页的「热门模型 API」版块和 `functions/[[path]].js`（拦截内部文件）是手写的。
- 官方已下线或标为旧版的型号（豆包 Seed 1.6/1.8、MiMo V2.5、Kimi K2.6/K2.7 Code、Claude 的 Legacy 型号等）的页面写法，要先确认 AnyAIGC 是否还在提供再决定。

## 专题页规则

### 视觉

- **每个专题页按该模型官网的风格单独设计，不套固定模板。** 配色、字体气质、版块节奏都参考官网。样式写在 `assets/models/<slug>.css`，类名用模型专属前缀（Suno 用 `s-`），避免和其他专题冲突。
- 不使用专辑封面、产品截图、插画等素材，用 CSS 渐变、SVG、波形等自己画。
- **模型 logo 一律用 lobe-icons，不要自己画**（MIT 协议，https://github.com/lobehub/lobe-icons ，图标检索 https://lobehub.com/zh/icons ）。
  - 下载固定版本的 SVG 到 `assets/icons/<id>.svg`（地址 `https://registry.npmmirror.com/@lobehub/icons-static-svg/<版本>/files/icons/<id>.svg`，版本号写在 `scripts/icons.py` 的 `VERSION`）。有 `-color` 彩色版就用彩色版（如 `claude-color`），没有就用单色版并在 SVG 上写 `fill`（如 `suno` 在深色页用白色）。
  - 新模型：把 id 加进 `scripts/icons.py` 的 `ICONS`，运行 `python scripts/icons.py --fetch`，再在脚本里加对应页面的替换规则。脚本把 path 内联进页面（首屏、结尾、专题首页卡片），重复运行结果不变。
  - 分享图用同一份 SVG（`scripts/og_claude.py` 读 `assets/icons/claude-color.svg`）。
  - 页脚商标声明照常保留。
- 专题首页（`/zh/models/` 等 6 种语言）统一用 `hub.css`，沿用站点首页的暖黑配色和 logo 顶栏，不按模型变。
- **站点视觉（2026-11-23 起）：** 站点首页、专题首页、隐私政策、服务条款、404 统一为暖黑底、配色取自品牌 logo（`assets/home/logo.webp`）：底 `#0f0b0a`，奶油文字 `#f6ede3`，主强调珊瑚 `#f68766`，辅助青绿 `#47b4b6`、黄 `#ffd166`，珊瑚按钮上的字 `#2a0d08`。变量定义在 `assets/home/home.css` 的 `:root`，`hub.css`、`legal.css` 各自复制了一份，改色要三处一起改。以前的暖白加珊瑚风格不再使用。顶栏品牌一律用 logo 图片（`/assets/home/logo.webp?v=…`，显示高度 42px），不要再用文字。各模型专题页仍按各自模型官网的风格设计，不受这条限制。
- **滚动条必须换成该模型的品牌色。** 所有专题页 `<head>` 里先引入 `/assets/models/scrollbar.css`（只提供圆角、尺寸和中性默认色），再引入页面自己的 CSS，并在自己的 CSS 里覆盖全部 4 个变量：
  - 浅色页面：写在 `:root{...}` 里
  - 深色页面：`<html>` 加 `data-scrollbar="dark"`，变量写在 `:root[data-scrollbar="dark"]{...}` 里

  ```css
  /* 示例：Suno（深色，渐变滑块） */
  :root[data-scrollbar="dark"]{
    --sb-track:#101012;                 /* 轨道，通常等于页面背景色 */
    --sb-thumb:#e8502a;                 /* 纯色，Firefox 用 */
    --sb-thumb-bg:linear-gradient(180deg,#ffb003,#e8502a 55%,#fe3c7d); /* 滑块，可用渐变 */
    --sb-thumb-hover:linear-gradient(180deg,#ffc43d,#f0603a 55%,#ff5a92); /* 悬停 */
  }
  ```

  颜色从模型官网的主色/强调色里取，轨道色和页面背景一致。不要在页面里设置 `scrollbar-color`，Chrome 121+ 设置它后会忽略 `::-webkit-scrollbar` 的圆角和渐变。`check_topics.py` 会检查这 4 个变量是否齐全。
- 资源和站内链接一律用 `/` 开头的绝对路径。站内链接不带 `.html`。
- `/assets/models/` 下的 CSS/JS 引用都带版本号 `?v=YYYYMMDD`（例 `/assets/models/suno.css?v=20261022`）。改了某个 CSS/JS，就把所有引用它的页面里的版本号改成当天日期，否则浏览器和 Cloudflare 会继续用缓存里的旧文件。
- 页面里如果设置了全局 `::selection` 文字颜色，深色区域（页脚、深色结尾、代码块、深色按钮/标签）必须单独设置浅色选中样式，否则深底深字看不清。
- 关键颜色（品牌色、logo 填充）直接写在 SVG 的 `fill` 属性上，不要只靠外部 CSS，避免样式缓存或加载失败时颜色不对。
- 必须支持 `prefers-reduced-motion`，动画在该模式下关闭。
- 响应式断点至少覆盖 1100 / 900 / 640px，手机端不能横向溢出。

### 版块（按需取舍，顺序可调）

1. 导航：品牌、模型专题、模型广场、本页价格锚点、API 文档、语言切换、登录、注册
2. 首屏：面包屑、要点标签、H1（含"<模型> API"）、一句话说明（含起步价）、主按钮"获取 API Key"
3. 功能：模型能做什么，每项一张卡片
4. **价格**（见下）
5. 使用场景
6. 平台优势：300+ 模型一个 Key、国内直连、固定价格、并发
7. 快速开始：三步 + cURL / Python 示例
8. **企业接入（必须有）**：`<section id="enterprise">`，增值税普票/专票、对公转账、签订合同、专属客服与技术对接，主按钮联系企业客服。完整要求见 CLAUDE.md「企业接入」。不写 SLA 和企业专属分组/线路。
9. FAQ：8–12 条，其中必须包含开票（增值税专票）和对公转账/合同两条
10. 结尾 CTA + 相关链接（专题首页、模型广场、文档、另一语言版本）
11. 页脚：免责声明"<模型> 是 <公司> 的商标，AnyAIGC 是独立 API 服务商，与其无隶属关系"

### 价格版块

- **按 API 价格表展示，不要做成订阅套餐卡片**（不要"套餐 A/B/C"、"最受欢迎"角标、每卡一个按钮、"$x 起"）。
- 用一张 `<table>`：功能 | 模型名 | 单价（USD）；用 `<tbody>` 按功能分组，免费项写"免费 / Free"。
- 表格上方放计费要点条（按次计费、一次产出多少、并发、余额通用）。
- 表格下方放 2–3 个成本示例，用真实单价相加算出结果，写在 HTML 里，不用 JS 计算。
- 整个版块只放一个主按钮"获取 API Key"，一个次链接"在模型广场查看"。
- 价格底注：单位 USD，按成功提交计费，实时价格以模型广场为准。
- 价格只用用户给的数字，不要四舍五入改写；JSON-LD Offer、FAQ 里的价格必须和表格一致。

### 代码示例

- 接口地址、字段、返回格式以 `docs.anyaigc.ai` 为准。
- Key 从环境变量 `ANYAIGC_API_KEY` 读，不写死。
- Python 代码要能直接运行：字符串里的换行写成 `\n`，不要在字符串里真的换行。
- 文档没写清楚的字段（如任务状态值）在交付时告诉用户需要确认。

### 内容

- 不编造事实：价格、并发、版本、产出数量都来自用户或文档。拿不准的问用户。
- 不写"最好、最强、第一"这类绝对化用语。
- 涉及商用授权，写"以 <模型厂商> 官方条款为准"。
- 中文用简体，英文用美式英语。

## SEO 清单

每个专题页都要有：

- `<html lang>`：中文 `zh-CN`，英文 `en`
- `<title>`：英文 ≤ 65 字符；中文显示宽度 ≤ 64（汉字计 2）。格式："<模型> API 价格与接入｜<卖点> - AnyAIGC"
- `meta description`：英文 120–160 字符，中文 60–120 字，包含模型名、起步价、核心能力、并发
- `meta robots`：`index,follow,max-image-preview:large`
- `canonical`：自身的 www 地址，不带 `.html`
- `hreflang`：`zh-CN`、`en`、`x-default`（指向英文）三条，中英页面互相声明
- Open Graph：`og:type`、`og:site_name`、`og:locale` + `og:locale:alternate`、`og:url`、`og:title`、`og:description`、`og:image`（含宽高和 alt）
- Twitter：`summary_large_image` + title/description/image
- 唯一一个 `<h1>`，H2 覆盖主要关键词（价格、接入、FAQ）
- JSON-LD（`@graph`）：
  - 专题页：`Organization`、`WebSite`、`WebPage`、`BreadcrumbList`、`Product`（`AggregateOffer` + 每个价格一个 `Offer`）、`FAQPage`
  - 专题首页：`CollectionPage`、`BreadcrumbList`、`ItemList`
  - FAQPage 的问题和回答必须和页面上可见的 FAQ 逐条一致（条数也一致）
- 价格表、FAQ、代码都直接写在 HTML 里，不依赖 JS 渲染
- 可见的面包屑导航，和 BreadcrumbList 对应
- 内部链接：专题页 ↔ 专题首页 ↔ 站点首页互相链接，语言切换用 `hreflang` 属性

## 迁移指南页（/<lang>/switch/<来源>）

和模型专题页是两种页面：不卖某个型号，只回答「从 X 换到 AnyAIGC 要改什么」。目前只有 OpenRouter 一页，用户 2026-12-05 确认中文页并要求做多语言。页脚入口已加进六种语言的站点首页（`scripts/home_copy/<lang>.json` 的 `foot.links` 第 2 项，链接写在 `scripts/home_page.py` 的 `foot_urls`）。

- 生成：`PYTHONIOENCODING=utf-8 python scripts/switch_pages.py`（生成所有已有文案的语言，同时重写 sitemap.xml 里这个页面的条目）。检查：`python scripts/check_guides.py`。分享图：`python scripts/og_switch.py`（文案取自各语言 json 的 `og` 键，字体用系统字体）。
- 文案：`zh.json` 是用户确认的中文原稿；`en.json` 是 ja ko es de 的翻译源；`std.json` 是非中文页的企业接入、支付方式、信任与保障和 5 条固定 FAQ，由 `python scripts/switch_std.py` 从已复核的 claude 专题页原样取出（`--check` 核对是否同步）。改了 claude 页的这些文案，要重新运行 `switch_std.py` 再生成。
- 新语言翻译：简报 `scripts/i18n/briefs/switch.md`，工作流 `scripts/i18n/workflows/switch-i18n.js`（译者、复核人是不同代理），自检 `python scripts/i18n/check_switch_copy.py <lang>`（ERROR 必须为 0）。改了 `en.json` 就要重新翻译对应的值。
- 口径：中文页写增值税发票、对公转账、合同；非中文页只写自助开票，企业接入只有 2 张卡片。「国内网络通常无需额外代理」只有中文页有。
- 内容原则：只写模型页里已有出处的能力；不写令牌分组和倍率、`:floor`/`:nitro`、`provider.sort`、`models` 备选、自动换线路重试、Batch、BYOK、与 OpenRouter 的手续费对比，也不写「我们没有」。OpenRouter 的写法取自它的官方文档，文中标注核对日期。出处清单见 `scripts/switch_pages.py` 文件头。
- 加新的迁移来源（例如 LiteLLM）：在 `switch_pages.py` 里把 `SOURCE` 改成按来源循环，每个来源一套 `switch_copy/<来源>/<lang>.json`；现在的文件名写死了 `openrouter`，加第二个来源前先改这里。
- 已知限制：型号对照表里没有专题页的型号只显示模型名不带链接；代码示例没有对真实接口发过请求。

## 企业接入独立页（/<lang>/enterprise）

参考千匠星枢的企业页，用户 2026-12-05 要求先做中文，随后要求做多语言。入口：六种语言站点首页的页脚（`home_copy/<lang>.json` 的 `foot.links` 第 3 项，链接在 `home_page.py` 的 `foot_urls` 里）。

- 生成：`cd scripts && python enterprise_page.py`（生成所有已有文案的语言，并重写 sitemap.xml 里这个页面的条目）。分享图：`python scripts/og_enterprise.py`（文案取各语言 json 的 `og` 键）。检查：`python scripts/check_guides.py`（单页规则：可见文字里不能有 SLA、7×24、24 小时、中转、专属线路、专属分组）。
- 每个卖点的出处核对在 `drafts/enterprise/provenance.json`（32 条里 17 条有出处，已被 .gitignore 忽略）。没有出处的不写：SLA 和 99.9%、网关延迟、跨厂商容灾和智能路由、成本降低百分比、等保三级和 ISO27001、私有化部署、免费 POC 额度、按部门或项目的预算和子账户、成员权限、账单导出、审计日志、调用失败不计费、400 电话和「1 个工作日内联系」、行业方案。
- 客服在线时间以公开的联系我们页为准：周一至周日 10:00-24:00。所以这个页面的信任版块去掉了 `trust.ITEMS` 里的「7×24 客服」。模型页和 `trust.py` 里的「7×24」与公开页矛盾，是否全站改掉待用户决定。
- 版式（用户 2026-12-05 要求「除了配色，UI 和布局完全复刻」参考页）：固定顶栏 + 抽屉、首屏数字条、示意图、信任条、横幅、6 张能力卡片、模型矩阵标签页、深色对比区 + 4 步接入、企业接入 4 卡片、场景、FAQ 手风琴、底部 CTA、多栏页脚。参考页独有而这里没有的：成本治理版块（全是没有出处的百分比）、400 电话、企业方案留资弹窗和在线咨询浮窗、备案和资质页脚、SLA 和 99.9%、网关延迟、等保三级和 ISO27001、免费 POC。没有这些是故意的。
- 用户 2026-12-05 要求照参考页复刻两块内容，所以页面里有这些说法，**站内没有出处**（provenance.json 里标为 UNSUPPORTED），是否属实由用户负责：网关示意图里的「智能路由、跨厂商容灾、配额与预算、计量计费、审计留痕」，和「企业场景」里的「高峰自动分流、触顶告警、按部门设置配额与预算上限、调用全程留痕可审计」等。场景数据在 `scripts/enterprise_copy/scenes.json`，已删掉参考页的「成本降低约 30%」，「官方及授权通道」改成了「官方模型渠道」。
- 模型矩阵的厂商 logo 用 `assets/icons/` 里已有的 svg（matrix.json 的 `icon` 字段），放在浅色底块上；已按用户要求删掉 Meta（Llama）卡片。
- 型号矩阵只列站内有专题页且在价格快照里的型号；不写价格折扣数字（模型页的「约官方 1.2 折」按型号写，且会过期）。
- 多语言：文案在 `scripts/enterprise_copy/<lang>.json`（占位符 `{lang} {support} {reg} {console} {pricing} {docs} {privacy} {terms}`），`zh.json` 是中文原稿，`en.json` 是 ja ko es de 的翻译源。非中文页的企业接入卡片、支付方式、信任与保障、5 条固定 FAQ 取自 `switch_copy/std.json`（海外口径只有自助开票和专属对接，不写对公转账和合同），不在 enterprise_copy 里翻译，所以 en.json 比 zh.json 少 `ent_cards ent_h2 ent_sub ent_btn1 ent_btn2 trust_cta` 六个键。
- 翻译：简报 `scripts/i18n/briefs/enterprise.md`，工作流 `scripts/i18n/workflows/enterprise-i18n.js`（译者和复核人是不同代理），自检 `python scripts/i18n/check_enterprise_copy.py <lang>`（ERROR 必须为 0）。改了 `en.json` 就要重新翻译对应的值。
- 信任版块会去掉 `std.json` 里的「24/7 客服」那一项（`enterprise_page.py` 按正则识别，各语言都有）；`matrix.json` 的 `name_en` 是非中文页的厂商名。
- 顶栏折叠断点按语言设在 `enterprise.css` 末尾（zh en ko 1280，de 1380，es 和 ja 1420），各语言导航文字长度差很多；改了导航文案要在六种语言、1280–1440 宽度下重测是否重叠。

## 视频生成 API 能力分类页（/<lang>/video-api）

按能力（文生视频、图生视频、首尾帧、多图参考、视频编辑、视频延长、音画同出、口型同步、动作控制）把站内视频模型放在一起，每个厂商对比最近两个版本。用户 2026-12-07 要求先做中文，最近两个版本按型号表配对，并纳入矩阵外的型号（Grok Imagine Video、HappyHorse 1.0 等）。

- 数据流：调研代理读各厂商官网和官方文档 → `drafts/video-hub/research/<厂商>.json`（被 .gitignore 忽略，复核代理改过的最终版）→ `python scripts/video_hub_publish.py` 并入 `scripts/video_hub_copy/data.json` 并把示例视频复制到 `assets/models/video-hub/` → `cd scripts && python video_hub_page.py` 生成页面并更新 sitemap。分享图 `python scripts/og_video_hub.py`；检查 `python scripts/check_guides.py`（`SINGLES` 里已登记 `video-api`）。
- 文案 `scripts/video_hub_copy/<lang>.json` 只写页面自己的说明文字；能力有无、细节、规格、示例视频全部来自 `data.json`，不手写。企业接入、信任与保障、支付方式、开票 FAQ 复用 `enterprise_page.py` 和 `switch_pages.py` 的函数与文案，口径同企业页（非中文页走海外口径）。
- 能力只写官方资料读到的：每个 yes / no 都要有出处链接和引文，官方没写就按不支持处理（用户 2026-12-07 决定）：总表只有 `✓`（官方写明支持）和 `—`（不支持，包括官方没有写明），不再有「?」。不替厂商补，不引用第三方站点、聚合商或榜单。不排名，不写「最强 / 第一」。
- 示例视频：只用各厂商官网展示、且页面明确标注由哪个型号生成的视频。标不出型号的（`generated_by_model` 为 unspecified）不发布。每个型号最多 3 个，转码为 960 宽 H.264、不超过 8 秒、通常不带声音，封面 .webp 同名；页面里写明生成它的型号和来源页面，版权归原厂商。发布前人工抽看，别放黑屏或损坏的片子。
- 价格：取各型号专题页 JSON-LD 的最低价（`video_hub_page.cheapest`），计价单位写在 `UNIT` 里；改了专题页的计价方式要同步改 `UNIT`。只写最低价，实时价格以模型广场为准。
- 「最近两个版本」：数据里每个型号有 `role`（latest / previous / extra）。配对：Seedance 2.5 对 2.0，Kling Video V4 对 Omni Video，Vidu Q4 对 Q3 Pro，Wan 3.0 对 2.6，HappyHorse 1.1 对 1.0，Grok Imagine Video 1.5 对 1.0；Hailuo H3 和 Muse Video 只有一个版本。版本差别只写官方资料明确写出的变化。
- 页面文字对访客说话（用户 2026-12-07 指出首屏一句「各家版本区别、起步价都放在同一页，能力说明带官方出处」是写给做页面的人看的）：不写「本页怎么组织、资料怎么来」，只写访客能做什么、怎么选、点哪里。调研原文（`data.json` 里的 `detail`、`official_release_note`、`diff_vs_previous`、`strengths_official`、`scenarios`）夹着接口字段名、「已核对」、英文原句、页面写法建议，**不能直接上页面**，访客文字都取自：`scripts/video_hub_copy/<lang>.json`（页面说明、`models` 键＝每个版本的发布、相比上一版、特点、场景；`details` 键＝每个型号每项能力的一句补充，键 `slug|能力`；`specs` 键＝时长、分辨率、画幅；`clips` 键＝示例视频的说明和提示词，键是视频 id；`family`、`units` 键＝厂商名和计价单位）。生成器里不再有中文，所有随语言变化的文字都在这个文件里；`details.json` 是历史文件，不再被读取，改 `details` 就改 `zh.json`。改调研数据后，要同步改这两个文件，没写的项显示「官方写明支持」或不显示。
- 「去使用」链接：每个型号旁都有，跳到模型广场（带推广参数）。`video_hub_page.USE_KW` 记每个型号的筛选关键词，2026-12-07 用浏览器逐个验证过能筛出自己。Grok 视频型号在广场里目前只有 `grok-1.5-video`，和专题页写的 `grok-imagine-video-*` 对不上，先链到 Grok 厂商下的视频筛选，型号名待用户确认。
- 示例视频有两类：`data.json` 的外链视频（各家官网地址，直接引用，不下载）；`local_clips.json` 的仓库内视频（`assets/models/` 里已有的官方示例，用户同意复用，带水印没关系），由 `video_hub_publish.LOCAL` 登记，说明以逐帧看过文件为准（Seedance 两条曾被盘点代理写反）。带第三方商标的（Grok mockup 的 SPACEX）不放。
- happyhorse.com 站内作品（用户 2026-12-07 指定，能用链接就用链接）：来自该站首页调用的作品列表接口，只存链接，登记在 `video_hub_publish.HH_PICK`，封面和视频都是 cdn.aorizon.cn 的普通地址（带站点 Referer 返回 206 video/mp4）。归属要保守：该站 Cookie 政策写的运营方是 SLEEPLESS HORIZON TECHNOLOGY PRIVATE LIMITED（网站跑在阿里技术设施上），没写它是阿里云官方站；作品是站内模板和创作者发布的；作品的版本字段互相矛盾（taskParameters.modelVersion 写 1.5、模板 version 写 1.0、界面显示 HH 1.1），所以只归到「HappyHorse」整个系列（slug 为空），不挂在 1.0 或 1.1 下，页面上标「站内模板作品」，不叫「官方示例」。
- 新增或下线视频型号：改调研脚本的型号清单、`video_hub_page.py` 的 `UNIT`、`scripts/enterprise_copy/matrix.json`，重新调研该厂商后重新发布。
- 其他语言（en ja ko es de）：中文是源文，翻译走 `scripts/i18n/workflows/video-hub-i18n.js`（译者和复核人是不同代理），简报 `scripts/i18n/briefs/video-hub.md`，检查 `python scripts/i18n/check_video_hub_copy.py <lang>`（结构和 zh.json 逐键一致、海外口径、混入文字、小数逗号）。生成 `cd scripts && python video_hub_page.py`（有 `<lang>.json` 的语言都生成，并更新 sitemap）；分享图 `python scripts/og_video_hub.py`。非中文页价格取英文专题页（美元）。改了 zh.json，其余五种语言要同步重译对应的键（`check_video_hub_copy.py` 会报缺键）。站内入口（用户 2026-12-07 要求不要孤岛）：首页页脚「视频生成 API」（`home_page.py` 的 `foot_urls`、`home_copy/<lang>.json` 的 `foot.links`）；专题首页「按能力对比选模型」三张卡片（`scripts/hub_guides_entry.py` 统一生成，见下）；每个视频型号页的「相关推荐」末尾一张卡片（`related_models.py`）；`llms.txt` 收录。对 ja ko es de 的视频型号页重新跑 `batch.py render` 后，「相关推荐」里的视频生成 API 卡片会丢失，必须再跑一次 `python scripts/related_models.py`。页面上所有带 `aff=` 参数的链接统一加 `rel="sponsored"`（`video_hub_page.mark_sponsored`，Google 对联盟链接的要求）。

## 图片生成 API 能力分类页（/<lang>/image-api）

规则和流程同「视频生成 API 能力分类页」，用户 2026-12-07 要求「按视频页相同的规范和要求做」。按能力（文生图、图生图、多图参考、局部重绘、文字渲染、2K / 4K 输出、一次多图、联网检索、变体与放大）把站内图片模型放在一起，每个厂商对比最近两个版本。样式沿用 `video-hub.css` 的 `vh-` 类名，只在 `assets/models/image-hub.css` 补图片卡片。

- 数据流：调研代理 → `drafts/image-hub/research/<厂商>.json`（被 .gitignore 忽略，复核代理改过的最终版）→ `python scripts/image_hub_publish.py` 并入 `scripts/image_hub_copy/data.json`，并把盘点结果（`drafts/image-hub/inventory/*.json`）筛成 `local_images.json` → `cd scripts && python image_hub_page.py` 生成页面并更新 sitemap。分享图 `python scripts/og_image_hub.py`；检查 `python scripts/check_guides.py`（`SINGLES` 里已登记 `image-api`）。
- 示例图只用仓库里各型号专题页已有的官方示例（`assets/models/<目录>/`），不下载新图。盘点备注里出现第三方商标、合作方或社区作者作品、输入图或对比图、缩略素材、视频封面帧的不发布（`image_hub_publish.BLOCK`）；标不出型号的归到系列（slug 为空）。每个型号最多 4 张。页面里写明生成它的型号和来源页面，版权归原厂商。
- 不收录的型号（`image_hub_publish.DROP`）：`grok-imagine-image-quality`（官方已于 2026-11-02 退役，请求改由 2.0 low 画质处理）、`qwen-image-max`（官方资料读不到能力）、`wan2.7-image-pro` 和 `kling-image-3.0`（2026-12-07 浏览器验证，模型广场里按关键词筛不出这两个，「去使用」会落空，待用户确认广场上的名称）。确认后从 `DROP` 里去掉，重新发布，并在 `USE_KW` 里补关键词。
- 价格：取各型号专题页 JSON-LD 的价格条目，`PRICE_PICK` 指定取哪一条（GPT Image 取「图片输出」每百万 Token，Midjourney 取 Imagine 出图价，默认取最低价）。Qwen Image 3.0 和 3.0 Pro 的专题页只写「计费基价 × 倍率」，官方没有这个计费单位，页面价格表改写成专题页示例里算好的「1 张输出」价（`PRICE_FIX`，3.0 = 基价 × 18，3.0 Pro = 1K 输出基价 × 25），改了专题页的倍率或汇率要同步改。
- 能力判定同视频页：官方写明支持才 `✓`，没写明一律 `—`。已知取舍：GPT Image 2.6 的多图参考和 2K / 4K 官方规格没列，按 `—`；Nano Banana 2.1 的多图参考和局部重绘依据官方模型卡评测表，不是逐句承诺；Seedream 5.0 Pro 的像素上限 4,624,220 官方表格疑似笔误，页面不写；Midjourney 的 Edit Model、HD 参数是否通过 AnyAIGC 接口开放待确认。xAI 官方文档已迁到 `docs.grok.com`（页面标题写 SpaceXSI Docs），厂商署名继续写 xAI，是否改待用户确认。
- Nano Banana 3（`gemini-nano-banana-3`，2026-12-10 加入）：Nano Banana 系列现在 3 = 最新、2.1 = 上一代，2 和 Pro 退到「其他」（只进总表和价格表，不进「最近两个版本」）；官方说 2.1 仍可用、没有停用日期。调研条目来自 `drafts/nano-banana-3/image-hub.json`（已并入 `research/nano.json`，备份 `nano.json.bak-before-nb3`），中文文案在 `drafts/image-hub/copy/nano.json`。官方新增的原生透明背景、图层拆分、对象分割、硬蒙版编辑、分层 SVG 页面没有单独的能力列，写在版本卡片的特点和场景里，是否加能力列待用户确认。数据已收录进 `data.json`；`image_hub_page.load_data` 只放行中文专题页存在的型号。2026-12-11 起六种语言的 Nano Banana 3 专题页都已建好，en ja ko es de 的图片页文案也补齐了 Nano Banana 3（22 个键），六种语言的 `/<lang>/image-api` 都已重新生成并收录 Nano Banana 3。以后新增型号，文案没补齐的语言会被 `image_hub_page.py` 跳过（页面和 sitemap 保持不变）。
- 文案 `scripts/image_hub_copy/<lang>.json`：键结构同视频页（`models`、`details`、`specs`、`clips`、`family`、`units`）。中文由 `drafts/image-hub/build_zh_static.py`（页面说明）和 `build_zh_dynamic.py`（示例图说明、各厂商写作代理写在 `drafts/image-hub/copy/<厂商>.json` 的版本卡片和能力补充）生成，改文案先改这两处再重跑，别直接改 zh.json。其他语言走 `scripts/i18n/workflows/image-hub-i18n.js`（译者和复核人是不同代理），简报 `scripts/i18n/briefs/image-hub.md`，检查 `python scripts/i18n/check_image_hub_copy.py <lang>`。
- 过程演示版块（`section#demos`，用户 2026-12-08 要求）：各厂商官网上的多轮编辑、前后对比、透明素材、图层拆分、动图。素材由 `python scripts/image_hub_demos.py` 处理：原件放在 `drafts/image-hub/anim/raw/`（被忽略），官网 GIF 动辄 8 到 190 MB，一律转成 720 宽以内的 H.264 循环视频（不带声音）加 webp 封面，放进 `assets/models/image-hub/`，再写 `scripts/image_hub_copy/demos.json`。**非中国厂商的素材（Grok、Muse）一律下载后放站内，不引用对方地址**；Seedream 的原件太大，同样转码后放站内；GPT Image 2.6 的动图复用 `assets/models/gpt-image/` 里已有的 mp4。分组 `GROUP`（edit / alpha / layers / anim）和封面位置 `POSTER_AT` 都在该脚本里。说明和提示词写在 zh.json 的 `clips` 里，中文来自 `build_zh_dynamic.py` 的 `DEMO_CAPS`。已找过没有类似动图的：Nano Banana（DeepMind 和 Google 博客页只有宣传视频）、Qwen Image、可灵、Vidu；Midjourney 文档里的 GIF 是视频动效（Low Motion / High Motion），不是图片演示，没有收。本机 curl 直连 media.x.ai 和 Meta 的 lookaside.fbsbx.com 会超时，要加系统代理 `-x http://127.0.0.1:7897`（浏览器走的就是它）。
- 图片懒加载：页面里除首屏图片墙第一张（`fetchpriority="high"`）外，示例图都带 `loading="lazy"`；过程演示的视频没有 src，只有 `data-src`，滚到视口附近（`image-hub.js` 的 IntersectionObserver，提前 500px）才设置 src，进入视口才播放、离开就暂停，用户开了「减少动效」只显示封面并给播放控件。2026-12-08 实测中文页首屏加载约 1.1 MB，14 个演示视频在滚动到之前一个都不请求。
- 站内入口：首页页脚「图片生成 API」（`home_page.py` 的 `foot_urls`、`home_copy/<lang>.json` 的 `foot.links`）；专题首页「按能力对比选模型」三张卡片（`scripts/hub_guides_entry.py` 统一生成，见下）；每个图片型号页「相关推荐」末尾一张卡片（`related_models.py` 的 `IMAGE_HUB`）；`llms.txt` 收录。对 ja ko es de 的图片型号页重新跑 `batch.py render` 后，要再跑一次 `python scripts/related_models.py`。页面上带 `aff=` 的链接统一加 `rel="sponsored"`。

## 对话大模型 API 能力分类页（/<lang>/chat-api）

规则和流程同视频页、图片页。用户 2026-12-08 要求先做中文，看效果后再决定其他语言。按能力（工具调用、结构化输出、深度思考、图片输入、音视频输入、联网搜索、百万上下文、上下文缓存、编程）把站内 12 个厂商的对话模型放在一起，每个厂商对比最近两代，同一代里的多个档位（Opus / Sonnet / Haiku 这类）一起列出，不合并。

- 数据流：调研代理 → `drafts/chat-hub/research/<厂商>.json`（被 .gitignore 忽略，复核代理改过的最终版）→ `python scripts/chat_hub_publish.py` 并入 `scripts/chat_hub_copy/data.json` → `cd scripts && python chat_hub_page.py` 生成页面并更新 sitemap。分享图 `python scripts/og_chat_hub.py`；检查 `python scripts/check_guides.py`（`SINGLES` 里已登记 `chat-api`）。
- 中文文案：`drafts/chat-hub/build_zh_static.py`（页面说明文字，改文案改这里）+ `build_zh_dynamic.py`（各厂商写作代理写在 `drafts/chat-hub/copy/<厂商>.json` 的版本卡片、能力补充、规格）→ `scripts/chat_hub_copy/zh.json`，不要直接改 zh.json。能力判定同图片页：官方写明才 `✓`，没写明一律 `—`。
- 收录规则（`chat_hub_publish.py`）：专题页存在、官方仍可调用。官方标为旧版（Legacy）但仍可调用的照常收录，页面上标「旧版」（Claude Fable 5.1 / Opus 5 / Sonnet 5，Qwen 3.8 Max / 3.7 Max / 3.6 Plus，MiniMax M3）；官方已停用（deprecated）的不收录。`doubao-seed-2-0-code-preview` 在 `DROP` 里，用户说它不会拿来写代码，不放进页面。Qwen4 Max（`qwen4-max`）用户 2026-12-09 确认已上架且比 Qwen3.8 新，作为 Qwen 最新一代，Qwen3.8 退为上一代，3.7 和 3.6 只出现在总表和价格表。站内没有它的专题页，所以名字不带链接，由 `chat_hub_publish.NO_PAGE_OK` 放行；专题页建好后从 `NO_PAGE_OK` 里去掉。官方的 qwen4-35b-a3b 站内没有，不收录。
- 「编程」一列的含义是官方明确把该型号定位为编程或智能体编程模型，不是「能不能写代码」。判定宽，各厂商几乎都有型号符合，选型卡「写代码」因此有 12 个厂商。想收紧只留官方把编程作为首要定位的型号，要改调研数据里的 `coding`。选型卡默认每个厂商只取第一个符合的最新型号，人工调整写在 `chat_hub_page.PICK_EXTRA`（同厂商追加）和 `PICK_SKIP`（去掉）：用户 2026-12-09 要求「写代码」去掉 Doubao-Seed-2.1 Pro，并把 Claude Opus 5.5 放在第二位（紧跟 Claude Fable 5.2）。
- 价格表（用户 2026-12-09 要求：官方原价和 AnyAIGC 价都写，加最低折扣，只写输入价不写输出价）：列是官方原价、AnyAIGC 价、折扣，都是每百万 Token 的基础档输入价。数据由 `python scripts/chat_hub_prices.py` 合成 `scripts/chat_hub_copy/prices.json`（进仓库），页面生成器只读它。
  - 官方原价：调研代理读厂商官方定价页写到 `drafts/chat-hub/official-prices/*.json`（被忽略；每条有出处链接、原文引文）。标准在线调用的未命中缓存输入价，不取 Batch、低优先级、限时优惠；按输入长度分档的取第一档（Claude Haiku 5.5 ≤100K、Gemini 3.1 Pro ≤200K、Qwen3.7 Plus 和 3.6 Plus ≤256K、Grok ≤200K、GPT ≤272K）。Qwen 取百炼国际站新加坡 International 范围，Kimi、GLM、MiMo、Hy4 取国际站美元价，豆包只有人民币（火山方舟在线推理常规档），页面显示 ¥ 和折合美元（按 6.7）。
  - AnyAIGC 价：模型广场里该型号可用分组中最低的一档（`drafts/pricing.json`，先 `python scripts/pricing_dump.py` 重拉）。广场没有的型号（`grok-4-20-reasoning`、`doubao-seed-2-0-mini`）退回专题页 JSON-LD 的输入价；豆包型号带日期后缀，对应关系在 `chat_hub_prices.MARKET_NAME`。
  - 折扣 = AnyAIGC 价 ÷ 官方原价，写成「约官方 X 折」；AnyAIGC 价不低于官方价的（豆包 4 个、Qwen3.8 27B、Qwen3.7 Plus、Qwen3.6 Plus、GLM-5.4）折扣列写「—」，不写折扣。DeepSeek 官方分闲时和高峰两档，折扣按高峰价算（和专题页「约官方高峰价 4 折」一致），闲时价写在原价下面。Gemini 3.8 Flash 官方 $0.75 到 2026-12-31，2027-01-01 起 $1.50，页面写当前价并在下面注明涨价日期。官方限时优惠不计入折扣，写在原价下面（`chat_hub_prices.PROMO`：Hy4 官方限时 5 折至 2026-12-31，Qwen3.7 Plus 官方标注限时 8 折、没写截止日）；到期或官方改价后要更新。MiniMax M3 官方页面标「永久半价」，取现价 $0.30。
  - 例外（用户 2026-12-09 确认）：`gpt-6-luna`、`gemini-3.8-flash` 的 AnyAIGC 价和折扣取专题页的数字（$0.0135 约官方 1.3 折，$0.1575 约官方 2.1 折），因为对应折扣的分组准备上线，广场现价还是旧分组；折扣直接读专题页标题的「约官方 X 折」。写在 `chat_hub_prices.PAGE_PRICE`，分组上线、广场价和专题页一致后从里面去掉。Gemini 3.8 Flash 官方价 2027-01-01 起涨到 $1.50，那时折扣要重算。
  - 页面不显示 `gpt-5.5`（用户 2026-12-09 说太旧了，在 `chat_hub_publish.DROP`）；`gpt-5.5-pro` 还在，是否一起去掉待用户确认。
  - 已知口径差异：专题页上的价格和模型广场当前价不总是一致（Claude、GPT 差在第 4 位小数，Gemini、Qwen、Hy4、GLM-5.4 等差异更大，GLM-5.4 的广场价 $2.1560 反而高于官方 $1.40），所以价格表以模型广场为准、不再读专题页；专题页价格是否过期另说。`chat_hub_page.token_prices` 只给 `chat_hub_prices.py` 兜底用。
- 「接口怎么调」版块（`section#endpoints`）：各厂商的模型走哪个接口，来自各型号专题页的代码示例（Claude 走 `/v1/messages`，Gemini 另有 `/v1beta/models/<型号>:generateContent`，GPT 同时支持 chat/completions 和 responses，`gpt-5.5-pro` 只支持 responses 且不支持流式输出，官方出处 developers.openai.com/api/docs/models/gpt-5.5-pro）。内容写在 `build_zh_static.py` 的 `endpoints`，新增型号或接口要同步改。
- 「去使用」：关键词默认用专题页 slug（广场按子串匹配）。`grok-4-20-reasoning`、`doubao-seed-2-0-mini` 在广场里没有单独条目，链到同系列筛选（`USE_KW`）。2026-12-08 在浏览器里逐个验证过。
- 官方能力不等于 AnyAIGC 一定透传：联网搜索、结构化输出、服务端工具（Claude web_search、DeepSeek 联网、豆包知识库）是各厂商原生接口的能力，AnyAIGC 是否透传调研读不到。总表 `lg_note` 已写明「以各型号专题页和接入文档为准」，待用户确认后可以把 `search`、`structured` 收紧。
- 官方文档的访问：docs.x.ai 已迁到 docs.grok.com；developers.openai.com 对 WebFetch 返回 403，用 `curl -x http://127.0.0.1:7897` 走系统代理能读。
- 多语言（用户 2026-12-09 要求六种语言一起上）：中文源 `scripts/chat_hub_copy/zh.json` 用 `python scripts/i18n/chat_hub_split.py split` 拆成 `static`、`models-a`、`models-b`、`texts` 四块（`drafts/chat-hub/i18n/parts/`），另有 36 个静态键直接复用图片页已复核的译文。译者写 `drafts/chat-hub/i18n/<lang>/<块>.json`，`chat_hub_split.py check <lang>` 检查，`merge <lang>` 合并成 `scripts/chat_hub_copy/<lang>.json`，`facts <lang>` 列出译文里丢了的英文词和数字。翻译和复核用 `scripts/i18n/workflows/chat-hub-i18n.js`（每种语言 4 个译者并行 + 1 个独立复核人），简报 `scripts/i18n/briefs/chat-hub.md`，整份自检 `python scripts/i18n/check_chat_hub_copy.py <lang>`（ERROR 必须 0）。改了中文文案要重新 `split`，只重译变化的块。
  - 非中文页口径同其他页：只写自助开票，不写增值税、专票、对公转账、合同；页面不能出现 group。折扣文案里的 `{n}` 在中文页是「折」数，其他语言是节省的百分比（页面生成器按语言换算）。AnyAIGC 价、官方价、折扣数字六种语言相同（`prices.json`）。
  - 非中文页读 `en/models/<slug>.html` 的 JSON-LD 兜底价格（`token_prices`），Qwen4 Max 没有专题页，价格取模型广场，名字不带链接，所有语言一样。
- 站内入口（六种语言页面都有之后接）：首页页脚 `python scripts/chat_entry_home.py`（往 `home_copy/<lang>.json` 的 `foot.links` 第 6 项插「对话大模型 API」，`home_page.py` 里同时 `foot_urls.insert(5, f'/{lang}/chat-api')`，两处必须一起加，然后 `python scripts/home_page.py` 重新生成六种语言首页）；专题首页 `python scripts/hub_guides_entry.py`（`/<lang>/models/` 首屏下面、「全部模型专题」上面一个独立板块，视频、图片、对话三张卡片并排；用户 2026-12-09 说原来叠在首屏按钮下面的三条文字提示位置和样式都不好看；卡片文字取自三个能力页自己的文案，不用再单独翻译；原来的 `video_entry_hub.py`、`image_entry_hub.py` 已停用，运行会直接退出；重新渲染专题首页后要重跑本脚本）；相关推荐 `python scripts/related_models.py`（对话型号页末尾多一张指向 `/<lang>/chat-api` 的卡片，文字读 `chat_hub_copy/entries.json` 的 `related`）；`llms.txt` 已加两行。页脚和相关推荐的短文案在 `scripts/chat_hub_copy/entries.json`（每种语言 `related`、`foot` 两项）。
- 分享图：`python scripts/og_chat_hub.py`（文案取各语言 `<lang>.json` 的 `og`），出图后核对每张的修改时间。
- 还没做：Gemini、Grok 总览页站内没有；Claude Code / Codex 接入指南页；音频能力页。

## 常见坑

- Windows 下 Python 打印中文会乱码，运行脚本前设 `PYTHONIOENCODING=utf-8`。写文件时用 `encoding='utf-8'`。
- 用 bash heredoc 写含单引号的长内容容易出错，复杂内容用 Write 工具写成文件再处理。
- Playwright 截图只能保存到仓库目录（如 `.playwright-mcp/`），交付前删掉截图。
- 改了全站文案（如模型数、注册链接）要同时改 `scripts/home_copy/<lang>.json`（再运行 `python scripts/home_page.py`，不要手改 6 个 `index.html`）、`privacy.html`、`terms.html`（改了要同步 `scripts/legal_copy/`，见上）、`README.md`、`README.en.md` 和所有专题页。
