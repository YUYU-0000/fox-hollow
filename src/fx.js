// 像素粒子与情绪图标特效系统。
(() => {
  const { rnd, clamp } = Nest;
  const list = [];

  // 像素气泡图标点阵。
  const GLYPHS = {
    heart:       [[[0, 0], [2, 0], [0, 1], [1, 1], [2, 1], [1, 2]], '#F07A8E'],
    z:           [[[0, 0], [1, 0], [2, 0], [1, 1], [0, 2], [1, 2], [2, 2]], '#E8ECFF'],
    exclaim:     [[[0, 0], [0, 1], [0, 2], [0, 4]], '#FFE892'],
    exclaim_red: [[[0, 0], [0, 1], [0, 2], [0, 4]], '#E8544E'],
    question:    [[[0, 0], [1, 0], [2, 0], [2, 1], [1, 2], [1, 4]], '#F8F8FF'],
    dots:        [[[0, 0], [2, 0], [4, 0]], '#ECE6DA'],
    tilde:       [[[0, 1], [1, 0], [2, 1], [3, 0]], '#F8EEE0'],
    angry:       [[[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]], '#E4524A'],
    star:        [[[1, 0], [0, 1], [1, 1], [2, 1], [1, 2]], '#FFE47C'],
    note:        [[[1, 0], [2, 0], [1, 1], [1, 2], [0, 2], [0, 3], [1, 3]], '#FFE286'],
    sweat:       [[[1, 0], [0, 1], [1, 1], [2, 1], [0, 2], [1, 2], [2, 2], [1, 3]], '#A8DDF4'],
  };

  function placeOrbit(p) {
    const o = p.orbit, c = o.at(), a = o.a0 + p.age * (o.speed || 5.0);
    p.x = clamp(c.x + Math.cos(a) * o.r - 1, 1, 116);
    p.y = clamp(c.y + Math.sin(a) * o.r * 0.38 - 1, 1, 86);
  }

  function placeAnchor(p) {
    const c = p.anchor();
    const sw = p.sway ? Math.sin(p.age * 3.2) * p.sway * 10 : 0;
    p.x = clamp(c.x + p.ox + sw, 1, 115);
    p.y = clamp(c.y + p.oy, 1, 85);
  }

  function add(p) {
    const item = { vx: 0, vy: 0, g: 0, age: 0, sway: 0, ox: 0, oy: 0, alpha: 1, layer: 'front', ...p };
    if (item.orbit) placeOrbit(item);
    else if (item.anchor) placeAnchor(item);
    list.push(item);
    return item;
  }

  // 生成支持固定坐标或锚点跟随的情绪图标参数。
  function posArgs(a, b, c) {
    if (typeof a === 'function') return { anchor: a, ox: b || 0, oy: c || 0, x: 0, y: 0 };
    return { x: a, y: b };
  }

  function update(dt) {
    for (const p of list) {
      p.age += dt;
      if (p.orbit) {
        placeOrbit(p);
        continue;
      }
      if (p.anchor) {
        p.vy += p.g * dt;
        p.ox += p.vx * dt;
        p.oy += p.vy * dt;
        placeAnchor(p);
        continue;
      }
      p.vy += p.g * dt;
      p.x += (p.vx + (p.sway ? Math.sin(p.age * 3) * p.sway * 50 : 0)) * dt;
      p.y += p.vy * dt;
      if (p.floor && p.y >= p.floor) { p.y = p.floor; p.vx = p.vy = p.g = 0; }
    }
    for (let i = list.length - 1; i >= 0; i--) {
      const p = list[i];
      if (p.age >= p.life || (p.clipTop && p.y < p.clipTop)) list.splice(i, 1);
    }
  }

  function alphaOf(p) {
    const r = p.age / Math.max(0.001, p.life);
    let a = (p.orbit || p.loading)
      ? (r > 0.78 ? Math.max(0, (1 - r) / 0.22) : 1)
      : p.glyph ? (r > 0.50 ? Math.max(0, (1 - r) / 0.50) : 1)
      : (r > 0.65 ? Math.max(0, (1 - r) / 0.35) : 1);
    const fi = p.fadeIn != null ? p.fadeIn : (p.glyph && !p.orbit ? 0.08 : 0);
    if (fi && r < fi) a *= r / fi;
    return a * p.alpha;
  }

  function draw(ctx, layer = 'front') {
    for (const p of list) {
      if (p.layer !== layer) continue;
      const a = alphaOf(p);
      if (a <= 0.01) continue;
      ctx.globalAlpha = a;
      if (p.loading) {
        // 刚醒来“脑袋加载中”逐点闪烁省略号（. -> .. -> ...）。
        const cycle = (p.age % 1.65) / 1.65;
        const n = cycle < 0.22 ? 1 : cycle < 0.44 ? 2 : cycle < 0.78 ? 3 : 0;
        const bx = Math.round(p.x - 2), by = Math.round(p.y);
        ctx.fillStyle = p.color || '#F4EEE2';
        for (let i = 0; i < n; i++) {
          const lift = i === n - 1 && cycle < 0.60 ? -1 : 0;
          ctx.fillRect(bx + i * 2, by + lift, 1, 1);
        }
      } else if (p.glyph) {
        const g = GLYPHS[p.glyph];
        if (g) {
          ctx.fillStyle = p.color || g[1];
          const bx = Math.round(p.x), by = Math.round(p.y);
          for (const [dx, dy] of g[0]) ctx.fillRect(bx + dx, by + dy, 1, 1);
        }
      } else {
        ctx.fillStyle = p.lit && Nest.light ? Nest.light.tint(p.color, p.x, p.y) : p.color;
        ctx.fillRect(Math.round(p.x), Math.round(p.y), 1, 1);
      }
    }
    ctx.globalAlpha = 1;
  }

  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

  function has(layer = 'front') {
    return list.some((p) => p.layer === layer);
  }

  Nest.fx = {
    add, update, draw, has,
    dust(x, y, n = 3) {
      for (let i = 0; i < n; i++) {
        const side = i % 2 ? 1 : -1;
        add({ x: x + side * (3 + Math.random() * 3.5), y: y - 1, vy: -(3 + Math.random() * 4.5), life: 0.36, color: '#C9A37A', alpha: 0.82, lit: true });
      }
    },
    z(a, b, c) { add({ ...posArgs(a, b, c), vy: -4.2, life: 2.2, sway: 0.14, glyph: 'z' }); },
    heart(a, b, c) { add({ ...posArgs(a, b, c), vy: -4.6, life: 1.8, sway: 0.14, glyph: 'heart' }); },
    angry(a, b, c) { add({ ...posArgs(a, b, c), vy: -2.0, life: 1.3, glyph: 'angry' }); },
    exclaim(a, b, c) { add({ ...posArgs(a, b, c), vy: -1.8, life: 1.2, glyph: 'exclaim' }); },
    exclaimRed(a, b, c) { add({ ...posArgs(a, b, c), vy: -2.2, life: 1.15, glyph: 'exclaim_red' }); },
    question(a, b, c) { add({ ...posArgs(a, b, c), vy: -1.5, life: 1.6, glyph: 'question' }); },
    dots(a, b, c) { add({ ...posArgs(a, b, c), vy: -1.0, life: 1.9, glyph: 'dots' }); },
    tilde(a, b, c) { add({ ...posArgs(a, b, c), vy: -1.8, life: 1.4, sway: 0.08, glyph: 'tilde' }); },
    star(a, b, c) { add({ ...posArgs(a, b, c), vy: -3.2, life: 1.4, sway: 0.10, glyph: 'star' }); },
    note(a, b, c) { add({ ...posArgs(a, b, c), vx: 1.2, vy: -4.0, life: 1.55, sway: 0.14, glyph: 'note' }); },
    sweat(a, b, c) {
      const base = posArgs(a, b, c);
      add({ ...base, vy: 1.8, g: 12, life: 0.95, glyph: 'sweat' });
      const hi = typeof a === 'function'
        ? { anchor: a, ox: (b || 0) + 1, oy: (c || 0) + 1, x: 0, y: 0 }
        : { x: a + 1, y: b + 1 };
      add({ ...hi, vy: 1.8, g: 12, life: 0.95, color: '#EEFAFF', alpha: 0.95, lit: true });
    },
    tear(a, b, c) { add({ ...posArgs(a, b, c), vy: 3.0, g: 14, life: 0.85, color: '#7AC8F4', alpha: 0.95, lit: true }); },
    puff(x, y, face = 1) {
      add({ x, y, vx: face * 2.5, vy: -2.2, sway: 0.06, life: 0.85, fadeIn: 0.2, color: '#ECF4FC', alpha: 0.60, lit: true });
    },
    dizzy(at, dur = 1.6) {
      Nest.fx.clear('groggy');
      const live = list.filter((p) => p.tag === 'dizzy');
      if (live.length === 3) {
        for (const p of live) {
          p.orbit.at = at;
          p.life = Math.max(p.life, p.age + dur);
        }
        return;
      }
      Nest.fx.clear('dizzy');
      const cols = ['#FFE47C', '#FFF6BE', '#FFD166'];
      for (let k = 0; k < 3; k++) {
        add({
          x: 0, y: 0, life: dur, glyph: 'star', color: cols[k], tag: 'dizzy',
          orbit: { at, a0: (k * Math.PI * 2) / 3, r: 4.5, speed: 5.2 },
        });
      }
    },
    loading(at, dur = 2.8) {
      if (list.some((p) => p.tag === 'dizzy')) return;
      const live = list.find((p) => p.tag === 'groggy');
      if (live) {
        live.anchor = at;
        live.life = Math.max(live.life, live.age + dur);
        return;
      }
      add({
        anchor: at, ox: 0, oy: 0, x: 0, y: 0, life: dur,
        loading: true, tag: 'groggy', color: '#F4EEE2', alpha: 0.94, fadeIn: 0.12,
      });
    },
    clear(tag) {
      for (let i = list.length - 1; i >= 0; i--) if (list[i].tag === tag) list.splice(i, 1);
    },
    crumb(x, y, floorY, n = 3, cols = ['#F4C878', '#5A2A12', '#D4883E'], g = 240, life = 0.48) {
      for (let i = 0; i < n; i++) {
        add({
          x: x + rnd(-1.0, 1.4), y, vx: rnd(-4.5, 4.5), vy: -rnd(4.0, 8.5), g,
          life, floor: floorY - 1, color: cols[i % cols.length], lit: true,
        });
      }
    },
    droplet(x, y, col = '#965830') {
      add({ x, y, vx: rnd(-2.0, 2.4), vy: -5.8, g: 48, life: 0.34, color: col, alpha: 0.88, lit: true });
    },
    sparkle(x, y, n = 1, layer = 'back', alpha = 0.65) {
      const cols = ['#FFE680', '#FFF8D6', '#C8E6FF'];
      for (let i = 0; i < n; i++) {
        add({
          x: x + rnd(-2.5, 2.5), y: y + rnd(-2.0, 0.5),
          vx: rnd(-1.6, 1.6), vy: -rnd(2.2, 4.0), sway: 0.06,
          life: rnd(0.55, 0.85), color: cols[i % 3], alpha, layer,
        });
      }
    },
    fur(x, y, n = 4) {
      const cols = ['#F08A3A', '#FFF1DC', '#C86824'];
      for (let i = 0; i < n; i++) {
        add({ x: x + rnd(-4.5, 4.5), y: y + rnd(-3.0, 2.0), vx: rnd(-7, 7), vy: -rnd(5, 11), g: 12, sway: 0.18, life: rnd(0.95, 1.45), color: cols[i % 3], lit: true });
      }
    },
    flutter(x, y, cols = ['#B9D4F4', '#FFF1DC', '#F49AA0'], n = 3, layer = 'front', alpha = 0.80) {
      for (let i = 0; i < n; i++) {
        add({
          x: x + rnd(-3.5, 3.5), y: y + rnd(-3, 1.5),
          vx: rnd(-2.8, 2.8), vy: -rnd(2.6, 5.6), sway: 0.12,
          life: rnd(0.65, 1.05), color: cols[i % cols.length], alpha, layer, lit: true,
        });
      }
    },
    wisp(x, y, alpha = 0.48, layer = 'back') {
      add({ x, y, vy: -2.6, sway: 0.06, life: 1.15, fadeIn: 0.20, color: '#FFF8F0', alpha, layer, lit: true });
    },
    pick,
  };
})();
