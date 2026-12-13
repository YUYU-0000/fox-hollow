// 圣诞树下四个礼盒与八种彩蛋交互。
(() => {
  const BOXES = [
    { x: 84,  y: 56, w: 8, h: 7 },
    { x: 91,  y: 59, w: 6, h: 4 },
    { x: 104, y: 58, w: 7, h: 5 },
    { x: 110, y: 55, w: 6, h: 8 },
  ];
  const ITEMS = [
    ['butterfly', 2.0], ['cat', 2.0], ['apple', 2.0], ['bell', 2.0],
    ['star', 1.8], ['feather', 2.0], ['ghost', 1.6], ['sparkles', 1.4],
  ];
  const SELF_LIT = ['star', 'sparkles'];
  const FLOAT_ITEMS = ['ghost', 'sparkles', 'butterfly'];
  const DUST_COLS = ['#F0D27E', '#E6BF6E', '#EFE4C6', '#CAD9F2', '#EAC976'];
  const OPEN_DUR = 0.36;
  const CLOSE_DUR = 0.27;
  const FLOAT_OMEGA = 1.55;
  const FEED_DUR = 1.45;
  const FEED_DIST = 13;

  const entries = [];

  const current = () => entries.find((e) => e.phase !== 'close') || null;
  const isOpen = (boxIdx) => entries.some((e) => e.phase !== 'close' && (boxIdx == null || e.boxIdx === boxIdx));

  function closeEntry(e) {
    if (!e || e.phase === 'close') return;
    if (e.phase === 'show' && FLOAT_ITEMS.includes(e.kind)) {
      e.closeBob = Math.sin((e.floatT || 0) * FLOAT_OMEGA) * 1.0;
    } else {
      e.closeBob = 0;
    }
    if (e.phase === 'open') {
      const p = Math.min(1, e.t / OPEN_DUR);
      e.t = (1 - p) * CLOSE_DUR;
    } else {
      e.t = 0;
    }
    e.feeds = [];
    e.phase = 'close';
  }

  function open(boxIdx, kind, autoClose = 0) {
    const idx = boxIdx % BOXES.length;
    for (let i = entries.length - 1; i >= 0; i--) {
      if (entries[i].boxIdx === idx) entries.splice(i, 1);
      else if (entries[i].phase !== 'close') closeEntry(entries[i]);
    }
    const box = BOXES[idx];
    entries.push({
      box, boxIdx: idx, kind, phase: 'open', t: 0, floatT: 0, closeBob: 0,
      sparkT: 0.9, pokeT: 0, autoClose, feeds: [],
    });
    Nest.fx.sparkle(box.x + box.w / 2, box.y - 2, 1, 'back', 0.60);
  }

  function entryPos(e) {
    const im = Nest.img[e.kind];
    if (!im) return null;
    const p = e.phase === 'open' ? Math.min(1, e.t / OPEN_DUR)
      : e.phase === 'close' ? Math.max(0, 1 - e.t / CLOSE_DUR)
      : 1;
    const ease = Nest.easeOut(p);
    const isFloat = FLOAT_ITEMS.includes(e.kind);
    const bob = isFloat
      ? (e.phase === 'show' ? Math.sin((e.floatT || 0) * FLOAT_OMEGA) * 1.0
        : e.phase === 'close' ? (e.closeBob || 0) * ease : 0)
      : 0;
    const pokeLift = e.pokeT > 0 ? Math.sin((e.pokeT / 0.22) * Math.PI) * 1.5 : 0;
    const hover = ease * (isFloat ? 2.0 : 1.0) + pokeLift + bob;
    const ix = Nest.clamp(Math.round(e.box.x + (e.box.w - im.width) / 2), 0, 120 - im.width);
    const iy = Math.round(e.box.y - im.height * (0.4 + 0.6 * ease) - hover);
    return { im, p, ease, ix, iy, w: im.width, h: im.height, cx: ix + im.width / 2, cy: iy + im.height / 2 };
  }

  function ghostTarget() {
    const cur = current();
    if (!cur || cur.kind !== 'ghost') return null;
    if (cur.phase === 'open' && cur.t < OPEN_DUR * 0.45) return null;
    const pos = entryPos(cur);
    return pos ? { entry: cur, ...pos } : null;
  }

  function hitsBody(x, y, pad = 3.0) {
    const g = ghostTarget();
    return !!g
      && x >= g.ix - pad && x <= g.ix + g.w + pad
      && y >= g.iy - pad && y <= g.iy + g.h + pad;
  }

  function canFeed(x, y) {
    const g = ghostTarget();
    return !!g && (hitsBody(x, y, 7.0) || Math.hypot(x - g.cx, y - g.cy) <= FEED_DIST);
  }

  function feedCookie(x, y) {
    const g = ghostTarget();
    if (!g || !canFeed(x, y)) return false;
    const e = g.entry;
    keepOpen(5.5, e.boxIdx);
    const motes = Array.from({ length: 5 }, (_, i) => ({
      a0: (i * Math.PI * 2) / 5 + Nest.rnd(-0.2, 0.2),
      r0: 4.8 + (i % 2) * 1.1,
      col: DUST_COLS[i % DUST_COLS.length],
    }));
    e.feeds.push({ sx: x, sy: y, t: 0, dur: FEED_DUR, motes, starFired: false });
    Nest.emit('ghostFed', e.boxIdx);
    return true;
  }

  function close(boxIdx) {
    for (const e of entries) {
      if (e.phase !== 'close' && (boxIdx == null || e.boxIdx === boxIdx)) closeEntry(e);
    }
  }

  function keepOpen(sec, boxIdx) {
    const e = boxIdx == null ? current() : entries.find((k) => k.boxIdx === boxIdx && k.phase !== 'close');
    if (e && e.autoClose > 0) e.autoClose = Math.max(e.autoClose, e.t + sec);
  }

  function click(x, y) {
    const cur = current();
    if (cur && cur.phase === 'show') {
      const im = Nest.img[cur.kind];
      if (im) {
        const ix = Nest.clamp(Math.round(cur.box.x + (cur.box.w - im.width) / 2), 0, 120 - im.width);
        const iy = cur.box.y - im.height - 2;
        if (x >= ix - 2 && x <= ix + im.width + 2 && y >= iy - 2 && y <= iy + im.height + 2) {
          cur.pokeT = 0.22;
          keepOpen(2.4, cur.boxIdx);
          Nest.fx.sparkle(ix + im.width / 2, iy + 1, 1, 'back', 0.65);
          return true;
        }
      }
    }
    for (let i = BOXES.length - 1; i >= 0; i--) {
      const b = BOXES[i];
      if (x < b.x - 1 || x > b.x + b.w + 1 || y < b.y - 1 || y > b.y + b.h + 1) continue;
      if (cur && cur.boxIdx === i) {
        closeEntry(cur);
        Nest.emit('giftClosed', i);
        return true;
      }
      const hasFloorCookie = Nest.food && Nest.food.floor.some((c) => !c.fading);
      const pool = hasFloorCookie
        ? ITEMS.map(([k, w]) => [k, k === 'ghost' ? 4.0 : w])
        : ITEMS;
      const kind = Nest.pick(pool, 'gift');
      open(i, kind, 3.8);
      Nest.emit('giftOpened', i, kind);
      return true;
    }
    return false;
  }

  function holdingCookie() {
    const F = Nest.food, H = Nest.hand;
    if (F && F.carry) return true;
    return !!(H && H.holding && H.holding.item && H.holding.item.id === 'cookie');
  }

  function spawnFeedStar(x, y) {
    Nest.fx.add({
      x: x - 1, y: y - 4, vy: -2.4, life: 1.45, sway: 0.05,
      glyph: 'star', color: '#F0D078', alpha: 0.92, layer: 'front',
    });
    for (let i = 0; i < 2; i++) {
      Nest.fx.add({
        x: x + Nest.rnd(-2.4, 2.4), y: y - 1 + Nest.rnd(-1.5, 0.5),
        vx: Nest.rnd(-1.0, 1.0), vy: -Nest.rnd(1.8, 3.0), sway: 0.04,
        life: Nest.rnd(0.60, 0.90), color: i === 0 ? '#F2D88E' : '#E6D6B0', alpha: 0.78, layer: 'front',
      });
    }
  }

  function update(dt) {
    const waitingFood = holdingCookie();
    for (let i = entries.length - 1; i >= 0; i--) {
      const e = entries[i];
      const pauseClose = e.kind === 'ghost' && e.phase === 'show' && (waitingFood || e.feeds.length > 0);
      if (!pauseClose) e.t += dt;
      if (e.phase === 'show') e.floatT = (e.floatT || 0) + dt;
      if (e.pokeT > 0) e.pokeT = Math.max(0, e.pokeT - dt);

      // 更新小幽灵柔和星尘吸收动画。
      if (e.feeds && e.feeds.length) {
        const pos = entryPos(e);
        for (let j = e.feeds.length - 1; j >= 0; j--) {
          const f = e.feeds[j];
          f.t += dt;
          if (!f.starFired && f.t >= 0.98 && pos) {
            f.starFired = true;
            spawnFeedStar(pos.cx, pos.iy);
          }
          if (f.t >= f.dur) e.feeds.splice(j, 1);
        }
      }

      if (e.phase === 'open' && e.t >= OPEN_DUR) {
        e.phase = 'show';
        e.t = 0;
        e.floatT = 0;
      } else if (e.phase === 'show') {
        e.sparkT -= dt;
        if (SELF_LIT.includes(e.kind) && e.sparkT <= 0) {
          e.sparkT = Nest.rnd(1.2, 1.9);
          Nest.fx.sparkle(e.box.x + e.box.w / 2, e.box.y - 3, 1, 'back', 0.55);
        }
        if (e.autoClose > 0 && !pauseClose && e.t >= e.autoClose) { closeEntry(e); Nest.emit('giftClosed', e.boxIdx); }
      } else if (e.phase === 'close' && e.t >= CLOSE_DUR) {
        entries.splice(i, 1);
      }
    }
  }

  function drawEntry(ctx, e) {
    const { box, boxIdx, kind } = e;
    const pos = entryPos(e);
    const p = pos ? pos.p : (e.phase === 'open' ? Math.min(1, e.t / OPEN_DUR)
      : e.phase === 'close' ? Math.max(0, 1 - e.t / CLOSE_DUR) : 1);

    const beat = p < 0.30 ? 0 : p < 0.62 ? 1 : 2;
    Nest.light.draw(ctx, Nest.img[`gift_lid${boxIdx}_${beat}`], box.x - 2, box.y - 3, 1, Math.min(1, p * 2.5));

    if (pos && p > 0.15) {
      const { im, ix, iy, cx: gcx, cy: gcy } = pos;
      const vis = Math.min(1, (p - 0.15) / 0.85);
      const feeding = kind === 'ghost' && e.feeds && e.feeds.length > 0;
      let feedGlow = 0, feedBlush = 0;
      if (feeding) {
        for (const f of e.feeds) {
          const u = Math.min(1, f.t / f.dur);
          const env = Math.sin(u * Math.PI);
          feedGlow = Math.max(feedGlow, env);
          feedBlush = Math.max(feedBlush, env * 0.55);
        }
      }
      const alpha = vis * (kind === 'ghost' ? (0.82 + feedGlow * 0.08) : 1);
      const strength = SELF_LIT.includes(kind) ? 0.30 : (kind === 'ghost' ? 0.80 : 1);
      // 裁切在盒口上沿，避免彩蛋弹出/收回时穿出礼盒正面。
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, 120, box.y + 1);
      ctx.clip();
      Nest.light.draw(ctx, im, ix, iy, strength, alpha);
      if (feedBlush > 0.04) {
        ctx.globalAlpha = feedBlush * 0.65;
        ctx.fillStyle = '#E88A9A';
        ctx.fillRect(ix + 1, iy + 3, 1, 1);
        ctx.fillRect(ix + 3, iy + 3, 1, 1);
      }
      if (feedGlow > 0.04) {
        ctx.globalCompositeOperation = 'lighter';
        ctx.globalAlpha = feedGlow * 0.25;
        const g = ctx.createRadialGradient(gcx, gcy, 0.5, gcx, gcy, 5.4);
        g.addColorStop(0, 'rgba(246,214,134,0.85)');
        g.addColorStop(1, 'rgba(230,196,120,0)');
        ctx.fillStyle = g;
        ctx.fillRect(gcx - 6, gcy - 6, 12, 12);
      }
      ctx.restore();

      // 饼干从触碰/落点直接汇入小幽灵中心，并化为柔金星尘环绕吸收。
      if (feeding) {
        const cookieIm = Nest.img.cookie_one;
        for (const f of e.feeds) {
          if (f.t < 0.36) {
            const fp = Nest.easeIO(Math.min(1, f.t / 0.32));
            const dist = Math.hypot(f.sx - gcx, f.sy - gcy);
            const arc = dist > 3 ? Math.sin(fp * Math.PI) * Math.min(1.6, dist * 0.18) : 0;
            const cx = Nest.lerp(f.sx, gcx, fp);
            const cy = Nest.lerp(f.sy, gcy, fp) - arc;
            const ca = f.t < 0.14 ? 1 : Math.max(0, 1 - (f.t - 0.14) / 0.22);
            Nest.light.draw(ctx, cookieIm, Math.round(cx - 1.5), Math.round(cy - 1.5), 1, ca);
          }
          if (f.t >= 0.14 && f.t < 1.06) {
            const fp = (f.t - 0.14) / 0.92;
            const ma = Math.sin(fp * Math.PI) * 0.86;
            ctx.globalAlpha = ma;
            for (const m of f.motes) {
              const ang = m.a0 + fp * Math.PI * 1.55;
              const r = m.r0 * (1 - Nest.easeIO(fp) * 0.92);
              const mx = gcx + Math.cos(ang) * r;
              const my = gcy + Math.sin(ang) * r * 0.65;
              ctx.fillStyle = Nest.light.tint(m.col, mx, my, 0.15);
              ctx.fillRect(Math.round(mx), Math.round(my), 1, 1);
            }
            ctx.globalAlpha = 1;
          }
        }
      }
    }
  }

  function draw(ctx) {
    for (const e of entries) drawEntry(ctx, e);
  }

  Nest.gifts = { BOXES, ITEMS, current, isOpen, open, close, keepOpen, hitsBody, canFeed, feedCookie, click, update, draw };
})();
