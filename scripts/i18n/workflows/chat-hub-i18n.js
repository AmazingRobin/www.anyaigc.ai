export const meta = {
  name: 'chat-hub-i18n',
  description: '对话大模型 API 能力页（/<lang>/chat-api）en ja ko es de 翻译：每种语言 4 个译者并行（说明文字、型号卡片 a/b、能力补充和规格），译完各配 1 个独立复核人合并、生成页面并通读',
  phases: [{ title: 'Translate', detail: '5 种语言 × 4 块并行' }, { title: 'Review', detail: '5 个独立复核人：合并、生成、检查、通读、改' }],
}

const BRIEF = 'scripts/i18n/briefs/chat-hub.md'
const SPLIT = 'scripts/i18n/chat_hub_split.py'
const CHECK = 'scripts/i18n/check_chat_hub_copy.py'
const LANGS = [
  { code: 'en', name: '英语（美式）' },
  { code: 'ja', name: '日语' },
  { code: 'ko', name: '韩语' },
  { code: 'es', name: '西班牙语（通用）' },
  { code: 'de', name: '德语' },
]
const PARTS = [
  { id: 'static', what: '页面说明文字（标题、导航、首屏说明、能力说明 caps、接口说明 endpoints、选型卡片、列标题、价格说明、折扣文案、FAQ、页脚……）。另外还要写 entries.json（站内入口短文案，格式见简报）' },
  { id: 'models-a', what: '型号卡片前半（24 个型号，每个有 rel 发布说明、diff 相比上一版、str 特点、scn 场景）' },
  { id: 'models-b', what: '型号卡片后半（25 个型号，结构同上）' },
  { id: 'texts', what: '能力补充说明（details：d001…，219 条短句）和规格（specs：s01…，36 条：上下文长度、最大输出、输入类型）的去重文本' },
]

const T_SCHEMA = {
  type: 'object',
  properties: {
    lang: { type: 'string' },
    part: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    check_errors: { type: 'number', description: 'chat_hub_split.py check 最后一次运行的 ERROR 数' },
    check_warnings: { type: 'number' },
    notes: { type: 'array', items: { type: 'string' }, description: '拿不准的地方、做过的判断、采用的术语（复核人会读）' },
  },
  required: ['lang', 'part', 'files', 'check_errors', 'check_warnings', 'notes'],
}

const R_SCHEMA = {
  type: 'object',
  properties: {
    lang: { type: 'string' },
    merged: { type: 'boolean' },
    check_errors: { type: 'number', description: 'check_chat_hub_copy.py 最后一次运行的 ERROR 数' },
    check_warnings: { type: 'number' },
    built_page: { type: 'boolean' },
    guides_errors: { type: 'number', description: 'check_guides.py 里属于 <lang>/chat-api.html 的 ERROR 数' },
    notes: { type: 'array', items: { type: 'string' }, description: '每条以 REVIEWER: 开头，写具体改了什么、为什么；没有改动也要说明检查了哪些方面' },
  },
  required: ['lang', 'merged', 'check_errors', 'check_warnings', 'built_page', 'guides_errors', 'notes'],
}

const COMMON = `
你在 AnyAIGC 静态站仓库里工作（当前目录）。先完整读 ${BRIEF}（翻译简报，所有规则都在里面）。
硬性规则：
- 只写你自己负责的文件（见下）。不要改任何别的文件，尤其是 scripts/chat_hub_copy/zh.json、drafts/chat-hub/i18n/parts/ 下的中文块、生成器、sitemap.xml、llms.txt、AGENTS.md、其他语言的文件。不要 git commit / stash / reset / checkout。
- 不要使用浏览器工具（别的代理在用共享浏览器）。用 Bash、Read、Write、Edit、Grep。
- 写目标语言里母语者在技术文档和产品页里会写的句子，不要机翻腔，不要套话。
- 事实和数字不能改：型号、版本、日期、上下文长度、最大输出、价格、百分比。拿不准就保持中文源的意思，不要自己补充。
- 术语以简报「语气（按语言）」表为准；型号、厂商、平台在站内别的页面里怎么写，先 grep <lang>/models/*.html 和 <lang>/image-api.html 看一下再定，同一个概念全文只用一个词。
`

function translatePrompt(l, p) {
  const extra = p.id === 'static'
    ? `\n另外写 drafts/chat-hub/i18n/${l.code}/entries.json（格式见简报「entries.json」一节）。`
    : ''
  return `${COMMON}
你是译者。目标语言：${l.name}（<lang> = ${l.code}）。你负责的块：${p.id} —— ${p.what}。
输入：drafts/chat-hub/i18n/parts/${p.id}.zh.json（中文源，别改）。输出：drafts/chat-hub/i18n/${l.code}/${p.id}.json（结构和输入完全一致，缩进 1 个空格，ensure_ascii 为 false，UTF-8，LF；先读完整个输入，再用 Write 一次写完整个文件，不要省略任何键）。${extra}
想知道某个键显示在页面的哪里，读 scripts/chat_hub_page.py，或打开中文成品页 zh/chat-api.html 对照。
写完后运行：python ${SPLIT} check ${l.code} ${p.id}，ERROR 必须为 0，WARN 逐条看，能改就改。${p.id === 'static' ? '再对着 entries.json 的格式要求自查一遍（hub 三段、related 两项、foot 一项）。' : ''}
返回结果。notes 里写你拿不准的地方和采用的关键术语。`
}

function reviewPrompt(l, rs) {
  return `${COMMON}
你是独立复核人，目标语言：${l.name}（<lang> = ${l.code}）。4 个译者已经译完各自的块，汇报如下，不要信，自己查：
${JSON.stringify(rs)}
你的职责（直接修改文件）：
1. 合并：python ${SPLIT} merge ${l.code}（生成 scripts/chat_hub_copy/${l.code}.json）。如果它拒绝合并，说明某块有 ERROR：先改 drafts/chat-hub/i18n/${l.code}/<块>.json，再重跑 check 和 merge。合并成功后，后面的修改直接改 scripts/chat_hub_copy/${l.code}.json（译文块不再更新）。
2. 检查：python ${CHECK} ${l.code}，ERROR 必须为 0，WARN 逐条看。python ${SPLIT} facts ${l.code} 列出译文里丢了的英文词和数字，逐条判断是漏翻还是合理改写，漏了就补。
3. 生成页面：cd scripts && python -c "import chat_hub_page as v; v.build('${l.code}')"，再运行 python scripts/check_guides.py，看 ${l.code}/chat-api.html 有没有 ERROR（其他语言页还不存在导致的「缺少语言版本」警告忽略）。
4. 逐键对照 scripts/chat_hub_copy/zh.json 通读译文：事实和数字有没有被改动、增删；型号名、产品名有没有被误翻；非中文页口径（只写自助开票，不写增值税、专票、对公转账、合同、SLA、分组）；折扣文案 {n} 是不是百分比并带 %；总表图例 lg_no 的意思是「不支持（官方文档没有写明支持）」，不能翻成「未知」；hero_code 只有提示词被翻译。
5. 语言质量：自然度、术语一致（4 个译者各写一块，同一概念可能用了不同的词，统一它）、语气一致、${l.code === 'de' ? '德语复合词和 Sie 的使用、' : ''}${l.code === 'ja' ? '敬体统一、' : ''}${l.code === 'ko' ? '합니다体统一、' : ''}${l.code === 'es' ? 'vídeo 的重音、tú/无人称统一、' : ''}${l.code === 'en' ? '美式拼写、句首大写、' : ''}短标签长度（总表列标题 caps[i][1]、价格表列标题、按钮、角色徽标不能撑破表头）。用小脚本去掉标签打印生成页的可见文字，再通读：首屏、总表表头、选型卡片、接口说明、版本对比、价格表（官方原价 / AnyAIGC 价 / 折扣 的说明）、FAQ。
6. 用词要和同语言的 scripts/enterprise_copy/${l.code}.json、scripts/image_hub_copy/${l.code}.json（Models、Pricing、FAQ、Enterprise、Use it 等导航和按钮）一致。
7. 检查 drafts/chat-hub/i18n/${l.code}/entries.json：格式、语气、和 scripts/image_entry_hub.py / scripts/related_models.py 里同语言的图片页入口句式一致；有问题直接改。
notes 里每条以 "REVIEWER:" 开头，写你具体改了什么、为什么。没有改动也要说明你检查了哪些方面。`
}

phase('Translate')
const out = await pipeline(
  LANGS,
  l => parallel(PARTS.map(p => () => agent(translatePrompt(l, p), { label: `translate:${l.code}:${p.id}`, phase: 'Translate', schema: T_SCHEMA }))),
  (rs, l) => {
    const failed = PARTS.filter((p, i) => !rs[i]).map(p => p.id)
    if (failed.length) { log(`${l.code}: 这些块没有完成：${failed.join(', ')}，跳过复核`); return { lang: l.code, skipped: true, failed } }
    return agent(reviewPrompt(l, rs), { label: `review:${l.code}`, phase: 'Review', schema: R_SCHEMA })
  },
)
log(JSON.stringify(out.map((r, i) => ({ lang: LANGS[i].code, merged: r && r.merged, errors: r && r.check_errors, warns: r && r.check_warnings, built: r && r.built_page, guides: r && r.guides_errors, skipped: r && r.skipped }))))
return { results: out }
