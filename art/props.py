# 互动小道具定义，后面新增礼盒彩蛋直接加在这里。
from palette import rows_to_rgba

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

PROPS = {
    'feather': lambda: rows_to_rgba(FEATHER_ROWS, FEATHER_PAL),
    'ghost':   lambda: rows_to_rgba(GHOST_ROWS, GHOST_PAL),
}

PROP_LABELS = (
    ('feather', '孔雀羽毛'),
    ('ghost', '小幽灵'),
)


def get_prop(name):
    return PROPS[name]()
