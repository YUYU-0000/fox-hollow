# 房间里的局部动态小贴图定义，后面加新特效直接加在这里。
from palette import rows_to_rgba

FX_PAL = {
    'W': '#FFF8E8',
    'w': '#EDE2D2',
    's': '#D8CAB6',
    'b': '#D8ECFA',
    'Y': '#FFF4B8',
    'y': '#E8C46A',
    'g': '#3C6E42',
    'G': '#568652',
    'R': '#B84C42',
    'r': '#8C342E',
    'K': '#ECCB72',
    'E': '#4C7046',
    'e': '#345032',
    'B': '#5478A4',
    'u': '#3A587C',
    'C': '#F4E8D4',
    'c': '#CBBCA4',
    'D': '#3A2316',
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

# 四个圣诞礼盒开盖状态。
GIFT_OPEN_0 = [
    'K......K',
    'RDDDDDDR',
    'RRRRKRRR',
    'RRRRKRRR',
    'KKKKKKKK',
    'RRRRKRRR',
    'rrrrKrrr',
]
GIFT_OPEN_1 = [
    'C....C',
    'EDDDDE',
    'EECCEE',
    'CCCCCC',
    'eeCCee',
]
GIFT_OPEN_2 = [
    'C.....C',
    'BDDDDDB',
    'BBBCCBB',
    'CCCCCCC',
    'BBBCCBB',
    'uuuCCuu',
]
GIFT_OPEN_3 = [
    'R....R',
    'CDDDDC',
    'CCRRCC',
    'CCRRCC',
    'RRRRRR',
    'CCRRCC',
    'CCRRCC',
    'ccRRcc',
]

FX_SPRITES = {
    'steam_0':     STEAM_0,
    'steam_1':     STEAM_1,
    'steam_2':     STEAM_2,
    'globe_0':     GLOBE_0,
    'globe_1':     GLOBE_1,
    'globe_2':     GLOBE_2,
    'spore_0':     SPORE_0,
    'spore_1':     SPORE_1,
    'needle_0':    NEEDLE_0,
    'needle_1':    NEEDLE_1,
    'jar_glow_0':  JAR_0,
    'jar_glow_1':  JAR_1,
    'gift_open_0': GIFT_OPEN_0,
    'gift_open_1': GIFT_OPEN_1,
    'gift_open_2': GIFT_OPEN_2,
    'gift_open_3': GIFT_OPEN_3,
}

PREVIEW_GROUPS = [
    ('热可可烟', ['steam_0', 'steam_1', 'steam_2']),
    ('雪球飞雪', ['globe_0', 'globe_1', 'globe_2']),
    ('蘑菇孢子', ['spore_0', 'spore_1']),
    ('飘落松针', ['needle_0', 'needle_1']),
    ('星光瓶',   ['jar_glow_0', 'jar_glow_1']),
    ('礼盒开盖', ['gift_open_0', 'gift_open_1', 'gift_open_2', 'gift_open_3']),
]


def get_fx(name):
    am = STEAM_ALPHA if name.startswith('steam_') else None
    return rows_to_rgba(FX_SPRITES[name], FX_PAL, am)


if __name__ == '__main__':
    from export import export_fx
    export_fx()
    print('ok')
