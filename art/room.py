# 狐狸的圣诞房间，120x90，python room.py 出图
from PIL import Image
import math
W, H = 120, 90
def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
img = Image.new('RGB', (W, H)); px = img.load()
def dot(x, y, c):
    if 0 <= x < W and 0 <= y < H: px[x, y] = hx(c) if isinstance(c, str) else c
def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1): dot(x, y, c)
def shade(x0, y0, x1, y1, k):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)): px[x, y] = tuple(int(v * k) for v in px[x, y])
def lt(c, d): return tuple(max(0, min(255, v + d)) for v in hx(c))

# ---------- 墙：竖木板 ----------
for y in range(58):
    for x in range(W):
        p, k = divmod(x, 8)
        c = ['#6B4630', '#654229'][p % 2]
        if k == 0: c = '#3E2618'
        elif k == 1: c = '#7E5438' if p % 2 == 0 else '#76503A'
        elif k == 7: c = '#56361F'
        dot(x, y, c)
rect(0, 58, W, 61, '#4A2C1A'); rect(0, 58, W, 59, '#5E3A24'); rect(0, 61, W, 63, '#3A2314')

# ---------- 地板 ----------
for y in range(63, H):
    row = (y - 63) // 7
    for x in range(W):
        c = '#7E5236' if row % 2 else '#764C31'
        if (y - 63) % 7 == 1 and 20 < x < 100: c = '#875A3C' if row % 2 else '#7F5538'
        if (y - 63) % 7 == 0 or (x + row * 17) % 41 == 0: c = '#5A3822'
        dot(x, y, c)

# ---------- 雪窗（左边） ----------
FX0, FY0, FX1, FY1 = 6, 8, 40, 41
GX0, GY0, GX1, GY1 = 8, 10, 38, 39
MX = 23
rect(FX0, FY0, FX1, FY1, '#3A2416')
a, b = hx('#0C1232'), hx('#2A3866')
for y in range(GY0, GY1):
    t = (y - GY0) / (GY1 - GY0 - 1)
    rect(GX0, y, GX1, y + 1, tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
for (x, y) in ((11, 12), (18, 16), (29, 13), (14, 19), (35, 20)): dot(x, y, '#FFF4D0')
for y in range(12, 18):
    for x in range(30, 36):
        if (x - 32.5) ** 2 + (y - 14.5) ** 2 <= 6: dot(x, y, '#F6EABE')
dot(33, 13, '#E2D29E')
for x in range(GX0, GX1):
    top = 28 - int(5 * max(0, 1 - abs(x - 14) / 7)) - int(3 * max(0, 1 - abs(x - 31) / 6))
    for y in range(top, GY1): dot(x, y, '#4A5482' if y < top + 2 else '#363E6C')
for tx, ty, n in ((12, 24, 4), (25, 27, 3), (34, 23, 5)):
    for k in range(n):
        y0 = ty + k * 3
        for dy in range(4):
            for x in range(tx - k - dy, tx + k + dy + 1): dot(x, y0 + dy, '#122028')
        dot(tx - k - 1, y0 + 2, '#8A94BC'); dot(tx - k - 2, y0 + 3, '#8A94BC')
    dot(tx, ty, '#8A94BC')
for x in range(GX0, GX1):
    top = 35 + (1 if (x // 5) % 2 else 0)
    for y in range(top, GY1): dot(x, y, '#9AA4CC' if y == top else '#6E7AA6')
for (x, y) in ((10, 15), (16, 23), (27, 18), (36, 27), (20, 31), (31, 33), (13, 30)): dot(x, y, '#F4F6FF')
rect(MX - 1, GY0, MX + 1, GY1, '#5A3822'); rect(GX0, 23, GX1, 25, '#5A3822')
rect(FX0, FY0, FX1, FY0 + 2, '#6A4228'); rect(FX0, FY0, FX0 + 2, FY1, '#5E3A24'); rect(FX1 - 2, FY0, FX1, FY1, '#3A2416')
for (cx, cy, sx, sy) in ((GX0, GY0, 1, 1), (GX1 - 1, GY0, -1, 1), (GX0, GY1 - 1, 1, -1), (GX1 - 1, GY1 - 1, -1, -1)):
    for i in range(4):
        for j in range(4 - i):
            if (i + j) % 2 == 0 or i == 0 or j == 0:
                p = px[cx + sx * i, cy + sy * j]
                px[cx + sx * i, cy + sy * j] = tuple(int(v + (236 - v) * (0.7 - 0.15 * (i + j))) for v in p)
rect(4, 41, 42, 44, '#9E6C45'); rect(4, 41, 42, 42, '#B47C50'); rect(4, 43, 42, 44, '#5E3A22')
for (cx, h) in ((17, 5), (21, 7), (25, 4)):
    rect(cx, 41 - h, cx + 2, 41, '#F2E6D2'); dot(cx, 41 - h, '#FFFAF0')
    dot(cx, 40 - h, '#FFD46A'); dot(cx, 39 - h, '#FFF2B0')
for (x, y) in ((9, 39), (12, 40), (34, 39)):
    rect(x, y, x + 2, 41, '#7A4E2E'); dot(x, y, '#A8744A')

# ---------- 奶白针织窗帘 + 松枝横杆 ----------
KNIT = ['#EFE4D2', '#E2D4BE', '#F6EDDF', '#D8C8B0', '#EADCC6']
for side in (0, 1):
    for y in range(7, 47):
        w = 5 if y < 22 else max(3, 5 - (y - 22) // 6)
        if y > 39: w = min(6, w + (y - 39) // 2)
        for k in range(w):
            x = 2 + k if side == 0 else 44 - k
            c = KNIT[k % 5]
            if (y + (x % 2)) % 2 == 0 and k % 5 != 3: c = tuple(int(v * 0.95) for v in hx(c))
            dot(x, y, c)
        if y == 46:
            for k in range(0, w, 2):
                x = 2 + k if side == 0 else 44 - k
                dot(x, 47, '#F8F2E8'); dot(x, 48, '#DCD0BE')
    tx = 4 if side == 0 else 42
    rect(tx - 1, 22, tx + 2, 24, '#B8423E'); dot(tx, 24, '#B8423E'); dot(tx + (1 if side else -1), 25, '#B8423E')
rect(1, 5, 46, 7, '#5A3822'); rect(1, 5, 46, 6, '#7A4E32')
for x in range(0, 47):
    for y in ((4, 5, 6) if x % 3 else (5,)): dot(x, y, '#2E6A3E' if (x + y) % 2 else '#4A925A')
    if x % 6 == 3: dot(x, 7, '#D8343C')
    if x % 5 == 1: dot(x, 7, '#FFE2A0')

# ---------- 中间：矮柜，上面放姜饼屋、热可可、一盘饼干 ----------
CX0, CX1, CTOP = 53, 78, 44
rect(CX0 - 1, CTOP, CX1 + 1, CTOP + 2, '#B47C50'); rect(CX0 - 1, CTOP, CX1 + 1, CTOP + 1, '#CC9466'); rect(CX0 - 1, CTOP + 2, CX1 + 1, CTOP + 3, '#5E3A22')
rect(CX0, CTOP + 3, CX1, 59, '#9E6C45')
for dx0 in (CX0 + 1, CX0 + 13):
    rect(dx0, CTOP + 4, dx0 + 11, 58, '#8A5A38')
    rect(dx0 + 1, CTOP + 5, dx0 + 10, 57, '#A8744A')
    rect(dx0 + 1, CTOP + 5, dx0 + 10, CTOP + 6, '#C08A5C'); rect(dx0 + 1, 56, dx0 + 10, 57, '#86563A')
for kx in (CX0 + 10, CX0 + 14): dot(kx, 51, '#E8C46A'); dot(kx, 52, '#B8902E')
rect(CX0, 59, CX1, 60, '#5E3A22')
for lx in (CX0 + 1, CX1 - 3): rect(lx, 60, lx + 2, 62, '#5E3A22')
# 姜饼屋
GH = ['......rr......', '.....rIIr.....', '....rIrrIr....', '...rIrrrrIr...', '..rIrrrrrrIr..', '.rIIIIIIIIIIr.',
      '..bBBBBBBBBb..', '..bBwyBBywBb..', '..bBwyBBywBb..', '..bBBBddBBBb..', '..bBBBddBBBb..', '..IiIiddIiIi..']
cols = {'r': '#8E3A2A', 'I': '#F6EEE0', 'B': '#B8743A', 'b': '#8A5226', 'w': '#F6EEE0', 'y': '#FFD86A', 'd': '#6E3A1E', 'i': '#D84A50'}
for r, row in enumerate(GH):
    for c, ch in enumerate(row):
        if ch in cols: dot(CX0 + 1 + c, CTOP - 12 + r, cols[ch])
for (x, y) in ((CX0 + 6, 36), (CX0 + 9, 35), (CX0 + 4, 37)): dot(x, y, '#D84A50')
dot(CX0 + 8, 37, '#4A925A')
# 热可可
HX = CX0 + 16
rect(HX, CTOP - 4, HX + 4, CTOP, '#E8E0D6'); rect(HX, CTOP - 4, HX + 4, CTOP - 3, '#C8BEB0'); rect(HX + 1, CTOP - 4, HX + 3, CTOP - 3, '#6E4026')
dot(HX + 4, CTOP - 3, '#E8E0D6'); dot(HX + 4, CTOP - 2, '#E8E0D6'); dot(HX + 1, CTOP - 2, '#D24A50'); dot(HX + 2, CTOP - 2, '#D24A50')
dot(HX + 2, CTOP - 6, '#F2E2D0'); dot(HX + 1, CTOP - 7, '#F2E2D0')
# 一盘饼干
BX = CX0 + 21
rect(BX, CTOP - 1, BX + 5, CTOP, '#F2ECE4'); dot(BX - 1, CTOP - 1, '#D8D0C4'); dot(BX + 5, CTOP - 1, '#D8D0C4')
for (x, y) in ((BX + 1, CTOP - 2), (BX + 3, CTOP - 2), (BX + 2, CTOP - 3)):
    dot(x, y, '#C8884A'); dot(x + 1, y, '#B07038')
dot(BX + 2, CTOP - 3, '#F6EEE0')
# 柜子上方的小画框，里面先放雪夜和月亮
PX0, PY0, PW, PH = 59, 15, 14, 12
rect(PX0, PY0, PX0 + PW, PY0 + PH, '#3A2416')
rect(PX0 + 1, PY0 + 1, PX0 + PW - 1, PY0 + PH - 1, '#C8955E')
rect(PX0 + 1, PY0 + 1, PX0 + PW - 1, PY0 + 2, '#E2B47A'); rect(PX0 + 1, PY0 + 1, PX0 + 2, PY0 + PH - 1, '#D8A86C')
rect(PX0 + 1, PY0 + PH - 2, PX0 + PW - 1, PY0 + PH - 1, '#8E5E38'); rect(PX0 + PW - 2, PY0 + 1, PX0 + PW - 1, PY0 + PH - 1, '#9E6C42')
IX0, IY0, IX1, IY1 = PX0 + 2, PY0 + 2, PX0 + PW - 2, PY0 + PH - 2
for y in range(IY0, IY1):
    t = (y - IY0) / (IY1 - IY0 - 1)
    for x in range(IX0, IX1): dot(x, y, tuple(int(a_ + (b_ - a_) * t) for a_, b_ in zip(hx('#1E2A58'), hx('#3A4A7A'))))
for x in range(IX0, IX1):
    top = IY1 - 2 - (1 if 2 < x - IX0 < 6 else 0)
    for y in range(top, IY1): dot(x, y, '#E8ECF4' if y == top else '#C8D0E0')
for (x, y) in ((IX0 + 7, IY0 + 1), (IX0 + 8, IY0 + 1), (IX0 + 7, IY0 + 2)): dot(x, y, '#F6EABE')
dot(IX0 + 8, IY0 + 2, '#E2D29E')
for (x, y) in ((IX0 + 1, IY0 + 1), (IX0 + 3, IY0 + 4), (IX1 - 2, IY0 + 1)): dot(x, y, '#FFF4D0')
# 钉子和挂绳
nx_ = PX0 + PW // 2
dot(nx_, PY0 - 5, '#E8C46A'); dot(nx_, PY0 - 4, '#B8902E')
for k in range(1, 5):
    dot(nx_ - k, PY0 - 4 + k, '#E2CFA0'); dot(nx_ + k, PY0 - 4 + k, '#E2CFA0')
    if k < 4: dot(nx_ - k, PY0 - 3 + k, '#5A3822'); dot(nx_ + k, PY0 - 3 + k, '#5A3822')

# ---------- 右边：圣诞树 ----------
cx = 101
rect(99, 54, 103, 58, '#5A3822')
for y in range(57, 64):
    for x in range(94, 109):
        if abs(x - cx) <= 7 - (1 if y == 63 else 0):
            c = '#A8343A' if (x + y) % 3 else '#8E2A30'
            if y == 57: c = '#C8484C'
            if y == 60: c = '#E8C46A'
            dot(x, y, c)
TG = ('#2A6A3C', '#3A8450', '#1E5030', '#245C34', '#1A4428')
tiers = [(14, 22, 5), (19, 30, 8), (25, 38, 11), (32, 46, 13), (40, 55, 15)]
for (y0, y1, half) in tiers:
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0 - 1)
        w = int(1 + t * half)
        for x in range(cx - w, cx + w + 1):
            d = (x - cx) / max(1, w)
            c = TG[0]
            if d < -0.3: c = TG[1]
            if d > 0.5: c = TG[2]
            if (x + y * 2) % 7 == 0: c = TG[3]
            if y == y1 - 1 and (x + y) % 3 == 0: c = TG[4]
            dot(x, y, c)
TGH = [hx(c) for c in TG]
for k in range(5):
    for x in range(-12, 13):
        y = 22 + k * 8 + x // 3
        if 0 <= y < 55 and px[cx + x, y] in TGH: dot(cx + x, y, '#E8C46A' if x % 2 else '#C9A04A')
balls = [(97, 26, '#D8343C'), (105, 30, '#E8C46A'), (94, 37, '#F2ECE4'), (102, 40, '#D8343C'), (109, 44, '#E8C46A'),
         (91, 49, '#D8343C'), (99, 50, '#F2ECE4'), (107, 52, '#D8343C'), (100, 33, '#E8C46A'), (96, 44, '#D8343C')]
for (x, y, c) in balls:
    dot(x, y, c); dot(x + 1, y, c); dot(x, y + 1, c); dot(x + 1, y + 1, tuple(int(v * 0.7) for v in hx(c)))
    dot(x, y, tuple(min(255, v + 70) for v in hx(c)))
for (x, y) in ((99, 18), (103, 21), (96, 24), (104, 27), (93, 31), (100, 29), (107, 34), (97, 35), (91, 41), (103, 38),
               (109, 41), (95, 46), (101, 45), (88, 52), (105, 48), (112, 50), (93, 53), (99, 54)):
    dot(x, y, '#FFF2C0')
star = ['..s..', '.sSs.', 'sSSSs', '.sSs.', '.s.s.']
for r, row in enumerate(star):
    for c, ch in enumerate(row):
        if ch != '.': dot(cx - 2 + c, 9 + r, '#FFE888' if ch == 'S' else '#E2B63C')
def gift(x, y, w, h, body, ribbon):
    rect(x, y, x + w, y + h, body)
    rect(x, y, x + w, y + 1, tuple(min(255, v + 30) for v in hx(body)))
    rect(x + w // 2, y, x + w // 2 + 1, y + h, ribbon); rect(x, y + h // 2, x + w, y + h // 2 + 1, ribbon)
    dot(x + w // 2 - 1, y - 1, ribbon); dot(x + w // 2 + 1, y - 1, ribbon)
    dot(x + w // 2 - 2, y - 2, ribbon); dot(x + w // 2 + 2, y - 2, ribbon)
    rect(x, y + h - 1, x + w, y + h, tuple(int(v * 0.7) for v in hx(body)))
gift(84, 56, 8, 7, '#C23A40', '#F2D46A')
gift(91, 59, 6, 4, '#3E8250', '#F2ECE4')
gift(104, 58, 7, 5, '#5A8AD8', '#F2ECE4')
gift(110, 55, 6, 8, '#F2ECE4', '#C23A40')

# ---------- 地毯 ----------
nx, ny = 64, 80
for y in range(ny - 7, ny + 8):
    for x in range(nx - 19, nx + 20):
        e = (((x - nx) / 18.5) ** 2 + ((y - ny) / 6.3) ** 2) ** .5
        if e > 1: continue
        k = 0 if e > 0.9 else 1 if e > 0.74 else 2 if e > 0.56 else 3 if e > 0.42 else 4
        c = ['#7A2A2E', '#C8484C', '#F0E2CC', '#3E8250', '#F0E2CC'][k]
        if k == 2 and x % 3 == 0: c = '#E2D0B8'
        if k == 4 and ((x + y) % 4 == 0): c = '#E2D0B8'
        dot(x, y, c)

# ---------- 树桩小窝（窗户前面） ----------
SX0, SX1, STOP, SBOT = 11, 35, 56, 81
SC = (SX0 + SX1 - 1) / 2
def stump_hw(y):
    t = (y - STOP) / (SBOT - STOP)
    hw = 11.5 + 1.2 * t + 2.8 * max(0, t - 0.75) / 0.25 * max(0, t - 0.75) / 0.25
    return hw + (0.5 if (y // 6) % 2 else 0)
for y in range(STOP, SBOT):
    hw = stump_hw(y)
    xl, xr = int(round(SC - hw)), int(round(SC + hw))
    for x in range(xl, xr + 1):
        u = (x - xl) / max(1, xr - xl)
        c = '#B07E50'
        if u < 0.14: c = '#C8955E'
        elif u < 0.3: c = '#BC8856'
        elif u > 0.86: c = '#8A5E3A'
        elif u > 0.7: c = '#A07048'
        dot(x, y, c)
    dot(xl - 1, y, '#5A3822'); dot(xr + 1, y, '#5A3822')
# 树根往外撇
for (sgn, L) in ((-1, 6), (1, 5)):
    base_x = SC + sgn * stump_hw(SBOT - 1)
    for k in range(L):
        hgt = max(1, 4 - k * 4 // L)
        x = int(round(base_x + sgn * (k + 1)))
        for y in range(SBOT - hgt, SBOT): dot(x, y, '#C8955E' if (sgn < 0) else '#8A5E3A')
        dot(x, SBOT - hgt - 1, '#5A3822')
rect(int(SC - 20), SBOT, int(SC + 20), SBOT + 1, '#5A3822')
# 两根小分支，带几片叶子
def twig(pts, leaves):
    for (x, y) in pts: dot(x, y, '#C8955E'); dot(x, y + 1, '#8A5E3A')
    for (x, y) in leaves: dot(x, y, '#7AB85E'); dot(x + 1, y, '#4E924A'); dot(x, y + 1, '#4E924A')
r_edge = int(round(SC + stump_hw(66))) + 1
twig([(r_edge, 66), (r_edge + 1, 65), (r_edge + 2, 64), (r_edge + 3, 64), (r_edge + 2, 63), (r_edge + 3, 62)], [(r_edge + 4, 63), (r_edge + 3, 61), (r_edge + 4, 65)])
l_edge = int(round(SC - stump_hw(72))) - 1
twig([(l_edge, 72), (l_edge - 1, 71), (l_edge - 2, 70), (l_edge - 3, 70)], [(l_edge - 5, 69), (l_edge - 3, 68)])
# 年轮顶面
for x in range(SX0 - 1, SX1 + 1):
    for y in range(STOP - 4, STOP + 2):
        e = ((x - SC) / 12.5) ** 2 + ((y - (STOP - 1)) / 3) ** 2
        if e <= 1:
            c = '#E8C894'
            if 0.55 < e <= 0.72 or 0.18 < e <= 0.3: c = '#D2A870'
            if e > 0.86: c = '#A87A4C'
            dot(x, y, c)
# 一圈青苔
for (x, y) in ((SX0, 64), (SX0, 65), (SX0 + 1, 65), (SX1 - 1, 77), (SX1 - 2, 78), (SX1 - 1, 78), (SX0 + 1, 79), (SX0 + 2, 79)):
    dot(x, y, '#6A9A4E')
# 正面洞口
HC, HY, HW, HH = 23, 71, 10, 9.5
for y in range(60, SBOT):
    for x in range(SX0, SX1):
        e = ((x - HC) / HW) ** 2 + ((y - HY) / HH) ** 2
        if e <= 1: dot(x, y, '#3A2416' if e > 0.8 else '#2A1A12')
        elif e <= 1.35 and y < HY: dot(x, y, '#8A5E3A')
# 红白格子垫
for y in range(76, SBOT):
    for x in range(HC - 9, HC + 10):
        if ((x - HC) / 8.5) ** 2 + ((y - SBOT) / 5) ** 2 <= 1:
            dot(x, y, '#C8484C' if ((x // 2) + (y // 2)) % 2 else '#F0E2CC')
# 狐狸
fox = Image.open('fox.png').convert('RGBA').resize((16, 16), Image.NEAREST)
for y in range(16):
    for x in range(16):
        p = fox.getpixel((x, y))
        X, Y = HC - 8 + x, 64 + y
        if p[3] > 128: dot(X, Y, p[:3])
# 树桩边沿的松枝 + 小灯 + 蝴蝶结
for x in range(SX0 - 1, SX1 + 1):
    y = STOP + 1 + int(1.5 * (1 - ((x - SC) / 12.5) ** 2))
    dot(x, y, '#2E6A3E' if x % 2 else '#4A925A'); dot(x, y + 1, '#2E6A3E' if x % 3 else '#245C34')
    if x % 4 == 1: dot(x, y + 1, '#FFE2A0')
    if x % 6 == 4: dot(x, y, '#D8343C')
BOW = ['rr.rr', 'rRrRr', '.rKr.', '.r.r.', 'r...r']
for r, row in enumerate(BOW):
    for c, ch in enumerate(row):
        if ch != '.': dot(SX0 + 1 + c, STOP + 1 + r, {'r': '#C23A40', 'R': '#E05A60', 'K': '#8E2A30'}[ch])
# 树桩旁的小提灯
LX = 39
rect(LX, 72, LX + 5, 80, '#3A2A22')
rect(LX + 1, 73, LX + 4, 79, '#FFD86A'); rect(LX + 2, 75, LX + 3, 78, '#FFF2B0')
rect(LX, 71, LX + 5, 72, '#5A4638'); dot(LX + 2, 70, '#5A4638'); dot(LX + 1, 69, '#5A4638'); dot(LX + 3, 69, '#5A4638')
rect(LX - 1, 80, LX + 6, 81, '#3A2A22')

# ---------- 影子 ----------
shade(52, 62, 80, 64, 0.7)
shade(93, 63, 110, 65, 0.7); shade(84, 63, 116, 64, 0.8)
shade(3, 81, 44, 83, 0.68); shade(38, 81, 46, 82, 0.72)

# ---------- 光：窗台烛光为主，树、姜饼屋、提灯为辅 ----------
base = img.copy().load()
AMB = (0.58, 0.6, 0.8)
SRC = [((22, 38), 60, 0.75), ((101, 36), 40, 0.5), ((60, 38), 26, 0.4), ((41, 76), 20, 0.4), ((60, 60), 70, 0.25)]
for y in range(H):
    for x in range(W):
        r, g, b = base[x, y]
        lift = 0; warm = 0
        for (sx, sy), R, s in SRC:
            d = ((x - sx) ** 2 + ((y - sy) * 1.15) ** 2) ** .5
            k = max(0, 1 - d / R) ** 1.2 * s
            lift += k; warm += k
        lift = min(1, lift); warm = min(1, warm)
        r = r + (255 - r) * warm * 0.18; g = g + (190 - g) * warm * 0.12
        m = [a + (1 - a) * lift for a in AMB]
        px[x, y] = (min(255, int(r * m[0])), min(255, int(g * m[1])), min(255, int(b * m[2])))

img.save('room.png')
img.resize((W * 6, H * 6), Image.NEAREST).save('room_preview.png')
print('ok')
