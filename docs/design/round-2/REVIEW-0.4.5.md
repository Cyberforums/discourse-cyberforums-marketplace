# 0.4.5 设计复审（cf-design · 2026-11-02）

复审：cf-design（只写 `docs/design/`，不改插件、不写 hk、不部署、不合 main）  
规范基线：`cf/design-round2` **`c2f87a8`** `spec-s15-s18.md`「失败态（读屏与文案）」；HEAD **`6703705`** 只补卡/列表失败句与「商家后台可以写 Woo」，侧栏失败结构、播报、点区、买家链接与 `c2f87a8` 相同。  
实现：`cf/fe-batch1` **`96f9e2a`**（`cyberforums-commerce-pm-sidebar.js` / `.scss` / `plugin.rb` **0.4.5**）+ **`d1056c6`**（`docs/fe/s16-error-20261102/`）。  
审计：`cf/audit-045` **`8a11320`** 94/100。上轮 0.4.4 复审 `9eb4bc6` 90/100，P2×6。

## 结论：通过。P2-1～4 与买家链接按 `c2f87a8` 完成；审计 94/100 采纳。无新 P0/P1。

| 项 | 裁定 |
|---|---|
| P2-1 失败态摘要条 | **关**。toggle 常驻，失败时 CSS `display:none`，无 `disabled`。`role=status` 在两个 `.cf-side__live`。 |
| P2-2 重试播报 | **关**。不重建 `aside` / live；只改 `textContent` 和 `.cf-side__content`。 |
| P2-3 重试点区 | **关**。`min-block-size` / `min-inline-size: var(--cf-hit-touch)`。审计夹具桌面 44×44、手机 50×44。 |
| P2-4 文案 | **关**。失败统一「订单信息读取失败。」；`aria-label`「订单信息」；买家成功态链接「查看订单详情」；商家保留「在 Woo 后台查看」。 |
| 两处焦点断点 | **关**。桌面：内容第一个 `h2.cf-side__title`（「当前订单」，`tabindex=-1`）。<68rem：`.cf-side__toggle`，`aria-expanded=false`。 |
| 标题层级 | **关**。失败节标题是 `h2`，源码无 `h3`（旧「`renderError` 还是 h3」作废）。 |
| P2-5 / P2-6 | **仍只记录**（规范已写）。长 PM cloak 判 shop_pm、暗色展开 / 手机普通 PM 对照，等 Discourse VM。 |
| 暗色 `.pc-count-warn` / `.pc-count-over` 同色 | **不在 0.4.5 范围**。`6703705` 已标复议；用户「后面再说」。 |

相对 0.4.4 的分差来自 P2-1～4，不是新屏。tokens 未改。

## 逐条对照 `c2f87a8`

### 结构

规范：「失败态不渲染 / 不显示 `.cf-side__toggle`」且「显隐只靠 `data-mc-state`，JS 不增删节点」。  
0.4.5 选 **节点常驻 + CSS `display:none`**，与后一句一致；窄屏重试成功要把焦点交回 toggle，节点必须在 DOM。

**本复审裁定**：这是规范允许的实现。`spec-s15-s18.md` 已改写成此口径。视觉 / 读屏结果：失败态看不到、点不到 toggle，无 `disabled`。

外壳：摘要条标题 + 两个 live + 两个重试按钮常驻；失败节 `h2.cf-side__notice-title`「订单信息」。本切片 `node docs/fe/s16-error-20261102/check.mjs` **48 PASS**（含「失败态无 h3」「toggle 无 disabled」）。

### 播报

| 时刻 | 规范 | 源码 `MSG` |
|---|---|---|
| 首次失败 | 订单信息读取失败。 | `fail` |
| 点重试 | 正在重新读取订单信息… | `retrying`；不 `disabled`；`retryLock` 忽略连点 |
| 仍失败 | 订单信息读取失败。 | `fail` + `danger` |
| 重试成功 | 订单信息已更新。 | `updated`；先写 live，再去掉 `data-mc-state="error"` |

同一时刻一个 live 可见：≥68rem `side-status`，<68rem 失败态 `bar-status`（body `display:none`）。非失败态 live 用 `clip-path: inset(50%)`，不用 `hidden` / `display:none`。审计夹具 `sameAside=true` `sameLives=true`；`retryLock` `fetch_n=1`。

### 文案

买家可见无「Woo」：失败句、`aria-label`、按钮、买家链接。商家后台指向保留「在 Woo 后台查看」。`6703705` 文案表里订单卡 / 列表 / 商品卡失败句不在本批侧栏代码范围，不卡 0.4.5。

### 点区与焦点环

视觉仍是 `cf-textbtn--link`，无实心大钮。焦点环 `--cf-shadow-focus`。审计桌面重试环 `0px 0px 0px 2px rgb(43, 88, 196)`。

## 实现备注（不卡过）

1. **`load()` 重试成功后 `requestAnimationFrame` 再 `upsertPanel` 一次**（第二次不带 `opts.retry`，不重跑 `focusAfterRetrySuccess`）。会再写 `.cf-side__content` 的 `innerHTML`。审计夹具等 80ms 后桌面焦点仍在带 `tabindex=-1` 的当前 `h2`。若日后 Discourse VM 丢焦点，由 cf-frontend 去掉第二次 upsert 或跳过相同 `innerHTML`。本复审不因此打回。
2. **失败态 click 守卫**：toggle 失败时 `display:none`，JS 仍判断 `data-mc-state==="error"` 直接 return，双保险。
3. **上轮遗留（不变）**：历史订单卡套卡；侧栏小标题 letter-spacing。不在 P2-1～4。

## 证据（本切片只读）

| 源 | 路径 / SHA |
|---|---|
| 规范 | `cf/design-round2` `c2f87a8`；本分支父 `6703705` |
| 插件 | `cf/fe-batch1` `96f9e2a` + `d1056c6`，worktree `~/Projects/cf-fe-batch1-wt` |
| 审计 | `cf/audit-045` `8a11320` `docs/design-audit/round-2/FIXES.md` §0.4.5 + `s16-045-20261102/measure.json` |
| 本机契约 | `node docs/fe/s16-error-20261102/check.mjs` → 48 PASS（2026-11-02） |

没测：Discourse VM 真 PM、hk 线上 0.4.5（未部署）、cloak 长串、axe 重跑。上 hk 仍等本页回复框之后，由负责人部署。

## 给负责人

- 0.4.5 **设计过**。合 main / 部署仍按原顺序：本页回复框 → 用户已批的 hk 插件（现为 0.4.5，不再是 0.4.4）。
- 不改 tokens、不 bump ASSET_V、不开 `reply_enabled`。
