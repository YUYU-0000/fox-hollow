# 公共路径，画布尺寸，狐狸调色板和像素绘制工具。
from PIL import Image, ImageFont
import os

ART_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(ART_DIR, '..', 'assets')
PREV_DIR = os.path.join(ART_DIR, 'preview')

ROOM_W, ROOM_H = 120, 90
GW, GH = 16, 16
HW, HH = 16, 18

# 狐狸调色板。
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
    'T': '#7AC8F4',
    't': '#DFF6FF',
    'k': '#F8D48C',
    'K': '#D88E42',
    'd': '#5A2A12',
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


# 外描边工具。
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


# 眼睛和腮红绘制工具。
def put_eye(g, x, y, kind, blush=None):
    h, w = len(g), len(g[0])

    def set_px(cx, cy, ch):
        if 0 <= cy < h and 0 <= cx < w:
            g[cy][cx] = ch

    if kind == 'open':
        set_px(x, y, 'W')
        set_px(x + 1, y, 'E')
        set_px(x, y + 1, 'E')
        set_px(x + 1, y + 1, 'E')
    elif kind == 'happy':
        set_px(x - 1, y + 1, 'E')
        set_px(x, y, 'E')
        set_px(x + 1, y + 1, 'E')
    elif kind == 'drowsy':
        set_px(x, y, 'W')
        set_px(x, y + 1, 'E')
        set_px(x + 1, y + 1, 'E')
    elif kind == 'vdot':
        set_px(x + 1, y, 'E')
        set_px(x + 1, y + 1, 'E')
    elif kind == 'shut':
        set_px(x, y + 1, 'E')
        set_px(x + 1, y + 1, 'E')
    elif kind == 'shock':
        set_px(x, y - 1, 'E')
        set_px(x - 1, y, 'E')
        set_px(x, y + 1, 'E')

    if blush and 0 <= y + 2 < h:
        if 0 <= x - 2 < w and g[y + 2][x - 2] == 'P':
            g[y + 2][x - 2] = blush
        if 0 <= x - 1 < w and g[y + 2][x - 1] == 'W':
            g[y + 2][x - 1] = blush


# 字符网格生成工具。
def draw_grid(rows, eye=None, eyes='open', size=(GW, GH), align_bottom=True, lift=0, blush=None, extras=None):
    w, h = size
    g = [list(r.ljust(w, '.')) for r in rows] + [list('.' * w) for _ in range(h - len(rows))]
    g = outline(g)
    if eye:
        put_eye(g, eye[0], eye[1], eyes, blush)
    if extras:
        for cx, cy, ch in extras:
            if 0 <= cy < h and 0 <= cx < w:
                g[cy][cx] = ch
    if align_bottom:
        while all(c == '.' for c in g[-1]):
            g = [['.'] * w] + g[:-1]
            if not any(c != '.' for row in g for c in row):
                break
        if lift:
            g = g[lift:] + [['.'] * w for _ in range(lift)]
    return g


# 网格转透明贴图工具。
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


# 橙毛上沿受光遮罩生成工具。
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
