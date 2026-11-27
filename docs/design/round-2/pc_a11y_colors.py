#!/usr/bin/env python3
"""评论挂件（product-comments）AA 色值实算（cf-design round-2，审计 forum-embed 56df18b P1）。
旧值取自 product-comments a65a367 static/widget.css 的 --pc-* 回退值（亮 / 暗）。
背景按 widget.css 里文字实际出现的底色列出，color-mix 按 srgb 线性插值（与浏览器 color-mix(in srgb) 一致，四舍五入到 8 位）。
用法：python3 pc_a11y_colors.py          打印 Markdown 表
      python3 pc_a11y_colors.py --check  有任何一项不过 AA 就退出 1
"""
import sys

def rgb(x):
    x = x.lstrip("#"); x = "".join(c * 2 for c in x) if len(x) == 3 else x
    return tuple(int(x[i:i + 2], 16) for i in (0, 2, 4))

def hexs(c): return "#%02x%02x%02x" % c

def mix(a, b, p):
    """color-mix(in srgb, a p%, b)"""
    a, b = rgb(a), rgb(b); return hexs(tuple(round(a[i] * p / 100 + b[i] * (1 - p / 100)) for i in range(3)))

def lum(c):
    out = []
    for v in rgb(c):
        v /= 255; out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]

def ratio(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

OLD = {
    "light": dict(ink="#1a1917", muted="#7a756f", faint="#b0aaa3", line="#eeebe7", paper="#ffffff", tile="#faf9f7",
                  field="#ffffff", hover="#f6f4f1", focus="#d6cfc6", mark="#356aea"),
    "dark": dict(ink="#ece6dc", muted="#9c948a", faint="#6e6861", line="#322c28", paper="#1a1714", tile="#241f1b",
                 field="#241f1b", hover="#2c2722", focus="#5a4e44", mark="#6b8ef5"),
}
# 新值：只改 muted / faint / focus 三个变量的回退值；--pc-line 不改（分隔线保持轻），输入框边框和按钮底改属性
NEW = {
    "light": dict(muted="#625e59", faint="#6e6a65", focus="#356aea"),
    "dark": dict(muted="#ada59b", faint="#969088", focus="#6b8ef5"),
}
FIELD_LINE_P = 50          # 输入框边框：color-mix(in srgb, var(--pc-ink) 50%, var(--pc-field))
BTN_DARK_P, BTN_DARK_HOVER_P = 78, 66   # 暗色发表按钮底：color-mix(in srgb, var(--pc-mark) 78%, #000)；悬停 66%
LIGHT_BTN_HOVER_P = 88     # 亮色悬停沿用现值 color-mix(mark 88%, #000)
STATUS_DARK = dict(err="#fb923c", warn="#fbbf24", over="#f2958b")   # 暗色下 .pc-status[data-kind=err] / .pc-count-warn / .pc-count-over（over 使用与 --cf-color-danger-fg-dark 一致的高对比暗色红，清晰区分于琥珀黄 warn）

def bgs(t):
    return {
        "paper": t["paper"], "tile": t["tile"], "hover": t["hover"],
        "empty": mix(t["tile"], t["line"], 80),      # .pc-empty
        "reply": mix(t["ink"], t["field"], 4),       # .pc-reply-ctx
        "banner": mix(t["mark"], t["tile"], 8),      # .pc-banner
    }

def rows():
    out, ok = [], True
    for th in ("light", "dark"):
        o = OLD[th]; n = dict(o, **NEW[th]); B = bgs(o)
        for var in ("muted", "faint"):
            old = {k: ratio(o[var], b) for k, b in B.items()}
            new = {k: ratio(n[var], b) for k, b in B.items()}
            good = min(new.values()) >= 4.5; ok &= good
            out.append((th, f"`--pc-{var}`（文字）", o[var], n[var], "≥4.5", old, new, good))
        # 输入框边框（非文字 ≥3）：对输入框自身底和外侧底
        nb = {"paper": o["paper"], "tile": o["tile"], "field": o["field"]}
        oldc = o["line"]; newc = mix(o["ink"], o["field"], FIELD_LINE_P)
        old = {k: ratio(oldc, b) for k, b in nb.items()}; new = {k: ratio(newc, b) for k, b in nb.items()}
        good = min(new.values()) >= 3; ok &= good
        out.append((th, f"输入框边框 `color-mix(ink {FIELD_LINE_P}%, field)`", oldc, newc, "≥3", old, new, good))
        # 焦点环（非文字 ≥3）：outline 落在外侧底上（offset 2px）
        old = {k: ratio(o["focus"], b) for k, b in nb.items()}; new = {k: ratio(n["focus"], b) for k, b in nb.items()}
        good = min(new.values()) >= 3; ok &= good
        out.append((th, "`--pc-focus`（焦点环）", o["focus"], n["focus"], "≥3", old, new, good))
        # 标题「讨论区」：显式 color: var(--pc-ink)，底是 tile（面板头）
        hb = {"tile": o["tile"]}
        oldt = "#000000"   # 审计实测：宿主 strong{color} 透入
        old = {k: ratio(oldt, b) for k, b in hb.items()}; new = {k: ratio(o["ink"], b) for k, b in hb.items()}
        good = min(new.values()) >= 4.5; ok &= good
        out.append((th, "面板标题 `.pc-panel-brand strong` → `var(--pc-ink)`", oldt + "（宿主透入）", o["ink"], "≥4.5", old, new, good))
        # 发表按钮：白字对按钮底
        if th == "light":
            pairs = [("发表按钮底（不改）", o["mark"], o["mark"]), (f"发表按钮悬停 `mix(mark {LIGHT_BTN_HOVER_P}%, #000)`（不改）", mix(o["mark"], "#000000", LIGHT_BTN_HOVER_P), mix(o["mark"], "#000000", LIGHT_BTN_HOVER_P))]
        else:
            pairs = [(f"发表按钮底 `mix(mark {BTN_DARK_P}%, #000)`", o["mark"], mix(o["mark"], "#000000", BTN_DARK_P)),
                     (f"发表按钮悬停 `mix(mark {BTN_DARK_HOVER_P}%, #000)`", mix(o["mark"], "#000000", 88), mix(o["mark"], "#000000", BTN_DARK_HOVER_P))]
        for name, oc, nc in pairs:
            old = {"白字": ratio("#ffffff", oc)}; new = {"白字": ratio("#ffffff", nc)}
            good = new["白字"] >= 4.5; ok &= good
            out.append((th, name, oc, nc, "≥4.5", old, new, good))
        if th == "dark":
            for k, cur in (("err", "#9a3412"), ("warn", "#92400e"), ("over", "#9a3412")):
                name = {"err": "`.pc-status[data-kind=err]`", "warn": "`.pc-count-warn`", "over": "`.pc-count-over`"}[k]
                old = {b: ratio(cur, c) for b, c in B.items()}; new = {b: ratio(STATUS_DARK[k], c) for b, c in B.items()}
                good = min(new.values()) >= 4.5; ok &= good
                out.append((th, name + "（负责人 10-30 已定）", cur, STATUS_DARK[k], "≥4.5", old, new, good))
    return out, ok

def fmt(d): return "；".join(f"{k} {v:.2f}" for k, v in d.items())

if __name__ == "__main__":
    out, ok = rows()
    if "--check" in sys.argv:
        for r in out:
            if not r[7]: print("FAIL", r[0], r[1], fmt(r[6]))
        print("全部达标" if ok else "存在不达标项"); sys.exit(0 if ok else 1)
    print("| 主题 | 项 | 旧值 | 新值 | 要求 | 旧对比度 | 新对比度 | 判定 |\n|---|---|---|---|---|---|---|---|")
    for th, name, oc, nc, req, old, new, good in out:
        print(f"| {'亮' if th == 'light' else '暗'} | {name} | `{oc}` | `{nc}` | {req} | {fmt(old)} | {fmt(new)} | {'过' if good else '**不过**'} |")
    B = {th: bgs(OLD[th]) for th in OLD}
    print("\n背景：" + "；".join(f"{'亮' if th == 'light' else '暗'} " + "、".join(f"{k} `{v}`" for k, v in b.items()) for th, b in B.items()))
