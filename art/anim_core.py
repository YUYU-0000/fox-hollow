# 狐狸角色控制器，惯性拎起物理，四倍画面合成和固定调色盘动图导出模块。
from PIL import Image
import math
import os

from lighting import draw_lit_overlay_1x, sample_fox_light, tint_sprite
from palette import FOX_PAL, PREV_DIR, ROOM_H, ROOM_W, hx
from scarf import SCARF_POS, SCARF_STYLES, recolor_fox_scarf
from scene_fx import DT, EPS, FPS, GLYPHS, SCALE, clamp, load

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
    a = max(0.06, 0.28 - lift / 80.0)
    k = 1.0 - a
    y = int(round(gy))
    if not (0 <= y < ROOM_H):
        return
    half = max(3, int(round(5 - lift / 22.0)))
    x0 = int(round(cx)) - half
    for x in range(x0, x0 + half * 2):
        if 0 <= x < ROOM_W:
            r, g, b, al = px[x, y]
            px[x, y] = (int(r * k), int(g * k), int(b * k), al)


def draw_prop_shadow(canvas, cx, width, gy, lift=0.0, base_alpha=0.24):
    px = canvas.load()
    a = max(0.05, base_alpha - lift / 55.0)
    k = 1.0 - a
    y = int(round(gy))
    if not (0 <= y < ROOM_H):
        return
    half = max(1, int(round(width * 0.5 - lift / 30.0)))
    x0 = int(round(cx)) - half
    for x in range(x0, x0 + half * 2):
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


def paste_pivoted(big_canvas, im, ax_px, ay_px, oy_frac, angle=0.0):
    dw, dh = im.size
    px = int(round(dw * 0.5))
    py = int(round(dh * oy_frac))
    if abs(angle) < 0.8:
        big_canvas.paste(im, (int(round(ax_px - px)), int(round(ay_px - py))), im)
        return
    rad = int(math.ceil(math.hypot(max(px, dw - px), max(py, dh - py)))) + 2
    box = Image.new('RGBA', (rad * 2, rad * 2), (0, 0, 0, 0))
    box.paste(im, (rad - px, rad - py), im)
    rot = box.rotate(angle, resample=Image.NEAREST, expand=False)
    big_canvas.paste(rot, (int(round(ax_px - rad)), int(round(ay_px - rad))), rot)


OUT_RGB = hx(FOX_PAL['O'])
EYE_RGB = hx(FOX_PAL['E'])
WHITE_RGB = hx(FOX_PAL['W'])
FUR_RGBS = (hx(FOX_PAL['F']), hx(FOX_PAL['f']))


# 身体区域行列采样表。
def _smart_indices(n, target, prot, pri_lo, pri_hi, body_lo, body_hi):
    if target == n:
        return list(range(n))
    pri = [i for i in range(n) if i not in prot and pri_lo <= i <= pri_hi]
    sec = [i for i in range(n) if i not in prot and not (pri_lo <= i <= pri_hi) and body_lo <= i <= body_hi]
    rest = [i for i in range(n) if i not in prot and not (body_lo <= i <= body_hi)]
    pool = pri or sec or rest
    if not pool:
        return [min(n - 1, int((i + 0.5) * n / target)) for i in range(target)]
    if target > n:
        add = target - n
        picks = [pool[int((k + 0.5) * len(pool) / add)] for k in range(add)]
        out = []
        for i in range(n):
            out.append(i)
            for _ in range(picks.count(i)):
                out.append(i)
        return out
    rem = n - target
    drop = set()
    for arr in (pri, sec, rest):
        need = rem - len(drop)
        if need <= 0 or not arr:
            continue
        if len(arr) <= need:
            drop.update(arr)
            continue
        for k in range(need):
            j = int((k + 0.5) * len(arr) / need)
            while arr[j] in drop:
                j = (j + 1) % len(arr)
            drop.add(arr[j])
    return [i for i in range(n) if i not in drop]


# 单像素缩放并重描外边和毛边。
def scale_reoutline_1x(im, dw, dh):
    w, h = im.size
    ip = im.load()
    core = im.copy()
    cp = core.load()
    max_orig_y = -1
    for y in range(h):
        for x in range(w):
            if ip[x, y][3] > 0 and y > max_orig_y:
                max_orig_y = y

    def non_core(x, y):
        if x < 0 or y < 0 or x >= w or y >= h:
            return True
        r, g, b, a = ip[x, y]
        return a == 0 or (r, g, b) == OUT_RGB

    eye_xs, eye_ys = set(), set()
    bx0, bx1, by0, by1 = w, -1, h, -1
    for y in range(h):
        for x in range(w):
            r, g, b, a = ip[x, y]
            if a and (r, g, b) == OUT_RGB and any(non_core(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cp[x, y] = (0, 0, 0, 0)
                continue
            if cp[x, y][3] == 0:
                continue
            bx0, bx1 = min(bx0, x), max(bx1, x)
            by0, by1 = min(by0, y), max(by1, y)
            if (r, g, b) == EYE_RGB:
                eye_xs.add(x)
                eye_ys.add(y)

    for ex in list(eye_xs):
        if ex > 0 and any(cp[ex - 1, ey][:3] == WHITE_RGB and cp[ex - 1, ey][3] > 0 for ey in eye_ys):
            eye_xs.add(ex - 1)
    ear_ys = {by0, min(h - 1, by0 + 1)} if by0 <= by1 else set()
    if bx0 > bx1:
        bx0, bx1 = 3, w - 4
    if by0 > by1:
        by0, by1 = 3, h - 2

    xmap = _smart_indices(w, dw, eye_xs, bx0 + 1, max(bx0 + 1, bx1 - 2), bx0, bx1)
    ymap = _smart_indices(h, dh, ear_ys | eye_ys, max(by0 + 2, by1 - 5), max(by0 + 2, by1 - 1), by0, by1)
    bw, bh = len(xmap) + 2, len(ymap) + 2
    cv = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sp = cv.load()
    for dy, sy in enumerate(ymap):
        for dx, sx in enumerate(xmap):
            if cp[sx, sy][3] > 0:
                sp[dx + 1, dy + 1] = cp[sx, sy]

    def solid(x, y):
        return 0 <= x < bw and 0 <= y < bh and sp[x, y][3] > 0

    out = cv.copy()
    op = out.load()
    rim = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    rp = rim.load()
    max_out_y = -1
    for y in range(bh):
        for x in range(bw):
            r, g, b, a = sp[x, y]
            if a == 0:
                if any(solid(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    op[x, y] = OUT_RGB + (255,)
            elif (r, g, b) in FUR_RGBS:
                if not solid(x, y - 1) or (not solid(x - 1, y) and not solid(x - 1, y - 1)):
                    rp[x, y] = (255, 255, 255, 255)
            if op[x, y][3] > 0 and y > max_out_y:
                max_out_y = y
    orig_pad = (h - 1 - max_orig_y) if max_orig_y >= 0 else 0
    foot_y = (max_out_y + 1 + orig_pad) if max_out_y >= 0 else bh - 1
    return out, rim, foot_y


# 狐狸四倍弹性缩放，摆动旋转和毛边反光绘制。
def draw_fox_4x(big_canvas, pose, ax, ay, flip=False, sx=1.0, sy=1.0, angle=0.0,
                time='night', mush_bright=True, tree_on=True, curt='open', oy_frac=1.0, scarf=None):
    warm, m, rim_k, rim_col = sample_fox_light(ax, ay, time, mush_bright, tree_on, curt)
    base_sp = recolor_fox_scarf(load(f'fox_{pose}.png'), scarf)
    w, h = base_sp.size
    dw = max(w - 2, int(round(w * sx)))
    dh = max(h - 3, int(round(h * sy)))
    resized = dw != w or dh != h
    if resized:
        re_sp, rm_1x, foot_y = scale_reoutline_1x(base_sp, dw, dh)
        sp = tint_sprite(re_sp, warm, m)
        piv_y = (foot_y / sp.height) if oy_frac >= 0.99 else oy_frac
    else:
        sp = tint_sprite(base_sp, warm, m)
        rm_1x = load(f'fox_{pose}_rim.png')
        piv_y = oy_frac
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        rm_1x = rm_1x.transpose(Image.FLIP_LEFT_RIGHT)
    sp = sp.resize((sp.width * SCALE, sp.height * SCALE), Image.NEAREST)
    paste_pivoted(big_canvas, sp, ax * SCALE, ay * SCALE, piv_y, angle=angle)
    if rim_k > 0.03:
        rm = rm_1x.resize((rm_1x.width * SCALE, rm_1x.height * SCALE), Image.NEAREST)
        col_im = Image.new('RGBA', rm.size, rim_col + (255,))
        a = rm.getchannel('A').point(lambda v: int(v * rim_k))
        col_im.putalpha(a)
        paste_pivoted(big_canvas, col_im, ax * SCALE, ay * SCALE, piv_y, angle=angle)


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
        self.ang = 0.0
        self.ang_v = 0.0
        self.lag_y = 0.0
        self.lag_vy = 0.0
        self.pin_x = 0.0
        self.pin_y = 0.0
        self.pin_vx = 0.0
        self.pin_vy = 0.0
        self.held_t = 0.0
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
        if self.state in ('held', 'tug'):
            return
        if self.state == 'sleep':
            self.sq = math.sin(self.t * 2.1) * 0.055
            self.sqv = 0.0
            return
        if self.sq or self.sqv:
            self.sqv += (-220.0 * self.sq - 7.5 * self.sqv) * DT
            self.sq = clamp(self.sq + self.sqv * DT, -0.18, 0.22)
            if abs(self.sq) < 0.003 and abs(self.sqv) < 0.04:
                self.sq = self.sqv = 0.0

    # 抓拎惯性，垂重弹簧和单摆晃动物理。
    def start_grab(self, cur_x, cur_y, pose='held_0', ground=81.0):
        self.state = 'held'
        self.pose = pose
        self.ground = float(ground)
        self.pin_x = float(cur_x)
        self.pin_y = float(cur_y)
        self.pin_vx = 0.0
        self.pin_vy = 0.0
        self.ang = 0.0
        self.ang_v = 0.0
        self.lag_y = 3.2
        self.lag_vy = 1.5
        self.held_t = 0.0
        self.sq = -0.18
        self.sqv = 0.0
        self.x = self.pin_x + 4.0
        self.y = self.pin_y - 1.0 + self.lag_y

    def step_held(self, cur_x, cur_y, breath=0.0):
        self.held_t += DT
        nvx = (cur_x - self.pin_x) / DT
        nvy = (cur_y - self.pin_y) / DT
        cax = clamp((nvx - self.pin_vx) / DT, -650.0, 650.0)
        cay = clamp((nvy - self.pin_vy) / DT, -650.0, 650.0)
        self.pin_x, self.pin_y = float(cur_x), float(cur_y)
        self.pin_vx, self.pin_vy = nvx, nvy

        self.lag_vy += (-135.0 * self.lag_y - 8.2 * self.lag_vy - cay * 0.016) * DT
        self.lag_y = clamp(self.lag_y + self.lag_vy * DT, -2.2, 3.8)

        self.ang_v += (-105.0 * self.ang - 4.8 * self.ang_v - cax * 0.13) * DT
        self.ang = clamp(self.ang + self.ang_v * DT, -16.0, 16.0)

        rebound = -0.18 * math.exp(-self.held_t * 5.0) * math.cos(self.held_t * 14.5)
        self.sq = clamp(rebound - self.lag_y * 0.032 + breath, -0.22, 0.20)
        self.x = self.pin_x + 4.0
        self.y = self.pin_y - 1.0 + self.lag_y
        self.lift = max(0.0, self.ground - (self.y + 13.0))

    def release_throw(self, ground=81.0, vx_mul=0.55, vy_mul=0.45, extra_vx=0.0, extra_vy=0.0):
        rad = math.radians(self.ang)
        self.x = self.x + math.sin(rad) * 5.0
        self.y = self.y + 12.5
        self.ground = float(ground)
        self.vx = clamp(self.pin_vx * vx_mul + self.ang_v * 0.16 + extra_vx, -120.0, 120.0)
        self.vy = clamp(self.pin_vy * vy_mul + self.lag_vy * 0.5 + extra_vy, -120.0, 120.0)
        self.ang = self.ang_v = 0.0
        self.lag_y = self.lag_vy = 0.0
        self.sq = self.sqv = 0.0
        self.wig = 0.0
        self.state = 'fall'
        self.pose = 'walk_2'
        self.lift = max(0.0, self.ground - self.y)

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

    def start_jump(self, tx, ty, dur=0.46, h=9.5, pose='walk_1', crouch=0.10, keep_face=False):
        self.state = 'jump'
        self.t = 0.0
        self.lift = 0.0
        self.sqv += 2.2 if h >= 6.0 else 1.5
        if not keep_face and abs(tx - self.x) > 0.5:
            self.face = 1 if tx > self.x else -1
        self.jump = (self.x, self.y, float(tx), float(ty), dur, h, pose, crouch)

    def start_mini_hop(self, tx, ty, dur=0.22, h=2.6, keep_face=True):
        self.start_jump(tx, ty, dur=dur, h=h, pose='walk_1', crouch=0.06, keep_face=keep_face)

    def step_jump(self, fx):
        fx0, fy0, tx, ty, dur, h, pose, crouch = self.jump
        self.t += DT
        if self.t + EPS < crouch:
            self.pose = 'walk_0'
            self.lift = 0.0
            return False
        air_t = self.t - crouch
        if air_t <= DT + EPS:
            self.sqv -= 4.2 if h >= 6.0 else 2.2
        k = min(1.0, (air_t + EPS) / dur)
        self.x = fx0 + (tx - fx0) * k
        self.y = fy0 + (ty - fy0) * k - math.sin(k * math.pi) * h
        self.ground = fy0 if k < 0.55 else ty
        self.lift = max(0.0, self.ground - self.y)
        self.pose = pose if k < 0.55 else 'walk_2'
        if k >= 1.0:
            self.x, self.y, self.ground = tx, ty, ty
            self.lift = 0.0
            self.sqv += 5.8 if h >= 6.0 else 2.4
            fx.dust(self.x, self.ground, 4 if h >= 6.0 else 2)
            self.state = 'idle'
            return True
        return False

    def draw_shadow_1x(self, bg_1x, shadow=True):
        if shadow:
            sx = self.x + (math.sin(math.radians(self.ang)) * 5.0 if self.state == 'held' else 0.0)
            draw_shadow(bg_1x, sx, self.ground, self.lift)

    def draw_body_4x(self, big_canvas, time='night', mush_bright=True, tree_on=True, curt='open', oy_frac=1.0):
        self.update_spring()
        sq = clamp(self.sq, -0.18, 0.22)
        if self.state == 'held':
            sx = (1.0 + sq * 0.62) * 0.96
            sy = (1.0 - sq * 0.72) * 1.04
        elif self.state == 'hop':
            hx_, hy_, _ = HOP[self.hop_frame()]
            sx = (1.0 + sq * 0.58) * (1.0 + (hx_ - 1.0) * 0.75)
            sy = (1.0 - sq * 0.66) * (1.0 + (hy_ - 1.0) * 0.75)
        elif self.state == 'fall':
            st = min(0.18, abs(self.vy) / 1100.0)
            sx = 1.0 + sq * 0.58 - st * 0.5
            sy = 1.0 - sq * 0.66 + st
        else:
            sx = 1.0 + sq * 0.58
            sy = 1.0 - sq * 0.66
        dy = -self.lift if self.state in ('hop', 'binky') else 0.0
        draw_fox_4x(
            big_canvas,
            self.pose,
            self.x + self.wig,
            self.y + dy,
            flip=(self.face < 0),
            sx=sx,
            sy=sy,
            angle=(self.ang if self.state == 'held' else 0.0),
            time=time,
            mush_bright=mush_bright,
            tree_on=tree_on,
            curt=curt,
            oy_frac=oy_frac,
            scarf=self.scarf,
        )


# 单帧四倍画面合成。
def compose_frame(bg_1x, fox, fx, time='night', mush_bright=True, tree_on=True, curt='open',
                  shadow=True, oy_frac=1.0, cursor=None, front_draw=None):
    fx.step()
    fx.draw(bg_1x, layer='back')
    fox.draw_shadow_1x(bg_1x, shadow=shadow)
    big = bg_1x.convert('RGB').resize((ROOM_W * SCALE, ROOM_H * SCALE), Image.NEAREST)
    fox.draw_body_4x(big, time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, oy_frac=oy_frac)
    ov = Image.new('RGBA', (ROOM_W, ROOM_H), (0, 0, 0, 0))
    if front_draw is not None:
        front_draw(ov)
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
