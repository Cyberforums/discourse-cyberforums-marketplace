#!/usr/bin/env python3
"""0.4.5 失败态点区 / 显隐 / 焦点环。读 harness.html（由 check.mjs 生成）。"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
HTML = HERE / "harness.html"
OUT = HERE / "layout-results.json"
SHOT = HERE


def vis_js():
    return """() => {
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
          display: cs.display, shadow: cs.boxShadow, clip: cs.clipPath,
          color: cs.color
        };
      };
      const aside = document.querySelector('.cf-side');
      const retries = [...aside.querySelectorAll('.cf-side__retry')].map(box);
      const lives = [...aside.querySelectorAll('.cf-side__live')].map((el) => ({
        part: el.getAttribute('data-mc-part'), text: el.textContent, tone: el.getAttribute('data-mc-tone'),
        ...box(el)
      }));
      return {
        state: aside.getAttribute('data-mc-state'),
        label: aside.getAttribute('aria-label'),
        toggle: box(aside.querySelector('.cf-side__toggle')),
        barTitle: box(aside.querySelector('.cf-side__bar-title')),
        noticeTitle: box(aside.querySelector('.cf-side__notice-title')),
        retries, lives,
        barDisplay: getComputedStyle(aside.querySelector('.cf-side__bar')).display,
        bodyDisplay: getComputedStyle(aside.querySelector('.cf-side__body')).display,
      };
    }"""


def main():
    if not HTML.exists():
        print("missing harness.html", file=sys.stderr)
        sys.exit(1)
    url = HTML.as_uri()
    res = {}
    fails = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        cases = [
            ("desktop-error", {"width": 1440, "height": 900}),
            ("mobile-error", {"width": 390, "height": 844}),
        ]
        for name, vp in cases:
            ctx = br.new_context(viewport=vp, color_scheme="light")
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(150)
            d = page.evaluate(vis_js())
            vis_retries = [r for r in d["retries"] if r and r["vis"]]
            d["visibleRetryCount"] = len(vis_retries)
            d["retryMin"] = min((min(r["w"], r["h"]) for r in vis_retries), default=0)
            page.screenshot(path=str(SHOT / f"{name}.png"))
            if vis_retries:
                page.focus(".cf-side__retry")
                page.keyboard.press("Tab")  # may leave; re-focus
                page.focus("button.cf-side__retry")
                page.wait_for_timeout(80)
                d["retryFocus"] = page.evaluate(
                    """() => {
                      const el = document.activeElement;
                      const cs = getComputedStyle(el);
                      return { cls: el.className, shadow: cs.boxShadow, outline: cs.outline };
                    }"""
                )
                page.screenshot(path=str(SHOT / f"{name}-focus.png"))
            res[name] = d
            if d["toggle"] and d["toggle"]["vis"]:
                fails.append(f"{name}: toggle 失败态仍可见")
            if len(vis_retries) != 1:
                fails.append(f"{name}: 可见重试数 {len(vis_retries)} 期望 1")
            if vis_retries and min(vis_retries[0]["w"], vis_retries[0]["h"]) < 44:
                fails.append(f"{name}: 重试点区 {vis_retries[0]['w']}x{vis_retries[0]['h']} < 44")
            if name.startswith("desktop") and d["barDisplay"] != "none":
                fails.append(f"{name}: 桌面摘要条应 none，实际 {d['barDisplay']}")
            if name.startswith("mobile") and d["barDisplay"] == "none":
                fails.append(f"{name}: 手机摘要条应显示")
            if name.startswith("mobile") and d["bodyDisplay"] != "none":
                fails.append(f"{name}: 手机失败态正文应 none")
            ctx.close()

        # success clip: rewrite state via evaluate then measure
        ctx = br.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate(
            """() => {
              const a = document.querySelector('.cf-side');
              a.removeAttribute('data-mc-state');
              a.setAttribute('aria-label', '订单当前态');
              const lab = a.querySelector('.cf-side__bar-label');
              if (lab) lab.textContent = '订单当前态';
              a.querySelectorAll('.cf-side__live').forEach((el) => {
                el.textContent = '订单信息已更新。';
                el.removeAttribute('data-mc-tone');
              });
            }"""
        )
        page.wait_for_timeout(80)
        d = page.evaluate(vis_js())
        vis_retries = [r for r in d["retries"] if r and r["vis"]]
        vis_lives = [x for x in d["lives"] if x["vis"] and x["w"] > 2 and x["h"] > 2]
        d["visibleRetryCount"] = len(vis_retries)
        d["visibleLiveCount"] = len(vis_lives)
        page.screenshot(path=str(SHOT / "desktop-success-clip.png"))
        res["desktop-success-clip"] = d
        if vis_retries:
            fails.append("success: 重试仍可见")
        if d["barTitle"] and d["barTitle"]["vis"]:
            fails.append("success: 失败标题仍可见")
        # 桌面 bar display:none → toggle 不可见是对的；播报区应 clip 到几乎看不见
        if vis_lives:
            fails.append(f"success: live 未 clip，可见 {vis_lives}")
        ctx.close()

        # 手机成功态：摘要条是按钮，测 toggle 焦点环（审计「两处焦点」的另一处）
        ctx = br.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate(
            """() => {
              const a = document.querySelector('.cf-side');
              a.setAttribute('data-mc-state', 'none');
              a.setAttribute('aria-label', '订单当前态');
              const lab = a.querySelector('.cf-side__bar-label');
              if (lab) lab.textContent = '订单当前态';
              const sum = a.querySelector('.cf-side__bar-sum');
              if (sum) sum.textContent = '还没有关联订单';
            }"""
        )
        page.wait_for_timeout(80)
        page.focus(".cf-side__toggle")
        page.wait_for_timeout(80)
        d = page.evaluate(vis_js())
        d["toggleFocus"] = page.evaluate(
            """() => {
              const el = document.activeElement;
              const cs = getComputedStyle(el);
              return { cls: el.className, shadow: cs.boxShadow, expanded: el.getAttribute('aria-expanded') };
            }"""
        )
        page.screenshot(path=str(SHOT / "mobile-none-toggle-focus.png"))
        res["mobile-none-toggle-focus"] = d
        if not (d["toggle"] and d["toggle"]["vis"]):
            fails.append("mobile none: toggle 应可见")
        if vis_retries := [r for r in d["retries"] if r and r["vis"]]:
            fails.append("mobile none: 重试不应可见")
        shadow = (d.get("toggleFocus") or {}).get("shadow") or ""
        if "0px 0px 0px 2px" not in shadow:
            fails.append(f"mobile none: toggle 焦点环 {shadow}")
        ctx.close()

        # 暗色失败态（桌面 + 手机）：夹具走 tokens [data-theme=dark]
        for name, vp in [("desktop-error-dark", {"width": 1440, "height": 900}), ("mobile-error-dark", {"width": 390, "height": 844})]:
            ctx = br.new_context(viewport=vp, color_scheme="dark")
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded")
            page.evaluate("document.documentElement.setAttribute('data-theme','dark')")
            page.wait_for_timeout(80)
            page.screenshot(path=str(SHOT / f"{name}.png"))
            ctx.close()
        br.close()

    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"fails": fails, "keys": list(res)}, ensure_ascii=False, indent=2))
    if fails:
        sys.exit(1)
    print("OK layout")


if __name__ == "__main__":
    main()
