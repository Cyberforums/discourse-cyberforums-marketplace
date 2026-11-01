#!/usr/bin/env python3
"""0.4.5 独立复查：失败态显隐/点区 + 重试成功两处焦点断点 + live 节点不重建。"""
from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
HTML = HERE / "harness.html"
OUT = HERE / "measure.json"
BUYER = {
    "ok": True,
    "role": "buyer",
    "orders": [
        {
            "id": 10077,
            "number": "10077",
            "status": "processing",
            "total": "399.00",
            "currency": "CNY",
            "view_url": "https://shop.example/my-account/view-order/10077",
        }
    ],
}

STUB_FETCH = """({ buyer, delayMs }) => {
  window.__fetch_n = 0;
  window.__fetch_urls = [];
  const payload = buyer;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  window.fetch = async (url) => {
    window.__fetch_n += 1;
    window.__fetch_urls.push(String(url));
    if (delayMs) await wait(delayMs);
    return new Response(JSON.stringify(payload), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  };
}"""

VIS_JS = """() => {
  const vis = (el) => {
    if (!el) return false;
    const cs = getComputedStyle(el);
    return el.getClientRects().length > 0 && cs.display !== 'none' && cs.visibility !== 'hidden';
  };
  const box = (el) => {
    if (!el) return null;
    const b = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return {
      w: Math.round(b.width), h: Math.round(b.height), vis: vis(el),
      display: cs.display, shadow: cs.boxShadow, clip: cs.clipPath
    };
  };
  const aside = document.querySelector('.cf-side');
  const retries = [...aside.querySelectorAll('.cf-side__retry')].map(box);
  const lives = [...aside.querySelectorAll('.cf-side__live')].map((el) => ({
    part: el.getAttribute('data-mc-part'), text: el.textContent,
    tone: el.getAttribute('data-mc-tone'), role: el.getAttribute('role'),
    live: el.getAttribute('aria-live'), ...box(el)
  }));
  return {
    state: aside.getAttribute('data-mc-state'),
    label: aside.getAttribute('aria-label'),
    toggle: box(aside.querySelector('.cf-side__toggle')),
    toggleDisabled: aside.querySelector('.cf-side__toggle')?.hasAttribute('disabled') || false,
    disabledCount: aside.querySelectorAll('[disabled]').length,
    barTitle: box(aside.querySelector('.cf-side__bar-title')),
    noticeTitle: box(aside.querySelector('.cf-side__notice-title')),
    retries, lives,
    barDisplay: getComputedStyle(aside.querySelector('.cf-side__bar')).display,
    bodyDisplay: getComputedStyle(aside.querySelector('.cf-side__body')).display,
  };
}"""

MOUNT_JS = """() => {
  const el = document.querySelector('.container.posts');
  el.innerHTML = window.CF045.renderError();
  const node = el.firstElementChild;
  node.setAttribute('data-mc-topic', '8');
  window.CF045.setTopic(8);
  window.CF045.bindPanel(node);
  window.__aside = node;
  window.__lives = [...node.querySelectorAll('.cf-side__live')];
}"""

AFTER_JS = """() => {
  const node = document.getElementById('cyberforums-mc-commerce-aside');
  const ae = document.activeElement;
  const lives = [...document.querySelectorAll('.cf-side__live')];
  const h2 = node.querySelector('.cf-side__content h2.cf-side__title');
  return {
    sameAside: node === window.__aside,
    sameLives: window.__lives.length === lives.length && window.__lives.every((el, i) => el === lives[i]),
    liveCount: lives.length,
    liveText: lives.map((el) => el.textContent),
    state: node.getAttribute('data-mc-state'),
    label: node.getAttribute('aria-label'),
    disabledCount: node.querySelectorAll('[disabled]').length,
    lock: window.CF045.lock(),
    links: [...node.querySelectorAll('a')].map((a) => a.textContent.trim()),
    focus: {
      tag: ae && ae.tagName,
      cls: ae && ae.className,
      tabindex: ae && ae.getAttribute('tabindex'),
      expanded: ae && ae.getAttribute('aria-expanded'),
      text: ae && (ae.textContent || '').trim().slice(0, 40),
      isContentH2: ae === h2,
      isToggle: ae && ae.classList.contains('cf-side__toggle'),
    },
    contentH2: h2 && { text: h2.textContent, tabindex: h2.getAttribute('tabindex') },
    fetch_n: window.__fetch_n || 0,
  };
}"""


def vis_retry(d):
    return [r for r in d["retries"] if r and r["vis"]]


def main():
    if not HTML.exists():
        raise SystemExit("missing harness.html; run recheck.mjs first")
    url = HTML.as_uri()
    res = {}
    fails = []

    with sync_playwright() as p:
        br = p.chromium.launch()

        for name, vp in (("desktop-error", {"width": 1440, "height": 900}), ("mobile-error", {"width": 390, "height": 844})):
            ctx = br.new_context(viewport=vp, color_scheme="light")
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(120)
            d = page.evaluate(VIS_JS)
            vis_retries = vis_retry(d)
            d["visibleRetryCount"] = len(vis_retries)
            d["retryMin"] = min((min(r["w"], r["h"]) for r in vis_retries), default=0)
            vis_lives = [x for x in d["lives"] if x["vis"] and x["w"] > 2 and x["h"] > 2]
            d["visibleLiveParts"] = [x["part"] for x in vis_lives]
            page.screenshot(path=str(HERE / f"{name}.png"))
            if vis_retries:
                page.locator("button.cf-side__retry").nth(0 if name.startswith("mobile") else 1).focus()
                page.wait_for_timeout(60)
                d["retryFocus"] = page.evaluate(
                    """() => {
                      const el = document.activeElement;
                      const cs = getComputedStyle(el);
                      return { cls: el.className, shadow: cs.boxShadow };
                    }"""
                )
                page.screenshot(path=str(HERE / f"{name}-focus.png"))
            res[name] = d
            if d["toggle"] and d["toggle"]["vis"]:
                fails.append(f"{name}: toggle 失败态仍可见")
            if d["toggleDisabled"] or d["disabledCount"]:
                fails.append(f"{name}: 仍有 disabled")
            if len(vis_retries) != 1:
                fails.append(f"{name}: 可见重试 {len(vis_retries)}")
            if vis_retries and min(vis_retries[0]["w"], vis_retries[0]["h"]) < 44:
                fails.append(f"{name}: 点区 {vis_retries[0]['w']}x{vis_retries[0]['h']} < 44")
            if len(vis_lives) != 1:
                fails.append(f"{name}: 可见 live {len(vis_lives)} 期望 1")
            if vis_lives and vis_lives[0]["text"] != "订单信息读取失败。":
                fails.append(f"{name}: live 文案 {vis_lives[0]['text']!r}")
            if vis_lives and vis_lives[0].get("role") != "status":
                fails.append(f"{name}: live 无 role=status")
            if name.startswith("desktop") and d["barDisplay"] != "none":
                fails.append(f"{name}: 桌面条应 none")
            if name.startswith("mobile") and d["bodyDisplay"] != "none":
                fails.append(f"{name}: 手机失败态 body 应 none")
            ctx.close()

        # 重试成功 · 桌面焦点 → 内容第一个 h2
        ctx = br.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate(STUB_FETCH, {"buyer": BUYER, "delayMs": 0})
        page.evaluate(MOUNT_JS)
        page.locator("button.cf-side__retry").nth(1).click()
        page.wait_for_function("() => document.querySelector('.cf-side')?.getAttribute('data-mc-state') !== 'error'")
        page.wait_for_timeout(80)
        d = page.evaluate(AFTER_JS)
        page.screenshot(path=str(HERE / "desktop-retry-success-focus.png"))
        res["desktop-retry-success"] = d
        if not d["sameAside"] or not d["sameLives"]:
            fails.append("desktop retry: aside/live 被重建")
        if d["liveCount"] != 2:
            fails.append(f"desktop retry: live 数 {d['liveCount']}")
        if "订单信息已更新。" not in d["liveText"]:
            fails.append(f"desktop retry: 播报 {d['liveText']}")
        if d["state"] not in (None, ""):
            fails.append(f"desktop retry: state={d['state']}")
        if "查看订单详情" not in d["links"]:
            fails.append(f"desktop retry: 链接 {d['links']}")
        if any("Woo" in x for x in d["links"]):
            fails.append(f"desktop retry: 买家链接含 Woo {d['links']}")
        if not (d["focus"]["isContentH2"] and d["focus"]["tabindex"] == "-1"):
            fails.append(f"desktop retry: 焦点 {d['focus']}")
        if d["contentH2"] and d["contentH2"]["text"] != "当前订单":
            fails.append(f"desktop retry: 首 h2 {d['contentH2']}")
        ctx.close()

        # 重试成功 · 窄屏焦点 → toggle
        ctx = br.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate(STUB_FETCH, {"buyer": BUYER, "delayMs": 0})
        page.evaluate(MOUNT_JS)
        page.locator("button.cf-side__retry").nth(0).click()
        page.wait_for_function("() => document.querySelector('.cf-side')?.getAttribute('data-mc-state') !== 'error'")
        page.wait_for_timeout(80)
        d = page.evaluate(AFTER_JS)
        page.screenshot(path=str(HERE / "mobile-retry-success-focus.png"))
        res["mobile-retry-success"] = d
        if not d["sameAside"] or not d["sameLives"]:
            fails.append("mobile retry: aside/live 被重建")
        if not (d["focus"]["isToggle"] and d["focus"]["expanded"] == "false"):
            fails.append(f"mobile retry: 焦点 {d['focus']}")
        if "查看订单详情" not in d["links"]:
            fails.append(f"mobile retry: 链接 {d['links']}")
        ctx.close()

        # retryLock：进行中第二次点击不发请求
        ctx = br.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate(STUB_FETCH, {"buyer": BUYER, "delayMs": 350})
        page.evaluate(MOUNT_JS)
        page.evaluate(
            """() => {
              const btns = [...document.querySelectorAll('button.cf-side__retry')];
              btns[1].click();
              btns[1].click();
            }"""
        )
        page.wait_for_timeout(700)
        n = page.evaluate("() => window.__fetch_n")
        res["retry-lock"] = {"fetch_n": n, "lock": page.evaluate("() => window.CF045.lock()")}
        if n != 1:
            fails.append(f"retryLock: fetch_n={n} 期望 1")
        ctx.close()
        br.close()

    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"fails": fails, "keys": list(res)}, ensure_ascii=False, indent=2))
    if fails:
        raise SystemExit(1)
    print("OK audit layout+focus")


if __name__ == "__main__":
    main()
