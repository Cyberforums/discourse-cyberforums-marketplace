# S16 失败态 0.4.5（cf-frontend · 2026-11-02）

- 依据：`cf/design-round2` `c2f87a8` / spec-s15-s18.md「失败态（读屏与文案）」+ `s15-s18-shop-pm.css`；审计 `9eb4bc6` P2-1~4。
- 代码：`cf/fe-batch1`（plugin `0.4.5`）。不部署 hk，不合 main。
- 本地：`node docs/fe/s16-error-20261102/check.mjs`；`python docs/fe/s16-error-20261102/layout.py`（pipx playwright）。

## 改了什么

| 项 | 0.4.4 | 0.4.5 |
|---|---|---|
| P2-1 摘要条 | disabled 按钮套 `role=status` | toggle 常驻、失败时 CSS `display:none`；条上是标题 + live + 独立「重试」 |
| P2-2 播报 | 重试整块换 aside | 两个常驻 `.cf-side__live`；只改 `textContent` 和 `.cf-side__content` |
| P2-3 点区 | 重试约 50×24 | `min-block-size` / `min-inline-size: var(--cf-hit-touch)` → ≥44×44 |
| P2-4 文案 | 「读取失败」vs「读取 Woo 订单失败。」 | 统一「订单信息读取失败。」 |
| 买家链接 | 「在 Woo 查看」 | 「查看订单详情」（商家「在 Woo 后台查看」保留） |

重试中写「正在重新读取订单信息…」，不 `disabled`；重复点击忽略。重试成功先写「订单信息已更新。」再去掉 `data-mc-state="error"`：桌面焦点到内容第一个 `h2`，<68rem 焦点到摘要条 toggle。

## 夹具截图（非 Discourse VM）

| 文件 | 内容 |
|---|---|
| `desktop-error.png` | ≥68rem：h2「订单信息」+ 失败字 + 重试 |
| `desktop-error-focus.png` | 重试 `:focus-visible` 2px 环 |
| `mobile-error.png` | <68rem 条：「订单信息　订单信息读取失败。　重试」，无箭头 |
| `mobile-error-focus.png` | 条上重试焦点环 |
| `desktop-error-dark.png` / `mobile-error-dark.png` | tokens `[data-theme=dark]` |
| `desktop-success-clip.png` | 非失败态 live clip、重试隐藏 |
| `mobile-none-toggle-focus.png` | 空态摘要条 toggle 焦点环 |

数字见 `layout-results.json`：桌面重试 44×44，手机 50×44；桌面/手机同一时刻只有一个 live 可见。

未做：Discourse VM 真 PM 截图（0.4.4 那套要 `wenpai` 隧道 `/t/8`）。上 hk 仍等本页回复框之后，由负责人部署。
