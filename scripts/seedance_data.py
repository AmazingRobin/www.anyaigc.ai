"""Seedance catalog data read on 2026-11-05 (2.5 flash added 2026-11-20).

Pricing source: https://anyaigc.ai/pricing?keyword=seedance (detail drawers).
Rates are USD / 1M tokens. User confirmed using the lowest Fast/mini rates.
User confirmed on 2026-11-05: 2.0 supports 4K; mini uses the same content[]
request structure, generates one video per task, and has unlimited concurrency
by default for every user.
Official capabilities: seed.bytedance.com/zh/seedance2_0 and /zh/seedance2_5.
2026-11-20: 2.5 flash added from the catalog detail drawer (group Seedance-2,
USD / 1M tokens: 480p/720p without video input $8.330, with video input $5.117;
max 720p output). The official Seed pages do not mention flash, so its page only
states what the catalog and the docs confirm. User confirmed unlimited
concurrency and "reuse the closest documented endpoint, change only the model".
2026-12-24: 2.6 (doubao-seedance-2-6-261215) added. Prices read from the catalog detail
drawer (group Seedance-3, USD / 1M tokens): 720p 15.561 / 9.310, 1080p 17.024 / 10.241,
4K 6.916 / 4.256 (without / with reference video). No 480p. Capabilities come from the
Volcengine Ark doc https://docs.volcengine.com/docs/ark/seedance-2-5-and-2-6 (the Seed
site has no 2.6 page).
2026-12-25: 2.6 flash (doubao-seedance-2-6-flash-261215) added: 480p/720p/1080p, no 4K.
2026-12-26: re-read the catalog drawers. 2.6 and 2.6 flash now have a cheaper group (Seedance-2); the
prices below are the lowest per tier. 2.6: 720p 13.923 / 8.330, 1080p 15.232 / 9.163, 4K 6.188 / 3.808.
flash: 480p 6.188 / 3.808, 720p 5.593 / 3.332, 1080p 4.998 / 2.975. User confirmed unlimited
concurrency for 2.6 and 2.6 flash on 2026-12-26 (the 'concurrency' flag is gone; the default is True).
2.5 gets its 4K rows (catalog 5.593 / 3.451), so its lowest rate is now 3.451.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.anyaigc.ai'
REG = 'https://anyaigc.ai/register?aff=oOK7&channel=c_wpduopc9'
PRICING = 'https://anyaigc.ai/pricing?aff=oOK7&channel=c_wpduopc9'
SUPPORT = 'https://anyaigc.ai/customersupport?aff=oOK7&channel=c_wpduopc9'
DOC_CREATE_20 = 'https://docs.anyaigc.ai/en/reference/seedance/post/api/v3/contents/generations/tasks?leaf=438503106'
DOC_CREATE_25 = 'https://docs.anyaigc.ai/en/reference/seedance/post/api/v3/contents/generations/tasks?leaf=c%3A1792738852814'
DOC_QUERY_20 = 'https://docs.anyaigc.ai/en/reference/volc/api/v3/contents/generations/tasks/%7Bid%7D?leaf=438503236'
DOC_QUERY = 'https://docs.anyaigc.ai/en/reference/seedance/api/v3/contents/generations/tasks/%7Bid%7D?leaf=c%3A1792739265091'
DATE = '2026-12-26'
VER = '20261120'

SLUGS = ['seedance', 'doubao-seedance-2-6', 'doubao-seedance-2-6-flash', 'doubao-seedance-2-5', 'doubao-seedance-2-5-flash', 'doubao-seedance-2-0', 'doubao-seedance-2-0-fast', 'doubao-seedance-2-0-mini']

MODELS = {
    'doubao-seedance-2-6': {
        'name': 'Seedance 2.6', 'id': 'doubao-seedance-2-6-261215', 'min': '3.808',
        'desc_zh': '新一代旗舰视频生成模型，支持文字、图片、音频、视频参考与视频编辑、延长，单次最长 30 秒，可输出 720p、1080p 和 4K。',
        'desc_en': 'A new-generation flagship video model with text, image, audio and video references, editing and extension, clips up to 30 seconds, and 720p, 1080p and 4K output.',
        'rows': [('720p', '不含参考视频', '13.923'), ('720p', '含参考视频', '8.330'), ('1080p', '不含参考视频', '15.232'), ('1080p', '含参考视频', '9.163'), ('4K', '不含参考视频', '6.188'), ('4K', '含参考视频', '3.808')],
        'rows_en': [('720p', 'Without reference video', '13.923'), ('720p', 'With reference video', '8.330'), ('1080p', 'Without reference video', '15.232'), ('1080p', 'With reference video', '9.163'), ('4K', 'Without reference video', '6.188'), ('4K', 'With reference video', '3.808')],
        'official': 'https://docs.volcengine.com/docs/ark/seedance-2-5-and-2-6?lang=zh', 'tag': '最新', 'feature': '30 秒 · 720p–4K · 全模态参考',
    },
    'doubao-seedance-2-6-flash': {
        'name': 'Seedance 2.6 flash', 'id': 'doubao-seedance-2-6-flash-261215', 'min': '2.975',
        'desc_zh': 'Seedance 2.6 系列中速度更快、价格更低的型号，同样支持多模态参考、视频编辑与延长，单次 4–30 秒，可输出 480p、720p 和 1080p，不支持 4K。',
        'desc_en': 'The faster, lower-priced model in the Seedance 2.6 family. It supports multimodal references, video editing and extension, with 4–30 second clips at 480p, 720p and 1080p, and no 4K.',
        'rows': [('480p', '不含参考视频', '6.188'), ('480p', '含参考视频', '3.808'), ('720p', '不含参考视频', '5.593'), ('720p', '含参考视频', '3.332'), ('1080p', '不含参考视频', '4.998'), ('1080p', '含参考视频', '2.975')],
        'rows_en': [('480p', 'Without reference video', '6.188'), ('480p', 'With reference video', '3.808'), ('720p', 'Without reference video', '5.593'), ('720p', 'With reference video', '3.332'), ('1080p', 'Without reference video', '4.998'), ('1080p', 'With reference video', '2.975')],
        'official': 'https://docs.volcengine.com/docs/ark/seedance-2-5-and-2-6?lang=zh', 'tag': '高效', 'feature': '速度更快 · 480p–1080p · 全模态参考',
    },
    'doubao-seedance-2-5': {
        'name': 'Seedance 2.5', 'id': 'doubao-seedance-2-5-260628', 'min': '3.451',
        'desc_zh': '新一代多模态视频创作模型，面向长叙事、强参考、精准编辑与多语言内容。',
        'desc_en': 'A multimodal video model for long narratives, strong references, precise edits and multilingual content.',
        'rows': [('480p / 720p', '不含参考视频', '12.733'), ('480p / 720p', '含参考视频', '7.616'), ('1080p', '不含参考视频', '13.923'), ('1080p', '含参考视频', '8.330'), ('4K', '不含参考视频', '5.593'), ('4K', '含参考视频', '3.451')],
        'rows_en': [('480p / 720p', 'Without reference video', '12.733'), ('480p / 720p', 'With reference video', '7.616'), ('1080p', 'Without reference video', '13.923'), ('1080p', 'With reference video', '8.330'), ('4K', 'Without reference video', '5.593'), ('4K', 'With reference video', '3.451')],
        'official': 'https://seed.bytedance.com/zh/seedance2_5', 'tag': '最新', 'feature': '长叙事 · 强参考 · 精准编辑',
    },
    'doubao-seedance-2-5-flash': {
        'name': 'Seedance 2.5 flash', 'id': 'doubao-seedance-2-5-flash-261115', 'min': '5.117',
        'desc_zh': '字节跳动豆包推出的高效多模态视频生成模型，支持全模态音视频组合参考、有声视频生成及视频编辑延长，兼顾生成速度与多模态控制，最高支持 720p 输出。',
        'desc_en': 'An efficient multimodal video model from ByteDance Doubao. It supports combined audio and video references, video with sound, and video editing and extension, balancing speed with multimodal control, with output up to 720p.',
        'rows': [('480p / 720p', '不含参考视频', '8.330'), ('480p / 720p', '含参考视频', '5.117')],
        'rows_en': [('480p / 720p', 'Without reference video', '8.330'), ('480p / 720p', 'With reference video', '5.117')],
        'official': 'https://seed.bytedance.com/zh/seedance2_5', 'tag': '高效', 'feature': '高效生成 · 全模态参考 · 最高 720p',
    },
    'doubao-seedance-2-0': {
        'name': 'Seedance 2.0', 'id': 'doubao-seedance-2-0-260128', 'min': '2.856',
        'desc_zh': '专业级多模态创作视频模型，支持文字、图片、音频、视频参考，以及视频编辑和延长。',
        'desc_en': 'A professional multimodal video model with text, image, audio and video references, editing and extension.',
        'rows': [('480p / 720p', '不含参考视频', '8.330'), ('480p / 720p', '含参考视频', '5.117'), ('1080p', '不含参考视频', '9.163'), ('1080p', '含参考视频', '5.593'), ('4K', '不含参考视频', '4.760'), ('4K', '含参考视频', '2.856')],
        'rows_en': [('480p / 720p', 'Without reference video', '8.330'), ('480p / 720p', 'With reference video', '5.117'), ('1080p', 'Without reference video', '9.163'), ('1080p', 'With reference video', '5.593'), ('4K', 'Without reference video', '4.760'), ('4K', 'With reference video', '2.856')],
        'official': 'https://seed.bytedance.com/zh/seedance2_0', 'tag': '旗舰', 'feature': '全模态参考 · 原生音画 · 可编辑',
    },
    'doubao-seedance-2-0-fast': {
        'name': 'Seedance 2.0 Fast', 'id': 'doubao-seedance-2-0-fast-260128', 'min': '3.003',
        'desc_zh': '继承 Seedance 2.0 核心能力的快速版本，适合高频草稿与批量视频生成。',
        'desc_en': 'A faster Seedance 2.0 variant for high-frequency drafts and batch video generation.',
        'rows': [('480p / 720p', '不含参考视频', '5.096'), ('480p / 720p', '含参考视频', '3.003')],
        'rows_en': [('480p / 720p', 'Without reference video', '5.096'), ('480p / 720p', 'With reference video', '3.003')],
        'official': 'https://seed.bytedance.com/zh/seedance2_0', 'tag': '快速', 'feature': '更快生成 · 多模态 · 批量草稿',
    },
    'doubao-seedance-2-0-mini': {
        'name': 'Seedance 2.0 mini', 'id': 'doubao-seedance-2-0-mini-260615', 'min': '1.911',
        'desc_zh': '面向更广泛视频需求的高性价比型号，适合更低门槛、更高频、更规模化的应用。',
        'desc_en': 'A cost-effective model for broader video needs, lower entry barriers, higher frequency and scale.',
        'rows': [('480p / 720p', '不含参考视频', '3.185'), ('480p / 720p', '含参考视频', '1.911')],
        'rows_en': [('480p / 720p', 'Without reference video', '3.185'), ('480p / 720p', 'With reference video', '1.911')],
        'official': 'https://seed.bytedance.com/zh/seedance2_0', 'tag': '高性价比', 'feature': '低门槛 · 高频生成 · 易规模化',
    },
}
