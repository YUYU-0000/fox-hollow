# 动图剧本入口，后面新增预览场景直接加函数并放进列表。
from PIL import Image
import math

from anim_core import (
    Ambient,
    DT,
    FPS,
    Fox,
    Fx,
    GRAV,
    GiftPop,
    GiftReactor,
    compose_frame,
    draw_stump_scarf_1x,
    ease_out,
    load,
    save_gif,
)
import room
from scarf import SCARF_ORDER


# 清晨起床伸懒腰，蹦去地毯歪头。
def make_daily():
    bg = load('room_day_on_open_bright.png')
    fox = Fox(23, 79, face=1, pose='sleep_0')
    fx, amb = Fx(1), Ambient(1)
    frames = []
    stage, st = 'sleep', 0.0
    for f in range(236):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        if stage == 'sleep':
            fox.state = 'sleep'
            fox.pose = 'sleep_0' if int(sec * 0.9) % 2 == 0 else 'sleep_1'
            if f in (6, 26):
                fx.z(26, 68)
            if st >= 1.80:
                stage, st = 'wake', 0.0
                fox.state = 'idle'
                fox.squish(2.5)
        elif stage == 'wake':
            fox.pose = 'sit_1' if 0.40 < st < 0.56 else 'sit_0'
            if st >= 1.00:
                stage, st = 'hop_out', 0.0
                fox.start_jump(39, 81, dur=0.44, h=8.0, pose='walk_1')
        elif stage == 'hop_out':
            if fox.step_jump(fx):
                stage, st = 'pause1', 0.0
                fox.pose = 'sit_0'
        elif stage == 'pause1':
            if st >= 0.45:
                stage, st = 'stretch', 0.0
                fox.squish(2.2)
        elif stage == 'stretch':
            fox.pose = 'stretch_0' if st < 0.50 else ('stretch_1' if st < 1.25 else 'stretch_2')
            if st >= 1.75:
                stage, st = 'to_rug', 0.0
        elif stage == 'to_rug':
            if fox.step_hop_to(62, 81, 'hop'):
                stage, st = 'tilt', 0.0
                fox.squish(2.2)
        else:
            fox.pose = 'sit_2' if st < 1.00 else ('sit_1' if st < 1.16 else 'sit_0')
        frames.append(compose_frame(cv, fox, fx, time='day', shadow=(stage != 'sleep')))
    save_gif(frames, 'fox_daily', stage)


# 按顺序走去礼盒并触发每种道具的专属反应。
def run_unbox_plan(plan, out_name, seed, total_frames):
    bg = load('room_night_on_open_bright.png')
    fox = Fox(plan[0][0], 70, face=1, pose='sit_0')
    fx, amb, gifts, reactor = Fx(seed), Ambient(seed), GiftPop(), GiftReactor()
    frames = []
    idx = 0
    stage, st = 'start', 0.0
    for f in range(total_frames):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, star_t=0.45)

        if stage == 'start':
            fox.pose = 'sit_1' if 0.22 < st < 0.36 else 'sit_0'
            if st >= 0.55:
                stage, st = 'open', 0.0
        elif stage == 'hop':
            tx = plan[idx][0]
            if fox.step_hop_to(tx, 70, 'hop'):
                fox.face = 1
                stage, st = 'open', 0.0
        elif stage == 'open':
            fox.pose = 'reach_0' if st < 0.20 else 'reach_1'
            if int(st * FPS) == 4:
                fox.squish(2.2)
                gifts.open(plan[idx][1], plan[idx][2], fx)
            if st >= 0.50:
                stage, st = 'react', 0.0
                reactor.start(plan[idx][2], plan[idx][1])
        elif stage == 'react':
            if reactor.step(fox, fx):
                if idx + 1 < len(plan):
                    gifts.close(plan[idx][1])
                    idx += 1
                    stage, st = 'hop', 0.0
                else:
                    stage, st = 'done', 0.0
        else:
            fox.pose = 'sit_1' if 0.40 < st < 0.56 else 'sit_0'

        gifts.update_and_draw(cv, fx)
        frames.append(compose_frame(cv, fox, fx))
    save_gif(frames, out_name, stage, extra_props=tuple(p[2] for p in plan))


# 拆礼盒第一组，展示小蝴蝶，红苹果，空盒星光和黑猫四种反应。
def make_unbox():
    plan = (
        (76,  0, 'butterfly'),
        (84,  1, 'apple'),
        (96,  2, 'sparkles'),
        (102, 3, 'cat'),
    )
    run_unbox_plan(plan, 'fox_unbox_feather', seed=2, total_frames=320)


# 拆礼盒第二组，展示孔雀羽毛，许愿星，金铃铛和小幽灵四种反应。
def make_unbox_more():
    plan = (
        (76,  0, 'feather'),
        (84,  1, 'star'),
        (96,  2, 'bell'),
        (102, 3, 'ghost'),
    )
    run_unbox_plan(plan, 'fox_unbox_more', seed=8, total_frames=320)


# 闻热可可，跳上窗台拍水晶球看雪。
def make_cocoa_globe():
    bg = load('room_dusk_on_open_bright.png')
    fox = Fox(65, 69, face=1, pose='sniff_0')
    fx, amb = Fx(3), Ambient(3)
    frames = []
    stage, st = 'sniff', 0.0
    globe_t = None
    for f in range(256):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        if globe_t is not None:
            gl = load(f'globe_{int((sec - globe_t) * 2.6) % 3}.png')
            cv.paste(gl, room.GLOBE_POS, gl)

        if stage == 'sniff':
            fox.pose = 'sniff_0' if st < 0.60 else ('sniff_1' if st < 1.30 else 'sniff_2')
            if int(st * FPS) == 12:
                fox.squish(1.8)
                fx.tilde(fox.x + 3, fox.y - 17)
            if st >= 1.85:
                stage, st = 'to_stump', 0.0
        elif stage == 'to_stump':
            if fox.step_hop_to(41, 72, 'hop'):
                stage, st = 'pause_pre', 0.0
                fox.pose = 'sit_0'
                fox.face = -1
        elif stage == 'pause_pre':
            if st >= 0.40:
                stage, st = 'jump_stump', 0.0
                fox.start_jump(23, 61, dur=0.44, h=9.0, pose='walk_1')
        elif stage == 'jump_stump':
            if fox.step_jump(fx):
                stage, st = 'pause_stump', 0.0
                fox.pose = 'sit_0'
        elif stage == 'pause_stump':
            if st >= 0.65:
                stage, st = 'jump_win', 0.0
                fox.start_jump(25, room.WIN_SILL_Y, dur=0.46, h=9.0, pose='walk_1')
        elif stage == 'jump_win':
            if fox.step_jump(fx):
                stage, st = 'pause_win', 0.0
                fox.face = 1
                fox.pose = 'sit_0'
        elif stage == 'pause_win':
            if st >= 0.50:
                stage, st = 'tap_globe', 0.0
        elif stage == 'tap_globe':
            fox.pose = 'reach_0' if st < 0.25 else 'reach_1'
            if st >= 0.28 and globe_t is None:
                globe_t = sec
                fox.squish(2.6)
            if st >= 0.65:
                stage, st = 'watch_globe', 0.0
        else:
            fox.pose = 'sit_2' if st < 1.15 else ('sit_1' if st < 1.32 else 'sit_0')

        frames.append(compose_frame(cv, fox, fx, time='dusk'))
    save_gif(frames, 'fox_cocoa_globe', stage)


# 夜冷缩围巾发抖，去发光蘑菇边烤暖。
def make_cold_warm():
    bg = load('room_night_on_open_bright.png')
    fox = Fox(68, 81, face=-1, pose='cold_0')
    fx, amb = Fx(4), Ambient(4)
    frames = []
    stage, st = 'shiver', 0.0
    for f in range(252):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        fox.wig = 0.0
        if stage == 'shiver':
            tremble = (0.50 < st < 1.00) or (1.45 < st < 1.95)
            fox.pose = 'cold_1' if (tremble and int(st * 5.0) % 2 == 0) else 'cold_0'
            if tremble:
                fox.wig = round(math.sin(st * 24.0)) * 0.7
            if f in (12, 32):
                fx.puff(fox.x - 6, fox.y - 8, -1)
            if st >= 2.15:
                stage, st = 'to_mush', 0.0
        elif stage == 'to_mush':
            if fox.step_hop_to(47, 81, 'dozy'):
                stage, st = 'warm_up', 0.0
                fox.pose = 'cold_0'
                fox.squish(2.0)
        elif stage == 'warm_up':
            fox.pose = 'cold_0'
            if st >= 1.25:
                stage, st = 'shake', 0.0
                fox.face = 1
        elif stage == 'shake':
            fox.pose = 'cold_2'
            fox.wig = round(math.sin(st * 26.0))
            if st >= 0.70:
                stage, st = 'happy', 0.0
                fox.wig = 0.0
                fox.squish(3.5)
                fx.heart(fox.x + 2, fox.y - 18)
        else:
            if int(st * FPS) in (20, 44):
                fox.squish(2.6)
            fox.pose = 'happy_0' if int(st * 1.7) % 2 == 0 else 'happy_1'
        frames.append(compose_frame(cv, fox, fx))
    save_gif(frames, 'fox_cold_warm', stage)


# 深夜犯困拍暗蘑菇，跳进树洞蜷睡。
def make_sleep_night():
    bg_bright = load('room_night_on_open_bright.png')
    bg_dim = load('room_night_on_open_dim.png')
    fox = Fox(64, 81, face=1, pose='drowsy_0')
    fx, amb = Fx(5), Ambient(5)
    frames = []
    stage, st = 'drowsy', 0.0
    dim_t = None
    for f in range(264):
        sec = f * DT
        st += DT
        fox.t += DT
        if dim_t is None:
            cv = bg_bright.copy()
            mb = True
        else:
            k = min(1.0, (sec - dim_t) / 1.0)
            cv = Image.blend(bg_bright, bg_dim, k)
            mb = k < 0.5
        amb.step_and_draw(cv, fx, sec, mush_bright=mb, star_t=0.40)

        if stage == 'drowsy':
            fox.pose = 'drowsy_0' if st < 0.75 else ('drowsy_1' if st < 1.50 else 'drowsy_2')
            if int(st * FPS) in (15, 30):
                fox.squish(1.6)
            if st >= 2.10:
                stage, st = 'to_mush', 0.0
        elif stage == 'to_mush':
            if fox.step_hop_to(45, 81, 'dozy'):
                stage, st = 'tap_mush', 0.0
                fox.face = -1
        elif stage == 'tap_mush':
            fox.pose = 'reach_0' if st < 0.28 else 'reach_1'
            if st >= 0.30 and dim_t is None:
                dim_t = sec
                fox.squish(2.4)
            if st >= 0.80:
                stage, st = 'into_den', 0.0
                fox.start_jump(23, 79, dur=0.46, h=9.0, pose='walk_1')
        elif stage == 'into_den':
            if fox.step_jump(fx):
                stage, st = 'settle', 0.0
                fox.face = 1
                fox.pose = 'sit_0'
        elif stage == 'settle':
            fox.pose = 'drowsy_2' if st > 0.40 else 'sit_0'
            if st >= 0.85:
                stage, st = 'sleep', 0.0
                fox.state = 'sleep'
        else:
            fox.state = 'sleep'
            fox.pose = 'sleep_0' if int(st * 0.9) % 2 == 0 else 'sleep_1'
            if int(st * FPS) in (10, 34):
                fx.z(26, 68)

        frames.append(compose_frame(cv, fox, fx, mush_bright=mb, shadow=(stage != 'sleep')))
    save_gif(frames, 'fox_sleep_night', stage)


# 鼠标拎起回弹，落地后再摸头开心。
def make_held_happy():
    bg = load('room_night_on_open_bright.png')
    fox = Fox(64, 81, face=1, pose='sit_0')
    fx, amb = Fx(6), Ambient(6)
    frames = []
    stage, st = 'wait', 0.0
    cur_x, cur_y = 92.0, 22.0
    show_cur = True
    for f in range(200):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        fox.wig = 0.0

        if stage == 'wait':
            fox.pose = 'sit_1' if 0.35 < st < 0.50 else 'sit_0'
            k = min(1.0, st / 0.72)
            cur_x = 92.0 + (60.0 - 92.0) * ease_out(k)
            cur_y = 22.0 + (62.0 - 22.0) * ease_out(k)
            if st >= 0.90:
                stage, st = 'held', 0.0
                fox.state = 'held'
                fox.x = cur_x + 4
                fox.y = cur_y + 5
                fox.sq = -0.26
                fox.pose = 'held_0'
        elif stage == 'held':
            lift_k = min(1.0, st / 0.60)
            ease = ease_out(lift_k)
            cur_x = 60.0 + (75.0 - 60.0) * ease
            cur_y = 62.0 + (20.0 - 62.0) * ease
            fox.x = cur_x + 4
            fox.y = cur_y + 5
            fox.sq = -0.26 * math.exp(-st * 5.0) * math.cos(st * 14.0)
            fox.wig = math.sin(st * 4.8) * 0.8
            fox.pose = 'held_0' if st < 0.85 else ('held_1' if st < 1.70 else 'held_2')
            if st >= 2.50:
                stage, st = 'fall', 0.0
                fox.state = 'fall'
                fox.y = cur_y + 18
                fox.ground = 81.0
                fox.vx = -5.5
                fox.vy = 0.0
                fox.sq = 0.0
                fox.sqv = 0.0
                fox.pose = 'walk_2'
        elif stage == 'fall':
            fox.vy += GRAV * DT
            fox.x += fox.vx * DT
            fox.y += fox.vy * DT
            fox.lift = max(0.0, fox.ground - fox.y)
            if fox.y >= fox.ground:
                fox.y = fox.ground
                fox.lift = 0.0
                if fox.vy > 48.0:
                    fox.squish(min(7.5, fox.vy / 25.0))
                    fx.dust(fox.x, fox.ground, 4)
                    fox.vy = -fox.vy * 0.42
                    fox.vx *= 0.65
                else:
                    fox.vx = fox.vy = 0.0
                    fox.state = 'idle'
                    fox.pose = 'sit_0'
                    fox.squish(2.5)
                    stage, st = 'pat', 0.0
        elif stage == 'pat':
            k = min(1.0, st / 0.48)
            cur_x = 75.0 + (fox.x - 2 - 75.0) * ease_out(k)
            cur_y = 20.0 + (fox.y - 22 - 20.0) * ease_out(k)
            if st >= 0.52:
                pat_t = st - 0.52
                cur_y += 2 if int(pat_t * 2.0) % 2 == 0 else 0
                if int(pat_t * FPS) in (1, 20):
                    fox.squish(4.8)
                    fx.heart(fox.x - 1, fox.y - 21)
                fox.pose = 'happy_0' if int(pat_t * 2.0) % 2 == 0 else 'happy_1'
            if st >= 2.05:
                stage, st = 'happy_end', 0.0
                show_cur = False
                fox.squish(2.4)
        else:
            if int(st * FPS) in (18, 38):
                fox.squish(2.6)
            fox.pose = 'happy_0' if int(st * 1.7) % 2 == 0 else 'happy_1'

        cur = (cur_x, cur_y) if show_cur else None
        frames.append(compose_frame(cv, fox, fx, shadow=(stage != 'held'), oy_frac=(0.25 if stage == 'held' else 1.0), cursor=cur))
    save_gif(frames, 'fox_held_happy', stage)


# 根据心情跑回树洞，轻拽互动并换上树洞底部的围巾。
def make_swap_scarf():
    bg = room.render_room('night', True, 'open', True, with_fox=False, scarf_key=None).convert('RGBA')
    fox = Fox(50, 81, face=-1, pose='sit_0', scarf='blue')
    stump_scarf = 'plum'
    fx, amb = Fx(7), Ambient(7)
    frames = []
    stage, st = 'think', 0.0
    swapped = False
    for f in range(268):
        sec = f * DT
        st += DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, star_t=1.2)
        s_dy = 0

        if stage == 'think':
            fox.pose = 'sit_2' if st > 0.45 else ('sit_1' if 0.22 < st < 0.36 else 'sit_0')
            if int(st * FPS) == 10:
                fx.dots(fox.x - 4, fox.y - 17)
            if int(st * FPS) == 22:
                fox.squish(2.0)
                fx.exclaim(fox.x - 2, fox.y - 17)
            if st >= 1.35:
                stage, st = 'to_stump', 0.0
        elif stage == 'to_stump':
            if fox.step_hop_to(35, 81, 'hop'):
                stage, st = 'hop_in', 0.0
                fox.start_jump(25, 80, dur=0.42, h=6.5, pose='walk_1')
        elif stage == 'hop_in':
            if fox.step_jump(fx):
                stage, st = 'sniff_scarf', 0.0
                fox.face = -1
                fox.pose = 'sniff_0'
        elif stage == 'sniff_scarf':
            fox.pose = 'sniff_0' if st < 0.35 else ('sniff_1' if st < 0.78 else 'sniff_2')
            if int(st * FPS) == 8:
                fox.squish(1.6)
            if st >= 1.05:
                stage, st = 'tug_scarf', 0.0
        elif stage == 'tug_scarf':
            fox.pose = 'reach_0' if st < 0.25 else ('reach_1' if st < 0.85 else 'groom_0')
            if (0.30 <= st <= 0.46) or (0.58 <= st <= 0.74):
                s_dy = -1
            if int(st * FPS) in (6, 12):
                fox.squish(2.2)
                fx.sparkle(22, 77, 2)
            if st >= 1.05:
                stage, st = 'swap_hop', 0.0
                fox.state = 'binky'
                fox.squish(-2.6)
        elif stage == 'swap_hop':
            k = min(1.0, st / 0.56)
            fox.lift = math.sin(k * math.pi) * 5.0
            fox.pose = 'happy_1' if k < 0.55 else 'happy_0'
            if k >= 0.45 and not swapped:
                swapped = True
                fox.scarf, stump_scarf = stump_scarf, fox.scarf
                fx.sparkle(23, 73, 5)
                fx.heart(24, 63)
            if 0.45 <= k <= 0.62:
                s_dy = -1
            if k >= 1.0:
                fox.lift = 0.0
                fox.state = 'idle'
                fox.squish(4.0)
                fx.dust(fox.x, fox.ground, 3)
                fox.face = 1
                stage, st = 'admire', 0.0
        elif stage == 'admire':
            fox.pose = 'groom_0' if st < 0.35 else ('groom_1' if st < 0.72 else 'happy_0')
            if int(st * FPS) == 14:
                fox.squish(2.0)
                fx.sparkle(26, 72, 2)
            if st >= 1.05:
                stage, st = 'hop_out', 0.0
                fox.start_jump(41, 81, dur=0.44, h=7.5, pose='walk_1')
        elif stage == 'hop_out':
            if fox.step_jump(fx):
                stage, st = 'to_rug', 0.0
        elif stage == 'to_rug':
            if fox.step_hop_to(52, 81, 'hop'):
                stage, st = 'show_off', 0.0
                fox.squish(2.4)
                fx.heart(fox.x + 2, fox.y - 18)
        else:
            if int(st * FPS) in (18, 38):
                fox.squish(2.4)
            fox.pose = 'happy_0' if st < 0.55 else ('happy_1' if st < 1.10 else 'sit_2')

        draw_stump_scarf_1x(cv, stump_scarf, dy=s_dy, time='night', mush_bright=True, tree_on=True, curt='open')
        frames.append(compose_frame(cv, fox, fx, shadow=(stage not in ('sniff_scarf', 'tug_scarf', 'swap_hop', 'admire'))))
    save_gif(frames, 'fox_swap_scarf', stage, extra_scarves=SCARF_ORDER)


SCENES = (
    make_daily,
    make_unbox,
    make_unbox_more,
    make_cocoa_globe,
    make_cold_warm,
    make_sleep_night,
    make_held_happy,
    make_swap_scarf,
)


if __name__ == '__main__':
    for fn in SCENES:
        fn()
    print('ok')
