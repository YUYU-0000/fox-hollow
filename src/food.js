// 餐具与食物，含热可可杯，饼干盘，散落曲奇和存档。
(() => {
  const { clamp, rnd } = Nest;
  const P = Nest.prop;
  const FX = Nest.foodFx;
  const B = Nest.room.BOUNDS;
  const CAB = B.cabinet;
  const RUG = B.rug;
  const MUG_HOME = { x: 68, y: 40 };
  const PLATE_HOME = { x: 73, y: 41 };
  const COOKIE_GRAV = 260;
  const MAX_FLOOR = 8;

  const MAT = {
    mug:   { grav: 310, bounce: 0.08, minVy: 120, dampX: 0.25, wall: 0.20, dust: 1, hop: 0.08 },
    plate: { grav: 290, bounce: 0.14, minVy: 95,  dampX: 0.35, wall: 0.28, dust: 2, hop: 0.09 },
  };
  const store = Nest.store('hollow.food');

  const mug = P.create('mug', 5, 4, MUG_HOME.x, MUG_HOME.y, { level: 2 });
  const plate = P.create('plate', 6, 3, PLATE_HOME.x, PLATE_HOME.y, { cookies: 3 });
  const items = [mug, plate];
  const floor = [];
  const food = { mug, plate, floor, carry: null, refillDay: 0, feedAt: () => false };

  const clampCookieX = (x) => clamp(x, B.wallL + 1, B.wallR - 2);
  const cookieOnSurfX = (x, s) => x >= s.x0 + 1 && x <= s.x1 - 1;
  function landingY(x, y) {
    for (const s of P.surfaces(false)) {
      if (cookieOnSurfX(x, s) && y <= s.top - 0.5) return s.top - 1;
    }
    if (P.onRugX(x) && y <= RUG.y) return RUG.y - 1;
    return Math.min(B.floorMax - 1, P.floorAt(x, y, 1.5));
  }

  function makeCookie(x, y, vx = 0, vy = 0, rest = false) {
    const cx = clampCookieX(x);
    const cy = rest ? clamp(y, B.shelf.top - 1, B.floorMax - 1) : y;
    const c = P.create('cookie', 3, 3, cx, cy, {
      vx, vy, rest, state: rest ? 'rest' : 'fall', at: landingY(cx, cy), fade: 1, fading: false, nudges: 0,
    });
    c.center = function center() { return { x: this.x, y: this.y }; };
    return c;
  }

  // 查找落点处是否已有静止饼干重叠，避免两块饼干堆叠悬空。
  function findCookieOverlap(c, tx, ty) {
    return floor.find((o) => o !== c && o.rest && !o.fading
      && Math.abs(o.x - tx) < 3.4 && Math.abs(o.y - ty) < 2.2) || null;
  }

  // 查找下落途中刚触碰到的下方静止饼干（用于首次触碰立刻顺滑弹开，不卡顿）。
  function findHitCookie(c) {
    return floor.find((o) => o !== c && o.rest && !o.fading
      && Math.abs(o.x - c.x) < 3.4 && c.y >= o.y - 2.4 && c.y <= o.y + 1.4) || null;
  }

  // 寻找同一台面/地板上最近的空位（用于多次弹开仍拥挤时的安全落位）。
  function findFreeCookieX(c, tx, ty, minX, maxX) {
    for (let step = 1; step <= 8; step++) {
      for (const dir of [1, -1]) {
        const cand = clamp(tx + dir * step * 3.5, minX, maxX);
        if (!findCookieOverlap(c, cand, ty)) return cand;
      }
    }
    return clamp(tx, minX, maxX);
  }

  // 选一个有空位的一侧直接弹开。
  function pickDeflectDir(c, o, minX, maxX) {
    if (Math.abs(c.x - o.x) >= 0.4) {
      const d = Math.sign(c.x - o.x);
      if ((d < 0 && o.x - minX >= 4.5) || (d > 0 && maxX - o.x >= 4.5)) return d;
      return -d;
    }
    const leftRoom = o.x - minX, rightRoom = maxX - o.x;
    const leftFree = leftRoom >= 4.5 && !findCookieOverlap(c, o.x - 5.5, o.y);
    const rightFree = rightRoom >= 4.5 && !findCookieOverlap(c, o.x + 5.5, o.y);
    if (leftFree && !rightFree) return -1;
    if (rightFree && !leftFree) return 1;
    return rightRoom >= leftRoom ? 1 : -1;
  }

  function addFloorCookie(x, y, vx = 0, vy = 0, rest = false) {
    const c = makeCookie(x, y, vx, vy, rest);
    floor.push(c);
    const active = floor.filter((k) => !k.fading);
    if (active.length > MAX_FLOOR) {
      const oldest = active.find((k) => k.rest && k !== c);
      if (oldest) oldest.fading = true;
    }
    return c;
  }

  // 本地存档读写。
  const save = () => store.save({
    mug: [Math.round(mug.x), Math.round(mug.y), mug.level],
    plate: [Math.round(plate.x), Math.round(plate.y), plate.cookies],
    floor: floor.filter((c) => c.rest && !c.fading).map((c) => [Math.round(c.x), Math.round(c.y)]),
    refillDay: food.refillDay,
  });

  const saved = store.load();
  if (saved && Array.isArray(saved.mug) && Array.isArray(saved.plate)) {
    [mug.x, mug.y, mug.level] = saved.mug;
    [plate.x, plate.y, plate.cookies] = saved.plate;
    for (const it of items) P.clampSaved(it);
    for (const [x, y] of (saved.floor || []).slice(-MAX_FLOOR)) {
      const cx0 = clampCookieX(x);
      const elev = P.surfaceYAt(cx0, y + 1, true);
      const cx = elev === B.winSill.top ? clamp(cx0, B.winSill.x0, B.winSill.x1) : cx0;
      const cy = elev != null ? elev - 1 : clamp(y, P.floorMinAt(cx, 1.5), B.floorMax - 1);
      floor.push(makeCookie(cx, cy, 0, 0, true));
    }
    food.refillDay = saved.refillDay || 0;
  }

  // 餐具操作接口。
  food.refillMug = (delay = 0) => FX.startMugRefill(mug, delay);
  food.refillPlate = () => FX.startPlateRefill(plate, save);
  food.refill = () => {
    const started = FX.startPlateRefill(plate, save);
    FX.startMugRefill(mug, started ? 0.55 : 0);
  };

  food.takeOne = () => {
    if (plate.cookies <= 0) return false;
    plate.cookies--;
    plate.hop = 0.10;
    save();
    return true;
  };

  food.sipOnce = () => {
    if (mug.level <= 0) return false;
    mug.level--;
    mug.hop = 0.09;
    Nest.fx.droplet(mug.x + 2, mug.y);
    save();
    return true;
  };

  food.onFloor = (it) => it.state === 'rest' && it.bottom() >= B.floorMin - 2;
  food.plateReady = () => plate.cookies > 0 && food.onFloor(plate) && !FX.isPlateBusy();
  food.mugReady = () => mug.level > 0 && food.onFloor(mug) && !FX.isMugBusy();
  food.floorCookie = () => floor.find((c) => c.rest && !c.fading && c.y >= B.floorMin - 2) || null;
  food.canEat = () => food.plateReady() || !!food.floorCookie();
  food.takeCarry = () => { const c = food.carry; food.carry = null; return c; };
  food.eatFloor = (c) => {
    const i = floor.indexOf(c);
    if (i < 0) return false;
    floor.splice(i, 1);
    save();
    return true;
  };
  food.scoopToPaws = (x, y, targetFn) => FX.scoopToPaws(x, y, targetFn);

  function settle(it, surfaceY, onRug = false, impactVy = 0) {
    const m = MAT[it.id];
    it.y = surfaceY - it.h;
    it.vy = 0;
    it.vx = 0;
    it.state = 'rest';
    if (onRug) {
      it.hop = 0;
      it.oy = clamp(impactVy * 0.008, 0.70, 1.25);
      it.ovy = 0;
      Nest.fx.dust(it.x + it.w / 2, it.bottom(), 2);
    } else {
      it.hop = m.hop;
      if (m.dust) Nest.fx.dust(it.x + it.w / 2, it.bottom(), m.dust);
    }
    if (it === mug && food.onFloor(mug)) Nest.emit('mugPlaced', mug);
    if (it === plate && food.onFloor(plate)) Nest.emit('platePlaced', plate);
    save();
  }

  // 餐具抓取与点击把手。
  const shake = { last: 0, dir: 0, t: 0, n: 0 };
  food.handles = items.map((it) => P.handle(it, {
    canHit: () => !(it === mug && FX.isMugBusy()) && !(it === plate && FX.isPlateBusy()),
    onPickUp() {
      if (it === plate) {
        FX.cancelPlate(plate, save);
        shake.last = Nest.hand.x; shake.dir = 0; shake.n = 0; shake.t = Nest.clock;
      }
      if (it === mug) FX.cancelMug(mug, save);
      Nest.emit('foodTaken', it);
    },
    onThrow(vx, vy) { it.floorY = P.drop(it, vx, vy); },
    onPoke() {
      if (it === mug) {
        if (FX.isMugBusy()) return;
        if (mug.level <= 0) return food.refillMug();
        it.hop = 0.12;
        return;
      }
      if (FX.isPlateBusy()) return;
      if (plate.cookies <= 0) return food.refillPlate();
      food.takeOne();
      food.carry = { x: plate.x + 2.5, y: plate.y + 0.5 };
    },
  }));

  food.cookieHandles = () => floor.filter((c) => !c.fading && c.state !== 'held' && !P.behindClosedCurtain(c)).map((c) => {
    const valid = () => floor.includes(c) && !c.fading && c.state !== 'held' && !P.behindClosedCurtain(c);
    return {
      item: c,
      valid,
      hit(px, py) { return valid() && Math.abs(px - c.x) <= 4 && Math.abs(py - c.y) <= 4; },
      center: () => ({ x: c.x, y: c.y }),
      pickUp() {
        c.state = 'held';
        c.rest = false;
        c.vx = c.vy = 0;
        P.still(c);
        c.ax = Nest.hand.x; c.ay = Nest.hand.y;
        Nest.emit('foodTaken', c);
      },
      throwAt(x, y, vx, vy) {
        P.still(c);
        c.x = clampCookieX(x);
        c.y = clamp(y, B.ceil, B.floorMax - 1);
        if (food.feedAt(x, y)) {
          const idx = floor.indexOf(c);
          if (idx >= 0) floor.splice(idx, 1);
          save();
          return;
        }
        c.state = 'fall';
        c.rest = false;
        c.nudges = 0;
        c.vx = clamp(vx * 0.60, -95, 95);
        c.vy = clamp(vy * 0.55, -110, 110);
        c.at = landingY(c.x, c.y);
      },
      poke() {
        if (c.state !== 'rest') return;
        c.state = 'fall';
        c.rest = false;
        c.nudges = 0;
        c.vx = rnd(-20, 20);
        c.vy = -42;
        c.at = landingY(c.x, c.y);
      },
    };
  });

  food.release = (x, y) => {
    if (!food.carry) return false;
    food.carry = null;
    if (food.feedAt(x, y)) return true;
    addFloorCookie(clampCookieX(x), clamp(y, B.ceil, B.floorMax - 1), 0, 6, false);
    return true;
  };

  food.cancelCarry = () => {
    if (!food.carry) return;
    const from = food.carry;
    food.carry = null;
    addFloorCookie(from.x, from.y, 0, 6, false);
  };

  let steamT = 0.4;

  function updateItems(dt, hand) {
    for (const it of items) {
      if (it.hop > 0) it.hop = Math.max(0, it.hop - dt);
      if (it.state === 'held') { P.follow(it, hand.x, hand.y, dt); continue; }
      P.relax(it, dt);
      if (it.state !== 'fall') continue;

      const m = MAT[it.id], before = it.bottom();
      it.vy += m.grav * dt;
      it.x += it.vx * dt;
      it.y += it.vy * dt;
      P.bounceWalls(it, m.wall);

      const cx = it.x + it.w / 2;
      const surf = P.catchSurface(it, before);
      if (surf != null) {
        const hitVy = it.vy;
        if (it === mug && mug.level > 0 && hitVy > 80) Nest.fx.droplet(cx, it.y);
        settle(it, surf, false, hitVy);
        continue;
      }

      const onRug = P.onRugX(cx) && before <= RUG.y + 1.5 && (it.floorY || B.floorDef) <= RUG.y + 1.5;
      const floorY = onRug ? RUG.y : Math.max(it.floorY || B.floorDef, P.floorMinAt(cx, it.w / 2));
      if (it.vy > 0 && it.bottom() >= floorY) {
        const hitVy = it.vy;
        it.y = floorY - it.h;
        if (it === mug && mug.level > 0 && hitVy > 65) Nest.fx.droplet(cx, it.y);
        if (it === plate && plate.cookies > 0 && hitVy > 95) Nest.fx.crumb(cx, it.y, floorY, 1);
        if (!onRug && hitVy > m.minVy) {
          it.vy = -hitVy * m.bounce;
          it.vx *= m.dampX;
          if (m.dust) Nest.fx.dust(cx, floorY, m.dust);
          continue;
        }
        settle(it, floorY, onRug, hitVy);
      }
    }

    // 热可可杯实时热气。
    if (mug.level > 0 && mug.state === 'rest' && !FX.isMugBusy()) {
      steamT -= dt;
      if (steamT <= 0) {
        steamT = mug.level === 2 ? rnd(0.65, 1.0) : rnd(1.0, 1.45);
        const layer = P.onWinSill(mug) ? 'sill' : food.onFloor(mug) ? 'front' : 'back';
        Nest.fx.wisp(mug.x + 1.5 + rnd(-0.6, 0.6), mug.y - 1, mug.level === 2 ? 0.48 : 0.30, layer);
      }
    }
  }

  function updateShake() {
    if (plate.state !== 'held' || Nest.clock - shake.t < 0.45) return;
    const x = Nest.hand.x, d = x - shake.last;
    if (Math.abs(d) < 6) return;
    const dir = Math.sign(d);
    shake.last = x;
    if (dir === shake.dir) return;
    const turned = shake.dir !== 0;
    shake.dir = dir;
    if (!turned) return;
    shake.n++;
    if (food.takeOne()) addFloorCookie(plate.x + 2.5, plate.y + 1, rnd(-16, 16), -14, false);
  }

  let ghostHover = 0;

  function updateCookies(dt, hand) {
    if (food.carry) {
      const k = Math.min(1, dt * 18);
      food.carry.x += (hand.x - food.carry.x) * k;
      food.carry.y += (hand.y - food.carry.y) * k;
      // 手拿饼干放到小幽灵身体任意部位直接进食；悬停在周围稍等也会自动喂食。
      if (Nest.gifts && Nest.gifts.hitsBody && Nest.gifts.hitsBody(food.carry.x, food.carry.y)) {
        const carried = food.takeCarry();
        ghostHover = 0;
        if (carried) Nest.gifts.feedCookie(carried.x, carried.y);
      } else if (Nest.gifts && Nest.gifts.canFeed && Nest.gifts.canFeed(food.carry.x, food.carry.y)) {
        ghostHover += dt;
        if (ghostHover >= 0.24) {
          const carried = food.takeCarry();
          ghostHover = 0;
          if (carried) Nest.gifts.feedCookie(carried.x, carried.y);
        }
      } else {
        ghostHover = 0;
      }
    } else {
      ghostHover = 0;
    }
    for (let i = floor.length - 1; i >= 0; i--) {
      const c = floor[i];
      if (c.fading) {
        c.fade -= dt * 1.6;
        if (c.fade <= 0) { floor.splice(i, 1); save(); }
        continue;
      }
      if (c.state === 'held') {
        if (!hand.holding || hand.holding.item !== c) {
          c.state = 'fall';
          c.rest = false;
          c.nudges = 0;
          c.vx = 0;
          c.vy = 6;
          c.at = landingY(clampCookieX(c.x), c.y);
        } else {
          P.follow(c, hand.x, hand.y, dt);
          c.x = hand.x;
          c.y = hand.y;
          // 拖着地板饼干放到小幽灵身体任意部位，立刻直接进食，不用特定移到它前面。
          if (Nest.gifts && Nest.gifts.hitsBody && Nest.gifts.hitsBody(c.x, c.y) && Nest.gifts.feedCookie(c.x, c.y)) {
            floor.splice(i, 1);
            hand.holding = null;
            hand.trail.length = 0;
            save();
            continue;
          }
          continue;
        }
      }
      P.relax(c, dt);
      if (c.rest) continue;
      const beforeY = c.y;
      c.vy += COOKIE_GRAV * dt;
      c.x += c.vx * dt;
      c.y += c.vy * dt;
      if (c.x < B.wallL + 1 || c.x > B.wallR - 2) { c.x = clampCookieX(c.x); c.vx = -c.vx * 0.45; }
      if (c.y < B.ceil && c.vy < 0) { c.y = B.ceil; c.vy = -c.vy * 0.45; }
      if (Nest.gifts && Nest.gifts.hitsBody && Nest.gifts.hitsBody(c.x, c.y, 2.0) && Nest.gifts.feedCookie(c.x, c.y)) {
        floor.splice(i, 1);
        save();
        continue;
      }

      let surf = null;
      if (c.vy > 0) {
        for (const s of P.surfaces(false)) {
          if (cookieOnSurfX(c.x, s) && beforeY <= s.top && c.y >= s.top - 1) { surf = s; break; }
        }
      }
      const onRug = surf == null && P.onRugX(c.x) && beforeY <= RUG.y + 0.5 && c.at <= RUG.y;
      const floorTarget = Math.min(B.floorMax - 1, P.floorAt(c.x, c.at, 1.5));
      const targetY = surf != null ? surf.top - 1 : (onRug ? RUG.y - 1 : floorTarget);

      // 下落途中一碰到另一块静止饼干，立刻顺势自然弹开，绝不先卡住再挪动。
      if (c.vy > 0) {
        const hitCookie = findHitCookie(c);
        if (hitCookie && (c.nudges || 0) < 3) {
          const minX = surf ? surf.x0 + 1 : B.wallL + 1;
          const maxX = surf ? surf.x1 - 1 : B.wallR - 2;
          const dir = pickDeflectDir(c, hitCookie, minX, maxX);
          const hitVy = Math.max(c.vy, 50);
          c.y = Math.min(c.y, hitCookie.y - 1.5);
          c.vx = dir * clamp(20 + hitVy * 0.09, 22, 33);
          c.vy = -clamp(hitVy * 0.30, 30, 44);
          c.nudges = (c.nudges || 0) + 1;
          Nest.fx.crumb(c.x, c.y, hitCookie.y + 1, 1);
          continue;
        }
      }

      if (c.vy > 0 && c.y >= targetY) {
        const hitVy = c.vy;
        c.y = targetY;
        const hitOther = findCookieOverlap(c, c.x, targetY);
        if (hitOther) {
          const minX = surf ? surf.x0 + 1 : B.wallL + 1;
          const maxX = surf ? surf.x1 - 1 : B.wallR - 2;
          if ((c.nudges || 0) < 3) {
            const dir = pickDeflectDir(c, hitOther, minX, maxX);
            c.nudges = (c.nudges || 0) + 1;
            c.vx = dir * clamp(20 + hitVy * 0.09, 22, 33);
            c.vy = -clamp(Math.max(hitVy, 50) * 0.30, 30, 44);
            Nest.fx.crumb(c.x, c.y - 1, targetY + 1, 1);
            continue;
          }
          c.x = findFreeCookieX(c, c.x, targetY, minX, maxX);
        }
        if (hitVy > 52) {
          c.vy = -hitVy * (onRug ? 0.24 : 0.28);
          c.vx *= 0.52;
          Nest.fx.crumb(c.x, c.y - 1, targetY + 1, 1);
          continue;
        }
        if (onRug) { c.oy = clamp(hitVy * 0.008, 0.55, 0.95); c.ovy = 0; }
        c.vx = c.vy = 0;
        c.nudges = 0;
        c.rest = true;
        c.state = 'rest';
        if (c.y >= B.floorMin - 2) Nest.emit('cookieLanded', c);
        save();
      }
    }
  }

  function checkDailyRefill() {
    const now = new Date();
    const day = now.getFullYear() * 10000 + (now.getMonth() + 1) * 100 + now.getDate();
    const still = mug.state === 'rest' && plate.state === 'rest';
    if (day !== food.refillDay && Nest.minutes() >= 7 * 60 && still) {
      food.refillDay = day;
      food.refill();
    }
  }

  food.update = (dt) => {
    const hand = Nest.hand;
    FX.update(dt, plate, mug, save);
    updateItems(dt, hand);
    updateShake();
    updateCookies(dt, hand);
    checkDailyRefill();
  };

  food.drawables = () => {
    const list = [];
    const plateBehind = P.onWinSill(plate);
    const mugBehind = P.onWinSill(mug);
    list.push(P.shadowDrawable(plate, 5, food.onFloor(plate)));
    list.push({
      y: P.layerY(plate),
      behindCurtain: plateBehind,
      draw: (ctx) => {
        P.drawSprite(ctx, Nest.img[`plate_${plate.cookies}`], plate);
        FX.drawPlateExtra(ctx, plate);
      },
    });
    list.push(P.shadowDrawable(mug, 4, food.onFloor(mug)));
    list.push({
      y: P.layerY(mug),
      behindCurtain: mugBehind,
      draw: (ctx) => { FX.drawMug(ctx, mug); },
    });
    if (FX.isMugBusy()) {
      list.push({
        y: P.layerY(mug) + 0.1,
        behindCurtain: mugBehind,
        draw: (ctx) => { FX.drawJug(ctx, mug); },
      });
    }
    for (const c of floor) {
      const under = c.rest ? null : P.shadowFloorAt(c.x, c.y + 1, 1.5);
      const gy = c.rest ? c.y + 1 : Math.max(c.y + 1, under.y);
      const behind = P.onWinSill(c);
      list.push({
        y: gy - 0.5,
        behindCurtain: c.rest ? behind : under.isWinSill,
        draw: (ctx) => { P.drawShadow(ctx, c.x, 3, gy, Math.max(0, gy - (c.y + 1)), 0.24 * Math.max(0, c.fade)); },
      });
      list.push({
        y: c.state === 'held' ? 999 : c.rest ? c.y + 1.05 : 998,
        behindCurtain: behind,
        draw: (ctx) => {
          Nest.light.draw(ctx, Nest.img.cookie_one, Math.round(c.x + c.ox) - 1, Math.round(c.y + c.oy) - 1, 1, Math.max(0, c.fade));
        },
      });
    }
    if (FX.hasScoops()) {
      const sy = Nest.fox && Nest.fox.layerY ? Nest.fox.layerY() + 0.2 : 84.2;
      list.push({ y: sy, behindCurtain: false, draw: (ctx) => FX.drawScoops(ctx) });
    }
    return list;
  };

  food.drawCarry = (ctx) => {
    if (food.carry) {
      Nest.light.draw(ctx, Nest.img.cookie_one, Math.round(food.carry.x) - 1, Math.round(food.carry.y) - 1);
    }
  };

  Nest.food = food;
})();
