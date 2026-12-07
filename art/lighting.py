# 房间环境光，局部暖光，地面阴影和角色着色的统一光照模块。
import math
from palette import ROOM_H, ROOM_W

AMB_LIT = {
    'day':   (1.04, 1.03, 1.02),
    'dusk':  (0.94, 0.90, 0.96),
    'night': (0.52, 0.56, 0.76),
}

AMB_DIM = {
    'day':   (1.02, 1.01, 1.00),
    'dusk':  (0.80, 0.78, 0.88),
    'night': (0.36, 0.39, 0.56),
}

GROUND_SHADOWS = (
    (52, 62, 80, 64, 0.72),
    (94, 63, 109, 65, 0.72),
    (84, 63, 116, 64, 0.82),
    (7, 81, 44, 83, 0.72),
)

SUNBEAM_Y0 = 63


def in_sunbeam(x, y):
    if y < SUNBEAM_Y0:
        return False
    t = y - SUNBEAM_Y0
    return 12 + t * 0.65 <= x <= 38 + t * 1.15


def ambient_state(time, tree_on, curt, mush_bright):
    amb_open = AMB_LIT[time] if (mush_bright or tree_on) else AMB_DIM[time]
    if curt == 'closed':
        mul = 0.76 if time in ('day', 'dusk') else 0.80
        amb = tuple(a * mul for a in amb_open)
    else:
        amb = amb_open
    return amb, amb_open


def gh_glow_strength(time):
    return 1.0 if time == 'night' else (0.48 if time == 'dusk' else 0.0)


# 单像素房间光照计算。
def light_pixel(r, g, b, x, y, time, tree_on, curt, mush_bright, amb, amb_open, with_shadow=False):
    if with_shadow:
        for x0, y0, x1, y1, k in GROUND_SHADOWS:
            if x0 <= x < x1 and y0 <= y < y1:
                r, g, b = int(r * k), int(g * k), int(b * k)

    d1 = ((x - 37) ** 2 + ((y - 77) * 1.15) ** 2) ** 0.5
    d2 = ((x - 10) ** 2 + ((y - 78) * 1.15) ** 2) ** 0.5
    dm = min(d1, d2)
    km = max(0.0, 1.0 - dm / 54.0) ** 1.5 * 0.58 if mush_bright else max(0.0, 1.0 - dm / 26.0) ** 1.5 * 0.24
    gg = gh_glow_strength(time)
    dg = ((x - 60.5) ** 2 + ((y - 39.5) * 1.05) ** 2) ** 0.5
    kg = max(0.0, 1.0 - dg / 21.0) ** 1.45 * 0.46 * gg
    dt = ((x - 101) ** 2 + (y - 36) ** 2) ** 0.5
    ds = ((x - 101) ** 2 + (y - 11) ** 2) ** 0.5
    kt = max(0.0, 1.0 - dt / 34.0) ** 1.4 * 0.26 if tree_on else 0.0
    ks = max(0.0, 1.0 - ds / 10.0) ** 1.5 * 0.24 if tree_on else 0.0
    warm = min(1.0, km + kg + kt * 0.6)

    r = min(255, int(r + (255 - r) * warm * 0.54))
    g = min(255, int(g + (194 - g) * warm * 0.40))
    b = min(255, int(b + (104 - b) * warm * 0.16))

    if amb_open[0] < 1.0:
        lm = max(0.0, 1.0 - dm / 66.0) ** 0.9 if mush_bright else max(0.0, 1.0 - dm / 30.0) ** 0.9 * 0.38
        lt = (max(0.0, 1.0 - dt / 30.0) * 0.30 + ks) if tree_on else 0.0
        lg = max(0.0, 1.0 - dg / 24.0) ** 1.05 * 0.55 * gg
        lift = min(1.0, lm * 0.85 + lt + lg)
    else:
        lift = 0.0

    m0 = amb[0] + max(0.0, 1.0 - amb_open[0]) * lift
    m1 = amb[1] + max(0.0, 1.0 - amb_open[1]) * lift
    m2 = amb[2] + max(0.0, 1.0 - amb_open[2]) * lift
    nr, ng, nb = min(255, int(r * m0)), min(255, int(g * m1)), min(255, int(b * m2))

    if time == 'day' and curt == 'open' and in_sunbeam(x, y):
        nr = min(255, int(nr * 1.08 + 6))
        ng = min(255, int(ng * 1.09 + 7))
        nb = min(255, int(nb * 1.12 + 9))
    return nr, ng, nb


# 整张房间底图光照处理。
def apply_room_lighting(cv, time, tree_on, curt, mush_bright, skip_fn=None):
    for x0, y0, x1, y1, k in GROUND_SHADOWS:
        cv.shade(x0, y0, x1, y1, k)

    amb, amb_open = ambient_state(time, tree_on, curt, mush_bright)
    base = cv.img.copy().load()
    for y in range(ROOM_H):
        for x in range(ROOM_W):
            if skip_fn and skip_fn(x, y):
                continue
            r, g, b = base[x, y]
            cv.px[x, y] = light_pixel(r, g, b, x, y, time, tree_on, curt, mush_bright, amb, amb_open)


# 角色所在位置的环境光和毛边反光采样。
def sample_fox_light(cx, cy, time='night', mush_bright=True, tree_on=True, curt='open'):
    ml = float(mush_bright)
    fx, fy = cx, cy - 6
    amb_b, amb_open_b = ambient_state(time, tree_on, curt, True)
    amb_d, amb_open_d = ambient_state(time, tree_on, curt, False)
    amb = tuple(d + (b - d) * ml for b, d in zip(amb_b, amb_d))
    amb_open = tuple(d + (b - d) * ml for b, d in zip(amb_open_b, amb_open_d))

    d1 = math.hypot(fx - 37, (fy - 77) * 1.15)
    d2 = math.hypot(fx - 10, (fy - 78) * 1.15)
    dm = min(d1, d2)
    dt = math.hypot(fx - 101, fy - 36)
    km_b = max(0.0, 1.0 - dm / 54.0) ** 1.5 * 0.58
    km_d = max(0.0, 1.0 - dm / 26.0) ** 1.5 * 0.24
    km = km_d + (km_b - km_d) * ml
    kt = max(0.0, 1.0 - dt / 34.0) ** 1.4 * 0.24 if tree_on else 0.0
    warm = min(1.0, km + kt * 0.6)

    if amb_open[0] < 1.0:
        lm_b = max(0.0, 1.0 - dm / 66.0) ** 0.9
        lm_d = max(0.0, 1.0 - dm / 30.0) ** 0.9 * 0.38
        lm = lm_d + (lm_b - lm_d) * ml
        lt = max(0.0, 1.0 - dt / 30.0) * 0.30 if tree_on else 0.0
        lift = min(1.0, lm * 0.85 + lt)
    else:
        lift = 0.0
    m = tuple(a + max(0.0, 1.0 - o) * lift for a, o in zip(amb, amb_open))

    warm_rim = min(0.42, max(0.0, 1.0 - dm / 34.0) * (0.16 + 0.26 * ml))
    tree_rim = min(0.32, max(0.0, 1.0 - dt / 32.0) * 0.32) if tree_on else 0.0
    sun_rim = 0.26 if (time == 'day' and curt == 'open' and in_sunbeam(cx, cy)) else 0.0
    if max(warm_rim, tree_rim) >= sun_rim:
        rim_k, rim_col = max(warm_rim, tree_rim), (255, 206, 134)
    else:
        rim_k, rim_col = sun_rim, (255, 224, 170)
    return warm, m, rim_k, rim_col


# 角色贴图柔和着色。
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


# 动态叠加贴图的光照混合绘制。
def draw_lit_overlay_1x(bg_1x, sprite, pos, dx=0, dy=0, alpha=1.0, time='night',
                        mush_bright=True, tree_on=True, curt='open', with_shadow=True):
    if alpha <= 0.02:
        return
    amb, amb_open = ambient_state(time, tree_on, curt, mush_bright)
    x0, y0 = int(round(pos[0] + dx)), int(round(pos[1] + dy))
    spx = sprite.load()
    bpx = bg_1x.load()
    for sy in range(sprite.height):
        for sx in range(sprite.width):
            r, g, b, al = spx[sx, sy]
            a = (al / 255.0) * alpha
            if a <= 0.02:
                continue
            x, y = x0 + sx, y0 + sy
            if 0 <= x < ROOM_W and 0 <= y < ROOM_H:
                nr, ng, nb = light_pixel(
                    r, g, b, x, y, time, tree_on, curt, mush_bright, amb, amb_open, with_shadow=with_shadow
                )
                br, bg_, bb, bal = bpx[x, y]
                if a >= 0.98:
                    bpx[x, y] = (nr, ng, nb, 255)
                elif bal == 0:
                    bpx[x, y] = (nr, ng, nb, int(255 * a))
                elif bal == 255:
                    bpx[x, y] = (
                        int(br * (1.0 - a) + nr * a),
                        int(bg_ * (1.0 - a) + ng * a),
                        int(bb * (1.0 - a) + nb * a),
                        255,
                    )
                else:
                    ba = bal / 255.0
                    oa = a + ba * (1.0 - a)
                    bpx[x, y] = (
                        int((nr * a + br * ba * (1.0 - a)) / oa),
                        int((ng * a + bg_ * ba * (1.0 - a)) / oa),
                        int((nb * a + bb * ba * (1.0 - a)) / oa),
                        int(255 * oa),
                    )
