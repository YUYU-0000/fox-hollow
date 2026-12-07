# 狐狸全部动作帧定义。
from palette import HW, HH, draw_grid, grid_to_image

# 发呆动作。
IDLE_BASE = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".WF....BBBBB....",
    ".FFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

IDLE_TWITCH = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    "..FF...BBBBB....",
    "..FFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

IDLE_TAIL_OUT = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 走路动作。
WALK_0 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    "..FF...BBBBB....",
    "..FFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "................",
]

WALK_1 = [
    "................",
    "................",
    "........F.F.....",
    "........FFFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

WALK_2 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".W.....BBBBB....",
    ".FFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

WALK_3 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    ".WFF...BBBBB....",
    ".FFFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 团坐动作。
SIT_BASE = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

SIT_BLINK = SIT_BASE

SIT_TILT = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.....",
    "......FBBBB.....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]


# 睡觉动作。
SLEEP_0 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".........F.F....",
    "...FFFF..FFFF...",
    "..FFFFFFBBFFFF..",
    ".WFFfFFFBFFFFF..",
    ".WFFfFFFbPWWWWE.",
    "..FffFFFFWWWW...",
    "...FFFFFFFFF....",
    "................",
    "................",
]

SLEEP_1 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...FFFF..F.F....",
    "..FFFFFF.FFFF...",
    ".FFFFFFFBBFFFF..",
    ".WFFfFFFBFFFFF..",
    ".WFFfFFFbPWWWWE.",
    "..FffFFFFWWWW...",
    "...FFFFFFFFF....",
    "................",
    "................",
]


# 拎起动作。
HELD_0 = [
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    "......FFbBFFF...",
    "......FFFffF....",
    "......FFfFFWW...",
    "......FFFFFFW...",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]

HELD_1 = [
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    ".......FbBFFF...",
    ".......FFffFF...",
    ".......FFfFFWW..",
    ".......FFFFFFW..",
    "........FFFFF...",
    ".........FFF....",
    "................",
    "................",
]

HELD_HUG_1 = [
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    "......FFbBFFF...",
    "......FFFffWW...",
    "......FFfFFWW...",
    "......FFFFFF....",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]

HELD_DROOP_0 = [
    "................",
    "................",
    ".........FFFF...",
    ".......FFFFFFF..",
    "......FFFFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".......bBBBF....",
    "......FFbBFFF...",
    "......FFFffF....",
    "......FFfFFWW...",
    "......FFFFFFW...",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]

HELD_DROOP_1 = [
    "................",
    "................",
    "................",
    ".........FFFF...",
    ".......FFFFFFF..",
    "......FFFFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    ".......BBBBBB...",
    "......FbBBBBF...",
    "......FFbBFFF...",
    "......FFFffF....",
    "......FFfFFWW...",
    "......FFFFFFW...",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]

HELD_DOZE_1 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    ".......BBBBBB...",
    "......FbBBBBF...",
    "......FFbBFFF...",
    "......FFFffF....",
    "......FFfFFWW...",
    "......FFFFFFW...",
    ".......FFFFF....",
    "........FFF.....",
    "................",
    "................",
]


# 拆礼盒动作。
UNBOX_0 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".W.....BBBB.....",
    ".FF...BBBBB.....",
    ".FFF.FbBBBF.....",
    ".FFFFFFbBFF.....",
    "..FFFFFFFFF.....",
    "...FFFWWFFF.....",
    "................",
]

UNBOX_1 = [
    "................",
    "................",
    "........F.F.....",
    "........FFFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    "..FF..FbBBBF....",
    ".WFFFFFFbBFF....",
    ".WFFFFFFFFF.....",
    "....FFFWWFF.....",
    "................",
    "................",
]

UNBOX_2 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    "..W......WWWW...",
    ".WFF....BBBB....",
    ".FFF...BBBBB....",
    ".FFFFFFbBBBF....",
    "..FFFFFFbBFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 伸懒腰动作。
STRETCH_0 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    ".W......FFFFFFF.",
    ".FF.....FPWWWWE.",
    ".FFF.....WWWW...",
    "..FFFF..BBBB....",
    "...FFFFBBBBB....",
    "....FFFBbBBF....",
    "....FFFFbBFF....",
    "....FFFWWFFF....",
    "................",
    "................",
]

STRETCH_1 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    ".W......FFFFFF..",
    ".WF.....FFFFFFF.",
    ".FFF....FPWWWWE.",
    "..FFF....WWWW...",
    "...FFFF.BBBB....",
    "...FFFFBBBBB....",
    "....FFFBbBBF....",
    "....FFFFbBFF....",
    "....FFFWWFFF....",
    "................",
    "................",
]

STRETCH_2 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    "..W......WWWW...",
    ".WFF....BBBB....",
    ".FFF...BBBBB....",
    "..FFFFFbBBBF....",
    "...FFFFFbBFF....",
    "....FFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 嗅闻动作。
SNIFF_0 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".W.....BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

SNIFF_1 = [
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    "..W....BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

SNIFF_2 = [
    "................",
    "................",
    "................",
    "........F..F....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".W.....BBBB.....",
    ".FF...BBBBB.....",
    ".FFF.FbBBBF.....",
    "..FFFFFbBFF.....",
    "...FFFFFFFF.....",
    "....FFFWWFF.....",
    "................",
]


# 前探动作。
REACH_0 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".W....FbBBBF....",
    ".WFF.FFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

REACH_1 = [
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".......BBBBB....",
    ".WF...FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]


# 打盹动作。
DROWSY_0 = SIT_BASE

DROWSY_1 = [
    "................",
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".......BBWWWW...",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

DROWSY_2 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBBB....",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]


# 冷暖动作。
COLD_0 = [
    "................",
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".......BBBBBB...",
    ".....FFBBBBBB...",
    "....FFFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

COLD_1 = [
    "................",
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "......BBBBBB....",
    ".....FBBBBBB....",
    "....FFFbBBBF....",
    "...FFFFfFbBFF...",
    "...FFFFFFFWWF...",
    "....FFFFFFFF....",
    "................",
]

COLD_2 = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    ".W......BBBB....",
    ".WFF...BBBBB....",
    ".FFFF.FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]


# 吃饼干动作。
CHEW_0 = [
    "................",
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    "........BWWWW...",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

CHEW_1 = SIT_BASE

# 捧饼干啃咬动作。
EAT_0 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.kK..",
    ".....FBBBBWkdK..",
    "....FFbBBFWWKK..",
    "...FFFfFbBFF....",
    "...FFFFFFFFF....",
    "....FFFFFFF.....",
    "................",
]

EAT_1 = [
    "................",
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    ".......BWWWW.k..",
    ".....FBBBBWkdK..",
    "....FFbBBFWWK...",
    "...FFFfFbBFF....",
    "...FFFFFFFFF....",
    "....FFFFFFF.....",
    "................",
]

EAT_2 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.....",
    ".....FBBBBWkK...",
    "....FFbBBFWW....",
    "...FFFfFbBFF....",
    "...FFFFFFFFF....",
    "....FFFFFFF.....",
    "................",
]


# 握笔写笔记动作。
WRITE_0 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.P...",
    ".....FBBBBW.k...",
    "....FFbBBFWWK...",
    "...FFFfFbBFFE...",
    "...FFFFFFFFF....",
    "....FFFFFFF.....",
    "................",
]

WRITE_1 = [
    "................",
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    ".......BWWWW....",
    ".....FBBBBW.P...",
    "....FFbBBFWWk...",
    "...FFFfFbBFFKE..",
    "...FFFFFFFFF....",
    "....FFFFFFF.....",
    "................",
]


# 理毛动作。
GROOM_0 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    "......FBBBBB....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFFWWFF...",
    ".....FFFFFFF....",
    "................",
]

GROOM_1 = [
    "................",
    "................",
    "................",
    "........F.F.....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".......BBBB.....",
    "......FBBBB.....",
    ".....FFbBBBF....",
    "....FFFfFbBFF...",
    "....FFFFWWFFF...",
    ".....FFFFFFF....",
    "................",
]


# 开心动作。
HAPPY_0 = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "..W.....BBBB....",
    ".WFF...BBBBB....",
    ".FFFF.FbBBBF....",
    "..FFFFFFbBFF....",
    "...FFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

HAPPY_1 = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".WF....BBBBB....",
    ".FFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

# 惊吓动作。
SHOCK_0 = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    ".W......BBBB....",
    ".WFF...BBBBB....",
    ".FFFF.FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

SHOCK_1 = [
    "................",
    "................",
    "................",
    "........F...F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    "........BBBBB...",
    ".W.....BBBBBB...",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFF.....",
    "................",
    "................",
]

# 放下理毛动作。
SETTLE_0 = [
    "................",
    "................",
    "........F..F....",
    "........FFFF....",
    ".......FFFFFF...",
    ".......FFFFFFF..",
    ".......FPWWWWE..",
    "........WWWW....",
    ".W.....BBBB.....",
    ".WFF..BBBBB.....",
    ".FFFF.bBBBF.....",
    ".FFFFFFbBFF.....",
    "..FFFFFFFFF.....",
    "...FFFWWFFF.....",
    "................",
    "................",
]

SETTLE_1 = [
    "................",
    "................",
    ".........F..F...",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    ".W.....BBBBB....",
    ".WFF..FbBBBF....",
    ".FFFFFFFbBFF....",
    "..FFFFFFFFFF....",
    "....FFFWWFFF....",
    "............O...",
    "................",
]

SETTLE_2 = [
    "................",
    "................",
    "................",
    ".........F.F....",
    ".........FFFF...",
    "........FFFFFF..",
    "........FFFFFFF.",
    "........FPWWWWE.",
    ".........WWWW...",
    "........BBBB....",
    "......FBBBFBF...",
    ".....FFbBBFF....",
    "....FFFfFbBFF...",
    "....FFFFFFWWF...",
    ".....FFFFFFF....",
    "................",
]

# 地面动作表。
POSES = {
    'idle_0':    lambda: draw_grid(IDLE_BASE, (11, 4), 'open'),
    'idle_1':    lambda: draw_grid(IDLE_TWITCH, (11, 4), 'open'),
    'idle_2':    lambda: draw_grid(IDLE_BASE, (11, 4), 'shut'),
    'idle_3':    lambda: draw_grid(IDLE_TAIL_OUT, (11, 4), 'open', blush='P'),

    'walk_0':    lambda: draw_grid(WALK_0, (11, 5), 'open'),
    'walk_1':    lambda: draw_grid(WALK_1, (11, 4), 'open', lift=1, blush='C'),
    'walk_2':    lambda: draw_grid(WALK_2, (11, 4), 'open', lift=1, blush='C'),
    'walk_3':    lambda: draw_grid(WALK_3, (11, 4), 'open'),

    'sit_0':     lambda: draw_grid(SIT_BASE, (11, 5), 'open'),
    'sit_1':     lambda: draw_grid(SIT_BLINK, (11, 5), 'shut', blush='P'),
    'sit_2':     lambda: draw_grid(SIT_TILT, (10, 5), 'vdot', blush='C'),

    'sleep_0':   lambda: draw_grid(SLEEP_0, (11, 9), 'shut'),
    'sleep_1':   lambda: draw_grid(SLEEP_1, (11, 9), 'shut', blush='p'),

    'unbox_0':   lambda: draw_grid(UNBOX_0, (10, 5), 'open'),
    'unbox_1':   lambda: draw_grid(UNBOX_1, (11, 4), 'vdot', lift=2, blush='C'),
    'unbox_2':   lambda: draw_grid(UNBOX_2, (11, 5), 'happy', blush='H'),

    'stretch_0': lambda: draw_grid(STRETCH_0, (11, 5), 'drowsy', blush='p'),
    'stretch_1': lambda: draw_grid(STRETCH_1, (11, 5), 'happy', blush='H'),
    'stretch_2': lambda: draw_grid(STRETCH_2, (11, 4), 'open', blush='P'),

    'sniff_0':   lambda: draw_grid(SNIFF_0, (11, 4), 'open'),
    'sniff_1':   lambda: draw_grid(SNIFF_1, (11, 3), 'open', blush='C'),
    'sniff_2':   lambda: draw_grid(SNIFF_2, (10, 5), 'vdot', blush='C'),

    'reach_0':   lambda: draw_grid(REACH_0, (11, 4), 'open', blush='C'),
    'reach_1':   lambda: draw_grid(REACH_1, (11, 4), 'vdot', lift=1, blush='C'),

    'drowsy_0':  lambda: draw_grid(DROWSY_0, (11, 5), 'drowsy'),
    'drowsy_1':  lambda: draw_grid(DROWSY_1, (11, 6), 'shut', blush='p'),
    'drowsy_2':  lambda: draw_grid(DROWSY_2, (10, 5), 'vdot', blush='P'),

    'cold_0':    lambda: draw_grid(COLD_0, (11, 6), 'drowsy', blush='p'),
    'cold_1':    lambda: draw_grid(COLD_1, (10, 6), 'vdot', blush='p'),
    'cold_2':    lambda: draw_grid(COLD_2, (11, 4), 'happy', blush='H'),

    'chew_0':    lambda: draw_grid(CHEW_0, (11, 6), 'vdot', blush='C'),
    'chew_1':    lambda: draw_grid(CHEW_1, (11, 5), 'happy', blush='H'),

    'eat_0':     lambda: draw_grid(EAT_0, (10, 5), 'open', blush='C'),
    'eat_1':     lambda: draw_grid(EAT_1, (10, 6), 'shut', blush='H'),
    'eat_2':     lambda: draw_grid(EAT_2, (10, 5), 'happy', blush='H'),

    'sip_0':     lambda: draw_grid(CHEW_0, (11, 6), 'shut', blush='H'),
    'sip_1':     lambda: draw_grid(SIT_BASE, (11, 5), 'happy', blush='H'),

    'write_0':   lambda: draw_grid(WRITE_0, (10, 5), 'vdot', blush='C'),
    'write_1':   lambda: draw_grid(WRITE_1, (10, 6), 'vdot', blush='H'),

    'groom_0':   lambda: draw_grid(GROOM_0, (11, 5), 'shut', blush='P'),
    'groom_1':   lambda: draw_grid(GROOM_1, (10, 5), 'happy', blush='H'),

    'happy_0':   lambda: draw_grid(HAPPY_0, (11, 4), 'happy', blush='H'),
    'happy_1':   lambda: draw_grid(HAPPY_1, (11, 4), 'happy', lift=1, blush='H'),

    'shock_0':   lambda: draw_grid(SHOCK_0, (11, 4), 'shock', lift=1, blush='p'),
    'shock_1':   lambda: draw_grid(SHOCK_1, (11, 5), 'shock', blush='p'),

    'settle_0':  lambda: draw_grid(SETTLE_0, (10, 4), 'shut', blush='p'),
    'settle_1':  lambda: draw_grid(SETTLE_1, (11, 4), 'shut', blush='p'),
    'settle_2':  lambda: draw_grid(SETTLE_2, (11, 5), 'vdot', blush='C'),
    'settle_3':  lambda: draw_grid(SIT_BASE, (11, 5), 'happy', blush='H'),
}

# 拎起动作表。
HELD = {
    'held_0':        lambda: draw_grid(HELD_0, (11, 3), 'open', size=(HW, HH), align_bottom=False, blush='C'),
    'held_1':        lambda: draw_grid(HELD_1, (11, 3), 'vdot', size=(HW, HH), align_bottom=False, blush='C'),
    'held_2':        lambda: draw_grid(HELD_0, (11, 3), 'happy', size=(HW, HH), align_bottom=False, blush='H'),
    'held_hug_0':    lambda: draw_grid(HELD_0, (11, 3), 'open', size=(HW, HH), align_bottom=False, blush='p'),
    'held_hug_1':    lambda: draw_grid(HELD_HUG_1, (11, 3), 'vdot', size=(HW, HH), align_bottom=False, blush='C'),
    'held_freeze_0': lambda: draw_grid(HELD_DROOP_0, (11, 3), 'shut', size=(HW, HH), align_bottom=False, blush='p'),
    'held_freeze_1': lambda: draw_grid(HELD_DROOP_1, (11, 4), 'shut', size=(HW, HH), align_bottom=False, blush='p'),
    'held_teary_0':  lambda: draw_grid(HELD_DROOP_0, (11, 3), 'drowsy', size=(HW, HH), align_bottom=False, blush='p', extras=((11, 5, 'T'),)),
    'held_teary_1':  lambda: draw_grid(HELD_DROOP_0, (11, 3), 'drowsy', size=(HW, HH), align_bottom=False, blush='p', extras=((11, 5, 't'), (11, 6, 'T'))),
    'held_doze_0':   lambda: draw_grid(HELD_0, (11, 3), 'drowsy', size=(HW, HH), align_bottom=False, blush='p'),
    'held_doze_1':   lambda: draw_grid(HELD_DOZE_1, (11, 4), 'shut', size=(HW, HH), align_bottom=False, blush='p'),
}

# 预览分组。
GROUPS = [
    ('idle',        '平时',     [('idle_0', '站立'), ('idle_1', '抖耳'), ('idle_2', '眨眼'), ('idle_3', '摆尾')]),
    ('walk',        '走路',     [('walk_0', '蓄力'), ('walk_1', '起跳'), ('walk_2', '腾空'), ('walk_3', '落地')]),
    ('sit',         '坐下',     [('sit_0', '团坐'), ('sit_1', '眨眼'), ('sit_2', '歪头')]),
    ('sleep',       '睡觉',     [('sleep_0', '呼气'), ('sleep_1', '吸气')]),
    ('held',        '拎起',     [('held_0', '晃动1'), ('held_1', '晃动2'), ('held_2', '害羞')]),
    ('held_hug',    '拎抱尾',   [('held_hug_0', '抱紧'), ('held_hug_1', '收尾')]),
    ('held_freeze', '拎缩团',   [('held_freeze_0', '垂耳'), ('held_freeze_1', '僵住')]),
    ('held_teary',  '拎委屈',   [('held_teary_0', '挂泪'), ('held_teary_1', '落泪')]),
    ('held_doze',   '拎打盹',   [('held_doze_0', '发困'), ('held_doze_1', '瞌睡')]),
    ('settle',      '放下理毛', [('settle_0', '抖毛左'), ('settle_1', '抖毛右'), ('settle_2', '理围巾'), ('settle_3', '理好')]),
    ('unbox',       '拆盒',     [('unbox_0', '蓄力'), ('unbox_1', '跳起'), ('unbox_2', '落地')]),
    ('stretch',     '伸懒腰',   [('stretch_0', '前压'), ('stretch_1', '伸展'), ('stretch_2', '收回')]),
    ('sniff',       '嗅闻',     [('sniff_0', '探头'), ('sniff_1', '抬头'), ('sniff_2', '微缩')]),
    ('reach',       '前探',     [('reach_0', '抬头'), ('reach_1', '轻拍')]),
    ('drowsy',      '打盹',     [('drowsy_0', '半眯'), ('drowsy_1', '点头'), ('drowsy_2', '回神')]),
    ('cold',        '冷暖',     [('cold_0', '缩围巾'), ('cold_1', '发抖'), ('cold_2', '甩毛')]),
    ('chew',        '吃饼干',   [('chew_0', '轻嚼'), ('chew_1', '满足')]),
    ('eat',         '捧曲奇',   [('eat_0', '捧整块'), ('eat_1', '咔嚓咬'), ('eat_2', '嚼半块')]),
    ('sip',         '喝可可',   [('sip_0', '轻啜'), ('sip_1', '暖眯')]),
    ('write',       '写笔记',   [('write_0', '提笔'), ('write_1', '落笔')]),
    ('groom',       '理毛',     [('groom_0', '贴尾'), ('groom_1', '蹭尾')]),
    ('happy',       '开心',     [('happy_0', '摇尾'), ('happy_1', '小跳')]),
    ('shock',       '惊吓',     [('shock_0', '吓跳'), ('shock_1', '冷汗')]),
]


def get_grid(key):
    return POSES[key]() if key in POSES else HELD[key]()


def get_sprite(key):
    return grid_to_image(get_grid(key))
