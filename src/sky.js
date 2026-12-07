// 窗外 24 小时天空，日月星光，云，大雁，阵雪和流星。
(() => {
  const { rnd, clamp, easeIO } = Nest;
  const GX0 = 10, GY0 = 10, GW = 30, GH = 30;
  const METEOR_SEC = 0.7;

  // 11 节点 24 小时云朵受光色表。
  const STOPS = [
    [0.0,  [[76, 88, 134],   [42, 52, 92],    [30, 38, 72],    0.58]],
    [2.5,  [[64, 76, 120],   [36, 44, 82],    [26, 32, 64],    0.52]],
    [5.0,  [[246, 206, 214], [198, 154, 182], [148, 118, 158], 0.85]],
    [6.4,  [[255, 232, 216], [248, 198, 186], [214, 162, 174], 0.92]],
    [8.0,  [[255, 250, 242], [250, 236, 224], [224, 212, 210], 0.95]],
    [11.0, [[255, 255, 255], [246, 250, 254], [214, 230, 244], 0.96]],
    [14.5, [[255, 255, 255], [246, 250, 254], [216, 232, 244], 0.96]],
    [16.6, [[255, 232, 186], [248, 198, 162], [216, 156, 146], 0.94]],
    [17.9, [[255, 214, 168], [240, 166, 146], [194, 120, 138], 0.92]],
    [19.3, [[156, 144, 184], [98, 94, 138],   [68, 68, 112],   0.76]],
    [21.0, [[90, 102, 150],  [52, 64, 108],   [36, 46, 86],    0.62]],
  ];

  // 云朵像素形状。
  const CLOUD_BIG = ['..####...', '.#######.', '#########', '.#######.'];
  const CLOUD_SMALL = ['.##..', '#####', '.###.'];
  const clouds = [
    { shape: CLOUD_BIG,   x: 3,  y: 3, speed: 0.55 },
    { shape: CLOUD_SMALL, x: 18, y: 7, speed: 0.85 },
  ];

  // 飞过的大雁和单只小鸟状态。
  let flock = null;
  let flockWait = rnd(14, 34);

  // 窗外阵雪与流星状态。
  const flakes = Array.from({ length: 14 }, () => ({
    x: rnd(2, GW - 2), y: rnd(0, GH - 2), v: rnd(2.6, 4.8), ph: rnd(0, 6.28), big: Math.random() < 0.2,
  }));
  const snow = { on: false, k: 0, wait: rnd(18, 45), init: false };
  const meteor = { next: rnd(25, 65), t: -1 };

  // 离屏 30x30 窗户缓冲。
  const buf = document.createElement('canvas');
  buf.width = GW; buf.height = GH;
  const bctx = buf.getContext('2d');
  bctx.imageSmoothingEnabled = false;

  function blendStop(h) {
    h = ((h % 24) + 24) % 24;
    let i = STOPS.length - 1;
    for (let j = 0; j < STOPS.length; j++) if (h >= STOPS[j][0]) i = j;
    const next = (i + 1) % STOPS.length;
    const span = (STOPS[next][0] - STOPS[i][0] + 24) % 24;
    const t = span ? ((h - STOPS[i][0] + 24) % 24) / span : 0;
    return { i, next, k: easeIO(t) };
  }

  function cloudTone(h) {
    const { i, next, k } = blendStop(h);
    const a = STOPS[i][1], b = STOPS[next][1];
    const rgb = (idx) => {
      const r = Math.round(a[idx][0] + (b[idx][0] - a[idx][0]) * k);
      const g = Math.round(a[idx][1] + (b[idx][1] - a[idx][1]) * k);
      const bl = Math.round(a[idx][2] + (b[idx][2] - a[idx][2]) * k);
      return `rgb(${r},${g},${bl})`;
    };
    return {
      top: rgb(0),
      mid: rgb(1),
      bot: rgb(2),
      alpha: a[3] + (b[3] - a[3]) * k,
    };
  }

  function spawnFlock(forceV = false) {
    const dir = forceV ? 1 : (Math.random() < 0.78 ? 1 : -1);
    const isV = forceV || Math.random() < 0.65;
    const members = isV
      ? [[0, 0, 0], [-4 * dir, -2, 0.35], [-5 * dir, 2, 0.70]]
      : [[0, 0, 0]];
    flock = {
      x: dir > 0 ? -3 : GW + 3,
      y: rnd(4.5, 9.5),
      dir,
      speed: isV ? rnd(7.5, 9.5) : rnd(10.5, 13.0),
      phase: rnd(0, 6.28),
      members,
    };
  }

  function update(dt) {
    const h = ((Nest.minutes() / 60) % 24 + 24) % 24;
    const dayish = h >= 5.4 && h <= 19.2;
    const nightOpen = (h >= 19.6 || h <= 4.8) && Nest.room.curt === 'open';

    for (const c of clouds) {
      c.x += c.speed * dt;
      if (c.x > GW + 2) c.x = -c.shape[0].length - 2;
    }

    if (dayish && !flock) {
      flockWait -= dt;
      if (flockWait <= 0) {
        spawnFlock(false);
        flockWait = rnd(24, 58);
      }
    }
    if (flock) {
      flock.x += flock.dir * flock.speed * dt;
      flock.phase += dt * 2.2;
      if ((flock.dir > 0 && flock.x > GW + 10) || (flock.dir < 0 && flock.x < -10)) flock = null;
    }

    // 分时段阵雪状态更新。
    const snowWindow = h < 8.5 || h >= 16.5;
    if (!snow.init) {
      snow.init = true;
      snow.on = snowWindow && Math.random() < 0.35;
      snow.k = snow.on ? 1 : 0;
      snow.wait = snow.on ? rnd(40, 100) : (snowWindow ? rnd(45, 140) : rnd(140, 320));
    }
    snow.wait -= dt;
    if (snow.wait <= 0) {
      if (snow.on) {
        snow.on = false;
        snow.wait = snowWindow ? rnd(90, 220) : rnd(180, 420);
      } else {
        const chance = snowWindow ? 0.65 : 0.22;
        if (Math.random() < chance) {
          snow.on = true;
          snow.wait = snowWindow ? rnd(45, 125) : rnd(25, 65);
        } else {
          snow.wait = snowWindow ? rnd(60, 150) : rnd(150, 300);
        }
      }
    }
    const targetK = snow.on ? 1 : 0;
    snow.k += Math.sign(targetK - snow.k) * Math.min(Math.abs(targetK - snow.k), dt / 3.2);
    if (snow.k > 0.01) {
      for (const f of flakes) {
        f.y += f.v * dt;
        f.ph += dt * 1.4;
        if (f.y >= GH - 2) { f.y = -rnd(0, 2); f.x = rnd(2, GW - 2); }
      }
    }

    if (meteor.t >= 0) {
      meteor.t += dt;
      if (meteor.t > METEOR_SEC) { meteor.t = -1; meteor.next = rnd(45, 120); }
    } else if (nightOpen && (meteor.next -= dt) <= 0) {
      meteor.t = 0;
      Nest.emit('meteor');
    }
  }

  function drawPair(ctx, prefix, i, next, k) {
    ctx.globalAlpha = 1;
    ctx.drawImage(Nest.img[`${prefix}${i}`], 0, 0);
    if (i !== next && k > 0.005) {
      ctx.globalAlpha = k;
      ctx.drawImage(Nest.img[`${prefix}${next}`], 0, 0);
      ctx.globalAlpha = 1;
    }
  }

  function draw(ctx, h, clock) {
    h = ((h % 24) + 24) % 24;
    const { i, next, k } = blendStop(h);

    bctx.globalCompositeOperation = 'source-over';
    bctx.globalAlpha = 1;
    bctx.clearRect(0, 0, GW, GH);

    // 天空底色。
    drawPair(bctx, 'sky_bg', i, next, k);

    // 星光与流星。
    let starA = 0;
    if (h >= 18.6) starA = clamp((h - 18.6) / 1.8, 0, 1);
    else if (h < 4.8) starA = 1;
    else if (h < 6.0) starA = clamp((6.0 - h) / 1.2, 0, 1);
    if (starA > 0.01) {
      const tw = (Math.sin(clock * 1.4) + 1) * 0.5;
      bctx.globalAlpha = starA * (1 - tw);
      bctx.drawImage(Nest.img.sky_stars0, 0, 0);
      bctx.globalAlpha = starA * tw;
      bctx.drawImage(Nest.img.sky_stars1, 0, 0);
      bctx.globalAlpha = 1;
    }
    if (meteor.t >= 0) {
      const p = meteor.t / METEOR_SEC;
      const x0 = 13 - Math.floor(p * 10), y0 = 1 + Math.floor(p * 7);
      const tail = ['#FFFFFF', '#FFF4C8', '#E8DCA8', '#B8B08C'];
      tail.forEach((col, idx) => {
        const mx = x0 + idx, my = y0 - Math.floor(idx / 2);
        if (mx >= 0 && mx < GW && my >= 0 && my < 14) {
          bctx.fillStyle = col;
          bctx.fillRect(mx, my, 1, 1);
        }
      });
    }

    // 日月轨迹。
    if (h >= 5.8 && h <= 18.4) {
      const p = clamp((h - 6.0) / 12.2, 0, 1);
      const sx = Math.round(4 + p * 22) - 3;
      const sy = Math.round(12 - Math.sin(Math.PI * p) * 7.5) - 3;
      bctx.globalAlpha = clamp(Math.min((h - 5.8) / 0.6, (18.4 - h) / 0.6), 0, 1);
      bctx.drawImage(Nest.img.sky_sun, sx, sy);
      bctx.globalAlpha = 1;
    }
    if (h >= 18.8 || h <= 5.6) {
      const mh = h >= 18.8 ? h - 18.8 : h + 5.2;
      const p = clamp(mh / 10.8, 0, 1);
      const mx = Math.round(5 + p * 19) - 2;
      const my = Math.round(10 - Math.sin(Math.PI * p) * 6.0) - 2;
      bctx.globalAlpha = clamp(Math.min(mh / 0.7, (10.8 - mh) / 0.7), 0, 1);
      bctx.drawImage(Nest.img.sky_moon, mx, my);
      bctx.globalAlpha = 1;
    }

    // 云朵层。
    const ct = cloudTone(h);
    bctx.globalAlpha = ct.alpha;
    for (const c of clouds) {
      const cx0 = Math.round(c.x);
      c.shape.forEach((row, dy) => {
        for (let dx = 0; dx < row.length; dx++) {
          if (row[dx] !== '#') continue;
          const topLit = dy === 0 || c.shape[dy - 1][dx] !== '#';
          bctx.fillStyle = topLit ? ct.top : (dy === c.shape.length - 1 ? ct.bot : ct.mid);
          bctx.fillRect(cx0 + dx, c.y + dy, 1, 1);
        }
      });
    }
    bctx.globalAlpha = 1;

    // 大雁层。
    if (flock) {
      const birdCol = h >= 16.5 || h < 6.8 ? '#523C54' : '#3E384A';
      bctx.fillStyle = birdCol;
      for (const [ox, oy, ph] of flock.members) {
        const bx = Math.round(flock.x + ox);
        const by = Math.round(flock.y + oy + Math.sin(flock.phase + ph * 2) * 0.6);
        const up = Math.floor((clock + ph) * 5.2) % 2 === 0;
        const pts = up ? [[0, 0], [1, 1], [2, 0]] : [[0, 1], [1, 1], [2, 1]];
        for (const [dx, dy] of pts) bctx.fillRect(bx + dx, by + dy, 1, 1);
      }
    }

    // 远山与雪松层。
    drawPair(bctx, 'sky_land', i, next, k);

    // 阵雪层。
    if (snow.k > 0.02) {
      const snowA = (0.82 - 0.14 * Nest.room.darkness()) * snow.k;
      for (const f of flakes) {
        const fx = Math.round(f.x + Math.sin(f.ph) * 1.1), fy = Math.round(f.y);
        if (fx < 0 || fx >= GW || fy < 0 || fy >= GH) continue;
        if (fx === 14 || fx === 15 || fy === 14 || fy === 15) continue;
        bctx.fillStyle = `rgba(255,255,255,${snowA})`;
        bctx.fillRect(fx, fy, 1, 1);
        if (f.big && fx + 1 < GW && fx + 1 !== 14) {
          bctx.fillStyle = `rgba(255,255,255,${snowA * 0.45})`;
          bctx.fillRect(fx + 1, fy, 1, 1);
        }
      }
    }

    // 窗棂与霜花层。
    if (Nest.light) {
      bctx.drawImage(Nest.light.lit(Nest.img.sky_bars, GX0 + 15, GY0 + 15), 0, 0);
      bctx.drawImage(Nest.light.lit(Nest.img.sky_frost, GX0 + 15, GY0 + 15), 0, 0);
    } else {
      bctx.drawImage(Nest.img.sky_bars, 0, 0);
      bctx.drawImage(Nest.img.sky_frost, 0, 0);
    }

    // 窗格遮罩裁切。
    bctx.globalCompositeOperation = 'destination-in';
    bctx.drawImage(Nest.img.sky_mask, 0, 0);
    bctx.globalCompositeOperation = 'source-over';

    ctx.drawImage(buf, GX0, GY0);
  }

  function demoFlock() {
    spawnFlock(true);
    flock.x = 3;
    flock.y = 6.5;
  }

  function demoMeteor() {
    meteor.t = 0;
  }

  function demoSnow(on, instant = false) {
    snow.init = true;
    snow.on = !!on;
    snow.wait = 120;
    if (instant) snow.k = snow.on ? 1 : 0;
  }

  Nest.sky = { update, draw, demoFlock, demoMeteor, demoSnow };
})();
