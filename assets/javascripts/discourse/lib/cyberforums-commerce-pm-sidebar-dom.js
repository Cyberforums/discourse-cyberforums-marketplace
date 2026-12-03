/**
 * PM commerce 侧栏 DOM 挂载、交互绑定、焦点管理与 shop_pm 状态标记模块。
 */

import {
  COMMERCE_SELECTOR,
  COMMERCE_TOPIC_ATTR,
  PANEL_ID,
  shell,
} from "./cyberforums-commerce-pm-sidebar-render.js";

export function setExpanded(node, open) {
  const toggle = node.querySelector(".cf-side__toggle");
  if (!toggle) {
    return;
  }
  node.setAttribute("data-mc-expanded", open ? "true" : "false");
  toggle.setAttribute("aria-expanded", open ? "true" : "false");
}

export function setLive(node, text, tone) {
  node.querySelectorAll(".cf-side__live").forEach((el) => {
    el.textContent = text || "";
    if (tone) {
      el.setAttribute("data-mc-tone", tone);
    } else {
      el.removeAttribute("data-mc-tone");
    }
  });
}

export function applyParts(node, parts) {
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

export function bindPanel(node, onRetry) {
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
      if (typeof onRetry === "function") {
        onRetry();
      }
    });
  });
}

export function isNarrow() {
  return window.matchMedia("(width < 68rem)").matches;
}

export function focusAfterRetrySuccess(node) {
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

export function isShopPm(topicId) {
  const html = document.documentElement;
  return (
    (topicId != null && html.getAttribute(COMMERCE_TOPIC_ATTR) === String(topicId)) ||
    html.classList.contains("mc-commerce-pm") ||
    !!document.querySelector(COMMERCE_SELECTOR)
  );
}

export function insertHtml(html, topicId) {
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

export function unmountPanel() {
  const old = document.getElementById(PANEL_ID);
  if (old) {
    old.remove();
  }
}

export function upsertPanel(parts, topicId, opts = {}, onRetry = null) {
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
    bindPanel(node, onRetry);
  }
  if (parts.state === "error") {
    setExpanded(node, false);
  }
  if (opts.retry && wasError && parts.state !== "error") {
    focusAfterRetrySuccess(node);
  }
  return node;
}

export function siteSettingsEnabled(api) {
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
