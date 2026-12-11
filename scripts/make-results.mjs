// Runs the live Kabbu Katavu page's own script and saves every number the deck and video use.
//   node scripts/make-results.mjs [url]   -> docs/data/results.json
//   node scripts/make-results.mjs docs/index.html   (offline, same app file)
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const URL_ = process.argv[2] || "https://incandescent-bienenstitch-3d1560.netlify.app/";
const OUT = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "docs", "data", "results.json");
const html = /^https?:/.test(URL_) ? await (await fetch(URL_)).text() : fs.readFileSync(URL_, "utf8");
const start = html.indexOf("<script>") + 8;
const script = html.slice(start, html.indexOf("</script>", start));
const ids = [...html.matchAll(/\bid\s*=\s*"([^"]+)"/g)].map(m => m[1]);

function run(settings) {
  const el = {};
  for (const id of ids) el[id] = { value: "", innerHTML: "", textContent: "", dataset: {} };
  const store = settings ? { "kk-settings": JSON.stringify(settings) } : {};
  const ctx = {
    Date, Math, JSON, String, Number, Array, Object, Error, Blob: class {}, URL: {},
    location: { hash: "" }, navigator: {},
    localStorage: { getItem: k => store[k] ?? null, setItem() {}, removeItem() {} },
    document: { getElementById: id => el[id] },
  };
  vm.createContext(ctx);
  vm.runInContext(script + `
    ;globalThis.__out = (() => {
      const s = { ...settings, start: dayNumber(settings.start) };
      const total = sum(farms.map(tonnesOf));
      const plan = makePlan(farms, s), today = modelToday(farms, s);
      return { settings, total, farms, plan, today, a: summarise(today, total, s), b: summarise(plan, total, s),
               windows: farms.map(bestWindow), iso: d => isoDate(d), nice: d => niceDate(d) };
    })();`, ctx);
  return ctx.__out;
}

const base = run(null);
const r1 = n => Math.round(n * 10) / 10;
const peak = Math.max(...base.today.days.map(d => d.waiting));
const peakDay = base.today.days.find(d => d.waiting === peak).day;
const card = o => ({ wait: r1(o.wait), lossTonnes: r1(o.lossTonnes), late: r1(o.late), unused: r1(o.unused), finish: o.finish, left: r1(o.left) });

const farmView = i => {
  const f = base.farms[i], w = base.windows[i], cuts = base.plan.cuts[i];
  return {
    name: f.name, village: f.village, km: f.km, variety: f.variety, planted: f.planted,
    tonnes: r1(f.acres * f.yield), acres: f.acres, yield: f.yield,
    windowStart: base.nice(w.start), windowEnd: base.nice(w.end),
    cuts: cuts.map(c => ({ day: base.nice(c.day), t: r1(c.t) })),
  };
};

const day1 = base.plan.days[0];
const dayOne = day1.items.map(x => ({ ...farmView(x.i), cutToday: r1(x.t) }));
const storyIdx = day1.items[0].i;

const what = run({ ...base.settings, mill: 120 });
const early = base.plan.cuts.reduce((n, list, i) => n + (list.length && list[0].day < base.windows[i].start ? 1 : 0), 0);
const inWindow = base.plan.cuts.reduce((n, list, i) => n + (list.length && list[0].day >= base.windows[i].start && list[list.length - 1].day <= base.windows[i].end ? 1 : 0), 0);

const out = {
  source: URL_,
  made: new Date().toISOString(),
  settings: base.settings,
  farms: base.farms.length,
  villages: [...new Set(base.farms.map(f => f.village))].length,
  totalTonnes: r1(base.total),
  today: card(base.a),
  plan: { ...card(base.b), early: r1(base.plan.early) },
  rupeesLostToday: Math.round(base.a.lossTonnes * base.settings.price),
  earlyShare: Math.round(base.plan.early / base.total * 100),
  farmsCutEarly: early,
  farmsInWindow: inWindow,
  planDays: base.plan.days.length,
  dayLimit: Math.min(base.settings.mill, base.settings.crew),
  peak: { tonnes: r1(peak), date: base.nice(peakDay), daysOfCrushing: r1(peak / base.settings.mill) },
  dayOne: { date: base.nice(day1.day), crushed: r1(day1.crushed), farms: dayOne },
  story: farmView(storyIdx),
  whatIf: { mill: 120, today: card(what.a), plan: card(what.b), rupeesLostToday: Math.round(what.a.lossTonnes * base.settings.price) },
};
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
