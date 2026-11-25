#!/usr/bin/env node
/**
 * 0.4.5 独立复查：契约（源码 + renderError/renderAside）+ 生成浏览器夹具。
 * 读 cf/fe-batch1（FE_ROOT），不改插件。不连 Discourse，不部署。
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const HERE = path.dirname(new URL(import.meta.url).pathname);
const FE_ROOT = path.resolve(
  process.env.FE_ROOT || path.join(HERE, "../../../../../cf-fe-batch1-wt")
);
const JS = path.join(FE_ROOT, "assets/javascripts/discourse/initializers/cyberforums-commerce-pm-sidebar.js");
const SCSS = path.join(FE_ROOT, "assets/stylesheets/cyberforums-commerce-pm-sidebar.scss");
const PLUGIN = path.join(FE_ROOT, "plugin.rb");
const TOKENS = path.join(FE_ROOT, "assets/stylesheets/common/cf-tokens.css");

let failed = 0;
function ok(cond, msg) {
  if (cond) console.log("PASS", msg);
  else {
    failed += 1;
    console.error("FAIL", msg);
  }
}

ok(fs.existsSync(JS) && fs.existsSync(SCSS) && fs.existsSync(PLUGIN), `FE_ROOT ${FE_ROOT}`);
const jsSrc = fs.readFileSync(JS, "utf8");
const scssSrc = fs.readFileSync(SCSS, "utf8");
const pluginSrc = fs.readFileSync(PLUGIN, "utf8");

ok(/version:\s*0\.4\.5/.test(pluginSrc), "plugin.rb 0.4.5");
ok(jsSrc.includes("查看订单详情"), "买家「查看订单详情」");
ok(jsSrc.includes("在 Woo 后台查看"), "商家「在 Woo 后台查看」");
ok(!/在 Woo 查看</.test(jsSrc) && !/在 Woo 查看`/.test(jsSrc), "买家无「在 Woo 查看」");
ok(!jsSrc.includes("读取 Woo 订单失败"), "失败文案无 Woo");
ok(!jsSrc.includes("cf-side__bar-sum--error"), "无 bar-sum--error");
ok(!/disabled/.test(jsSrc), "源码无 disabled");
ok(jsSrc.includes("focusAfterRetrySuccess"), "有重试成功焦点函数");
ok(jsSrc.includes('h2.setAttribute("tabindex", "-1")'), "桌面焦点：内容第一个 h2 tabindex=-1");
ok(jsSrc.includes("toggle.focus()"), "窄屏焦点：toggle.focus");
ok(jsSrc.includes("isNarrow()") && jsSrc.includes('(width < 68rem)'), "窄屏断点 width < 68rem");
ok(jsSrc.includes("retryLock"), "retryLock");
ok(jsSrc.includes("订单信息读取失败。"), "统一失败文案");
ok(jsSrc.includes("正在重新读取订单信息…"), "重试中文案");
ok(jsSrc.includes("订单信息已更新。"), "重试成功文案");
ok(scssSrc.includes("min-block-size: var(--cf-hit-touch)"), "重试点区 token");
ok(scssSrc.includes('.cf-side[data-mc-state="error"] .cf-side__toggle'), "失败态 CSS 藏 toggle");
ok(scssSrc.includes("clip-path: inset(50%)"), "非失败态 live clip");

const stub = jsSrc.replace(
  'import { apiInitializer } from "discourse/lib/api";',
  "function apiInitializer() { return function () {}; }"
);
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "cf-audit-045-"));
const tmpJs = path.join(tmpDir, "sidebar.mjs");
fs.writeFileSync(tmpJs, stub);
const mod = await import(pathToFileURL(tmpJs).href);

const err = mod.renderError();
ok(err.includes('data-mc-state="error"'), "renderError state=error");
ok(err.includes('aria-label="订单信息"'), "aria-label 订单信息");
ok((err.match(/class="cf-side__live"/g) || []).length === 2, "两个常驻 live");
ok((err.match(/data-mc-action="retry"/g) || []).length === 2, "两个重试");
ok(err.includes("cf-side__toggle") && !err.includes(" disabled"), "toggle 常驻且无 disabled");
ok(err.includes("订单信息读取失败。"), "首次失败文字与区域同插");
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
ok(merchant.includes("在 Woo 后台查看"), "商家后台可写 Woo");
ok(!merchant.includes("查看订单详情"), "商家不走买家链接文案");

execFileSync("ruby", ["-c", PLUGIN], { stdio: "pipe" });
ok(true, "ruby -c plugin.rb");

const compiled = path.join(HERE, "harness.css");
execFileSync("sass", ["--no-source-map", SCSS, compiled], { stdio: "pipe" });
fs.copyFileSync(TOKENS, path.join(HERE, "tokens.css"));

const classic =
  jsSrc
    .replace(
      'import { apiInitializer } from "discourse/lib/api";',
      "function apiInitializer() { return function () {}; }"
    )
    .replace(/^export function /gm, "function ")
    .replace(/^export default apiInitializer[\s\S]*$/m, "") +
  `
window.CF045 = {
  renderError, renderAside, bindPanel, upsertPanel, load, focusAfterRetrySuccess,
  applyParts, successParts, errorParts, MSG,
  setTopic(id) { currentTopicId = id; },
  topic() { return currentTopicId; },
  lock() { return retryLock; }
};
`;
fs.writeFileSync(path.join(HERE, "cf045-browser.js"), classic);
fs.writeFileSync(
  path.join(HERE, "harness.html"),
  `<!doctype html>
<meta charset="utf-8">
<title>cf-audit 0.4.5 s16 recheck</title>
<link rel="stylesheet" href="./tokens.css">
<link rel="stylesheet" href="./harness.css">
<style>
  html { font-size: 16px; }
  body { margin: 24px; font-family: sans-serif; background: var(--cf-color-bg-canvas, #f6f5f2); }
  .container.posts { display: grid; max-width: 20rem; }
</style>
<div class="container posts">${err}</div>
<script src="./cf045-browser.js"></script>
`
);

if (failed) {
  console.error(`\n${failed} failed`);
  process.exit(1);
}
console.log("\nOK 0.4.5 audit contract");
console.log("FE_ROOT", FE_ROOT);
console.log("harness", path.join(HERE, "harness.html"));
