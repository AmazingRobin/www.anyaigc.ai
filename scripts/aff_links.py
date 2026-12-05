# -*- coding: utf-8 -*-
"""给 www 站页面里指向平台主站 https://anyaigc.ai 的 <a href> 链接加推广参数 aff=oOK7&channel=c_wpduopc9。

范围（用户 2026-12-04 确认）：只加域名是 https://anyaigc.ai 的 <a href> 链接。
不加：<pre>/<code>/<script>/<style> 里的内容（接口地址示例、JSON-LD）、docs.anyaigc.ai、www.anyaigc.ai。
已带 aff= 的链接不动；重复运行结果不变。链接已有查询参数时用 & 接在后面。

跳过 privacy.html / terms.html（6 种语言）：这两页由 scripts/legal_pages.py 生成，它按精确字符串
href="https://anyaigc.ai" 把顶栏链接换成各语言首页，译文单元（scripts/legal_copy/*.json）里也带这些链接；
改了会让法务页的生成和校验失效。要加的话先改 legal_pages.py 和 legal_copy。

生成器会把链接写回旧样子：重新运行任何 *_pages.py、home_page.py、trust.py、payments.py、i18n 渲染之后，
最后再跑一次本脚本。

用法：
  PYTHONIOENCODING=utf-8 python scripts/aff_links.py            # 写回 HTML
  PYTHONIOENCODING=utf-8 python scripts/aff_links.py --check    # 只检查，有待加的链接就退出 1
"""
import collections
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = ('drafts', 'node_modules', '.git', '.playwright-mcp', '.claude', '__pycache__', '.tmp_rv_es')
SKIP_FILES = ('privacy.html', 'terms.html')
PARAM = 'aff=oOK7&channel=c_wpduopc9'
A_HREF = re.compile(r'''(<a\b[^>]*?\shref=")(https://anyaigc\.ai(?![\w.-])[^"]*)(")''', re.I)
MASK = re.compile(r'<(pre|code|script|style)\b[^>]*>.*?</\1>', re.S | re.I)


def add_param(url):
    if 'aff=' in url:
        return url
    if '#' in url:
        raise ValueError('链接带 # 片段，参数要放在 # 之前，请手工处理：' + url)
    if url.rstrip('/') == 'https://anyaigc.ai':
        return 'https://anyaigc.ai/?' + PARAM
    # 参数放在最前面：和 /register 链接、生成器里的写法一致（?aff=…&channel=…&原有参数）
    if '?' in url:
        base, query = url.split('?', 1)
        return base + '?' + PARAM + '&' + query
    return url + '?' + PARAM


def rewrite(s):
    """返回 (新文本, 改了几个链接)。<pre>/<code>/<script>/<style> 先遮住，改完再还原。"""
    held = []

    def hold(m):
        held.append(m.group(0))
        return '\x00%d\x00' % (len(held) - 1)

    masked = MASK.sub(hold, s)
    n = 0

    def sub(m):
        nonlocal n
        new = add_param(m.group(2))
        if new != m.group(2):
            n += 1
        return m.group(1) + new + m.group(3)

    out = A_HREF.sub(sub, masked)
    out = re.sub(r'\x00(\d+)\x00', lambda m: held[int(m.group(1))], out)
    return out, n


STRIP_URL = re.compile(r'''(<a\b[^>]*?\shref=")(https://anyaigc\.ai(?:/(?:console|pricing|customersupport)|/)?)\?''' + re.escape(PARAM) + r'''(?:&([^"]*))?(")''', re.I)


def strip(s):
    """add_param 的反操作：把 console / pricing / customersupport / 根地址链接上的 aff 参数去掉（注册链接不动）。
    给 scripts/i18n/build.py 用：翻译源和已存的译文、翻译记忆库都是不带参数的旧写法，
    读源页时先去掉参数，渲染完成后再用 rewrite() 补回，译文和记忆库就不会失效。"""
    held = []

    def hold(m):
        held.append(m.group(0))
        return '\x00%d\x00' % (len(held) - 1)

    masked = MASK.sub(hold, s)

    def sub(m):
        url = m.group(2)
        if url.endswith('anyaigc.ai/'):
            url = 'https://anyaigc.ai'      # 根地址：add_param 写成 https://anyaigc.ai/?…，还原成不带斜杠
        return m.group(1) + url + ('?' + m.group(3) if m.group(3) else '') + m.group(4)

    out = STRIP_URL.sub(sub, masked)
    return re.sub(r'\x00(\d+)\x00', lambda m: held[int(m.group(1))], out)


def html_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in sorted(fn):
            if f.endswith('.html') and f not in SKIP_FILES:
                yield os.path.join(dp, f)


def main(check):
    total = files = 0
    by_target = collections.Counter()
    for p in html_files():
        with open(p, encoding='utf-8', newline='') as fh:
            s = fh.read()
        new, n = rewrite(s)
        if not n:
            continue
        again, n2 = rewrite(new)
        if n2 or again != new:
            sys.exit('不幂等，已中止：' + p)
        total += n
        files += 1
        for m in A_HREF.finditer(s):
            if 'aff=' not in m.group(2):
                by_target[re.sub(r'\?.*', '', m.group(2))] += 1
        if check:
            print('待加', os.path.relpath(p, ROOT).replace(os.sep, '/'), n)
        else:
            with open(p, 'w', encoding='utf-8', newline='') as fh:
                fh.write(new)
    print(('待加' if check else '已加'), f'{total} 个链接，{files} 个文件', dict(by_target))
    if check and total:
        sys.exit(1)


if __name__ == '__main__':
    main('--check' in sys.argv)
