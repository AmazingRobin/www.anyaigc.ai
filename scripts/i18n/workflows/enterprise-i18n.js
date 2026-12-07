export const meta = {
  name: 'enterprise-i18n',
  description: '企业接入页（/<lang>/enterprise）4 种语言（ja ko es de）：译者并行翻译 scripts/enterprise_copy/en.json，译完各配一个独立复核人，都用 check_enterprise_copy.py 自检',
  phases: [{ title: 'Translate', detail: '4 个译者并行' }, { title: 'Review', detail: '4 个独立复核人并行' }],
}

const BRIEF = 'scripts/i18n/briefs/enterprise.md'
const CHECK = 'scripts/i18n/check_enterprise_copy.py'
const LANGS = [
  { code: 'ja', name: '日语', tone: '敬体（です・ます）；APIキー不带空格；「300+」写「300以上」；原文没有 about / ~ 的地方不要加「約」；行业标签用「金融」「EC・小売」这类日本企业常用的叫法。' },
  { code: 'ko', name: '韩语', tone: '합니다体技术文档语气；疑问句统一「~입니까/합니까」，祈使统一「~하세요」；「300+」写「300개 이상」；WeChat Pay 一类英文原名保留。' },
  { code: 'es', name: '西班牙语（通用，不限地区）', tone: '专业、统一用 tú 或无人称；「300+」写「más de 300」；请求用 petición；token 复数写 tokens；行业场景用西语企业常见的叫法。' },
  { code: 'de', name: '德语（通用）', tone: '统一用 Sie；复合词连写；「300+」写「über 300」；Anfrage 全文统一；按钮和短标签不超过 28 个字符；行业场景用德国企业采购常见的叫法。' },
]
const RESULT = {
  type: 'object',
  properties: { lang: { type: 'string' }, errors: { type: 'number' }, warnings: { type: 'number' }, changed: { type: 'number' }, notes: { type: 'array', items: { type: 'string' } } },
  required: ['lang', 'errors'],
}

const REF = (L) => `同一语言里已经复核过的译文（只读，用词和语气要与它们一致；先 grep 再用已有译法）：${L.code}/models/claude.html、${L.code}/index.html、${L.code}/switch/openrouter.html、scripts/switch_copy/${L.code}.json。`

const tPrompt = (L) => `你是一名${L.name}技术文档本地化译者。把企业接入页英文文案 scripts/enterprise_copy/en.json 翻译成${L.name}，写入 scripts/enterprise_copy/${L.code}.json。

先完整读 ${BRIEF}（键结构规则、不翻译的内容、特殊键、企业场景写法、口径、固定译法表、长度、风格）。再读 en.json 全文。${REF(L)}

输出文件结构与 en.json 完全相同（同样的键、同样的数组长度、同样的顺序），只把字符串的值译成${L.name}。不要创建 en.json 里没有的键（ent_cards、ent_h2、ent_sub、ent_btn1、ent_btn2、trust_cta、cc_key 都不要）。html_lang 填 ${L.code}。${L.tone}

特别注意：
- scenes 的 22 张卡片和 6 个行业标签是本页新增的内容，按当地开发者和企业采购的说法写，不逐词直译；legal documents 不要译成「契約書 / 계약서 / contrato / Vertrag」一类的词（检查脚本会拦）。
- 必须与英文完全相同的键（nav 链接、why 的图标和色类、STEP 序号和链接、tab id、场景图标、页脚链接、code、code_title）原样复制，不要动。
- hello 会被放进代码示例字符串，不能含引号、反斜杠、换行。
- 不写增值税、对公转账、合同、SLA、国内直连、24/7 客服；只写英文源文已有的事实。

你的流程：
1. 用 Write 工具直接写出完整 JSON 文件（不要写辅助脚本批量生成译文；JSON 里的双引号要转义成 \\"，HTML 标签属性里的引号也一样）。文件较大，可以先写前半再用 Edit 补后半，但最终必须是合法 JSON。
2. 运行 PYTHONIOENCODING=utf-8 python ${CHECK} ${L.code}，ERROR 必须改到 0，WARN 逐条看一遍，该改的改。
3. 自己通读一遍：像当地开发者和采购读得懂的文档，不是逐词直译；意思必须与英文一致；不添加原文没有的承诺、数字、功能。

范围：只写 scripts/enterprise_copy/${L.code}.json。不要改其他文件（尤其不要改 en.json、zh.json、std.json），不要运行任何生成脚本，不要 git commit，不要自己再开其他代理。
最后一步调用 StructuredOutput：lang、errors（最终 ERROR 数）、warnings、changed（0）、notes（真正需要人判断的地方，以及本页新出现的词你选了什么译法，最多 4 条）。`

const rPrompt = (L) => `你是${L.name}的独立复核人，没有参与翻译。目标：把 scripts/enterprise_copy/${L.code}.json 复核到可以直接上线。

先读 ${BRIEF}。对照 scripts/enterprise_copy/en.json（源文）逐条检查。${REF(L)}直接修改 scripts/enterprise_copy/${L.code}.json 里确有问题的值（不要改键、不要改数组长度、不要改 <code> 内容、占位符和必须与英文相同的键）。

六个角度逐项检查：
- fact：数字（300+、5M、$1、模型 ID、URL）、工具名、占位符、能力描述与英文一致；没有新增或漏掉的事实、承诺；没有 SLA、国内直连、增值税、对公转账、合同、24/7 客服；发票只写「在控制台自助开具」；没有评价竞品。
- context：像${L.name}母语者写的开发者和采购文档，不是翻译腔；语气和敬体全文一致；title、h1、desc、keywords 里有当地开发者和采购会搜的词；h1_a/h1_b、hero_h2_a/hero_h2_b、models_h2a/models_h2b 两段拼起来通顺。
- term：与简报固定译法表和对应语言的已有页面一致；同一概念全文只用一个词（API key、Base URL、model ID、token、console、top up、quota、invoice）。
- residue：没有漏译整句、没有英文残留（品牌名、技术词除外）、没有其他语言混入；检查脚本的「和英文原文完全相同」警告逐条看。
- length：title、desc 长度合规；nav、foot_cols 栏目名够短（手机顶栏很窄）；按钮文字不过长；og.* 文字够短（分享图上放得下）；hello 不含引号和反斜杠。
- scenes：22 张卡片（t、d、h）和 6 个行业标签读起来像当地企业场景方案，而不是机翻：标题是当地企业里实际会叫的场景名，说明和亮点句式自然；没有添加客户案例、数字、效果承诺；没有「契約書 / 계약서 / contrato / Vertrag」一类被禁用的词（legal documents 要用「法律文書 / 법률 문서 / documentos legales / Rechtsdokumente」）。

改完运行 PYTHONIOENCODING=utf-8 python ${CHECK} ${L.code}，ERROR 必须为 0。范围：只改 scripts/enterprise_copy/${L.code}.json。不要改其他文件，不要运行任何生成脚本，不要 git commit，不要自己再开其他代理。
最后一步调用 StructuredOutput：lang、errors（最终 ERROR 数）、warnings、changed（你改了多少个值）、notes（改动要点和真正需要人判断的地方，最多 6 条）。`

phase('Translate')
const t = await parallel(LANGS.map(L => () => agent(tPrompt(L), { label: `translate:${L.code}`, phase: 'Translate', schema: RESULT })))
phase('Review')
const ready = LANGS.filter((L, i) => t[i])
const r = await parallel(ready.map(L => () => agent(rPrompt(L), { label: `review:${L.code}`, phase: 'Review', schema: RESULT })))
return { translate: t.filter(Boolean), review: r.filter(Boolean) }
