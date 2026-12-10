# -*- coding: utf-8 -*-
"""把译者写的 drafts/chat-hub/i18n/<lang>/entries.json（复核人已改过）校验后并入 scripts/chat_hub_copy/entries.json。可重复运行。

entries.json 结构：{"<lang>": {"related": [卡片名, 按钮文字], "foot": 页脚链接文字}}
（专题首页的入口不再用文字提示，改成三张卡片，文字取自三个能力页自己的文案，见 hub_guides_entry.py；译者留下的 hub 键直接忽略。）
中文（zh）由人工维护，本脚本不动它。非中文页不能出现增值税、对公转账、合同、SLA、分组、group，也不能混入汉字（ja 允许汉字，ko 不允许）。
用法：python scripts/chat_entry_merge.py [lang ...]     缺省处理 en ja ko es de
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'i18n'))
import check_home_copy as hc  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'scripts', 'chat_hub_copy', 'entries.json')
LANGS = ('en', 'ja', 'ko', 'es', 'de')
HAN = re.compile(r'[一-鿿]')
KANA = re.compile(r'[぀-ヿ]')
HANGUL = re.compile(r'[가-힯]')
GROUP = re.compile(r'\bgroups?\b', re.I)


def problems(lang, e):
    out = []
    if sorted(e) != ['foot', 'related']:
        return [f'键必须正好是 related / foot，实际 {sorted(e)}']
    if not (isinstance(e['related'], list) and len(e['related']) == 2 and all(isinstance(x, str) and x.strip() for x in e['related'])):
        out.append('related 必须是 [卡片名, 按钮文字]')
    if not (isinstance(e['foot'], str) and e['foot'].strip()):
        out.append('foot 必须是非空文字')
    flat = []
    for v in e.values():
        flat.extend(v if isinstance(v, list) else [v])
    for t in flat:
        if not isinstance(t, str):
            continue
        if hc.BAD.search(t):
            out.append(f'含禁用说法：{hc.BAD.search(t).group(0)}')
        if GROUP.search(t):
            out.append(f'含 group：{t!r}')
        if lang == 'ko' and (HAN.search(t) or KANA.search(t)):
            out.append(f'韩文页混入汉字或假名：{t!r}')
        if lang in ('en', 'es', 'de') and (HAN.search(t) or KANA.search(t) or HANGUL.search(t)):
            out.append(f'混入东亚文字：{t!r}')
        if '<' in t or '>' in t:
            out.append(f'不能含 HTML 标签：{t!r}')
    if lang == 'ja' and HANGUL.search(' '.join(x for x in flat if isinstance(x, str))):
        out.append('日文页混入韩文')
    if isinstance(e.get('foot'), str) and len(e['foot']) > 40:
        out.append('foot 太长，页脚是一排短链接')
    return out


def main():
    langs = sys.argv[1:] or list(LANGS)
    with io.open(OUT, encoding='utf-8') as f:
        cur = json.load(f)
    bad = 0
    for lang in langs:
        p = os.path.join(ROOT, 'drafts', 'chat-hub', 'i18n', lang, 'entries.json')
        if not os.path.isfile(p):
            print(f'[{lang}] 没有 {os.path.relpath(p, ROOT)}')
            bad += 1
            continue
        with io.open(p, encoding='utf-8') as f:
            e = json.load(f)
        e.pop('hub', None)   # 旧格式里的专题首页提示句，已不用
        pr = problems(lang, e)
        for x in pr:
            print(f'ERROR [{lang}] {x}')
        if pr:
            bad += 1
            continue
        cur[lang] = e
        print(f'[{lang}] ok  related={e["related"]}  foot={e["foot"]!r}')
    order = ['zh', 'en', 'ja', 'ko', 'es', 'de']
    cur = {k: cur[k] for k in order if k in cur}
    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(cur, ensure_ascii=False, indent=1) + '\n')
    print('已写入', os.path.relpath(OUT, ROOT), '：', ', '.join(cur))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
