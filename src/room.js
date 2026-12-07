// 房间状态，昼夜过渡，摆件，姜饼屋夜光和背景绘制。
(() => {
  const CLICK_FADE = 0.25;
  const MUSH_FADE = 0.40;
  const GLOBE_DUR = 3.6;

  // 交互区域与空间边界。
  const TREE = { x0: 86, x1: 116, y0: 8, y1: 56 };
  const CURTAIN = { x0: 4, x1: 46, y0: 4, y1: 48 };
  const GLOBE = { x0: 30, x1: 36, y0: 35, y1: 42, pos: [31, 36] };
  const GH = { x0: 54, x1: 67, y0: 32, y1: 44 };
  const MUSH_R = { x0: 33, x1: 43, y0: 74, y1: 82 };
  const MUSH_L = { x0: 6, x1: 14, y0: 76, y1: 82 };
  const STUMP_SCARF = { x0: 15, x1: 31, y0: 76, y1: 83 };
  const GLASS = { x0: 10, y0: 10, x1: 40, y1: 40 };

  const BOUNDS = {
    wallL: 6, wallR: 114, ceil: 5,
    stumpX: 43,
    floorMin: 70, floorStump: 82, floorDef: 80, floorMax: 84,
    shelf: { x0: 54, x1: 78, top: 19 },
    winSill: { x0: 8, x1: 42, top: 42 },
    cabinet: { x0: 52, x1: 79, top: 44 },
    stumpTop: { x0: 13, x1: 33, top: 61 },
    rug: { x0: 45, x1: 83, y: 80 },
  };
  const SPOT = {
    bed: { x: 23, y: 80 },
    stumpEntry: { x: 39, y: 81 },
    stumpTop: { x: 23, y: 61 },
    winSill: { x: 22, y: 42 },
    mush: { x: 47, y: 81 },
    rug: { x: 62, y: 80 },
    cabinet: { x: 68, y: 70 },
    tree: { x: 84, y: 72 },
    window: { x: 45, y: 74 },
  };

  // 24 小时天色节点。
  const STOPS = [
    [0, 'night'], [5.5, 'night'], [6.8, 'dusk'], [8.2, 'day'],
    [16.5, 'day'], [18.0, 'dusk'], [19.8, 'night'],
  ];
  function skyBlend(h) {
    h = ((h % 24) + 24) % 24;
    let i = STOPS.length - 1;
    for (let j = 0; j < STOPS.length; j++) if (h >= STOPS[j][0]) i = j;
    const [h0, a] = STOPS[i];
    const [h1, b] = STOPS[(i + 1) % STOPS.length];
    const span = (h1 - h0 + 24) % 24;
    const t = span ? ((h - h0 + 24) % 24) / span : 0;
    const k = a === b ? 0 : Nest.easeIO(t);
    return { a, b, k };
  }

  // 圣诞树彩灯闪烁点。
  const LIGHT_SPOTS = [
    [99, 18], [103, 21], [96, 24], [104, 27], [93, 31], [100, 29], [107, 34], [97, 35], [91, 41],
    [103, 38], [109, 41], [95, 46], [101, 45], [88, 52], [105, 48], [112, 50], [93, 53], [99, 54],
  ];
  const LIGHT_COLS = ['#FFF2C0', '#FFD878', '#FF9A76', '#FFEAA0', '#FFF6D8'];
  const twinkle = LIGHT_SPOTS.map(() => ({ val: Nest.rnd(0.45, 1), target: 1, t: Math.random() * 2.4 }));

  const inside = (r, x, y) => x >= r.x0 && x <= r.x1 && y >= r.y0 && y <= r.y1;
  const imgName = (time, st) => `room_${time}_${st.treeOn ? 'on' : 'off'}_${st.curt}_${st.mushBright ? 'bright' : 'dim'}`;
  const moveToward = (cur, target, step) => (cur < target ? Math.min(target, cur + step) : Math.max(target, cur - step));

  // 开帘露出玻璃判定。
  function curtainOpenW(y) {
    return y < 22 ? 8 : Math.max(4, 8 - Math.floor((y - 22) / 6));
  }
  function isExposedGlass(x, y) {
    if (x < GLASS.x0 || x >= GLASS.x1 || y < GLASS.y0 || y >= GLASS.y1) return false;
    if (x === 24 || x === 25 || y === 24 || y === 25) return false;
    const cw = curtainOpenW(y);
    return x >= 5 + cw && x <= 44 - cw;
  }

  const store = Nest.store('hollow.room');
  const saved = store.load() || {};
  const initTree = saved.treeOn !== false;
  const initCurt = saved.curt === 'closed' ? 'closed' : 'open';
  const initMush = saved.mushBright !== false;
  const initGh = saved.ghOn !== false;

  const room = {
    time: 'night',
    blend: { a: 'night', b: 'night', k: 0 },
    fade: 1, fadeDur: 1,
    treeK: initTree ? 1 : 0,
    openK: initCurt === 'open' ? 1 : 0,
    mushK: initMush ? 1 : 0,
    ghK: initGh ? 1 : 0,
    globeT: 0,
    treeOn: initTree,
    curt: initCurt,
    mushBright: initMush,
    ghOn: initGh,
    SPOT, BOUNDS, GLASS, GLOBE, GH, isExposedGlass,
  };
  const save = () => store.save({ treeOn: room.treeOn, curt: room.curt, mushBright: room.mushBright, ghOn: room.ghOn });

  room.night = () => room.time === 'night';
  room.daylight = () => room.time !== 'night';
  room.darkness = () => {
    const { a, b, k } = room.blend;
    const w = (t) => (t === 'night' ? 1 : t === 'dusk' ? 0.45 : 0);
    return w(a) + (w(b) - w(a)) * k;
  };
  room.ghGlow = () => {
    const { a, b, k } = room.blend;
    const w = (t) => (t === 'night' ? 1 : t === 'dusk' ? 0.55 : 0.25);
    return (w(a) + (w(b) - w(a)) * k) * room.ghK;
  };

  // 双缓冲切换底图。
  const prevBuf = document.createElement('canvas');
  prevBuf.width = 120; prevBuf.height = 90;
  const pctx = prevBuf.getContext('2d');
  const nextBuf = document.createElement('canvas');
  nextBuf.width = 120; nextBuf.height = 90;
  const nctx = nextBuf.getContext('2d');
  let hasPrev = false;

  function drawBase(ctx, st) {
    const { a, b, k } = room.blend;
    ctx.drawImage(Nest.img[imgName(a, st)], 0, 0);
    if (a !== b && k > 0) {
      ctx.globalAlpha = k;
      ctx.drawImage(Nest.img[imgName(b, st)], 0, 0);
      ctx.globalAlpha = 1;
    }
    if (st.curt === 'open' && Nest.sky) Nest.sky.draw(ctx, Nest.minutes() / 60, Nest.clock);
  }

  function snapshot(before) {
    if (!Nest.img[imgName(room.blend.a, before)]) { hasPrev = false; return; }
    if (room.fade < 1 && hasPrev) {
      drawBase(nctx, before);
      pctx.globalAlpha = room.fade;
      pctx.drawImage(nextBuf, 0, 0);
      pctx.globalAlpha = 1;
    } else {
      drawBase(pctx, before);
    }
    hasPrev = true;
  }

  function change(apply, dur) {
    const before = { treeOn: room.treeOn, curt: room.curt, mushBright: room.mushBright };
    apply();
    if (before.treeOn === room.treeOn && before.curt === room.curt && before.mushBright === room.mushBright) return;
    const rem = room.fade < 1 ? (1 - room.fade) * room.fadeDur : 0;
    snapshot(before);
    room.fade = 0;
    room.fadeDur = Math.max(dur, rem);
  }

  room.shakeGlobe = (dur = GLOBE_DUR) => {
    room.globeT = Math.max(room.globeT, dur);
    Nest.emit('globe');
  };

  room.setMush = (bright) => {
    if (bright === room.mushBright) return;
    change(() => { room.mushBright = bright; }, MUSH_FADE);
    save();
    Nest.emit('mush', bright);
  };

  room.setTree = (on) => {
    if (on === room.treeOn) return;
    change(() => { room.treeOn = on; }, CLICK_FADE);
    save();
    Nest.emit('tree', on);
  };

  room.setCurtain = (curt) => {
    if (curt === room.curt) return;
    change(() => { room.curt = curt; }, CLICK_FADE);
    save();
    Nest.emit('curtain', curt);
  };

  room.setGh = (on) => {
    if (on === room.ghOn) return;
    room.ghOn = on;
    save();
    Nest.emit('gingerbread', on);
  };

  room.update = (dt) => {
    room.blend = skyBlend(Nest.minutes() / 60);
    room.time = room.blend.k < 0.5 ? room.blend.a : room.blend.b;
    if (room.fade < 1) room.fade = Math.min(1, room.fade + dt / room.fadeDur);
    if (room.fade >= 1) hasPrev = false;

    room.treeK = moveToward(room.treeK, room.treeOn ? 1 : 0, dt / CLICK_FADE);
    room.openK = moveToward(room.openK, room.curt === 'open' ? 1 : 0, dt / CLICK_FADE);
    room.mushK = moveToward(room.mushK, room.mushBright ? 1 : 0, dt / MUSH_FADE);
    room.ghK = moveToward(room.ghK, room.ghOn ? 1 : 0, dt / CLICK_FADE);
    if (room.globeT > 0) room.globeT = Math.max(0, room.globeT - dt);

    for (const w of twinkle) {
      w.t -= dt;
      if (w.t <= 0) {
        w.target = w.target > 0.65 ? Nest.rnd(0.32, 0.52) : 1;
        w.t = w.target < 0.65 ? Nest.rnd(0.35, 0.75) : Nest.rnd(0.9, 3.0);
      }
      w.val += (w.target - w.val) * Math.min(1, dt * 5);
    }
  };

  room.click = (x, y) => {
    if (room.curt === 'open' && inside(GLOBE, x, y)) {
      room.shakeGlobe();
      return true;
    }
    if (inside(TREE, x, y)) {
      room.setTree(!room.treeOn);
      return true;
    }
    if (inside(CURTAIN, x, y)) {
      room.setCurtain(room.curt === 'open' ? 'closed' : 'open');
      return true;
    }
    if (inside(GH, x, y)) {
      room.setGh(!room.ghOn);
      return true;
    }
    if (inside(MUSH_R, x, y) || inside(MUSH_L, x, y)) {
      room.setMush(!room.mushBright);
      return true;
    }
    if (inside(STUMP_SCARF, x, y)) {
      Nest.scarf.cycleStump();
      return true;
    }
    return false;
  };

  room.draw = (ctx) => {
    if (room.fade < 1 && hasPrev) {
      ctx.drawImage(prevBuf, 0, 0);
      drawBase(nctx, room);
      ctx.globalAlpha = room.fade;
      ctx.drawImage(nextBuf, 0, 0);
      ctx.globalAlpha = 1;
    } else {
      drawBase(ctx, room);
    }

    // 树洞围巾贴图叠加。
    const sk = Nest.scarf;
    if (sk) {
      const sy = sk.POS.y - (sk.hop > 0.04 ? 1 : 0);
      Nest.light.draw(ctx, Nest.img[`stump_scarf_${sk.stump}`], sk.POS.x, sy, 1);
    }

    // 窗台水晶球飞雪动画。
    if (room.globeT > 0 && room.openK > 0.2) {
      const idx = Math.floor(Nest.clock * 2.6) % 3;
      const a = Math.min(1, room.globeT / 0.5) * room.openK;
      Nest.light.draw(ctx, Nest.img[`globe_${idx}`], GLOBE.pos[0], GLOBE.pos[1], 1, a);
    }

    // 姜饼屋窗户灯光。
    if (room.ghK > 0.01) {
      ctx.globalAlpha = room.ghK * (0.65 + 0.35 * room.darkness());
      ctx.drawImage(Nest.img.gh_lit, 58, 39);
      ctx.globalAlpha = 1;
    }

    // 圣诞树彩灯与树顶星星。
    if (room.treeK > 0) {
      LIGHT_SPOTS.forEach(([x, y], i) => {
        ctx.globalAlpha = room.treeK * twinkle[i].val;
        ctx.fillStyle = LIGHT_COLS[i % LIGHT_COLS.length];
        ctx.fillRect(x, y, 1, 1);
      });
      ctx.globalAlpha = room.treeK;
      ctx.drawImage(Nest.img.tree_star0, 99, 9);
      ctx.globalAlpha = room.treeK * ((Math.sin(Nest.clock * 2.2) + 1) * 0.5);
      ctx.drawImage(Nest.img.tree_star1, 99, 9);
      ctx.globalAlpha = 1;
    }
  };

  // 顶层环境光晕。
  room.drawGlow = (ctx) => {
    const dark = room.darkness();
    const gh = room.ghGlow();
    if (room.mushK <= 0.01 && room.treeK <= 0.01 && gh <= 0.01) return;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    if (room.mushK > 0.01) {
      const mk = (0.04 + 0.06 * dark + 0.008 * Math.sin(Nest.clock * 1.8)) * room.mushK;
      const g = ctx.createRadialGradient(37, 77, 1, 37, 77, 26);
      g.addColorStop(0, `rgba(255,214,120,${mk})`);
      g.addColorStop(1, 'rgba(255,190,90,0)');
      ctx.fillStyle = g;
      ctx.fillRect(10, 50, 56, 40);
    }
    if (gh > 0.01) {
      const gk = (0.04 + 0.09 * dark + 0.01 * Math.sin(Nest.clock * 2.0)) * room.ghK;
      const g = ctx.createRadialGradient(60.5, 39.5, 1, 60.5, 39.5, 19);
      g.addColorStop(0, `rgba(255,212,118,${gk})`);
      g.addColorStop(1, 'rgba(255,180,80,0)');
      ctx.fillStyle = g;
      ctx.fillRect(41, 20, 40, 40);
    }
    if (room.treeK > 0.01) {
      const tk = (0.08 + 0.14 * dark + 0.02 * Math.sin(Nest.clock * 2.2)) * room.treeK;
      const sg = ctx.createRadialGradient(101, 11.5, 0.5, 101, 11.5, 9);
      sg.addColorStop(0, `rgba(255,234,148,${tk})`);
      sg.addColorStop(1, 'rgba(255,200,80,0)');
      ctx.fillStyle = sg;
      ctx.fillRect(91, 1, 21, 21);
    }
    ctx.restore();
  };

  Nest.room = room;
})();
