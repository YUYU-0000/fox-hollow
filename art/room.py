# 房间底图绘制模块，按墙面，雪窗，家具，树桩和暖光拆成独立函数。
from PIL import Image
import os
from palette import ART_DIR, hx
from scarf import DEFAULT_STUMP_SCARF, draw_stump_scarf

W, H = 120, 90
TIMES = ('day', 'dusk', 'night')
WIN_GLASS = (10, 10, 40, 40)
WIN_SILL_Y = 42
GLOBE_POS = (31, 36)

SKY_PAL = {
    'day':   ('#A6B8C8', '#DCE4EC', '#C8D2DC', '#AEB8C4', '#38524A', '#EAF0F4', '#E2E8EE', '#CBD4DE'),
    'dusk':  ('#5C5872', '#CCA69A', '#8C7E94', '#726880', '#2C363C', '#DFD0CC', '#D6C4C2', '#B4A4AC'),
    'night': ('#1A2036', '#303A56', '#505874', '#3E4662', '#1C2830', '#96A0B8', '#A4AEC4', '#7C86A0'),
}


class Canvas:
    def __init__(self):
        self.img = Image.new('RGB', (W, H))
        self.px = self.img.load()

    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[x, y] = hx(c) if isinstance(c, str) else c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.dot(x, y, c)

    def shade(self, x0, y0, x1, y1, k):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                self.px[x, y] = tuple(int(v * k) for v in self.px[x, y])


# 画竖木板墙和木地板。
def draw_shell(cv):
    for y in range(58):
        for x in range(W):
            p, k = divmod(x, 8)
            c = ['#6B4630', '#654229'][p % 2]
            if k == 0:
                c = '#3E2618'
            elif k == 1:
                c = '#7E5438' if p % 2 == 0 else '#76503A'
            elif k == 7:
                c = '#56361F'
            cv.dot(x, y, c)
    cv.rect(0, 58, W, 61, '#4A2C1A')
    cv.rect(0, 58, W, 59, '#5E3A24')
    cv.rect(0, 61, W, 63, '#3A2314')

    for y in range(63, H):
        row = (y - 63) // 7
        for x in range(W):
            c = '#7E5236' if row % 2 else '#764C31'
            if (y - 63) % 7 == 1 and 20 < x < 100:
                c = '#875A3C' if row % 2 else '#7F5538'
            if (y - 63) % 7 == 0 or (x + row * 17) % 41 == 0:
                c = '#5A3822'
            cv.dot(x, y, c)


# 计算拉开窗帘时该行的单侧宽度，用来让窗帘自然搭盖左右窗边。
def curtain_open_w(y):
    return 8 if y < 22 else max(4, 8 - (y - 22) // 6)


# 画雪窗，窗外天空雪景和窗台上的松果雪球，位置与大小对齐小鱼乌鸦房间。
def draw_window(cv, time):
    fx0, fy0, fx1, fy1 = 8, 8, 42, 42
    gx0, gy0, gx1, gy1 = WIN_GLASS
    mx, my = 25, 24
    cv.rect(fx0, fy0, fx1, fy1, '#3A2416')

    sa, sb, mh1, mh2, pine_c, pine_snow, snow1, snow2 = SKY_PAL[time]
    a, b = hx(sa), hx(sb)
    for y in range(gy0, gy1):
        t = (y - gy0) / (gy1 - gy0 - 1)
        cv.rect(gx0, y, gx1, y + 1, tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))

    if time == 'night':
        for x, y in ((14, 13), (20, 17), (31, 13), (16, 20), (36, 21)):
            cv.dot(x, y, '#FFF4D0')
        for y in range(12, 18):
            for x in range(31, 37):
                if (x - 33.5) ** 2 + (y - 14.5) ** 2 <= 6:
                    cv.dot(x, y, '#F6EABE')
        cv.dot(34, 13, '#E2D29E')
    elif time == 'dusk':
        for x, y in ((14, 13), (31, 13)):
            cv.dot(x, y, '#FFECC0')
        for y in range(19, 25):
            for x in range(30, 36):
                if (x - 32.5) ** 2 + (y - 21.5) ** 2 <= 6:
                    cv.dot(x, y, '#FFD898')
    else:
        for y in range(12, 18):
            for x in range(14, 20):
                if (x - 16.5) ** 2 + (y - 14.5) ** 2 <= 6:
                    cv.dot(x, y, '#FFF6CC')

    for x in range(gx0, gx1):
        top = 29 - int(5 * max(0, 1 - abs(x - 17) / 7)) - int(3 * max(0, 1 - abs(x - 33) / 6))
        for y in range(top, gy1):
            cv.dot(x, y, mh1 if y < top + 2 else mh2)

    for tx, ty, n in ((15, 25, 4), (27, 28, 3), (35, 24, 5)):
        for k in range(n):
            y0 = ty + k * 3
            for dy in range(4):
                for x in range(max(gx0, tx - k - dy), min(gx1, tx + k + dy + 1)):
                    if gy0 <= y0 + dy < gy1:
                        cv.dot(x, y0 + dy, pine_c)
            if gx0 <= tx - k - 1 < gx1 and gy0 <= y0 + 2 < gy1:
                cv.dot(tx - k - 1, y0 + 2, pine_snow)
            if gx0 <= tx - k - 2 < gx1 and gy0 <= y0 + 3 < gy1:
                cv.dot(tx - k - 2, y0 + 3, pine_snow)
        cv.dot(tx, ty, pine_snow)

    for x in range(gx0, gx1):
        top = 36 + (1 if (x // 5) % 2 else 0)
        for y in range(top, gy1):
            cv.dot(x, y, snow1 if y == top else snow2)
    for x, y in ((14, 16), (19, 23), (29, 18), (36, 27), (22, 32), (32, 34), (16, 31)):
        cv.dot(x, y, '#F4F6FF')

    cv.rect(mx - 1, gy0, mx + 1, gy1, '#5A3822')
    cv.rect(gx0, my, gx1, my + 2, '#5A3822')
    cv.rect(fx0, fy0, fx1, fy0 + 2, '#6A4228')
    cv.rect(fx0, fy0, fx0 + 2, fy1, '#5E3A24')
    cv.rect(fx1 - 2, fy0, fx1, fy1, '#3A2416')

    for cx_, cy_, sx, sy in ((gx0, gy0, 1, 1), (gx1 - 1, gy0, -1, 1), (gx0, gy1 - 1, 1, -1), (gx1 - 1, gy1 - 1, -1, -1)):
        for i in range(4):
            for j in range(4 - i):
                if (i + j) % 2 == 0 or i == 0 or j == 0:
                    p = cv.px[cx_ + sx * i, cy_ + sy * j]
                    cv.px[cx_ + sx * i, cy_ + sy * j] = tuple(
                        int(v + (236 - v) * (0.7 - 0.15 * (i + j))) for v in p
                    )

    # 窗台，松果红果和迷你水晶雪球。
    cv.rect(6, 42, 44, 45, '#9E6C45')
    cv.rect(6, 42, 44, 43, '#B47C50')
    cv.rect(6, 44, 44, 45, '#5E3A22')
    for x in range(13, 19):
        cv.dot(x, 41, '#2E6A3E' if x % 2 else '#428452')
    cv.dot(14, 40, '#C24246')
    cv.dot(18, 40, '#C24246')
    cv.rect(15, 40, 17, 42, '#7A4E2E')
    cv.dot(15, 40, '#A8744A')

    cv.rect(31, 41, 36, 42, '#6E4226')
    cv.rect(32, 40, 35, 41, '#8A5634')
    globe = (
        (32, 36, '#9EC0DC'), (33, 36, '#B8D4EA'), (34, 36, '#9EC0DC'),
        (31, 37, '#8CB0CE'), (32, 37, '#D8EAF6'), (33, 37, '#3A7C4C'), (34, 37, '#B8D4EA'), (35, 37, '#8CB0CE'),
        (31, 38, '#8CB0CE'), (32, 38, '#3A7C4C'), (33, 38, '#4C925C'), (34, 38, '#3A7C4C'), (35, 38, '#8CB0CE'),
        (31, 39, '#B8D4EA'), (32, 39, '#EAEFF5'), (33, 39, '#FFFFFF'), (34, 39, '#EAEFF5'), (35, 39, '#B8D4EA'),
    )
    for x, y, c in globe:
        cv.dot(x, y, c)
    cv.dot(32, 37, '#FFFFFF')


# 画砖红针织窗帘和顶上的松枝横杆，宽度和搭边对齐小鱼乌鸦房间。
def draw_curtains(cv, curt):
    knit = ('#B44E44', '#9E4038', '#C45E52', '#8A342E', '#AA483E')
    if curt == 'open':
        for side in (0, 1):
            for y in range(6, 46):
                w = curtain_open_w(y)
                for k in range(w):
                    x = (5 + k) if side == 0 else (44 - k)
                    c = knit[k % 5]
                    if (y + (x % 2)) % 2 == 0 and k % 5 != 3:
                        c = tuple(int(v * 0.95) for v in hx(c))
                    cv.dot(x, y, c)
                if y == 45:
                    for k in range(0, w, 2):
                        x = (5 + k) if side == 0 else (44 - k)
                        cv.dot(x, 46, '#E8C678')
                        cv.dot(x, 47, '#B8903E')
            tx = 12 if side == 0 else 37
            cv.rect(tx - 1, 24, tx + 1, 26, '#E8C678')
            cv.dot(tx, 26, '#D4A84E')
    else:
        for y in range(6, 46):
            for x in range(5, 45):
                if x == 25:
                    cv.dot(x, y, '#66241E')
                else:
                    k = (x - 5) % 5
                    c = knit[k]
                    if (y + (x % 2)) % 2 == 0 and k != 3:
                        c = tuple(int(v * 0.95) for v in hx(c))
                    cv.dot(x, y, c)
            if y == 45:
                for x in range(5, 45, 2):
                    if x != 25:
                        cv.dot(x, 46, '#E8C678')
                        cv.dot(x, 47, '#B8903E')

    cv.rect(3, 4, 47, 6, '#5A3822')
    cv.rect(3, 4, 47, 5, '#7A4E32')
    for x in range(3, 47):
        for y in ((3, 4, 5) if x % 3 else (4,)):
            cv.dot(x, y, '#46643A' if (x + y) % 2 else '#5E7E4C')
        if x % 6 == 3:
            cv.dot(x, 6, '#F4E6CE')
        if x % 5 == 1:
            cv.dot(x, 6, '#FFE6A4')


# 画中间的矮柜，姜饼屋，热可可和饼干。
def draw_cabinet(cv, with_steam):
    cx0, cx1, ctop = 53, 78, 44
    cv.rect(cx0 - 1, ctop, cx1 + 1, ctop + 2, '#B47C50')
    cv.rect(cx0 - 1, ctop, cx1 + 1, ctop + 1, '#CC9466')
    cv.rect(cx0 - 1, ctop + 2, cx1 + 1, ctop + 3, '#5E3A22')
    cv.rect(cx0, ctop + 3, cx1, 59, '#9E6C45')
    for dx0 in (cx0 + 1, cx0 + 13):
        cv.rect(dx0, ctop + 4, dx0 + 11, 58, '#8A5A38')
        cv.rect(dx0 + 1, ctop + 5, dx0 + 10, 57, '#A8744A')
        cv.rect(dx0 + 1, ctop + 5, dx0 + 10, ctop + 6, '#C08A5C')
        cv.rect(dx0 + 1, 56, dx0 + 10, 57, '#86563A')
    for kx in (cx0 + 10, cx0 + 14):
        cv.dot(kx, 51, '#E8C46A')
        cv.dot(kx, 52, '#B8902E')
    cv.rect(cx0, 59, cx1, 60, '#5E3A22')
    for lx in (cx0 + 1, cx1 - 3):
        cv.rect(lx, 60, lx + 2, 62, '#5E3A22')

    gh = (
        '......rr......', '.....rIIr.....', '....rIrrIr....', '...rIrrrrIr...',
        '..rIrrrrrrIr..', '.rIIIIIIIIIIr.', '..bBBBBBBBBb..', '..bBwyBBywBb..',
        '..bBwyBBywBb..', '..bBBBddBBBb..', '..bBBBddBBBb..', '..IiIiddIiIi..',
    )
    cols = {'r': '#8E3A2A', 'I': '#F6EEE0', 'B': '#B8743A', 'b': '#8A5226',
            'w': '#F6EEE0', 'y': '#FFD86A', 'd': '#6E3A1E', 'i': '#D84A50'}
    for r, row in enumerate(gh):
        for c, ch in enumerate(row):
            if ch in cols:
                cv.dot(cx0 + 1 + c, ctop - 12 + r, cols[ch])
    for x, y in ((cx0 + 6, 36), (cx0 + 9, 35), (cx0 + 4, 37)):
        cv.dot(x, y, '#D84A50')
    cv.dot(cx0 + 8, 37, '#4A925A')

    mx = cx0 + 16
    cv.rect(mx, ctop - 4, mx + 4, ctop, '#E8E0D6')
    cv.rect(mx, ctop - 4, mx + 4, ctop - 3, '#C8BEB0')
    cv.rect(mx + 1, ctop - 4, mx + 3, ctop - 3, '#6E4026')
    cv.dot(mx + 4, ctop - 3, '#E8E0D6')
    cv.dot(mx + 4, ctop - 2, '#E8E0D6')
    cv.dot(mx + 1, ctop - 2, '#D24A50')
    cv.dot(mx + 2, ctop - 2, '#D24A50')
    if with_steam:
        cv.dot(mx + 2, ctop - 6, '#F2E2D0')
        cv.dot(mx + 1, ctop - 7, '#F2E2D0')

    bx = cx0 + 21
    cv.rect(bx, ctop - 1, bx + 5, ctop, '#F2ECE4')
    cv.dot(bx - 1, ctop - 1, '#D8D0C4')
    cv.dot(bx + 5, ctop - 1, '#D8D0C4')
    for x, y in ((bx + 1, ctop - 2), (bx + 3, ctop - 2), (bx + 2, ctop - 3)):
        cv.dot(x, y, '#C8884A')
        cv.dot(x + 1, y, '#B07038')
    cv.dot(bx + 2, ctop - 3, '#F6EEE0')


# 画矮柜上面的暖木壁架，小书，星光瓶和迷你圣诞树。
def draw_shelf(cv):
    sx0, sx1, sy = 54, 78, 19
    cv.rect(sx0, sy, sx1, sy + 2, '#9E6A42')
    cv.rect(sx0, sy, sx1, sy + 1, '#BC8658')
    cv.rect(sx0, sy + 2, sx1, sy + 3, '#4E2E1A')
    cv.rect(sx0 + 2, sy + 3, sx0 + 4, sy + 5, '#5E3820')
    cv.rect(sx1 - 4, sy + 3, sx1 - 2, sy + 5, '#5E3820')

    cv.rect(56, sy - 5, 58, sy, '#B84246')
    cv.dot(56, sy - 4, '#ECCB72')
    cv.rect(58, sy - 6, 60, sy, '#EFE2CE')
    cv.dot(58, sy - 5, '#5278A8')
    cv.rect(60, sy - 4, 62, sy, '#4E7246')

    cv.rect(64, sy - 5, 68, sy, '#563A28')
    cv.rect(65, sy - 4, 67, sy - 1, '#FFE490')
    cv.dot(65, sy - 3, '#FFF8D4')
    cv.rect(65, sy - 6, 67, sy - 5, '#9E6A42')

    mtree = ('..Y..', '..G..', '.gGg.', 'gGRGg', '.ooo.', '.oBo.')
    mpal = {'Y': '#FFE694', 'G': '#5C8252', 'g': '#3C5E38', 'R': '#D2484C', 'o': '#5A341E', 'B': '#A66E44'}
    for r, row in enumerate(mtree):
        for c, ch in enumerate(row):
            if ch != '.':
                cv.dot(70 + c, sy - 6 + r, mpal[ch])


# 画右边圣诞树，彩灯和树下四个礼盒。
def draw_tree(cv, tree_on):
    cx = 101
    cv.rect(99, 54, 103, 58, '#5A3822')
    for y in range(57, 64):
        for x in range(95, 108):
            if abs(x - cx) <= 6 - (1 if y >= 62 else 0):
                c = '#8A5A38' if (x + y) % 2 else '#7A4E2E'
                if y == 57:
                    c = '#A6724A'
                elif y == 58:
                    c = '#5E3A22'
                elif y == 63:
                    c = '#5A3822'
                cv.dot(x, y, c)

    tg = ('#346238', '#467848', '#264C2C', '#2E5832', '#204024')
    tiers = ((14, 22, 5), (19, 30, 8), (25, 38, 11), (32, 46, 13), (40, 55, 15))
    for y0, y1, half in tiers:
        for y in range(y0, y1):
            t = (y - y0) / (y1 - y0 - 1)
            w = int(1 + t * half)
            for x in range(cx - w, cx + w + 1):
                d = (x - cx) / max(1, w)
                c = tg[0]
                if d < -0.3:
                    c = tg[1]
                if d > 0.5:
                    c = tg[2]
                if (x + y * 2) % 7 == 0:
                    c = tg[3]
                if y == y1 - 1 and (x + y) % 3 == 0:
                    c = tg[4]
                cv.dot(x, y, c)

    tgh = [hx(c) for c in tg]
    for k in range(5):
        for x in range(-12, 13):
            y = 22 + k * 8 + x // 3
            if 0 <= y < 55 and cv.px[cx + x, y] in tgh:
                cv.dot(cx + x, y, ('#E8C46A' if x % 2 else '#C9A04A') if tree_on else '#8E7442')

    balls = (
        (97, 26, '#C44A3E'), (105, 30, '#ECC66A'), (94, 37, '#F6EAD4'), (102, 40, '#C44A3E'), (109, 44, '#ECC66A'),
        (91, 49, '#C44A3E'), (99, 50, '#F6EAD4'), (107, 52, '#C44A3E'), (100, 33, '#ECC66A'), (96, 44, '#C44A3E'),
    )
    for x, y, c in balls:
        cv.dot(x, y, c)
        cv.dot(x + 1, y, c)
        cv.dot(x, y + 1, c)
        cv.dot(x + 1, y + 1, tuple(int(v * 0.7) for v in hx(c)))
        cv.dot(x, y, tuple(min(255, v + (70 if tree_on else 25)) for v in hx(c)))

    if tree_on:
        lights = (
            (99, 18), (103, 21), (96, 24), (104, 27), (93, 31), (100, 29), (107, 34), (97, 35), (91, 41),
            (103, 38), (109, 41), (95, 46), (101, 45), (88, 52), (105, 48), (112, 50), (93, 53), (99, 54),
        )
        for x, y in lights:
            cv.dot(x, y, '#FFF2C0')

    star = ('..s..', '.sSs.', 'sSSSs', '.sSs.', '.s.s.')
    for r, row in enumerate(star):
        for c, ch in enumerate(row):
            if ch != '.':
                cs = ('#FFE888' if ch == 'S' else '#E2B63C') if tree_on else ('#B8984A' if ch == 'S' else '#8E7234')
                cv.dot(cx - 2 + c, 9 + r, cs)

    gifts = (
        (84, 56, 8, 7, '#B84C42', '#ECCB72'),
        (91, 59, 6, 4, '#4C7046', '#F4E8D4'),
        (104, 58, 7, 5, '#5478A4', '#F4E8D4'),
        (110, 55, 6, 8, '#F4E8D4', '#B84C42'),
    )
    for x, y, w, h, body, ribbon in gifts:
        cv.rect(x, y, x + w, y + h, body)
        cv.rect(x, y, x + w, y + 1, tuple(min(255, v + 30) for v in hx(body)))
        cv.rect(x + w // 2, y, x + w // 2 + 1, y + h, ribbon)
        cv.rect(x, y + h // 2, x + w, y + h // 2 + 1, ribbon)
        cv.dot(x + w // 2 - 1, y - 1, ribbon)
        cv.dot(x + w // 2 + 1, y - 1, ribbon)
        cv.rect(x, y + h - 1, x + w, y + h, tuple(int(v * 0.7) for v in hx(body)))


# 画燕麦焦糖地毯。
def draw_rug(cv):
    nx, ny = 64, 80
    for y in range(ny - 7, ny + 8):
        for x in range(nx - 19, nx + 20):
            e = (((x - nx) / 18.5) ** 2 + ((y - ny) / 6.3) ** 2) ** 0.5
            if e > 1:
                continue
            k = 0 if e > 0.9 else 1 if e > 0.74 else 2 if e > 0.56 else 3 if e > 0.42 else 4
            c = ('#74462E', '#B8784A', '#F4E4C8', '#C69658', '#F4E4C8')[k]
            if k == 2 and x % 3 == 0:
                c = '#E4CFA8'
            if k == 4 and ((x + y) % 4 == 0):
                c = '#E4CFA8'
            cv.dot(x, y, c)


# 画左下角树桩小窝，松蔓，挂饰，底部的针织围巾和发光蘑菇。
def draw_stump(cv, mush_bright, with_fox, scarf_key=DEFAULT_STUMP_SCARF):
    hc, stop, sbot = 23, 62, 81
    hw = 10.2
    xl, xr = int(round(hc - hw)), int(round(hc + hw))
    wd = ('#D6A26E', '#C8905E', '#BA8252', '#A46E42', '#8B5834')

    def wood_c(u):
        if u < 0.18:
            return wd[0]
        if u < 0.36:
            return wd[1]
        if u > 0.84:
            return wd[4]
        if u > 0.68:
            return wd[3]
        return wd[2]

    stump_mask = [[False] * W for _ in range(H)]
    for y in range(stop, sbot):
        for x in range(xl, xr + 1):
            stump_mask[y][x] = True
            cv.dot(x, y, wood_c((x - xl) / max(1, xr - xl)))

    for y in range(stop - 2, stop + 3):
        for x in range(xl - 2, xr + 3):
            e = ((x - hc) / (hw + 0.2)) ** 2 + ((y - stop) / 2.2) ** 2
            if e <= 1:
                stump_mask[y][x] = True
                cv.dot(x, y, '#E8C692' if e < 0.55 else '#D4AC76')

    for sgn in (-1, 1):
        bx = xr if sgn > 0 else xl
        for k in (1, 2):
            x = bx + sgn * k
            for y in range(sbot - (3 - k), sbot):
                stump_mask[y][x] = True
                cv.dot(x, y, wd[1] if sgn < 0 else wd[4])

    for y in range(stop - 3, sbot + 1):
        for x in range(xl - 3, xr + 4):
            if 0 <= x < W and 0 <= y < H and not stump_mask[y][x]:
                if any(0 <= x + dx < W and 0 <= y + dy < H and stump_mask[y + dy][x + dx]
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    cv.dot(x, y, '#4A2A16')

    hy, hrx, hry = 74, 8.4, 7.0
    for y in range(66, sbot):
        for x in range(xl + 1, xr):
            e = ((x - hc) / hrx) ** 2 + ((y - hy) / hry) ** 2
            if e <= 1:
                cv.dot(x, y, '#3A2316' if e > 0.78 else '#261710')
            elif e <= 1.22 and y < hy:
                cv.dot(x, y, '#825230')

    gmask = [[False] * W for _ in range(H)]
    for x in range(xl - 1, xr + 2):
        u = (x - xl) / max(1, xr - xl)
        curve = 1 if abs(x - hc) <= 5 else 0
        y0 = stop + curve
        thick = 2 if (x % 3 == 0) else 3
        if x <= xl + 1 or x >= xr - 1:
            thick = 4 if x in (xl, xr) else 3
        for dy in range(thick):
            y = y0 + dy
            gmask[y][x] = True
            if u < 0.35:
                c = '#788E5E' if dy == 0 else ('#5E7448' if dy < thick - 1 else '#465836')
            elif u < 0.72:
                c = '#667C50' if dy == 0 else ('#4F643D' if dy < thick - 1 else '#3C4E2E')
            else:
                c = '#526840' if dy == 0 else ('#405232' if dy < thick - 1 else '#303F26')
            cv.dot(x, y, c)
        if xl <= x <= xr and y0 + thick < 66:
            cv.dot(x, y0 + thick, '#7A4C2C')

    for y in range(stop, stop + 6):
        for x in range(xl - 2, xr + 3):
            if 0 <= x < W and 0 <= y < H and not gmask[y][x]:
                if any(0 <= x + dx < W and 0 <= y + dy < H and gmask[y + dy][x + dx]
                       for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                    if y >= stop + 1 and (x < xl or x > xr or y == stop + 1):
                        cv.dot(x, y, '#4A2A16')

    for x, y in ((xl + 1, stop + 2), (hc - 4, stop + 2), (hc, stop + 2), (hc + 4, stop + 2), (xr - 1, stop + 2)):
        cv.dot(x, y, '#FFE89E' if mush_bright else '#C4A868')
    for x, y in ((xl + 3, stop + 1), (hc - 2, stop + 1), (hc + 2, stop + 1), (xr - 2, stop + 2)):
        cv.dot(x, y, '#F8EFE0')

    def twig(pts, leaves):
        for x, y in pts:
            cv.dot(x, y, '#C8905E')
            cv.dot(x, y + 1, '#7A4C2C')
        for x, y in leaves:
            cv.dot(x, y, '#6C8454')
            cv.dot(x + 1, y, '#485C38')
            cv.dot(x, y + 1, '#485C38')

    twig(((xr + 1, 68), (xr + 2, 67), (xr + 3, 66), (xr + 4, 66)), ((xr + 4, 65), (xr + 5, 67)))
    sock = ('WW', 'Rr', 'Rr', 'RRW')
    spal = {'W': '#F8EFE0', 'R': '#C8484C', 'r': '#9E3238'}
    for r, row in enumerate(sock):
        for c, ch in enumerate(row):
            cv.dot(xr + 2 + c, 69 + r, spal[ch])
    cv.dot(xr + 2, 68, '#4A2A16')

    twig(((xl - 1, 70), (xl - 2, 69), (xl - 3, 68), (xl - 4, 68)), ((xl - 6, 67), (xl - 4, 66)))
    cv.dot(xl - 3, 70, '#4A2A16')
    for dx, dy, c in ((0, 0, '#FFF2AE'), (1, 0, '#ECC052'), (0, 1, '#ECC052'), (1, 1, '#C49230')):
        cv.dot(xl - 3 + dx, 71 + dy, c)

    mush_big = ('..OO..', '.OYYO.', 'OYGGYO', 'OGLLGO', '.OSSO.', '..SS..')
    mush_small = ('.YY.', 'YGGY', 'OLLO', '.SS.')
    if mush_bright:
        mpal = {'O': '#5A3822', 'Y': '#F6CC5E', 'G': '#FFEA96', 'L': '#FFF9D6', 'S': '#F4E4C8'}
    else:
        mpal = {'O': '#4C301E', 'Y': '#B8944A', 'G': '#D4B66A', 'L': '#E6D298', 'S': '#CFC0A8'}
    for r, row in enumerate(mush_big):
        for c, ch in enumerate(row):
            if ch != '.':
                cv.dot(xr + 1 + c, sbot - 6 + r, mpal[ch])
    for r, row in enumerate(mush_small):
        for c, ch in enumerate(row):
            if ch != '.':
                cv.dot(xr + 6 + c, sbot - 4 + r, mpal[ch])
                cv.dot(xl - 5 + c, sbot - 4 + r, mpal[ch])

    moss = (
        (xr, sbot - 1, '#5A7044'), (xr + 1, sbot - 1, '#6C8454'), (xr + 2, sbot - 1, '#485C38'),
        (xr + 5, sbot - 1, '#5A7044'), (xr + 6, sbot - 1, '#485C38'),
        (xl - 1, sbot - 1, '#6C8454'), (xl - 2, sbot - 1, '#5A7044'), (xl - 5, sbot - 1, '#485C38'),
    )
    for x, y, c in moss:
        cv.dot(x, y, c)
    cv.rect(xl - 5, sbot, xr + 10, sbot + 1, '#4A2A16')

    # 洞底铺一条可切换配色的针织围巾，左端流苏自然垂出洞口。
    if scarf_key:
        draw_stump_scarf(cv, scarf_key)

    if with_fox:
        fox = Image.open(os.path.join(ART_DIR, 'fox.png')).convert('RGBA').resize((16, 16), Image.NEAREST)
        for y in range(16):
            for x in range(16):
                p = fox.getpixel((x, y))
                if p[3] > 128:
                    cv.dot(hc - 8 + x, 63 + y, p[:3])


# 叠加地面阴影，冷暖环境光，局部暖光晕和白天窗前阳光。
def apply_lighting(cv, time, tree_on, curt, mush_bright):
    cv.shade(52, 62, 80, 64, 0.72)
    cv.shade(94, 63, 109, 65, 0.72)
    cv.shade(84, 63, 116, 64, 0.82)
    cv.shade(7, 81, 44, 83, 0.72)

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
    if curt == 'closed':
        mul = 0.76 if time in ('day', 'dusk') else 0.80
        amb = tuple(a * mul for a in amb_open)
    else:
        amb = amb_open

    base = cv.img.copy().load()
    for y in range(H):
        for x in range(W):
            # 窗帘拉开时只保留露出玻璃的本色，不被室内暖光染黄。
            if curt == 'open' and 10 <= x < 40 and 10 <= y < 40 and x not in (24, 25) and y not in (24, 25):
                cw = curtain_open_w(y)
                if 5 + cw <= x <= 44 - cw:
                    continue
            r, g, b = base[x, y]
            d1 = ((x - 37) ** 2 + ((y - 77) * 1.15) ** 2) ** 0.5
            d2 = ((x - 10) ** 2 + ((y - 78) * 1.15) ** 2) ** 0.5
            dm = min(d1, d2)
            # 发光蘑菇暖光晕。
            km = max(0.0, 1.0 - dm / 54.0) ** 1.5 * 0.58 if mush_bright else max(0.0, 1.0 - dm / 26.0) ** 1.5 * 0.24
            # 姜饼屋小窗微弱暖光。
            dg = ((x - 60) ** 2 + (y - 38) ** 2) ** 0.5
            kg = max(0.0, 1.0 - dg / 18.0) ** 1.5 * 0.22
            # 圣诞树和树顶星星柔光。
            dt = ((x - 101) ** 2 + (y - 36) ** 2) ** 0.5
            ds = ((x - 101) ** 2 + (y - 11) ** 2) ** 0.5
            kt = max(0.0, 1.0 - dt / 34.0) ** 1.4 * 0.26 if tree_on else 0.0
            ks = max(0.0, 1.0 - ds / 10.0) ** 1.5 * 0.24 if tree_on else 0.0
            warm = min(1.0, km + kg + kt * 0.6)
            r = min(255, int(r + (255 - r) * warm * 0.52))
            g = min(255, int(g + (192 - g) * warm * 0.38))
            b = min(255, int(b + (102 - b) * warm * 0.16))

            # 夜晚或昏暗时，光源柔和提亮周围并保留角落冷夜对比。
            if amb_open[0] < 1.0:
                lm = max(0.0, 1.0 - dm / 66.0) ** 0.9 if mush_bright else max(0.0, 1.0 - dm / 30.0) ** 0.9 * 0.38
                lt = (max(0.0, 1.0 - dt / 30.0) * 0.30 + ks) if tree_on else 0.0
                lg = max(0.0, 1.0 - dg / 20.0) * 0.22
                lift = min(1.0, lm * 0.85 + lt + lg)
            else:
                lift = 0.0
            m = [a + max(0.0, 1.0 - o) * lift for a, o in zip(amb, amb_open)]
            cv.px[x, y] = (min(255, int(r * m[0])), min(255, int(g * m[1])), min(255, int(b * m[2])))

    # 白天拉开窗帘时，窗前地板落下一道柔和斜光。
    if time == 'day' and curt == 'open':
        for y in range(63, H):
            t = y - 63
            for x in range(W):
                if 12 + t * 0.65 <= x <= 38 + t * 1.15:
                    r, g, b = cv.px[x, y]
                    cv.px[x, y] = (min(255, int(r * 1.08 + 6)), min(255, int(g * 1.09 + 7)), min(255, int(b * 1.12 + 9)))


# 渲染指定状态的房间底图。
def render_room(time='night', tree_on=True, curt='open', mush_bright=True, with_fox=False, scarf_key=DEFAULT_STUMP_SCARF):
    cv = Canvas()
    draw_shell(cv)
    draw_window(cv, time)
    draw_curtains(cv, curt)
    draw_cabinet(cv, with_steam=with_fox)
    draw_shelf(cv)
    draw_tree(cv, tree_on)
    draw_rug(cv)
    draw_stump(cv, mush_bright, with_fox, scarf_key=scarf_key)
    apply_lighting(cv, time, tree_on, curt, mush_bright)
    return cv.img


if __name__ == '__main__':
    from export import export_room
    export_room()
    print('ok')
