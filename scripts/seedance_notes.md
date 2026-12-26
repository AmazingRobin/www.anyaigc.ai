# Seedance 专题页数据说明

核对日期：2026-11-05。站内 slug 统一小写：`seedance`，四个型号页沿用需求中的 `doubao-seedance-*`。

价格来自 [AnyAIGC 模型广场](https://anyaigc.ai/pricing?keyword=seedance)的模型详情抽屉，单位全部是 USD / 1M tokens。用户于 2026-11-05 确认统一展示 Fast / mini 的最低一套价格，页面不显示令牌分组名称。

| 型号 | AnyAIGC model |
| --- | --- |
| Seedance 2.5 | `doubao-seedance-2-5-260628` |
| Seedance 2.5 flash | `doubao-seedance-2-5-flash-261115` |
| Seedance 2.0 | `doubao-seedance-2-0-260128` |
| Seedance 2.0 Fast | `doubao-seedance-2-0-fast-260128` |
| Seedance 2.0 mini | `doubao-seedance-2-0-mini-260615` |

请求路径均由模型广场确认：`POST /api/v3/contents/generations/tasks`。

## 用户确认的接口事实（2026-11-05）

1. Fast 最低价格为不含视频输入 $6.664、含视频输入 $3.927 / 1M tokens；mini 为 $4.165、$2.499 / 1M tokens。
2. Seedance 2.0 的 4K 当前可调用，单价为不含参考视频 $4.760、含参考视频 $2.856 / 1M tokens。示例继续使用 720p，页面与 FAQ 明确写明 4K 可用。
3. mini 使用相同的 `content[]` 请求结构，一次任务生成 1 条视频，所有用户默认享有不限并发。中英文 cURL / Python 示例均使用 mini 自己的模型名 `doubao-seedance-2-0-mini-260615`。

页面中的待确认提示已移除；公开文档缺少的上述说明以本次用户确认补足。

接口文档：

- [2.0 / Fast 创建任务](https://docs.anyaigc.ai/en/reference/seedance/post/api/v3/contents/generations/tasks?leaf=438503106)
- [2.0 查询任务](https://docs.anyaigc.ai/en/reference/volc/api/v3/contents/generations/tasks/%7Bid%7D?leaf=438503236)
- [2.5 创建任务](https://docs.anyaigc.ai/en/reference/seedance/post/api/v3/contents/generations/tasks?leaf=c%3A1792738852814)
- [2.5 查询任务](https://docs.anyaigc.ai/en/reference/seedance/api/v3/contents/generations/tasks/%7Bid%7D?leaf=c%3A1792739265091)

查询文档的成功示例明确使用 `status: "succeeded"`、`content.video_url`、`usage.completion_tokens` 和 `usage.total_tokens`。不推测其他状态枚举，Python 代码检查成功、错误对象和总等待超时；不进行付费生成测试。

## Seedance 2.5 flash（2026-11-20 新增）

核对日期：2026-11-20。slug `doubao-seedance-2-5-flash`，页面标题名 Seedance 2.5 flash。

- 价格来自 [AnyAIGC 模型广场](https://anyaigc.ai/pricing?keyword=seedance)模型详情抽屉（分组 Seedance-2，按量计费，USD / 1M tokens，仅一档分辨率）：480p / 720p 不含视频输入 $8.505，包含视频输入（含参考视频）$5.225。起步价 $5.225。模型广场标注最高支持 720p 输出，页面不写 1080p。
- 用户确认：并发不限、所有用户默认享有；接口「沿用文档里最接近的接口，只换模型名」。flash 的创建与查询任务沿用 2.5 文档（链接见上，`seedance` 平台，请求体 model 填 `doubao-seedance-2-5-flash-261115`）。示例只用 `content[]`、`model`、`resolution`（720p）、`duration`、`ratio`、`generate_audio`、`watermark` 这些 2.0 / 2.5 文档共有的字段。
- 官方来源：[Seedance 2.5 官网](https://seed.bytedance.com/zh/seedance2_5)全文没有出现 flash，WebSearch 也没有查到 flash 的官方说明，所以页面只写模型广场描述和文档能证实的内容，不写官方发布日期、语言数、时长上限等。首屏视频沿用 2.5 官方视频并标「系列能力参考」，不称为 flash 生成。
- 待用户确认：flash 是否支持 2.5 文档里的 `duration` 4–30 / -1、`output_format`、`omni_reference_task_type`、`ratio="adaptive"`；flash 是否有独立的官方说明页；是否需要写发布日期。

## Seedance 2.6（2026-12-24 新增）

slug `doubao-seedance-2-6`，模型 ID `doubao-seedance-2-6-261215`，六种语言都有页面。

- **价格**（模型广场详情弹窗，分组 Seedance-3，USD / 1M tokens，没有 480p）：720p 15.561 / 9.310，1080p 17.024 / 10.241，4K 6.916 / 4.256（不含 / 含参考视频），起步价 4.256。4K 比 1080p 便宜，官方价（火山方舟 31 / 77 元）也是这样，页面有一句说明。AnyAIGC 价约为官方价按 ¥6.7 折算的 1.5 倍，**不能写「约官方 X 折」**，标题和描述只写起步价。
- **能力事实**只取自火山方舟文档 https://docs.volcengine.com/docs/ark/seedance-2-5-and-2-6 （2026-12-22 更新）：720p / 1080p / 4K，4–30 秒或 -1，参考素材 30 图 / 10 视频 / 10 音频，编辑与延长，11 种语言，不支持样片模式，视频链接保存 24 小时。Seed 官网没有 2.6 页，模型广场描述里的「真 4K、原生音、强编辑、久续航」在官方页面搜不到，**页面不写这四个词**。
- **并发和一次产出条数没有确认**：2.6 页（六种语言）都不写「并发不限」，生成器里 `MODELS[...]['concurrency'] = False` 控制，确认后改成 True（或删掉这个键）并重新生成。2.0 / 2.5 / flash / Fast / mini 仍写不限并发。
- **接口**：AnyAIGC 文档（docs.anyaigc.ai）没有 2.6，`model` 枚举里也没有；示例按 2.5 的路径和 `content[]` 结构，只换 model，字段只用 2.5 和官方文档共有的。文档页链接仍指向 2.x 合并页。
- 首屏视频沿用 2.5 官方视频，标「系列能力参考」，官方没有标明「由 2.6 生成」的视频。
- Flash 版（`doubao-seedance-2-6-flash-261215`）2026-12-25 模型广场上架，页面见下一节。
- 2.5 补了 4K 两行（5.593 / 3.451），起步价由 7.616 改为 3.451；`seo_specs_data.json` 里 2.5 的「不支持 4K」同步改掉。

## Seedance 2.6 flash（2026-12-25 新增）

slug `doubao-seedance-2-6-flash`，模型 ID `doubao-seedance-2-6-flash-261215`，六种语言都有页面，zh/en 在 `SLUGS` 里排在 2.6 之后。

- **价格**（模型广场详情弹窗，分组 Seedance-2，USD / 1M tokens，不含 / 含参考视频）：480p 6.188 / 3.808，720p 5.593 / 3.332，1080p 4.998 / 2.975，没有 4K。起步价 2.975。弹窗里还有 Seedance-3 分组（每档约高 10.5%），页面不写分组名，取各档最低价。**flash 的分辨率越高越便宜**（旗舰 2.6 的 4K 也比 720p 便宜），这是弹窗原样，没有向平台核实过标签是否配错；页面只写「三档单价各不相同，请按价格表选」。
- **旗舰 2.6 的价格 2026-12-26 已更新**（用户确认）：弹窗里 2.6 多了 Seedance-2 分组，页面改取各档最低价：720p 13.923 / 8.330，1080p 15.232 / 9.163，4K 6.188 / 3.808，起步价 3.808（原 Seedance-3 价 15.561 / 9.310 / 17.024 / 10.241 / 6.916 / 4.256）。改动面：`seedance_data.py` 的 2.6 条目，zh/en/ja/ko/es/de 的 2.6 页、概览页价格表和 JSON-LD、所有 Seedance 页的「同系列」卡片、专题首页卡片、`video-api` 和企业页。
- **能力事实**取自火山方舟文档 https://docs.volcengine.com/docs/ark/seedance-2-5-and-2-6?lang=zh 和价格页 https://docs.volcengine.com/docs/ark/model-pricing?lang=zh：480p / 720p（8bit）/ 1080p（10bit、H.265），**不支持 4K**，4–30 秒或 -1，参考素材 10 张图 / 5 段视频 / 5 段音频（旗舰 30 / 10 / 10），不支持样片模式。官方对 flash 的定位只有一句「速度更快，价格更低」（方舟模型详情页）。**「高频、批量、轻量」来自 AnyAIGC 弹窗描述，不是官方原文，页面不写**，也不写「速度翻倍」之类没有数据的话。
- **官方限时 8 折**（只对 flash，企业到 2027-01-31，个人到 2027-01-14）：页面不写，也没有折算官方折扣。
- **接口文档**：docs.anyaigc.ai 今天已有 2.6 和 2.6 flash，但**只在 `GET /api/docs/public/apifox/leaves?keys=438503106,438503236` 里**，规格接口 `/api/docs/public/specs/...` 是旧版，读它会误判成「没有 2.6」（12-24 的结论就是这么来的）。以 leaves 为准。flash 的请求体可以沿用 2.5 的只换 model；`output_format` 文档只列 2.5 系列，**flash 页的说明不写 output_format**；不写 `draft`、`width`、`height`。
- **文档链接**：新页（含 2.6 flash）用 `DOC_CREATE_20`、`DOC_QUERY_20`（leaf 438503106 / 438503236，有效）。`DOC_CREATE_25`、`DOC_QUERY`（`c:` 开头的 leaf）已失效，`DOC25_SLUGS` 里的 2.5、2.5 flash、2.6 页仍指向它们，查询链接是空壳，**这次没有改旧页**，待用户决定。
- **并发：用户 2026-12-26 确认 2.6 和 2.6 flash 都是所有用户默认不限并发**，和 2.5 一样；`MODELS` 里的 `concurrency` 标记已删除（默认 True）。一次任务产出条数仍没有确认，页面写「一次提交返回一个任务」。
- 首屏视频沿用 2.5 官方视频，标「系列能力参考」；官方没有任何标注「由 2.6 flash 生成」的视频，Seed 官网也没有 flash 页（`/zh/seedance2_6_flash` 渲染后 404）。
- 专题首页卡片：`python scripts/seedance26_flash_register.py --langs=...`（文案在 `seedance_26_flash_hub_cards.json`，已有卡片时重跑会按 JSON 刷新说明和标签；`--check` 校验）。
- 能力页和企业页：`video_hub_copy/data.json` 加了 flash（`extra`，不进「最近两个版本」）、`video_hub_page.py` 的 `UNIT_KEY` / `USE_KW`、`video_hub_publish.py` 的 `SPECS`、六个语言 json 的 `details`、`enterprise_copy/matrix.json`；这些改动已落到 `{lang}/video-api.html` 和 `{lang}/enterprise.html`。
- 翻译：系列名 `seedance26f`，简报 `scripts/i18n/briefs/seedance-2-6-flash.md`。流程里 `batch.py prepare` 的 slug 范围会改变 union 编号，改完先对全部 Seedance 页重新 `prepare`，把本批 `todo/`、`out_parts/` 里已复核的译文用 `tm-save` 或手工写进 `tm-<lang>.json`，再 `tm-fill`，否则 `consolidate` 会把旧编号的 `*-all.json` 套到新 union 上，译文整体错位（这次踩到过，校验报 99 个错误，已用「先把旧 all.json 挪开再重建」解决）。
- `sitemap_lastmod.py` 会把 320 个页面的日期改成 12-24，这次没有运行；`video_hub_page.py` 和 `enterprise_page.py` 会把企业页 lastmod 从 12-07 写回 12-05，已手工改回今天。

### 新增型号时的流程（不要整体重跑 seedance_pages.py / seedance_register.py）

`seedance_pages.py` 的 `main()` 会让 12 个旧页退回旧口径（海外口径、语言菜单、hreflang、相关推荐都丢，check_topics 报错）；`seedance_register.py` 会把专题首页 ItemList 的 position 弄乱、日期倒退。做法：

1. 改 `seedance_data.py`（SLUGS、MODELS）和 `seedance_pages.py` 里该型号的分支。
2. 在 `drafts/` 里用 `page()` 生成改动前后的 zh/en 全部页面（`drafts/seedance-2-6/tmp/gen_pages.py` 是现成的写法，只写到 drafts）。新页直接拷进 `zh|en/models/`，旧页用 `git merge-file 已提交页 改动前输出 改动后输出` 三方合并。注意 git 的 autocrlf：合并前先用 `git show HEAD:<页面>` 取 LF 版本。
3. 新页只带 slug 跑：`seo_unique_specs.py`、`trust.py`、`payments.py`（不带 slug 会改一批旧页）。没有 slug 参数的 `seo_*.py`、`related_models.py` 先在沙箱副本里预演。
4. `i18n/overseas.py`、`china_faq.py`、`china_body.py` 带前缀；翻译走 `batch.py prepare seedance26 <7 个 slug>` → `tm-fill` → `tm-chunks 3300`（块不要超过约 5000 字符）→ 译者 / 复核人用不同代理 → `merge_patches` → `validate` → `render`。
5. 专题首页：`python scripts/seedance26_register.py --langs=zh,en`，新语言先在 `scripts/seedance_26_hub_cards.json` 填卡片文案再加 `--langs=ja,ko,es,de`；`--check` 校验。再跑 `i18n/register.py`、`relink_home.py`、`org_logo.py`、`related_models.py`、`og_seedance.py --only=... --langs=...`、`video_hub_page.py`、`enterprise_page.py`。

## 再生成

```powershell
$env:PYTHONIOENCODING='utf-8'
python scripts/seedance_pages.py   # 不要整体重跑，见上面「新增型号时的流程」。原注意：会覆盖 ja/ko/es/de 已加的语言菜单与 hreflang，已有页用 git merge-file 合并，不要直接整体重跑
python scripts/seedance_register.py
python scripts/payments.py
python scripts/trust.py
python scripts/check_topics.py
# 先运行 python scripts/preview.py，再生成分享图
python scripts/og_seedance.py
```

品牌图标使用现有的 `bytedance-color.svg`（lobe-icons 固定 1.98.0）。官网风格参考的颜色为 `#f8f8f8`、`#eff0f3`、`#212121`，型号页首屏为深色电影感背景与白色半透明胶囊按钮；使用本地系统字体。按用户本次要求，首屏改用从模型官网获取的官方视频，替换原 CSS 抽象画面。


## 官方首屏素材（2026-11-05）

- `assets/models/seedance/seedance-2-0-official.mp4`：来自 [Seedance 2.0 官网](https://seed.bytedance.com/zh/seedance2_0)首屏，1280×720，约 10 秒，保留原音轨。用于 2.0 / Fast / mini 页面；后两者标明「系列能力参考」，不称为 Fast 或 mini 生成。
- `assets/models/seedance/seedance-2-5-official.mp4`：来自 [Seedance 2.5 官网](https://seed.bytedance.com/zh/seedance2_5)首屏，1280×720，约 30 秒。保留完整时长与音轨，H.264 / AAC 压缩到约 6.5 MB，用于总览与 2.5 页面。
- 对应 `.webp` 封面从视频帧提取，视频按原始 16:9 比例呈现，不裁切。
- 素材本地托管，页面显示来源与字节跳动版权说明；提供原生播放控件、内联播放，点击后播放，不自动播放。
