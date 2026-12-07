# 房间局部动态小贴图和礼盒规格定义。
from PIL import Image
from palette import hx, rows_to_rgba

FX_PAL = {
    'W': '#FFF8E8',
    'w': '#EDE2D2',
    's': '#D8CAB6',
    'b': '#D8ECFA',
    'Y': '#FFF4B8',
    'y': '#E8C46A',
    'g': '#3C6E42',
    'G': '#568652',
    'a': '#E2B43C',
    'A': '#FFE278',
    'c': '#FFE88C',
    'C': '#FFF7C4',
    'f': '#E8C89E',
    'h': '#FFD45E',
}

STEAM_ALPHA = {'w': 140, 's': 85}

STEAM_0 = ('.....', '.....', '..s..', '.....', '..w..', '.....')
STEAM_1 = ('.....', '..s..', '.....', '.w...', '.....', '.....')
STEAM_2 = ('..s..', '.....', '...w.', '.....', '.....', '.....')

GLOBE_0 = ('.W.b.', 'b...W', '..b..', 'W...b', '.b.W.')
GLOBE_1 = ('..b..', '.W.b.', 'b...W', '.b.W.', '..W..')
GLOBE_2 = ('b...W', '..W..', '.b.W.', '..b..', 'W..b.')

SPORE_0 = ('.y.', 'yYy', '.y.')
SPORE_1 = ('...', '.Y.', '...')

NEEDLE_0 = ('Ggg.', '.gGg', '....')
NEEDLE_1 = ('.gG.', 'ggGg', '..g.')

TREE_STAR_0 = (
    '..a..',
    '.aAa.',
    'aAcAa',
    '.aAa.',
    '.a.a.',
)

TREE_STAR_1 = (
    '..a..',
    '.aAa.',
    'aACAa',
    '.aAa.',
    '.a.a.',
)

GH_LIT = (
    'fC..Cf',
    'fh..hf',
)

# 四个圣诞礼盒的位置，尺寸和配色。
GIFT_BOXES = (
    {'x': 84,  'y': 56, 'w': 8, 'h': 7, 'side': -1, 'body': '#B84C42', 'shade': '#86322C', 'ribbon': '#ECCB72'},
    {'x': 91,  'y': 59, 'w': 6, 'h': 4, 'side':  1, 'body': '#4C7046', 'shade': '#345032', 'ribbon': '#F4E8D4'},
    {'x': 104, 'y': 58, 'w': 7, 'h': 5, 'side': -1, 'body': '#5478A4', 'shade': '#3A587C', 'ribbon': '#F4E8D4'},
    {'x': 110, 'y': 55, 'w': 6, 'h': 8, 'side':  1, 'body': '#F4E8D4', 'shade': '#C4B6A0', 'ribbon': '#B84C42'},
)


# 礼盒三拍翻盖贴图生成函数。
def make_gift_lid(box, beat):
    w, h, side = box['w'], box['h'], box['side']
    im = Image.new('RGBA', (w + 4, h + 3), (0, 0, 0, 0))
    px = im.load()
    ox, oy = 2, 3
    c_dark = hx('#2A1614') + (255,)
    c_body = hx(box['body']) + (255,)
    c_shade = hx(box['shade']) + (255,)
    c_rib = hx(box['ribbon']) + (255,)

    def rect(x, y, rw, rh, col):
        for dy in range(rh):
            for dx in range(rw):
                px[x + dx, y + dy] = col

    rect(ox, oy, w, 1, c_dark)
    if beat == 0:
        rect(ox, oy - 1, w, 1, c_body)
        rect(ox + w // 2, oy - 1, 1, 1, c_rib)
    elif beat == 1:
        hx0 = ox + w - 2 if side > 0 else ox - 1
        rect(hx0, oy - 3, 3, 2, c_body)
        rect(hx0 + (2 if side > 0 else 0), oy - 2, 1, 2, c_shade)
        rect(hx0 + 1, oy - 3, 1, 2, c_rib)
    else:
        lid_h = min(h, 5)
        lx = ox + w if side > 0 else ox - 2
        ly = oy + h - lid_h
        rect(lx, ly, 1, lid_h, c_body)
        rect(lx + 1, ly, 1, lid_h, c_shade)
        rect(lx, ly + lid_h // 2, 1, 1, c_rib)
    return im


FX_SPRITES = {
    'steam_0':    STEAM_0,
    'steam_1':    STEAM_1,
    'steam_2':    STEAM_2,
    'globe_0':    GLOBE_0,
    'globe_1':    GLOBE_1,
    'globe_2':    GLOBE_2,
    'spore_0':    SPORE_0,
    'spore_1':    SPORE_1,
    'needle_0':   NEEDLE_0,
    'needle_1':   NEEDLE_1,
    'tree_star0': TREE_STAR_0,
    'tree_star1': TREE_STAR_1,
    'gh_lit':     GH_LIT,
}

LID_KEYS = tuple(f'gift_lid{bi}_{bt}' for bi in range(len(GIFT_BOXES)) for bt in range(3))
ALL_FX_KEYS = tuple(FX_SPRITES) + LID_KEYS

PREVIEW_GROUPS = (
    ('热可可烟', ('steam_0', 'steam_1', 'steam_2')),
    ('雪球飞雪', ('globe_0', 'globe_1', 'globe_2')),
    ('蘑菇孢子', ('spore_0', 'spore_1')),
    ('飘落松针', ('needle_0', 'needle_1')),
    ('树顶星光', ('tree_star0', 'tree_star1')),
    ('姜饼屋窗', ('gh_lit',)),
    ('红盒翻盖', ('gift_lid0_0', 'gift_lid0_1', 'gift_lid0_2')),
    ('白盒翻盖', ('gift_lid3_0', 'gift_lid3_1', 'gift_lid3_2')),
)


def get_fx(name):
    if name.startswith('gift_lid'):
        bi, bt = name[len('gift_lid'):].split('_')
        return make_gift_lid(GIFT_BOXES[int(bi)], int(bt))
    am = STEAM_ALPHA if name.startswith('steam_') else None
    return rows_to_rgba(FX_SPRITES[name], FX_PAL, am)


if __name__ == '__main__':
    from export import export_fx
    export_fx()
    print('ok')
