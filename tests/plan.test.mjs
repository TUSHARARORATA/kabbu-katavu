import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./load-app.mjs";

const app = loadApp();
const { farms } = app;
const close = (a, b) => Math.abs(a - b) < 1e-6;

test("the sample has 120 farms and 15,289.2 tonnes of cane", () => {
  assert.equal(farms.length, 120);
  assert.equal(Math.round(app.total(farms) * 10) / 10, 15289.2);
});

test("best window: early varieties ripen at 10-12 months, mid-late at 12-14", () => {
  const planted = "2025-10-12";
  const day = app.dayNumber(planted);
  const early = app.bestWindow({ planted, variety: "early" });
  const mid = app.bestWindow({ planted, variety: "mid" });
  assert.equal(early.start - day, Math.round(10 * 30.44));
  assert.equal(early.end - day, Math.round(12 * 30.44));
  assert.equal(mid.start - day, Math.round(12 * 30.44));
  assert.equal(mid.end - day, Math.round(14 * 30.44));
});

test("the plan cuts every tonne, never more than the mill or crew can take in a day", () => {
  const s = app.settings();
  const plan = app.makePlan(farms, s);
  assert.ok(close(app.sum(plan.cuts.flat().map(c => c.t)), app.total(farms)));
  assert.ok(plan.left < 1e-6);
  for (const d of plan.days) assert.ok(d.crushed <= Math.min(s.mill, s.crew) + 1e-6);
});

test("the plan never cuts after a window closes or more than `early` days before it opens", () => {
  const s = app.settings();
  const plan = app.makePlan(farms, s);
  plan.cuts.forEach((list, i) => {
    const w = app.bestWindow(farms[i]);
    for (const c of list) {
      assert.ok(c.day <= w.end, `${farms[i].name} cut after its window`);
      assert.ok(c.day >= w.start - s.early, `${farms[i].name} cut too early`);
    }
  });
  assert.equal(plan.late, 0);
});

test("default settings: today's way waits 3.1 days at the mill, the plan waits 0", () => {
  const s = app.settings();
  const total = app.total(farms);
  const today = app.summarise(app.modelToday(farms, s), total, s);
  const plan = app.summarise(app.makePlan(farms, s), total, s);
  assert.equal(Math.round(today.wait * 10) / 10, 3.1);
  assert.equal(Math.round(today.lossTonnes * 10) / 10, 467.1);
  assert.equal(plan.wait, 0);
  assert.equal(plan.lossTonnes, 0);
  assert.equal(today.finish, 115);
  assert.equal(plan.finish, 102);
});

test("a smaller mill (120 t a day) still gives zero waiting with the plan", () => {
  const s = app.settings({ mill: 120 });
  const total = app.total(farms);
  const today = app.summarise(app.modelToday(farms, s), total, s);
  const plan = app.summarise(app.makePlan(farms, s), total, s);
  assert.equal(Math.round(today.wait * 10) / 10, 10.7);
  assert.equal(plan.wait, 0);
  assert.equal(plan.late, 0);
});

test("with no early cutting allowed, the plan still keeps waiting at zero", () => {
  const s = app.settings({ early: 0 });
  const plan = app.summarise(app.makePlan(farms, s), app.total(farms), s);
  assert.equal(plan.wait, 0);
  assert.equal(plan.late, 0);
});

test("the plan handles 25,000 farms in well under a second", () => {
  const many = Array.from({ length: 25080 }, (_, i) => ({ ...farms[i % farms.length] }));
  const t0 = performance.now();
  app.makePlan(many, app.settings({ days: 400, mill: 30000, crew: 30000 }));
  assert.ok(performance.now() - t0 < 1000);
});
