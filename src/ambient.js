// 室内氛围，含蘑菇孢子和圣诞树松针。
(() => {
  const { rnd } = Nest;
  const timer = { mote: 0.4, needle: rnd(30, 80) };
  const needles = [];

  function update(dt) {
    const R = Nest.room;

    // 蘑菇孢子。
    if (R.mushBright && (timer.mote -= dt) <= 0) {
      timer.mote = rnd(1.2, 2.3);
      const mx = Math.random() < 0.7 ? 37 + rnd(-2, 3) : 10 + rnd(-1, 2);
      Nest.fx.add({
        x: mx, y: 74, vx: rnd(-0.6, 0.6), vy: -rnd(0.8, 1.4),
        sway: 0.04, life: rnd(3.0, 4.4), fadeIn: 0.25,
        color: '#FFE0A0', alpha: 0.45, layer: 'back',
      });
    }

    // 圣诞树松针。
    if ((timer.needle -= dt) <= 0) {
      timer.needle = rnd(40, 105);
      needles.push({ x: rnd(88, 112), y: rnd(28, 50), vy: 5.8, ph: rnd(0, 6.28), rest: 0, age: 0 });
    }
    for (let i = needles.length - 1; i >= 0; i--) {
      const n = needles[i];
      n.age = (n.age || 0) + dt;
      if (n.rest > 0) { if ((n.rest -= dt) <= 0) needles.splice(i, 1); continue; }
      n.y += n.vy * dt; n.ph += dt * 3;
      if (n.y >= 66) { n.y = 66; n.rest = rnd(18, 36); }
    }
  }

  function drawWindow(ctx) {
    for (const n of needles) {
      const x = Math.round(n.x + (n.rest ? 0 : Math.sin(n.ph) * 1.5)), y = Math.round(n.y);
      const fadeIn = Math.min(1, (n.age || 1) / 0.45);
      const fadeOut = n.rest > 0 && n.rest < 1 ? n.rest : 1;
      const fade = fadeIn * fadeOut;
      if (fade < 1) ctx.globalAlpha = fade;
      ctx.fillStyle = Nest.light.tint('#3C6E42', x, y);
      ctx.fillRect(x, y, 1, 1);
      ctx.fillRect(x + (n.rest ? 1 : 0), y + (n.rest ? 0 : 1), 1, 1);
      if (fade < 1) ctx.globalAlpha = 1;
    }
  }

  function chaseTarget() {
    let n = needles.find((k) => k.x >= 80 && k.x <= 112);
    if (!n) {
      n = { x: rnd(88, 108), y: rnd(44, 52), vy: 5.8, ph: rnd(0, 6.28), rest: 0, age: 0 };
      needles.push(n);
    } else if (n.rest > 0) {
      n.rest = Math.max(n.rest, 5);
    }
    return n;
  }

  Nest.ambient = { update, drawWindow, chaseTarget };
})();
