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
  const OPEN_DUR = 0.36;
  const CLOSE_DUR = 0.27;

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
    e.phase = 'close';
  }

  function open(boxIdx, kind, autoClose = 0) {
    const idx = boxIdx % BOXES.length;
    for (let i = entries.length - 1; i >= 0; i--) {
      if (entries[i].boxIdx === idx) entries.splice(i, 1);
      else if (entries[i].phase !== 'close') closeEntry(entries[i]);
    }
    const box = BOXES[idx];
    entries.push({ box, boxIdx: idx, kind, phase: 'open', t: 0, sparkT: 0.9, pokeT: 0, autoClose });
    Nest.fx.sparkle(box.x + box.w / 2, box.y - 2, 1, 'back', 0.60);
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
      const kind = Nest.pick(ITEMS, 'gift');
      open(i, kind, 3.8);
      Nest.emit('giftOpened', i, kind);
      return true;
    }
    return false;
  }

  function update(dt) {
    for (let i = entries.length - 1; i >= 0; i--) {
      const e = entries[i];
      e.t += dt;
      if (e.pokeT > 0) e.pokeT = Math.max(0, e.pokeT - dt);
      if (e.phase === 'open' && e.t >= OPEN_DUR) {
        e.phase = 'show';
        e.t = 0;
      } else if (e.phase === 'show') {
        e.sparkT -= dt;
        if (SELF_LIT.includes(e.kind) && e.sparkT <= 0) {
          e.sparkT = Nest.rnd(1.2, 1.9);
          Nest.fx.sparkle(e.box.x + e.box.w / 2, e.box.y - 3, 1, 'back', 0.55);
        }
        if (e.autoClose > 0 && e.t >= e.autoClose) { closeEntry(e); Nest.emit('giftClosed', e.boxIdx); }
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
      const bob = phase === 'show' && isFloat ? Math.sin(t * 4) * 0.6 : 0;
      const pokeLift = pokeT > 0 ? Math.sin((pokeT / 0.22) * Math.PI) * 1.5 : 0;
      const hover = ease * (isFloat ? 1.5 : 1.0) + pokeLift + bob;
      const ix = Nest.clamp(Math.round(box.x + (box.w - im.width) / 2), 0, 120 - im.width);
      const iy = Math.round(box.y - im.height * (0.4 + 0.6 * ease) - hover);
      const alpha = vis * (kind === 'ghost' ? 0.82 : 1);
      const strength = SELF_LIT.includes(kind) ? 0.30 : (kind === 'ghost' ? 0.80 : 1);
      // 裁切在盒口上沿，避免彩蛋弹出/收回时穿出礼盒正面。
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, 120, box.y + 1);
      ctx.clip();
      Nest.light.draw(ctx, im, ix, iy, strength, alpha);
      ctx.restore();
    }
  }

  function draw(ctx) {
    for (const e of entries) drawEntry(ctx, e);
  }

  Nest.gifts = { BOXES, ITEMS, current, isOpen, open, close, keepOpen, click, update, draw };
})();
