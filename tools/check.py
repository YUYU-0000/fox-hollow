# 自动检查，模拟多段 20 分钟运行和随机操作，无报错无卡住则输出都好。
import os
import sys
from playwright.sync_api import sync_playwright

n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')
STEPS = 24000
RUN = """([steps, mess]) => {
  Nest.log.clear();
  const H = Nest.hand, rnd = Nest.rnd, plan = [];
  let next = 100;
  const spots = [[20, 10], [108, 40], [60, 20], [20, 60], [100, 72], [62, 74]];
  const roomClicks = [[100, 30], [20, 25], [37, 78], [33, 38], [22, 79], [60, 39], [88, 59], [107, 60]];
  function user(i) {
    const r = Math.random();
    const c = Nest.fox;
    const at = (x, y) => () => H.down(x, y);
    if (r < 0.34) {
      const b = c.box(), [tx, ty] = spots[Math.floor(Math.random() * spots.length)];
      if (Math.random() < 0.25) {
        plan.push([i, at((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)]);
        for (let a = 0; a < 16; a++) {
          const ang = (a / 14) * Math.PI * 2;
          plan.push([i + 6 + a, () => H.move(60 + Math.cos(ang) * 24, 42 + Math.sin(ang) * 18)]);
        }
        plan.push([i + 23, () => H.up()]);
      } else {
        plan.push(
          [i, at((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)],
          [i + 8, () => H.move(tx, ty)],
          [i + 10, () => H.move(tx + rnd(-6, 6), ty + rnd(-6, 6))],
          [i + 11, () => H.up()],
        );
      }
    } else if (r < 0.52) {
      const b = c.box();
      plan.push([i, at((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)], [i + 1, () => H.up()]);
    } else if (r < 0.68) {
      const [x, y] = roomClicks[Math.floor(Math.random() * roomClicks.length)];
      plan.push([i, () => { if (!Nest.gifts.click(x, y)) Nest.room.click(x, y); }]);
    } else if (r < 0.86) {
      const hs = [...Nest.food.handles, Nest.book.handle, Nest.camera.handle].filter((h) => h.hit(h.center().x, h.center().y));
      if (!hs.length) return;
      const h = hs[Math.floor(Math.random() * hs.length)], ctr = h.center();
      const tx = rnd(14, 106), ty = rnd(14, 80);
      if (Math.random() < 0.35 && (h === Nest.book.handle || h === Nest.camera.handle)) {
        plan.push([i, at(ctr.x, ctr.y)], [i + 1, () => H.up()]);
      } else {
        plan.push([i, at(ctr.x, ctr.y)], [i + 10, () => H.move(tx, ty)]);
        for (let k = 0; k < 4 && Math.random() < 0.5; k++) {
          plan.push([i + 13 + k * 3, () => H.move(tx + (k % 2 ? 8 : -8), ty)]);
        }
        plan.push([i + 30, () => H.up()]);
      }
    } else {
      const p = Nest.food.plate, ctr = p.center();
      plan.push([i, at(ctr.x, ctr.y)], [i + 1, () => H.up()]);
      const feed = Math.random() < 0.5;
      plan.push([i + 6, () => {
        const m = Nest.fox.mouth();
        feed ? H.move(m.x, m.y) : H.move(rnd(46, 82), rnd(66, 78));
      }]);
      plan.push([i + 24, () => { H.down(H.x, H.y); H.up(); }]);
    }
  }
  for (let i = 0; i < steps; i++) {
    if (mess && i >= next) { user(i); next = i + 40 + Math.floor(Math.random() * 180); }
    for (let k = plan.length - 1; k >= 0; k--) {
      if (plan[k][0] === i) {
        try { plan[k][1](); } catch (e) { Nest.log.error(e); }
        plan.splice(k, 1);
      }
    }
    try { __step(0.05, i % 10 === 0); } catch (e) { Nest.log.error(e); return Nest.log.text(); }
  }
  return Nest.log.text();
}"""

bad = 0
with sync_playwright() as p:
    chrome = os.environ.get('CHROME')
    b = p.chromium.launch(
        executable_path=chrome or None,
        channel=None if chrome else 'chrome',
        args=['--allow-file-access-from-files', '--disable-gpu'],
    )
    pg = b.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    for k in range(n):
        hour = (k * 7) % 24
        warp = 1 if k % 3 == 2 else 0
        pg.goto(f'file:///{root}/index.html?preview&hour={hour}&warp={warp}')
        pg.wait_for_function('window.__ready === true')
        mess = k % 2 == 1
        log = pg.evaluate(RUN, [STEPS, mess])
        if log or errors:
            bad += 1
            print(f'第 {k + 1} 段（{hour} 点开始，快进 {warp}{"，乱点" if mess else ""}）：')
            for line in (log.split('\n') if log else []) + errors:
                print('  ', line)
        errors.clear()
    b.close()
print('都好' if not bad else f'{bad} 段有问题')
sys.exit(0 if not bad else 1)
