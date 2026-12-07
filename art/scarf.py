# 围巾系统模块，统一管理四种围巾配色，贴图生成，狐狸换色和每日随机刷新。
import random
from palette import FOX_PAL, hx, rows_to_rgba

DEFAULT_STUMP_SCARF = 'plum'
DEFAULT_FOX_SCARF = 'blue'
SCARF_ORDER = ('plum', 'oat', 'red', 'blue')
SCARF_POS = (16, 77)

# 树洞底部的左垂流苏针织围巾像素模板。
SCARF_ROWS = (
    '....lCLLLLCL...',
    '..LLgBggggBgL..',
    '..LLLdddddcgg..',
    '..CCCddddddd...',
    '..gBg..........',
    '..f.f..........',
)

# 四种围巾配色，分别包含树洞围巾八色和狐狸脖颈围巾两色。
SCARF_STYLES = {
    'plum': {
        'name': '梅子紫',
        'moods': ('cozy', 'calm', 'sleepy'),
        'stump': {
            'L': '#A6566A', 'l': '#94485C', 'g': '#783648', 'd': '#522230',
            'C': '#F2E2C8', 'c': '#CBB69C', 'B': '#E2B466', 'f': '#EFE0C6',
        },
        'fox': ('#A65268', '#6E2E42'),
    },
    'oat': {
        'name': '暖燕麦',
        'moods': ('cozy', 'gentle', 'warm'),
        'stump': {
            'L': '#EADAC0', 'l': '#DECAA8', 'g': '#C2A884', 'd': '#967B5A',
            'C': '#C24E44', 'c': '#9E3A34', 'B': '#E0B45E', 'f': '#F2E4CC',
        },
        'fox': ('#DEC49A', '#B84A40'),
    },
    'red': {
        'name': '圣诞红',
        'moods': ('happy', 'playful', 'festive'),
        'stump': {
            'L': '#CC584E', 'l': '#BC4C42', 'g': '#9E3832', 'd': '#722420',
            'C': '#F4E4C8', 'c': '#CBB89A', 'B': '#E4BC66', 'f': '#EFE0C6',
        },
        'fox': ('#BE443E', '#822826'),
    },
    'blue': {
        'name': '雾蓝灰',
        'moods': ('quiet', 'snowy', 'curious'),
        'stump': {
            'L': '#90A8C0', 'l': '#8098B2', 'g': '#627B96', 'd': '#445870',
            'C': '#F2E4CC', 'c': '#C8B89E', 'B': '#CA844A', 'f': '#EFE0C6',
        },
        'fox': ('#6E8EAD', '#4A6684'),
    },
}

BASE_FOX_MAIN = hx(FOX_PAL['B'])
BASE_FOX_SHADE = hx(FOX_PAL['b'])


# 把树洞围巾直接画到房间画布上。
def draw_stump_scarf(cv, key=DEFAULT_STUMP_SCARF):
    pal = SCARF_STYLES[key]['stump']
    x0, y0 = SCARF_POS
    for r, row in enumerate(SCARF_ROWS):
        for c, ch in enumerate(row):
            if ch != '.':
                cv.dot(x0 + c, y0 + r, pal[ch])


# 导出单条树洞围巾透明贴图，供互动换围巾时叠加使用。
def get_stump_scarf(key=DEFAULT_STUMP_SCARF):
    return rows_to_rgba(SCARF_ROWS, SCARF_STYLES[key]['stump'])


# 把狐狸原图上的围巾两色替换成指定配色，不改变其他部位。
def recolor_fox_scarf(im, key):
    if key is None or key not in SCARF_STYLES:
        return im
    m_col, s_col = (hx(c) for c in SCARF_STYLES[key]['fox'])
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            rgb = (r, g, b)
            if rgb == BASE_FOX_MAIN:
                px[x, y] = m_col + (a,)
            elif rgb == BASE_FOX_SHADE:
                px[x, y] = s_col + (a,)
    return out


# 按日期随机刷新当天狐狸围巾和树洞围巾，保证两条颜色不同。
def daily_scarf_pair(day_seed):
    rng = random.Random(day_seed)
    fox_key = rng.choice(SCARF_ORDER)
    others = [k for k in SCARF_ORDER if k != fox_key]
    stump_key = rng.choice(others)
    return fox_key, stump_key


# 按心情选出一条想换的围巾颜色，避开当前已经戴着的配色。
def pick_mood_scarf(mood, current_key, seed=None):
    rng = random.Random(seed)
    cands = [k for k in SCARF_ORDER if k != current_key and mood in SCARF_STYLES[k]['moods']]
    if not cands:
        cands = [k for k in SCARF_ORDER if k != current_key]
    return rng.choice(cands)
