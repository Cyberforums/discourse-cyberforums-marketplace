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
 * S16（design 9275572）：挂成 .container.posts 第一个子元素（网格项 side）；
 *   ≥68rem 右栏，<68rem 正文上方摘要条（默认收起，toggle 带 aria-expanded / aria-controls）。
 *   读取失败态只在已确认的 shop_pm 串（html.mc-commerce-pm 或正文有系统卡）挂，普通 PM 不挂。
 * 只用 class / data-mc-*，颜色字号全在 SCSS 里引用 token。
 */

const PANEL_ID = "cyberforums-mc-commerce-aside";
const BODY_ID = "cf-side-body";
const COMMERCE_SELECTOR = ".cooked [data-mc-event], .cooked [data-mc-card]";
const CHEV =
  '<svg class="cf-side__chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" ' +
  'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>';

// 当前页的话题 id：异步回调回来时页面可能已切走
let currentTopicId = null;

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

// 侧栏外壳：摘要条（<68rem 才显示）+ 正文区
function shell({ state, label, summary, body }) {
  const err = state === "error";
  const st = state ? ` data-mc-state="${state}"` : "";
  const sumCls = err ? "cf-side__bar-sum cf-side__bar-sum--error" : "cf-side__bar-sum";
  const sumRole = err ? ' role="status"' : "";
  return (
    `<aside class="cf-side" id="${PANEL_ID}" data-mc-part="side"${st} data-mc-expanded="false" aria-label="${esc(label)}">` +
    '<div class="cf-side__bar">' +
    `<button class="cf-side__toggle" type="button" aria-expanded="false" aria-controls="${BODY_ID}"${err ? " disabled" : ""}>` +
    `<span class="cf-side__bar-label">${esc(label)}</span>` +
    `<span class="${sumCls}" data-mc-part="side-summary"${sumRole}>${summary}</span>` +
    (err ? "" : CHEV) +
    "</button>" +
    (err ? '<button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button" data-mc-action="retry">重试</button>' : "") +
    `</div><div class="cf-side__body" id="${BODY_ID}">${body}</div></aside>`
  );
}

export function renderAside(ctx, timeline) {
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
        curExtra = `<a class="cf-link" data-mc-action="view" href="${esc(admin)}" target="_blank" rel="noopener">在 Woo 后台查看</a>`;
      }
    } else {
      const view = publicUrl(cur.view_url);
      if (view) {
        curExtra = `<a class="cf-link" data-mc-action="view" href="${esc(view)}" target="_blank" rel="noopener">在 Woo 查看</a>`;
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
  return shell({ state: cur ? "" : "none", label, summary, body: sections.join("") });
}

export function renderError() {
  // 角色未知：aria-label / 条标签用「订单信息」；节标题 h2（S14/S16）
  return shell({
    state: "error",
    label: "订单信息",
    summary: "读取失败",
    body: section(
      "side-current",
      "当前订单",
      '<p class="cf-side__empty cf-side__empty--error">读取 Woo 订单失败。</p>' +
        '<button class="cf-textbtn cf-textbtn--link" type="button" data-mc-action="retry">重试</button>'
    ),
  });
}

function isVisible(el) {
  return !!(el && el.getClientRects().length);
}

function setExpanded(node, open) {
  const toggle = node.querySelector(".cf-side__toggle");
  if (!toggle || toggle.disabled) {
    return;
  }
  node.setAttribute("data-mc-expanded", open ? "true" : "false");
  toggle.setAttribute("aria-expanded", open ? "true" : "false");
}

function bindPanel(node, topicId) {
  const toggle = node.querySelector(".cf-side__toggle");
  if (toggle) {
    toggle.addEventListener("click", () =>
      setExpanded(node, toggle.getAttribute("aria-expanded") !== "true")
    );
  }
  node.querySelectorAll('[data-mc-action="retry"]').forEach((btn) => {
    btn.addEventListener("click", () => load(topicId, { refocus: true }));
  });
}

// 重试后焦点留在面板里（重试按钮或摘要条），不跳到页首
function refocus(node) {
  const cands = node.querySelectorAll('[data-mc-action="retry"], .cf-side__toggle');
  for (const el of cands) {
    if (isVisible(el) && !el.disabled) {
      el.focus();
      return;
    }
  }
}

function isShopPm() {
  return (
    document.documentElement.classList.contains("mc-commerce-pm") ||
    !!document.querySelector(COMMERCE_SELECTOR)
  );
}

function mountPanel(html, topicId = null) {
  const old = document.getElementById(PANEL_ID);
  // 同一话题内重画（接口回来后按正文刷新时间线）保留展开态；换话题 / 进页一律默认收起
  const keepOpen =
    !!old &&
    topicId !== null &&
    old.getAttribute("data-mc-topic") === String(topicId) &&
    old.getAttribute("data-mc-expanded") === "true";
  const hadFocus = !!old && old.contains(document.activeElement);
  if (old) {
    old.remove();
  }
  if (!html) {
    return null;
  }
  const wrap = document.createElement("div");
  wrap.innerHTML = html;
  const node = wrap.firstElementChild;
  if (!node) {
    return null;
  }
  if (topicId !== null) {
    node.setAttribute("data-mc-topic", String(topicId));
  }
  // S16：.container.posts 第一个子元素（网格项 side）；找不到时退回原挂点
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
  bindPanel(node, topicId);
  if (keepOpen) {
    setExpanded(node, true);
  }
  if (hadFocus) {
    refocus(node);
  }
  return node;
}

// 读取失败：只在 shop_pm 串挂。帖子流可能晚于接口返回，先等几帧再判断
function mountError(topicId, opts, tries = 0) {
  if (topicId !== currentTopicId) {
    return;
  }
  if (isShopPm()) {
    const node = mountPanel(renderError(), topicId);
    if (node && opts.refocus) {
      refocus(node);
    }
    return;
  }
  if (tries < 10) {
    window.setTimeout(() => mountError(topicId, opts, tries + 1), 150);
    return;
  }
  mountPanel("");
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
        mountPanel("");
        return;
      }
      if (!ctx || !ctx.ok) {
        mountError(topicId, opts);
        return;
      }
      const node = mountPanel(renderAside(ctx, collectTimeline()), topicId);
      if (node && opts.refocus) {
        refocus(node);
      }
      // 帖子流可能晚于接口返回，下一帧再按正文刷新一次时间线
      window.requestAnimationFrame(() => {
        if (topicId === currentTopicId && document.getElementById(PANEL_ID)) {
          mountPanel(renderAside(ctx, collectTimeline()), topicId);
        }
      });
    })
    .catch(() => {
      mountError(topicId, opts);
    });
}

export default apiInitializer("1.8.0", (api) => {
  api.onPageChange(() => {
    try {
      if (!siteSettingsEnabled(api)) {
        currentTopicId = null;
        mountPanel("");
        return;
      }
      const topicCtrl = api.container.lookup("controller:topic");
      const topic = topicCtrl && topicCtrl.model;
      if (!topic || !topic.get("isPrivateMessage")) {
        currentTopicId = null;
        mountPanel("");
        return;
      }
      const topicId = topic.get("id");
      if (!topicId) {
        return;
      }
      currentTopicId = topicId;
      load(topicId);
    } catch {
      // 侧栏出错不弹 admin 横幅
      try {
        mountPanel("");
      } catch {
        /* ignore */
      }
    }
  });
});
