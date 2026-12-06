# 动图核心引擎，包含高清弹性缩放，粒子，环境，礼盒，狐狸控制器和导出工具。
from PIL import Image
import math, os, random

from palette import ASSETS_DIR, PREV_DIR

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
    'heart':   (((0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)), (240, 122, 142)),
    'z':       (((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)), (232, 236, 255)),
    'exclaim': (((0, 0), (0, 1), (0, 2), (0, 4)), (255, 232, 146)),
    'dots':    (((0, 0), (2, 0), (4, 0)), (236, 230, 218)),
    'tilde':   (((0, 1), (1, 0), (2, 1), (3, 0)), (248, 238, 224)),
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


def calc_rim(cx, cy, mush_bright=True, tree_on=True):
    fx, fy = cx, cy - 7
    r = 0.0
    if mush_bright:
        d1 = math.hypot(fx - 37, fy - 77)
        d2 = math.hypot(fx - 10, fy - 78)
        r = max(r, max(0.0, 1.0 - min(d1, d2) / 36.0) * 0.85)
    if tree_on:
        dt = math.hypot(fx - 101, fy - 42)
        r = max(r, max(0.0, 1.0 - dt / 42.0) * 0.68)
    return r


# 在四倍画布上做最近邻弹性缩放，保持五官清晰。
def draw_fox_4x(big_canvas, pose, ax, ay, flip=False, sx=1.0, sy=1.0, rim_alpha=0.0, oy_frac=1.0):
    sp = load_up(f'fox_{pose}.png')
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    bw, bh = sp.width, sp.height
    dw = max(4, int(round(bw * sx)))
    dh = max(4, int(round(bh * sy)))
    if dw != bw or dh != bh:
        sp = sp.resize((dw, dh), Image.NEAREST)
    left = int(round(ax * SCALE - dw * 0.5))
    top = int(round(ay * SCALE - dh * oy_frac))
    big_canvas.paste(sp, (left, top), sp)
    if rim_alpha > 0.05:
        rm = load_up(f'fox_{pose}_rim.png')
        if flip:
            rm = rm.transpose(Image.FLIP_LEFT_RIGHT)
        if dw != bw or dh != bh:
            rm = rm.resize((dw, dh), Image.NEAREST)
        rm = rm.copy()
        a = rm.getchannel('A').point(lambda v: int(v * min(1.0, rim_alpha)))
        rm.putalpha(a)
        big_canvas.paste(rm, (left, top), rm)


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
                'x': self.rng.uniform(8, 38),
                'y': self.rng.uniform(10, 38),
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
                if fl['y'] >= 36:
                    fl['y'] = 10 - self.rng.uniform(0, 2)
                    fl['x'] = self.rng.uniform(8, 38)
                x = int(round(fl['x'] + math.sin(fl['ph']) * 1.1))
                y = int(round(fl['y']))
                if 8 <= x < 38 and 10 <= y < 38 and x not in (22, 23) and y not in (23, 24):
                    blend_px(canvas, x, y, (255, 255, 255), 0.80)
            if star_t is not None and 0.0 <= sec - star_t < 0.7:
                p = (sec - star_t) / 0.7
                x0 = 20 - int(p * 10)
                y0 = 11 + int(p * 7)
                tail = ((255, 255, 255), (255, 244, 200), (232, 220, 168), (184, 176, 140))
                for k, col in enumerate(tail):
                    x, y = x0 + k, y0 - k // 2
                    if 8 <= x < 38 and 10 <= y < 23 and x not in (22, 23):
                        blend_px(canvas, x, y, col, 0.88)


# 礼盒开关控制器，彩蛋在盒顶浮起轻晃。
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
            'phase': 'open', 't': 0.0, 'spark_t': 0.45,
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
                if e['spark_t'] <= 0:
                    e['spark_t'] = 0.90
                    bx, by, bw, _ = e['box']
                    fx.sparkle(bx + bw * 0.5, by - 4, 1)
            elif e['phase'] == 'close' and e['t'] >= self.CLOSE_DUR:
                continue

            p = (
                min(1.0, e['t'] / self.OPEN_DUR)
                if e['phase'] == 'open'
                else (max(0.0, 1.0 - e['t'] / self.CLOSE_DUR) if e['phase'] == 'close' else 1.0)
            )
            ease = ease_out(p)
            bx, by, bw, _ = e['box']
            lid = load(f'gift_open_{e["idx"]}.png')
            paste_alpha(canvas, lid, bx, by, min(1.0, p * 2.5))

            if p > 0.15:
                im = load(f'{e["item"]}.png')
                vis = min(1.0, (p - 0.15) / 0.85)
                bob = math.sin(e['t'] * 3.4) * 0.8 if e['phase'] == 'show' else 0.0
                hover = ease * 3.0 + bob
                ix = bx + (bw - im.width) * 0.5
                iy = by - im.height * (0.4 + 0.6 * ease) - hover
                paste_alpha(canvas, im, ix, iy, vis)
            alive.append(e)
        self.entries = alive


# 狐狸角色控制器，管理弹簧，蹦走和跳跃。
class Fox:
    def __init__(self, x, y, face=1, pose='sit_0'):
        self.x = float(x)
        self.y = float(y)
        self.ground = float(y)
        self.face = face
        self.pose = pose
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

    def draw_body_4x(self, big_canvas, mush_bright=True, tree_on=True, oy_frac=1.0):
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
            rim_alpha=calc_rim(self.x, self.y, mush_bright=mush_bright, tree_on=tree_on),
            oy_frac=oy_frac,
        )


# 合成单帧四倍画面。
def compose_frame(bg_1x, fox, fx, mush_bright=True, tree_on=True, shadow=True, oy_frac=1.0, cursor=None):
    fx.step()
    fx.draw(bg_1x, layer='back')
    fox.draw_shadow_1x(bg_1x, shadow=shadow)
    big = bg_1x.convert('RGB').resize((W * SCALE, H * SCALE), Image.NEAREST)
    fox.draw_body_4x(big, mush_bright=mush_bright, tree_on=tree_on, oy_frac=oy_frac)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fx.draw(ov, layer='front')
    if cursor is not None:
        draw_cursor(ov, cursor[0], cursor[1])
    ov_big = ov.resize((W * SCALE, H * SCALE), Image.NEAREST)
    big.paste(ov_big, (0, 0), ov_big)
    return big


# 全片共用固定调色盘，保留狐狸和道具原色，保证背景不闪烁。
def build_master_palette(frames):
    picks = (frames[0], frames[len(frames) // 3], frames[(len(frames) * 2) // 3], frames[-1])
    sw, sh = W * 2, H * 2
    strip = Image.new('RGB', (sw * len(picks) + 128, sh), (48, 32, 22))
    for i, fr in enumerate(picks):
        strip.paste(fr.resize((sw, sh), Image.NEAREST), (i * sw, 0))
    ox = sw * len(picks)
    for k, name in enumerate(('fox_sit_0.png', 'fox_happy_0.png', 'fox_cold_0.png', 'feather.png', 'ghost.png')):
        sp = load(name).resize((64, 64), Image.NEAREST)
        strip.paste(sp, (ox + (k % 2) * 64, (k // 2) * 60), sp)
    return strip.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def save_gif(frames, name, end_stage):
    os.makedirs(PREV_DIR, exist_ok=True)
    out = os.path.join(PREV_DIR, f'{name}.gif')
    master = build_master_palette(frames)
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
