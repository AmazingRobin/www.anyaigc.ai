export const meta = {
  name: 'image-hub-i18n',
  description: '图片生成 API 能力页（/<lang>/image-api）en ja ko es de 翻译：5 个译者并行，译完各配一个独立复核人',
  phases: [{ title: 'Translate', detail: '5 个译者并行' }, { title: 'Review', detail: '5 个独立复核人并行' }],
}

const BRIEF = 'scripts/i18n/briefs/image-hub.md'
const CHECK = 'scripts/i18n/check_image_hub_copy.py'
const LANGS = [
  { code: 'en', name: '英语（美式）' },
  { code: 'ja', name: '日语' },
  { code: 'ko', name: '韩语' },
  { code: 'es', name: '西班牙语（通用）' },
  { code: 'de', name: '德语' },
]

const SCHEMA = {
  type: 'object',
  properties: {
    lang: { type: 'string' },
    file: { type: 'string' },
    check_errors: { type: 'number', description: 'check_image_hub_copy.py 最后一次运行的 ERROR 数' },
    check_warnings: { type: 'number' },
    built_page: { type: 'boolean', description: '是否已成功生成 <lang>/image-api.html' },
    notes: { type: 'array', items: { type: 'string' }, description: '值得告诉主代理的事：做了哪些判断、哪些地方拿不准、改了什么（复核人必填具体改动，每条以 REVIEWER: 开头）' },
  },
  required: ['lang', 'file', 'check_errors', 'check_warnings', 'built_page', 'notes'],
}

const COMMON = `
你在 AnyAIGC 静态站仓库里工作（当前目录）。先完整读 ${BRIEF}（翻译简报，所有规则都在里面），再读 scripts/image_hub_copy/zh.json（中文源文）。
可以打开 zh/image-api.html 对照中文成品页，生成器是 scripts/image_hub_page.py（想知道某个键显示在哪里就读它）。
硬性规则：
- 只写 scripts/image_hub_copy/<lang>.json 和生成的 <lang>/image-api.html。不要改任何别的文件，尤其是 zh.json、生成器、sitemap.xml、llms.txt、AGENTS.md、其他语言的文件。不要 git commit / stash / reset / checkout。
- 不要使用浏览器工具（别的代理在用共享浏览器）。用 Bash、Read、Write、Edit、Grep。
- 不要用别的语言的翻译或机器翻译腔套话；写目标语言里母语者在技术文档和产品页里会写的句子。
- 事实和数字不能改：型号、版本、时长、分辨率、张数、日期、价格单位。拿不准就保持中文源的意思，不要自己补充。
- 生成页面的命令：cd scripts && python -c "import image_hub_page as v; v.build('<lang>')"（只生成这个语言的页面，不会改 sitemap）。
`

function translatePrompt(l) {
  return `${COMMON}
你是译者。目标语言：${l.name}（<lang> = ${l.code}）。
任务：把 scripts/image_hub_copy/zh.json 译成 scripts/image_hub_copy/${l.code}.json（先写完整文件再检查）。zh.json 很大（约 90 个顶层键，含 details、clips、models、specs 等字典），请分几段写：先 Read 全文，再用 Write 一次写完整个 JSON（缩进 1 个空格，ensure_ascii 为 false，UTF-8，换行 LF），不要省略任何键。
然后：
1. python ${CHECK} ${l.code}，ERROR 必须为 0，WARN 逐条看，能改就改（短标签太长要缩短）；
2. 生成页面并用 python scripts/check_guides.py 看 ${l.code}/image-api.html 有没有错误（其他语言页还不存在导致的「缺少语言版本」警告忽略）；
3. 通读生成的页面可见文字（可以用一个小脚本去掉标签后打印），改掉读起来像机翻的句子、过长的短标签、中英混杂。
返回结果。notes 里写你拿不准的地方。`
}

function reviewPrompt(l, r) {
  return `${COMMON}
你是独立复核人，目标语言：${l.name}（<lang> = ${l.code}）。另一个代理已经译完 scripts/image_hub_copy/${l.code}.json，汇报如下，不要信，自己查：
${JSON.stringify(r)}
你要做的（直接修改 ${l.code}.json，这是你的职责）：
1. 逐键对照 zh.json 通读译文：事实和数字是否被改动、增删；型号名、产品名是否被误翻；非中文页口径（只写自助开票，不写增值税、专票、对公转账、合同、SLA、分组）；有没有「官方示例」被错译成别的意思（示例图是各厂商官方资料里的展示图，写 official examples，不要写成 AnyAIGC 生成的）；总表图例 lg_no 的意思是「不支持（官方文档没有写明支持）」，不能翻成「未知」。
2. 语言质量：自然度、术语一致（同一概念全文同一个词）、语气一致、${l.code === 'de' ? '德语复合词和 Sie 的使用、' : ''}${l.code === 'ja' ? '敬体统一、' : ''}${l.code === 'ko' ? '합니다体统一、' : ''}${l.code === 'es' ? 'vídeo 的重音、tú/无人称统一、' : ''}${l.code === 'en' ? '美式拼写、句首大写、' : ''}短标签长度（总表列标题 caps[i][1]、按钮、角色徽标不能撑破表头）。
3. 重跑 python ${CHECK} ${l.code}（ERROR 必须 0）并重新生成页面，用小脚本打印页面可见文字再通读一遍，尤其是首屏、总表表头、选型卡片、版本对比、价格表、FAQ。
4. 对照 scripts/enterprise_copy/${l.code}.json 里的同类词（Models、Pricing、FAQ、Enterprise 等导航和按钮），本页用词要和它一致。
notes 里每条以 "REVIEWER:" 开头，写你具体改了什么、为什么。没有改动也要说明你检查了哪些方面。`
}

phase('Translate')
const out = await pipeline(
  LANGS,
  l => agent(translatePrompt(l), { label: `translate:${l.code}`, phase: 'Translate', schema: SCHEMA }),
  (r, l) => r ? agent(reviewPrompt(l, r), { label: `review:${l.code}`, phase: 'Review', schema: SCHEMA }) : null,
)
log(JSON.stringify(out.map((r, i) => ({ lang: LANGS[i].code, errors: r ? r.check_errors : null, warns: r ? r.check_warnings : null, built: r ? r.built_page : null }))))
return { results: out }
