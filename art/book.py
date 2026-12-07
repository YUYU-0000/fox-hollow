# 笔记本贴图定义，含合上与翻开双页。
from palette import rows_to_rgba

BOOK_HOME = (86, 72)

BOOK_PAL = {
    'O': '#3E2216',
    'N': '#38507A',
    'n': '#223456',
    'Y': '#F6CC64',
    'W': '#FAF2E4',
    'w': '#E2D4BE',
    'p': '#BFA98E',
}

# 合上的笔记本。
BOOK_CLOSED = (
    '..OOOOOO',
    '.ONNYNNO',
    'ONNNNNNO',
    'OnWWYWWw',
    'OnnnYnnO',
    '.OOOOOO.',
)

# 翻开的双页。
BOOK_OPEN = (
    '.OOO.OOO.',
    'OWWWpWWWO',
    'OWWWpWWWO',
    'OwwwpwwwO',
    'ONNNYNNNO',
    '.OOOOOOO.',
)

BOOK_SPRITES = {
    'book_closed': lambda: rows_to_rgba(BOOK_CLOSED, BOOK_PAL),
    'book_open':   lambda: rows_to_rgba(BOOK_OPEN, BOOK_PAL),
}


def get_book(name):
    return BOOK_SPRITES[name]()
