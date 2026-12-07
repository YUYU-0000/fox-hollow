# 公共路径，调色板和像素绘图工具。
from PIL import Image, ImageFont
import os

ART_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(ART_DIR, '..', 'assets')
PREV_DIR = os.path.join(ART_DIR, 'preview')

GW, GH = 16, 16
HW, HH = 16, 18

# 狐狸主配色。
FOX_PAL = {
    'O': '#5A2A12',
    'F': '#F08A3A',
    'f': '#C86824',
    'W': '#FFF1DC',
    'E': '#1C1C28',
    'P': '#F49AA0',
    'p': '#F7C0B8',
    'C': '#F28478',
    'H': '#EA6E7E',
    'B': '#3D6FB5',
    'b': '#2C528A',
}


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def load_font(size):
    paths = (
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simhei.ttf',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# 自动补一圈深棕外描边。
def outline(g):
    out = [r[:] for r in g]
    h, w = len(g), len(g[0])
    for y in range(h):
        for x in range(w):
            if g[y][x] != '.':
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and g[y + dy][x + dx] not in '.O'
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = 'O'
    return out


# 画眼睛和对应情绪颜色的腮红。
def put_eye(g, x, y, kind, blush=None):
    if kind == 'open':
        g[y][x] = 'W'
        g[y][x + 1] = 'E'
        g[y + 1][x] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'happy':
        g[y + 1][x - 1] = 'E'
        g[y][x] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'drowsy':
        g[y][x] = 'W'
        g[y + 1][x] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'vdot':
        g[y][x + 1] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'shut':
        g[y + 1][x] = 'E'
        g[y + 1][x + 1] = 'E'
    elif kind == 'shock':
        g[y - 1][x + 1] = 'E'
        g[y][x] = 'E'
        g[y + 1][x + 1] = 'E'
    if blush and y + 2 < len(g) and x - 2 >= 0:
        if g[y + 2][x - 2] == 'P':
            g[y + 2][x - 2] = blush
        if g[y + 2][x - 1] == 'W':
            g[y + 2][x - 1] = blush


# 把字符画转成带描边和表情的网格。
def draw_grid(rows, eye=None, eyes='open', size=(GW, GH), align_bottom=True, lift=0, blush=None):
    w, h = size
    g = [list(r.ljust(w, '.')) for r in rows] + [list('.' * w) for _ in range(h - len(rows))]
    g = outline(g)
    if eye:
        put_eye(g, eye[0], eye[1], eyes, blush)
    if align_bottom:
        while all(c == '.' for c in g[-1]):
            g = [['.'] * w] + g[:-1]
            if not any(c != '.' for row in g for c in row):
                break
        if lift:
            g = g[lift:] + [['.'] * w for _ in range(lift)]
    return g


# 字符网格转透明贴图。
def grid_to_image(g, pal=FOX_PAL, alpha_map=None):
    im = Image.new('RGBA', (len(g[0]), len(g)), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch != '.':
                al = alpha_map.get(ch, 255) if alpha_map else 255
                px[x, y] = hx(pal[ch]) + (al,)
    return im


def rows_to_rgba(rows, pal, alpha_map=None):
    return grid_to_image([list(r) for r in rows], pal, alpha_map)


# 只取橙毛上沿轮廓作为反光遮罩，不压到眼睛，腮红和蓝围巾。
def rim_image(g):
    h, w = len(g), len(g[0])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        for x in range(w):
            if g[y][x] not in ('F', 'f'):
                continue
            top_edge = y == 0 or g[y - 1][x] in '.O'
            back_edge = x == 0 or (g[y][x - 1] in '.O' and (y == 0 or g[y - 1][x - 1] in '.O'))
            if top_edge or back_edge:
                px[x, y] = (255, 255, 255, 255)
    return im
