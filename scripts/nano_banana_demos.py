# -*- coding: utf-8 -*-
"""Nano Banana 3 专题页的演示动画：把 Google 官方素材转成站内短视频 + 封面（assets/models/nano-banana/nb3-demo-*.mp4 / .webp），并写 scripts/nano_banana_demos.json。
用法：python scripts/nano_banana_demos.py        （需要 drafts/nano-banana-3/anim/raw/ 里的原件，和 ffmpeg；重复运行结果相同）
      python scripts/nano_banana_demos.py --hero  只重做首屏的三个视频（读 scripts/nano_banana_hero.json：用哪个官方片段、截取哪一段、怎么裁成 16:9）

素材来源（官方页面都写明了是 Nano Banana 3，原件在 drafts/nano-banana-3/anim/raw/，被 .gitignore 忽略）：
  - 03-precision-editing-light.webm   deepmind.google 「Refine without starting over」，画面里印着 Created with Nano Banana 2.1 / 3，原样转码
  - 39-geminiapp-editing-combo.mp4    blog.google「Introducing Nano Banana 3 and a fresh new image experience in Gemini」，截取 15s 到 28s 的海报改字部分
  - seq-interactive-editing/*.jpg     deepmind.google 交互演示「Edit just the part you want」预生成的 14 张图（页脚注明 Screen images simulated using pre-generated Nano Banana 3 outputs）
  - seq-brand-fonts/*.jpg             同页「Stay on brand」预生成的 16 张图
  - seq-layers/*.png + 01-layers-poster.webp   同页「Split any image into layers」的 9 个图层和合成图
后三组官方页面是点选切换的静图，这里按顺序拼成短视频并加一行中文标签，页面上写明是官方预生成结果、仅作示意。
所有视频：无声音、15fps、H.264、宽 960（官方原视频 03 为 1280），封面是同名 webp。
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'drafts', 'nano-banana-3', 'anim', 'raw')
OUT = os.path.join(ROOT, 'assets', 'models', 'nano-banana')
CONF = os.path.join(ROOT, 'scripts', 'nano_banana_demos.json')
FONT = 'C:/Windows/Fonts/msyh.ttc'
W, H, FPS = 960, 540, 15


def run(cmd):
    subprocess.run(cmd, check=True)


def load(path, size=(W, H)):
    return Image.open(path).convert('RGB').resize(size, Image.LANCZOS)


def checker(size, cell=24):
    im = Image.new('RGB', size, (246, 247, 249))
    d = ImageDraw.Draw(im)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(222, 225, 230))
    return im


def label(im, text):
    """左下角一行标签：半透明深色底 + 白字"""
    im = im.copy().convert('RGBA')
    f = ImageFont.truetype(FONT, 26)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    pad = 12
    x, y = 24, im.height - 24 - (b - t) - pad * 2
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([x, y, x + (r - l) + pad * 2, y + (b - t) + pad * 2], radius=14, fill=(14, 15, 18, 200))
    od.text((x + pad - l, y + pad - t), text, font=f, fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, ov).convert('RGB')


def blend(a, b, t):
    return Image.blend(a, b, t)


def encode(frames, name):
    """frames: PIL 图片列表（同尺寸）→ mp4（无声）+ 封面 webp（取第一帧）"""
    mp4 = os.path.join(OUT, name + '.mp4')
    w, h = frames[0].size
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '28', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', mp4],
                         stdin=subprocess.PIPE)
    for fr in frames:
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    frames[0].save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=78, method=6)
    return mp4


def sequence(states, hold, fade):
    """states: [(PIL 图, 标签)]，每张停 hold 秒，之间淡入淡出 fade 秒，首尾相接循环"""
    frames = []
    n = len(states)
    for i, (im, text) in enumerate(states):
        cur = label(im, text)
        nxt_im, nxt_text = states[(i + 1) % n]
        nxt = label(nxt_im, nxt_text)
        frames += [cur] * round(hold * FPS)
        k = max(1, round(fade * FPS))
        frames += [blend(cur, nxt, (j + 1) / (k + 1)) for j in range(k)]
    return frames


def build_frog():
    d = os.path.join(RAW, 'seq-interactive-editing')
    g = lambda n: load(os.path.join(d, n + '.jpg'))
    states = [(g('front_green'), '原图'), (g('front_gold'), '只改青蛙：金色'), (g('front_chrome'), '只改青蛙：铬银'),
              (g('front_plush'), '只改青蛙：毛绒'), (g('back_plush'), '只挪蘑菇：移到后面'),
              (g('back_green'), '只改青蛙：换回绿色'), (g('front_green'), '只挪蘑菇：移回前面')][:-1]
    return encode(sequence(states, 1.25, 0.45), 'nb3-demo-edit')


def build_fonts():
    d = os.path.join(RAW, 'seq-brand-fonts')
    g = lambda n: load(os.path.join(d, n + '.jpg'))
    states = [(g('instrument_serif_cream'), '字体：Instrument Serif'), (g('averia_serif_libre_cream'), '字体：Averia Serif Libre'),
              (g('phudu_black_cream'), '字体：Phudu Black'), (g('playwrite_cream'), '字体：Playwrite'),
              (g('phudu_black_lavender'), '颜色：薰衣草紫'), (g('phudu_black_lime'), '颜色：青柠绿'), (g('phudu_black_ochre'), '颜色：赭黄')]
    return encode(sequence(states, 1.1, 0.4), 'nb3-demo-brand')


def build_layers():
    d = os.path.join(RAW, 'seq-layers')
    comp = load(os.path.join(ROOT, 'drafts', 'nano-banana-3', 'gallery', '01-layers-poster.webp'))
    cb = checker((W, H))

    def layer(n):
        im = Image.open(os.path.join(d, f'layer_{n}.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
        bg = cb.convert('RGBA')
        bg.alpha_composite(im)
        return bg.convert('RGB')
    order = [('hat', '图层 1：手和帽子'), ('subject', '图层 2：人物'), ('wildflowers', '图层 3：野花'), ('saddle', '图层 4：马鞍'),
             ('rock_left', '图层 5：岩石'), ('meadow', '图层 6：草地'), ('hills', '图层 7：丘陵'), ('mountains', '图层 8：远山')]
    states = [(comp, '原图：一张完整的图')] + [(layer(n), t + '（透明背景）') for n, t in order]
    bg = load(os.path.join(d, 'layer_backdrop.png'))
    states.append((bg, '图层 9：背景（被挡住的部分已补全）'))
    return encode(sequence(states, 1.0, 0.3), 'nb3-demo-layers')


def build_official():
    """官方视频原样转码：03 整段（1280 宽），39 截取 15s 到 28s（960 宽）；封面取代表帧"""
    jobs = [('nb3-demo-precision', os.path.join(RAW, '03-precision-editing-light.webm'), [], 1280, 4.0),
            ('nb3-demo-poster-edit', os.path.join(RAW, '39-geminiapp-editing-combo.mp4'), ['-ss', '15', '-t', '13'], 960, 11.0)]
    for name, src, trim, width, poster_at in jobs:
        mp4 = os.path.join(OUT, name + '.mp4')
        vf = f"scale={width}:-2:flags=lanczos,fps={FPS},format=yuv420p"
        run(['ffmpeg', '-v', 'error', '-y'] + trim + ['-i', src, '-vf', vf, '-c:v', 'libx264', '-crf', '29', '-preset', 'slow', '-an', '-movflags', '+faststart', mp4])
        png = os.path.join(OUT, name + '.tmp.png')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(poster_at), '-i', mp4, '-frames:v', '1', png])
        Image.open(png).convert('RGB').save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=78, method=6)
        os.remove(png)


HERO_CONF = os.path.join(ROOT, 'scripts', 'nano_banana_hero.json')


def find_raw(clip_id):
    for ext in ('.webm', '.mp4'):
        p = os.path.join(RAW, clip_id + ext)
        if os.path.isfile(p):
            return p
    raise SystemExit('找不到原件：' + clip_id)


def decode(path, start, dur, crop, w, h, fps):
    """截取 [start, start+dur) 秒，按 crop=(x, y, cw, ch) 裁剪，缩放到 w×h，返回 PIL 图列表"""
    vf = (f'crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},' if crop else '') + f'scale={w}:{h}:flags=lanczos,fps={fps}'
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', path, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         check=True, capture_output=True).stdout
    size = w * h * 3
    return [Image.frombytes('RGB', (w, h), out[i:i + size]) for i in range(0, len(out) - size + 1, size)]


def loop_frames(frames, fade_frames):
    """让首尾无缝衔接：最后 fade_frames 帧淡入到开头的帧，再把序列旋转到「干净帧」开始（封面图就是第一帧，不会和视频第一帧对不上）。
    原序列 f[0..N-1]，输出长度 M = N - F：out[i] = 混合(f[N-F+i] → f[i])（i < F），其余 out[i] = f[i]；再整体循环移位 F 帧。"""
    n, f = len(frames), fade_frames
    if f <= 0 or n <= f * 2:
        return frames
    out = []
    for i in range(n - f):
        if i < f:
            out.append(Image.blend(frames[n - f + i], frames[i], (i + 1) / (f + 1)))
        else:
            out.append(frames[i])
    return out[f:] + out[:f]


def encode_hero(frames, name, fps, crf):
    mp4 = os.path.join(OUT, name + '.mp4')
    w, h = frames[0].size
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', mp4],
                         stdin=subprocess.PIPE)
    for fr in frames:
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    frames[0].save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=80, method=6)
    return mp4


def build_hero():
    """首屏三个视频：scripts/nano_banana_hero.json = {"slots": [{name, id, start, end, crop:[x,y,w,h]|null, width, fps, crf, fade, alt}, ...]}（共 3 个：大、小、小）"""
    with io.open(HERO_CONF, encoding='utf-8') as f:
        conf = json.load(f)
    total = 0
    for sl in conf['slots']:
        w = sl['width']
        crop = sl.get('crop')
        ratio = (crop[3] / crop[2]) if crop else None
        if ratio is None:
            pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', find_raw(sl['id'])],
                                capture_output=True, text=True).stdout.strip().split(',')
            ratio = int(pr[1]) / int(pr[0])
        h = round(w * ratio / 2) * 2
        fps = sl.get('fps', 24)
        frames = decode(find_raw(sl['id']), sl['start'], sl['end'] - sl['start'], crop, w, h, fps)
        frames = loop_frames(frames, round(sl.get('fade', 0.6) * fps))
        mp4 = encode_hero(frames, sl['name'], fps, sl.get('crf', 29))
        size = os.path.getsize(mp4)
        total += size
        print(f"{sl['name']}: {w}x{h} {len(frames)} 帧 {len(frames) / fps:.1f}s {size // 1024} KB（{sl['id']} {sl['start']}–{sl['end']}s）")
    print(f'首屏三个视频合计 {total // 1024} KB')


def main():
    if '--hero' in sys.argv:
        build_hero()
        return
    if not os.path.isdir(RAW):
        sys.exit('找不到原件目录 ' + RAW)
    os.makedirs(OUT, exist_ok=True)
    build_frog()
    build_layers()
    build_fonts()
    build_official()
    conf = {
        'feature_video': {'edit': 'nb3-demo-edit', 'layers': 'nb3-demo-layers'},
        # (文件名, 标题, 说明, 提示词或 null, 是否通栏)
        'demos': [
            ['nb3-demo-precision', '多轮编辑，一次只改一处',
             'Google 官方演示（左边 Nano Banana 2.1，右边 Nano Banana 3）：连续几轮依次换背景画、外套花纹和坐墩图案。官方说明，调整单个元素时，其余画面保持一致。', None, True],
            ['nb3-demo-poster-edit', '选中一行字，只改这一行',
             'Gemini 应用里的编辑界面（Google 说明图片库和编辑器由 Nano Banana 3 提供支持）：选中海报上的地点那一行，输入 NEW YORK，只有这一行文字变化，标题、日期和配图保持不变。', None, False],
            ['nb3-demo-brand', '指定字体与颜色',
             '同一张唱片封套，只换标题字体，或只换封套颜色，手、背景和唱片架都不变。由官方预先生成的结果依次拼成，仅作示意。', None, False],
        ],
    }
    with io.open(CONF, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(conf, ensure_ascii=False, indent=1) + '\n')
    for n in sorted(os.listdir(OUT)):
        if n.startswith('nb3-demo-'):
            print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, 'KB')


if __name__ == '__main__':
    main()
