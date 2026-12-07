# 房间里的局部动态小贴图定义，后面加新特效直接加在这里。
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
}

STEAM_ALPHA = {'w': 140, 's': 85}

# 热可可轻烟。
STEAM_0 = ['.....', '.....', '..s..', '.....', '..w..', '.....']
STEAM_1 = ['.....', '..s..', '.....', '.w...', '.....', '.....']
STEAM_2 = ['..s..', '.....', '...w.', '.....', '.....', '.....']

# 水晶球雪花。
GLOBE_0 = ['.W.b.', 'b...W', '..b..', 'W...b', '.b.W.']
GLOBE_1 = ['..b..', '.W.b.', 'b...W', '.b.W.', '..W..']
GLOBE_2 = ['b...W', '..W..', '.b.W.', '..b..', 'W..b.']

# 蘑菇孢子。
SPORE_0 = ['.y.', 'yYy', '.y.']
SPORE_1 = ['...', '.Y.', '...']

# 松针。
NEEDLE_0 = ['Ggg.', '.gGg', '....']
NEEDLE_1 = ['.gG.', 'ggGg', '..g.']

# 星光瓶微光。
JAR_0 = ['.Y..', '..y.', 'y..W', '.W..', '..Y.']
JAR_1 = ['..y.', '.W..', '..Y.', 'Y..y', '.y..']

# 四个圣诞礼盒规格，用来生成三拍侧翻盒盖。
GIFT_BOXES = (
    {'x': 84,  'y': 56, 'w': 8, 'h': 7, 'side': -1, 'body': '#B84C42', 'shade': '#86322C', 'ribbon': '#ECCB72'},
    {'x': 91,  'y': 59, 'w': 6, 'h': 4, 'side':  1, 'body': '#4C7046', 'shade': '#345032', 'ribbon': '#F4E8D4'},
    {'x': 104, 'y': 58, 'w': 7, 'h': 5, 'side': -1, 'body': '#5478A4', 'shade': '#3A587C', 'ribbon': '#F4E8D4'},
    {'x': 110, 'y': 55, 'w': 6, 'h': 8, 'side':  1, 'body': '#F4E8D4', 'shade': '#C4B6A0', 'ribbon': '#B84C42'},
)


# 生成礼盒三拍翻盖贴图，绘制偏移为盒顶左上减二减三。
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

    # 盒口暗缝正好贴在盒顶。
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
    'jar_glow_0': JAR_0,
    'jar_glow_1': JAR_1,
}

LID_KEYS = tuple(f'gift_lid{bi}_{bt}' for bi in range(len(GIFT_BOXES)) for bt in range(3))
ALL_FX_KEYS = tuple(FX_SPRITES) + LID_KEYS

PREVIEW_GROUPS = [
    ('热可可烟', ['steam_0', 'steam_1', 'steam_2']),
    ('雪球飞雪', ['globe_0', 'globe_1', 'globe_2']),
    ('蘑菇孢子', ['spore_0', 'spore_1']),
    ('飘落松针', ['needle_0', 'needle_1']),
    ('星光瓶',   ['jar_glow_0', 'jar_glow_1']),
    ('红盒翻盖', ['gift_lid0_0', 'gift_lid0_1', 'gift_lid0_2']),
    ('白盒翻盖', ['gift_lid3_0', 'gift_lid3_1', 'gift_lid3_2']),
]


def get_fx(name):
    if name.startswith('gift_lid'):
        rest = name[len('gift_lid'):]
        bi, bt = rest.split('_')
        return make_gift_lid(GIFT_BOXES[int(bi)], int(bt))
    am = STEAM_ALPHA if name.startswith('steam_') else None
    return rows_to_rgba(FX_SPRITES[name], FX_PAL, am)


if __name__ == '__main__':
    from export import export_fx
    export_fx()
    print('ok')
