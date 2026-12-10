# -*- coding: utf-8 -*-
"""首页页脚（六种语言）加「对话大模型 API」链接。可重复运行，结果不变。

做两件事：
  1. 把 scripts/chat_hub_copy/entries.json 里各语言的 foot 文字插进 scripts/home_copy/<lang>.json 的 foot.links，
     位置在「图片生成 API」后面（第 6 项）；已经是 11 项就跳过。
  2. 提醒 scripts/home_page.py 里要有 foot_urls.insert(5, f'/{lang}/chat-api')，没有就报错（链接和文字必须同时加，否则页脚链接和文字错位）。
之后运行 python scripts/home_page.py 重新生成六种语言的首页（不要手改 index.html）。
用法：python scripts/chat_entry_home.py [--check]
"""
import io
import json
import sys

LANGS = ('zh', 'en', 'ja', 'ko', 'es', 'de')
IDX = 5            # foot.links 里新链接的位置：模型专题、迁移、企业、视频、图片、〔对话〕、模型广场……
BEFORE = 10        # 加之前的链接数


def main():
    check = '--check' in sys.argv
    with io.open('scripts/chat_hub_copy/entries.json', encoding='utf-8') as f:
        entries = json.load(f)
    missing = [l for l in LANGS if l not in entries]
    if missing:
        sys.exit(f'entries.json 里还没有这些语言：{missing}，六种语言必须一起加，否则页脚会错位')
    hp = io.open('scripts/home_page.py', encoding='utf-8').read()
    if "foot_urls.insert(5, f'/{lang}/chat-api')" not in hp:
        sys.exit("scripts/home_page.py 里还没有 foot_urls.insert(5, f'/{lang}/chat-api')，先加上再运行")
    dirty = False
    for lang in LANGS:
        p = f'scripts/home_copy/{lang}.json'
        with io.open(p, encoding='utf-8', newline='') as f:
            raw = f.read()
        c = json.loads(raw)
        links = c['foot']['links']
        if len(links) == BEFORE + 1:
            if links[IDX] != entries[lang]['foot']:
                print(lang, '页脚文字和 entries.json 不一致：', links[IDX], '/', entries[lang]['foot'])
                dirty = True
            else:
                print(lang, 'same')
            continue
        if len(links) != BEFORE:
            sys.exit(f'{lang}: foot.links 有 {len(links)} 项，不是预期的 {BEFORE} 或 {BEFORE + 1}')
        links.insert(IDX, entries[lang]['foot'])
        dirty = True
        print(lang, 'inserted', entries[lang]['foot'])
        if not check:
            with io.open(p, 'w', encoding='utf-8', newline='') as f:
                f.write(json.dumps(c, ensure_ascii=False, indent=1) + '\n')
    if check and dirty:
        sys.exit(1)


if __name__ == '__main__':
    main()
