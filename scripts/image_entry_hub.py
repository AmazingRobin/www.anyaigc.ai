# 专题首页（zh en ja ko es de 的 /<lang>/models/）加「图片生成 API 能力页」入口。可重复运行，结果不变。
#   1. 在首屏 .af-inner 里、.af-btns 后面插入 <!-- image-api-entry --> … <!-- /image-api-entry --> 区块
#   2. 样式（.af-entry）写在 assets/models/hub.css，页面里的 hub.css 版本号改成 CSS_V
# 重新渲染专题首页（batch.py render hub <lang> index）或重跑 hub_dark.py 后要重跑一次本脚本。
# 用法：python scripts/image_entry_hub.py [--check]
# 已停用（用户 2026-12-09 要求改版）：专题首页的能力页入口改成「按能力对比选模型」三张卡片，由 scripts/hub_guides_entry.py 统一生成。
# 再运行本脚本会把旧的文字提示和样式写回专题首页，所以直接退出。
import sys
sys.exit('已停用：请运行 python scripts/hub_guides_entry.py')
import io
import re
import sys

CSS_V = '20261207'
START = '<!-- image-api-entry -->'
END = '<!-- /image-api-entry -->'

# (句子前半, 链接文字, 句子后半)
COPY = {
    'zh': ('想按文生图、图生图、多图参考、局部重绘等能力挑图片模型？看', '图片生成 API', '能力对比'),
    'en': ('Choosing an image model by capability, such as text-to-image, image editing, multi-reference or inpainting? Compare them on the ',
           'Image generation API', ' capability page.'),
    'ja': ('テキストから画像、画像編集、複数参照、インペイントなどの機能で画像モデルを選ぶなら、', '画像生成API', 'の機能比較をご覧ください。'),
    'ko': ('텍스트-투-이미지, 이미지 편집, 다중 참조, 인페인팅 같은 기능으로 이미지 모델을 고르려면 ', '이미지 생성 API', ' 기능 비교를 확인하세요.'),
    'es': ('¿Quieres elegir un modelo de imagen por capacidades como texto a imagen, edición, referencia con varias imágenes o inpainting? Consulta la comparativa en ',
           'API de generación de imágenes', '.'),
    'de': ('Bildmodelle nach Funktionen wie Text-zu-Bild, Bildbearbeitung, Mehrfachreferenz oder Inpainting auswählen? Den Vergleich finden Sie unter ',
           'Bildgenerierungs-API', '.'),
}

CSS = """
/* 图片生成 API 能力页入口（scripts/image_entry_hub.py 维护） */
.af-entry{display:flex;align-items:baseline;gap:10px;max-width:44em;margin:28px 0 0;padding:14px 18px;border:1px solid rgba(71,180,182,.35);border-left:3px solid var(--te);border-radius:12px;background:rgba(71,180,182,.07);color:var(--mu);font-size:15px;line-height:1.7}
.af-entry-ic{flex:none;align-self:center;width:18px;height:18px;color:var(--te)}
.af-entry a{color:var(--tx);font-weight:600;text-decoration:underline;text-decoration-color:rgba(71,180,182,.6);text-underline-offset:3px;transition:color .2s ease}
.af-entry a:hover{color:var(--te)}
@media (max-width:760px){.af-entry{margin-top:22px;padding:12px 14px;font-size:14.5px}}
"""
CSS_START = '/* 图片生成 API 能力页入口（scripts/image_entry_hub.py 维护） */'

ICON = ('<svg class="af-entry-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-8 9"/></svg>')


def block(lang):
    pre, link, post = COPY[lang]
    return (f'{START}\n'
            f'        <p class="af-entry">{ICON}<span>{pre}<a href="/{lang}/image-api">{link}</a>{post}</span></p>\n'
            f'        {END}')


def patch_html(lang, s):
    s = re.sub(r'\n[ \t]*' + re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    m = re.search(r'<!-- /video-api-entry -->', s)   # 放在视频入口之后；视频入口不在就放在 .af-btns 后面
    if not m:
        m = re.search(r'(<div class="af-btns">.*?</div>)', s, flags=re.S)
    if not m:
        raise SystemExit(f'{lang}: 找不到插入位置')
    s = s[:m.end()] + '\n        ' + block(lang) + s[m.end():]
    s = re.sub(r'(/assets/models/hub\.css\?v=)[0-9a-z]+', r'\g<1>' + CSS_V, s)
    return s


def main():
    check = '--check' in sys.argv
    dirty = False
    p = 'assets/models/hub.css'
    with io.open(p, encoding='utf-8', newline='') as f:
        css = f.read()
    nl = '\r\n' if '\r\n' in css else '\n'
    base = css.split(CSS_START)[0].rstrip('\r\n')
    new_css = base + nl + CSS.replace('\n', nl).rstrip(nl) + nl
    if new_css != css:
        dirty = True
        if not check:
            with io.open(p, 'w', encoding='utf-8', newline='') as f:
                f.write(new_css)
    print('hub.css', 'changed' if new_css != css else 'same')
    for lang in COPY:
        p = f'{lang}/models/index.html'
        with io.open(p, encoding='utf-8', newline='') as f:
            s = f.read()
        crlf = '\r\n' in s
        t = patch_html(lang, s.replace('\r\n', '\n'))
        if crlf:
            t = t.replace('\n', '\r\n')
        if t != s:
            dirty = True
            if not check:
                with io.open(p, 'w', encoding='utf-8', newline='') as f:
                    f.write(t)
        print(lang, 'changed' if t != s else 'same')
    if check and dirty:
        sys.exit(1)


if __name__ == '__main__':
    main()
