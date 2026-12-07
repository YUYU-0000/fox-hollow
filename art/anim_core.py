# 狐狸角色控制器，四倍画面合成和固定调色盘动图导出模块。
from PIL import Image
import math
import os

from lighting import draw_lit_overlay_1x, sample_fox_light, tint_sprite
from palette import FOX_PAL, PREV_DIR, ROOM_H, ROOM_W, hx
from scarf import SCARF_POS, SCARF_STYLES, recolor_fox_scarf
from scene_fx import DT, EPS, FPS, GLYPHS, SCALE, clamp, load, load_up

# 蹦走挤压和步态表。
HOP = (
    (1.16, 0.84, 0.0),
    (0.92, 1.11, 2.5),
    (1.00, 1.00, 5.0),
    (0.94, 1.07, 3.0),
    (1.20, 0.80, 0.0),
    (1.05, 0.95, 0.0),
)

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


def draw_shadow(canvas, cx, gy, lift=0.0):
    px = canvas.load()
    a = max(0.08, 0.28 - lift / 75.0)
    k = 1.0 - a
    y = int(round(gy))
    if not (0 <= y < ROOM_H):
        return
    x0 = int(round(cx)) - 5
    for x in range(x0, x0 + 10):
        if 0 <= x < ROOM_W:
            r, g, b, al = px[x, y]
            px[x, y] = (int(r * k), int(g * k), int(b * k), al)


def draw_cursor(overlay, x, y):
    ix, iy = int(round(x)), int(round(y))
    px = overlay.load()
    for r, row in enumerate(CUR):
        for c, ch in enumerate(row):
            if ch != '.' and 0 <= ix + c < ROOM_W and 0 <= iy + r < ROOM_H:
                px[ix + c, iy + r] = (28, 28, 40, 255) if ch == 'o' else (255, 255, 255, 255)


def draw_stump_scarf_1x(bg_1x, scarf_key, dx=0, dy=0, time='night', mush_bright=True, tree_on=True, curt='open'):
    if not scarf_key:
        return
    draw_lit_overlay_1x(
        bg_1x, load(f'stump_scarf_{scarf_key}.png'), SCARF_POS,
        dx=dx, dy=dy, time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, with_shadow=True,
    )


# 狐狸四倍弹性缩放和毛边反光绘制。
def draw_fox_4x(big_canvas, pose, ax, ay, flip=False, sx=1.0, sy=1.0,
                time='night', mush_bright=True, tree_on=True, curt='open', oy_frac=1.0, scarf=None):
    warm, m, rim_k, rim_col = sample_fox_light(ax, ay, time, mush_bright, tree_on, curt)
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


# 狐狸角色控制器。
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
        self.hop_f = 0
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

    def hop_index(self):
        return int((self.hop_f * DT + EPS) / self.gait['step'])

    def hop_frame(self):
        seq = self.gait['seq']
        return seq[self.hop_index() % len(seq)]

    def step_hop_to(self, tx, ty, gait_name='hop'):
        if self.state != 'hop':
            self.state = 'hop'
            self.hop_f = 0
            self.gait = GAIT[gait_name]
        self.hop_f += 1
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
        if dist <= 0.5 and self.hop_index() % len(seq) == 0:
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
        k = min(1.0, (self.t + EPS) / dur)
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
            hx_, hy_, _ = HOP[self.hop_frame()]
            sx = (1.0 + self.sq * 0.78) * hx_
            sy = (1.0 - self.sq * 0.92) * hy_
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


# 单帧四倍画面合成。
def compose_frame(bg_1x, fox, fx, time='night', mush_bright=True, tree_on=True, curt='open',
                  shadow=True, oy_frac=1.0, cursor=None):
    fx.step()
    fx.draw(bg_1x, layer='back')
    fox.draw_shadow_1x(bg_1x, shadow=shadow)
    big = bg_1x.convert('RGB').resize((ROOM_W * SCALE, ROOM_H * SCALE), Image.NEAREST)
    fox.draw_body_4x(big, time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, oy_frac=oy_frac)
    ov = Image.new('RGBA', (ROOM_W, ROOM_H), (0, 0, 0, 0))
    fx.draw(ov, layer='front')
    if cursor is not None:
        draw_cursor(ov, cursor[0], cursor[1])
    ov_big = ov.resize((ROOM_W * SCALE, ROOM_H * SCALE), Image.NEAREST)
    big.paste(ov_big, (0, 0), ov_big)
    return big


# 固定调色盘和动图保存。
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

    pinned = pinned[:128]
    bg_slots = 256 - len(pinned)
    picks = (frames[0], frames[len(frames) // 3], frames[(len(frames) * 2) // 3], frames[-1])
    sw, sh = ROOM_W * 2, ROOM_H * 2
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
