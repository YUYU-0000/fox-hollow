# 房间局部动态贴图与情绪图标定义。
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
    'a': '#CA9C34',
    'A': '#EECA62',
    'c': '#F5DA82',
    'S': '#FBE9AC',
    'C': '#FFF7C4',
    'f': '#E8C89E',
    'h': '#FFD45E',
    # 情绪图标与闪光配色。
    'p': '#F07A8E',
    'P': '#FFA8B8',
    'r': '#D45670',
    'z': '#E8ECFF',
    'Z': '#C2CCF2',
    'e': '#FFE892',
    'E': '#FFF8D4',
    'd': '#E6B84C',
    'R': '#E8544E',
    'H': '#FF8880',
    'D': '#B83230',
    'q': '#F8F8FF',
    'Q': '#D6DCEF',
    'o': '#F4EEE2',
    'O': '#DCD2C0',
    'l': '#B8A896',
    't': '#F8EEE0',
    'T': '#E4D2BA',
    'k': '#FFE47C',
    'K': '#FFF8D6',
    'm': '#F0D078',
    'M': '#FAE8AE',
    'u': '#FFF6BE',
    'U': '#FFFFFF',
    'v': '#FFD166',
    'V': '#FFF0B4',
    'n': '#FFE286',
    'N': '#FFF6C8',
    'j': '#DFB64E',
    'i': '#A8DDF4',
    'I': '#EEFAFF',
    'B': '#7AC2E8',
    'F': '#FFFDF6',
    'L': '#FFEFA8',
}

STEAM_ALPHA = {'w': 140, 's': 85}
LOAD_ALPHA = {'l': 115}
FLASH_ALPHA = {'L': 165, 'e': 95}

STEAM_0 = ('.....', '.....', '..s..', '.....', '..w..', '.....')
STEAM_1 = ('.....', '..s..', '.....', '.w...', '.....', '.....')
STEAM_2 = ('..s..', '.....', '...w.', '.....', '.....', '.....')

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
    'aASAa',
    '.aAa.',
    '.a.a.',
)

GH_LIT = (
    'fC..Cf',
    'fh..hf',
)

# 情绪图标与加载气泡像素图。
FX_HEART = ('P.p', 'ppp', '.r.')
FX_Z = ('zzz', '.z.', 'ZZZ')
FX_EXCLAIM = ('E', 'e', 'e', '.', 'd')
FX_EXCLAIM_RED = ('H', 'R', 'R', '.', 'D')
FX_QUESTION = ('qqq', '..q', '.q.', '...', '.Q.')
FX_DOTS = ('o.o.O',)
FX_TILDE = ('.t.t', 't.T.')
FX_ANGRY = ('R.R', '.H.', 'R.R')
FX_STAR = ('.k.', 'kKk', '.k.')
FX_STAR_GOLD = ('.m.', 'mMm', '.m.')
FX_STAR_PALE = ('.u.', 'uUu', '.u.')
FX_STAR_AMBER = ('.v.', 'vVv', '.v.')
FX_NOTE = ('.Nn', '.n.', 'nn.', 'nj.')
FX_SWEAT = ('.i.', 'iIi', 'iiB', '.B.')

FX_LOADING_0 = ('o....', 'l....')
FX_LOADING_1 = ('..o..', 'O.l..')
FX_LOADING_2 = ('....o', 'O.O.l')
FX_LOADING_3 = ('.....', 'o.o.O')

# 照相机快门像素星芒闪光。
CAM_FLASH_0 = (
    '....e....',
    '....L....',
    '..e.F.e..',
    '...LFL...',
    'eLFFUFLFe',
    '...LFL...',
    '..e.F.e..',
    '....L....',
    '....e....',
)
CAM_FLASH_1 = (
    '.........',
    '.........',
    '....e....',
    '...eLe...',
    '..eLFLe..',
    '...eLe...',
    '....e....',
    '.........',
    '.........',
)

# 四个圣诞礼盒规格与配色。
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


# 开帘前景遮罩贴图生成函数。
def make_curtain_open_mask():
    from room import curtain_open_w
    cx, cy, cw, ch = 3, 3, 44, 45
    im = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    px = im.load()

    def fill(x0, y0, w, h):
        for dy in range(h):
            for dx in range(w):
                px[x0 - cx + dx, y0 - cy + dy] = (255, 255, 255, 255)

    for x in range(3, 47):
        fill(x, 4, 1, 2)
        if x % 3:
            fill(x, 3, 1, 1)
        if x % 6 == 3 or x % 5 == 1:
            fill(x, 6, 1, 1)
    for y in range(6, 46):
        w = curtain_open_w(y)
        fill(5, y, w, 1)
        fill(45 - w, y, w, 1)
    fill(11, 24, 2, 2)
    fill(12, 26, 1, 1)
    fill(36, 24, 2, 2)
    fill(37, 26, 1, 1)
    w_bot = curtain_open_w(45)
    for k in range(0, w_bot, 2):
        fill(5 + k, 46, 1, 2)
        fill(44 - k, 46, 1, 2)
    return im


FX_SPRITES = {
    'steam_0':        STEAM_0,
    'steam_1':        STEAM_1,
    'steam_2':        STEAM_2,
    'spore_0':        SPORE_0,
    'spore_1':        SPORE_1,
    'needle_0':       NEEDLE_0,
    'needle_1':       NEEDLE_1,
    'tree_star0':     TREE_STAR_0,
    'tree_star1':     TREE_STAR_1,
    'gh_lit':         GH_LIT,
    'fx_heart':       FX_HEART,
    'fx_z':           FX_Z,
    'fx_exclaim':     FX_EXCLAIM,
    'fx_exclaim_red': FX_EXCLAIM_RED,
    'fx_question':    FX_QUESTION,
    'fx_dots':        FX_DOTS,
    'fx_tilde':       FX_TILDE,
    'fx_angry':       FX_ANGRY,
    'fx_star':        FX_STAR,
    'fx_star_gold':   FX_STAR_GOLD,
    'fx_star_pale':   FX_STAR_PALE,
    'fx_star_amber':  FX_STAR_AMBER,
    'fx_note':        FX_NOTE,
    'fx_sweat':       FX_SWEAT,
    'fx_loading_0':   FX_LOADING_0,
    'fx_loading_1':   FX_LOADING_1,
    'fx_loading_2':   FX_LOADING_2,
    'fx_loading_3':   FX_LOADING_3,
    'cam_flash_0':    CAM_FLASH_0,
    'cam_flash_1':    CAM_FLASH_1,
}

LID_KEYS = tuple(f'gift_lid{bi}_{bt}' for bi in range(len(GIFT_BOXES)) for bt in range(3))
ALL_FX_KEYS = tuple(FX_SPRITES) + LID_KEYS + ('curtain_open_mask',)

PREVIEW_GROUPS = (
    ('热可可烟', ('steam_0', 'steam_1', 'steam_2')),
    ('蘑菇孢子', ('spore_0', 'spore_1')),
    ('飘落松针', ('needle_0', 'needle_1')),
    ('树顶星光', ('tree_star0', 'tree_star1')),
    ('姜饼屋窗', ('gh_lit',)),
    ('快门闪光', ('cam_flash_0', 'cam_flash_1')),
    ('脑袋加载', ('fx_loading_0', 'fx_loading_1', 'fx_loading_2', 'fx_loading_3')),
    ('情绪图标', ('fx_heart', 'fx_z', 'fx_exclaim', 'fx_question', 'fx_star_gold', 'fx_sweat')),
    ('红盒翻盖', ('gift_lid0_0', 'gift_lid0_1', 'gift_lid0_2')),
)


def get_fx(name):
    if name == 'curtain_open_mask':
        return make_curtain_open_mask()
    if name.startswith('gift_lid'):
        bi, bt = name[len('gift_lid'):].split('_')
        return make_gift_lid(GIFT_BOXES[int(bi)], int(bt))
    am = STEAM_ALPHA if name.startswith('steam_') else (LOAD_ALPHA if name.startswith('fx_loading_') else (FLASH_ALPHA if name.startswith('cam_flash_') else None))
    return rows_to_rgba(FX_SPRITES[name], FX_PAL, am)


if __name__ == '__main__':
    from export import export_fx
    export_fx()
    print('ok')
