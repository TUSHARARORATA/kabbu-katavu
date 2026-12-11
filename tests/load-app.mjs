// Loads the planner from docs/index.html (the same file that is live) without a browser.
import fs from "node:fs";
import vm from "node:vm";

const html = fs.readFileSync(new URL("../docs/index.html", import.meta.url), "utf8");
const start = html.indexOf("<script>") + 8;
const script = html.slice(start, html.indexOf("</script>", start));
const ids = [...html.matchAll(/\bid\s*=\s*"([^"]+)"/g)].map(m => m[1]);

export function loadApp() {
  const el = {};
  for (const id of ids) el[id] = { value: "", innerHTML: "", textContent: "", dataset: {} };
  const ctx = {
    Date, Math, JSON, String, Number, Array, Object, Error, Blob: class {}, URL: {},
    location: { hash: "" }, navigator: {},
    localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
    document: { getElementById: id => el[id] },
  };
  vm.createContext(ctx);
  vm.runInContext(script + `
    ;globalThis.__app = { makePlan, modelToday, summarise, bestWindow, tonnesOf, dayNumber, sum, farms, DEFAULTS };`, ctx);
  const app = ctx.__app;
  app.settings = (over = {}) => {
    const s = { ...app.DEFAULTS, ...over };
    return { ...s, start: app.dayNumber(s.start) };
  };
  app.total = farms => app.sum(farms.map(app.tonnesOf));
  return app;
}
