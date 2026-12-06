# 狐狸的动作帧和羽毛道具，默认朝右，运行后导出单帧原图和预览图。
from PIL import Image, ImageDraw, ImageFont
import os

GW, GH = 16, 16
HW, HH = 16, 18

# 狐狸配色，沿用原图再加一个暗橙阴影。
PAL = {
    'O': '#5A2A12',  # 描边
    'F': '#F08A3A',  # 橙毛
    'f': '#C86824',  # 暗橙阴影
    'W': '#FFF1DC',  # 奶白
    'E': '#1C1C28',  # 眼睛和鼻子
    'P': '#F49AA0',  # 腮红
    'B': '#3D6FB5',  # 蓝围巾
    'b': '#2C528A',  # 围巾暗部
}

# 孔雀羽毛配色。
FEATHER_PAL = {
    'd': '#1A4E48',  # 暗青绿羽边
    'g': '#2A7A68',  # 翠绿羽丝
    'l': '#48B296',  # 亮青绿羽丝
    'y': '#E8BA4A',  # 金色眼圈
    'c': '#46B4DC',  # 亮蓝眼斑
    'n': '#1C2E66',  # 深蓝眼心
    's': '#8A5E3A',  # 羽轴
    'k': '#D8BA88',  # 羽轴亮部
}


# 通用绘制函数。
def draw(rows, eye=None, eyes='open', size=(GW, GH), align_bottom=True, lift=0):
    w, h = size
    g = [list(r.ljust(w, '.')) for r in rows] + [list('.' * w) for _ in range(h - len(rows))]
    g = outline(g)
    if eye:
        put_eye(g, eye[0], eye[1], eyes)
    if align_bottom:
        while all(c == '.' for c in g[-1]):
            g = [['.'] * w] + g[:-1]
            if not any(c != '.' for row in g for c in row):
                break
        if lift:
            g = g[lift:] + [['.'] * w for _ in range(lift)]
    return g


def outline(g):
    out = [r[:] for r in g]
    h, w = len(g), len(g[0])
    for y in range(h):
        for x in range(w):
            if g[y][x] != '.':
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and g[y + dy][x + dx] not in '.O'
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = 'O'
    return out


def put_eye(g, x, y, kind):
    if kind == 'open':
        g[y][x] = 'W'
        g[y][x + 1] = 'E'
        g[y + 1][x] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'shut':
        g[y + 1][x] = 'E'
        g[y + 1][x + 1] = 'E'


def to_image(g, pal=PAL):
    im = Image.new('RGBA', (len(g[0]), len(g)), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch != '.':
                c = pal[ch]
                px[x, y] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    return im


# 平时发呆动作，包含抖耳，眨眼和摆尾。
IDLE_BASE = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".WF....BBBBB....",
    ".FFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

IDLE_TWITCH = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    "..FF...BBBBB....",
    "..FFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

IDLE_TAIL_OUT = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 往右蹦跑动作，往左直接镜像。
WALK_0 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    "..FF...BBBBB....",
    "..FFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "................",
]

WALK_1 = [
    "................",
    "................",
    "........F.F.....",
    "........FFFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

WALK_2 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".W.....BBBBB....",
    ".FFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

WALK_3 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    ".WFF...BBBBB....",
    ".FFFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 团坐动作，带眨眼和轻歪头。
SIT_BASE = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

SIT_BLINK = SIT_BASE

# 脑袋连着围巾轻轻往后歪。
SIT_TILT = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.....",
    "......FBBBB.....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]


# 蜷在树洞里睡觉，带呼吸起伏。
SLEEP_0 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".........F.F....",
    "...FFFF..FFFF...",
    "..FFFFFFBBFFFF..",
    ".WFFfFFFBFFFFF..",
    ".WFFfFFFbPWWWWE.",
    "..FffFFFFWWWW...",
    "...FFFFFFFFF....",
    "................",
    "................",
]

SLEEP_1 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...FFFF..F.F....",
    "..FFFFFF.FFFF...",
    ".FFFFFFFBBFFFF..",
    ".WFFfFFFBFFFFF..",
    ".WFFfFFFbPWWWWE.",
    "..FffFFFFWWWW...",
    "...FFFFFFFFF....",
    "................",
    "................",
]


# 被拎起来的动作，尾巴和前爪往前蜷。
HELD_0 = [
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    "......FFbBFFF...",
    "......FFFffF....",
    "......FFfFFWW...",
    "......FFFFFFW...",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]

HELD_1 = [
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    ".......FbBFFF...",
    ".......FFffFF...",
    ".......FFfFFWW..",
    ".......FFFFFFW..",
    "........FFFFF...",
    ".........FFF....",
    "................",
    "................",
]


# 拆礼物时的扑雪跳动作。
UNBOX_0 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".W.....BBBB.....",
    ".FF...BBBBB.....",
    ".FFF.FbBBBF.....",
    ".FFFFFFbBFF.....",
    "..FFFFFFFFF.....",
    "...FFFWWFFF.....",
    "................",
]

UNBOX_1 = [
    "................",
    "................",
    "........F.F.....",
    "........FFFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    "..FF..FbBBBF....",
    ".WFFFFFFbBFF....",
    ".WFFFFFFFFF.....",
    "....FFFWWFF.....",
    "................",
    "................",
]

UNBOX_2 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    "..W......WWWW...",
    ".WFF....BBBB....",
    ".FFF...BBBBB....",
    ".FFFFFFbBBBF....",
    "..FFFFFFbBFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 盲盒里的孔雀羽毛。
FEATHER_ROWS = [
    ".dgd.",
    "dlyld",
    "gynyg",
    "dycyd",
    ".dsd.",
    "..s..",
    ".gs..",
    ".s...",
    ".k...",
]


# 动作分组和导出列表。
POSES = {
    'idle_0':  lambda: draw(IDLE_BASE, (11, 4), 'open'),
    'idle_1':  lambda: draw(IDLE_TWITCH, (11, 4), 'open'),
    'idle_2':  lambda: draw(IDLE_BASE, (11, 4), 'shut'),
    'idle_3':  lambda: draw(IDLE_TAIL_OUT, (11, 4), 'open'),

    'walk_0':  lambda: draw(WALK_0, (11, 5), 'open'),
    'walk_1':  lambda: draw(WALK_1, (11, 4), 'open', lift=1),
    'walk_2':  lambda: draw(WALK_2, (11, 4), 'open', lift=1),
    'walk_3':  lambda: draw(WALK_3, (11, 4), 'open'),

    'sit_0':   lambda: draw(SIT_BASE, (11, 5), 'open'),
    'sit_1':   lambda: draw(SIT_BLINK, (11, 5), 'shut'),
    'sit_2':   lambda: draw(SIT_TILT, (10, 5), 'open'),

    'sleep_0': lambda: draw(SLEEP_0, (11, 9), 'shut'),
    'sleep_1': lambda: draw(SLEEP_1, (11, 9), 'shut'),

    'unbox_0': lambda: draw(UNBOX_0, (10, 5), 'open'),
    'unbox_1': lambda: draw(UNBOX_1, (11, 4), 'open', lift=2),
    'unbox_2': lambda: draw(UNBOX_2, (11, 5), 'open'),
}

HELD = {
    'held_0':  lambda: draw(HELD_0, (11, 3), 'open', size=(HW, HH), align_bottom=False),
    'held_1':  lambda: draw(HELD_1, (11, 3), 'open', size=(HW, HH), align_bottom=False),
}

PROPS = {
    'feather': lambda: to_image([list(r) for r in FEATHER_ROWS], FEATHER_PAL),
}

GROUPS = [
    ('idle',  '平时',   [('idle_0', '站立'), ('idle_1', '抖耳收尾'), ('idle_2', '眨眼'), ('idle_3', '摆尾')]),
    ('walk',  '走路',   [('walk_0', '蓄力'), ('walk_1', '前蹿'), ('walk_2', '空中收拢'), ('walk_3', '落地')]),
    ('sit',   '坐下',   [('sit_0', '裹尾团坐'), ('sit_1', '眨眼'), ('sit_2', '歪头')]),
    ('sleep', '睡觉',   [('sleep_0', '呼气'), ('sleep_1', '吸气')]),
    ('held',  '被拎起', [('held_0', '蜷缩晃1'), ('held_1', '蜷缩晃2')]),
    ('unbox', '拆礼物', [('unbox_0', '压低蓄力'), ('unbox_1', '扑雪高跳'), ('unbox_2', '扑落翘尾')]),
]


def get_sprite(key):
    if key in POSES:
        return to_image(POSES[key]())
    if key in HELD:
        return to_image(HELD[key]())
    return PROPS[key]()


def _load_font(size):
    paths = (
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simhei.ttf',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_group_previews(out_dir):
    scale = 8
    pad = 12
    top_h = 26
    bg = (58, 40, 30)
    font = _load_font(14)

    for gkey, title, items in GROUPS:
        imgs = [get_sprite(k) for k, _ in items]
        cw = max(im.width for im in imgs) * scale
        ch = max(im.height for im in imgs) * scale
        w = pad + len(imgs) * (cw + pad)
        h = top_h + ch + pad
        strip = Image.new('RGB', (w, h), bg)
        d = ImageDraw.Draw(strip)
        for i, ((_, label), im) in enumerate(zip(items, imgs)):
            x = pad + i * (cw + pad)
            big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            strip.paste(big, (x, top_h + ch - big.height), big)
            d.text((x + 4, 5), f'{i + 1}.{label}', fill=(246, 231, 210), font=font)
        strip.save(os.path.join(out_dir, f'{gkey}.png'))

    # 单独导出羽毛预览。
    f_im = PROPS['feather']()
    f_big = f_im.resize((f_im.width * scale, f_im.height * scale), Image.NEAREST)
    fw = max(96, f_big.width + pad * 2)
    fh = top_h + f_big.height + pad
    f_card = Image.new('RGB', (fw, fh), bg)
    d = ImageDraw.Draw(f_card)
    d.text((pad, 5), '孔雀羽毛', fill=(246, 231, 210), font=font)
    f_card.paste(f_big, ((fw - f_big.width) // 2, top_h), f_big)
    f_card.save(os.path.join(out_dir, 'feather.png'))


def save_room_preview(art_dir, out_dir):
    room_path = os.path.join(art_dir, 'room.png')
    room = Image.open(room_path).convert('RGBA')
    px = room.load()

    # 清掉洞里原来的狐狸，还原空洞和靠枕。
    hc, hy, hw, hh, sbot = 23, 74, 8.4, 7.0, 81
    inner_c = px[17, 71][:3]
    rim_c = px[15, 74][:3]
    bark_c = px[18, 66][:3]
    for y in range(66, sbot):
        for x in range(14, 33):
            e = ((x - hc) / hw) ** 2 + ((y - hy) / hh) ** 2
            if e <= 1:
                px[x, y] = (rim_c if e > 0.78 else inner_c) + (255,)
            elif e <= 1.22 and y < hy:
                px[x, y] = bark_c + (255,)
    pillow = ['.WW..', 'WPPW.', 'WPPPW', '.SSW.']
    ppal = {'W': (228, 214, 194), 'P': (214, 198, 174), 'S': (190, 172, 146)}
    for r, row in enumerate(pillow):
        for c, ch in enumerate(row):
            if ch != '.':
                px[hc - 7 + c, sbot - 9 + r] = ppal[ch] + (255,)

    # 摆上各个动作和羽毛。
    placements = [
        ('sleep_0', 15, 65),   # 树洞里睡觉
        ('idle_0',  48, 69),   # 地毯边发呆
        ('sit_2',   67, 71),   # 地毯边坐着歪头
        ('walk_1',  93, 70),   # 地板上蹦跑
        ('unbox_1', 70, 50),   # 礼物旁扑跳
        ('feather', 83, 46),   # 孔雀羽毛
        ('held_0',  76, 15),   # 墙前悬空
    ]
    for key, x, y in placements:
        sp = get_sprite(key)
        room.paste(sp, (x, y), sp)

    room_rgb = room.convert('RGB')
    room_rgb.resize((room.width * 6, room.height * 6), Image.NEAREST).save(
        os.path.join(out_dir, 'fox_room.png')
    )


def export_assets(assets_dir):
    os.makedirs(assets_dir, exist_ok=True)
    for k in POSES:
        get_sprite(k).save(os.path.join(assets_dir, f'fox_{k}.png'))
    for k in HELD:
        get_sprite(k).save(os.path.join(assets_dir, f'fox_{k}.png'))
    for k in PROPS:
        get_sprite(k).save(os.path.join(assets_dir, f'{k}.png'))


if __name__ == '__main__':
    art_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(art_dir, 'preview')
    os.makedirs(out_dir, exist_ok=True)
    export_assets(os.path.join(art_dir, '..', 'assets'))
    save_group_previews(out_dir)
    save_room_preview(art_dir, out_dir)
    print('ok')
