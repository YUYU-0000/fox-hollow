# 狐狸的圣诞房间，运行后生成背景和预览图。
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

# 竖木板墙面。
for y in range(58):
    for x in range(W):
        p, k = divmod(x, 8)
        c = ['#6B4630', '#654229'][p % 2]
        if k == 0: c = '#3E2618'
        elif k == 1: c = '#7E5438' if p % 2 == 0 else '#76503A'
        elif k == 7: c = '#56361F'
        dot(x, y, c)
rect(0, 58, W, 61, '#4A2C1A'); rect(0, 58, W, 59, '#5E3A24'); rect(0, 61, W, 63, '#3A2314')

# 木地板。
for y in range(63, H):
    row = (y - 63) // 7
    for x in range(W):
        c = '#7E5236' if row % 2 else '#764C31'
        if (y - 63) % 7 == 1 and 20 < x < 100: c = '#875A3C' if row % 2 else '#7F5538'
        if (y - 63) % 7 == 0 or (x + row * 17) % 41 == 0: c = '#5A3822'
        dot(x, y, c)

# 左边的雪窗。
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
            for x in range(max(GX0, tx - k - dy), min(GX1, tx + k + dy + 1)):
                if GY0 <= y0 + dy < GY1: dot(x, y0 + dy, '#122028')
        if GX0 <= tx - k - 1 < GX1 and GY0 <= y0 + 2 < GY1: dot(tx - k - 1, y0 + 2, '#8A94BC')
        if GX0 <= tx - k - 2 < GX1 and GY0 <= y0 + 3 < GY1: dot(tx - k - 2, y0 + 3, '#8A94BC')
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
# 窗台中间留空，左边放松果和红果，右边放小雪球。
rect(4, 41, 42, 44, '#9E6C45'); rect(4, 41, 42, 42, '#B47C50'); rect(4, 43, 42, 44, '#5E3A22')
# 冬青叶，松果和红果。
for x in range(9, 15):
    dot(x, 40, '#2E6A3E' if x % 2 else '#428452')
dot(10, 39, '#C24246'); dot(14, 39, '#C24246')
rect(11, 39, 13, 41, '#7A4E2E'); dot(11, 39, '#A8744A')
# 迷你圣诞水晶雪球。
rect(31, 40, 36, 41, '#6E4226'); rect(32, 39, 35, 40, '#8A5634')
for (x, y, c) in (
    (32, 35, '#9EC0DC'), (33, 35, '#B8D4EA'), (34, 35, '#9EC0DC'),
    (31, 36, '#8CB0CE'), (32, 36, '#D8EAF6'), (33, 36, '#3A7C4C'), (34, 36, '#B8D4EA'), (35, 36, '#8CB0CE'),
    (31, 37, '#8CB0CE'), (32, 37, '#3A7C4C'), (33, 37, '#4C925C'), (34, 37, '#3A7C4C'), (35, 37, '#8CB0CE'),
    (31, 38, '#B8D4EA'), (32, 38, '#EAEFF5'), (33, 38, '#FFFFFF'), (34, 38, '#EAEFF5'), (35, 38, '#B8D4EA'),
):
    dot(x, y, c)
dot(32, 36, '#FFFFFF')  # 玻璃高光。

# 暖砖红针织窗帘和松枝横杆。
KNIT = ['#B44E44', '#9E4038', '#C45E52', '#8A342E', '#AA483E']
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
                dot(x, 47, '#E8C678'); dot(x, 48, '#B8903E')
    tx = 4 if side == 0 else 42
    rect(tx - 1, 22, tx + 2, 24, '#E8C678'); dot(tx, 24, '#D4A84E'); dot(tx + (1 if side else -1), 25, '#F4E4C8')
rect(1, 5, 46, 7, '#5A3822'); rect(1, 5, 46, 6, '#7A4E32')
for x in range(0, 47):
    for y in ((4, 5, 6) if x % 3 else (5,)): dot(x, y, '#46643A' if (x + y) % 2 else '#5E7E4C')
    if x % 6 == 3: dot(x, 7, '#F4E6CE')
    if x % 5 == 1: dot(x, 7, '#FFE6A4')

# 中间的矮柜，上面放姜饼屋，热可可和饼干。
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
# 姜饼屋。
GH = ['......rr......', '.....rIIr.....', '....rIrrIr....', '...rIrrrrIr...', '..rIrrrrrrIr..', '.rIIIIIIIIIIr.',
      '..bBBBBBBBBb..', '..bBwyBBywBb..', '..bBwyBBywBb..', '..bBBBddBBBb..', '..bBBBddBBBb..', '..IiIiddIiIi..']
cols = {'r': '#8E3A2A', 'I': '#F6EEE0', 'B': '#B8743A', 'b': '#8A5226', 'w': '#F6EEE0', 'y': '#FFD86A', 'd': '#6E3A1E', 'i': '#D84A50'}
for r, row in enumerate(GH):
    for c, ch in enumerate(row):
        if ch in cols: dot(CX0 + 1 + c, CTOP - 12 + r, cols[ch])
for (x, y) in ((CX0 + 6, 36), (CX0 + 9, 35), (CX0 + 4, 37)): dot(x, y, '#D84A50')
dot(CX0 + 8, 37, '#4A925A')
# 热可可。
HX = CX0 + 16
rect(HX, CTOP - 4, HX + 4, CTOP, '#E8E0D6'); rect(HX, CTOP - 4, HX + 4, CTOP - 3, '#C8BEB0'); rect(HX + 1, CTOP - 4, HX + 3, CTOP - 3, '#6E4026')
dot(HX + 4, CTOP - 3, '#E8E0D6'); dot(HX + 4, CTOP - 2, '#E8E0D6'); dot(HX + 1, CTOP - 2, '#D24A50'); dot(HX + 2, CTOP - 2, '#D24A50')
dot(HX + 2, CTOP - 6, '#F2E2D0'); dot(HX + 1, CTOP - 7, '#F2E2D0')
# 一盘饼干。
BX = CX0 + 21
rect(BX, CTOP - 1, BX + 5, CTOP, '#F2ECE4'); dot(BX - 1, CTOP - 1, '#D8D0C4'); dot(BX + 5, CTOP - 1, '#D8D0C4')
for (x, y) in ((BX + 1, CTOP - 2), (BX + 3, CTOP - 2), (BX + 2, CTOP - 3)):
    dot(x, y, '#C8884A'); dot(x + 1, y, '#B07038')
dot(BX + 2, CTOP - 3, '#F6EEE0')
# 柜子上面的暖木壁架，放小书，星光瓶和迷你圣诞树。
SX0, SX1, SY = 54, 78, 19
rect(SX0, SY, SX1, SY + 2, '#9E6A42')
rect(SX0, SY, SX1, SY + 1, '#BC8658')
rect(SX0, SY + 2, SX1, SY + 3, '#4E2E1A')
rect(SX0 + 2, SY + 3, SX0 + 4, SY + 5, '#5E3820')
rect(SX1 - 4, SY + 3, SX1 - 2, SY + 5, '#5E3820')
# 三本小书。
rect(56, SY - 5, 58, SY, '#B84246'); dot(56, SY - 4, '#ECCB72')
rect(58, SY - 6, 60, SY, '#EFE2CE'); dot(58, SY - 5, '#5278A8')
rect(60, SY - 4, 62, SY, '#4E7246')
# 星光瓶。
rect(64, SY - 5, 68, SY, '#563A28')
rect(65, SY - 4, 67, SY - 1, '#FFE490'); dot(65, SY - 3, '#FFF8D4')
rect(65, SY - 6, 67, SY - 5, '#9E6A42')
# 迷你圣诞树。
MTREE = ['..Y..', '..G..', '.gGg.', 'gGRGg', '.ooo.', '.oBo.']
MPAL = {'Y': '#FFE694', 'G': '#5C8252', 'g': '#3C5E38', 'R': '#D2484C', 'o': '#5A341E', 'B': '#A66E44'}
for r, row in enumerate(MTREE):
    for c, ch in enumerate(row):
        if ch != '.': dot(70 + c, SY - 6 + r, MPAL[ch])

# 右边的圣诞树。
cx = 101
rect(99, 54, 103, 58, '#5A3822')
# 木质编织花盆。
for y in range(57, 64):
    for x in range(95, 108):
        if abs(x - cx) <= 6 - (1 if y >= 62 else 0):
            c = '#8A5A38' if (x + y) % 2 else '#7A4E2E'
            if y == 57: c = '#A6724A'
            elif y == 58: c = '#5E3A22'
            elif y == 63: c = '#5A3822'
            dot(x, y, c)
TG = ('#346238', '#467848', '#264C2C', '#2E5832', '#204024')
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
balls = [(97, 26, '#C44A3E'), (105, 30, '#ECC66A'), (94, 37, '#F6EAD4'), (102, 40, '#C44A3E'), (109, 44, '#ECC66A'),
         (91, 49, '#C44A3E'), (99, 50, '#F6EAD4'), (107, 52, '#C44A3E'), (100, 33, '#ECC66A'), (96, 44, '#C44A3E')]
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
gift(84, 56, 8, 7, '#B84C42', '#ECCB72')
gift(91, 59, 6, 4, '#4C7046', '#F4E8D4')
gift(104, 58, 7, 5, '#5478A4', '#F4E8D4')
gift(110, 55, 6, 8, '#F4E8D4', '#B84C42')

# 燕麦焦糖地毯。
nx, ny = 64, 80
for y in range(ny - 7, ny + 8):
    for x in range(nx - 19, nx + 20):
        e = (((x - nx) / 18.5) ** 2 + ((y - ny) / 6.3) ** 2) ** .5
        if e > 1: continue
        k = 0 if e > 0.9 else 1 if e > 0.74 else 2 if e > 0.56 else 3 if e > 0.42 else 4
        c = ['#74462E', '#B8784A', '#F4E4C8', '#C69658', '#F4E4C8'][k]
        if k == 2 and x % 3 == 0: c = '#E4CFA8'
        if k == 4 and ((x + y) % 4 == 0): c = '#E4CFA8'
        dot(x, y, c)

# 左下角的树桩小窝。
HC, STOP, SBOT = 23, 62, 81
HW_STUMP = 10.2
XL, XR = int(round(HC - HW_STUMP)), int(round(HC + HW_STUMP))
WD = ('#D6A26E', '#C8905E', '#BA8252', '#A46E42', '#8B5834')
def wood_c(u):
    if u < 0.18: return WD[0]
    if u < 0.36: return WD[1]
    if u > 0.84: return WD[4]
    if u > 0.68: return WD[3]
    return WD[2]
stump_mask = [[False] * W for _ in range(H)]
for y in range(STOP, SBOT):
    for x in range(XL, XR + 1):
        stump_mask[y][x] = True
        dot(x, y, wood_c((x - XL) / max(1, XR - XL)))
# 树桩顶面。
for y in range(STOP - 2, STOP + 3):
    for x in range(XL - 2, XR + 3):
        e = ((x - HC) / (HW_STUMP + 0.2)) ** 2 + ((y - STOP) / 2.2) ** 2
        if e <= 1:
            stump_mask[y][x] = True
            dot(x, y, '#E8C692' if e < 0.55 else '#D4AC76')
# 底部小树根。
for sgn in (-1, 1):
    bx = XR if sgn > 0 else XL
    for k in (1, 2):
        x = bx + sgn * k
        for y in range(SBOT - (3 - k), SBOT):
            stump_mask[y][x] = True
            dot(x, y, WD[1] if sgn < 0 else WD[4])
# 树桩外轮廓。
for y in range(STOP - 3, SBOT + 1):
    for x in range(XL - 3, XR + 4):
        if 0 <= x < W and 0 <= y < H and not stump_mask[y][x]:
            if any(0 <= x + dx < W and 0 <= y + dy < H and stump_mask[y + dy][x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dot(x, y, '#4A2A16')
# 树洞。
HY, HRX, HRY = 74, 8.4, 7.0
for y in range(66, SBOT):
    for x in range(XL + 1, XR):
        e = ((x - HC) / HRX) ** 2 + ((y - HY) / HRY) ** 2
        if e <= 1: dot(x, y, '#3A2316' if e > 0.78 else '#261710')
        elif e <= 1.22 and y < HY: dot(x, y, '#825230')
# 洞里的奶白小靠枕。
PILLOW = ['.WW..', 'WPPW.', 'WPPPW', '.SSW.']
PPAL = {'W': '#FAF0E0', 'P': '#EFE0C8', 'S': '#D8C4A6'}
for r, row in enumerate(PILLOW):
    for c, ch in enumerate(row):
        if ch != '.': dot(HC - 7 + c, SBOT - 9 + r, PPAL[ch])
# 留一份空树洞的底图，方便程序直接叠加动画。
hollow_clean = img.crop((HC - 8, 66, HC + 8, SBOT)).copy()
# 洞里的狐狸。
fox = Image.open('fox.png').convert('RGBA').resize((16, 16), Image.NEAREST)
for y in range(16):
    for x in range(16):
        p = fox.getpixel((x, y))
        X, Y = HC - 8 + x, 66 + y
        if p[3] > 128: dot(X, Y, p[:3])
# 树桩顶上的松蔓。
gmask = [[False] * W for _ in range(H)]
for x in range(XL - 1, XR + 2):
    u = (x - XL) / max(1, XR - XL)
    curve = 1 if abs(x - HC) <= 5 else 0
    y0 = STOP + curve
    thick = 2 if (x % 3 == 0) else 3
    if x <= XL + 1 or x >= XR - 1:
        thick = 4 if x in (XL, XR) else 3
    for dy in range(thick):
        y = y0 + dy
        gmask[y][x] = True
        if u < 0.35:
            c = '#788E5E' if dy == 0 else ('#5E7448' if dy < thick - 1 else '#465836')
        elif u < 0.72:
            c = '#667C50' if dy == 0 else ('#4F643D' if dy < thick - 1 else '#3C4E2E')
        else:
            c = '#526840' if dy == 0 else ('#405232' if dy < thick - 1 else '#303F26')
        dot(x, y, c)
    if XL <= x <= XR and y0 + thick < 66:
        dot(x, y0 + thick, '#7A4C2C')
for y in range(STOP, STOP + 6):
    for x in range(XL - 2, XR + 3):
        if 0 <= x < W and 0 <= y < H and not gmask[y][x]:
            if any(0 <= x + dx < W and 0 <= y + dy < H and gmask[y + dy][x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                if y >= STOP + 1 and (x < XL or x > XR or y == STOP + 1):
                    dot(x, y, '#4A2A16')
# 松蔓上的小灯和霜点。
for (x, y) in ((XL + 1, STOP + 2), (HC - 4, STOP + 2), (HC, STOP + 2), (HC + 4, STOP + 2), (XR - 1, STOP + 2)):
    dot(x, y, '#FFE89E')
for (x, y) in ((XL + 3, STOP + 1), (HC - 2, STOP + 1), (HC + 2, STOP + 1), (XR - 2, STOP + 2)):
    dot(x, y, '#F8EFE0')
# 左右小树枝和挂饰。
def twig(pts, leaves):
    for (x, y) in pts: dot(x, y, '#C8905E'); dot(x, y + 1, '#7A4C2C')
    for (x, y) in leaves: dot(x, y, '#6C8454'); dot(x + 1, y, '#485C38'); dot(x, y + 1, '#485C38')
# 右枝和圣诞小袜。
twig([(XR + 1, 68), (XR + 2, 67), (XR + 3, 66), (XR + 4, 66)], [(XR + 4, 65), (XR + 5, 67)])
SOCK = ['WW', 'Rr', 'Rr', 'RRW']
SPAL = {'W': '#F8EFE0', 'R': '#C8484C', 'r': '#9E3238'}
for r, row in enumerate(SOCK):
    for c, ch in enumerate(row):
        dot(XR + 2 + c, 69 + r, SPAL[ch])
dot(XR + 2, 68, '#4A2A16')
# 左枝和小金球。
twig([(XL - 1, 70), (XL - 2, 69), (XL - 3, 68), (XL - 4, 68)], [(XL - 6, 67), (XL - 4, 66)])
dot(XL - 3, 70, '#4A2A16')
for (dx, dy, c) in (
    (0, 0, '#FFF2AE'), (1, 0, '#ECC052'),
    (0, 1, '#ECC052'), (1, 1, '#C49230'),
):
    dot(XL - 3 + dx, 71 + dy, c)
# 树根旁边的发光蘑菇。
MUSH_BIG = [
    '..OO..',
    '.OYYO.',
    'OYGGYO',
    'OGLLGO',
    '.OSSO.',
    '..SS..',
]
MUSH_SMALL = [
    '.YY.',
    'YGGY',
    'OLLO',
    '.SS.',
]
MPAL = {'O': '#5A3822', 'Y': '#F6CC5E', 'G': '#FFEA96', 'L': '#FFF9D6', 'S': '#F4E4C8'}
for r, row in enumerate(MUSH_BIG):
    for c, ch in enumerate(row):
        if ch != '.': dot(XR + 1 + c, SBOT - 6 + r, MPAL[ch])
for r, row in enumerate(MUSH_SMALL):
    for c, ch in enumerate(row):
        if ch != '.': dot(XR + 6 + c, SBOT - 4 + r, MPAL[ch])
for r, row in enumerate(MUSH_SMALL):
    for c, ch in enumerate(row):
        if ch != '.': dot(XL - 5 + c, SBOT - 4 + r, MPAL[ch])
# 根部苔藓。
for (x, y, c) in (
    (XR, SBOT - 1, '#5A7044'), (XR + 1, SBOT - 1, '#6C8454'), (XR + 2, SBOT - 1, '#485C38'),
    (XR + 5, SBOT - 1, '#5A7044'), (XR + 6, SBOT - 1, '#485C38'),
    (XL - 1, SBOT - 1, '#6C8454'), (XL - 2, SBOT - 1, '#5A7044'), (XL - 5, SBOT - 1, '#485C38'),
):
    dot(x, y, c)
rect(XL - 5, SBOT, XR + 10, SBOT + 1, '#4A2A16')

# 地面阴影。
shade(52, 62, 80, 64, 0.72)
shade(94, 63, 109, 65, 0.72); shade(84, 63, 116, 64, 0.82)
shade(7, 81, 44, 83, 0.72)

# 整体暖光，主要来自蘑菇，圣诞树，姜饼屋和雪窗。
import os
AMB = (0.76, 0.69, 0.62)
SRC = [((37, 77), 44, 0.88), ((10, 78), 28, 0.52), ((101, 36), 46, 0.56), ((60, 38), 32, 0.46), ((23, 26), 46, 0.36), ((60, 62), 68, 0.22)]
def apply_light(im):
    src_px = im.copy().load()
    dst_px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b = src_px[x, y]
            lift = 0; warm = 0
            for (sx, sy), R, s in SRC:
                d = ((x - sx) ** 2 + ((y - sy) * 1.12) ** 2) ** .5
                k = max(0, 1 - d / R) ** 1.25 * s
                lift += k; warm += k
            lift = min(1, lift); warm = min(1, warm)
            r = r + (255 - r) * warm * 0.16; g = g + (204 - g) * warm * 0.11
            m = [a + (1 - a) * lift for a in AMB]
            dst_px[x, y] = (min(255, int(r * m[0])), min(255, int(g * m[1])), min(255, int(b * m[2])))

# 导出空树洞原图到素材目录。
clean_img = img.copy()
clean_img.paste(hollow_clean, (HC - 8, 66))
apply_light(clean_img)
os.makedirs('../assets', exist_ok=True)
clean_img.save('../assets/room.png')

apply_light(img)
img.save('room.png')
img.resize((W * 6, H * 6), Image.NEAREST).save('room_preview.png')
print('ok')
