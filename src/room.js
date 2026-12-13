// 房间状态，昼夜过渡，摆件，姜饼屋夜光和背景绘制。
(() => {
  const CLICK_FADE = 0.25;
  const MUSH_FADE = 0.40;

  // 交互区域与空间边界。
  const TREE = { x0: 86, x1: 116, y0: 8, y1: 56 };
  const CURTAIN = { x0: 4, x1: 46, y0: 4, y1: 48 };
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
    winSill: { x0: 11, x1: 38, top: 42 },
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
    treeOn: initTree,
    curt: initCurt,
    mushBright: initMush,
    ghOn: initGh,
    SPOT, BOUNDS, GLASS, GH, isExposedGlass,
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

  // 双缓冲切换底图与窗帘前景遮罩。
  const prevBuf = document.createElement('canvas');
  prevBuf.width = 120; prevBuf.height = 90;
  const pctx = prevBuf.getContext('2d');
  const nextBuf = document.createElement('canvas');
  nextBuf.width = 120; nextBuf.height = 90;
  const nctx = nextBuf.getContext('2d');
  const roomBuf = document.createElement('canvas');
  roomBuf.width = 120; roomBuf.height = 90;
  const rctx = roomBuf.getContext('2d');
  const curtClosedBuf = document.createElement('canvas');
  curtClosedBuf.width = 120; curtClosedBuf.height = 90;
  const ccctx = curtClosedBuf.getContext('2d');
  const sillBuf = document.createElement('canvas');
  sillBuf.width = 120; sillBuf.height = 90;
  const sctx = sillBuf.getContext('2d');
  sctx.imageSmoothingEnabled = false;
  let hasPrev = false;
  let prevOpen = initCurt === 'open' ? 1 : 0;

  // 窗帘区域像素遮罩（对应 art/room.py 的横杆、松枝、开合帘面与流苏）。
  const CX = 3, CY = 3, CW = 44, CH = 45;
  function makeCurtainMask(mode) {
    const cv = document.createElement('canvas');
    cv.width = CW; cv.height = CH;
    const c = cv.getContext('2d');
    c.fillStyle = '#FFF';
    for (let x = 3; x < 47; x++) {
      c.fillRect(x - CX, 4 - CY, 1, 2);
      if (x % 3) c.fillRect(x - CX, 3 - CY, 1, 1);
      if (x % 6 === 3 || x % 5 === 1) c.fillRect(x - CX, 6 - CY, 1, 1);
    }
    if (mode === 'open') {
      for (let y = 6; y < 46; y++) {
        const w = curtainOpenW(y);
        c.fillRect(5 - CX, y - CY, w, 1);
        c.fillRect(45 - w - CX, y - CY, w, 1);
      }
      c.fillRect(11 - CX, 24 - CY, 2, 2);
      c.fillRect(12 - CX, 26 - CY, 1, 1);
      c.fillRect(36 - CX, 24 - CY, 2, 2);
      c.fillRect(37 - CX, 26 - CY, 1, 1);
      const wBot = curtainOpenW(45);
      for (let k = 0; k < wBot; k += 2) {
        c.fillRect(5 + k - CX, 46 - CY, 1, 2);
        c.fillRect(44 - k - CX, 46 - CY, 1, 2);
      }
    } else {
      c.fillRect(5 - CX, 6 - CY, 40, 40);
      for (let x = 5; x < 45; x += 2) {
        if (x !== 25) c.fillRect(x - CX, 46 - CY, 1, 2);
      }
    }
    return cv;
  }
  const openCurtMask = makeCurtainMask('open');
  const closedFullMask = makeCurtainMask('closed');
  const closedMidMask = document.createElement('canvas');
  closedMidMask.width = CW; closedMidMask.height = CH;
  const cmctx = closedMidMask.getContext('2d');
  cmctx.drawImage(closedFullMask, 0, 0);
  cmctx.globalCompositeOperation = 'destination-out';
  cmctx.drawImage(openCurtMask, 0, 0);
  cmctx.globalCompositeOperation = 'source-over';
  const curtScratch = document.createElement('canvas');
  curtScratch.width = CW; curtScratch.height = CH;
  const csctx = curtScratch.getContext('2d');

  function blitCurtainMask(ctx, src, mask, alpha = 1) {
    if (alpha <= 0.01) return;
    csctx.globalCompositeOperation = 'source-over';
    csctx.clearRect(0, 0, CW, CH);
    csctx.drawImage(src, CX, CY, CW, CH, 0, 0, CW, CH);
    csctx.globalCompositeOperation = 'destination-in';
    csctx.drawImage(mask, 0, 0);
    csctx.globalCompositeOperation = 'source-over';
    const prev = ctx.globalAlpha;
    ctx.globalAlpha = prev * alpha;
    ctx.drawImage(curtScratch, CX, CY);
    ctx.globalAlpha = prev;
  }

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
    const beforeOpen = before.curt === 'open' ? 1 : 0;
    if (!Nest.img[imgName(room.blend.a, before)]) { hasPrev = false; prevOpen = beforeOpen; return; }
    if (room.fade < 1 && hasPrev) {
      drawBase(nctx, before);
      pctx.globalAlpha = room.fade;
      pctx.drawImage(nextBuf, 0, 0);
      pctx.globalAlpha = 1;
      prevOpen += (beforeOpen - prevOpen) * room.fade;
    } else {
      drawBase(pctx, before);
      prevOpen = beforeOpen;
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
    rctx.globalAlpha = 1;
    if (room.fade < 1 && hasPrev) {
      rctx.drawImage(prevBuf, 0, 0);
      drawBase(nctx, room);
      rctx.globalAlpha = room.fade;
      rctx.drawImage(nextBuf, 0, 0);
      rctx.globalAlpha = 1;
    } else {
      drawBase(rctx, room);
    }
    ctx.drawImage(roomBuf, 0, 0);

    // 树洞围巾贴图叠加。
    const sk = Nest.scarf;
    if (sk) {
      const sy = sk.POS.y - (sk.hop > 0.04 ? 1 : 0);
      Nest.light.draw(ctx, Nest.img[`stump_scarf_${sk.stump}`], sk.POS.x, sy, 1);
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
      ctx.globalAlpha = room.treeK * 0.90;
      ctx.drawImage(Nest.img.tree_star0, 99, 9);
      ctx.globalAlpha = room.treeK * ((Math.sin(Nest.clock * 2.2) + 1) * 0.36);
      ctx.drawImage(Nest.img.tree_star1, 99, 9);
      ctx.globalAlpha = 1;
    }
  };

  // 当前画面中开帘底图所占的精确权重（与 room.draw 的双缓冲渐变严格同步，连点反向也严丝合缝）。
  function openVis() {
    const target = room.curt === 'open' ? 1 : 0;
    if (room.fade < 1 && hasPrev) return prevOpen + (target - prevOpen) * room.fade;
    return target;
  }

  room.sillAlpha = () => openVis();

  // 方案一（原生同层融合）：将窗台物品先以 100% 实色画入离屏缓冲、裁掉两侧开帘帘布压住的区域，
  // 再按 (1 - openVis) 在物品像素上混入关帘底图并以 100% alpha 绘出；
  // 数学上等价于把物品直接画在开帘窗景里再与关帘渐变，和窗台自带水晶球/雪景完全同频，零透视零凭空蒸发。
  room.drawBehindCurtain = (ctx, drawFn) => {
    const vis = openVis();
    if (vis <= 0.005) return;
    sctx.globalCompositeOperation = 'source-over';
    sctx.globalAlpha = 1;
    sctx.clearRect(0, 0, 120, 90);
    drawFn(sctx);
    // 左右开帘帘布始终盖在窗台摆件边缘之上。
    sctx.globalCompositeOperation = 'destination-out';
    sctx.drawImage(openCurtMask, CX, CY);
    // 仅在窗台物品自身像素上按关帘进度混入关帘颜色，避免透出背后雪景或重复压暗窗外背景。
    const closedAlpha = 1 - vis;
    if (closedAlpha > 0.005) {
      drawBase(ccctx, { treeOn: room.treeOn, curt: 'closed', mushBright: room.mushBright });
      sctx.globalCompositeOperation = 'source-atop';
      sctx.globalAlpha = closedAlpha;
      sctx.drawImage(curtClosedBuf, 0, 0);
      sctx.globalAlpha = 1;
    }
    sctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(sillBuf, 0, 0);
  };

  // 兼容直接调用前景窗帘遮罩。
  room.drawCurtainFront = (ctx) => {
    const closedAlpha = 1 - openVis();
    if (closedAlpha >= 0.99) {
      blitCurtainMask(ctx, roomBuf, closedFullMask, 1);
      return;
    }
    blitCurtainMask(ctx, roomBuf, openCurtMask, 1);
    if (closedAlpha > 0.01) {
      drawBase(ccctx, { treeOn: room.treeOn, curt: 'closed', mushBright: room.mushBright });
      blitCurtainMask(ctx, curtClosedBuf, closedMidMask, closedAlpha);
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
      const tk = (0.04 + 0.085 * dark + 0.012 * Math.sin(Nest.clock * 2.2)) * room.treeK;
      const sg = ctx.createRadialGradient(101, 11.5, 0.5, 101, 11.5, 7.5);
      sg.addColorStop(0, `rgba(255,224,132,${tk})`);
      sg.addColorStop(1, 'rgba(255,196,80,0)');
      ctx.fillStyle = sg;
      ctx.fillRect(92, 2, 19, 19);
    }
    ctx.restore();
  };

  Nest.room = room;
})();
