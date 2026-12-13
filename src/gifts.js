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
  const DUST_COLS = ['#C8B488', '#B8A27A', '#CFC6B4', '#AEB6C8', '#C2AA80'];
  const OPEN_DUR = 0.36;
  const CLOSE_DUR = 0.27;
  const FEED_DUR = 1.55;
  const FEED_DIST = 13;

  const entries = [];

  const current = () => entries.find((e) => e.phase !== 'close') || null;
  const isOpen = (boxIdx) => entries.some((e) => e.phase !== 'close' && (boxIdx == null || e.boxIdx === boxIdx));

  function closeEntry(e) {
    if (!e || e.phase === 'close') return;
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
    entries.push({ box, boxIdx: idx, kind, phase: 'open', t: 0, sparkT: 0.9, pokeT: 0, autoClose, feeds: [] });
    Nest.fx.sparkle(box.x + box.w / 2, box.y - 2, 1, 'back', 0.60);
  }

  function ghostTarget() {
    const cur = current();
    if (!cur || cur.kind !== 'ghost') return null;
    if (cur.phase === 'open' && cur.t < OPEN_DUR * 0.55) return null;
    const im = Nest.img.ghost;
    if (!im) return null;
    const ix = Nest.clamp(Math.round(cur.box.x + (cur.box.w - im.width) / 2), 0, 120 - im.width);
    const iy = Math.round(cur.box.y - im.height - 1.5);
    return { entry: cur, ix, iy, cx: ix + im.width / 2, cy: iy + im.height / 2 };
  }

  function canFeed(x, y) {
    const g = ghostTarget();
    return !!g && Math.hypot(x - g.cx, y - g.cy) <= FEED_DIST;
  }

  function feedCookie(x, y) {
    const g = ghostTarget();
    if (!g || Math.hypot(x - g.cx, y - g.cy) > FEED_DIST) return false;
    const e = g.entry;
    if (e.phase === 'open') { e.phase = 'show'; e.t = 0; }
    keepOpen(5.5, e.boxIdx);
    const motes = Array.from({ length: 5 }, (_, i) => ({
      a0: (i * Math.PI * 2) / 5 + Nest.rnd(-0.2, 0.2),
      r0: 4.4 + (i % 2) * 1.1,
      col: DUST_COLS[i % DUST_COLS.length],
    }));
    e.feeds.push({ sx: x, sy: y, t: 0, dur: FEED_DUR, motes, starFired: false, dustFired: false });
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

  function spawnDimStar(x, y) {
    Nest.fx.add({
      x: x - 1, y: y - 4, vy: -2.2, life: 1.35, sway: 0.06,
      glyph: 'star', color: '#D0BE8E', alpha: 0.64, layer: 'front',
    });
    for (let i = 0; i < 2; i++) {
      Nest.fx.add({
        x: x + Nest.rnd(-2.2, 2.2), y: y - 1 + Nest.rnd(-1.5, 0.5),
        vx: Nest.rnd(-1.0, 1.0), vy: -Nest.rnd(1.8, 3.0), sway: 0.05,
        life: Nest.rnd(0.55, 0.85), color: i === 0 ? '#D2C092' : '#C8C0B2', alpha: 0.42, layer: 'front',
      });
    }
  }

  function update(dt) {
    const waitingFood = holdingCookie();
    for (let i = entries.length - 1; i >= 0; i--) {
      const e = entries[i];
      const pauseClose = e.kind === 'ghost' && e.phase === 'show' && (waitingFood || e.feeds.length > 0);
      if (!pauseClose) e.t += dt;
      if (e.pokeT > 0) e.pokeT = Math.max(0, e.pokeT - dt);

      // 更新小幽灵柔和星尘吸收动画。
      if (e.feeds && e.feeds.length) {
        const im = Nest.img.ghost;
        const ix = im ? Nest.clamp(Math.round(e.box.x + (e.box.w - im.width) / 2), 0, 120 - im.width) : e.box.x;
        const iy = im ? Math.round(e.box.y - im.height - 1.5) : e.box.y - 8;
        const cx = ix + (im ? im.width / 2 : 2.5);
        for (let j = e.feeds.length - 1; j >= 0; j--) {
          const f = e.feeds[j];
          f.t += dt;
          if (!f.dustFired && f.t >= 0.36) {
            f.dustFired = true;
            Nest.fx.add({
              x: cx - 4.2, y: iy + 2.5, vx: 0.8, vy: -1.6, sway: 0.04,
              life: 0.55, color: '#CFC4AE', alpha: 0.40, layer: 'front',
            });
          }
          if (!f.starFired && f.t >= 1.06) {
            f.starFired = true;
            spawnDimStar(cx, iy);
          }
          if (f.t >= f.dur) e.feeds.splice(j, 1);
        }
      }

      if (e.phase === 'open' && e.t >= OPEN_DUR) {
        e.phase = 'show';
        e.t = 0;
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
    const { box, boxIdx, kind, phase, t, pokeT } = e;
    const p = phase === 'open' ? Math.min(1, t / OPEN_DUR)
      : phase === 'close' ? Math.max(0, 1 - t / CLOSE_DUR)
      : 1;
    const ease = Nest.easeOut(p);

    const beat = p < 0.30 ? 0 : p < 0.62 ? 1 : 2;
    Nest.light.draw(ctx, Nest.img[`gift_lid${boxIdx}_${beat}`], box.x - 2, box.y - 3, 1, Math.min(1, p * 2.5));

    const im = Nest.img[kind];
    if (im && p > 0.15) {
      const vis = Math.min(1, (p - 0.15) / 0.85);
      const isFloat = FLOAT_ITEMS.includes(kind);
      const feeding = kind === 'ghost' && e.feeds && e.feeds.length > 0;
      let feedLift = 0, feedGlow = 0, feedBlush = 0;
      if (feeding) {
        for (const f of e.feeds) {
          if (f.t >= 0.32 && f.t < 1.06) {
            const fp = (f.t - 0.32) / 0.74;
            feedLift = Math.max(feedLift, Math.sin(fp * Math.PI) * 1.3);
            feedGlow = Math.max(feedGlow, 0.25 + 0.55 * fp);
            feedBlush = Math.max(feedBlush, 0.45 * fp);
          } else if (f.t >= 1.06) {
            const fp = Math.min(1, (f.t - 1.06) / (f.dur - 1.06));
            feedLift = Math.max(feedLift, Math.sin((1 - fp) * Math.PI * 0.5) * 1.4);
            feedGlow = Math.max(feedGlow, (1 - fp) * 0.75);
            feedBlush = Math.max(feedBlush, (1 - fp) * 0.50);
          }
        }
      }
      const bob = phase === 'show' && isFloat && !feeding ? Math.sin(Nest.clock * 2.4) * 0.50 : 0;
      const pokeLift = pokeT > 0 ? Math.sin((pokeT / 0.22) * Math.PI) * 1.5 : 0;
      const hover = ease * (isFloat ? 1.5 : 1.0) + pokeLift + bob + feedLift;
      const ix = Nest.clamp(Math.round(box.x + (box.w - im.width) / 2), 0, 120 - im.width);
      const iy = Math.round(box.y - im.height * (0.4 + 0.6 * ease) - hover);
      const alpha = vis * (kind === 'ghost' ? (feeding ? 0.88 : 0.82) : 1);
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
        ctx.globalAlpha = feedGlow * 0.20;
        const gx = ix + im.width / 2, gy = iy + im.height / 2;
        const g = ctx.createRadialGradient(gx, gy, 0.5, gx, gy, 5.2);
        g.addColorStop(0, 'rgba(220,200,148,0.85)');
        g.addColorStop(1, 'rgba(200,180,130,0)');
        ctx.fillStyle = g;
        ctx.fillRect(gx - 6, gy - 6, 12, 12);
      }
      ctx.restore();

      // 绘制飞向小幽灵的饼干与柔暗星尘螺旋吸收。
      if (feeding) {
        const gcx = ix + im.width / 2, gcy = iy + im.height / 2;
        const cookieIm = Nest.img.cookie_one;
        for (const f of e.feeds) {
          if (f.t < 0.34) {
            const fp = Nest.easeOut(f.t / 0.34);
            const cx = Nest.lerp(f.sx, gcx - 4.4, fp);
            const cy = Nest.lerp(f.sy, gcy - 0.3, fp) - Math.sin(fp * Math.PI) * 2.0;
            Nest.light.draw(ctx, cookieIm, Math.round(cx - 1.5), Math.round(cy - 1.5));
          } else if (f.t < 1.08) {
            const fp = (f.t - 0.34) / 0.74;
            if (fp < 0.36) {
              const ca = 1 - fp / 0.36;
              Nest.light.draw(ctx, cookieIm, Math.round(gcx - 5.9), Math.round(gcy - 1.8 - fp * 1.4), 1, ca);
            }
            const ma = Math.sin(Math.min(1, fp * 1.1) * Math.PI) * 0.62;
            ctx.globalAlpha = ma;
            for (const m of f.motes) {
              const ang = m.a0 + fp * Math.PI * 1.7;
              const r = m.r0 * (1 - Nest.easeIO(fp));
              const mx = gcx + Math.cos(ang) * r;
              const my = gcy + Math.sin(ang) * r * 0.62;
              ctx.fillStyle = Nest.light.tint(m.col, mx, my, 0.45);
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

  Nest.gifts = { BOXES, ITEMS, current, isOpen, open, close, keepOpen, canFeed, feedCookie, click, update, draw };
})();
