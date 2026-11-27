#!/usr/bin/env node
/**
 * 0.4.5 契约检查：renderError / renderAside HTML + 源码禁词 + sass 编译。
 * 不连 Discourse，不部署。
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const HERE = path.dirname(new URL(import.meta.url).pathname);
const ROOT = path.resolve(HERE, "../../..");
const JS = path.join(ROOT, "assets/javascripts/discourse/initializers/cyberforums-commerce-pm-sidebar.js");
const DECORATE_JS = path.join(ROOT, "assets/javascripts/discourse/initializers/cyberforums-mc-sys-card-decorate.js");
const SCSS = path.join(ROOT, "assets/stylesheets/cyberforums-commerce-pm-sidebar.scss");
const BRIDGE_SCSS = path.join(ROOT, "assets/stylesheets/common/cf-discourse-color-bridge.scss");
const PLUGIN = path.join(ROOT, "plugin.rb");
const COMMERCE_CTRL = path.join(ROOT, "app/controllers/cyberforums_marketplace/commerce_controller.rb");
const COMMERCE_SPEC = path.join(ROOT, "spec/requests/commerce_controller_spec.rb");
const TOKENS = path.join(ROOT, "assets/stylesheets/common/cf-tokens.css");

let failed = 0;
function ok(cond, msg) {
  if (cond) {
    console.log("PASS", msg);
  } else {
    failed += 1;
    console.error("FAIL", msg);
  }
}

const jsSrc = fs.readFileSync(JS, "utf8");
const decorateSrc = fs.readFileSync(DECORATE_JS, "utf8");
const scssSrc = fs.readFileSync(SCSS, "utf8");
const bridgeSrc = fs.readFileSync(BRIDGE_SCSS, "utf8");
const pluginSrc = fs.readFileSync(PLUGIN, "utf8");

ok(/version:\s*0\.4\.7/.test(pluginSrc), "plugin.rb version 0.4.7");
ok(!/version:\s*0\.4\.6/.test(pluginSrc), "plugin.rb 不再是 0.4.6");
ok(jsSrc.includes("查看订单详情"), "买家链接「查看订单详情」");
ok(jsSrc.includes("在 Woo 后台查看"), "商家后台链接保留「在 Woo 后台查看」");
ok(!/在 Woo 查看</.test(jsSrc) && !/在 Woo 查看`/.test(jsSrc), "买家文案不再写「在 Woo 查看」");
ok(!jsSrc.includes("读取 Woo 订单失败"), "失败文案不再写 Woo");
ok(!jsSrc.includes("cf-side__bar-sum--error"), "不再用 bar-sum--error");
ok(!/disabled/.test(jsSrc), "失败态不再 disabled toggle");
ok(jsSrc.includes('"bar-status"') && jsSrc.includes("liveP("), "常驻 bar-status");
ok(jsSrc.includes('"side-status"'), "常驻 side-status");
ok(jsSrc.includes("订单信息读取失败。"), "失败文案统一");
ok(jsSrc.includes("正在重新读取订单信息…"), "重试中文案");
ok(jsSrc.includes("订单信息已更新。"), "重试成功文案");
ok(jsSrc.includes("cf-side__content"), "只替换 content");
ok(jsSrc.includes("retryLock"), "重试中忽略重复点击");
ok(scssSrc.includes("min-block-size: var(--cf-hit-touch)"), "重试点区 --cf-hit-touch");
ok(scssSrc.includes('.cf-side[data-mc-state="error"] .cf-side__toggle'), "失败态 CSS 藏 toggle");
ok(scssSrc.includes("clip-path: inset(50%)"), "非失败态 live clip");
ok(!scssSrc.includes("cf-side__bar-sum--error"), "SCSS 去掉 bar-sum--error");
ok(
  /\.cf-side__title\s*\{[^}]*font-weight:\s*var\(--cf-font-weight-regular\)/.test(scssSrc) &&
    /\.cf-side__title\s*\{[^}]*letter-spacing:\s*var\(--cf-letter-spacing-normal\)/.test(scssSrc),
  "0.4.7 侧栏小标题使用 400 字重与 normal 字距"
);
ok(!scssSrc.includes("--cf-letter-spacing-wide"), "0.4.7 侧栏样式不再使用 wide 字距标签腔");
ok(
  scssSrc.includes(".cf-side .cf-order-row.cf-order-row--compact") &&
    scssSrc.includes(".cf-side .cf-order-row + .cf-order-row"),
  "0.4.7 侧栏历史订单消除卡套卡，改为轻量分隔行"
);
ok(!/gradient/i.test(scssSrc), "侧栏样式无渐变");
ok(bridgeSrc.includes("light-dark("), "配色桥保留 light-dark(...)");

const stub = jsSrc.replace(
  'import { apiInitializer } from "discourse/lib/api";',
  "function apiInitializer() { return function () {}; }"
);
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "cf-045-"));
const tmpJs = path.join(tmpDir, "sidebar.mjs");
fs.writeFileSync(tmpJs, stub);
const mod = await import(pathToFileURL(tmpJs).href);

const err = mod.renderError();
ok(err.includes('data-mc-state="error"'), "renderError state=error");
ok(err.includes('aria-label="订单信息"'), "renderError aria-label 订单信息");
ok((err.match(/class="cf-side__live"/g) || []).length === 2, "两个常驻 live");
ok(err.includes('data-mc-part="bar-status"'), "HTML bar-status");
ok(err.includes('data-mc-part="side-status"'), "HTML side-status");
ok((err.match(/data-mc-action="retry"/g) || []).length === 2, "两个重试按钮");
ok(err.includes("cf-side__bar-title"), "摘要条标题节点常驻");
ok(err.includes("cf-side__notice-title"), "侧栏失败节标题常驻");
ok(err.includes("cf-side__toggle"), "toggle 先渲染（CSS 再藏）");
ok(!err.includes(" disabled"), "toggle 无 disabled");
ok(!err.includes('role="status"') || err.includes('class="cf-side__live"'), "status 在 live 上");
ok(!/cf-side__bar-sum"[^>]*role="status"/.test(err), "bar-sum 不再套 role=status");
ok(err.includes("订单信息读取失败。"), "首次失败文字与区域同时插入");
ok(err.includes('data-mc-tone="danger"'), "失败 tone=danger");
ok(err.includes('data-mc-part="side-content"'), "content 槽位");
ok(!err.includes("<h3"), "失败态无 h3");

const buyer = mod.renderAside(
  {
    ok: true,
    role: "buyer",
    orders: [
      {
        id: 10077,
        number: "10077",
        status: "processing",
        total: "399.00",
        currency: "CNY",
        view_url: "https://shop.example/my-account/view-order/10077",
      },
    ],
  },
  []
);
ok(buyer.includes("查看订单详情"), "买家成功态链接");
ok(!buyer.includes("在 Woo 查看"), "买家成功态无 Woo");
ok(buyer.includes('data-mc-part="side-content"'), "成功态也走同一外壳");
ok(buyer.includes("cf-side__live"), "成功态 live 常驻（空）");
ok(!buyer.includes('data-mc-state="error"'), "成功态非 error");

const merchant = mod.renderAside(
  {
    ok: true,
    role: "merchant",
    thread_kind: "inquiry",
    buyer: { discourse_username: "cfa_buyer", display_name: "林小雨" },
    orders: [
      {
        id: 10077,
        number: "10077",
        status: "processing",
        total: "399.00",
        currency: "CNY",
        admin_url: "https://shop.example/wp-admin/post.php?post=10077",
      },
    ],
  },
  []
);
ok(merchant.includes("在 Woo 后台查看"), "商家后台链接可写 Woo");
ok(!merchant.includes("查看订单详情"), "商家不走买家链接文案");
ok(merchant.includes('aria-label="客户与订单"'), "商家 aria-label");

const emptyBuyer = mod.renderAside({ ok: true, role: "buyer", orders: [] }, []);
ok(emptyBuyer.includes('data-mc-state="none"'), "买家空态 none");

// P2-5（0.4.6）：commerce-context 200 主动补挂 html.mc-commerce-pm，防止长 PM cloak 丢状态
{
  const attrs = new Map();
  const classes = new Set();
  const fakeDoc = {
    documentElement: {
      classList: {
        add: (c) => classes.add(c),
        remove: (c) => classes.delete(c),
        contains: (c) => classes.has(c),
      },
      setAttribute: (k, v) => attrs.set(k, String(v)),
      getAttribute: (k) => (attrs.has(k) ? attrs.get(k) : null),
      hasAttribute: (k) => attrs.has(k),
      removeAttribute: (k) => attrs.delete(k),
    },
    querySelector: () => null,
  };
  mod.markCommercePm(2595, fakeDoc);
  ok(classes.has("mc-commerce-pm") && attrs.get("data-mc-commerce-topic") === "2595", "P2-5 markCommercePm 补挂 html.mc-commerce-pm 与 topic 标记");
  mod.clearCommercePm(9999, { doc: fakeDoc });
  ok(classes.has("mc-commerce-pm") && attrs.get("data-mc-commerce-topic") === "2595", "P2-5 clearCommercePm 不误清其他话题标记");
  mod.clearCommercePm(2595, { doc: fakeDoc });
  ok(!classes.has("mc-commerce-pm") && !attrs.has("data-mc-commerce-topic"), "P2-5 clearCommercePm 清理当前商单标记");
  ok(decorateSrc.includes("data-mc-commerce-topic"), "P2-5 decorate 尊重已确认商单话题标记");
}

execFileSync("ruby", ["-c", PLUGIN], { stdio: "pipe" });
ok(true, "ruby -c plugin.rb");
execFileSync("ruby", ["-c", COMMERCE_CTRL], { stdio: "pipe" });
ok(true, "ruby -c commerce_controller.rb");
execFileSync("ruby", ["-c", COMMERCE_SPEC], { stdio: "pipe" });
ok(true, "ruby -c commerce_controller_spec.rb");

const compiled = path.join(HERE, "harness.css");
execFileSync("sass", ["--no-source-map", SCSS, compiled], { stdio: "pipe" });
ok(fs.existsSync(compiled) && fs.statSync(compiled).size > 100, "sass 编译 sidebar.scss");

const css = fs.readFileSync(compiled, "utf8");
ok(css.includes("min-block-size"), "编译后含 min-block-size");
ok(css.includes("clip-path"), "编译后含 clip-path");

const tokensRel = path.relative(HERE, TOKENS).split(path.sep).join("/");
const harness = `<!doctype html>
<meta charset="utf-8">
<title>cf 0.4.5 s16 error harness</title>
<link rel="stylesheet" href="${tokensRel}">
<link rel="stylesheet" href="./harness.css">
<style>
  body { margin: 24px; font-family: sans-serif; background: var(--cf-color-bg-canvas, #f6f5f2); }
  .container.posts { display: grid; max-width: 20rem; }
</style>
<div class="container posts">${err}</div>
`;
const harnessPath = path.join(HERE, "harness.html");
fs.writeFileSync(harnessPath, harness);

if (failed) {
  console.error(`\n${failed} failed`);
  process.exit(1);
}
console.log("\nOK 0.4.7 contract");
console.log("harness", harnessPath);
