# 窗外天空与动态景物贴图生成模块。
from PIL import Image

from palette import hx, rows_to_rgba
import room

GX0, GY0, GX1, GY1 = room.WIN_GLASS
GW, GH = GX1 - GX0, GY1 - GY0

# 11 节点 24 小时色表，含天空，远山，雪松和积雪色。
SKY_STOPS = (
    (0.0,  '#0B1028', '#141D42', '#26325C', '#465078', '#30385C', '#14202C', '#7480A4'),
    (2.5,  '#080C20', '#10183A', '#1E2850', '#3C466C', '#283052', '#101A26', '#667296'),
    (5.0,  '#242A58', '#685A88', '#D8A2B8', '#A698BC', '#7C749E', '#26343E', '#C8BCD6'),
    (6.4,  '#5A78B4', '#B496BE', '#F6BE9E', '#E8CCD0', '#B6A2BC', '#2E4A44', '#F4DEE0'),
    (8.0,  '#84B2DC', '#BCD6EC', '#F6DFC6', '#F2EFF2', '#CFD8E4', '#325644', '#F8F6F4'),
    (11.0, '#78B0E2', '#B2D6F2', '#E4F2FA', '#F8FCFE', '#D4E0EC', '#305C44', '#FFFFFF'),
    (14.5, '#7AB2E2', '#B4D8F2', '#E8F3FA', '#F8FCFE', '#D6E2EE', '#305C44', '#FFFFFF'),
    (16.6, '#6488BE', '#C6A4AC', '#F8C48A', '#ECCAB6', '#BC9EA8', '#2E4A42', '#F8E0C6'),
    (17.9, '#3A4278', '#986484', '#F09A74', '#CE9EAA', '#947896', '#26323E', '#EAC4C0'),
    (19.3, '#1C2452', '#3C3E6E', '#745B84', '#6E6E96', '#4A4E76', '#1A2634', '#989EC0'),
    (21.0, '#101638', '#1C2652', '#34406E', '#505A84', '#384068', '#162230', '#808CB0'),
)

# 窗台水晶球占用的窗格像素集合。
GLOBE_PIXELS = frozenset((
    (32, 36), (33, 36), (34, 36),
    (31, 37), (32, 37), (33, 37), (34, 37), (35, 37),
    (31, 38), (32, 38), (33, 38), (34, 38), (35, 38),
    (31, 39), (32, 39), (33, 39), (34, 39), (35, 39),
))

PINES = ((5, 18, 4), (17, 21, 3), (26, 17, 4))
STARS = (
    (4, 2), (9, 5), (12, 2), (18, 3),
    (21, 1), (25, 6), (6, 8), (22, 8),
)


def mix_rgb(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def is_open_sky_pixel(wx, wy):
    if not (GX0 <= wx < GX1 and GY0 <= wy < GY1):
        return False
    if (wx, wy) in GLOBE_PIXELS:
        return False
    cw = room.curtain_open_w(wy)
    return 5 + cw <= wx <= 44 - cw


# 天空三段渐变底图。
def make_sky_bg(stop):
    _, top_h, mid_h, bot_h, *_ = stop
    top, mid, bot = hx(top_h), hx(mid_h), hx(bot_h)
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()
    for y in range(GH):
        t = y / (GH - 1)
        col = mix_rgb(top, mid, t / 0.55) if t < 0.55 else mix_rgb(mid, bot, (t - 0.55) / 0.45)
        for x in range(GW):
            px[x, y] = col + (255,)
    return im


# 远山与雪松前景层。
def make_sky_land(stop):
    _, _, _, bot_h, hi_h, lo_h, pine_h, snow_h = stop
    bot, hi, lo, pine, snow = hx(bot_h), hx(hi_h), hx(lo_h), hx(pine_h), hx(snow_h)
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()

    far_col = mix_rgb(bot, lo, 0.45)
    for x in range(GW):
        fp = 18 - int(5 * max(0.0, 1.0 - abs(x - 19) / 10.0)) - int(2 * max(0.0, 1.0 - abs(x - 6) / 6.0))
        for y in range(fp, GH):
            px[x, y] = (mix_rgb(hi, far_col, 0.35) if y == fp else far_col) + (255,)

    for x in range(GW):
        peak = 21 - int(5 * max(0.0, 1.0 - abs(x - 8) / 7.5)) - int(4 * max(0.0, 1.0 - abs(x - 24) / 6.5))
        for y in range(peak, GH):
            lit_side = (x < 8 and y < peak + 3) or (17 <= x < 24 and y < peak + 2) or y <= peak
            px[x, y] = (hi if lit_side else lo) + (255,)

    for tx, ty, n in PINES:
        for k in range(n):
            y0 = ty + k * 3
            for dy in range(4):
                half = k + dy
                for x in range(tx - half, tx + half + 1):
                    if 0 <= x < GW and 0 <= y0 + dy < GH:
                        px[x, y0 + dy] = pine + (255,)
            for ox, oy in ((-k - 1, 2), (-k - 2, 3)):
                if 0 <= tx + ox < GW and 0 <= y0 + oy < GH:
                    px[tx + ox, y0 + oy] = snow + (255,)
        if 0 <= tx < GW and 0 <= ty < GH:
            px[tx, ty] = snow + (255,)

    for x in range(GW):
        ground = 26 + (1 if (x // 6) % 2 else 0)
        for y in range(ground, GH):
            px[x, y] = (snow if y == ground else hi) + (255,)
    return im


# 太阳贴图。
def make_sky_sun():
    im = Image.new('RGBA', (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y in range(7):
        for x in range(7):
            d2 = (x - 3) ** 2 + (y - 3) ** 2
            if d2 <= 2.3:
                px[x, y] = (255, 246, 214, 255)
            elif d2 <= 6.5:
                px[x, y] = (255, 224, 168, 92)
    return im


# 满月贴图。
def make_sky_moon():
    im = Image.new('RGBA', (4, 4), (0, 0, 0, 0))
    px = im.load()
    pts = (
        (1, 0), (2, 0),
        (0, 1), (1, 1), (2, 1), (3, 1),
        (0, 2), (1, 2), (2, 2), (3, 2),
        (1, 3), (2, 3),
    )
    for x, y in pts:
        px[x, y] = (224, 208, 158, 255) if (x, y) in ((2, 1), (2, 2)) else (250, 240, 202, 255)
    return im


# 闪烁星空贴图。
def make_sky_stars(phase):
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()
    for idx, (sx, sy) in enumerate(STARS):
        a = 245 if (idx % 2 == phase) else 145
        px[sx, sy] = (255, 246, 214, a)
    return im


# 十字木窗棂贴图。
def make_sky_bars():
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()
    col = hx('#5A3822') + (255,)
    for y in range(GH):
        for x in (14, 15):
            px[x, y] = col
    for x in range(GW):
        for y in (14, 15):
            px[x, y] = col
    return im


# 窗角霜花贴图。
def make_sky_frost():
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()
    corners = ((0, 0, 1, 1), (GW - 1, 0, -1, 1), (0, GH - 1, 1, -1), (GW - 1, GH - 1, -1, -1))
    for cx, cy, sx, sy in corners:
        for i in range(4):
            for j in range(4 - i):
                if (i + j) % 2 == 0 or i == 0 or j == 0:
                    x, y = cx + sx * i, cy + sy * j
                    if 0 <= x < GW and 0 <= y < GH:
                        a = round(255 * max(0.0, 0.70 - 0.15 * (i + j)))
                        px[x, y] = (238, 244, 250, a)
    return im


# 露出窗格遮罩。
def make_sky_mask():
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    px = im.load()
    for y in range(GH):
        for x in range(GW):
            if is_open_sky_pixel(GX0 + x, GY0 + y):
                px[x, y] = (255, 255, 255, 255)
    return im


# 窗外云朵四时段色表与形状。
CLOUD_BIG = (
    '..TTTT...',
    '.TMMMMMT.',
    'TMMMMMMMT',
    '.BBBBBBB.',
)
CLOUD_SMALL = (
    '.TT..',
    'TMMMT',
    '.BBB.',
)
CLOUD_TONES = {
    'night': {'T': '#566494', 'M': '#323E6A', 'B': '#222C52'},
    'dawn':  {'T': '#FCE2D6', 'M': '#EBB6BA', 'B': '#C892AE'},
    'day':   {'T': '#FFFFFF', 'M': '#F6FAFE', 'B': '#D6E6F4'},
    'dusk':  {'T': '#FFE0B2', 'M': '#F2B298', 'B': '#CC8A8C'},
}


def make_sky_cloud(shape, tone):
    return rows_to_rgba(shape, CLOUD_TONES[tone])


# 窗外大雁扇翅两帧贴图。
BIRD_UP = ('t.t', '.b.')
BIRD_FLAT = ('tbt', '...')
BIRD_PALS = {
    'day':  {'b': '#3E384A', 't': '#544C62'},
    'dusk': {'b': '#523C54', 't': '#6C506E'},
}


def make_sky_bird(tone, up):
    return rows_to_rgba(BIRD_UP if up else BIRD_FLAT, BIRD_PALS[tone])


# 窗外流星斜尾贴图。
def make_sky_meteor():
    rows = (
        '..cd',
        'ab..',
    )
    pal = {'a': '#FFFFFF', 'b': '#FFF4C8', 'c': '#E8DCA8', 'd': '#B8B08C'}
    return rows_to_rgba(rows, pal)


SKY_SPRITES = {
    'sky_sun':         make_sky_sun,
    'sky_moon':        make_sky_moon,
    'sky_stars0':      lambda: make_sky_stars(0),
    'sky_stars1':      lambda: make_sky_stars(1),
    'sky_bars':        make_sky_bars,
    'sky_frost':       make_sky_frost,
    'sky_mask':        make_sky_mask,
    'sky_meteor':      make_sky_meteor,
    'sky_bird_day_0':  lambda: make_sky_bird('day', True),
    'sky_bird_day_1':  lambda: make_sky_bird('day', False),
    'sky_bird_dusk_0': lambda: make_sky_bird('dusk', True),
    'sky_bird_dusk_1': lambda: make_sky_bird('dusk', False),
}

for _ct in CLOUD_TONES:
    SKY_SPRITES[f'sky_cloud_big_{_ct}'] = (lambda t=_ct: make_sky_cloud(CLOUD_BIG, t))
    SKY_SPRITES[f'sky_cloud_small_{_ct}'] = (lambda t=_ct: make_sky_cloud(CLOUD_SMALL, t))

for _si, _stop in enumerate(SKY_STOPS):
    SKY_SPRITES[f'sky_bg{_si}'] = (lambda s=_stop: make_sky_bg(s))
    SKY_SPRITES[f'sky_land{_si}'] = (lambda s=_stop: make_sky_land(s))
