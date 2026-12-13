# 静态素材导出脚本，负责生成房间，狐狸动作，道具，特效，围巾和预览图。
from PIL import Image, ImageDraw
import os

from palette import ART_DIR, ASSETS_DIR, PREV_DIR, grid_to_image, load_font, rim_image
import book
import camera
import food
import fox_poses
import props
import room
import room_fx
import scarf
import sky


# 房间底图和状态总览导出。
def export_room():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    with_fox = room.render_room('night', True, 'open', True, with_fox=True, with_food=True)
    with_fox.save(os.path.join(ART_DIR, 'room.png'))
    with_fox.resize((room.W * 6, room.H * 6), Image.NEAREST).save(os.path.join(ART_DIR, 'room_preview.png'))

    clean = room.render_room('night', True, 'open', True, with_fox=False, with_food=False)
    clean.save(os.path.join(ASSETS_DIR, 'room.png'))

    for t in room.TIMES:
        for ton in (True, False):
            for curt in ('open', 'closed'):
                for mb in (True, False):
                    im = room.render_room(t, ton, curt, mb, with_fox=False, with_food=False)
                    fn = f'room_{t}_{"on" if ton else "off"}_{curt}_{"bright" if mb else "dim"}.png'
                    im.save(os.path.join(ASSETS_DIR, fn))

    samples = (
        ('白昼开帘', 'day',   True,  'open',   True),
        ('黄昏暖光', 'dusk',  True,  'open',   True),
        ('深夜全亮', 'night', True,  'open',   True),
        ('合上窗帘', 'night', True,  'closed', True),
        ('拍暗蘑菇', 'night', True,  'open',   False),
        ('关灯微光', 'night', False, 'closed', False),
    )
    font = load_font(16)
    cw, ch = room.W * 3, room.H * 3
    sheet = Image.new('RGB', (cw * 3 + 48, (ch + 30) * 2 + 24), (36, 24, 18))
    d = ImageDraw.Draw(sheet)
    for idx, (label, t, ton, curt, mb) in enumerate(samples):
        r, c = divmod(idx, 3)
        ox = 12 + c * (cw + 12)
        oy = 12 + r * (ch + 30)
        d.text((ox + 4, oy + 4), label, fill=(248, 232, 206), font=font)
        im = room.render_room(t, ton, curt, mb, with_fox=False, with_food=True).resize((cw, ch), Image.NEAREST)
        sheet.paste(im, (ox, oy + 26))
    sheet.save(os.path.join(PREV_DIR, 'room_states.png'))


# 狐狸动作，受光边，道具和预览图导出。
def export_fox_and_props():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for k in tuple(fox_poses.POSES) + tuple(fox_poses.HELD):
        g = fox_poses.get_grid(k)
        grid_to_image(g).save(os.path.join(ASSETS_DIR, f'fox_{k}.png'))
        rim_image(g).save(os.path.join(ASSETS_DIR, f'fox_{k}_rim.png'))

    for k in props.PROPS:
        props.get_prop(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))
    for k in props.GHOST_EAT_SPRITES:
        props.get_prop(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))

    scale = 8
    pad = 12
    top_h = 26
    bg = (58, 40, 30)
    font = load_font(14)

    strips = []
    for gkey, title, items in fox_poses.GROUPS:
        imgs = [fox_poses.get_sprite(k) for k, _ in items]
        cw = max(im.width for im in imgs) * scale
        ch = max(im.height for im in imgs) * scale
        strip = Image.new('RGB', (pad + len(imgs) * (cw + pad), top_h + ch + pad), bg)
        d = ImageDraw.Draw(strip)
        for i, ((_, label), im) in enumerate(zip(items, imgs)):
            x = pad + i * (cw + pad)
            big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            strip.paste(big, (x, top_h + ch - big.height), big)
            d.text((x + 4, 5), f'{i + 1}.{label}', fill=(246, 231, 210), font=font)
        strip.save(os.path.join(PREV_DIR, f'{gkey}.png'))
        strips.append((title, strip))

    cols = 4
    rows = (len(strips) + cols - 1) // cols
    col_w = max(im.width for _, im in strips) + 20
    row_h = max(im.height for _, im in strips) + 32
    sheet = Image.new('RGB', (col_w * cols + 24, row_h * rows + 24), (42, 28, 21))
    ds = ImageDraw.Draw(sheet)
    for idx, (title, im) in enumerate(strips):
        r, c = divmod(idx, cols)
        ox = 12 + c * col_w
        oy = 12 + r * row_h
        ds.text((ox + 4, oy + 4), title, fill=(255, 232, 180), font=font)
        sheet.paste(im, (ox, oy + 24))
    sheet.save(os.path.join(PREV_DIR, 'fox_poses.png'))

    p_cols = 4
    p_rows = (len(props.PROP_LABELS) + p_cols - 1) // p_cols
    cell_w, cell_h = 104, 108
    p_card = Image.new('RGB', (16 + p_cols * cell_w, 16 + p_rows * cell_h), bg)
    dp = ImageDraw.Draw(p_card)
    for i, (pk, label) in enumerate(props.PROP_LABELS):
        r, c = divmod(i, p_cols)
        ox = 12 + c * cell_w
        oy = 10 + r * cell_h
        im = props.get_prop(pk)
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        dp.text((ox + 6, oy), label, fill=(246, 231, 210), font=font)
        p_card.paste(big, (ox + (cell_w - 8 - big.width) // 2, oy + 22 + (76 - big.height) // 2), big)
    p_card.save(os.path.join(PREV_DIR, 'props.png'))

    base = room.render_room('night', True, 'open', True, with_fox=False, with_food=True).convert('RGBA')
    placements = (
        ('sleep_0', 15, 63),
        ('idle_0',  48, 69),
        ('sit_2',   67, 71),
        ('walk_1',  93, 70),
        ('unbox_1', 70, 50),
        ('feather', 83, 46),
        ('held_0',  76, 15),
    )
    for key, x, y in placements:
        sp = props.get_prop(key) if key in props.PROPS else fox_poses.get_sprite(key)
        base.paste(sp, (x, y), sp)
    base.convert('RGB').resize((room.W * 6, room.H * 6), Image.NEAREST).save(
        os.path.join(PREV_DIR, 'fox_room.png')
    )


# 房间局部动态特效导出。
def export_fx():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for k in room_fx.ALL_FX_KEYS:
        room_fx.get_fx(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))

    scale = 8
    font = load_font(14)
    row_h = 96
    sheet = Image.new('RGB', (460, row_h * len(room_fx.PREVIEW_GROUPS) + 16), (48, 34, 26))
    d = ImageDraw.Draw(sheet)
    for r, (title, keys) in enumerate(room_fx.PREVIEW_GROUPS):
        oy = 12 + r * row_h
        d.text((14, oy + 26), title, fill=(248, 232, 206), font=font)
        x = 120
        for k in keys:
            im = room_fx.get_fx(k)
            big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            sheet.paste(big, (x, oy + (72 - big.height) // 2), big)
            x += max(64, big.width + 18)
    sheet.save(os.path.join(PREV_DIR, 'room_fx.png'))


# 四种围巾贴图和换色预览导出。
def export_scarves():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for k in scarf.SCARF_ORDER:
        scarf.get_stump_scarf(k).save(os.path.join(ASSETS_DIR, f'stump_scarf_{k}.png'))

    scale = 5
    crop = (6, 58, 44, 85)
    cw = (crop[2] - crop[0]) * scale
    ch = (crop[3] - crop[1]) * scale
    font = load_font(15)
    small = load_font(13)
    bg = (36, 24, 18)

    pose_keys = ('sit_0', 'happy_0', 'walk_1', 'sleep_0')
    pscale = 6
    pw = 16 * pscale
    sheet_w = 20 + cw + 18 + len(pose_keys) * (pw + 12) + 12
    sheet_h = 40 + len(scarf.SCARF_ORDER) * (ch + 32) + 12
    sheet = Image.new('RGB', (sheet_w, sheet_h), bg)
    d = ImageDraw.Draw(sheet)
    d.text((20, 10), '树洞底部围巾', fill=(255, 232, 184), font=small)
    d.text((20 + cw + 18, 10), '小狐狸换上同款围巾', fill=(255, 232, 184), font=small)

    for r, k in enumerate(scarf.SCARF_ORDER):
        oy = 36 + r * (ch + 32)
        name = scarf.SCARF_STYLES[k]['name']
        tag = f'{r + 1}. {name}' + ('（默认）' if k == scarf.DEFAULT_STUMP_SCARF else '')
        d.text((20, oy), tag, fill=(248, 234, 212), font=font)

        stump_im = room.render_room('night', True, 'open', True, with_fox=False, scarf_key=k)
        stump_big = stump_im.crop(crop).resize((cw, ch), Image.NEAREST)
        sheet.paste(stump_big, (20, oy + 22))

        px0 = 20 + cw + 18
        for c, pk in enumerate(pose_keys):
            box_x = px0 + c * (pw + 12)
            box_y = oy + 22 + (ch - pw) // 2
            d.rectangle((box_x, box_y, box_x + pw - 1, box_y + pw - 1), fill=(58, 40, 30))
            sp = scarf.recolor_fox_scarf(fox_poses.get_sprite(pk), k)
            big = sp.resize((sp.width * pscale, sp.height * pscale), Image.NEAREST)
            sheet.paste(big, (box_x, box_y), big)

    sheet.save(os.path.join(PREV_DIR, 'scarf_styles.png'))


# 餐具，食物和玻璃可可壶导出。
def export_food():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for k in food.FOOD_SPRITES:
        food.get_food(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))

    shell = food.get_food('cocoa_jug_shell')
    fill = food.get_food('cocoa_jug_fill')
    cards = [
        ('可可满', food.get_food('cocoa_2')),
        ('可可半', food.get_food('cocoa_1')),
        ('可可空', food.get_food('cocoa_0')),
        ('饼干3', food.get_food('plate_3')),
        ('饼干2', food.get_food('plate_2')),
        ('饼干1', food.get_food('plate_1')),
        ('饼干0', food.get_food('plate_0')),
        ('单块', food.get_food('cookie_one')),
        ('壶满', food.compose_jug_level(shell, fill, 1.0)),
        ('壶半', food.compose_jug_level(shell, fill, 0.5)),
        ('壶空', food.compose_jug_level(shell, fill, 0.0)),
    ]
    scale = 8
    font = load_font(14)
    cell_w, cell_h = 84, 88
    sheet = Image.new('RGB', (16 + len(cards) * cell_w, cell_h + 24), (48, 34, 26))
    d = ImageDraw.Draw(sheet)
    for i, (lbl, im) in enumerate(cards):
        ox = 12 + i * cell_w
        d.text((ox + 4, 8), lbl, fill=(248, 232, 206), font=font)
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.paste(big, (ox + 4, 86 - big.height), big)
    sheet.save(os.path.join(PREV_DIR, 'food.png'))


# 笔记本与照相机导出。
def export_book():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    for k in book.BOOK_SPRITES:
        book.get_book(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))
    for k in camera.CAMERA_SPRITES:
        camera.get_camera(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))


# 窗外 24 小时天空图层导出。
def export_sky():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    for k, fn in sky.SKY_SPRITES.items():
        fn().save(os.path.join(ASSETS_DIR, f'{k}.png'))


def export_all():
    export_room()
    export_fox_and_props()
    export_fx()
    export_scarves()
    export_food()
    export_book()
    export_sky()


if __name__ == '__main__':
    export_all()
    print('ok')
