# -*- coding: utf-8 -*-
"""对话大模型能力页的价格数据：官方输入价 + AnyAIGC 当前最低输入价 + 折扣 -> scripts/chat_hub_copy/prices.json（进仓库，页面生成器只读它）。

数据来源（都在被 .gitignore 忽略的 drafts/ 里，页面生成器不直接读）：
  drafts/pricing.json                          模型广场价格快照（先运行 python scripts/pricing_dump.py 重新拉取）
  drafts/chat-hub/official-prices/*.json       调研代理读厂商官方定价页写出的官方输入价（带出处和原文引文）

口径：
  * 只写每百万 Token 的输入价，标准在线调用的基础档（按输入长度分档的取第一档，批量、低优先级、限时优惠不算）。
  * AnyAIGC 价 = 模型广场里该型号可用分组中最低的一档，与模型广场卡片一致；广场没有这个型号时退回专题页 JSON-LD 的输入价，并在 src 里标 page。
  * 官方价是人民币的，折扣按 6.7 折算美元（用户 2026-11-25 指定的换算率，和图片价格一致）。
  * 折扣 = AnyAIGC 价 ÷ 官方价。≥ 1 的页面不写折扣（AnyAIGC 价没有低于官方价）。
  * DeepSeek 官方分闲时和高峰两档，折扣按高峰价算（和专题页「约官方高峰价 4 折」一致），闲时价单独存。
  * 官方价读不到的型号 official 为空，页面显示「—」，不估算。
用法：PYTHONIOENCODING=utf-8 python scripts/chat_hub_prices.py    重复运行结果不变（除官方价文件和广场快照有更新）。
"""
import glob
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MARKET = os.path.join(ROOT, 'drafts', 'pricing.json')
OFFICIAL_GLOB = os.path.join(ROOT, 'drafts', 'chat-hub', 'official-prices', '*.json')
DATA = os.path.join(ROOT, 'scripts', 'chat_hub_copy', 'data.json')
OUT = os.path.join(ROOT, 'scripts', 'chat_hub_copy', 'prices.json')
RMB_RATE = 6.7

# 专题页 slug 和模型广场型号名对不上的（广场的豆包型号带日期后缀；同一型号有两个日期版本时取最新的）。
MARKET_NAME = {
    'doubao-seed-2-1-pro': 'doubao-seed-2-1-pro-260915',
    'doubao-seed-2-1-turbo': 'doubao-seed-2-1-turbo-260628',
    'doubao-seed-2-0-lite': 'doubao-seed-2-0-lite-260428',
}


# 官方正在做的限时折扣（官方价按原价写，折扣单独标注，避免访客以为官方现价就是原价）。fold = 官方折扣的「折」数；until = 截止日（官方没写就不写）。
#   hy4：腾讯云 TokenHub 文档「限时折扣说明」，2026-12-31 23:59:59（北京时间）前按目录价 50% 结算（调研 2026-12-09）。
#   qwen3.7-plus：百炼定价页国际站把 $0.4 标为 Original，旁注 limited-time 20% discount，没写折后数字和截止日（调研 2026-12-09）。
PROMO = {'hy4': {'fold': 5, 'until': '2026-12-31'}, 'qwen3.7-plus': {'fold': 8}}


# AnyAIGC 价和折扣改用专题页的数字（用户 2026-12-09 确认：这两个型号折扣对应的分组准备上线，现在模型广场的最低价还是旧分组的价）。
#   折扣直接取专题页标题里的「约官方 X 折」，页面之间不会对不上；分组上线、广场价和专题页一致后，从这里去掉。
#   gpt-6-luna：专题页 $0.0135，标题 1.3 折；广场现价 $0.0616。gemini-3.8-flash：专题页 $0.1575，标题 2.1 折；广场现价 $0.4632。
PAGE_PRICE = {'gpt-6-luna', 'gemini-3.8-flash'}


def page_title_fold(slug):
    """专题页标题里的「约官方 X 折」，返回数字（1.3）；没有写就返回 None。"""
    import re
    t = io.open(os.path.join(ROOT, 'zh', 'models', slug + '.html'), encoding='utf-8').read()
    m = re.search(r'<title>[^<]*约官方 ([\d.]+) 折', t)
    return float(m.group(1)) if m else None


def market_entry(market, slug):
    name = MARKET_NAME.get(slug, slug)
    if name in market:
        return name, market[name]
    low = {k.lower(): k for k in market}   # 广场里 MiniMax 型号名是 MiniMax-M3.1-Flash，大小写和专题页 slug 不同
    if name.lower() in low:
        k = low[name.lower()]
        return k, market[k]
    return None, None


def load_official():
    got = {}
    for p in sorted(glob.glob(OFFICIAL_GLOB)):
        d = json.load(io.open(p, encoding='utf-8'))
        for slug, v in d.get('models', {}).items():
            v = dict(v)
            v['_file'] = os.path.basename(p)
            v['_checked_on'] = d.get('checked_on', '')
            got[slug] = v
    return got


def page_input_price(slug):
    """广场没有这个型号时：专题页 JSON-LD 的输入价。"""
    import chat_hub_page as cp
    return float(cp.token_prices(slug, 'en')[0])


def main():
    snap = json.load(io.open(MARKET, encoding='utf-8'))
    market = snap['models']
    data = json.load(io.open(DATA, encoding='utf-8'))
    official = load_official()
    out, notes = {}, []
    for f in data['families']:
        for m in f['models']:
            slug = m['site_slug']
            mk, me = market_entry(market, slug)
            if slug in PAGE_PRICE:
                ai, src, mk = page_input_price(slug), 'page', None
            elif me and me['lowest'].get('input') is not None:
                ai, src = me['lowest']['input'], 'market'
            else:
                ai, src, mk = page_input_price(slug), 'page', None
                notes.append(f'{slug}: 模型广场没有这个型号，AnyAIGC 价退回专题页的 {ai}')
            rec = {'market_name': mk, 'ai_input': ai, 'src': src}
            o = official.get(slug)
            if o and o.get('found') and isinstance(o.get('input_per_m'), (int, float)):
                # 官方同时给了美元价和人民币价（<slug> 和 <slug>@cn）时用美元价；只有人民币价才用人民币
                amount, cur = o['input_per_m'], o.get('currency', 'USD')
                usd = amount / RMB_RATE if cur == 'CNY' else amount
                off = {'amount': amount, 'currency': cur, 'usd': round(usd, 6), 'url': o.get('source_url', ''), 'tier_note': o.get('tier_note', ''),
                       'checked_on': o.get('_checked_on', '')}
                if o.get('input_per_m_idle') is not None:   # DeepSeek：input_per_m 是高峰价，闲时价单独存
                    off['idle'] = o['input_per_m_idle']
                if o.get('price_change_date'):               # 官方已公布的调价（Gemini 3.8 Flash 2027-01-01 起 $1.50）：input_per_m 是查证当日生效的价
                    later = next((v for k, v in o.items() if k.startswith('input_per_m_from_')), None)
                    if later is not None:
                        off['later'] = {'date': o['price_change_date'], 'amount': later}
                if slug in PROMO:
                    off['promo'] = PROMO[slug]
                rec['official'] = off
                rec['discount'] = round(ai / usd, 4) if usd else None
                if slug in PAGE_PRICE:
                    fold = page_title_fold(slug)
                    assert fold, f'{slug}: 专题页标题里没有「约官方 X 折」'
                    rec['discount'] = round(fold / 10, 4)
                    rec['discount_src'] = 'model-page-title'
            else:
                rec['official'] = None
                rec['discount'] = None
                notes.append(f'{slug}: 没有官方输入价（{(o or {}).get("caveats", "调研结果里没有这个型号")[:80]}）')
            out[slug] = rec
    res = {'market_fetched_at': snap.get('fetched_at', ''), 'rmb_rate': RMB_RATE, 'models': out}
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(res, ensure_ascii=False, indent=1) + '\n')
    n_off = sum(1 for v in out.values() if v['official'])
    print(f'prices.json：{len(out)} 个型号，{n_off} 个有官方价；广场快照时间 {res["market_fetched_at"]}')
    for n in notes:
        print('NOTE', n)


if __name__ == '__main__':
    sys.exit(main())
