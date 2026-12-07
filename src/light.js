// 房间环境光，局部暖光，贴图着色和角色毛边反光。
(() => {
  const AMB_LIT = {
    day:   [1.04, 1.03, 1.02],
    dusk:  [0.94, 0.90, 0.96],
    night: [0.52, 0.56, 0.76],
  };
  const AMB_DIM = {
    day:   [1.02, 1.01, 1.00],
    dusk:  [0.80, 0.78, 0.88],
    night: [0.36, 0.39, 0.56],
  };
  const WARM_RIM = '#FFCE86';

  function ambFor(time, litK, openK) {
    const aL = AMB_LIT[time], aD = AMB_DIM[time];
    const open = [0, 1, 2].map((i) => aD[i] + (aL[i] - aD[i]) * litK);
    const mul = time === 'night' ? 0.80 : 0.76;
    const cm = mul + (1 - mul) * openK;
    return { amb: open.map((v) => v * cm), ambOpen: open };
  }

  // 采样单点环境光，暖光与姜饼屋夜光。
  function at(x, y) {
    const R = Nest.room;
    const { a, b, k } = R.blend;
    const mushK = R.mushK, treeK = R.treeK, openK = R.openK;
    const litK = Math.max(mushK, treeK);

    const sA = ambFor(a, litK, openK), sB = ambFor(b, litK, openK);
    const amb = a === b ? sA.amb : sA.amb.map((v, i) => v + (sB.amb[i] - v) * k);
    const ambOpen = a === b ? sA.ambOpen : sA.ambOpen.map((v, i) => v + (sB.ambOpen[i] - v) * k);
    const gg = R.ghGlow();

    const d1 = Math.hypot(x - 37, (y - 77) * 1.15);
    const d2 = Math.hypot(x - 10, (y - 78) * 1.15);
    const dm = Math.min(d1, d2);
    const dg = Math.hypot(x - 60.5, (y - 39.5) * 1.05);
    const dt = Math.hypot(x - 101, y - 36);
    const ds = Math.hypot(x - 101, y - 11);

    const kmB = Math.max(0, 1 - dm / 54) ** 1.5 * 0.58;
    const kmD = Math.max(0, 1 - dm / 22) ** 1.5 * 0.14;
    const km = kmD + (kmB - kmD) * mushK;
    const kg = Math.max(0, 1 - dg / 21) ** 1.45 * 0.46 * gg;
    const kt = Math.max(0, 1 - dt / 34) ** 1.4 * 0.26 * treeK;
    const ks = Math.max(0, 1 - ds / 10) ** 1.5 * 0.24 * treeK;
    const warm = Math.min(1, km + kg + kt * 0.6);

    let lift = 0;
    if (ambOpen[0] < 1) {
      const lmB = Math.max(0, 1 - dm / 66) ** 0.9;
      const lmD = Math.max(0, 1 - dm / 26) ** 0.9 * 0.22;
      const lm = lmD + (lmB - lmD) * mushK;
      const lt = (Math.max(0, 1 - dt / 30) * 0.30 + ks) * treeK;
      const lg = Math.max(0, 1 - dg / 24) ** 1.05 * 0.55 * gg;
      lift = Math.min(1, lm * 0.85 + lt + lg);
    }
    const m = amb.map((v, i) => v + Math.max(0, 1 - ambOpen[i]) * lift);
    return { warm, m };
  }

  const tmpMap = new Map();
  function scratch(w, h) {
    const k = `${w}x${h}`;
    let o = tmpMap.get(k);
    if (!o) {
      const cv = document.createElement('canvas');
      cv.width = w; cv.height = h;
      o = { cv, ctx: cv.getContext('2d') };
      tmpMap.set(k, o);
    }
    return o;
  }

  // 贴图光照着色。
  function lit(im, x, y, strength = 1) {
    const { warm, m } = at(x, y);
    const w = warm * 0.48 * strength;
    const mr = 1 + (m[0] - 1) * strength;
    const mg = 1 + (m[1] - 1) * strength;
    const mb = 1 + (m[2] - 1) * strength;
    if (w < 0.01 && Math.abs(mr - 1) < 0.01 && Math.abs(mg - 1) < 0.01 && Math.abs(mb - 1) < 0.01) return im;
    const { cv: tmp, ctx: tctx } = scratch(im.width, im.height);
    tctx.globalCompositeOperation = 'source-over';
    tctx.clearRect(0, 0, im.width, im.height);
    tctx.drawImage(im, 0, 0);
    if (w >= 0.01) {
      tctx.globalCompositeOperation = 'source-atop';
      tctx.fillStyle = `rgba(255,194,104,${w})`;
      tctx.fillRect(0, 0, im.width, im.height);
    }
    tctx.globalCompositeOperation = 'multiply';
    tctx.fillStyle = `rgb(${Math.min(255, Math.round(mr * 255))},${Math.min(255, Math.round(mg * 255))},${Math.min(255, Math.round(mb * 255))})`;
    tctx.fillRect(0, 0, im.width, im.height);
    tctx.globalCompositeOperation = 'destination-in';
    tctx.drawImage(im, 0, 0);
    tctx.globalCompositeOperation = 'source-over';
    return tmp;
  }

  function draw(ctx, im, x, y, strength = 1, alpha = 1) {
    if (alpha <= 0.01) return;
    const prev = ctx.globalAlpha;
    ctx.globalAlpha = prev * alpha;
    ctx.drawImage(lit(im, x + im.width / 2, y + im.height / 2, strength), x, y);
    ctx.globalAlpha = prev;
  }

  function tint(hex, x, y, strength = 1) {
    let r = parseInt(hex.slice(1, 3), 16);
    let g = parseInt(hex.slice(3, 5), 16);
    let b = parseInt(hex.slice(5, 7), 16);
    const { warm, m } = at(x, y);
    const w = warm * 0.48 * strength;
    r += (255 - r) * w; g += (194 - g) * w; b += (104 - b) * w;
    const mr = 1 + (m[0] - 1) * strength;
    const mg = 1 + (m[1] - 1) * strength;
    const mb = 1 + (m[2] - 1) * strength;
    return `rgb(${Math.min(255, Math.round(r * mr))},${Math.min(255, Math.round(g * mg))},${Math.min(255, Math.round(b * mb))})`;
  }

  // 狐狸受光毛边反光采样。
  function rimAt(x, y) {
    const R = Nest.room;
    const fx = x, fy = y - 6;
    const dm = Math.min(Math.hypot(fx - 37, (fy - 77) * 1.15), Math.hypot(fx - 10, (fy - 78) * 1.15));
    const dt = Math.hypot(fx - 101, fy - 36);
    const dg = Math.hypot(fx - 60.5, (fy - 39.5) * 1.05);
    const warmRim = Math.min(0.42, Math.max(0, 1 - dm / 34) * (0.05 + 0.37 * R.mushK));
    const treeRim = Math.min(0.32, Math.max(0, 1 - dt / 32) * 0.32) * R.treeK;
    const ghRim = Math.min(0.30, Math.max(0, 1 - dg / 22) * 0.30) * R.ghGlow();
    return { k: Math.max(warmRim, treeRim, ghRim), color: WARM_RIM };
  }

  Nest.light = { at, lit, draw, tint, rimAt };
})();
