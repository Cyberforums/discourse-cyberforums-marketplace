#!/usr/bin/env node
/**
 * Wave 45 M-200 modularity check for discourse-cyberforums-marketplace.
 *
 * Verifies:
 * 1. All runtime .js files under assets/ are <= 500 lines.
 * 2. All relative ESM imports resolve to existing .js files.
 * 3. Every .js file under assets/ parses cleanly as ESM via Node.
 * 4. The PM sidebar initializer preserves apiInitializer default export and
 *    all named exports, and pure render helpers work end-to-end.
 */

import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const ASSETS_DIR = path.join(ROOT, "assets");

let passed = 0;
let failed = 0;

function check(cond, msg) {
  if (cond) {
    passed += 1;
    console.log(`[PASS] ${msg}`);
  } else {
    failed += 1;
    console.error(`[FAIL] ${msg}`);
  }
}

function walkJs(dir) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkJs(full));
    } else if (entry.isFile() && entry.name.endsWith(".js")) {
      out.push(full);
    }
  }
  return out.sort();
}

const jsFiles = walkJs(ASSETS_DIR);
check(jsFiles.length >= 4, `found ${jsFiles.length} runtime JS files under assets/`);

const relImportRe = /(?:import|export)\s+(?:[\s\S]*?\s+from\s+)?["'](\.\.?\/[^"']+)["']/g;

for (const file of jsFiles) {
  const rel = path.relative(ROOT, file);
  const src = fs.readFileSync(file, "utf8");
  const lines = src.split(/\r?\n/).length - (src.endsWith("\n") ? 1 : 0);
  check(lines <= 500, `${rel} line count (${lines}) <= 500`);

  const syntaxProc = spawnSync(
    process.execPath,
    ["--input-type=module", "--check"],
    { input: src, encoding: "utf8" }
  );
  check(
    syntaxProc.status === 0,
    `ESM syntax check passes for ${rel}${syntaxProc.stderr ? ": " + syntaxProc.stderr.trim() : ""}`
  );

  for (const m of src.matchAll(relImportRe)) {
    const spec = m[1];
    const base = path.resolve(path.dirname(file), spec);
    const resolved = fs.existsSync(base) ? base : `${base}.js`;
    check(fs.existsSync(resolved), `${rel} relative import "${spec}" resolves`);
  }
}

const initPath = path.join(
  ROOT,
  "assets/javascripts/discourse/initializers/cyberforums-commerce-pm-sidebar.js"
);
const initSrc = fs.readFileSync(initPath, "utf8");
check(
  initSrc.includes('import { apiInitializer } from "discourse/lib/api"') &&
    initSrc.includes('export default apiInitializer("1.8.0"'),
  "initializer preserves Discourse apiInitializer(\"1.8.0\") default export"
);
for (const sym of ["collectTimeline", "renderAside", "renderError", "markCommercePm", "clearCommercePm"]) {
  check(initSrc.includes(sym), `initializer preserves named export ${sym}`);
}

const renderModUrl = pathToFileURL(
  path.join(ROOT, "assets/javascripts/discourse/lib/cyberforums-commerce-pm-sidebar-render.js")
).href;
const renderMod = await import(renderModUrl);

const errHtml = renderMod.renderError();
check(
  errHtml.includes('data-mc-state="error"') && errHtml.includes("订单信息读取失败。"),
  "renderError() outputs error state and exact failure copy"
);

const asideHtml = renderMod.renderAside(
  {
    role: "buyer",
    orders: [{ id: 42, number: "1042", status: "processing", total: "99.00", currency: "CNY" }],
  },
  []
);
check(
  asideHtml.includes("#1042") && asideHtml.includes("处理中") && asideHtml.includes("¥99.00"),
  "renderAside() renders buyer order summary accurately"
);

console.log(`\nSummary: ${passed} passed, ${failed} failed`);
process.exit(failed > 0 ? 1 : 0);
