# 十段房间实景动图剧本和批量导出入口。
from PIL import Image
import math

from anim_core import Fox, compose_frame, draw_prop_shadow, draw_stump_scarf_1x, save_gif
from food import MUG_HOME, PLATE_HOME, PropBody, compose_jug_level, compose_pouring_mug
from lighting import draw_lit_overlay_1x
import room
from scarf import SCARF_ORDER
from scene_fx import Ambient, DT, EPS, Fx, GRAV, GiftPop, GiftReactor, HELD_REACTIONS, blend_px, clamp, ease_out, load, smoothstep


def lerp(a, b, p):
    return a + (b - a) * clamp(p, 0.0, 1.0)


# 加载纯底图并按需叠加矮柜默认餐具。
def load_room(name, time='night', tree_on=True, curt='open', mush_bright=True, with_food=True):
    bg = load(name).copy()
    if with_food:
        draw_lit_overlay_1x(
            bg, load('cocoa_2.png'), MUG_HOME,
            time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, with_shadow=False,
        )
        draw_lit_overlay_1x(
            bg, load('plate_3.png'), PLATE_HOME,
            time=time, mush_bright=mush_bright, tree_on=tree_on, curt=curt, with_shadow=False,
        )
    return bg


# 清晨起床伸懒腰，去地毯歪头。
def make_daily():
    bg = load_room('room_day_on_open_bright.png', time='day')
    fox = Fox(23, 80, face=1, pose='sleep_0')
    fx, amb = Fx(1), Ambient(1)
    frames = []
    stage, sf = 'sleep', 0
    for f in range(240):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        if stage == 'sleep':
            fox.state = 'sleep'
            fox.pose = 'sleep_0' if int(sec * 0.9) % 2 == 0 else 'sleep_1'
            if f in (6, 26):
                fx.z(26, 68)
            if st + EPS >= 1.80:
                stage, sf = 'wake', 0
                fox.state = 'idle'
                fox.squish(2.5)
        elif stage == 'wake':
            fox.pose = 'sit_1' if 0.40 < st < 0.56 else 'sit_0'
            if st + EPS >= 1.00:
                stage, sf = 'hop_out', 0
                fox.start_jump(39, 81, dur=0.44, h=8.0, pose='walk_1')
        elif stage == 'hop_out':
            if fox.step_jump(fx):
                stage, sf = 'pause1', 0
                fox.pose = 'sit_0'
        elif stage == 'pause1':
            if st + EPS >= 0.45:
                stage, sf = 'stretch', 0
                fox.squish(2.2)
        elif stage == 'stretch':
            fox.pose = 'stretch_0' if st < 0.50 else ('stretch_1' if st < 1.25 else 'stretch_2')
            if st + EPS >= 1.75:
                stage, sf = 'to_rug', 0
        elif stage == 'to_rug':
            if fox.step_hop_to(62, 81, 'hop'):
                stage, sf = 'tilt', 0
                fox.squish(2.2)
        else:
            fox.pose = 'sit_2' if st < 1.00 else ('sit_1' if st < 1.16 else 'sit_0')
        frames.append(compose_frame(cv, fox, fx, time='day', shadow=(stage != 'sleep')))
    save_gif(frames, 'fox_daily', stage)


# 拆礼盒公共剧本。
def run_unbox_plan(plan, out_name, seed, total_frames):
    bg = load_room('room_night_on_open_bright.png', time='night')
    fox = Fox(plan[0][0], 70, face=1, pose='sit_0')
    fx, amb, gifts, reactor = Fx(seed), Ambient(seed), GiftPop(), GiftReactor()
    frames = []
    idx = 0
    stage, sf = 'start', 0
    for f in range(total_frames):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, star_t=0.45, gh_glow=True)

        if stage == 'start':
            fox.pose = 'sit_1' if 0.22 < st < 0.36 else 'sit_0'
            if st + EPS >= 0.55:
                stage, sf = 'open', 0
        elif stage == 'hop':
            tx = plan[idx][0]
            if fox.step_hop_to(tx, 70, 'hop'):
                fox.face = 1
                stage, sf = 'open', 0
        elif stage == 'open':
            fox.pose = 'reach_0' if st < 0.20 else 'reach_1'
            if sf == 4:
                fox.squish(2.2)
                gifts.open(plan[idx][1], plan[idx][2], fx)
            if st + EPS >= 0.50:
                stage, sf = 'react', 0
                reactor.start(plan[idx][2], plan[idx][1])
        elif stage == 'react':
            if reactor.step(fox, fx):
                if idx + 1 < len(plan):
                    gifts.close(plan[idx][1])
                    idx += 1
                    stage, sf = 'hop', 0
                else:
                    stage, sf = 'done', 0
        else:
            fox.pose = 'sit_1' if 0.40 < st < 0.56 else 'sit_0'

        gifts.update_and_draw(cv, fx, time='night')
        frames.append(compose_frame(cv, fox, fx))
    save_gif(frames, out_name, stage, extra_props=tuple(p[2] for p in plan))


# 拆礼盒第一组，蝴蝶，红苹果，空盒星光和黑猫。
def make_unbox_1():
    plan = (
        (76,  0, 'butterfly'),
        (84,  1, 'apple'),
        (96,  2, 'sparkles'),
        (102, 3, 'cat'),
    )
    run_unbox_plan(plan, 'fox_unbox_1', seed=2, total_frames=320)


# 拆礼盒第二组，孔雀羽毛，许愿星，金铃铛和小幽灵。
def make_unbox_2():
    plan = (
        (76,  0, 'feather'),
        (84,  1, 'star'),
        (96,  2, 'bell'),
        (102, 3, 'ghost'),
    )
    run_unbox_plan(plan, 'fox_unbox_2', seed=8, total_frames=320)


# 闻热可可，跳上窗台拍水晶球。
def make_cocoa_globe():
    bg = load_room('room_dusk_on_open_bright.png', time='dusk')
    fox = Fox(68, 68, face=1, pose='sniff_0')
    fx, amb = Fx(3), Ambient(3)
    frames = []
    stage, sf = 'sniff', 0
    globe_t = None
    for f in range(266):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec)
        if globe_t is not None:
            gl = load(f'globe_{int((sec - globe_t) * 2.6) % 3}.png')
            draw_lit_overlay_1x(cv, gl, room.GLOBE_POS, time='dusk', with_shadow=False)

        if stage == 'sniff':
            fox.pose = 'sniff_0' if st < 0.60 else ('sniff_1' if st < 1.30 else 'sniff_2')
            if sf == 12:
                fox.squish(1.8)
                fx.tilde(fox.x + 3, fox.y - 17)
            if st + EPS >= 1.85:
                stage, sf = 'to_stump', 0
        elif stage == 'to_stump':
            if fox.step_hop_to(41, 72, 'hop'):
                stage, sf = 'pause_pre', 0
                fox.pose = 'sit_0'
                fox.face = -1
        elif stage == 'pause_pre':
            if st + EPS >= 0.40:
                stage, sf = 'jump_stump', 0
                fox.start_jump(23, 61, dur=0.44, h=9.0, pose='walk_1')
        elif stage == 'jump_stump':
            if fox.step_jump(fx):
                stage, sf = 'pause_stump', 0
                fox.pose = 'sit_0'
        elif stage == 'pause_stump':
            if st + EPS >= 0.65:
                stage, sf = 'jump_win', 0
                fox.start_jump(22, room.WIN_SILL_Y, dur=0.46, h=9.0, pose='walk_1')
        elif stage == 'jump_win':
            if fox.step_jump(fx):
                stage, sf = 'pause_win', 0
                fox.face = 1
                fox.pose = 'sit_0'
        elif stage == 'pause_win':
            if st + EPS >= 0.50:
                stage, sf = 'tap_globe', 0
        elif stage == 'tap_globe':
            fox.pose = 'reach_0' if st < 0.25 else 'reach_1'
            if st + EPS >= 0.28 and globe_t is None:
                globe_t = sec
                fox.squish(2.6)
            if st + EPS >= 0.65:
                stage, sf = 'watch_globe', 0
        else:
            fox.pose = 'sit_2' if st < 1.15 else ('sit_1' if st < 1.32 else 'sit_0')

        frames.append(compose_frame(cv, fox, fx, time='dusk'))
    save_gif(frames, 'fox_cocoa_globe', stage)


# 夜冷缩围巾发抖，去发光蘑菇边烤暖。
def make_cold_warm():
    bg = load_room('room_night_on_open_bright.png', time='night')
    fox = Fox(68, 81, face=-1, pose='cold_0')
    fx, amb = Fx(4), Ambient(4)
    frames = []
    stage, sf = 'shiver', 0
    for f in range(252):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, gh_glow=True)
        fox.wig = 0.0
        if stage == 'shiver':
            tremble = (0.50 < st < 1.00) or (1.45 < st < 1.95)
            fox.pose = 'cold_1' if (tremble and int(st * 5.0) % 2 == 0) else 'cold_0'
            if tremble:
                fox.wig = round(math.sin(st * 24.0)) * 0.7
            if f in (12, 32):
                fx.puff(fox.x - 6, fox.y - 8, -1)
            if st + EPS >= 2.15:
                stage, sf = 'to_mush', 0
        elif stage == 'to_mush':
            if fox.step_hop_to(47, 81, 'dozy'):
                stage, sf = 'warm_up', 0
                fox.pose = 'cold_0'
                fox.squish(2.0)
        elif stage == 'warm_up':
            fox.pose = 'cold_0' if st < 0.55 else ('sit_1' if st < 0.75 else 'drowsy_0')
            if sf in (8, 18):
                fx.sparkle(fox.x - 4, fox.y - 5, 1)
            if st + EPS >= 1.25:
                stage, sf = 'shake', 0
                fox.face = 1
        elif stage == 'shake':
            fox.pose = 'cold_2'
            fox.wig = round(math.sin(st * 26.0))
            if st + EPS >= 0.70:
                stage, sf = 'happy', 0
                fox.wig = 0.0
                fox.squish(3.5)
                fx.heart(fox.x + 2, fox.y - 18)
        else:
            if sf in (20, 44):
                fox.squish(2.6)
            fox.pose = 'happy_0' if int(st * 1.7) % 2 == 0 else 'happy_1'
        frames.append(compose_frame(cv, fox, fx))
    save_gif(frames, 'fox_cold_warm', stage)


# 深夜犯困拍暗蘑菇，跳进树洞蜷睡。
def make_sleep_night():
    bg_bright = load_room('room_night_on_open_bright.png', time='night', mush_bright=True)
    bg_dim = load_room('room_night_on_open_dim.png', time='night', mush_bright=False)
    fox = Fox(64, 81, face=1, pose='drowsy_0')
    fx, amb = Fx(5), Ambient(5)
    frames = []
    stage, sf = 'drowsy', 0
    dim_t = None
    for f in range(268):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        if dim_t is None:
            cv = bg_bright.copy()
            ml = 1.0
        else:
            k = min(1.0, (sec - dim_t) / 1.0)
            cv = Image.blend(bg_bright, bg_dim, k)
            ml = 1.0 - k
        amb.step_and_draw(cv, fx, sec, mush_bright=(ml > 0.4), star_t=0.40, gh_glow=True)

        if stage == 'drowsy':
            fox.pose = 'drowsy_0' if st < 0.75 else ('drowsy_1' if st < 1.50 else 'drowsy_2')
            if sf in (15, 30):
                fox.squish(1.6)
            if st + EPS >= 2.10:
                stage, sf = 'to_mush', 0
        elif stage == 'to_mush':
            if fox.step_hop_to(45, 81, 'dozy'):
                stage, sf = 'tap_mush', 0
                fox.face = -1
        elif stage == 'tap_mush':
            fox.pose = 'reach_0' if st < 0.28 else 'reach_1'
            if st + EPS >= 0.30 and dim_t is None:
                dim_t = sec
                fox.squish(2.4)
            if st + EPS >= 0.80:
                stage, sf = 'into_den', 0
                fox.start_jump(23, 80, dur=0.46, h=9.0, pose='walk_1')
        elif stage == 'into_den':
            if fox.step_jump(fx):
                stage, sf = 'settle', 0
                fox.face = 1
                fox.pose = 'sit_0'
        elif stage == 'settle':
            fox.pose = 'drowsy_2' if st > 0.40 else 'sit_0'
            if st + EPS >= 0.85:
                stage, sf = 'sleep', 0
                fox.state = 'sleep'
        else:
            fox.state = 'sleep'
            fox.pose = 'sleep_0' if int(st * 0.9) % 2 == 0 else 'sleep_1'
            if sf in (10, 34):
                fx.z(26, 68)

        frames.append(compose_frame(cv, fox, fx, mush_bright=ml, shadow=(stage != 'sleep')))
    save_gif(frames, 'fox_sleep_night', stage)


# 鼠标拎起惯性摆动，抛落抖毛理围巾后再摸头开心。
def make_held_happy():
    bg = load_room('room_night_on_open_bright.png', time='night')
    fox = Fox(64, 81, face=1, pose='sit_0')
    fx, amb = Fx(6), Ambient(6)
    frames = []
    stage, sf = 'wait', 0
    cur_x, cur_y = 92.0, 22.0
    pat_x0, pat_y0 = 64.0, 34.0
    show_cur = True
    for f in range(256):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, gh_glow=True)
        fox.wig = 0.0

        if stage == 'wait':
            fox.pose = 'sit_1' if 0.30 < st < 0.46 else 'sit_0'
            k = smoothstep(st / 0.65)
            cur_x = 92.0 + (60.0 - 92.0) * k
            cur_y = 22.0 + (69.0 - 22.0) * k
            if st + EPS >= 0.75:
                stage, sf = 'tug', 0
                fox.state = 'tug'
                fox.pose = 'sit_2'
        elif stage == 'tug':
            k = smoothstep(st / 0.20)
            cur_x = 60.0
            cur_y = 69.0 - 2.5 * k
            fox.sq = -0.14 * k
            if st + EPS >= 0.20:
                stage, sf = 'held', 0
                fx.dust(fox.x, 81.0, 2)
                fox.start_grab(cur_x, cur_y, pose='held_0', ground=81.0)
        elif stage == 'held':
            if st < 0.65:
                k = smoothstep(st / 0.65)
                cur_x = 60.0 + (45.0 - 60.0) * k
                cur_y = 66.5 + (28.0 - 66.5) * k
            elif st < 1.50:
                k = smoothstep((st - 0.65) / 0.85)
                cur_x = 45.0 + (75.0 - 45.0) * k
                cur_y = 28.0 + (26.0 - 28.0) * k
            elif st < 2.10:
                cur_x, cur_y = 75.0, 26.0
            else:
                k = smoothstep((st - 2.10) / 0.25)
                cur_x = 75.0 + (65.0 - 75.0) * k
                cur_y = 26.0 + (32.0 - 26.0) * k
            fox.step_held(cur_x, cur_y)
            fox.pose = 'held_0' if st < 0.85 else ('held_1' if st < 1.65 else 'held_2')
            if st + EPS >= 2.35:
                stage, sf = 'fall', 0
                pat_x0, pat_y0 = cur_x, cur_y
                fox.release_throw(ground=81.0, extra_vx=-8.0, extra_vy=6.0)
        elif stage == 'fall':
            k = ease_out(min(1.0, st / 0.25))
            cur_x = pat_x0 - 4.0 * k
            cur_y = pat_y0 + 3.0 * k
            fox.vy += GRAV * DT
            fox.x += fox.vx * DT
            fox.y += fox.vy * DT
            fox.lift = max(0.0, fox.ground - fox.y)
            if fox.y >= fox.ground:
                fox.y = fox.ground
                fox.lift = 0.0
                if fox.vy > 45.0:
                    fox.squish(min(9.5, fox.vy / 22.0))
                    fx.dust(fox.x, fox.ground, 5)
                    fox.vy = -fox.vy * 0.48
                    fox.vx *= 0.72
                else:
                    fox.vx = fox.vy = 0.0
                    fox.state = 'idle'
                    fox.pose = 'settle_0'
                    fox.squish(2.5)
                    pat_x0, pat_y0 = cur_x, cur_y
                    stage, sf = 'shake', 0
        elif stage == 'shake':
            fox.pose = 'settle_0' if (sf // 2) % 2 == 0 else 'settle_1'
            fox.wig = round(math.sin(sf * 1.5)) * 0.9
            k = smoothstep(st / 0.85)
            cur_x = lerp(pat_x0, fox.x + 14.0, k)
            cur_y = lerp(pat_y0, fox.y - 26.0, k)
            if sf in (3, 10):
                fx.fur(fox.x, fox.y - 9, 3)
            if st + EPS >= 0.85:
                stage, sf = 'fix_scarf', 0
                pat_x0, pat_y0 = cur_x, cur_y
                fox.wig = 0.0
                fox.pose = 'settle_2'
                fox.squish(1.8)
        elif stage == 'fix_scarf':
            fox.pose = 'settle_2' if st < 0.70 else 'settle_3'
            if sf == 14:
                fox.squish(1.5)
                fx.sparkle(fox.x + 3, fox.y - 7, 1)
            if st + EPS >= 1.15:
                stage, sf = 'pat', 0
        elif stage == 'pat':
            k = smoothstep(st / 0.48)
            cur_x = pat_x0 + (fox.x - 2 - pat_x0) * k
            cur_y = pat_y0 + (fox.y - 22 - pat_y0) * k
            if st + EPS >= 0.52:
                pat_t = st - 0.52
                cur_y += 2 if int(pat_t * 2.0) % 2 == 0 else 0
                if sf in (12, 31):
                    fox.squish(4.8)
                    fx.heart(fox.x - 1, fox.y - 21)
                fox.pose = 'happy_0' if int(pat_t * 2.0) % 2 == 0 else 'happy_1'
            if st + EPS >= 2.05:
                stage, sf = 'happy_end', 0
                show_cur = False
                fox.squish(2.4)
        else:
            if sf in (18, 38):
                fox.squish(2.6)
            fox.pose = 'happy_0' if int(st * 1.7) % 2 == 0 else 'happy_1'

        cur = (cur_x, cur_y) if show_cur else None
        frames.append(compose_frame(cv, fox, fx, shadow=True, oy_frac=(0.25 if stage == 'held' else 1.0), cursor=cur))
    save_gif(frames, 'fox_held_happy', stage)


# 拎起四种神态的惯性拖拽反应，以及落地抖毛和理正围巾。
def make_held_reactions():
    bg = load_room('room_night_on_open_bright.png', time='night')
    fox = Fox(62, 81, face=1, pose='sit_0')
    fx, amb = Fx(9), Ambient(9)
    frames = []
    modes = ('hug', 'freeze', 'teary', 'doze')
    durs = (1.50, 1.40, 1.55, 1.75)
    mi = 0
    stage, sf = 'wait', 0
    cur_x, cur_y = 86.0, 22.0
    rel_x, rel_y = 58.0, 34.0
    show_cur = True
    for f in range(252):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, gh_glow=True)
        fox.wig = 0.0

        if stage == 'wait':
            fox.pose = 'sit_1' if 0.18 < st < 0.34 else 'sit_0'
            k = smoothstep(st / 0.45)
            cur_x = 86.0 + (58.0 - 86.0) * k
            cur_y = 22.0 + (69.0 - 22.0) * k
            if st + EPS >= 0.55:
                stage, sf = 'tug', 0
                fox.state = 'tug'
                fox.pose = 'sit_2'
        elif stage == 'tug':
            k = smoothstep(st / 0.20)
            cur_x = 58.0
            cur_y = 69.0 - 2.5 * k
            fox.sq = -0.14 * k
            if st + EPS >= 0.20:
                stage, sf = 'held', 0
                fx.dust(fox.x, 81.0, 2)
                fox.start_grab(cur_x, cur_y, pose='held_hug_0', ground=81.0)
        elif stage == 'held':
            mkey = modes[mi]
            cfg = HELD_REACTIONS[mkey]
            breath = 0.0
            if mkey == 'hug':
                if st < 0.60:
                    k = smoothstep(st / 0.60)
                    cur_x = 58.0 + (42.0 - 58.0) * k
                    cur_y = 66.5 + (29.0 - 66.5) * k
                elif st < 1.15:
                    k = smoothstep((st - 0.60) / 0.55)
                    cur_x = 42.0 + (48.0 - 42.0) * k
                    cur_y = 29.0
                else:
                    k = smoothstep((st - 1.15) / 0.35)
                    cur_x = 48.0 + (44.0 - 48.0) * k
                    cur_y = 29.0
            elif mkey == 'freeze':
                cur_x, cur_y = 44.0, 29.0
            elif mkey == 'teary':
                k = smoothstep(st / 0.70)
                cur_x = 44.0 + (47.0 - 44.0) * k
                cur_y = 29.0 + (26.0 - 29.0) * k
            else:
                if st < 1.45:
                    k = smoothstep(st / 0.55)
                    cur_x = 47.0
                    cur_y = 26.0 + (30.0 - 26.0) * k
                    if st > 0.70:
                        breath = math.sin(st * 2.2) * 0.045
                else:
                    k = smoothstep((st - 1.45) / 0.30)
                    cur_x = 47.0 + (58.0 - 47.0) * k
                    cur_y = 30.0 + (34.0 - 30.0) * k

            fox.step_held(cur_x, cur_y, breath=breath)
            if mkey == 'freeze':
                fox.pose = cfg['poses'][1] if sf >= 6 else cfg['poses'][0]
                fox.wig = round(math.sin(st * 34.0)) * 0.3 if 6 <= sf <= 14 else 0.0
            elif mkey == 'doze':
                fox.pose = cfg['poses'][1] if sf >= 14 else cfg['poses'][0]
            else:
                fox.pose = cfg['poses'][(sf // cfg['period']) % 2]

            if sf == 5 and cfg['glyph']:
                getattr(fx, cfg['glyph'])(fox.x + 2, fox.y - 10)
            if mkey == 'hug' and sf == 14:
                fx.sweat(fox.x - 5, fox.y - 8)
            elif mkey == 'teary' and sf in (12, 24):
                fx.tear(fox.x + 3, fox.y + 1)
            elif mkey == 'doze' and sf == 20:
                fx.z(fox.x + 3, fox.y - 8)

            if st + EPS >= durs[mi]:
                mi += 1
                sf = 0
                if mi >= len(modes):
                    stage = 'fall'
                    rel_x, rel_y = cur_x, cur_y
                    fox.release_throw(ground=81.0, extra_vx=4.0, extra_vy=6.0)
        elif stage == 'fall':
            if st < 0.35:
                k = ease_out(st / 0.35)
                cur_x = lerp(rel_x, rel_x + 18.0, k)
                cur_y = lerp(rel_y, rel_y - 12.0, k)
            else:
                show_cur = False
            fox.vy += GRAV * DT
            fox.x += fox.vx * DT
            fox.y += fox.vy * DT
            fox.lift = max(0.0, fox.ground - fox.y)
            if fox.y >= fox.ground:
                fox.y = fox.ground
                fox.lift = 0.0
                if fox.vy > 45.0:
                    fox.squish(min(9.5, fox.vy / 22.0))
                    fx.dust(fox.x, fox.ground, 5)
                    fox.vy = -fox.vy * 0.48
                    fox.vx *= 0.72
                else:
                    fox.vx = fox.vy = 0.0
                    fox.state = 'idle'
                    fox.pose = 'settle_0'
                    fox.squish(2.4)
                    show_cur = False
                    stage, sf = 'shake', 0
        elif stage == 'shake':
            fox.pose = 'settle_0' if (sf // 2) % 2 == 0 else 'settle_1'
            fox.wig = round(math.sin(sf * 1.5)) * 0.9
            if sf in (3, 10):
                fx.fur(fox.x, fox.y - 9, 3)
            if st + EPS >= 0.90:
                stage, sf = 'fix_scarf', 0
                fox.wig = 0.0
                fox.pose = 'settle_2'
                fox.squish(1.8)
        elif stage == 'fix_scarf':
            fox.pose = 'settle_2'
            if sf == 10:
                fox.squish(1.5)
            if st + EPS >= 1.10:
                stage, sf = 'done', 0
                fox.pose = 'settle_3'
                fox.squish(2.2)
                fx.sparkle(fox.x + 3, fox.y - 8, 1)
                fx.heart(fox.x + 2, fox.y - 17)
        else:
            fox.pose = 'settle_3' if st < 1.00 else 'sit_0'

        cur = (cur_x, cur_y) if show_cur else None
        frames.append(compose_frame(cv, fox, fx, shadow=True, oy_frac=(0.25 if stage == 'held' else 1.0), cursor=cur))
    save_gif(frames, 'fox_held_reactions', stage)


# 回树洞轻拽互动并互换围巾。
def make_swap_scarf():
    bg = room.render_room('night', True, 'open', True, with_fox=False, scarf_key=None, with_food=True).convert('RGBA')
    fox = Fox(50, 81, face=-1, pose='sit_0', scarf='blue')
    stump_scarf = 'plum'
    fx, amb = Fx(7), Ambient(7)
    frames = []
    stage, sf = 'think', 0
    swapped = False
    for f in range(280):
        sec = f * DT
        sf += 1
        st = sf * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, star_t=1.2, gh_glow=True)
        s_dy = 0

        if stage == 'think':
            fox.pose = 'sit_2' if st > 0.45 else ('sit_1' if 0.22 < st < 0.36 else 'sit_0')
            if sf == 10:
                fx.dots(fox.x - 4, fox.y - 17)
            if sf == 22:
                fox.squish(2.0)
                fx.exclaim(fox.x - 2, fox.y - 17)
            if st + EPS >= 1.35:
                stage, sf = 'to_stump', 0
        elif stage == 'to_stump':
            if fox.step_hop_to(35, 81, 'hop'):
                stage, sf = 'hop_in', 0
                fox.start_jump(23, 80, dur=0.42, h=6.5, pose='walk_1')
        elif stage == 'hop_in':
            if fox.step_jump(fx):
                stage, sf = 'sniff_scarf', 0
                fox.face = -1
                fox.pose = 'sniff_0'
        elif stage == 'sniff_scarf':
            fox.pose = 'sniff_0' if st < 0.35 else ('sniff_1' if st < 0.78 else 'sniff_2')
            if sf == 8:
                fox.squish(1.6)
            if st + EPS >= 1.05:
                stage, sf = 'tug_scarf', 0
        elif stage == 'tug_scarf':
            fox.pose = 'reach_0' if st < 0.25 else ('reach_1' if st < 0.85 else 'groom_0')
            if (0.30 <= st <= 0.46) or (0.58 <= st <= 0.74):
                s_dy = -1
            if sf in (6, 12):
                fox.squish(2.2)
                fx.sparkle(22, 77, 2)
            if st + EPS >= 1.05:
                stage, sf = 'swap_hop', 0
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
                stage, sf = 'admire', 0
        elif stage == 'admire':
            fox.pose = 'groom_0' if st < 0.35 else ('groom_1' if st < 0.72 else 'happy_0')
            if sf == 14:
                fox.squish(2.0)
                fx.sparkle(26, 72, 2)
            if st + EPS >= 1.05:
                stage, sf = 'hop_out', 0
                fox.start_jump(41, 81, dur=0.44, h=7.5, pose='walk_1')
        elif stage == 'hop_out':
            if fox.step_jump(fx):
                stage, sf = 'to_rug', 0
        elif stage == 'to_rug':
            if fox.step_hop_to(58, 81, 'hop'):
                stage, sf = 'show_off', 0
                fox.squish(2.4)
                fx.heart(fox.x + 2, fox.y - 18)
        else:
            if sf in (18, 38):
                fox.squish(2.4)
            fox.pose = 'happy_0' if st < 0.55 else ('happy_1' if st < 1.10 else 'sit_2')

        draw_stump_scarf_1x(cv, stump_scarf, dy=s_dy, time='night', mush_bright=True, tree_on=True, curt='open')
        frames.append(compose_frame(cv, fox, fx, shadow=(stage not in ('sniff_scarf', 'tug_scarf', 'swap_hop', 'admire'))))
    save_gif(frames, 'fox_swap_scarf', stage, extra_scarves=SCARF_ORDER)


# 吃饼干，喝热可可和物品补充剧本。
def make_eat_drink():
    bg = load_room('room_night_on_open_bright.png', time='night', with_food=False)
    jug_shell = load('cocoa_jug_shell.png')
    jug_fill = load('cocoa_jug_fill.png')
    cocoa_empty = load('cocoa_0.png')
    cookie_im = load('cookie_one.png')

    fox = Fox(59, 80, face=1, pose='sit_0')
    fx, amb = Fx(31), Ambient(31)
    mug = PropBody(5, 4, MUG_HOME[0], MUG_HOME[1], grav=310.0, bounce=0.08, min_vy=120.0, damp_x=0.25, weight_sag=0.9)
    plate_cnt = 3
    plate_hop = 0.0
    plate_ox = 0.0
    cocoa_lvl = 2
    mug_on_rug = False
    mug_pick = [70.5, 42.0]
    cookie = None
    cookie_scoop = None
    refill_ck = None
    jug_t = None
    plate_refill_t = None
    crumb_cols = ((244, 200, 120), (90, 42, 18), (212, 136, 62))
    frames = []

    for f in range(404):
        sec = f * DT
        fox.t += DT
        cv = bg.copy()
        amb.step_and_draw(cv, fx, sec, star_t=1.0, steam_on=False, gh_glow=True)

        if cocoa_lvl > 0 and mug.state == 'rest' and jug_t is None:
            interval = 14 if cocoa_lvl == 2 else 22
            if f % interval == 4:
                mx_d, my_d = mug.draw_pos()
                fx.add(
                    mx_d + 1.5 + fx.rng.uniform(-0.6, 0.6), my_d - 1.0,
                    vy=-2.5, sway=0.06, life=1.15, fade_in=0.20,
                    color=(255, 248, 240), alpha=(0.48 if cocoa_lvl == 2 else 0.30),
                    layer=('front' if mug_on_rug else 'back'),
                )

        if plate_hop > 0.0:
            plate_hop = max(0.0, plate_hop - DT)
        cur_pos = None

        # 开场眨眼。
        if f < 10:
            fox.pose = 'sit_1' if 4 <= f < 7 else 'sit_0'

        # 捏起饼干落到地毯。
        elif f < 66:
            if f < 24:
                p = smoothstep((f - 10) / 14.0)
                cur_pos = (lerp(88.0, 76.5, p), lerp(28.0, 41.8, p))
                fox.pose = 'sniff_0' if f >= 20 else 'sit_0'
            elif f < 29:
                k = ease_out((f - 24) / 4.0)
                if f == 24:
                    plate_cnt = 2
                    plate_hop = 0.10
                    cookie = PropBody(3, 3, 74.5, 40.6, grav=260.0, bounce=0.24, min_vy=52.0, damp_x=0.52, weight_sag=0.2)
                    cookie.state = 'held'
                cookie.x = lerp(74.5, 73.8, k)
                cookie.y = lerp(40.6, 38.5, k)
                cur_pos = (cookie.x + 2.0, cookie.y + 1.2)
                fox.pose = 'sniff_1'
            elif f < 49:
                p = smoothstep((f - 29) / 20.0)
                tx = lerp(73.8, 67.5, p) + math.sin(p * math.pi) * 2.0
                ty = lerp(38.5, 70.5, p) - math.sin(p * math.pi) * 2.5
                cur_pos = (tx + 2.0, ty + 1.2)
                k_f = min(1.0, DT * 16.0)
                cookie.vx = (tx - cookie.x) / DT
                cookie.vy = (ty - cookie.y) / DT
                cookie.x += (tx - cookie.x) * k_f
                cookie.y += (ty - cookie.y) * k_f
                fox.pose = 'sniff_1' if f < 42 else 'sniff_0'
            elif f < 52:
                cur_pos = (cookie.x + 2.0, cookie.y + 1.2)
                cookie.vx = cookie.vy = 0.0
                fox.pose = 'sniff_0'
            else:
                if f == 52:
                    cookie.state = 'fall'
                    cookie.floor_y = 80.0
                    cookie.on_rug = True
                    cookie.vx = 0.0
                    cookie.vy = 6.0
                p = smoothstep((f - 52) / 14.0)
                cur_pos = (lerp(69.5, 86.0, p), lerp(71.7, 56.0, p))
                fox.pose = 'reach_0' if f >= 60 else 'sniff_0'

        # 凑近捧起并三口吃完曲奇。
        elif f < 138:
            fox.wig = 0.0
            if f == 66:
                fox.start_mini_hop(62.5, 80.0, dur=0.22, h=2.6, keep_face=True)
            if f < 73:
                if fox.state == 'jump':
                    fox.step_jump(fx)
                else:
                    fox.pose = 'reach_0'
            elif f < 77:
                fox.pose = 'reach_1'
                if f == 73 and cookie is not None:
                    cookie_scoop = {'sx': cookie.x, 'sy': cookie.y, 't': 0.0, 'dur': 0.20}
                    cookie = None
                    fox.squish(1.1)
            elif f < 84:
                fox.pose = 'eat_0'
                if f == 77:
                    cookie_scoop = None
                    fox.squish(-0.8)
            elif f < 91:
                fox.pose = 'eat_1'
                if f == 84:
                    fox.squish(2.2)
                    fox.wig = 0.5
                    fx.crumb(fox.x + 6.5, fox.y - 6.0, 80.0, cols=crumb_cols, n=3, life=0.48, g=240.0)
            elif f < 98:
                fox.pose = 'eat_2'
                if f == 91:
                    fox.squish(1.1)
            elif f < 105:
                fox.pose = 'eat_1'
                if f == 98:
                    fox.squish(2.0)
                    fox.wig = 0.5
                    fx.crumb(fox.x + 6.5, fox.y - 6.0, 80.0, cols=crumb_cols, n=3, life=0.48, g=240.0)
            elif f < 112:
                fox.pose = 'eat_2'
                if f == 105:
                    fox.squish(1.1)
            elif f < 124:
                fox.pose = 'chew_0' if f < 118 else 'chew_1'
                if f == 112:
                    fox.squish(1.6)
                    fx.crumb(fox.x + 6.0, fox.y - 6.0, 80.0, cols=crumb_cols, n=2, life=0.42, g=240.0)
            else:
                fox.pose = 'happy_0' if f < 133 else 'sit_0'
                if f == 124:
                    fox.squish(1.6)
                    fx.add(fox.x + 2, fox.y - 17, vy=-4.8, life=1.15, sway=0.12, glyph='heart')

        # 端下热可可杯到地毯。
        elif f < 202:
            if f == 138:
                fox.start_mini_hop(59.0, 80.0, dur=0.22, h=2.4, keep_face=True)
            if fox.state == 'jump':
                fox.step_jump(fx)
            if f < 152:
                p = smoothstep((f - 138) / 14.0)
                cur_pos = (lerp(86.0, MUG_HOME[0] + 4.1, p), lerp(56.0, MUG_HOME[1] + 3.0, p))
                if fox.state != 'jump':
                    fox.pose = 'sit_0'
            elif f < 158:
                k = ease_out((f - 152) / 5.0)
                if f == 152:
                    mug_pick = [mug.x + 2.5, mug.y + 2.0]
                    mug.pick_up(mug_pick[0], mug_pick[1])
                    mug_on_rug = True
                cy_u = lerp(mug_pick[1], mug_pick[1] - 2.0, k)
                mug.follow(mug_pick[0], cy_u, DT)
                cur_pos = (mug_pick[0] + 1.6, cy_u + 1.0)
                fox.pose = 'sniff_1'
            elif f < 180:
                p = smoothstep((f - 158) / 22.0)
                cx = lerp(mug_pick[0], 71.5, p) + math.sin(p * math.pi) * 2.0
                cy = lerp(mug_pick[1] - 2.0, 71.5, p) - math.sin(p * math.pi) * 2.0
                cur_pos = (cx + 1.6, cy + 1.0)
                mug.follow(cx, cy, DT)
                fox.pose = 'sniff_1' if f < 174 else 'sniff_0'
            elif f < 183:
                cur_pos = (73.1, 72.5)
                mug.follow(71.5, 71.5, DT)
                fox.pose = 'sniff_0'
            else:
                if f == 183:
                    mug.release(floor_y=80.0, on_rug=True, vx_mul=0.20, vy_mul=0.25)
                p = smoothstep((f - 183) / 14.0)
                if f < 197:
                    cur_pos = (lerp(73.1, 88.0, p), lerp(72.5, 64.0, p))
                fox.pose = 'sniff_0'

        # 凑近两口喝空热可可。
        elif f < 266:
            if f == 202:
                fox.start_mini_hop(62.5, 80.0, dur=0.22, h=2.6, keep_face=True)
            if f < 209:
                if fox.state == 'jump':
                    fox.step_jump(fx)
                else:
                    fox.pose = 'reach_0'
            elif f < 221:
                fox.pose = 'sip_0'
                if f == 209:
                    fox.squish(1.2)
                if f == 211:
                    cocoa_lvl = 1
                    mug.hop = 0.09
                    fx.droplet(mug.x + 2.0, mug.y)
            elif f < 234:
                fox.pose = 'sip_1'
                if f == 221:
                    fox.squish(1.2)
            elif f < 246:
                fox.pose = 'sip_0'
                if f == 234:
                    fox.squish(1.2)
                if f == 236:
                    cocoa_lvl = 0
                    mug.hop = 0.09
                    fx.droplet(mug.x + 2.0, mug.y)
            elif f < 255:
                fox.pose = 'sip_1'
                if f == 246:
                    fox.squish(1.3)
            else:
                fox.pose = 'happy_0' if f < 261 else 'happy_1'
                if f == 255:
                    fox.squish(1.6)
                    fx.add(fox.x + 2, fox.y - 17, vy=-4.8, life=1.15, sway=0.12, glyph='heart')

        # 空杯放回矮柜。
        elif f < 322:
            if f == 266:
                fox.start_mini_hop(59.0, 80.0, dur=0.22, h=2.4, keep_face=True)
            if fox.state == 'jump':
                fox.step_jump(fx)
            if f < 278:
                p = smoothstep((f - 266) / 12.0)
                cur_pos = (lerp(88.0, mug.x + 4.1, p), lerp(64.0, mug.y + 3.0, p))
                if fox.state != 'jump':
                    fox.pose = 'sit_0'
            elif f < 283:
                k = ease_out((f - 278) / 4.0)
                if f == 278:
                    mug_pick = [mug.x + 2.5, mug.y + 2.0]
                    mug.pick_up(mug_pick[0], mug_pick[1])
                cy_u = lerp(mug_pick[1], mug_pick[1] - 2.0, k)
                mug.follow(mug_pick[0], cy_u, DT)
                cur_pos = (mug_pick[0] + 1.6, cy_u + 1.0)
                fox.pose = 'sniff_0'
            elif f < 303:
                p = smoothstep((f - 283) / 20.0)
                cx = lerp(mug_pick[0], MUG_HOME[0] + 2.5, p) - math.sin(p * math.pi) * 2.0
                cy = lerp(mug_pick[1] - 2.0, MUG_HOME[1] - 1.5, p) - math.sin(p * math.pi) * 2.0
                cur_pos = (cx + 1.6, cy + 1.0)
                mug.follow(cx, cy, DT)
                fox.pose = 'sniff_1'
            elif f < 306:
                cur_pos = (MUG_HOME[0] + 4.1, MUG_HOME[1] - 0.5)
                mug.follow(MUG_HOME[0] + 2.5, MUG_HOME[1] - 1.5, DT)
                fox.pose = 'sniff_1'
            else:
                if f == 306:
                    mug.release(floor_y=44.0, on_rug=False, vx_mul=0.0, vy_mul=0.20)
                    mug_on_rug = False
                p = smoothstep((f - 306) / 14.0)
                if f < 320:
                    cur_pos = (lerp(MUG_HOME[0] + 4.1, 88.0, p), lerp(MUG_HOME[1] - 0.5, 28.0, p))
                fox.pose = 'sit_2'

        # 玻璃壶续杯与饼干补满。
        elif f < 388:
            if f == 324:
                jug_t = 0.0
            if f == 358:
                plate_refill_t = 0.0
            if f < 356:
                fox.pose = 'sniff_0' if f < 340 else 'sniff_1'
            elif f < 378:
                fox.pose = 'sit_2'
            else:
                fox.pose = 'happy_0'
                if f == 378:
                    fox.squish(1.8)
        else:
            fox.pose = 'sit_1' if 392 <= f < 396 else 'sit_0'

        def on_mug_land(hit_vy, bounced):
            if mug.on_rug:
                fx.dust(mug.x + 2.5, mug.bottom(), 2)
                if cocoa_lvl > 0 and hit_vy > 60.0:
                    fx.droplet(mug.x + 2.0, mug.y)
            else:
                fx.dust(mug.x + 2.5, mug.bottom(), 1)

        mug.step(DT, on_land=on_mug_land)
        if cookie is not None:
            def on_cookie_land(hit_vy, bounced):
                if bounced:
                    fx.crumb(cookie.x + 1.0, cookie.y + 1.0, cookie.floor_y, cols=crumb_cols, n=1, life=0.38, g=200.0)
            cookie.step(DT, on_land=on_cookie_land)

        if cookie_scoop is not None:
            cookie_scoop['t'] += DT
            if cookie_scoop['t'] >= cookie_scoop['dur']:
                cookie_scoop = None

        jug_prog = None
        jug_alpha = 0.0
        jug_pour = False
        if jug_t is not None:
            jug_t += DT
            if jug_t >= 1.48:
                cocoa_lvl = 2
                mug.hop = 0.09
                jug_t = None
                fx.add(MUG_HOME[0] + 2, MUG_HOME[1] - 1, vy=-2.8, sway=0.06, life=1.0, fade_in=0.18,
                       color=(255, 248, 240), alpha=0.55, layer='back')
            else:
                jug_alpha = ease_out(jug_t / 0.22) * ease_out((1.48 - jug_t) / 0.28)
                jug_prog = smoothstep((jug_t - 0.22) / 0.78) if jug_t > 0.22 else 0.0
                jug_pour = 0.18 <= jug_t <= 1.02

        plate_ox = 0.0
        if plate_refill_t is not None:
            plate_refill_t += DT
            if plate_refill_t < 0.34:
                p = plate_refill_t / 0.34
                plate_ox = math.sin(p * math.pi * 4.0) * (1.0 - p) * 1.1
            if abs(plate_refill_t - 0.24) < DT * 0.55:
                refill_ck = {'t': 0.0, 'dur': 0.24}
            if plate_refill_t >= 0.90:
                plate_cnt = 3
                plate_refill_t = None

        if refill_ck is not None:
            refill_ck['t'] += DT
            if refill_ck['t'] >= refill_ck['dur']:
                refill_ck = None
                plate_cnt = 3
                plate_hop = 0.09
                for wx in (74.5, 76.5):
                    fx.add(wx, 40.0, vy=-3.0, sway=0.06, life=0.60, fade_in=0.16,
                           color=(255, 246, 232), alpha=0.50, layer='back')

        draw_lit_overlay_1x(
            cv, load(f'plate_{plate_cnt}.png'), PLATE_HOME,
            dx=plate_ox, dy=(-1.0 if plate_hop > 0.04 else 0.0), with_shadow=False,
        )
        if refill_ck is not None:
            p = refill_ck['t'] / refill_ck['dur']
            ry = lerp(36.0, 40.4, p * p)
            draw_lit_overlay_1x(cv, cookie_im, (74.5, ry), alpha=ease_out(p / 0.35), with_shadow=False)
        if not mug_on_rug:
            mx_d, my_d = mug.draw_pos()
            if mug.state != 'rest':
                draw_prop_shadow(cv, mx_d + 2.5, 4, 44.0, max(0.0, 44.0 - (my_d + 4.0)))
            mug_im = compose_pouring_mug(cocoa_empty, jug_prog) if jug_prog is not None else load(f'cocoa_{cocoa_lvl}.png')
            draw_lit_overlay_1x(cv, mug_im, (mx_d, my_d), with_shadow=False)

        if jug_t is not None and jug_alpha > 0.02:
            jx, jy = 69, 33
            if jug_pour:
                s_in = min(1.0, (jug_t - 0.18) / 0.10)
                s_out = max(0.0, 1.0 - max(0.0, jug_t - 0.90) / 0.12)
                y0 = jy + 3
                y1 = int(round(lerp(y0, MUG_HOME[1], s_in)))
                px = cv.load()
                for sy in range(y0, y1 + 1):
                    col = (154, 90, 50) if (sy + f) % 2 == 0 else (112, 60, 32)
                    blend_px(px, 69, sy, col, 0.94 * s_out)
            draw_lit_overlay_1x(cv, compose_jug_level(jug_shell, jug_fill, 1.0 - jug_prog), (jx, jy),
                                alpha=jug_alpha, with_shadow=False)

        def draw_front_food(ov):
            if mug_on_rug:
                mx_d, my_d = mug.draw_pos()
                draw_prop_shadow(cv, mx_d + 2.5, 5, 80.0, max(0.0, 80.0 - (my_d + 4.0)), base_alpha=0.30)
                draw_lit_overlay_1x(ov, load(f'cocoa_{cocoa_lvl}.png'), (mx_d, my_d), with_shadow=False)
            if cookie is not None:
                cx_d, cy_d = cookie.draw_pos()
                draw_prop_shadow(cv, cx_d + 1.5, 3, 80.0, max(0.0, 80.0 - (cy_d + 3.0)), base_alpha=0.28)
                draw_lit_overlay_1x(ov, cookie_im, (cx_d, cy_d), with_shadow=False)
            if cookie_scoop is not None:
                p = smoothstep(cookie_scoop['t'] / cookie_scoop['dur'])
                sx_c = lerp(cookie_scoop['sx'], fox.x + 3.5, p)
                sy_c = lerp(cookie_scoop['sy'], fox.y - 7.5, p) - math.sin(p * math.pi) * 1.2
                draw_lit_overlay_1x(ov, cookie_im, (sx_c, sy_c), with_shadow=False)

        frames.append(compose_frame(cv, fox, fx, cursor=cur_pos, front_draw=draw_front_food))

    save_gif(
        frames, 'fox_eat_drink', 'done',
        extra_props=(
            'cocoa_2', 'cocoa_1', 'cocoa_0', 'plate_3', 'cookie_one',
            'cocoa_jug_shell', 'cocoa_jug_fill',
        ),
    )


SCENES = (
    make_daily,
    make_unbox_1,
    make_unbox_2,
    make_cocoa_globe,
    make_cold_warm,
    make_sleep_night,
    make_held_happy,
    make_held_reactions,
    make_swap_scarf,
    make_eat_drink,
)


if __name__ == '__main__':
    for fn in SCENES:
        fn()
    print('ok')
