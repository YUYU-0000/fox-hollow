# 迷你餐具，玻璃可可壶像素定义与小物件物理底座。
import math
from PIL import Image

from palette import hx, rows_to_rgba

MUG_HOME = (68, 40)
PLATE_HOME = (73, 41)

FOOD_PAL = {
    'W': '#F2EAE0',
    'S': '#DFD5C8',
    'd': '#C6B9AA',
    'r': '#CBC0B2',
    'h': '#EAE1D6',
    'k': '#D2C6B8',
    'R': '#D84A52',
    'C': '#64341A',
    'v': '#946850',
    'i': '#B6AAA0',
    'P': '#F4ECE4',
    'p': '#D6CABD',
    'L': '#F8D48C',
    'I': '#FAF0DC',
    'G': '#DC9246',
    'b': '#8A4A20',
    'x': '#5A2A12',
}

JUG_PAL = {
    'H': '#F0F6FA',
    'G': '#CEDCE6',
    'g': '#A6B8C6',
    't': '#D2E2EE',
}

JUG_ALPHA = {'H': 248, 'G': 245, 'g': 245, 't': 86}

# 热可可杯。
COCOA_2 = ('rCCr.', 'WWWSh', 'WRRSk', 'SSSd.')
COCOA_1 = ('rvvr.', 'WWWSh', 'WRRSk', 'SSSd.')
COCOA_0 = ('riir.', 'WWWSh', 'WRRSk', 'SSSd.')

# 小饼干盘。
PLATE_3 = ('..Ib..', '.GxGb.', 'pPPPPp')
PLATE_2 = ('......', '.GxGb.', 'pPPPPp')
PLATE_1 = ('......', '.Gx...', 'pPPPPp')
PLATE_0 = ('......', '......', 'pPPPPp')

# 单块小饼干。
COOKIE_ONE = ('LLG', 'LxG', 'GGb')

# 玻璃可可壶与内腔范围。
JUG_ROWS = (
    '..HGG...',
    '.HtttG..',
    'HttttGGG',
    '.GtttG.g',
    '.gtttgGg',
    '..gggg..',
)
JUG_CAVITY = {1: (2, 3, 4), 2: (1, 2, 3, 4), 3: (2, 3, 4), 4: (2, 3, 4)}


def make_cocoa_jug_shell():
    return rows_to_rgba(JUG_ROWS, JUG_PAL, JUG_ALPHA)


def make_cocoa_jug_fill():
    im = Image.new('RGBA', (8, 6), (0, 0, 0, 0))
    px = im.load()
    top_col = hx('#9E5C36') + (255,)
    hi_col = hx('#864826') + (255,)
    body_col = hx('#683418') + (255,)
    for ry, cols in JUG_CAVITY.items():
        for i, dx in enumerate(cols):
            px[dx, ry] = top_col if ry == 1 else (hi_col if i == 0 else body_col)
    return im


# 餐具贴图生成表。
FOOD_SPRITES = {
    'cocoa_2':         lambda: rows_to_rgba(COCOA_2, FOOD_PAL),
    'cocoa_1':         lambda: rows_to_rgba(COCOA_1, FOOD_PAL),
    'cocoa_0':         lambda: rows_to_rgba(COCOA_0, FOOD_PAL),
    'plate_3':         lambda: rows_to_rgba(PLATE_3, FOOD_PAL),
    'plate_2':         lambda: rows_to_rgba(PLATE_2, FOOD_PAL),
    'plate_1':         lambda: rows_to_rgba(PLATE_1, FOOD_PAL),
    'plate_0':         lambda: rows_to_rgba(PLATE_0, FOOD_PAL),
    'cookie_one':      lambda: rows_to_rgba(COOKIE_ONE, FOOD_PAL),
    'cocoa_jug_shell': make_cocoa_jug_shell,
    'cocoa_jug_fill':  make_cocoa_jug_fill,
}

FOOD_LABELS = (
    ('cocoa_2',         '可可满杯'),
    ('cocoa_1',         '可可半杯'),
    ('cocoa_0',         '可可空杯'),
    ('plate_3',         '三块饼干'),
    ('plate_2',         '两块饼干'),
    ('plate_1',         '一块饼干'),
    ('plate_0',         '空饼干盘'),
    ('cookie_one',      '单块饼干'),
    ('cocoa_jug_shell', '玻璃壶壳'),
    ('cocoa_jug_fill',  '可可液面'),
)


def get_food(name):
    return FOOD_SPRITES[name]()


# 玻璃壶动态液面合成。
def compose_jug_level(shell_im, fill_im, remain):
    out = shell_im.copy()
    rem = max(0.0, min(1.0, remain))
    if rem <= 0.01:
        return out
    top_f = 5.0 - 4.0 * rem
    top_y = int(math.ceil(top_f))
    frac = top_y - top_f
    fpx = fill_im.load()
    liq = Image.new('RGBA', shell_im.size, (0, 0, 0, 0))
    lpx = liq.load()
    if frac > 0.04 and 1 <= top_y - 1 < 5:
        ry = top_y - 1
        for x in range(shell_im.width):
            r, g, b, a = fpx[x, ry]
            if a > 0:
                lpx[x, ry] = (min(255, r + 28), min(255, g + 18), min(255, b + 12), int(a * frac))
    for ry in range(max(1, top_y), 5):
        for x in range(shell_im.width):
            r, g, b, a = fpx[x, ry]
            if a > 0:
                if ry == max(1, top_y) and frac <= 0.04:
                    lpx[x, ry] = (min(255, r + 24), min(255, g + 16), min(255, b + 10), a)
                else:
                    lpx[x, ry] = (r, g, b, a)
    out.alpha_composite(liq)
    if rem > 0.45:
        opx = out.load()
        r, g, b, _ = opx[2, 2]
        opx[2, 2] = (min(255, int(r * 0.65 + 84)), min(255, int(g * 0.65 + 86)), min(255, int(b * 0.65 + 88)), 255)
    return out


# 续杯杯口液面过渡。
def compose_pouring_mug(empty_im, progress):
    p = max(0.0, min(1.0, progress))
    im = empty_im.copy()
    px = im.load()
    c0, c1, c2 = hx(FOOD_PAL['i']), hx(FOOD_PAL['v']), hx(FOOD_PAL['C'])
    if p < 0.5:
        k = p / 0.5
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
    else:
        k = (p - 0.5) / 0.5
        col = tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))
    px[1, 0] = col + (255,)
    px[2, 0] = col + (255,)
    return im


# 小物件弹簧与重力物理底座。
class PropBody:
    def __init__(self, w, h, x, y, grav=300.0, bounce=0.10, min_vy=115.0, damp_x=0.28, weight_sag=0.8):
        self.w = w
        self.h = h
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.grav = grav
        self.bounce = bounce
        self.min_vy = min_vy
        self.damp_x = damp_x
        self.weight_sag = weight_sag
        self.state = 'rest'
        self.floor_y = float(y + h)
        self.on_rug = False
        self.hop = 0.0
        self.ox = self.ovx = 0.0
        self.oy = self.ovy = 0.0
        self.ax = self.ay = None
        self.avx = self.avy = 0.0

    def bottom(self):
        return self.y + self.h

    def still(self):
        self.ox = self.ovx = self.oy = self.ovy = 0.0
        self.ax = self.ay = None

    def pick_up(self, cur_x, cur_y):
        self.state = 'held'
        self.hop = 0.0
        self.still()
        self.ax, self.ay = float(cur_x), float(cur_y)
        self.oy = 0.0
        self.ovy = 0.0

    def follow(self, cur_x, cur_y, dt):
        if self.ax is None:
            self.ax, self.ay = float(cur_x), float(cur_y)
            self.avx = self.avy = 0.0
        vx = (cur_x - self.ax) / dt
        vy = (cur_y - self.ay) / dt
        fx = -(vx - self.avx) * 0.62
        fy = -(vy - self.avy) * 0.62
        self.ax, self.ay = float(cur_x), float(cur_y)
        self.avx, self.avy = vx, vy
        self.ovx += (-140.0 * self.ox - 9.0 * self.ovx + fx) * dt
        self.ox = max(-2.0, min(2.0, self.ox + self.ovx * dt))
        self.ovy += (-140.0 * self.oy - 9.0 * self.ovy + fy) * dt
        self.oy = max(-1.8, min(2.2, self.oy + self.ovy * dt))
        self.x = cur_x - self.w * 0.5
        self.y = cur_y - self.h * 0.5

    def release(self, floor_y, on_rug=False, vx_mul=0.55, vy_mul=0.45):
        self.x += self.ox
        self.y += self.oy
        self.still()
        self.state = 'fall'
        self.floor_y = float(floor_y)
        self.on_rug = on_rug
        self.vx = max(-90.0, min(90.0, self.avx * vx_mul))
        self.vy = max(-100.0, min(100.0, self.avy * vy_mul))

    def step(self, dt, on_land=None):
        if self.hop > 0.0:
            self.hop = max(0.0, self.hop - dt)
        if self.state == 'held':
            return
        if self.oy or self.ovy:
            self.ovy += (-120.0 * self.oy - 14.0 * self.ovy) * dt
            self.oy = max(-0.3, min(1.4, self.oy + self.ovy * dt))
            if abs(self.oy) < 0.03 and abs(self.ovy) < 0.2:
                self.oy = self.ovy = 0.0
        if self.state != 'fall':
            return
        self.vy += self.grav * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.vy > 0.0 and self.bottom() >= self.floor_y:
            hit_vy = self.vy
            self.y = self.floor_y - self.h
            if hit_vy > self.min_vy and (not self.on_rug or self.bounce > 0.15):
                self.vy = -hit_vy * self.bounce
                self.vx *= self.damp_x
                if on_land:
                    on_land(hit_vy, True)
                return
            self.vx = self.vy = 0.0
            self.state = 'rest'
            if self.on_rug:
                self.oy = max(0.70, min(1.25, hit_vy * 0.009))
                self.ovy = 0.0
            else:
                self.hop = 0.08
            if on_land:
                on_land(hit_vy, False)

    def draw_pos(self):
        return (self.x + self.ox, self.y + self.oy - (1.0 if self.hop > 0.04 else 0.0))
