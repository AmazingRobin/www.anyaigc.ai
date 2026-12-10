# -*- coding: utf-8 -*-
"""把对话大模型能力页的调研结果并入仓库：
  drafts/chat-hub/research/<family>.json（已被 .gitignore 忽略，调研代理 + 复核代理写出）
    -> scripts/chat_hub_copy/data.json（进仓库：能力、出处、引文；页面生成器只读它）

规则同视频页、图片页：能力只写官方资料读到的，官方没写明就按不支持处理；不引用第三方站点。
收录条件：专题页存在（zh/models/<slug>.html）、官方仍可调用（status 为 current 或 legacy；deprecated 已停用的不收录）、没有被 DROP 排除。
用法：PYTHONIOENCODING=utf-8 python scripts/chat_hub_publish.py
重复运行结果不变。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH = os.path.join(ROOT, 'drafts', 'chat-hub', 'research')
COPY = os.path.join(ROOT, 'scripts', 'chat_hub_copy')
ORDER = ['claude', 'gpt', 'gemini', 'grok', 'deepseek', 'qwen', 'kimi', 'glm', 'doubao', 'minimax', 'mimo', 'hy4']
CAP_KEYS = ['tools', 'structured', 'reasoning', 'vision', 'av', 'search', 'long_context', 'cache', 'coding']
# 不收录的型号（写明原因）：
#   doubao-seed-2-0-code-preview：用户 2026-12-08 明确说它不会拿来写代码，页面上不放。
#   gpt-5.5：用户 2026-12-09 说太旧了，页面不显示（gpt-5.5-pro 还在，是否一起去掉待用户确认）。
DROP = {'doubao-seed-2-0-code-preview', 'gpt-5.5'}
# 站内还没有专题页、但价格快照里已上架的型号（用户 2026-12-09 要求加 Qwen4 Max）：照常收录，名字不带专题页链接。
#   价格取自模型广场，不依赖专题页；专题页建好后从这里去掉。
NO_PAGE_OK = {'qwen4-max'}
PRICING_SNAPSHOT = os.path.join(ROOT, 'drafts', 'pricing.json')
OFFICIAL_DIR = os.path.join(ROOT, 'drafts', 'chat-hub', 'official-prices')


def sanitize(m):
    """补齐缺的能力键（按 unknown 处理）。"""
    for k in CAP_KEYS:
        c = m.setdefault('caps', {}).setdefault(k, {'state': 'unknown', 'detail': '', 'quote': '', 'source_url': ''})
        if c.get('state') not in ('yes', 'no', 'unknown'):
            c['state'] = 'unknown'
    return m


def main():
    fams, notes = [], []
    for key in ORDER:
        p = os.path.join(RESEARCH, key + '.json')
        if not os.path.isfile(p):
            notes.append(f'{key}: 没有调研结果')
            continue
        r = json.load(io.open(p, encoding='utf-8'))
        keep = []
        for m in r['models']:
            slug = m['site_slug']
            if slug in DROP:
                notes.append(f'{slug}: DROP')
                continue
            if m.get('status', 'current') == 'deprecated':
                notes.append(f'{slug}: 官方已停用，不收录')
                continue
            if m.get('status') == 'legacy':
                notes.append(f'{slug}: 官方标为旧版但仍可用，收录并在页面上标注')
            if slug not in NO_PAGE_OK and not os.path.isfile(os.path.join(ROOT, 'zh', 'models', slug + '.html')):
                notes.append(f'{slug}: 没有专题页，不收录')
                continue
            keep.append(sanitize(m))
        if not keep:
            notes.append(f'{key}: 没有可收录的型号')
            continue
        fams.append({'key': key, 'checked_on': r['checked_on'], 'models': keep, 'gaps': r.get('gaps', [])})
    data = {'checked_on': max((f['checked_on'] for f in fams), default=''), 'families': fams}
    os.makedirs(COPY, exist_ok=True)
    io.open(os.path.join(COPY, 'data.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    print(f'data.json：{len(fams)} 个厂商，{sum(len(f["models"]) for f in fams)} 个型号')
    for n in notes:
        print('NOTE', n)


if __name__ == '__main__':
    sys.exit(main())
