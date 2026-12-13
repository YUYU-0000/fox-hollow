// 照相机快门，闪光，相片和拖放存档。
(() => {
  const { clamp, easeOut } = Nest;
  const P = Nest.prop;
  const B = Nest.room.BOUNDS;
  const HOME = { x: 102, y: 77 };

  const store = Nest.store('hollow.camera');
  const item = P.create('camera', 8, 6, HOME.x, HOME.y);
  let flashT = 0;
  let photo = null;

  const save = () => store.save({ x: Math.round(item.x), y: Math.round(item.y) });
  const saved = store.load();
  if (saved && Number.isFinite(+saved.x) && Number.isFinite(+saved.y)) {
    item.x = +saved.x;
    item.y = +saved.y;
    P.clampSaved(item);
  }

  const onFloor = () => item.state === 'rest' && item.bottom() >= B.floorMin - 2;
  const ready = () => onFloor() && flashT <= 0;

  // 快门拍照，触发闪光与相片弹出。
  function snap(by = 'user') {
    if (item.state !== 'rest' || flashT > 0.08) return false;
    item.hop = 0.12;
    flashT = 0.24;
    photo = { t: 0, dur: 1.90 };
    Nest.emit('cameraSnap', item, by);
    return true;
  }

  const handle = P.handle(item, {
    onPickUp() {
      photo = null;
      flashT = 0;
      Nest.emit('cameraTaken', item);
    },
    onThrow(vx, vy) { item.floorY = P.drop(item, vx, vy); },
    onPoke() { snap('user'); },
  });

  function update(dt) {
    if (flashT > 0) flashT = Math.max(0, flashT - dt);
    if (photo) {
      photo.t += dt;
      if (photo.t >= photo.dur) photo = null;
    }
    P.stepBody(item, dt, {
      grav: 310, wallBounce: 0.22, floorBounce: 0.14, hitMin: 110, vxKeep: 0.30,
      onSettle() {
        if (onFloor()) Nest.emit('cameraPlaced', item);
        save();
      },
    });
  }

  function drawables() {
    const behind = P.onWinSill(item);
    const list = [
      P.shadowDrawable(item, 7, onFloor()),
      {
        y: P.layerY(item),
        behindCurtain: behind,
        draw(ctx) { P.drawSprite(ctx, Nest.img.camera, item); },
      },
    ];
    if (flashT > 0 || photo) {
      list.push({
        y: P.layerY(item) + 0.1,
        behindCurtain: behind,
        draw(ctx) { drawOverlay(ctx); },
      });
    }
    return list;
  }

  function drawOverlay(ctx) {
    const x = Math.round(item.x + item.ox);
    const y = Math.round(item.y + item.oy - (item.hop > 0.04 ? 1 : 0));

    // 快门镜头闪光。
    if (flashT > 0) {
      const p = flashT / 0.24;
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      const g = ctx.createRadialGradient(x + 4.5, y + 3, 0.5, x + 4.5, y + 3, 7);
      g.addColorStop(0, `rgba(255,252,236,${0.65 * p})`);
      g.addColorStop(1, 'rgba(255,246,214,0)');
      ctx.fillStyle = g;
      ctx.fillRect(x - 3, y - 4, 15, 14);
      ctx.restore();
      ctx.globalAlpha = Math.min(1, p * 1.4);
      ctx.fillStyle = '#FFFDF6';
      ctx.fillRect(x + 4, y + 2, 1, 1);
      ctx.globalAlpha = 1;
    }

    // 拍照弹出的相片（从机身顶部出片口滑出，不压镜头正面）。
    if (photo) {
      const { t, dur } = photo;
      const slide = easeOut(Math.min(1, t / 0.36));
      const alpha = easeOut(Math.min(1, (dur - t) / 0.42));
      const slotY = y + 1;
      const py = clamp(Math.round(slotY - slide * 7.5), 3, 82);
      const px = clamp(x + 2, 4, 112);
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, 120, slotY);
      ctx.clip();
      Nest.light.draw(ctx, Nest.img.polaroid, px, py, 0.90, alpha);
      ctx.restore();
    }
  }

  Nest.camera = { item, handle, onFloor, ready, snap, update, drawables, drawOverlay };
})();
