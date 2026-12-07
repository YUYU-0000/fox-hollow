# 动图核心引擎，包含高清弹性缩放，粒子，环境，礼盒，狐狸控制器和导出工具。
from PIL import Image
import math, os, random

from palette import ASSETS_DIR, FOX_PAL, PREV_DIR, hx
from props import FLOAT_PROPS, SELF_LIT_PROPS
from room import curtain_open_w
from scarf import SCARF_POS, SCARF_STYLES, recolor_fox_scarf

W, H = 120, 90
SCALE = 4
FPS = 20
DT = 1.0 / FPS
GRAV = 250.0
CACHE = {}
UP_CACHE = {}

# 蹦走每帧的横纵挤压和离地高度。
HOP = (
    (1.16, 0.84, 0.0),
    (0.92, 1.11, 2.5),
    (1.00, 1.00, 5.0),
    (0.94, 1.07, 3.0),
    (1.20, 0.80, 0.0),
    (1.05, 0.95, 0.0),
)

# 步态节奏表，落地稳停后再起下一跳。
GAIT = {
    'hop':  {'seq': (0, 0, 1, 2, 3, 4, 5, 5, 5, 5),       'step': 0.10, 'speed': 20.0, 'lift': 0.85},
    'dozy': {'seq': (0, 0, 1, 2, 3, 4, 5, 5, 5, 5, 5, 5), 'step': 0.11, 'speed': 16.0, 'lift': 0.65},
}

CUR = (
    'o....',
    'oo...',
    'oWo..',
    'oWWo.',
    'oWWWo',
    'oWWoo',
    'oooo.',
)

BOXES = (
    (84, 56, 8, 7),
    (91, 59, 6, 4),
    (104, 58, 7, 5),
    (110, 55, 6, 8),
)

GLYPHS = {
    'heart':       (((0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)), (240, 122, 142)),
    'z':           (((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)), (232, 236, 255)),
    'exclaim':     (((0, 0), (0, 1), (0, 2), (0, 4)), (255, 232, 146)),
    'exclaim_red': (((0, 0), (0, 1), (0, 2), (0, 4)), (232, 84, 78)),
    'question':    (((0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (1, 4)), (248, 248, 255)),
    'dots':        (((0, 0), (2, 0), (4, 0)), (236, 230, 218)),
    'tilde':       (((0, 1), (1, 0), (2, 1), (3, 0)), (248, 238, 224)),
    'angry':       (((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)), (228, 82, 74)),
    'star':        (((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)), (255, 228, 124)),
    'note':        (((1, 0), (2, 0), (1, 1), (1, 2), (0, 2), (0, 3), (1, 3)), (255, 226, 134)),
    'sweat':       (((1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3)), (168, 221, 244)),
}


def load(name):
    if name not in CACHE:
        CACHE[name] = Image.open(os.path.join(ASSETS_DIR, name)).convert('RGBA')
    return CACHE[name]


# 先放大四倍再做弹性缩放，避免丢掉眼睛高光和描边。
def load_up(name):
    if name not in UP_CACHE:
        im = load(name)
        UP_CACHE[name] = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
    return UP_CACHE[name]


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def ease_out(p):
    return 1.0 - (1.0 - clamp(p, 0.0, 1.0)) ** 3


def blend_px(canvas, x, y, col, a=1.0):
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < W and 0 <= iy < H and a > 0.02:
        px = canvas.load()
        r, g, b, al = px[ix, iy]
        if al == 0:
            px[ix, iy] = (col[0], col[1], col[2], int(255 * clamp(a, 0.0, 1.0)))
        else:
            px[ix, iy] = (
                int(r * (1.0 - a) + col[0] * a),
                int(g * (1.0 - a) + col[1] * a),
                int(b * (1.0 - a) + col[2] * a),
                al,
            )


def paste_alpha(canvas, im, x, y, alpha=1.0):
    if alpha <= 0.02:
        return
    if alpha < 0.99:
        im = im.copy()
        a = im.getchannel('A').point(lambda v: int(v * clamp(alpha, 0.0, 1.0)))
        im.putalpha(a)
    canvas.paste(im, (int(round(x)), int(round(y))), im)


def draw_shadow(canvas, cx, gy, lift=0.0):
    px = canvas.load()
    a = max(0.08, 0.28 - lift / 75.0)
    k = 1.0 - a
    y = int(round(gy))
    if not (0 <= y < H):
        return
    x0 = int(round(cx)) - 5
    for x in range(x0, x0 + 10):
        if 0 <= x < W:
            r, g, b, al = px[x, y]
            px[x, y] = (int(r * k), int(g * k), int(b * k), al)


def draw_cursor(overlay, x, y):
    ix, iy = int(round(x)), int(round(y))
    px = overlay.load()
    for r, row in enumerate(CUR):
        for c, ch in enumerate(row):
            if ch != '.' and 0 <= ix + c < W and 0 <= iy + r < H:
                px[ix + c, iy + r] = (28, 28, 40, 255) if ch == 'o' else (255, 255, 255, 255)


# 计算狐狸所在位置的房间环境明暗和柔和毛边反光。
def sample_light(cx, cy, time='night', mush_bright=True, tree_on=True, curt='open'):
    fx, fy = cx, cy - 6
    amb_lit = {
        'day':   (1.04, 1.03, 1.02),
        'dusk':  (0.94, 0.90, 0.96),
        'night': (0.52, 0.56, 0.76),
    }
    amb_dim = {
        'day':   (1.02, 1.01, 1.00),
        'dusk':  (0.80, 0.78, 0.88),
        'night': (0.36, 0.39, 0.56),
    }
    amb_open = amb_lit[time] if (mush_bright or tree_on) else amb_dim[time]
    amb = tuple(a * (0.76 if time in ('day', 'dusk') else 0.80) for a in amb_open) if curt == 'closed' else amb_open

    d1 = math.hypot(fx - 37, (fy - 77) * 1.15)
    d2 = math.hypot(fx - 10, (fy - 78) * 1.15)
    dm = min(d1, d2)
    dt = math.hypot(fx - 101, fy - 36)
    km = max(0.0, 1.0 - dm / 54.0) ** 1.5 * 0.58 if mush_bright else max(0.0, 1.0 - dm / 26.0) ** 1.5 * 0.24
    kt = max(0.0, 1.0 - dt / 34.0) ** 1.4 * 0.24 if tree_on else 0.0
    warm = min(1.0, km + kt * 0.6)

    if amb_open[0] < 1.0:
        lm = max(0.0, 1.0 - dm / 66.0) ** 0.9 if mush_bright else max(0.0, 1.0 - dm / 30.0) ** 0.9 * 0.38
        lt = max(0.0, 1.0 - dt / 30.0) * 0.30 if tree_on else 0.0
        lift = min(1.0, lm * 0.85 + lt)
    else:
        lift = 0.0
    m = tuple(a + max(0.0, 1.0 - o) * lift for a, o in zip(amb, amb_open))

    # 靠近暖光或白天窗前斜光时，只在毛边上叠一层淡淡反光。
    warm_rim = min(0.42, max(0.0, 1.0 - dm / 34.0) * (0.42 if mush_bright else 0.16))
    tree_rim = min(0.32, max(0.0, 1.0 - dt / 32.0) * 0.32) if tree_on else 0.0
    dy = cy - 63
    in_sun = time == 'day' and curt == 'open' and dy >= 0 and (12 + dy * 0.65 <= cx <= 38 + dy * 1.15)
    sun_rim = 0.26 if in_sun else 0.0
    if max(warm_rim, tree_rim) >= sun_rim:
        rim_k, rim_col = max(warm_rim, tree_rim), (255, 206, 134)
    else:
        rim_k, rim_col = sun_rim, (255, 224, 170)
    return warm, m, rim_k, rim_col


# 按房间环境光柔和着色狐狸贴图，再叠上淡淡的毛边反光。
def tint_sprite(im, warm, m, strength=0.38):
    w = warm * 0.42 * strength
    mr = 1.0 + (m[0] - 1.0) * strength
    mg = 1.0 + (m[1] - 1.0) * strength
    mb = 1.0 + (m[2] - 1.0) * strength
    if w < 0.01 and abs(mr - 1.0) < 0.01 and abs(mg - 1.0) < 0.01 and abs(mb - 1.0) < 0.01:
        return im
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            r = r + (255 - r) * w
            g = g + (192 - g) * w
            b = b + (102 - b) * w
            px[x, y] = (min(255, int(r * mr)), min(255, int(g * mg)), min(255, int(b * mb)), a)
    return out


# 按房间同款光照公式给树洞底部的围巾贴图着色并叠加到画面上。
def draw_stump_scarf_1x(bg_1x, scarf_key, dx=0, dy=0, time='night', mush_bright=True, tree_on=True, curt='open'):
    if not scarf_key:
        return
    sp = load(f'stump_scarf_{scarf_key}.png')
    amb_lit = {
        'day':   (1.04, 1.03, 1.02),
        'dusk':  (0.94, 0.90, 0.96),
        'night': (0.52, 0.56, 0.76),
    }
    amb_dim = {
        'day':   (1.02, 1.01, 1.00),
        'dusk':  (0.80, 0.78, 0.88),
        'night': (0.36, 0.39, 0.56),
    }
    amb_open = amb_lit[time] if (mush_bright or tree_on) else amb_dim[time]
    amb = tuple(a * (0.76 if time in ('day', 'dusk') else 0.80) for a in amb_open) if curt == 'closed' else amb_open
    x0, y0 = SCARF_POS[0] + dx, SCARF_POS[1] + dy
    spx = sp.load()
    bpx = bg_1x.load()
    for sy in range(sp.height):
        for sx in range(sp.width):
            r, g, b, al = spx[sx, sy]
            if al < 128:
                continue
            x, y = x0 + sx, y0 + sy
            if not (0 <= x < W and 0 <= y < H):
                continue
            d1 = ((x - 37) ** 2 + ((y - 77) * 1.15) ** 2) ** 0.5
            d2 = ((x - 10) ** 2 + ((y - 78) * 1.15) ** 2) ** 0.5
            dm = min(d1, d2)
            km = max(0.0, 1.0 - dm / 54.0) ** 1.5 * 0.58 if mush_bright else max(0.0, 1.0 - dm / 26.0) ** 1.5 * 0.24
            dg = ((x - 60) ** 2 + (y - 38) ** 2) ** 0.5
            kg = max(0.0, 1.0 - dg / 18.0) ** 1.5 * 0.22
            dt = ((x - 101) ** 2 + (y - 36) ** 2) ** 0.5
            ds = ((x - 101) ** 2 + (y - 11) ** 2) ** 0.5
            kt = max(0.0, 1.0 - dt / 34.0) ** 1.4 * 0.26 if tree_on else 0.0
            ks = max(0.0, 1.0 - ds / 10.0) ** 1.5 * 0.24 if tree_on else 0.0
            warm = min(1.0, km + kg + kt * 0.6)
            r = min(255, int(r + (255 - r) * warm * 0.52))
            g = min(255, int(g + (192 - g) * warm * 0.38))
            b = min(255, int(b + (102 - b) * warm * 0.16))
            if amb_open[0] < 1.0:
                lm = max(0.0, 1.0 - dm / 66.0) ** 0.9 if mush_bright else max(0.0, 1.0 - dm / 30.0) ** 0.9 * 0.38
                lt = (max(0.0, 1.0 - dt / 30.0) * 0.30 + ks) if tree_on else 0.0
                lg = max(0.0, 1.0 - dg / 20.0) * 0.22
                lift = min(1.0, lm * 0.85 + lt + lg)
            else:
                lift = 0.0
            m = [a + max(0.0, 1.0 - o) * lift for a, o in zip(amb, amb_open)]
            nr, ng, nb = min(255, int(r * m[0])), min(255, int(g * m[1])), min(255, int(b * m[2]))
            if time == 'day' and curt == 'open' and y >= 63:
                t = y - 63
                if 8 + t * 0.65 <= x <= 38 + t * 1.15:
                    nr = min(255, int(nr * 1.08 + 6))
                    ng = min(255, int(ng * 1.09 + 7))
                    nb = min(255, int(nb * 1.12 + 9))
            bpx[x, y] = (nr, ng, nb, 255)


# 在四倍画布上做最近邻弹性缩放，保持五官清晰和柔和光影。
def draw_fox_4x(big_canvas, pose, ax, ay, flip=False, sx=1.0, sy=1.0,
                time='night', mush_bright=True, tree_on=True, curt='open', oy_frac=1.0, scarf=None):
    warm, m, rim_k, rim_col = sample_light(ax, ay, time, mush_bright, tree_on, curt)
    base_sp = recolor_fox_scarf(load(f'fox_{pose}.png'), scarf)
    sp = tint_sprite(base_sp, warm, m)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp = sp.resize((sp.width * SCALE, sp.height * SCALE), Image.NEAREST)
    bw, bh = sp.width, sp.height
    dw = max(4, int(round(bw * sx)))
    dh = max(4, int(round(bh * sy)))
    if dw != bw or dh != bh:
        sp = sp.resize((dw, dh), Image.NEAREST)
    left = int(round(ax * SCALE - dw * 0.5))
    top = int(round(ay * SCALE - dh * oy_frac))
    big_canvas.paste(sp, (left, top), sp)
    if rim_k > 0.03:
        rm = load_up(f'fox_{pose}_rim.png')
        if flip:
            rm = rm.transpose(Image.FLIP_LEFT_RIGHT)
        if dw != bw or dh != bh:
            rm = rm.resize((dw, dh), Image.NEAREST)
        col_im = Image.new('RGBA', rm.size, rim_col + (255,))
        a = rm.getchannel('A').point(lambda v: int(v * rim_k))
        col_im.putalpha(a)
        big_canvas.paste(col_im, (left, top), col_im)


# 粒子系统。
class Fx:
    def __init__(self, seed=7):
        self.rng = random.Random(seed)
        self.items = []

    def add(self, x, y, vx=0.0, vy=0.0, g=0.0, sway=0.0, life=1.0, fade_in=0.0,
            color=(255, 248, 240), alpha=1.0, floor=0.0, glyph=None, layer='front'):
        self.items.append({
            'x': float(x), 'y': float(y), 'vx': float(vx), 'vy': float(vy),
            'g': float(g), 'sway': float(sway), 'age': 0.0, 'life': float(life),
            'fade_in': float(fade_in), 'color': color, 'alpha': float(alpha),
            'floor': float(floor), 'glyph': glyph, 'layer': layer,
        })

    def dust(self, x, y, n=4):
        for i in range(n):
            side = 1 if i % 2 else -1
            self.add(
                x + side * (3 + self.rng.random() * 3.5), y - 1,
                vy=-(3 + self.rng.random() * 4.5), life=0.36, color=(201, 163, 122), alpha=0.82,
            )

    def sparkle(self, x, y, n=2):
        cols = ((255, 230, 128), (255, 248, 214), (200, 230, 255))
        for i in range(n):
            self.add(
                x + self.rng.uniform(-4, 4), y + self.rng.uniform(-3, 1),
                vx=self.rng.uniform(-2.5, 2.5), vy=-self.rng.uniform(3.5, 6.5),
                sway=0.10, life=self.rng.uniform(0.8, 1.25), color=cols[i % 3],
            )

    def heart(self, x, y):
        self.add(x, y, vy=-4.5, life=2.0, sway=0.14, glyph='heart')

    def z(self, x, y):
        self.add(x, y, vy=-4.2, life=2.2, sway=0.14, glyph='z')

    def exclaim(self, x, y):
        self.add(x, y, vy=-1.8, life=1.2, glyph='exclaim')

    def exclaim_red(self, x, y):
        self.add(x, y, vy=-2.2, life=1.15, glyph='exclaim_red')

    def question(self, x, y):
        self.add(x, y, vy=-1.5, life=1.6, glyph='question')

    def angry(self, x, y):
        self.add(x, y, vy=-2.0, life=1.3, glyph='angry')

    def star(self, x, y):
        self.add(x, y, vy=-3.2, sway=0.10, life=1.4, glyph='star')

    def note(self, x, y):
        self.add(x, y, vx=1.2, vy=-4.0, sway=0.14, life=1.55, glyph='note')

    # 冒冷汗下滑水滴，参考小鱼项目的冷汗和泪滴重力效果。
    def sweat(self, x, y):
        self.add(x, y, vy=1.8, g=12.0, life=0.95, glyph='sweat')
        self.add(x + 1, y + 1, vy=1.8, g=12.0, life=0.95, color=(238, 250, 255), alpha=0.95)

    # 啃咬苹果或饼干时蹦出的小碎屑。
    def crumb(self, x, y, floor_y, cols=((226, 76, 76), (248, 224, 152), (212, 154, 90))):
        for i in range(3):
            self.add(
                x + self.rng.uniform(-1.5, 2.0), y,
                vx=self.rng.uniform(-6.0, 6.0), vy=-self.rng.uniform(6.0, 13.0),
                g=110.0, life=1.0, floor=floor_y - 1, color=cols[i % len(cols)],
            )

    # 吓一跳炸毛时飘起的小撮橙白绒毛。
    def fur(self, x, y, n=4):
        cols = ((240, 138, 58), (255, 241, 220), (200, 104, 36))
        for i in range(n):
            self.add(
                x + self.rng.uniform(-4.5, 4.5), y + self.rng.uniform(-3.0, 2.0),
                vx=self.rng.uniform(-7.0, 7.0), vy=-self.rng.uniform(5.0, 11.0),
                g=12.0, sway=0.18, life=self.rng.uniform(0.95, 1.45), color=cols[i % 3],
            )

    # 追蝴蝶或拨羽毛时飘散的柔光微粒。
    def flutter(self, x, y, cols=((185, 212, 244), (255, 241, 220), (244, 154, 160)), n=5):
        for i in range(n):
            self.add(
                x + self.rng.uniform(-5.0, 5.0), y + self.rng.uniform(-4.0, 2.0),
                vx=self.rng.uniform(-4.0, 4.0), vy=-self.rng.uniform(3.5, 8.0),
                sway=0.16, life=self.rng.uniform(0.85, 1.35), color=cols[i % len(cols)],
            )

    def dots(self, x, y):
        self.add(x, y, vy=-1.0, life=1.9, glyph='dots')

    def tilde(self, x, y):
        self.add(x, y, vy=-1.8, life=1.4, sway=0.08, glyph='tilde')

    def puff(self, x, y, face=1):
        self.add(x, y, vx=face * 2.5, vy=-2.2, sway=0.06, life=0.85, fade_in=0.2,
                 color=(236, 244, 252), alpha=0.60)

    def step(self):
        alive = []
        for p in self.items:
            p['age'] += DT
            if p['age'] >= p['life']:
                continue
            p['vy'] += p['g'] * DT
            p['x'] += p['vx'] * DT + (math.sin(p['age'] * 3.0) * p['sway'] if p['sway'] else 0.0)
            p['y'] += p['vy'] * DT
            if p['floor'] and p['y'] >= p['floor']:
                p['y'] = p['floor']
                p['vx'] = p['vy'] = p['g'] = 0.0
            alive.append(p)
        self.items = alive

    def draw(self, canvas, layer='front'):
        for p in self.items:
            if p['layer'] != layer:
                continue
            r = p['age'] / max(0.001, p['life'])
            a = max(0.0, 1.0 - r) if p['glyph'] else (max(0.0, (1.0 - r) / 0.35) if r > 0.65 else 1.0)
            if p['fade_in'] and r < p['fade_in']:
                a *= r / p['fade_in']
            a *= p['alpha']
            if a <= 0.02:
                continue
            if p['glyph']:
                pts, col = GLYPHS[p['glyph']]
                for dx, dy in pts:
                    blend_px(canvas, p['x'] + dx, p['y'] + dy, col, a)
            else:
                blend_px(canvas, p['x'], p['y'], p['color'], a)


# 环境氛围，负责落雪，热气，蘑菇微光和流星。
class Ambient:
    def __init__(self, seed=11):
        self.rng = random.Random(seed)
        self.flakes = [
            {
                'x': self.rng.uniform(13, 37),
                'y': self.rng.uniform(10, 39),
                'v': self.rng.uniform(2.8, 5.2),
                'ph': self.rng.uniform(0, 6.28),
            }
            for _ in range(14)
        ]
        self.steam_t = 0.15
        self.mote_t = 0.40

    def step_and_draw(self, canvas, fx, sec, curt='open', mush_bright=True, star_t=None):
        self.steam_t -= DT
        if self.steam_t <= 0:
            self.steam_t = self.rng.uniform(0.55, 0.90)
            fx.add(
                70 + round(self.rng.uniform(-1, 1)), 39,
                vy=-2.8, sway=0.07, life=1.7, fade_in=0.22,
                color=(255, 248, 240), alpha=0.52, layer='back',
            )
        if mush_bright:
            self.mote_t -= DT
            if self.mote_t <= 0:
                self.mote_t = self.rng.uniform(1.2, 2.2)
                mx = 37 + self.rng.uniform(-2, 3) if self.rng.random() < 0.7 else 10 + self.rng.uniform(-1, 2)
                fx.add(
                    mx, 74,
                    vx=self.rng.uniform(-0.6, 0.6), vy=-self.rng.uniform(0.8, 1.4),
                    sway=0.04, life=self.rng.uniform(3.0, 4.4), fade_in=0.25,
                    color=(255, 224, 160), alpha=0.45, layer='back',
                )
        if curt == 'open':
            for fl in self.flakes:
                fl['y'] += fl['v'] * DT
                fl['ph'] += DT * 1.4
                if fl['y'] >= 38:
                    fl['y'] = 10 - self.rng.uniform(0, 2)
                    fl['x'] = self.rng.uniform(13, 37)
                x = int(round(fl['x'] + math.sin(fl['ph']) * 1.1))
                y = int(round(fl['y']))
                if 10 <= y < 40 and y not in (24, 25) and x not in (24, 25):
                    cw = curtain_open_w(y)
                    if 5 + cw <= x <= 44 - cw:
                        blend_px(canvas, x, y, (255, 255, 255), 0.80)
            if star_t is not None and 0.0 <= sec - star_t < 0.7:
                p = (sec - star_t) / 0.7
                x0 = 23 - int(p * 10)
                y0 = 11 + int(p * 7)
                tail = ((255, 255, 255), (255, 244, 200), (232, 220, 168), (184, 176, 140))
                for k, col in enumerate(tail):
                    x, y = x0 + k, y0 - k // 2
                    if 10 <= y < 24 and x not in (24, 25):
                        cw = curtain_open_w(y)
                        if 5 + cw <= x <= 44 - cw:
                            blend_px(canvas, x, y, col, 0.88)


# 礼盒开关控制器，三拍侧翻盒盖，彩蛋贴近盒口探出。
class GiftPop:
    OPEN_DUR = 0.36
    CLOSE_DUR = 0.27

    def __init__(self):
        self.entries = []

    def open(self, box_idx, item_name, fx):
        for e in self.entries:
            if e['phase'] != 'close':
                e['phase'] = 'close'
                e['t'] = 0.0
        bx, by, bw, bh = BOXES[box_idx]
        self.entries.append({
            'idx': box_idx, 'box': (bx, by, bw, bh), 'item': item_name,
            'phase': 'open', 't': 0.0, 'spark_t': 0.40,
        })
        fx.sparkle(bx + bw * 0.5, by - 1, 2)

    def close(self, box_idx=None):
        for e in self.entries:
            if e['phase'] != 'close' and (box_idx is None or e['idx'] == box_idx):
                e['phase'] = 'close'
                e['t'] = 0.0

    def update_and_draw(self, canvas, fx):
        alive = []
        for e in self.entries:
            e['t'] += DT
            if e['phase'] == 'open' and e['t'] >= self.OPEN_DUR:
                e['phase'] = 'show'
                e['t'] = 0.0
            elif e['phase'] == 'show':
                e['spark_t'] -= DT
                if e['item'] in SELF_LIT_PROPS and e['spark_t'] <= 0:
                    e['spark_t'] = 0.65
                    bx, by, bw, _ = e['box']
                    fx.sparkle(bx + bw * 0.5, by - 3, 1)
            elif e['phase'] == 'close' and e['t'] >= self.CLOSE_DUR:
                continue

            p = (
                min(1.0, e['t'] / self.OPEN_DUR)
                if e['phase'] == 'open'
                else (max(0.0, 1.0 - e['t'] / self.CLOSE_DUR) if e['phase'] == 'close' else 1.0)
            )
            ease = ease_out(p)
            bx, by, bw, _ = e['box']
            beat = 0 if p < 0.30 else (1 if p < 0.62 else 2)
            lid = load(f'gift_lid{e["idx"]}_{beat}.png')
            paste_alpha(canvas, lid, bx - 2, by - 3, min(1.0, p * 2.5))

            if p > 0.15:
                im = load(f'{e["item"]}.png')
                x0, y0, x1, y1 = im.getbbox() or (0, 0, im.width, im.height)
                vis_h = y1 - y0
                is_float = e['item'] in FLOAT_PROPS
                vis = min(1.0, (p - 0.15) / 0.85)
                bob = math.sin(e['t'] * 4.0) * 0.6 if (e['phase'] == 'show' and is_float) else 0.0
                hover = ease * (1.5 if is_float else 1.0) + bob
                ix = clamp(bx + bw * 0.5 - (x0 + x1) * 0.5, 0.0, float(W - x1))
                iy = by - y1 + vis_h * (1.0 - (0.4 + 0.6 * ease)) - hover
                alpha = vis * (0.82 if e['item'] == 'ghost' else 1.0)
                paste_alpha(canvas, im, ix, iy, alpha)
            alive.append(e)
        self.entries = alive


# 八种礼盒产出的专属反应剧本，每次开盒只稳稳触发一个清晰神态和对应特效，不反复抽动。
GIFT_REACTIONS = {
    'butterfly': (
        {'pose': 'walk_1',  'dur': 0.42, 'hop': 4.5, 'fx': ('flutter_blue',)},
        {'pose': 'happy_0', 'dur': 1.15, 'sq': 2.0, 'glyph': 'heart'},
    ),
    'cat': (
        {'pose': 'sit_2',   'dur': 1.45, 'sq': 1.6, 'glyph': 'heart'},
    ),
    'apple': (
        {'pose': 'chew_0',  'dur': 0.60, 'sq': 1.5, 'fx': ('crumb',)},
        {'pose': 'chew_1',  'dur': 0.90, 'sq': 1.2, 'glyph': 'tilde'},
    ),
    'bell': (
        {'pose': 'idle_1',  'dur': 1.45, 'sq': 1.5, 'glyph': 'note', 'fx': ('box_sparkle',)},
    ),
    'star': (
        {'pose': 'sniff_1', 'dur': 1.45, 'sq': 1.5, 'glyph': 'star', 'fx': ('box_sparkle',)},
    ),
    'feather': (
        {'pose': 'happy_0', 'dur': 1.45, 'sq': 1.8, 'glyph': 'heart', 'fx': ('flutter_teal',)},
    ),
    'ghost': (
        {'pose': 'shock_0', 'dur': 0.45, 'sq': 2.6, 'glyph': 'exclaim_red', 'fx': ('sweat', 'fur')},
        {'pose': 'shock_1', 'dur': 1.15, 'sq': 1.0},
    ),
    'sparkles': (
        {'pose': 'sit_2',   'dur': 1.45, 'sq': 1.2, 'glyph': 'question', 'fx': ('sweat', 'box_sparkle')},
    ),
}


# 礼盒反应播放器，按步骤驱动姿态，微跳，表情，冷汗和多种粒子特效。
class GiftReactor:
    def __init__(self):
        self.steps = ()
        self.idx = 0
        self.t = 0.0
        self.box_idx = 0
        self.entered = False

    def start(self, item_name, box_idx):
        self.steps = GIFT_REACTIONS.get(item_name, GIFT_REACTIONS['feather'])
        self.idx = 0
        self.t = 0.0
        self.box_idx = box_idx
        self.entered = False

    def _trigger_fx(self, tag, fox, fx):
        bx, by, bw, _ = BOXES[self.box_idx]
        if tag == 'box_sparkle':
            fx.sparkle(bx + bw * 0.5, by - 3, 3)
        elif tag == 'head_sparkle':
            fx.sparkle(fox.x + 2 * fox.face, fox.y - 15, 4)
        elif tag == 'head_star':
            fx.star(fox.x - 4 * fox.face, fox.y - 16)
        elif tag == 'sweat':
            fx.sweat(fox.x - 6 * fox.face, fox.y - 15)
        elif tag == 'fur':
            fx.fur(fox.x, fox.y - 9, 4)
        elif tag == 'crumb':
            fx.crumb(fox.x + 5 * fox.face, fox.y - 9, fox.ground)
        elif tag == 'flutter_blue':
            fx.flutter(bx + bw * 0.5, by - 4, ((185, 212, 244), (255, 241, 220), (244, 154, 160)), 5)
        elif tag == 'flutter_teal':
            fx.flutter(bx + bw * 0.5, by - 5, ((72, 178, 150), (232, 186, 74), (70, 180, 220)), 5)

    def step(self, fox, fx):
        if self.idx >= len(self.steps):
            fox.wig = 0.0
            fox.lift = 0.0
            if fox.state == 'binky':
                fox.state = 'idle'
            return True
        cur = self.steps[self.idx]
        if not self.entered:
            self.entered = True
            if 'sq' in cur:
                fox.squish(cur['sq'])
            if 'glyph' in cur:
                getattr(fx, cur['glyph'])(fox.x + 2 * fox.face, fox.y - 17)
            for tag in cur.get('fx', ()):
                self._trigger_fx(tag, fox, fx)

        self.t += DT
        fox.pose = cur['pose']
        fox.wig = round(math.sin(self.t * 26.0)) * cur['wig'] if 'wig' in cur else 0.0
        if 'hop' in cur:
            k = min(1.0, self.t / cur['dur'])
            fox.state = 'binky'
            fox.lift = math.sin(k * math.pi) * cur['hop']
            if k > 0.55:
                fox.pose = 'happy_1'
        else:
            if fox.state == 'binky':
                fox.state = 'idle'
            fox.lift = 0.0

        if self.t >= cur['dur']:
            if 'hop' in cur:
                fox.lift = 0.0
                fox.state = 'idle'
                fx.dust(fox.x, fox.ground, 3)
            self.idx += 1
            self.t = 0.0
            self.entered = False
            if self.idx >= len(self.steps):
                fox.wig = 0.0
                return True
        return False


# 狐狸角色控制器，管理弹簧，蹦走，跳跃和身上围巾配色。
class Fox:
    def __init__(self, x, y, face=1, pose='sit_0', scarf=None):
        self.x = float(x)
        self.y = float(y)
        self.ground = float(y)
        self.face = face
        self.pose = pose
        self.scarf = scarf
        self.sq = 0.0
        self.sqv = 0.0
        self.wig = 0.0
        self.lift = 0.0
        self.state = 'idle'
        self.t = 0.0
        self.hop_t = 0.0
        self.gait = GAIT['hop']
        self.vx = 0.0
        self.vy = 0.0
        self.jump = None

    def squish(self, impulse=2.8):
        self.sqv += impulse

    def update_spring(self):
        if self.state == 'held':
            return
        if self.state == 'sleep':
            self.sq = math.sin(self.t * 2.1) * 0.055
            self.sqv = 0.0
            return
        if self.sq or self.sqv:
            self.sqv += (-220.0 * self.sq - 7.5 * self.sqv) * DT
            self.sq = clamp(self.sq + self.sqv * DT, -0.28, 0.34)
            if abs(self.sq) < 0.003 and abs(self.sqv) < 0.04:
                self.sq = self.sqv = 0.0

    def hop_frame(self):
        seq = self.gait['seq']
        return seq[int(self.hop_t / self.gait['step']) % len(seq)]

    def step_hop_to(self, tx, ty, gait_name='hop'):
        if self.state != 'hop':
            self.state = 'hop'
            self.hop_t = 0.0
            self.gait = GAIT[gait_name]
        self.hop_t += DT
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if abs(dx) > 0.4:
            self.face = 1 if dx > 0 else -1
        hf = self.hop_frame()
        hl = HOP[hf][2] * self.gait['lift']
        self.lift = hl
        if hf == 1:
            self.pose = 'walk_1'
        elif hf == 2:
            self.pose = 'walk_2'
        elif hf == 3:
            self.pose = 'walk_3'
        else:
            self.pose = 'sit_0'
        if dist > 0.5 and hl > 0:
            step = min(dist, self.gait['speed'] * DT)
            self.x += dx / dist * step
            self.y += dy / dist * step
            self.ground = self.y
        seq = self.gait['seq']
        if dist <= 0.5 and int(self.hop_t / self.gait['step']) % len(seq) == 0:
            self.x, self.y, self.ground = float(tx), float(ty), float(ty)
            self.lift = 0.0
            self.state = 'idle'
            self.pose = 'sit_0'
            return True
        return False

    def start_jump(self, tx, ty, dur=0.46, h=9.5, pose='walk_1'):
        self.state = 'jump'
        self.t = 0.0
        self.lift = 0.0
        self.sqv -= 2.5
        if abs(tx - self.x) > 0.5:
            self.face = 1 if tx > self.x else -1
        self.jump = (self.x, self.y, float(tx), float(ty), dur, h, pose)

    def step_jump(self, fx):
        fx0, fy0, tx, ty, dur, h, pose = self.jump
        self.t += DT
        k = min(1.0, self.t / dur)
        self.x = fx0 + (tx - fx0) * k
        self.y = fy0 + (ty - fy0) * k - math.sin(k * math.pi) * h
        self.ground = fy0 if k < 0.55 else ty
        self.lift = max(0.0, self.ground - self.y)
        self.pose = pose if k < 0.55 else 'walk_2'
        if k >= 1.0:
            self.x, self.y, self.ground = tx, ty, ty
            self.lift = 0.0
            self.sqv += 5.8
            fx.dust(self.x, self.ground, 4)
            self.state = 'idle'
            return True
        return False

    def draw_shadow_1x(self, bg_1x, shadow=True):
        if shadow and self.state != 'held':
            draw_shadow(bg_1x, self.x, self.ground, self.lift)

    def draw_body_4x(self, big_canvas, time='night', mush_bright=True, tree_on=True, curt='open', oy_frac=1.0):
        self.update_spring()
        if self.state == 'held':
            sx = (1.0 + self.sq * 0.78) * 0.95
            sy = (1.0 - self.sq * 0.92) * 1.06
        elif self.state == 'hop':
            hx, hy, _ = HOP[self.hop_frame()]
            sx = (1.0 + self.sq * 0.78) * hx
            sy = (1.0 - self.sq * 0.92) * hy
        elif self.state == 'fall':
            st = min(0.18, abs(self.vy) / 1150.0)
            sx = 1.0 + self.sq * 0.78 - st * 0.5
            sy = 1.0 - self.sq * 0.92 + st
        else:
            sx = 1.0 + self.sq * 0.78
            sy = 1.0 - self.sq * 0.92
        dy = -self.lift if self.state in ('hop', 'binky') else 0.0
        draw_fox_4x(
            big_canvas,
            self.pose,
            self.x + self.wig,
            self.y + dy,
            flip=(self.face < 0),
            sx=sx,
            sy=sy,
            time=time,
            mush_bright=mush_bright,
            tree_on=tree_on,
            curt=curt,
            oy_frac=oy_frac,
            scarf=self.scarf,
        )


# 合成单帧四倍画面。
def compose_frame(bg_1x, fox, fx, time='night', mush_bright=True, tree_on=True, curt='open',
                  shadow=True, oy_frac=1.0, cursor=None):
    fx.step()
    fx.draw(bg_1x, layer='back')
    fox.draw_shadow_1x(bg_1x, shadow=shadow)
    big = bg_1x.convert('RGB').resize((W * SCALE, H * SCALE), Image.NEAREST)
    fox.draw_body_4x(big, time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, oy_frac=oy_frac)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fx.draw(ov, layer='front')
    if cursor is not None:
        draw_cursor(ov, cursor[0], cursor[1])
    ov_big = ov.resize((W * SCALE, H * SCALE), Image.NEAREST)
    big.paste(ov_big, (0, 0), ov_big)
    return big


# 全片共用固定调色盘，底图自动分配色彩并把狐狸，围巾，道具和特效原色锁定进调色盘，避免偏色和背景闪烁。
def build_master_palette(frames, extra_scarves=None, extra_props=None):
    pinned = []
    seen = set()

    def pin(rgb):
        t = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
        if t not in seen:
            seen.add(t)
            pinned.append(t)

    for c in FOX_PAL.values():
        pin(hx(c))
    for _, col in GLYPHS.values():
        pin(col)
    pin((238, 250, 255))
    if extra_scarves:
        for sk in extra_scarves:
            for c in SCARF_STYLES[sk]['fox']:
                pin(hx(c))
            for c in SCARF_STYLES[sk]['stump'].values():
                pin(hx(c))
    if extra_props:
        for pk in extra_props:
            im = load(f'{pk}.png')
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = im.getpixel((x, y))
                    if a > 128:
                        pin((r, g, b))

    pinned = pinned[:64]
    bg_slots = 256 - len(pinned)
    picks = (frames[0], frames[len(frames) // 3], frames[(len(frames) * 2) // 3], frames[-1])
    sw, sh = W * 2, H * 2
    strip = Image.new('RGB', (sw * len(picks), sh), (48, 32, 22))
    for i, fr in enumerate(picks):
        strip.paste(fr.resize((sw, sh), Image.NEAREST), (i * sw, 0))
    q = strip.quantize(colors=bg_slots, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = list(q.getpalette()[:bg_slots * 3])
    for r, g, b in pinned:
        pal.extend((r, g, b))
    pal.extend([0] * (768 - len(pal)))
    master = Image.new('P', (1, 1))
    master.putpalette(pal)
    return master


def save_gif(frames, name, end_stage, extra_scarves=None, extra_props=None):
    os.makedirs(PREV_DIR, exist_ok=True)
    out = os.path.join(PREV_DIR, f'{name}.gif')
    master = build_master_palette(frames, extra_scarves=extra_scarves, extra_props=extra_props)
    pal_frames = [fr.quantize(palette=master, dither=Image.Dither.NONE) for fr in frames]
    pal_frames[0].save(
        out,
        save_all=True,
        append_images=pal_frames[1:],
        duration=int(round(1000 / FPS)),
        loop=0,
        optimize=False,
    )
    print(f'{name}.gif: {len(frames)} frames ({len(frames) / FPS:.1f}s) end={end_stage}')
