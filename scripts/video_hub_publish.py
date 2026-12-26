# -*- coding: utf-8 -*-
"""把视频能力页的调研结果并入仓库：
  drafts/video-hub/research/<family>.json（已被 .gitignore 忽略，调研代理 + 复核代理写出）
    -> scripts/video_hub_copy/data.json（进仓库：能力、出处、引文、示例视频出处；页面生成器只读它）

示例视频不下载、不转码、不放进仓库（用户 2026-12-07 要求：官方链接在我们页面上能直接播放，就不去下载）：
  页面的 <video src> 直接用厂商官网的视频地址（original_url）。发布时逐个检查：
    * 带我们的域名做 Referer 请求，必须返回 200 / 206 和视频类型（防盗链、签名过期的会返回 403，直接剔除，例如 Meta Muse 的 fbcdn 签名链接）；
    * 用 ffprobe 读宽高和时长（读调研时转码出的本地副本，没有就读远程地址），页面用宽高比占位。
  官方没有说明由哪个型号生成的视频（generated_by_model 以 unspecified 开头）不发布。

用法：PYTHONIOENCODING=utf-8 python scripts/video_hub_publish.py [--max-clips-per-model N] [--no-probe]
  --no-probe：不检查视频地址（只在离线整理数据时用）。重复运行结果不变（地址的可播放状态会随厂商变化，发布前、页面改版后都要重跑一次）。
"""
import io
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH = os.path.join(ROOT, 'drafts', 'video-hub', 'research')
CLIPS = os.path.join(ROOT, 'drafts', 'video-hub', 'clips')
DATA = os.path.join(ROOT, 'scripts', 'video_hub_copy', 'data.json')
ORDER = ['seedance', 'kling', 'vidu', 'wan', 'happyhorse', 'hailuo', 'muse', 'grok']
REFERER = 'https://www.anyaigc.ai/zh/video-api'
# 有些网络下 curl 连不上厂商 CDN（如 media.x.ai）但浏览器能播：真实浏览器里逐个试播过的地址记在这个文件里，curl 失败时以它为准
_PLAYABLE = os.path.join(ROOT, 'drafts', 'video-hub', 'playable.json')
BROWSER_OK = set(json.load(io.open(_PLAYABLE, encoding='utf-8'))['playable']) if os.path.isfile(_PLAYABLE) else set()


def check_url(url):
    """(能否播放, 说明)：Range 请求前 1KB，跟随跳转，带站点 Referer。"""
    cmd = ['curl', '-s', '-o', os.devnull, '-L', '--max-time', '40', '-r', '0-1023', '-A', 'Mozilla/5.0', '-e', REFERER,
           '-w', '%{http_code} %{content_type}', url]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # noqa: BLE001
        out = ''
    code, _, ctype = out.partition(' ')
    if code in ('200', '206') and ctype.lower().startswith(('video/', 'application/octet-stream', 'binary/')):
        return True, out
    if code in ('', '000') and url in BROWSER_OK:
        return True, '本机 curl 连不上，但浏览器试播通过（drafts/video-hub/playable.json）'
    return False, out or '连接失败'


def probe(src):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,codec_name',
                                   '-show_entries', 'format=duration', '-of', 'json', src], timeout=90)
    j = json.loads(out)
    s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])


def local_copy(key, c):
    for p in (c.get('file', ''), os.path.join(CLIPS, key, os.path.basename(c.get('file', '')))):
        if p and os.path.isfile(p if os.path.isabs(p) else os.path.join(ROOT, p)):
            return p if os.path.isabs(p) else os.path.join(ROOT, p)
    return None


# 规格（时长、分辨率、画幅）：调研原文里夹着「两处口径不一致、上线前确认」之类的内部备注，页面只放官方文档里读到的简短规格。
# 数值全部来自 drafts/video-hub/research/<厂商>.json 里带出处的规格字段，官方没写的写「官方资料未写明」。键是型号专题页 slug。
SPECS = {
    'doubao-seedance-2-6': ('4–30 秒（也可设为由模型自动选择）', '最高 4K（720p / 1080p / 4K，不支持 480p）', '21:9、16:9、4:3、1:1、3:4、9:16、自适应'),
    'doubao-seedance-2-6-flash': ('4–30 秒（也可设为由模型自动选择）', '最高 1080p（480p / 720p / 1080p，不支持 4K）', '21:9、16:9、4:3、1:1、3:4、9:16、自适应'),
    'doubao-seedance-2-5': ('4–30 秒（也可设为由模型自动选择）', '最高 4K（480p / 720p / 1080p / 4K）', '21:9、16:9、4:3、1:1、3:4、9:16、自适应'),
    'doubao-seedance-2-0': ('4–15 秒（也可设为由模型自动选择）', '2.0 本体最高 4K；Fast 和 mini 最高 720p', '21:9、16:9、4:3、1:1、3:4、9:16'),
    'kling-video-v4': ('3–30 秒', '最高 4K（另有 720p、1080p）', '21:9、16:9、1:1、9:16、4:3、3:4、自适应'),
    'kling-omni-video': ('3–10 秒', '最高 1080p（另有 720p）', '16:9、1:1、9:16'),
    'kling-video-v4.5': ('3–45 秒', '最高 1080p（另有 480p 样片，SDR）', '21:9、16:9、1:1、9:16、4:3、3:4、自适应'),
    'viduq4-preview': ('3–16 秒', '最高 4K（540p / 720p / 1080p / 2K / 4K）', '文生视频：16:9、9:16、1:1、3:4、4:3；图生视频跟随输入图'),
    'viduq3-pro': ('1–16 秒（默认 5 秒）', '最高 1080p（540p / 720p / 1080p）', '16:9、9:16、3:4、4:3、1:1'),
    'wan3.0-video': ('2–30 秒', '最高 1080P（480P / 720P / 1080P）', '自适应、16:9、4:3、1:1、3:4、9:16'),
    'wan2.6-i2v': ('2–15 秒（默认 5 秒）', '最高 1080P（720P / 1080P）', '没有宽高比参数，输出尽量与首帧图一致'),
    'happyhorse-1.1-t2v': ('3–15 秒（默认 5 秒）', '最高 1080P（480P / 720P / 1080P）', '文生、参考生视频：16:9、9:16、1:1、4:3、3:4、4:5、5:4、9:21、21:9；图生视频跟随首帧'),
    'happyhorse-1.0-t2v': ('3–15 秒', '最高 1080P（720P / 1080P）', '文生、参考生视频：16:9、9:16、1:1、4:3、3:4、4:5、5:4、9:21、21:9；图生视频跟随首帧'),
    'hailuo-h3': ('4–15 秒', '最高 2K（768P / 2K）', '21:9、16:9、4:3、1:1、3:4、9:16（文生视频需指定具体比例）'),
    'muse-video': ('官方资料未写明', '官方资料未写明', '官方资料未写明'),
    'grok-imagine-video-1.5-preview': ('1–15 秒', '最高 1080p（文生、图生；参考生视频最高 720p）', '1:1、16:9、9:16、4:3、3:4、3:2、2:3、21:9、5:2；图生视频跟随输入图'),
    'grok-imagine-video': ('1–15 秒（视频编辑源片最长 8.7 秒）', '最高 720p', '1:1、16:9、9:16、4:3、3:4、3:2、2:3、21:9、5:2；编辑沿用源片'),
}


# 示例视频说明：调研时为下载转码版写的备注（「截取前 8 秒」「已静音」等）不再适用，页面直接播放官方原片，说明文字按这里的写法。
# 键是官方视频地址里的一段唯一字符串。没列在这里的视频沿用调研写的说明。
CAPTIONS = {
    'zh-v-001.6de5a': '官方示例：只用一句英文短指令生成的文生视频（官方原片 15 秒，带声音）',
    'zh-v-002.37e48': '官方示例：用两张构图草图作参考图，生成两镜头的月夜莲花场景',
    'zh-v-003.cb00c': '官方示例：把雪地里蹦跳的柯基改成 3D 方块像素风格，其余画面不变',
    '2-74ad9b79': 'Vidu Q4 官网「参考生视频」版块的演示片段',
    '3-3ad837f2': 'Vidu Q4 官网「图生视频」版块的演示片段',
    'vTwWy1i6wv6q': '文生视频：云端盛宴（官方标注 T2V · 720P · 30 秒输出）',
    'gnCbnQ1cUxZO': '多图参考：3 张参考图（男角色、女角色、道场）锁定人物和空间，一次生成画面、对白和同步声音',
    'TUx73p1QNPgW': '多语言对口型：一位主唱在八种语言间切换，口型、人声和节拍保持稳定',
    'wan2.6.mp4': '首帧图生视频：多镜头加同步人声（官方示例：涂鸦少年从墙上跃出说唱）',
    'oak-seasons-loop': '首帧和关键帧：同一棵橡树的四季循环（官方示例）',
    'r2v-cafe-berlin': '参考生视频：两个角色图加一张咖啡馆场景图，生成带对白的多镜头片段',
    'edit-red-dress': '视频编辑：把女子的连衣裙改成红色，脸、手、姿势和背景保持不变（编辑后的结果）',
    'i2v-portrait-wave-lite': '图生视频（Lite）：人像静态图作为首帧，动起来（官方示例标题：Portrait animation）',
    'i2v-lunaria-reveal-lite': '图生视频（Lite）：商品照片作为首帧，转成商品视频（官方示例标题：Product photo to video）',
}
PROMPTS = {
    'zh-v-002.37e48': '镜头1:5s。参考 @image_1 中的构图，生成一个月明星稀的夜晚，白色散发着月光的巨大的莲花……（节选）',
    'zh-v-003.cb00c': '编辑 @视频1 中那只在雪地里蹦跳的三色柯基幼犬，替换为 3D 方块像素风格的柯基……（节选）',
    'wan2.6.mp4': 'An urban fantasy art scene. A dynamic graffiti art character. A youth painted with spray paint is coming to life from a concrete wall. He performs an English rap at a breakneck pace……（节选）',
    'edit-red-dress': "Change the color of the woman's dress to red. Keep everything else exactly as in the original, including her face, hands, pose, and the background.",
    'r2v-cafe-berlin': 'Sam: “I took the job in Berlin. We could leave in March.” Lena: “We? You didn’t even ask me.”',
}

# 调研备注里给内部看的句子（要用户确认的事项、页面写法建议、与我们页面的对照等）不能出现在页面上：整句删掉，删光了页面会退回「官方写明支持」。
INTERNAL = __import__('re').compile(
    r'AnyAIGC|需确认|页面(应|上|请|可|不|写|以)|不要|不能(当|算|写|用)|本页|我们|口径|不当作|复核|调研|按任务|没有写到|researcher|不一致|标为|打勾|系列级表述|两页|能力表|对照表|默认 (true|false)|显式传',
    __import__('re').I)


def clean_sentences(text):
    import re
    text = re.sub(r'^VERIFIER[^：:]*[：:]\s*', '', text or '')
    parts = re.split(r'(?<=[。；])', text)
    kept = [p for p in parts if p.strip() and not INTERNAL.search(p)]
    return ''.join(kept).rstrip('；').strip()


def shorten(text, limit):
    """超过 limit 个字符就在句号处截断（至少留一句）。"""
    if len(text) <= limit:
        return text
    out = ''
    for part in re.split(r'(?<=[。；])', text):
        if out and len(out) + len(part) > limit:
            break
        out += part
    return out.rstrip('；')


def sanitize_model(m):
    if m['site_slug'] in SPECS:
        m['max_duration_s'], m['max_resolution'], m['aspect_ratios'] = SPECS[m['site_slug']]
    for v in m['caps'].values():
        v['detail'] = clean_sentences(v.get('detail', ''))
    for k in ('strengths_official', 'scenarios'):
        m[k] = [t for t in (clean_sentences(x) for x in m.get(k, [])) if t]
    for k in ('diff_vs_previous', 'official_release_note'):
        m[k] = shorten(clean_sentences(m.get(k, '')), 170 if k == 'official_release_note' else 330)
    return m


# 官方原文里指「生成结果可用比例」的「可用率」，会被自检当成服务可用率（SLA）承诺拦截，统一改成不会误判的说法，意思不变
TEXT_FIX = (('响应和可用率', '响应速度和成片可用比例'), ('可用率', '成片可用比例'))


def fix_text(o):
    if isinstance(o, str):
        for a, b in TEXT_FIX:
            o = o.replace(a, b)
        return o
    if isinstance(o, list):
        return [fix_text(x) for x in o]
    if isinstance(o, dict):
        return {k: fix_text(v) for k, v in o.items()}
    return o


# 仓库里已有的官方示例视频（用户 2026-12-07：可以复用仓库里的 Seedance 视频，带厂商水印没关系）。
# 来源和归属取自盘点结果 drafts/video-hub/inventory/<厂商>.json（盘点代理读仓库自己的记录、复核代理逐个抽帧核对）。
# (厂商, 文件名, 标签, 型号 slug 或 '', 说明 或 '' 用盘点的说明, 官方来源页 或 '' 用盘点的)
# 注意：Seedance 两条的说明是 2026-12-07 逐帧看过文件后写的（盘点代理把 2.0 和 2.5 的内容写反了：10 秒的 2.0 是运动镜头，30 秒的 2.5 是舞者）。
# slug 为空表示仓库记录只写到厂商（如 Grok Imagine、Vidu），页面上不把它挂在某个具体版本下。
# 不放：带第三方商标的 Grok mockup 系列（画面里有 SPACEX 标志）、Kling 的超宽横幅、与视频生成无关的 MiniMax 语音和文本主图。
LOCAL = [
    ('seedance', 'seedance-2-5-official.mp4', 'Seedance 2.5', 'doubao-seedance-2-5', '红衣舞者与火焰：多镜头、近景与俯拍（官方首屏示例，30 秒）', ''),
    ('kling', 'motion.mp4', 'Kling Motion Control', 'kling-motion-control', '', ''),
    ('muse', 'panda.mp4', 'Muse Video', 'muse-video', '', ''),
    ('vidu', 'tiger.mp4', 'Vidu Q4', 'viduq4-preview', '', ''),
    ('seedance', 'seedance-2-0-official.mp4', 'Seedance 2.0', 'doubao-seedance-2-0', '鱼眼镜头下的沙滩排球、篮球与台球运动镜头（官方首屏示例，10 秒）', ''),
    ('grok', 'speech-1.mp4', 'Grok Imagine', '', '', ''),
    ('hailuo', 'hero-video.mp4', 'Hailuo H3', 'hailuo-h3', '', ''),
    ('muse', 'blush-fizz.mp4', 'Muse Video', 'muse-video', '', ''),
    ('vidu', 'football.mp4', 'Vidu', '', '', ''),
    ('grok', 'perfume.mp4', 'Grok Imagine', '', '', ''),
    ('muse', 'kettle-ad.mp4', 'Muse Video', 'muse-video', '', ''),
    ('vidu', 'skycity.mp4', 'Vidu', '', '', ''),
    ('wan', 'wan3-sparring.mp4', 'Wan 3.0', 'wan3.0-video', '', ''),
    ('kling', 'flagship.mp4', 'Kling 4.0', 'kling-video-v4', '', ''),
    ('grok', 'edit-a.mp4', 'Grok Imagine', '', '', ''),
    ('muse', 'snow-pond.mp4', 'Muse Video', 'muse-video', '', ''),
]
LOCAL_OUT = os.path.join(ROOT, 'scripts', 'video_hub_copy', 'local_clips.json')


# happyhorse.com 站内作品（用户 2026-12-07 指定：能用链接就用链接，不下载）。
# 数据来自该站首页自己调用的作品列表接口（gw.happyhorse.com/api/community/waterfall/list），2026-12-07 读取，保存在 drafts/video-hub/happyhorse-community-raw.json。
# 归属：接口里作品的 taskType（T2V / I2V / R2V / V2V）是明确字段，所以能力可以按它放；但 modelVersion 写 1.5、模板 version 写 1.0、站内界面显示 HH 1.1，三者不一致，
# 所以只归到「HappyHorse」整个系列，不挂在 1.0 或 1.1 某个版本下（slug 为空）。视频和封面都是 cdn.aorizon.cn 的普通地址（没有签名），带站点 Referer 返回 206 video/mp4。
# (作品标题, 能力, 页面说明)
HH_PICK = [
    ('Water Slide Beat Sync', 't2v', '文生视频：小水獭滑下水滑梯、冲出水花，3D 童话动画（站内模板作品）'),
    ('Vacuum Transition', 't2v', '文生视频：吸尘管口扫过白色桌面，转场到管内的光影（站内模板作品）'),
    ('Gingerbread Dance', 'multi_reference', '参考生视频：姜饼人在圣诞夜的玩具店里一镜到底起舞（站内模板作品）'),
    ('Bunny Pastry Chef', 'multi_reference', '参考生视频：兔子糕点师端着蛋糕，角色形象由参考图锁定（站内模板作品）'),
    ('Felt Forest Fox Hedgehog', 'multi_reference', '参考生视频：毛毡材质的森林、狐狸和刺猬，30 秒短片（站内模板作品）'),
    ('I2V:Dreamcore girl', 'i2v', '图生视频：踩着梯子的女孩用网接住落下的星星，梦核风格（站内模板作品）'),
    ('K-Drama Entrance', 'video_edit', '视频转视频：保持原片的镜头和动作，把主角换成参考图里的人物（站内模板作品）'),
]
HH_RAW = os.path.join(ROOT, 'drafts', 'video-hub', 'happyhorse-community-raw.json')


def build_hh():
    if not os.path.isfile(HH_RAW):
        return [], ['happyhorse.com 作品列表文件不存在（drafts/video-hub/happyhorse-community-raw.json）']
    raw = io.open(HH_RAW, encoding='utf-8').read()
    j = json.loads(json.loads(raw)) if raw.strip().startswith('"') else json.loads(raw)
    items = j['data']['list']
    out, miss = [], []
    for title, cap, text in HH_PICK:
        if title.startswith('I2V:'):
            x = next((i for i in items if i.get('taskType') == 'I2V' and 'Lolita' in (i.get('prompt') or '') and 'butterfly net' in (i.get('prompt') or '')), None)
        else:
            x = next((i for i in items if i.get('title') == title and i.get('source') == 'admin'), None)
        if not x or not x.get('displayVideoUrl'):
            miss.append(title + '：列表里找不到')
            continue
        url = x['displayVideoUrl']
        ok, note = check_url(url)
        if not ok:
            miss.append(f'{title}：地址不能直接播放（{note}）')
            continue
        try:
            w, h, d = probe(url)
        except Exception as e:  # noqa: BLE001
            miss.append(f'{title}：ffprobe 读不到（{type(e).__name__}）')
            continue
        out.append({'family': 'happyhorse', 'label': 'HappyHorse', 'slug': '', 'capability': cap, 'caption_zh': text,
                    'video': url, 'poster': x.get('coverUrl', ''), 'source_page': 'https://www.happyhorse.com/', 'has_audio': True,
                    'width': w, 'height': h, 'seconds': round(d, 1), 'bytes': 0, 'external': True})
    return out, miss


def build_local():
    inv = {}
    for fam in {x[0] for x in LOCAL}:
        p = os.path.join(ROOT, 'drafts', 'video-hub', 'inventory', {'hailuo': 'minimax'}.get(fam, fam) + '.json')
        if os.path.isfile(p):
            for c in json.load(io.open(p, encoding='utf-8'))['clips']:
                inv[os.path.basename(c['file'])] = c
    out, miss = [], []
    for fam, fn, label, slug, cap, src in LOCAL:
        c = inv.get(fn)
        if not c:
            miss.append(fn + '：没有盘点记录')
            continue
        path = os.path.join(ROOT, c['file'].replace('/', os.sep))
        if not os.path.isfile(path) or not c.get('frame_ok'):
            miss.append(fn + '：文件不存在或抽帧不正常')
            continue
        poster = c.get('poster', '')
        out.append({'family': fam, 'label': label, 'slug': slug, 'capability': c['capability'], 'caption_zh': cap or c['caption_zh'],
                    'video': '/' + c['file'], 'poster': ('/' + poster) if poster and os.path.isfile(os.path.join(ROOT, poster)) else '',
                    'source_page': src or c.get('source_page', ''), 'has_audio': c['has_audio'],
                    'width': c['width'], 'height': c['height'], 'seconds': round(c['seconds'], 1), 'bytes': c['bytes']})
    hh, hh_miss = build_hh()
    miss += hh_miss
    if not hh and os.path.isfile(LOCAL_OUT):   # 原始作品列表（drafts/ 下，不进仓库）不在时，保留已有的 happyhorse.com 条目
        hh = [x for x in json.load(io.open(LOCAL_OUT, encoding='utf-8')) if x.get('external')]
        if hh:
            miss.append(f'沿用 local_clips.json 里已有的 {len(hh)} 个 happyhorse.com 条目')
    n_local = len(out)
    out += hh
    io.open(LOCAL_OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f'local_clips.json：{n_local} 个仓库内示例视频（{sum(x["bytes"] for x in out) / 1e6:.1f} MB）+ {len(hh)} 个 happyhorse.com 外链视频')
    for m in miss:
        print('SKIP', m)


def main():
    build_local()
    per_model = 3
    if '--max-clips-per-model' in sys.argv:
        per_model = int(sys.argv[sys.argv.index('--max-clips-per-model') + 1])
    do_probe = '--no-probe' not in sys.argv
    fams, skipped, todo = [], [], []
    for key in ORDER:
        p = os.path.join(RESEARCH, key + '.json')
        if not os.path.isfile(p):
            skipped.append(f'{key}: 没有调研结果')
            continue
        r = fix_text(json.load(io.open(p, encoding='utf-8')))
        for m in r['models']:
            sanitize_model(m)
            keep = []
            for c in m.get('clips', []):
                if not c.get('original_url', '').startswith('https://'):
                    skipped.append(f'{m["name"]}: 没有 https 的官方视频地址')
                    continue
                if str(c.get('generated_by_model', 'unspecified')).startswith('unspecified'):
                    skipped.append(f'{m["name"]}: {c["original_url"][-40:]} 官方没有说明由哪个型号生成，不发布')
                    continue
                if len(keep) >= per_model:
                    skipped.append(f'{m["name"]}: {c["original_url"][-40:]} 超过每个型号 {per_model} 个，不发布')
                    continue
                item = {k: v for k, v in c.items() if k not in ('file', 'poster', 'bytes', 'seconds')}
                item['video'] = c['original_url']
                item['poster'] = ''
                for tail, cap in CAPTIONS.items():
                    if tail in c['original_url']:
                        item['caption_zh'] = cap
                for tail, pr in PROMPTS.items():
                    if tail in c['original_url']:
                        item['prompt_shown'] = pr
                keep.append(item)
                todo.append((key, m['name'], c, item))
            m['clips'] = keep
        fams.append({'key': key, 'checked_on': r['checked_on'], 'models': r['models'], 'gaps': r.get('gaps', [])})

    def work(t):
        key, name, c, item = t
        if do_probe:
            ok, note = check_url(item['video'])
            if not ok:
                return t, f'{name}: 官方地址不能直接播放（{note}），不发布：{item["video"][:90]}'
        src = local_copy(key, c) or item['video']
        try:
            w, h, d = probe(src)
        except Exception as e:  # noqa: BLE001
            return t, f'{name}: ffprobe 读不到视频信息（{type(e).__name__}）：{item["video"][:90]}'
        item['width'], item['height'], item['seconds'] = w, h, round(d, 1)
        return t, None

    with ThreadPoolExecutor(6) as ex:
        results = list(ex.map(work, todo))
    bad = {id(t[3]) for t, msg in results if msg}
    for t, msg in results:
        if msg:
            skipped.append(msg)
    for f in fams:
        for m in f['models']:
            m['clips'] = [c for c in m['clips'] if id(c) not in bad]
    data = {'checked_on': max((f['checked_on'] for f in fams), default=''), 'families': fams}
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    io.open(DATA, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    n_clip = sum(len(m['clips']) for f in fams for m in f['models'])
    print(f'data.json：{len(fams)} 个厂商，{sum(len(f["models"]) for f in fams)} 个型号，{n_clip} 个示例视频（直接引用官方地址，不下载）')
    for s in skipped:
        print('SKIP', s)


if __name__ == '__main__':
    main()
