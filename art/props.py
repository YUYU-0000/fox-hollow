# 礼盒彩蛋与小幽灵进食贴图定义。
from palette import rows_to_rgba

CAT_PAL = {
    'A': '#14141C',
    'B': '#2E2E3E',
    'i': '#B86E7C',
    'P': '#F8BCC6',
    'n': '#E6687C',
    'E': '#E8C84A',
}

BUTTERFLY_PAL = {
    'A': '#2A1E3A',
    'B': '#7FA8E0',
    'C': '#B9D4F4',
    'D': '#FFF1DC',
    'E': '#F49AA0',
}

FEATHER_PAL = {
    'd': '#1A4E48',
    'g': '#2A7A68',
    'l': '#48B296',
    'y': '#E8BA4A',
    'c': '#46B4DC',
    'n': '#1C2E66',
    's': '#8A5E3A',
    'k': '#D8BA88',
}

GHOST_PAL = {
    'W': '#F6F2FA',
    's': '#D6D0E6',
    'E': '#2A2238',
    'P': '#F29AA8',
    'R': '#EC7E96',
    'm': '#4A3248',
    'c': '#F8D48C',
    'K': '#DC9246',
    'd': '#5A2A12',
    'b': '#8A4A20',
}

APPLE_PAL = {
    't': '#7A4C2A',
    'G': '#68AE54',
    'g': '#46823C',
    'H': '#FFE2D8',
    'R': '#E24448',
    'r': '#B42C34',
    'd': '#841E26',
}

BELL_PAL = {
    'R': '#D8464C',
    'r': '#9E2A30',
    'H': '#FFF4B8',
    'G': '#F2C446',
    'D': '#B8862E',
    'Y': '#FFE888',
}

STAR_PAL = {
    'H': '#FFF8C4',
    'Y': '#F8D258',
    'G': '#E2AE36',
    'D': '#B88424',
}

SPARKLES_PAL = {
    'Y': '#FFE480',
    'W': '#FFFDF0',
    'B': '#C8E0F8',
}

CAT_ROWS = (
    '.A.....A.',
    'AiA...AiA',
    'ABBAAABBA',
    'ABBBBBBBA',
    'ABEBBBEBA',
    'APBBnBBPA',
    '.ABBBBBA.',
    '..AAAAA..',
)

BUTTERFLY_ROWS = (
    '..A.A..',
    'CD.A.DC',
    'CBBABBC',
    '.BBABB.',
    '.BEAEB.',
)

FEATHER_ROWS = (
    '.dgd.',
    'dlyld',
    'gynyg',
    'dycyd',
    '.dsd.',
    '..s..',
    '.gs..',
    '.s...',
    '.k...',
)

GHOST_ROWS = (
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WPWPW',
    'WWsWW',
    'W.W.W',
)

GHOST_EAT_0 = (
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WPmPW',
    'WcdKW',
    'WKKbW',
)

GHOST_EAT_1 = (
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WRWRW',
    'WWcdW',
    'W.KbW',
)

GHOST_EAT_2 = (
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WRmRW',
    'WWcWW',
    'W.W.W',
)

GHOST_EAT_3 = (
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WRWRW',
    'WWsWW',
    'W.W.W',
)

APPLE_ROWS = (
    '..tGg',
    '.RtR.',
    'RHRRR',
    'RRRRr',
    'RRrrr',
    '.ddd.',
)

BELL_ROWS = (
    '.R.R.',
    '..r..',
    '.HGD.',
    'HGGGD',
    'GGGGD',
    '..Y..',
)

STAR_ROWS = (
    '..H..',
    '.HYG.',
    'HYYGD',
    '.YYG.',
    '.D.D.',
)

SPARKLES_ROWS = (
    '.Y...',
    'YWY..',
    '.Y.B.',
    '...Y.',
    '..YWY',
)

# 道具贴图表与分类。
PROPS = {
    'cat':       lambda: rows_to_rgba(CAT_ROWS, CAT_PAL),
    'butterfly': lambda: rows_to_rgba(BUTTERFLY_ROWS, BUTTERFLY_PAL),
    'apple':     lambda: rows_to_rgba(APPLE_ROWS, APPLE_PAL),
    'bell':      lambda: rows_to_rgba(BELL_ROWS, BELL_PAL),
    'star':      lambda: rows_to_rgba(STAR_ROWS, STAR_PAL),
    'feather':   lambda: rows_to_rgba(FEATHER_ROWS, FEATHER_PAL),
    'ghost':     lambda: rows_to_rgba(GHOST_ROWS, GHOST_PAL),
    'sparkles':  lambda: rows_to_rgba(SPARKLES_ROWS, SPARKLES_PAL),
}

GHOST_EAT_SPRITES = {
    'ghost_eat_0': lambda: rows_to_rgba(GHOST_EAT_0, GHOST_PAL),
    'ghost_eat_1': lambda: rows_to_rgba(GHOST_EAT_1, GHOST_PAL),
    'ghost_eat_2': lambda: rows_to_rgba(GHOST_EAT_2, GHOST_PAL),
    'ghost_eat_3': lambda: rows_to_rgba(GHOST_EAT_3, GHOST_PAL),
}

PROP_LABELS = (
    ('cat',       '黑猫头像'),
    ('butterfly', '小蝴蝶'),
    ('apple',     '红苹果'),
    ('bell',      '金铃铛'),
    ('star',      '许愿星'),
    ('feather',   '孔雀羽毛'),
    ('ghost',     '小幽灵'),
    ('sparkles',  '空盒星光'),
)

SELF_LIT_PROPS = ('star', 'sparkles')
FLOAT_PROPS = ('ghost', 'sparkles', 'butterfly')


def get_prop(name):
    if name in GHOST_EAT_SPRITES:
        return GHOST_EAT_SPRITES[name]()
    return PROPS[name]()
