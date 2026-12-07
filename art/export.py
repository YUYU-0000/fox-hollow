# 统一导出脚本，负责生成房间，狐狸动作，道具，特效和静态预览图。
from PIL import Image, ImageDraw
import os

from palette import ART_DIR, ASSETS_DIR, PREV_DIR, grid_to_image, load_font, rim_image
import room
import fox_poses
import props
import room_fx
import scarf


# 导出默认房间，全部 24 种状态底图和状态拼图。
def export_room():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    with_fox = room.render_room('night', True, 'open', True, with_fox=True)
    with_fox.save(os.path.join(ART_DIR, 'room.png'))
    with_fox.resize((room.W * 6, room.H * 6), Image.NEAREST).save(os.path.join(ART_DIR, 'room_preview.png'))

    clean = room.render_room('night', True, 'open', True, with_fox=False)
    clean.save(os.path.join(ASSETS_DIR, 'room.png'))

    for t in room.TIMES:
        for ton in (True, False):
            for curt in ('open', 'closed'):
                for mb in (True, False):
                    im = room.render_room(t, ton, curt, mb, with_fox=False)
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
        im = room.render_room(t, ton, curt, mb, with_fox=False).resize((cw, ch), Image.NEAREST)
        sheet.paste(im, (ox, oy + 26))
    sheet.save(os.path.join(PREV_DIR, 'room_states.png'))


# 导出狐狸全部动作，受光边，道具和动作预览条。
def export_fox_and_props():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for k in tuple(fox_poses.POSES) + tuple(fox_poses.HELD):
        g = fox_poses.get_grid(k)
        grid_to_image(g).save(os.path.join(ASSETS_DIR, f'fox_{k}.png'))
        rim_image(g).save(os.path.join(ASSETS_DIR, f'fox_{k}_rim.png'))

    for k in props.PROPS:
        props.get_prop(k).save(os.path.join(ASSETS_DIR, f'{k}.png'))

    scale = 8
    pad = 12
    top_h = 26
    bg = (58, 40, 30)
    font = load_font(14)

    for gkey, _, items in fox_poses.GROUPS:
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

    cols = 4
    rows = (len(props.PROP_LABELS) + cols - 1) // cols
    cell_w, cell_h = 104, 108
    p_card = Image.new('RGB', (16 + cols * cell_w, 16 + rows * cell_h), bg)
    d = ImageDraw.Draw(p_card)
    for i, (pk, label) in enumerate(props.PROP_LABELS):
        r, c = divmod(i, cols)
        ox = 12 + c * cell_w
        oy = 10 + r * cell_h
        im = props.get_prop(pk)
        sc = 4 if max(im.width, im.height) >= 12 else scale
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        d.text((ox + 6, oy), label, fill=(246, 231, 210), font=font)
        p_card.paste(big, (ox + (cell_w - 8 - big.width) // 2, oy + 22 + (76 - big.height) // 2), big)
    p_card.save(os.path.join(PREV_DIR, 'props.png'))

    f_im = props.get_prop('feather')
    f_big = f_im.resize((f_im.width * scale, f_im.height * scale), Image.NEAREST)
    fw = max(96, f_big.width + pad * 2)
    f_card = Image.new('RGB', (fw, top_h + f_big.height + pad), bg)
    d = ImageDraw.Draw(f_card)
    d.text((pad, 5), '孔雀羽毛', fill=(246, 231, 210), font=font)
    f_card.paste(f_big, ((fw - f_big.width) // 2, top_h), f_big)
    f_card.save(os.path.join(PREV_DIR, 'feather.png'))

    new_keys = ('stretch', 'sniff', 'reach', 'drowsy', 'cold', 'chew', 'groom', 'happy')
    rows_imgs = [Image.open(os.path.join(PREV_DIR, f'{k}.png')) for k in new_keys]
    col_w = max(im.width for im in rows_imgs) + 20
    row_h = max(im.height for im in rows_imgs) + 32
    sheet = Image.new('RGB', (col_w * 2 + 24, row_h * 4 + 24), (42, 28, 21))
    ds = ImageDraw.Draw(sheet)
    title_map = {k: t for k, t, _ in fox_poses.GROUPS}
    for idx, (k, im) in enumerate(zip(new_keys, rows_imgs)):
        r, c = divmod(idx, 2)
        ox = 12 + c * col_w
        oy = 12 + r * row_h
        ds.text((ox + 4, oy + 4), title_map[k], fill=(255, 232, 180), font=font)
        sheet.paste(im, (ox, oy + 24))
    sheet.save(os.path.join(PREV_DIR, 'fox_new_anims.png'))

    # 在空房间里摆出代表动作，方便查看整体比例。
    base = room.render_room('night', True, 'open', True, with_fox=False).convert('RGBA')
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


# 导出房间局部动态特效贴图和预览。
def export_fx():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    for old_i in range(4):
        old_p = os.path.join(ASSETS_DIR, f'gift_open_{old_i}.png')
        if os.path.exists(old_p):
            os.remove(old_p)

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


# 导出四种树洞围巾贴图和狐狸换色预览图。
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

    # 每行展示一种围巾的树洞铺法，以及狐狸戴上同款围巾的四个姿态。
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


def export_all():
    export_room()
    export_fox_and_props()
    export_fx()
    export_scarves()


if __name__ == '__main__':
    export_all()
    print('ok')
