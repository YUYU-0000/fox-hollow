# 互动小道具和礼盒彩蛋定义，黑猫和小蝴蝶按原图外观缩成同像素网格小图。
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

# 小黑猫，内耳，腮红和小鼻子用三种不同色阶区分。
CAT_ROWS = [
    '.A.....A.',
    'AiA...AiA',
    'ABBAAABBA',
    'ABBBBBBBA',
    'ABEBBBEBA',
    'APBBnBBPA',
    '.ABBBBBA.',
    '..AAAAA..',
]

# 小蝴蝶，不加外描边，保留触角，蓝翅高光和下翅粉色点缀。
BUTTERFLY_ROWS = [
    '..A.A..',
    'CD.A.DC',
    'CBBABBC',
    '.BBABB.',
    '.BEAEB.',
]

FEATHER_ROWS = [
    '.dgd.',
    'dlyld',
    'gynyg',
    'dycyd',
    '.dsd.',
    '..s..',
    '.gs..',
    '.s...',
    '.k...',
]

GHOST_ROWS = [
    '.WWW.',
    'WWWWW',
    'WEWEW',
    'WPWPW',
    'WWsWW',
    'W.W.W',
]

APPLE_ROWS = [
    '..tGg',
    '.RtR.',
    'RHRRR',
    'RRRRr',
    'RRrrr',
    '.ddd.',
]

BELL_ROWS = [
    '.R.R.',
    '..r..',
    '.HGD.',
    'HGGGD',
    'GGGGD',
    '..Y..',
]

STAR_ROWS = [
    '..H..',
    '.HYG.',
    'HYYGD',
    '.YYG.',
    '.D.D.',
]

# 空盒抽到的星光闪片特效。
SPARKLES_ROWS = [
    '.Y...',
    'YWY..',
    '.Y.B.',
    '...Y.',
    '..YWY',
]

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
    return PROPS[name]()
