import { apiInitializer } from "discourse/lib/api";
import {
  COMMERCE_TOPIC_ATTR,
  MSG,
  PANEL_ID,
  collectTimeline,
  errorParts,
  renderAside,
  renderError,
  successParts,
} from "../lib/cyberforums-commerce-pm-sidebar-render.js";
import {
  clearCommercePm,
  isShopPm,
  markCommercePm,
  setLive,
  siteSettingsEnabled,
  unmountPanel,
  upsertPanel,
} from "../lib/cyberforums-commerce-pm-sidebar-dom.js";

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

export {
  clearCommercePm,
  collectTimeline,
  markCommercePm,
  renderAside,
  renderError,
};

// 当前页的话题 id：异步回调回来时页面可能已切走
let currentTopicId = null;
let retryLock = false;

function handleRetry() {
  if (currentTopicId == null) {
    return;
  }
  load(currentTopicId, { retry: true });
}

// 读取失败：只在 shop_pm 串挂。帖子流可能晚于接口返回，先等几帧再判断
function mountError(topicId, opts, tries = 0) {
  if (topicId !== currentTopicId) {
    return;
  }
  if (isShopPm(topicId)) {
    upsertPanel(errorParts(), topicId, opts, handleRetry);
    return;
  }
  if (tries < 10) {
    window.setTimeout(() => mountError(topicId, opts, tries + 1), 150);
    return;
  }
  unmountPanel();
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
      upsertPanel(parts, topicId, opts, handleRetry);
      window.requestAnimationFrame(() => {
        if (topicId === currentTopicId && document.getElementById(PANEL_ID)) {
          markCommercePm(topicId);
          upsertPanel(successParts(ctx, collectTimeline()), topicId, {}, handleRetry);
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
