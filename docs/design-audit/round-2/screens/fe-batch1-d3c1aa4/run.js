// cf-audit 0.4.4 复审夹具：DOM=VM 核心 a4a98d5a 2026.10 模板推导（沿用 43a2ba5 build.js）；CSS=d3c1aa4 编译插件+VM 核心 common+color_definitions；JS=d3c1aa4 两份 initializer（去 apiInitializer），真实走 load()/mountError()，fetch 打桩
const fs = require("fs"), path = require("path");
const puppeteer = require("puppeteer-core");
const { page: build } = require("./build.js");
const AXE = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const JS = "js-d3c1aa4";
const wrap = (f, exp) => `(function(){${fs.readFileSync(f, "utf8")}\n${exp}})();`;
const DEC = wrap(JS + "/cyberforums-mc-sys-card-decorate.plain.js", "window.__cfaDec={decorateMcCooked,syncCommercePmFlag};");
const SIDE = wrap(JS + "/cyberforums-commerce-pm-sidebar.plain.js", "window.__cfaSide={load,isShopPm,setTid:(t)=>{currentTopicId=t;}};");
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const cur = { id: 10077, number: "10077", status: "processing", status_label: "处理中", total: "199.00", currency: "CNY", date_created: "2026-10-30T19:12:00", first_item: "WP 多站点内容同步插件 Pro", item_count: 1, admin_url: "https://example.com/wp-admin/post.php?post=10077&action=edit", view_url: "https://example.com/my-account/view-order/10077/" };
const CTX = {
  merchant: { ok: true, role: "merchant", thread_kind: "inquiry", buyer: { display_name: "林小雨", discourse_username: "cfa_buyer", email_masked: "l***@example.com" }, orders: [cur], links: {}, vendor_orders: [cur, { id: 10031, number: "10031", status: "completed", total: "318.00", currency: "CNY", date_created: "2026-10-12T10:00:00", first_item: "WP 表单收集插件", item_count: 2 }] },
  buyer: { ok: true, role: "buyer", buyer: { display_name: "林小雨", discourse_username: "cfa_buyer" }, orders: [cur], links: {} },
};
const RESP = (state, viewer) => state === "real" ? [200, CTX[viewer]] : state === "none" ? [200, { ...CTX[viewer], orders: [], vendor_orders: [] }] : state === "404" ? [404, {}] : [502, { ok: false, code: "upstream_error" }];
const HIDE = [".topic-map__contents", ".post-action-menu__double-button", ".post-action-menu__like", ".post-action-menu__like-count", ".double-button:has(.post-action-menu__read)", ".who-read", ".post-infos .read-state", ".topic-meta-data .reply-to-tab", ".discourse-reactions-actions", ".names .user-title"];
const KEEP = [".post-info.post-date", ".post-action-menu__copy-link", ".post-action-menu__show-more", ".post-action-menu__reply", ".topic-map__private-message-map", ".more-topics__container", ".topic-meta-data .names .first", ".post-info.edits", ".cf-event", ".small-action", ".topic-timeline, #topic-progress"];
const V = [];
for (const viewer of ["merchant", "buyer"]) for (const scheme of ["light", "dark13"]) for (const [dev, w] of [["desktop", 1440], ["w1024", 1024], ["mobile", 390]]) for (const state of ["real", "none", "error"]) V.push({ viewer, scheme, dev, w, state, mobile: dev === "mobile" });
for (const dev of ["desktop", "mobile"]) for (const viewer of ["merchant", "buyer"]) { V.push({ viewer, scheme: "light", dev, w: dev === "mobile" ? 390 : 1440, state: "error", plain: true, mobile: dev === "mobile" }); V.push({ viewer, scheme: "light", dev, w: dev === "mobile" ? 390 : 1440, state: "404", mobile: dev === "mobile" }); }
(async () => {
  const br = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", headless: "new", args: ["--allow-file-access-from-files", "--force-color-profile=srgb", "--no-sandbox"] });
  const results = [];
  for (const v of V) {
    const name = `${v.viewer}-${v.dev}-${v.scheme}-${v.plain ? "plainpm-" : ""}${v.state}`;
    const html = path.join(__dirname, `fx044-${name}.html`);
    process.env.CFA_PLUGIN_CSS = "pcss/pcss-d3c1aa4.css";
    fs.writeFileSync(html, build({ viewer: v.viewer, mobile: v.mobile, scheme: v.scheme }));
    const pg = await br.newPage();
    await pg.setViewport({ width: v.w, height: v.mobile ? 844 : 900, deviceScaleFactor: v.mobile ? 2 : 1, isMobile: v.mobile, hasTouch: v.mobile });
    await pg.goto("file://" + html, { waitUntil: "load" });
    const [st, body] = RESP(v.state, v.viewer);
    await pg.evaluate((st, body, plain) => {
      window.__fetchCalls = 0;
      window.fetch = async () => { window.__fetchCalls++; return new Response(JSON.stringify(body), { status: st, headers: { "Content-Type": "application/json" } }); };
      // 补 reactions / who-read（VM 装了 reactions，核心点赞不渲染；夹具两种都放）
      document.querySelectorAll(".post-controls .actions").forEach((a) => { a.insertAdjacentHTML("afterbegin", '<div class="discourse-reactions-actions"><button class="btn-toggle-reaction-like" type="button" aria-label="点赞">♥</button><span class="reactions-counter">2</span></div>'); });
      document.querySelectorAll(".post__menu-area").forEach((m) => m.insertAdjacentHTML("afterend", '<div class="who-read"><a href="#">读过的人</a></div>'));
      if (plain) document.querySelectorAll(".cooked [data-mc-card], .cooked [data-mc-event]").forEach((e) => { [...e.attributes].forEach((a) => { if (a.name.startsWith("data-mc-")) { e.setAttribute(a.name.replace("data-mc-", "data-zz-"), a.value); e.removeAttribute(a.name); } }); e.querySelectorAll("*").forEach((c) => [...c.attributes].forEach((a) => { if (a.name.startsWith("data-mc-")) { c.setAttribute(a.name.replace("data-mc-", "data-zz-"), a.value); c.removeAttribute(a.name); } })); });
    }, st, body, !!v.plain);
    await pg.addScriptTag({ content: DEC }); await pg.addScriptTag({ content: SIDE });
    await pg.evaluate(() => { document.querySelectorAll(".cooked").forEach((c) => window.__cfaDec.decorateMcCooked(c)); window.__cfaDec.syncCommercePmFlag(); window.__cfaSide.setTid(8); window.__cfaSide.load(8); });
    await new Promise((r) => setTimeout(r, v.plain ? 2200 : 500));
    await pg.evaluateHandle("document.fonts.ready");
    const m = await pg.evaluate((HIDE, KEEP) => {
      const vis = (e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.display !== "none" && s.visibility !== "hidden" && r.width > 0 && r.height > 0 && !e.closest(".sr-only"); };
      const P = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const a = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [a[0], a[1], a[2], a.length > 3 ? a[3] : 1]; };
      const blend = (f, b) => [0, 1, 2].map((i) => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
      const bgOf = (e) => { const ch = []; for (let n = e; n; n = n.parentElement) ch.push(P(getComputedStyle(n).backgroundColor)); let b = [255, 255, 255, 1]; for (let i = ch.length - 1; i >= 0; i--) if (ch[i] && ch[i][3] > 0) b = blend(ch[i], b); return b; };
      const L = (c) => { const f = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
      const ratio = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
      const hex = (c) => "#" + c.slice(0, 3).map((x) => Math.round(x).toString(16).padStart(2, "0")).join("");
      const sample = (sel) => [...document.querySelectorAll(sel)].filter(vis).map((e) => { const bg = bgOf(e); const fg = blend(P(getComputedStyle(e).color), bg); const r = ratio(fg, bg); return { sel, text: (e.textContent || "").trim().slice(0, 14), fg: hex(fg), bg: hex(bg), ratio: +r.toFixed(2) }; });
      const aa = sample(".cf-event, .cf-event__time, .cf-card__meta, .cf-side__time, .cf-side__na, .cf-order-row__date, .cf-thumb, .cf-side__bar-label, .cf-side__bar-sum, .cf-side__empty, .cf-side__empty--error, .cf-side__retry, .cf-side [data-mc-action=retry], .cf-side__title, .cf-side__k, .cf-side__v, .cf-status__label, .cf-side__chev");
      const aside = document.getElementById("cyberforums-mc-commerce-aside");
      const r = (e) => e && (({ x, y, width, height }) => ({ x: Math.round(x), y: Math.round(y + scrollY), w: Math.round(width), h: Math.round(height) }))(e.getBoundingClientRect());
      const grid = document.querySelector(".container.posts"); const gs = getComputedStyle(grid);
      const tl = document.querySelector(".topic-timeline, #topic-progress-wrapper, .timeline-container");
      const tog = aside && aside.querySelector(".cf-side__toggle");
      const retries = aside ? [...aside.querySelectorAll("[data-mc-action=retry]")].map((b) => ({ vis: vis(b), rect: r(b), inBar: !!b.closest(".cf-side__bar") })) : [];
      return {
        skinOn: document.documentElement.classList.contains("mc-commerce-pm"), isShopPm: window.__cfaSide.isShopPm(), fetchCalls: window.__fetchCalls,
        gridAreas: gs.gridTemplateAreas, gridCols: gs.gridTemplateColumns, postsRect: r(document.querySelector(".topic-area, .post-stream")), timelineRect: r(tl),
        aside: aside && { firstChild: grid.firstElementChild === aside, state: aside.dataset.mcState || "", label: aside.getAttribute("aria-label"), rect: r(aside), expanded: aside.dataset.mcExpanded,
          tog: tog && { vis: vis(tog), rect: r(tog), ae: tog.getAttribute("aria-expanded"), ac: tog.getAttribute("aria-controls"), disabled: tog.disabled, ctrlExists: !!document.getElementById(tog.getAttribute("aria-controls")) },
          bodyVis: vis(aside.querySelector(".cf-side__body")), barVis: vis(aside.querySelector(".cf-side__bar")), retries, statusRole: !!aside.querySelector('[role="status"]'), statusVis: (() => { const s = aside.querySelector('[role="status"]'); return s ? vis(s) : null; })() },
        headings: [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].filter((h) => vis(h) || h.classList.contains("sr-only")).map((h) => h.tagName + (h.closest(".cf-side") ? "[aside]" : "") + ":" + h.textContent.trim().slice(0, 10)),
        hide: Object.fromEntries(HIDE.map((s) => [s, `${document.querySelectorAll(s).length}/${[...document.querySelectorAll(s)].filter(vis).length}`])),
        keep: Object.fromEntries(KEEP.map((s) => [s, `${document.querySelectorAll(s).length}/${[...document.querySelectorAll(s)].filter(vis).length}`])),
        smallAction: (() => { const a = document.querySelector(".small-action-contents"), b = document.querySelector(".cf-event"); const f = (e) => e && { fs: getComputedStyle(e).fontSize, c: getComputedStyle(e).color, align: getComputedStyle(e).textAlign, jc: getComputedStyle(e).justifyContent }; return { sa: f(a), ev: f(b), avatarVis: [...document.querySelectorAll(".small-action .topic-avatar, .small-action-contents .avatar")].filter(vis).length }; })(),
        aa,
      };
    }, HIDE, KEEP);
    // 读屏树：被藏的 S17 噪音是否也从可访问树消失
    const snap = await pg.accessibility.snapshot({ interestingOnly: true });
    const names = []; (function walk(n) { if (!n) return; if (n.name) names.push(`${n.role}:${n.name}${n.disabled ? "(disabled)" : ""}${n.expanded !== undefined ? "(exp=" + n.expanded + ")" : ""}`); (n.children || []).forEach(walk); })(snap);
    m.ax = { likeOrRead: names.filter((s) => /点赞|阅读者|读过的人|浏览量|未读|回复给/.test(s)), sidebar: names.filter((s) => /客户与订单|订单当前态|订单信息|读取失败|重试|当前订单/.test(s)) };
    // 键盘焦点：<68rem 摘要条 toggle / 重试
    m.focus = [];
    if (m.aside) {
      for (const sel of [".cf-side__toggle", ".cf-side__bar [data-mc-action=retry]", ".cf-side__body [data-mc-action=retry]"]) {
        const f = await pg.evaluate(async (sel) => {
          const el = document.querySelector("#cyberforums-mc-commerce-aside " + sel); if (!el || !el.getClientRects().length || el.disabled) return null;
          return null;
        }, sel);
        const visible = await pg.evaluate((sel) => { const el = document.querySelector("#cyberforums-mc-commerce-aside " + sel); return !!(el && el.getClientRects().length && !el.disabled); }, sel);
        if (!visible) continue;
        await pg.evaluate(() => document.activeElement && document.activeElement.blur());
        await pg.evaluate((sel) => { const el = document.querySelector("#cyberforums-mc-commerce-aside " + sel); el.setAttribute("data-cfa-target", "1"); }, sel);
        // 真键盘 Tab 走到目标（最多 80 次）
        let hit = false; await pg.evaluate(() => document.body.focus());
        for (let i = 0; i < 80; i++) { await pg.keyboard.press("Tab"); hit = await pg.evaluate(() => document.activeElement && document.activeElement.hasAttribute("data-cfa-target")); if (hit) break; }
        const fr = await pg.evaluate(() => { const el = document.activeElement; const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return { tag: el.className, fv: el.matches(":focus-visible"), boxShadow: s.boxShadow, outline: s.outlineStyle + " " + s.outlineWidth, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] }; });
        m.focus.push({ sel, reachedByTab: hit, ...fr });
        if (hit && v.scheme === "light" && v.viewer === "merchant") { const R = fr.rect; await pg.screenshot({ path: path.join(OUT, `focus-${name}-${sel.includes("retry") ? "retry" : "toggle"}.png`), clip: { x: Math.max(0, R[0] - 12), y: Math.max(0, R[1] - 12), width: Math.min(v.w - Math.max(0, R[0] - 12), R[2] + 24), height: R[3] + 24 } }); }
        await pg.evaluate(() => document.querySelector("[data-cfa-target]").removeAttribute("data-cfa-target"));
      }
      // 点开/收起
      if (m.aside.tog && m.aside.tog.vis && !m.aside.tog.disabled) {
        await pg.click("#cyberforums-mc-commerce-aside .cf-side__toggle");
        m.afterClick = await pg.evaluate(() => { const a = document.getElementById("cyberforums-mc-commerce-aside"); const b = a.querySelector(".cf-side__body"); return { ae: a.querySelector(".cf-side__toggle").getAttribute("aria-expanded"), bodyVis: !!b.getClientRects().length, h2: [...b.querySelectorAll("h2")].map((h) => h.textContent.trim()) }; });
        if (v.viewer === "merchant" || v.dev !== "w1024") await pg.screenshot({ path: path.join(OUT, `${name}-open.png`), fullPage: !v.mobile });
        await pg.click("#cyberforums-mc-commerce-aside .cf-side__toggle");
        m.afterClick2 = await pg.evaluate(() => document.querySelector("#cyberforums-mc-commerce-aside .cf-side__toggle").getAttribute("aria-expanded"));
      }
      // 重试：焦点去向
      const rsel = v.mobile || v.dev === "w1024" ? ".cf-side__bar [data-mc-action=retry]" : ".cf-side__body [data-mc-action=retry]";
      if (m.aside.state === "error") { await pg.click("#cyberforums-mc-commerce-aside " + rsel); await new Promise((r) => setTimeout(r, 400)); m.afterRetry = await pg.evaluate(() => ({ focus: document.activeElement.className, inAside: !!document.activeElement.closest("#cyberforums-mc-commerce-aside"), fetchCalls: window.__fetchCalls })); }
    }
    await pg.evaluate(() => window.scrollTo(0, 0));
    await pg.addScriptTag({ content: AXE });
    m.axe = await pg.evaluate(async () => { const r = await axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] }, resultTypes: ["violations"] }); return r.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, side: v.nodes.filter((n) => n.target.join(" ").includes("cf-side") || n.target.join(" ").includes("cyberforums-mc")).map((n) => n.target.join(" ")) })); });
    await pg.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: !v.mobile });
    results.push({ name, ...v, ...m });
    console.log(name, "grid", m.gridAreas, "aside", m.aside ? m.aside.state + "/" + m.aside.rect.w + "x" + m.aside.rect.h : "none", "axe", m.axe.map((a) => `${a.id}:${a.impact}x${a.nodes}${a.side.length ? "[SIDE" + a.side.length + "]" : ""}`).join(","));
    await pg.close();
  }
  fs.writeFileSync(path.join(OUT, "measure.json"), JSON.stringify({ tip: "d3c1aa4", plugin_css: "pcss/pcss-d3c1aa4.css (dart-sass + postcss light-dark/nesting)", core: "VM a4a98d5a 2026.10 common_dfdb70e2 + color_definitions", axe: require("axe-core/package.json").version, chrome: "box google-chrome 155", results }, null, 1));
  await br.close();
})();
