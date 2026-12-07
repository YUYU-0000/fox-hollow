# 照相机与拍立得相片贴图定义。
from palette import rows_to_rgba

CAMERA_HOME = (102, 77)

CAMERA_PAL = {
    'O': '#3E2216',
    'M': '#C6C0B8',
    'l': '#484654',
    'C': '#F4ECE0',
    'c': '#DCD0BE',
    'H': '#FFFDF8',
    'L': '#262430',
}

POLAROID_PAL = {
    'O': '#4A2A16',
    'W': '#FAF4E8',
    'w': '#E2D6C4',
    'S': '#8EB4D8',
    'F': '#F08A3A',
    'B': '#4874AC',
}

# 照相机。
CAMERA_ROWS = (
    '..OOOO..',
    'OMlMMMMO',
    'OCCHLlCO',
    'OCCLLlCO',
    'OcclllcO',
    '.OOOOOO.',
)

# 拍照弹出的小狐狸相片。
POLAROID_ROWS = (
    'WWWWW',
    'WSFSW',
    'WSBSW',
    'WWWWW',
    'wwwww',
)

CAMERA_SPRITES = {
    'camera':   lambda: rows_to_rgba(CAMERA_ROWS, CAMERA_PAL),
    'polaroid': lambda: rows_to_rgba(POLAROID_ROWS, POLAROID_PAL),
}


def get_camera(name):
    return CAMERA_SPRITES[name]()
