import { apiInitializer } from "discourse/lib/api";

/**
 * PM commerce 侧栏（cf-design round-1 方向 A，README 组件表「commerce 侧栏」+ 预览 side() / merchant_side()）。
 *
 * 数据：/marketplace/topics/:id/commerce-context.json（BFF 代理）。现有字段：
 *   role、buyer{display_name, discourse_username, email_masked(仅商家)}、product、orders[]、links。
 * 结构：
 *   商家（role=merchant）aria-label「客户与订单」：客户 / 当前状态 / 事件 /（有 vendor_orders 时）历史订单
 *   买家 aria-label「订单当前态」：当前订单 / 事件
 * 事件时间线：从本页帖子正文里的系统卡读（data-mc-card=inquiry|order、p[data-mc-event]），
 *   「事件」与「订单状态」分两列；时间取所在帖子的发帖时间。
 * 状态：无订单 data-mc-state="none"，读取失败 data-mc-state="error" + 重试。
 * S16（design 9275572 / 0.4.4）：挂成 .container.posts 第一个子元素（网格项 side）；
 *   ≥68rem 右栏，<68rem 正文上方摘要条（默认收起，toggle 带 aria-expanded / aria-controls）。
 *   读取失败态只在已确认的 shop_pm 串（html.mc-commerce-pm 或正文有系统卡）挂，普通 PM 不挂。
 * 0.4.5（spec c2f87a8 / 6703705 失败态节，审计 9eb4bc6 P2-1~4）：
 *   外壳常驻（toggle / 标题 / 两个 .cf-side__live / 重试），显隐只靠 data-mc-state + CSS；
 *   重试不重建 aside，只改 .cf-side__content、摘要文字和播报区 textContent；
 *   买家订单链接「查看订单详情」；失败文案统一「订单信息读取失败。」。
 * 只用 class / data-mc-*，颜色字号全在 SCSS 里引用 token。
 */

const PANEL_ID = "cyberforums-mc-commerce-aside";
const BODY_ID = "cf-side-body";
const COMMERCE_TOPIC_ATTR = "data-mc-commerce-topic";
const COMMERCE_SELECTOR = ".cooked [data-mc-event], .cooked [data-mc-card]";
const CHEV =
  '<svg class="cf-side__chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" ' +
  'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>';

const MSG = {
  title: "订单信息",
  fail: "订单信息读取失败。",
  retrying: "正在重新读取订单信息…",
  updated: "订单信息已更新。",
  retry: "重试",
  viewOrder: "查看订单详情",
  viewAdmin: "在 Woo 后台查看",
};

// 当前页的话题 id：异步回调回来时页面可能已切走
let currentTopicId = null;
let retryLock = false;

const STATUS = {
  pending: ["待付款", "warning"],
  processing: ["处理中", "info"],
  "on-hold": ["保留", "warning"],
  completed: ["已完成", "success"],
  cancelled: ["已取消", "neutral"],
  refunded: ["已退款", "neutral"],
  failed: ["付款失败", "danger"],
};

const THREAD_KIND = {
  inquiry: "询商",
  order: "订单",
  aftersale: "售后",
  presales: "售前",
};

const EVENT_LABEL = {
  inquire: "发起咨询",
  product_ctx: "带商品快照",
  order_card: "发订单卡",
  order_paid: "已付款",
};

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function normStatus(s) {
  return String(s || "")
    .trim()
    .toLowerCase()
    .replace(/^wc-/, "");
}

function publicUrl(url) {
  const u = String(url || "");
  return /^https?:\/\//i.test(u) && !/localhost|127\.0\.0\.1|\[::1\]/i.test(u)
    ? u
    : "";
}

function money(total, currency) {
  const t = String(total || "").trim();
  if (!t) {
    return "";
  }
  const c = String(currency || "").trim().toUpperCase() || "CNY";
  return c === "CNY" ? `¥${t}` : `${t} ${c}`;
}

function statusTag(code, label) {
  const st = normStatus(code);
  const [zh, tone] = STATUS[st] || [label || st || "—", "neutral"];
  return (
    `<span class="cf-status" data-mc-part="status" data-mc-status="${esc(st)}" data-mc-tone="${tone}">` +
    `<span class="cf-status__label">${esc(label || zh)}</span></span>`
  );
}

function kv(k, v, mono = false) {
  return (
    `<div class="cf-side__row"><dt class="cf-side__k">${esc(k)}</dt>` +
    `<dd class="cf-side__v${mono ? " cf-side__mono" : ""}">${v}</dd></div>`
  );
}

function section(part, title, inner) {
  return (
    `<section class="cf-side__section" data-mc-part="${part}">` +
    `<h2 class="cf-side__title">${esc(title)}</h2>${inner}</section>`
  );
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function fmtTime(ms) {
  const d = new Date(Number(ms));
  if (!ms || Number.isNaN(d.getTime())) {
    return "";
  }
  return `${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}

function postTime(node) {
  const post = node.closest("article[data-post-id], .topic-post");
  const rel = post && post.querySelector(".relative-date[data-time]");
  return rel ? fmtTime(rel.getAttribute("data-time")) : "";
}

// 从帖子正文读系统卡，组装时间线行
export function collectTimeline(root = document) {
  const rows = [];
  root
    .querySelectorAll(
      '.cooked [data-mc-card="inquiry"], .cooked [data-mc-card="order"], .cooked p[data-mc-event]'
    )
    .forEach((n) => {
      let kind = n.getAttribute("data-mc-event");
      if (!kind) {
        kind = n.getAttribute("data-mc-card") === "inquiry" ? "inquire" : "order_card";
      }
      const st = normStatus(n.getAttribute("data-mc-status"));
      let label = EVENT_LABEL[kind];
      if (kind === "status_changed") {
        label = `状态更新为「${(STATUS[st] || [st || "—"])[0]}」`;
      }
      if (!label) {
        return;
      }
      rows.push({ time: postTime(n), kind, label, status: st });
    });
  return rows;
}

function timelineHtml(rows) {
  const trs = rows
    .map((r) => {
      const st = r.status && STATUS[r.status] ? statusTag(r.status) : '<span class="cf-side__na">—</span>';
      const t = r.time ? esc(r.time) : '<span class="cf-side__na">—</span>';
      return `<tr data-mc-event="${esc(r.kind)}"><td class="cf-side__time">${t}</td><td>${esc(r.label)}</td><td>${st}</td></tr>`;
    })
    .join("");
  return (
    '<table class="cf-side__timeline"><thead><tr><th scope="col">时间</th><th scope="col">事件</th>' +
    `<th scope="col">订单状态</th></tr></thead><tbody>${trs}</tbody></table>`
  );
}

function orderRow(o) {
  const st = normStatus(o.status);
  const no = esc(o.number || o.id);
  const admin = publicUrl(o.admin_url);
  const noHtml = admin
    ? `<a class="cf-link cf-order-row__no" data-mc-part="order-no" data-mc-action="view" href="${esc(admin)}" target="_blank" rel="noopener">#${no}</a>`
    : `<span class="cf-order-row__no" data-mc-part="order-no">#${no}</span>`;
  const date = o.date_created
    ? `<time class="cf-order-row__date" data-mc-part="created">${esc(String(o.date_created).slice(5, 10))}</time>`
    : "";
  const first = o.first_item || (Array.isArray(o.items) && o.items[0]) || "";
  const title = first
    ? `<p class="cf-order-row__title" data-mc-part="first-item">${esc(first)}</p>`
    : '<p class="cf-order-row__title cf-order-row__title--fallback" data-mc-part="first-item" data-mc-state="missing">商品明细见订单页</p>';
  const count = o.item_count ? `<p class="cf-order-row__count" data-mc-part="item-count">共 ${esc(o.item_count)} 件</p>` : "";
  const amount = money(o.total, o.currency);
  return (
    `<li class="cf-order-row cf-order-row--compact" data-mc-card="order-row" data-mc-order="${no}" data-mc-status="${esc(st)}">` +
    `<div class="cf-order-row__head" data-mc-part="head">${noHtml}${date}<span class="cf-order-row__status">${statusTag(st, o.status_label)}</span></div>` +
    `<div class="cf-order-row__body" data-mc-part="body"><div class="cf-order-row__info">${title}${count}</div>` +
    (amount ? `<span class="cf-order-row__amount" data-mc-part="amount">${esc(amount)}</span>` : "") +
    "</div></li>"
  );
}

function liveP(part, text, tone) {
  const t = tone ? ` data-mc-tone="${esc(tone)}"` : "";
  return (
    `<p class="cf-side__live" data-mc-part="${part}" role="status" aria-live="polite" aria-atomic="true"${t}>` +
    `${esc(text || "")}</p>`
  );
}

// 侧栏外壳：摘要条（<68rem 才显示）+ 正文区。失败态节点常驻，显隐靠 CSS。
function shell({ state = "", label, summary = "", body = "", live = "", liveTone = "" }) {
  const st = state ? ` data-mc-state="${esc(state)}"` : "";
  return (
    `<aside class="cf-side" id="${PANEL_ID}" data-mc-part="side"${st} data-mc-expanded="false" aria-label="${esc(label)}">` +
    '<div class="cf-side__bar">' +
    `<button class="cf-side__toggle" type="button" aria-expanded="false" aria-controls="${BODY_ID}">` +
    `<span class="cf-side__bar-label">${esc(label)}</span>` +
    `<span class="cf-side__bar-sum" data-mc-part="side-summary">${summary}</span>` +
    CHEV +
    "</button>" +
    `<span class="cf-side__bar-title">${esc(MSG.title)}</span>` +
    liveP("bar-status", live, liveTone) +
    `<button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button" data-mc-action="retry">${esc(MSG.retry)}</button>` +
    `</div><div class="cf-side__body" id="${BODY_ID}">` +
    '<div class="cf-side__section cf-side__notice" data-mc-part="side-notice">' +
    `<h2 class="cf-side__title cf-side__notice-title">${esc(MSG.title)}</h2>` +
    liveP("side-status", live, liveTone) +
    `<button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button" data-mc-action="retry">${esc(MSG.retry)}</button>` +
    "</div>" +
    `<div class="cf-side__content" data-mc-part="side-content">${body}</div>` +
    "</div></aside>"
  );
}

function successParts(ctx, timeline) {
  const merchant = ctx.role === "merchant";
  const orders = Array.isArray(ctx.orders) ? ctx.orders : [];
  // 当前订单：本会话关联订单里最后一单（orders[] 按关联先后排列）
  const cur = orders.length ? orders[orders.length - 1] : null;
  const links = ctx.links || {};
  const sections = [];

  if (merchant) {
    const b = ctx.buyer || {};
    const who = b.discourse_username
      ? `<span data-mc-part="buyer-user">@${esc(b.discourse_username)}</span>`
      : `<span data-mc-part="buyer-guest">${esc(b.display_name || "访客")}</span>`;
    let facts = kv("买家", who) + kv("标识", b.discourse_username ? "论坛用户" : "访客");
    if (b.email_masked) {
      facts += kv("邮箱", `<span data-mc-part="email-masked">${esc(b.email_masked)}</span>`, true);
    }
    sections.push(section("side-buyer", "客户", `<dl class="cf-side__facts">${facts}</dl>`));
  }

  let curFacts = "";
  if (merchant && THREAD_KIND[ctx.thread_kind]) {
    curFacts += kv("会话类型", esc(THREAD_KIND[ctx.thread_kind]));
  }
  let curExtra = "";
  if (cur) {
    curFacts +=
      kv("订单号", `#${esc(cur.number || cur.id)}`, true) +
      kv("订单状态", statusTag(cur.status, cur.status_label));
    const amt = money(cur.total, cur.currency);
    if (amt) {
      curFacts += kv("实付", esc(amt), true);
    }
    if (merchant) {
      const admin = publicUrl(cur.admin_url || links.woo_order_admin);
      if (admin) {
        curExtra = `<a class="cf-link" data-mc-action="view" href="${esc(admin)}" target="_blank" rel="noopener">${esc(MSG.viewAdmin)}</a>`;
      }
    } else {
      const view = publicUrl(cur.view_url);
      if (view) {
        curExtra = `<a class="cf-link" data-mc-action="view" href="${esc(view)}" target="_blank" rel="noopener">${esc(MSG.viewOrder)}</a>`;
      }
    }
  } else {
    curExtra = merchant
      ? '<p class="cf-side__empty">这次咨询还没有关联订单。</p>'
      : '<p class="cf-side__empty">这次咨询还没有关联订单。买家下单或发订单卡后会出现在这里。</p>';
  }
  sections.push(
    section(
      "side-current",
      merchant ? "当前状态" : "当前订单",
      (curFacts ? `<dl class="cf-side__facts">${curFacts}</dl>` : "") + curExtra
    )
  );

  // 预览没有「无事件」态：正文里一张系统卡都没有时整段不画
  if (timeline && timeline.length) {
    sections.push(section("side-timeline", "事件", timelineHtml(timeline)));
  }

  // 历史订单：契约 vendor-orders（商家专用、最多 5 单、不含当前订单）。BFF 还没给这个字段时不画。
  if (merchant && Array.isArray(ctx.vendor_orders)) {
    const hist = ctx.vendor_orders
      .filter((o) => !cur || String(o.id) !== String(cur.id))
      .slice(0, 5);
    const inner = hist.length
      ? `<ul class="cf-order-list" data-mc-part="order-list" aria-label="历史订单">${hist.map(orderRow).join("")}</ul>`
      : '<div class="cf-order-list__msg" data-mc-part="list-empty" data-mc-state="empty"><p>该客户在本店还没有订单。</p></div>';
    sections.push(section("side-orders", "该客户在本店的历史订单", inner));
  }

  const label = merchant ? "客户与订单" : "订单当前态";
  let summary = "还没有关联订单";
  if (cur) {
    const amt = money(cur.total, cur.currency);
    summary =
      `#${esc(cur.number || cur.id)} ${statusTag(cur.status, cur.status_label)}` +
      (amt ? ` ${esc(amt)}` : "");
  }
  return { state: cur ? "" : "none", label, summary, body: sections.join("") };
}

function errorParts() {
  return {
    state: "error",
    label: MSG.title,
    summary: "",
    body: "",
    live: MSG.fail,
    liveTone: "danger",
  };
}

export function renderAside(ctx, timeline) {
  return shell(successParts(ctx, timeline));
}

export function renderError() {
  return shell(errorParts());
}

function setExpanded(node, open) {
  const toggle = node.querySelector(".cf-side__toggle");
  if (!toggle) {
    return;
  }
  node.setAttribute("data-mc-expanded", open ? "true" : "false");
  toggle.setAttribute("aria-expanded", open ? "true" : "false");
}

function setLive(node, text, tone) {
  node.querySelectorAll(".cf-side__live").forEach((el) => {
    el.textContent = text || "";
    if (tone) {
      el.setAttribute("data-mc-tone", tone);
    } else {
      el.removeAttribute("data-mc-tone");
    }
  });
}

function applyParts(node, parts) {
  if (parts.state) {
    node.setAttribute("data-mc-state", parts.state);
  } else {
    node.removeAttribute("data-mc-state");
  }
  node.setAttribute("aria-label", parts.label);
  const barLabel = node.querySelector(".cf-side__bar-label");
  if (barLabel) {
    barLabel.textContent = parts.label;
  }
  const barSum = node.querySelector('[data-mc-part="side-summary"]');
  if (barSum && parts.summary !== undefined) {
    barSum.innerHTML = parts.summary;
  }
  const content = node.querySelector('[data-mc-part="side-content"]');
  if (content && parts.body !== undefined) {
    content.innerHTML = parts.body;
  }
  if (parts.live !== undefined) {
    setLive(node, parts.live, parts.liveTone || "");
  }
}

function bindPanel(node) {
  if (node.getAttribute("data-mc-bound") === "1") {
    return;
  }
  node.setAttribute("data-mc-bound", "1");
  const toggle = node.querySelector(".cf-side__toggle");
  if (toggle) {
    toggle.addEventListener("click", () => {
      if (node.getAttribute("data-mc-state") === "error") {
        return;
      }
      setExpanded(node, toggle.getAttribute("aria-expanded") !== "true");
    });
  }
  node.querySelectorAll('[data-mc-action="retry"]').forEach((btn) => {
    btn.addEventListener("click", () => {
      if (currentTopicId == null) {
        return;
      }
      load(currentTopicId, { retry: true });
    });
  });
}

function isNarrow() {
  return window.matchMedia("(width < 68rem)").matches;
}

function focusAfterRetrySuccess(node) {
  if (isNarrow()) {
    setExpanded(node, false);
    const toggle = node.querySelector(".cf-side__toggle");
    if (toggle) {
      toggle.focus();
    }
    return;
  }
  const h2 = node.querySelector(".cf-side__content h2.cf-side__title");
  if (h2) {
    h2.setAttribute("tabindex", "-1");
    h2.focus();
  }
}

// P2-5（0.4.6）：commerce-context 200 时主动补挂 html.mc-commerce-pm 并记录当前商单话题 id，
// 防止长 PM 滚动虚拟化（cloak）把首帖移出 DOM 后样式与侧栏状态丢失。
export function markCommercePm(topicId, doc = document) {
  const html = doc && doc.documentElement;
  if (!html) {
    return;
  }
  html.classList.add("mc-commerce-pm");
  if (topicId != null) {
    html.setAttribute(COMMERCE_TOPIC_ATTR, String(topicId));
  }
}

export function clearCommercePm(topicId = null, { force = false, doc = document } = {}) {
  const html = doc && doc.documentElement;
  if (!html) {
    return;
  }
  if (topicId == null || html.getAttribute(COMMERCE_TOPIC_ATTR) === String(topicId)) {
    html.removeAttribute(COMMERCE_TOPIC_ATTR);
  }
  if (force || (!html.hasAttribute(COMMERCE_TOPIC_ATTR) && !doc.querySelector(COMMERCE_SELECTOR))) {
    html.classList.remove("mc-commerce-pm");
  }
}

function isShopPm(topicId = currentTopicId) {
  const html = document.documentElement;
  return (
    (topicId != null && html.getAttribute(COMMERCE_TOPIC_ATTR) === String(topicId)) ||
    html.classList.contains("mc-commerce-pm") ||
    !!document.querySelector(COMMERCE_SELECTOR)
  );
}

function insertHtml(html, topicId) {
  const wrap = document.createElement("div");
  wrap.innerHTML = html;
  const node = wrap.firstElementChild;
  if (!node) {
    return null;
  }
  if (topicId !== null) {
    node.setAttribute("data-mc-topic", String(topicId));
  }
  const grid = document.querySelector(".container.posts");
  const above = document.querySelector(".topic-above-posts");
  const title = document.querySelector("#topic-title, .title-wrapper");
  const stream = document.querySelector(".post-stream");
  if (grid) {
    grid.insertBefore(node, grid.firstChild);
  } else if (above) {
    above.insertBefore(node, above.firstChild);
  } else if (title && title.parentNode) {
    title.parentNode.insertBefore(node, title.nextSibling);
  } else if (stream) {
    stream.insertBefore(node, stream.firstChild);
  } else {
    return null;
  }
  return node;
}

function unmountPanel() {
  const old = document.getElementById(PANEL_ID);
  if (old) {
    old.remove();
  }
}

function upsertPanel(parts, topicId, opts = {}) {
  const old = document.getElementById(PANEL_ID);
  const same =
    !!old &&
    topicId !== null &&
    old.getAttribute("data-mc-topic") === String(topicId);
  const wasError = !!(old && old.getAttribute("data-mc-state") === "error");
  let node;
  if (same) {
    applyParts(old, parts);
    node = old;
  } else {
    if (old) {
      old.remove();
    }
    node = insertHtml(shell(parts), topicId);
    if (!node) {
      return null;
    }
    bindPanel(node);
  }
  if (parts.state === "error") {
    setExpanded(node, false);
  }
  if (opts.retry && wasError && parts.state !== "error") {
    focusAfterRetrySuccess(node);
  }
  return node;
}

// 读取失败：只在 shop_pm 串挂。帖子流可能晚于接口返回，先等几帧再判断
function mountError(topicId, opts, tries = 0) {
  if (topicId !== currentTopicId) {
    return;
  }
  if (isShopPm(topicId)) {
    upsertPanel(errorParts(), topicId, opts);
    return;
  }
  if (tries < 10) {
    window.setTimeout(() => mountError(topicId, opts, tries + 1), 150);
    return;
  }
  unmountPanel();
}

function siteSettingsEnabled(api) {
  let siteSettings = null;
  try {
    siteSettings = api.container.lookup("service:site-settings");
  } catch {
    siteSettings = null;
  }
  if (!siteSettings) {
    try {
      siteSettings = api.container.lookup("site-settings:main");
    } catch {
      siteSettings = null;
    }
  }
  return !!(
    siteSettings &&
    siteSettings.cyberforums_marketplace_pm_commerce_sidebar_enabled
  );
}

function load(topicId, opts = {}) {
  if (opts.retry) {
    if (retryLock) {
      return;
    }
    retryLock = true;
    const node = document.getElementById(PANEL_ID);
    if (node) {
      setLive(node, MSG.retrying);
    }
  }
  fetch(`/marketplace/topics/${topicId}/commerce-context.json`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" },
  })
    .then((r) => {
      if (r.status === 404) {
        return { notCommerce: true };
      }
      return r.ok ? r.json() : null;
    })
    .then((ctx) => {
      if (topicId !== currentTopicId) {
        return;
      }
      if (ctx && ctx.notCommerce) {
        clearCommercePm(topicId);
        unmountPanel();
        return;
      }
      if (!ctx || !ctx.ok) {
        mountError(topicId, opts);
        return;
      }
      markCommercePm(topicId);
      const parts = successParts(ctx, collectTimeline());
      if (opts.retry) {
        parts.live = MSG.updated;
      }
      upsertPanel(parts, topicId, opts);
      window.requestAnimationFrame(() => {
        if (topicId === currentTopicId && document.getElementById(PANEL_ID)) {
          markCommercePm(topicId);
          upsertPanel(successParts(ctx, collectTimeline()), topicId);
        }
      });
    })
    .catch(() => {
      mountError(topicId, opts);
    })
    .finally(() => {
      if (opts.retry) {
        retryLock = false;
      }
    });
}

export default apiInitializer("1.8.0", (api) => {
  api.onPageChange(() => {
    try {
      if (!siteSettingsEnabled(api)) {
        currentTopicId = null;
        clearCommercePm();
        unmountPanel();
        return;
      }
      const topicCtrl = api.container.lookup("controller:topic");
      const topic = topicCtrl && topicCtrl.model;
      if (!topic || !topic.get("isPrivateMessage")) {
        currentTopicId = null;
        clearCommercePm(null, { force: true });
        unmountPanel();
        return;
      }
      const topicId = topic.get("id");
      if (!topicId) {
        return;
      }
      const html = document.documentElement;
      const confirmedTopic = html.getAttribute(COMMERCE_TOPIC_ATTR);
      if (confirmedTopic === String(topicId)) {
        html.classList.add("mc-commerce-pm");
      } else if (confirmedTopic) {
        clearCommercePm(null, { force: true });
      } else {
        clearCommercePm();
      }
      currentTopicId = topicId;
      load(topicId);
    } catch {
      // 侧栏出错不弹 admin 横幅
      try {
        unmountPanel();
      } catch {
        /* ignore */
      }
    }
  });
});
