// 全页面巡检：逐页加载 H5，收集 console 错误 / JS 异常 / 失败请求，并截图。
//   node tools/audit.mjs            默认巡检全部页面
//   node tools/audit.mjs cart fav   只巡检指定 key（含其交互步骤）
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const CHROME = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const BASE = "http://127.0.0.1:5174";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "docs", "audit");
const PORT = 9334;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const G = "98ba44e1105a48818619c77de90548fa";  // 茉莉花茶（购物车同款）
const ORDER_SHIPPED = "027dc55dcf1947f4946b9890318bdda2";
const ORDER_PAID = "59a9dbf5e86f4f8ba3420a1520a2e3e2";
const CART_ID = "0f0dbfccb798462aaed2caf4f353c8a5";
const ARTICLE = "art1bd8eb7d";
const ORDER_DONE = "a01bf3200a224ff9967ff073b36407ee";

const PAGES = [
  { key: "index",   url: "/pages/index/index" },
  { key: "market",  url: "/pages/market/market" },
  { key: "search",  url: "/pages/search/search?kw=%E8%8C%B6" },
  { key: "goods",   url: `/pages/goods/goods?id=${G}` },
  { key: "cart",    url: "/pages/cart/cart" },
  { key: "fav",     url: "/pages/fav/fav" },
  { key: "mine",    url: "/pages/mine/mine" },
  { key: "checkout",url: `/pages/checkout/checkout?ids=${CART_ID}` },
  { key: "orders",  url: "/pages/orders/orders" },
  { key: "order",   url: `/pages/order/order?id=${ORDER_SHIPPED}` },
  { key: "logistics", url: `/pages/logistics/logistics?id=${ORDER_SHIPPED}` },
  { key: "address", url: "/pages/address/address" },
  { key: "addressedit", url: "/pages/addressedit/addressedit" },
  { key: "coupons", url: "/pages/coupons/coupons" },
  { key: "articles",url: "/pages/articles/articles" },
  { key: "article", url: `/pages/article/article?id=${ARTICLE}` },
  { key: "review",  url: `/pages/review/review?oid=${ORDER_DONE}` },
  { key: "about",   url: "/pages/about/about" },
];

// 每页加载后再跑一遍交互步骤（selector 用 uni-h5 真实 DOM），step.screenshot 决定是否截图
const STEPS = {
  goods: [
    { eval: `(() => { const els=[...document.querySelectorAll('.spec')]; const t=els[1]||els[0]; if(t){t.click(); return 'clicked spec '+t.textContent.trim();} return 'NO_SPEC_EL'; })()`, wait: 1000, shot: "goods-spec2" },
  ],
  fav: [
    { eval: `(() => { const els=[...document.querySelectorAll('uni-view,uni-text')].filter(e=>/管理/.test(e.textContent)&&e.textContent.trim().length<6); if(els.length){els[els.length-1].click(); return 'clicked 管理';} return 'NO_MANAGE_EL'; })()`, wait: 1200, shot: "fav-manage" },
  ],
  coupons: [
    { eval: `(() => { const els=[...document.querySelectorAll('uni-view,uni-text')].filter(e=>/我的券|我领的|已领/.test(e.textContent)&&e.textContent.trim().length<8); if(els.length){els[0].click(); return 'clicked 我的券tab';} return 'NO_TAB_EL'; })()`, wait: 1500, shot: "coupons-mine" },
  ],
  orders: [
    { eval: `(() => { const els=[...document.querySelectorAll('uni-view,uni-text')].filter(e=>e.textContent.trim()==='待收货'); if(els.length){els[0].click(); return 'clicked 待收货tab';} return 'NO_TAB_EL'; })()`, wait: 1500, shot: "orders-toship" },
  ],
  mine: [
    { eval: `(() => { const b=document.body.innerText; return b.includes('登录')||b.includes('点击登录') ? 'NOT_LOGGED_TEXT:'+b.slice(0,60) : 'logged-in ok'; })()` },
  ],
};

async function cdpSession() {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "audit-"));
  const chrome = spawn(CHROME, [
    "--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
    "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars",
    "--force-device-scale-factor=2", "--window-size=390,844", "about:blank",
  ], { stdio: "ignore" });

  let target = null;
  for (let i = 0; i < 60 && !target; i++) {
    await sleep(500);
    try {
      const l = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      target = l.find((x) => x.type === "page");
    } catch (e) {}
  }
  if (!target) { chrome.kill(); throw new Error("chrome debug port not up"); }

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let id = 0;
  const waiting = new Map();
  const events = [];
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m.result ?? m); waiting.delete(m.id); }
    else if (m.method) events.push(m);
  };
  const send = (method, params = {}) => new Promise((res) => {
    const i = ++id; waiting.set(i, res); ws.send(JSON.stringify({ id: i, method, params }));
  });
  return {
    send,
    drain: () => { events.length = 0; },
    collect: () => events.splice(0),
    async evalJs(expr) {
      const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
      if (r.exceptionDetails) return "EVAL_EX:" + (r.exceptionDetails.exception?.description || "").slice(0, 300);
      return r.result?.value;
    },
    async shot(file) {
      const s = await send("Page.captureScreenshot", { format: "png" });
      fs.writeFileSync(path.join(OUT, file), Buffer.from(s.data, "base64"));
      return fs.statSync(path.join(OUT, file)).size;
    },
    close: async () => { await send("Browser.close").catch(() => {}); ws.close(); chrome.kill(); },
  };
}

function summarize(events) {
  const out = { console: [], exceptions: [], netfail: [], net4xx: [] };
  for (const e of events) {
    if (e.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(e.params.type)) {
      const txt = (e.params.args || []).map((a) => a.value ?? a.description ?? a.unserializableValue ?? "").join(" ").slice(0, 300);
      out.console.push(`[${e.params.type}] ${txt}`);
    } else if (e.method === "Runtime.exceptionThrown") {
      out.exceptions.push(((e.params.exceptionDetails.exception?.description) || e.params.exceptionDetails.text || "").slice(0, 400));
    } else if (e.method === "Log.entryAdded" && e.params.entry.level === "error") {
      out.console.push(`[log:${e.params.entry.source}] ${e.params.entry.text.slice(0, 250)}`);
    } else if (e.method === "Network.loadingFailed") {
      out.netfail.push(e.params.errorText);
    } else if (e.method === "Network.responseReceived") {
      const { url, status } = e.params.response;
      if (status >= 400 && !url.includes("favicon")) out.net4xx.push(`${status} ${url.replace(BASE, "")}`);
    }
  }
  const uniq = (a) => [...new Set(a)];
  return { console: uniq(out.console), exceptions: uniq(out.exceptions), netfail: uniq(out.netfail), net4xx: uniq(out.net4xx) };
}

const only = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const c = await cdpSession();
await c.send("Page.enable"); await c.send("Runtime.enable");
await c.send("Network.enable"); await c.send("Log.enable");

const results = [];
for (const p of PAGES) {
  if (only.length && !only.includes(p.key)) continue;
  c.drain();
  await c.send("Page.navigate", { url: BASE + "/#" + p.url });
  await sleep(p.key === "index" ? 9000 : 6500);
  const bodyText = await c.evalJs("document.body ? document.body.innerText.slice(0,120) : 'NO_BODY'");
  const size = await c.shot(`${p.key}.png`);
  const stepLog = [];
  for (const st of (STEPS[p.key] || [])) {
    const r = await c.evalJs(st.eval);
    stepLog.push(String(r));
    if (st.wait) await sleep(st.wait);
    if (st.shot) await c.shot(`${st.shot}.png`);
  }
  const sum = summarize(c.collect());
  results.push({ page: p.key, url: p.url, shotKB: Math.round(size / 1024), bodyPreview: String(bodyText).replace(/\n/g, " | ").slice(0, 160), steps: stepLog, ...sum });
  const bad = sum.console.length + sum.exceptions.length + sum.netfail.length + sum.net4xx.length;
  console.log(`${bad ? "✗" : "✓"} ${p.key.padEnd(12)} console=${sum.console.length} exc=${sum.exceptions.length} net=${sum.netfail.length + sum.net4xx.length}  "${String(bodyText).slice(0, 40).replace(/\n/g, " ")}"`);
  for (const x of [...sum.console, ...sum.exceptions, ...sum.net4xx, ...sum.netfail]) console.log("    ·", x.slice(0, 180));
}
fs.writeFileSync(path.join(OUT, "audit.json"), JSON.stringify(results, null, 2));
await c.close();
console.log("saved", path.join(OUT, "audit.json"));
