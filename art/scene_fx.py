# 动图基础工具，贴图缓存，粒子系统，环境氛围和礼盒反应控制器。
from PIL import Image
import math
import os
import random

from lighting import draw_lit_overlay_1x
from palette import ASSETS_DIR, ROOM_H, ROOM_W
from props import FLOAT_PROPS, SELF_LIT_PROPS
from room import is_exposed_glass
from room_fx import GIFT_BOXES

SCALE = 4
FPS = 20
DT = 1.0 / FPS
GRAV = 250.0
EPS = 1e-6

CACHE = {}
UP_CACHE = {}

# 气泡与反应像素图标。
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
        with Image.open(os.path.join(ASSETS_DIR, name)) as im:
            CACHE[name] = im.convert('RGBA')
    return CACHE[name]


def load_up(name):
    if name not in UP_CACHE:
        im = load(name)
        UP_CACHE[name] = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
    return UP_CACHE[name]


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def ease_out(p):
    return 1.0 - (1.0 - clamp(p, 0.0, 1.0)) ** 3


def smoothstep(p):
    t = clamp(p, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blend_px(px, x, y, col, a=1.0):
    ix, iy = int(round(x)), int(round(y))
    a = clamp(a, 0.0, 1.0)
    if not (0 <= ix < ROOM_W and 0 <= iy < ROOM_H) or a <= 0.02:
        return
    r, g, b, al = px[ix, iy]
    if al == 0:
        px[ix, iy] = (col[0], col[1], col[2], int(255 * a))
    elif al == 255:
        px[ix, iy] = (
            int(r * (1.0 - a) + col[0] * a),
            int(g * (1.0 - a) + col[1] * a),
            int(b * (1.0 - a) + col[2] * a),
            255,
        )
    else:
        ba = al / 255.0
        oa = a + ba * (1.0 - a)
        px[ix, iy] = (
            int((col[0] * a + r * ba * (1.0 - a)) / oa),
            int((col[1] * a + g * ba * (1.0 - a)) / oa),
            int((col[2] * a + b * ba * (1.0 - a)) / oa),
            int(255 * oa),
        )


def paste_alpha(canvas, im, x, y, alpha=1.0):
    if alpha <= 0.02:
        return
    if alpha < 0.99:
        im = im.copy()
        a = im.getchannel('A').point(lambda v: int(v * clamp(alpha, 0.0, 1.0)))
        im.putalpha(a)
    canvas.paste(im, (int(round(x)), int(round(y))), im)


# 粒子和情绪特效系统。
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

    def sweat(self, x, y):
        self.add(x, y, vy=1.8, g=12.0, life=0.95, glyph='sweat')
        self.add(x + 1, y + 1, vy=1.8, g=12.0, life=0.95, color=(238, 250, 255), alpha=0.95)

    def tear(self, x, y):
        self.add(x, y, vy=3.0, g=14.0, life=0.85, color=(122, 200, 244), alpha=0.95)

    def crumb(self, x, y, floor_y, cols=((226, 76, 76), (248, 224, 152), (212, 154, 90)), n=3, life=0.75, g=115.0):
        for i in range(n):
            self.add(
                x + self.rng.uniform(-1.0, 1.4), y,
                vx=self.rng.uniform(-4.5, 4.5), vy=-self.rng.uniform(4.0, 8.5),
                g=g, life=life, floor=floor_y - 1, color=cols[i % len(cols)],
            )

    def droplet(self, x, y, col=(150, 88, 48)):
        self.add(x, y, vx=self.rng.uniform(-2.0, 2.4), vy=-5.8, g=48.0, life=0.34, color=col, alpha=0.88)

    def fur(self, x, y, n=4):
        cols = ((240, 138, 58), (255, 241, 220), (200, 104, 36))
        for i in range(n):
            self.add(
                x + self.rng.uniform(-4.5, 4.5), y + self.rng.uniform(-3.0, 2.0),
                vx=self.rng.uniform(-7.0, 7.0), vy=-self.rng.uniform(5.0, 11.0),
                g=12.0, sway=0.18, life=self.rng.uniform(0.95, 1.45), color=cols[i % 3],
            )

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
        px = canvas.load()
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
                    blend_px(px, p['x'] + dx, p['y'] + dy, col, a)
            else:
                blend_px(px, p['x'], p['y'], p['color'], a)


# 窗外落雪，热气，蘑菇微光和流星控制器。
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

    def step_and_draw(self, canvas, fx, sec, curt='open', mush_bright=True, star_t=None,
                      steam_on=True, steam_pos=(70, 39), gh_glow=False):
        if steam_on:
            self.steam_t -= DT
            if self.steam_t <= 0:
                self.steam_t = self.rng.uniform(0.55, 0.90)
                fx.add(
                    steam_pos[0] + round(self.rng.uniform(-1, 1)), steam_pos[1],
                    vy=-2.8, sway=0.07, life=1.45, fade_in=0.22,
                    color=(255, 248, 240), alpha=0.50, layer='back',
                )
        if gh_glow and math.sin(sec * 2.4) > 0.45:
            cpx = canvas.load()
            for wx, wy in ((59, 39), (62, 39)):
                cpx[wx, wy] = (255, 250, 210, 255)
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
            px = canvas.load()
            for fl in self.flakes:
                fl['y'] += fl['v'] * DT
                fl['ph'] += DT * 1.4
                if fl['y'] >= 38:
                    fl['y'] = 10 - self.rng.uniform(0, 2)
                    fl['x'] = self.rng.uniform(13, 37)
                x = int(round(fl['x'] + math.sin(fl['ph']) * 1.1))
                y = int(round(fl['y']))
                if is_exposed_glass(x, y):
                    blend_px(px, x, y, (255, 255, 255), 0.80)
            if star_t is not None and 0.0 <= sec - star_t < 0.7:
                p = (sec - star_t) / 0.7
                x0 = 23 - int(p * 10)
                y0 = 11 + int(p * 7)
                tail = ((255, 255, 255), (255, 244, 200), (232, 220, 168), (184, 176, 140))
                for k, col in enumerate(tail):
                    x, y = x0 + k, y0 - k // 2
                    if y < 24 and is_exposed_glass(x, y):
                        blend_px(px, x, y, col, 0.88)


# 礼盒翻盖与彩蛋弹出控制器。
class GiftPop:
    OPEN_DUR = 0.36
    CLOSE_DUR = 0.27

    def __init__(self):
        self.entries = []

    def _begin_close(self, e):
        if e['phase'] == 'open':
            p = min(1.0, e['t'] / self.OPEN_DUR)
            e['t'] = (1.0 - p) * self.CLOSE_DUR
        else:
            e['t'] = 0.0
        e['phase'] = 'close'

    def open(self, box_idx, item_name, fx):
        kept = []
        for e in self.entries:
            if e['idx'] == box_idx:
                continue
            if e['phase'] != 'close':
                self._begin_close(e)
            kept.append(e)
        self.entries = kept
        box = GIFT_BOXES[box_idx]
        bx, by, bw, bh = box['x'], box['y'], box['w'], box['h']
        self.entries.append({
            'idx': box_idx, 'box': (bx, by, bw, bh), 'item': item_name,
            'phase': 'open', 't': 0.0, 'spark_t': 0.40,
        })
        fx.sparkle(bx + bw * 0.5, by - 1, 2)

    def close(self, box_idx=None):
        for e in self.entries:
            if e['phase'] != 'close' and (box_idx is None or e['idx'] == box_idx):
                self._begin_close(e)

    def update_and_draw(self, canvas, fx, time='night', mush_bright=True, tree_on=True, curt='open'):
        alive = []
        for e in self.entries:
            e['t'] += DT
            if e['phase'] == 'open' and e['t'] + EPS >= self.OPEN_DUR:
                e['phase'] = 'show'
                e['t'] = 0.0
            elif e['phase'] == 'show':
                e['spark_t'] -= DT
                if e['item'] in SELF_LIT_PROPS and e['spark_t'] <= 0:
                    e['spark_t'] = 0.65
                    bx, by, bw, _ = e['box']
                    fx.sparkle(bx + bw * 0.5, by - 3, 1)
            elif e['phase'] == 'close' and e['t'] + EPS >= self.CLOSE_DUR:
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
            draw_lit_overlay_1x(
                canvas, lid, (bx - 2, by - 3), alpha=min(1.0, p * 2.5),
                time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, with_shadow=False,
            )

            if p > 0.15:
                im = load(f'{e["item"]}.png')
                x0, y0, x1, y1 = im.getbbox() or (0, 0, im.width, im.height)
                vis_h = y1 - y0
                is_float = e['item'] in FLOAT_PROPS
                vis = min(1.0, (p - 0.15) / 0.85)
                bob = math.sin(e['t'] * 4.0) * 0.6 if (e['phase'] == 'show' and is_float) else 0.0
                hover = ease * (1.5 if is_float else 1.0) + bob
                ix = clamp(bx + bw * 0.5 - (x0 + x1) * 0.5, 0.0, float(ROOM_W - x1))
                iy = by - y1 + vis_h * (1.0 - (0.4 + 0.6 * ease)) - hover
                alpha = vis * (0.82 if e['item'] == 'ghost' else 1.0)
                if e['item'] in SELF_LIT_PROPS:
                    paste_alpha(canvas, im, ix, iy, alpha)
                else:
                    draw_lit_overlay_1x(
                        canvas, im, (ix, iy), alpha=alpha,
                        time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, with_shadow=False,
                    )
            alive.append(e)
        self.entries = alive


# 拎起反应配置表。
HELD_REACTIONS = {
    'hug':    {'poses': ('held_hug_0', 'held_hug_1'),       'period': 10, 'wig': (18.0, 0.6), 'glyph': 'exclaim', 'fx': 'sweat'},
    'freeze': {'poses': ('held_freeze_0', 'held_freeze_1'), 'period': 18, 'wig': (34.0, 0.3), 'glyph': 'dots',    'fx': None},
    'teary':  {'poses': ('held_teary_0', 'held_teary_1'),   'period': 12, 'wig': (3.2,  0.5), 'glyph': None,      'fx': 'tear'},
    'doze':   {'poses': ('held_doze_0', 'held_doze_1'),     'period': 22, 'wig': (2.2,  0.4), 'glyph': 'z',       'fx': None},
}


# 八种礼盒产出的反应配置。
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
        {'pose': 'shock_0', 'dur': 0.45, 'sq': 2.6, 'recoil': -3.5, 'hop': 2.8, 'glyph': 'exclaim_red', 'fx': ('sweat', 'fur')},
        {'pose': 'shock_1', 'dur': 1.15, 'sq': 1.0},
    ),
    'sparkles': (
        {'pose': 'sit_2',   'dur': 1.45, 'sq': 1.2, 'glyph': 'question', 'fx': ('sweat', 'box_sparkle')},
    ),
}


# 礼盒反应播放器。
class GiftReactor:
    def __init__(self):
        self.steps = ()
        self.idx = 0
        self.sf = 0
        self.box_idx = 0
        self.entered = False

    def start(self, item_name, box_idx):
        self.steps = GIFT_REACTIONS.get(item_name, GIFT_REACTIONS['feather'])
        self.idx = 0
        self.sf = 0
        self.box_idx = box_idx
        self.entered = False

    def _trigger_fx(self, tag, fox, fx):
        box = GIFT_BOXES[self.box_idx]
        bx, by, bw = box['x'], box['y'], box['w']
        if tag == 'box_sparkle':
            fx.sparkle(bx + bw * 0.5, by - 3, 3)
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

        self.sf += 1
        t = self.sf * DT
        fox.pose = cur['pose']
        if 'recoil' in cur:
            fox.x += cur['recoil'] * DT / cur['dur'] * fox.face
        if 'hop' in cur:
            k = min(1.0, t / cur['dur'])
            fox.state = 'binky'
            fox.lift = math.sin(k * math.pi) * cur['hop']
            if k > 0.55 and cur['pose'] == 'walk_1':
                fox.pose = 'happy_1'
        else:
            if fox.state == 'binky':
                fox.state = 'idle'
            fox.lift = 0.0

        if t + EPS >= cur['dur']:
            if 'hop' in cur:
                fox.lift = 0.0
                fox.state = 'idle'
                fx.dust(fox.x, fox.ground, 3)
            self.idx += 1
            self.sf = 0
            self.entered = False
            if self.idx >= len(self.steps):
                return True
        return False
