// 树桩小窝作息，清醒值，午睡与夜间打扰烦躁唤醒。
(() => {
  const { rnd } = Nest;
  const SPOT = Nest.room.SPOT;
  const SLEEP = 15, HALF = 45, BRIGHT = 70;
  const FAST = 0.45, SLOW = 0.05;
  const SELF_WAKE = 0.2;
  const CURTAIN_SHIFT = 15;
  const ANNOY_DECAY = 40;
  const ANNOY_LIMIT = 3.6;
  const noon = () => (Nest.minutes() + 720) % 1440;

  class Night {
    init() {
      this.alert = 0;
      this.groggyUntil = 0;
      this.napUntil = 0;
      this.floorWakeAt = 0;
      this.sleepingFlag = false;
      this.goingToBed = false;
      this.lastZ = 0;
      this.annoy = 0;
      this.annoyT = 0;
      this.nightPulls = 0;
      this.pullNight = null;
      this.dragAcc = 0;
      this.clearedSleep = false;
    }

    sleeping() { return this.state === 'sleep' || this.sleepingFlag; }
    sleepBusy() { return this.sleeping() || this.goingToBed || (this.sleepTime() && this.alert < BRIGHT); }
    stop() { this.sleepingFlag = false; this.goingToBed = false; this.napUntil = 0; }
    tick(dt) { this.updateAlert(dt); }
    pose(name) { return this.dozy() ? { sit_0: 'drowsy_0', sit_1: 'drowsy_1' }[name] || name : name; }
    gait() { return this.dozy() ? 'dozy' : null; }

    resetSleepFlags() {
      this.sleepingFlag = false;
      this.goingToBed = false;
      this.napUntil = 0;
      this.floorWakeAt = 0;
    }

    bumpAnnoy(amt) {
      const elapsed = Math.max(0, Nest.clock - this.annoyT);
      this.annoy = Math.max(0, this.annoy - elapsed / ANNOY_DECAY) + amt;
      this.annoyT = Nest.clock;
      return this.annoy;
    }

    clearSleepiness() {
      this.resetSleepFlags();
      this.annoy = 0;
      this.alert = Math.max(this.alert, rnd(88, 100));
    }

    stirNight(alertAdd, annoyAdd, forceWake = false) {
      this.alert = Math.min(100, this.alert + alertAdd);
      if (forceWake || this.bumpAnnoy(annoyAdd) >= ANNOY_LIMIT || this.alert >= 84) {
        this.clearedSleep = true;
        this.clearSleepiness();
      }
    }

    // 夜间拎起与落地响应。
    lifted() {
      const wasSleeping = this.sleeping() || this.goingToBed;
      this.resetSleepFlags();
      this.dragAcc = 0;
      if (!this.sleepTime()) return;
      const p = this.plan();
      if (this.pullNight !== p.night) { this.pullNight = p.night; this.nightPulls = 0; }
      const fromBed = wasSleeping || this.alert <= SLEEP;
      if (fromBed) {
        this.nightPulls++;
        this.alert = Math.max(this.alert, rnd(52, 66));
      } else {
        this.alert = Math.min(100, Math.max(this.alert + 22, HALF + 10));
      }
      this.stirNight(0, fromBed ? 1.8 : 1.4, this.nightPulls >= 2);
    }

    onDragged(dist) {
      if (!this.sleepTime()) return;
      this.dragAcc += dist;
      if (this.dragAcc < 15) return;
      this.dragAcc -= 15;
      this.stirNight(10, 0.55);
    }

    onJolt() {
      if (!this.sleepTime()) return;
      this.stirNight(16, 1.2);
    }

    onLanded(hardest) {
      if (this.sleepTime()) {
        this.perk(hardest > 130 ? 18 : 8);
        if (this.clearedSleep) {
          this.clearedSleep = false;
          this.play([
            { img: 'sit_0', d: 0.25, sq: 1.8, fn: () => this.emote('angry') },
            { img: 'idle_1', d: 0.24, sq: 1.0 },
            { img: 'sit_0', d: 0.25 },
          ]);
          return true;
        }
        return false;
      }
      return this.noteRoughThrow ? this.noteRoughThrow(hardest) : false;
    }

    // 每日作息与清醒值。
    plan() {
      const night = Math.floor((Date.now() / 6e4 - new Date().getTimezoneOffset() - 720) / 1440);
      if (this.nightPlan && this.nightPlan.night === night) return this.nightPlan;
      const r = (k) => { const s = Math.sin(night * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s); };
      const bed = 600 + r(1) * 180, wake = 1110 + r(2) * 90;
      const selfWake = r(3) < SELF_WAKE ? bed + 60 + r(4) * (wake - bed - 120) : null;
      this.nightPlan = { night, bed, wake, selfWake };
      return this.nightPlan;
    }

    sleepTime() {
      const p = this.plan(), m = noon();
      return m >= p.bed && m < p.wake + (Nest.room.curt === 'open' ? -CURTAIN_SHIFT : CURTAIN_SHIFT);
    }

    awakeAtNight() { return this.sleepTime() && this.alert > SLEEP; }
    dozy() { return (this.awakeAtNight() && this.alert < BRIGHT) || this.groggyUntil > Nest.clock; }
    perk(amt) { if (this.awakeAtNight()) this.alert = Math.min(100, this.alert + amt); }

    updateAlert(dt) {
      if (!this.sleepTime()) {
        this.alert = 0;
        this.clearedSleep = false;
        if (!this.sleeping()) this.annoy = 0;
        return;
      }
      if (this.sleeping() || this.state === 'held' || this.state === 'fall' || this.alert <= 0) return;
      const brightRoom = Nest.room.mushBright || Nest.room.treeOn ? 0.6 : 1;
      const rate = (this.alert >= HALF ? SLOW : FAST) * brightRoom;
      this.alert = Math.max(0, this.alert - rate * dt);
    }

    // 睡眠决策与树洞入睡。
    thinkSleep() {
      if (this.sleepTime()) {
        if (this.alert <= SLEEP) { this.toBed(); return true; }
        if (this.alert < HALF) { this.doze(); return true; }
        if (this.alert < BRIGHT) { this.drowsyThing(); return true; }
        return false;
      }
      if (this.groggyUntil > Nest.clock) { this.drowsyThing(); return true; }
      const m = Nest.minutes();
      if (m >= 13 * 60 && m < 16 * 60 && Nest.roll(0.04, 'nap')) {
        this.napUntil = Nest.clock + rnd(180, 480);
        this.goBed();
        return true;
      }
      return false;
    }

    toBed() {
      this.goingToBed = true;
      if (Math.abs(this.x - SPOT.bed.x) < 12) return this.goBed();
      this.play([...this.yawn(), ...this.nod(), ...this.nod()], () => this.goBed());
    }

    doze() {
      const steps = [{ img: 'drowsy_0', d: 0.35, sq: 1.2 }];
      for (let n = Math.floor(rnd(2, 4)); n > 0; n--) steps.push(...this.nod());
      this.play(steps, () => {
        if (this.alert < 25 && Nest.roll(0.4, 'dozeOff')) return this.sleepHere();
        this.idle(rnd(1, 2));
      });
    }

    drowsyThing() {
      const what = Nest.pick([
        ['drowsySit', 8], ['warmMush', 6], [Nest.room.curt === 'open' ? 'window' : 'peek', 3], ['wander', 4],
      ], 'drowsy');
      this[what]();
    }

    drowsySit() {
      const steps = [];
      let left = rnd(3, 5.5);
      while (left > 0) {
        const a = rnd(1.2, 2.2);
        const turn = [{ img: 'drowsy_0', d: 0.12, fn: () => { this.face = -this.face; } }];
        steps.push({ img: 'drowsy_0', d: a }, ...Nest.pick([[this.nod(), 3], [this.yawn(), 2], [turn, 1]]));
        left -= a;
      }
      this.play(steps);
    }

    nod() {
      return [
        { img: 'drowsy_0', d: rnd(0.8, 1.4) },
        { img: 'drowsy_1', d: rnd(0.5, 0.85), sq: 1.0 },
        { img: 'drowsy_2', d: 0.42, sq: -1.0 },
      ];
    }

    yawn() {
      return [
        { img: 'drowsy_1', d: 0.72, sq: -2.0, fn: () => this.emote('tilde') },
        { img: 'drowsy_0', d: 0.50, sq: 1.2 },
      ];
    }

    goBed() {
      const b = SPOT.bed, entry = SPOT.stumpEntry;
      this.floorWakeAt = 0;
      this.sleepingFlag = false;
      this.goingToBed = true;
      const enterHollow = this.guard(() => {
        this.jumpTo(b.x, b.y, { dur: 0.40, h: 6.5 }, this.guard(() => {
          this.face = 1;
          this.play([{ img: 'sit_0', d: 0.25 }, { img: 'drowsy_1', d: 0.55, sq: 1.4 }, { img: 'sleep_0', d: 0.1 }], () => this.startSleep());
        }));
      });
      if (Math.hypot(this.x - b.x, this.y - b.y) < 10) {
        this.x = b.x; this.y = this.floor = b.y;
        this.face = 1;
        return this.play([{ img: 'drowsy_1', d: 0.45, sq: 1.4 }, { img: 'sleep_0', d: 0.1 }], () => this.startSleep());
      }
      this.goTo(entry.x, entry.y, enterHollow);
    }

    startSleep() {
      this.setState('sleep');
      this.alert = 0;
      this.sleepingFlag = true;
      this.goingToBed = false;
      this.jerkAt = Nest.clock + rnd(8, 20);
    }

    updateSleep(dt) {
      this.t += dt;
      if (Nest.clock - this.lastZ > 2.6) { this.lastZ = Nest.clock; this.emote('z'); }
      if (Nest.clock > this.jerkAt) { this.jerkAt = Nest.clock + rnd(8, 24); this.sqv += 1.4; }
      if (this.floorWakeAt && Nest.clock > this.floorWakeAt) return this.creepToBed();
      if (this.selfWakeDue()) return this.wakeSelf();
      const napping = this.napUntil && Nest.clock < this.napUntil;
      if (napping || (!this.napUntil && this.sleepTime())) return;
      const nap = this.napUntil;
      const inHollow = Math.hypot(this.x - SPOT.bed.x, this.y - SPOT.bed.y) < 10;
      this.resetSleepFlags();
      if (!nap) this.groggyUntil = Nest.clock + rnd(40, 95);
      this.play([
        { img: 'drowsy_1', d: 0.65 }, { img: 'drowsy_0', d: 0.55 },
        { img: 'sit_1', d: 0.16 }, { img: 'sit_0', d: 0.35, sq: 1.5 },
      ], this.guard(() => {
        if (inHollow) {
          this.jumpTo(SPOT.stumpEntry.x, SPOT.stumpEntry.y, { dur: 0.44, h: 8.0 }, this.guard(() => (nap ? this.groom() : this.morningUp())));
        } else if (nap) {
          this.groom();
        } else {
          this.morningUp();
        }
      }));
    }

    // 夜间打扰与唤醒。
    tuckBack() {
      this.sleepingFlag = true;
      this.play([
        { img: 'sleep_0', d: 0.24, wig: 0.8 },
        { img: 'sleep_1', d: 0.55, sq: 1.2, fn: () => this.emote('dots') },
      ], () => { this.setState('sleep'); this.sleepingFlag = true; });
    }

    pokeNight() {
      if (!this.sleepTime()) return false;
      this.alert = Math.min(100, Math.max(this.alert, 40) + 14);
      if (this.bumpAnnoy(1.0) >= ANNOY_LIMIT) { this.wakeAnnoyed(); return true; }
      if (this.alert < BRIGHT) {
        this.play([{ img: 'drowsy_0', d: 0.75, sq: 1.0, fn: () => this.emote('question') }, { img: 'sit_0', d: 0.25 }]);
        return true;
      }
      return false;
    }

    pokeSleeping() {
      const inHollow = this.inHollow();
      if (this.napUntil) {
        this.resetSleepFlags();
        this.task++;
        return this.play([
          { img: 'drowsy_2', d: 0.5, sq: 1.6, fn: () => this.emote('exclaim') },
          { img: 'sit_0', d: 0.3 },
        ], this.guard(() => {
          if (inHollow) this.exitHollow(() => this.idle(0.3));
          else this.idle(0.3);
        }));
      }
      this.task++;
      const a = this.bumpAnnoy(1.4);
      if (a >= ANNOY_LIMIT) return this.wakeAnnoyed();
      if (a >= 2.2) return this.tuckBack();
      this.sleepingFlag = true;
      this.play([
        { img: 'drowsy_0', d: 0.80, sq: 1.0, fn: () => this.emote('question') },
        { img: 'sleep_0', d: 0.18 },
      ], () => { this.setState('sleep'); this.sleepingFlag = true; });
    }

    lightChanged(strong) {
      if (this.sleeping()) this.disturbed(Nest.roll(0.15 + 0.25 * strong, 'lightWake'), 'light');
    }

    heardThud(x) {
      if (this.sleeping() && Math.abs(x - this.x) < 22) this.disturbed(Nest.roll(0.45, 'thudWake'), 'thud');
    }

    disturbed(wake, how) {
      const inHollow = this.inHollow();
      this.task++;
      if (this.bumpAnnoy(how === 'thud' ? 1.5 : 1.3) >= ANNOY_LIMIT) return this.wakeAnnoyed();
      if (!wake) return this.tuckBack();
      this.resetSleepFlags();
      if (this.sleepTime()) this.alert = Math.max(this.alert, rnd(48, 66));
      const start = how === 'thud'
        ? [{ img: 'drowsy_2', d: 0.65, sq: 1.8, fn: () => this.emote('exclaim') }]
        : [{ img: 'sleep_0', d: 0.24, wig: 0.8 }];
      this.play([...start, { img: 'drowsy_0', d: 0.85, fn: () => this.emote('dots') }, { img: 'sit_0', d: 0.3 }],
        this.guard(() => {
          if (inHollow) this.exitHollow(() => this.idle(0.4));
          else this.idle(0.4);
        }));
    }

    wakeAnnoyed() {
      const inHollow = this.inHollow();
      this.clearSleepiness();
      this.play([
        { img: 'drowsy_2', d: 0.30, sq: 1.6, fn: () => this.emote('angry') },
        { img: 'sit_0', d: 0.30, sq: 1.4 },
        { img: 'idle_1', d: 0.24, sq: 1.0 },
      ], this.guard(() => {
        if (inHollow) this.exitHollow(() => this.idle(0.4));
        else this.idle(0.4);
      }));
    }

    sleepHere() {
      this.alert = 0;
      this.goingToBed = true;
      this.play([{ img: 'sleep_0', d: 0.2 }], () => { this.startSleep(); this.floorWakeAt = Nest.clock + rnd(60, 180); });
    }

    creepToBed() {
      this.resetSleepFlags();
      this.goingToBed = true;
      this.alert = rnd(18, 24);
      this.play([{ img: 'sleep_0', d: 0.7 }, { img: 'drowsy_0', d: 1.0, sq: 1.0 }, { img: 'drowsy_1', d: 0.5 }], () => this.goBed());
    }

    selfWakeDue() {
      const p = this.plan();
      if (this.napUntil || p.selfWake === null || this.selfWoke === p.night || noon() < p.selfWake) return false;
      this.selfWoke = p.night;
      return this.sleepTime();
    }

    wakeSelf() {
      const inHollow = this.inHollow();
      this.resetSleepFlags();
      this.alert = rnd(52, 70);
      this.play([
        { img: 'sleep_0', d: 0.7 }, { img: 'drowsy_0', d: 1.0, sq: 1.0 },
        { img: 'sit_0', d: 0.4, sq: 1.4 },
        { img: 'sit_0', d: 0.65, fn: () => { this.face = -this.face; } },
      ], this.guard(() => {
        if (inHollow) this.exitHollow(() => this.idle(0.4));
        else this.idle(0.4);
      }));
    }

    morningUp() {
      this.play([
        { img: 'stretch_0', d: 0.50, sq: 1.4 },
        { img: 'stretch_1', d: 0.78, sq: -1.4 },
        { img: 'stretch_2', d: 0.42, sq: 1.0 },
        ...this.yawn(),
      ], () => this.groom());
    }
  }

  Nest.Fox.part(Night);
})();
