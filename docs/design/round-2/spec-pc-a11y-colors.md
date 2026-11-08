# 评论挂件 AA 色值与焦点环（cf-design · round-2 · 2026-10-30）

**来源**：cf-audit 审计 forum-embed `cf/audit-pc-widget-topic` **`56df18b`**（`docs/design-audit/pc-widget-on-topic/FIXES.md`），wpcy / sharecms 两站都是 82 分，没到 85。P1 第 1–5 条全部归 product-comments 挂件。
**现状基线**：product-comments `a65a367` `static/widget.css`（变量名和旧值从这里读）。开关版 `4284e64`（`cf/fe-pc-form-only`，含 `data-pc-theme`）里写死的同值也要一起改。
**范围**：只调已有的 `--pc-*` 变量回退值和已有属性，不加组件，不加新变量。**本稿不改 product-comments 代码**，由 cf-frontend 按文末清单实现。
**原则**：值往对比度高的方向调（亮色变深、暗色变亮），色相不变，整体观感不变。`--pc-line` 不改，它只用于装饰性分隔线，WCAG 1.4.11 不要求分隔线 ≥3:1；输入框边框改成单独的属性值。

## 1. 色值表（脚本实算）

下表由 [`pc_a11y_colors.py`](pc_a11y_colors.py) 生成，没有估算。复算：`python3 pc_a11y_colors.py`；校验：`python3 pc_a11y_colors.py --check`，任何一项不过就退出 1。文字 ≥4.5，边框和焦点环 ≥3。表中的背景都是 widget.css 里这些文字实际会出现的底色：

- paper：面板底、输入框外侧
- tile：面板头、登录条、头像预览
- hover
- empty：`.pc-empty`
- reply：`.pc-reply-ctx`
- banner：`.pc-banner`

前三种是变量本身；后三种是 widget.css 里的 `color-mix` 结果，同样按 srgb 实算。

| 主题 | 项 | 旧值 | 新值 | 要求 | 旧对比度 | 新对比度 | 判定 |
|---|---|---|---|---|---|---|---|
| 亮 | `--pc-muted`（文字） | `#7a756f` | `#625e59` | ≥4.5 | paper 4.56；tile 4.34；hover 4.16；empty 4.23；reply 4.22；banner 3.92 | paper 6.43；tile 6.11；hover 5.86；empty 5.97；reply 5.95；banner 5.53 | 过 |
| 亮 | `--pc-faint`（文字） | `#b0aaa3` | `#6e6a65` | ≥4.5 | paper 2.30；tile 2.19；hover 2.10；empty 2.13；reply 2.13；banner 1.98 | paper 5.37；tile 5.10；hover 4.89；empty 4.98；reply 4.97；banner 4.62 | 过 |
| 亮 | 输入框边框 `color-mix(ink 50%, field)` | `#eeebe7` | `#8c8c8b` | ≥3 | paper 1.19；tile 1.13；field 1.19 | paper 3.37；tile 3.20；field 3.37 | 过 |
| 亮 | `--pc-focus`（焦点环） | `#d6cfc6` | `#356aea` | ≥3 | paper 1.54；tile 1.47；field 1.54 | paper 4.77；tile 4.53；field 4.77 | 过 |
| 亮 | 面板标题 `.pc-panel-brand strong` → `var(--pc-ink)` | `#000000（宿主透入）` | `#1a1917` | ≥4.5 | tile 19.96 | tile 16.70 | 过 |
| 亮 | 发表按钮底（不改） | `#356aea` | `#356aea` | ≥4.5 | 白字 4.77 | 白字 4.77 | 过 |
| 亮 | 发表按钮悬停 `mix(mark 88%, #000)`（不改） | `#2f5dce` | `#2f5dce` | ≥4.5 | 白字 5.87 | 白字 5.87 | 过 |
| 暗 | `--pc-muted`（文字） | `#9c948a` | `#ada59b` | ≥4.5 | paper 5.96；tile 5.45；hover 4.94；empty 5.26；reply 4.94；banner 4.88 | paper 7.34；tile 6.71；hover 6.08；empty 6.47；reply 6.07；banner 6.00 | 过 |
| 暗 | `--pc-faint`（文字） | `#6e6861` | `#969088` | ≥4.5 | paper 3.24；tile 2.97；hover 2.69；empty 2.86；reply 2.68；banner 2.65 | paper 5.64；tile 5.16；hover 4.68；empty 4.98；reply 4.67；banner 4.62 | 过 |
| 暗 | 输入框边框 `color-mix(ink 50%, field)` | `#322c28` | `#88827c` | ≥3 | paper 1.30；tile 1.19；field 1.19 | paper 4.70；tile 4.30；field 4.30 | 过 |
| 暗 | `--pc-focus`（焦点环） | `#5a4e44` | `#6b8ef5` | ≥3 | paper 2.22；tile 2.03；field 2.03 | paper 5.79；tile 5.29；field 5.29 | 过 |
| 暗 | 面板标题 `.pc-panel-brand strong` → `var(--pc-ink)` | `#000000（宿主透入）` | `#ece6dc` | ≥4.5 | tile 1.29 | tile 13.15 | 过 |
| 暗 | 发表按钮底 `mix(mark 78%, #000)` | `#6b8ef5` | `#536fbf` | ≥4.5 | 白字 3.08 | 白字 4.78 | 过 |
| 暗 | 发表按钮悬停 `mix(mark 66%, #000)` | `#5e7dd8` | `#475ea2` | ≥4.5 | 白字 3.89 | 白字 6.19 | 过 |
| 暗 | `.pc-status[data-kind=err]`（负责人 10-30 已定） | `#9a3412` | `#fb923c` | ≥4.5 | paper 2.44；tile 2.23；hover 2.02；empty 2.15；reply 2.02；banner 2.00 | paper 7.89；tile 7.21；hover 6.53；empty 6.96；reply 6.53；banner 6.45 | 过 |
| 暗 | `.pc-count-warn`（负责人 10-30 已定） | `#92400e` | `#fbbf24` | ≥4.5 | paper 2.52；tile 2.30；hover 2.09；empty 2.22；reply 2.08；banner 2.06 | paper 10.69；tile 9.78；hover 8.86；empty 9.43；reply 8.85；banner 8.75 | 过 |
| 暗 | `.pc-count-over`（负责人 10-30 已定） | `#9a3412` | `#fbbf24` | ≥4.5 | paper 2.44；tile 2.23；hover 2.02；empty 2.15；reply 2.02；banner 2.00 | paper 10.69；tile 9.78；hover 8.86；empty 9.43；reply 8.85；banner 8.75 | 过 |

背景：亮 paper `#ffffff`、tile `#faf9f7`、hover `#f6f4f1`、empty `#f8f6f4`、reply `#f6f6f6`、banner `#eaeef6`；暗 paper `#1a1714`、tile `#241f1b`、hover `#2c2722`、empty `#27221e`、reply `#2c2723`、banner `#2a282c`

说明：
- 面板标题那一行的旧值 `#000` 是审计实测的宿主 `strong{color}` 透入值。暗色 1.29 不过；亮色本来就过，改成 `var(--pc-ink)` 后亮暗都由挂件自己控制。
- 层级保持：两套主题下 muted 都比 faint 对比更高，muted 管次要文字，faint 管最弱一级文字（时间、字数、提示、placeholder），两者都 ≥4.5。审计建议「faint 只作装饰」；现在 faint 已经达到文字级别，不需要改用法。
- 亮色发表按钮现值已过（白字 4.77），不改。暗色的问题出在白字压在亮蓝 `#6b8ef5` 上，这次只把暗色下的按钮底调深。`--pc-mark` 本身不改，因为它在暗色下还用作链接 / 状态文字，现值对 paper 5.79、对 tile 5.29。
- **暗色报错 / 超字数色（负责人 10-30 已定）**：不在审计 P1 里，同属 AA 不过。暗色下 `.pc-status[data-kind=err]` `#9a3412` 和 `.pc-count-warn` `#92400e` 对暗色各底只有 2.2–2.5，定为 `#fb923c` / `#fbbf24`（同为橙 / 琥珀色相）。暗色 `.pc-count-over`（原 `#9a3412`）同定为 **`#fbbf24`**（负责人 10-30 已定，与 warn 同色，靠字重 / 文案区分超限）。三项对六种暗色底的对比度见表，都已纳入 `pc_a11y_colors.py --check`。
  - 待新团队复议：暗色下 `.pc-count-warn` 与 `.pc-count-over` 同为 #fbbf24，视觉上无法区分；本轮按负责人决定不改值（第 10 条定稿不动）。
- 未改、仅记录：`--pc-mark` 作为文字在亮色 paper 上 4.77、tile 上 4.53，达标；在 hover / banner 底上是 4.35 / 4.10，目前没有发现 mark 色文字落在这两种底上（`.pc-more-earlier:hover` 的底是 `mix(mark 5%, transparent)` 叠在 paper 上）。如果以后出现，需要复核。

## 2. 焦点环写法

- 所有可聚焦控件（`.pc-close`、`.pc-launcher`、`.pc-reply-btn`、`.pc-session-sync`、发表按钮、`a.pc-name`、`.pc-av-link`、`.pc-cooked img.pc-zoomable`、输入框，以及 **`.pc-more-earlier`、`.pc-reply-cancel`、登录链接 `.pc-session-login a`**（这三项负责人 10-30 已定纳入「一律」范围））都用同一写法：

```css
:focus-visible {
  outline: 2px solid var(--pc-focus);   /* 亮 #356aea / 暗 #6b8ef5，对 paper/tile/field ≥4.5 */
  outline-offset: 2px;
}
```

- **输入框**：删掉 `.pc-form input:focus, .pc-form textarea:focus { outline: none; … }` 里的 `outline: none`，同时删掉 12% 透明光晕（`box-shadow`）。聚焦时边框改为 `border-color: var(--pc-focus)`，再加上面的 2px 实色外框。文本输入框在浏览器里聚焦时总会命中 `:focus-visible`，所以键盘和鼠标聚焦都能看到外框。宿主的 `input:focus { outline }` 会被挂件这套写法替代，不会再出现被盖成 none 的情况。
- 按钮类原来的 `outline: 2px solid color-mix(in srgb, var(--pc-mark) 70%, transparent)` 改为实色 `var(--pc-focus)`，因为半透明会让对比度随底色漂移。
- `:focus:not(:focus-visible)` 不画外框，鼠标点按钮时不出现框。只有 `.pc-lb-close` 已经这样写了，其余保持浏览器默认即可。
- 粗细 2px、偏移 2px。外框落在外侧底上，所以对比度按 paper / tile / field 计算（见表）。

## 3. `.pc-status` 读屏

- 标记改为 `<p class="pc-status" role="status" aria-live="polite" aria-atomic="true"></p>`。
- **常驻**：挂件初始化时建一次，此后 `renderBody` 不能重建它（现状 `renderBody` 会替换 `.pc-status`，代码注释 1435/1475 行也写了要 re-query）。可以把它放到重绘区域之外，也可以在重绘时把同一个节点放回原位。只改 `textContent` 和 `data-kind`。
- **不用 `hidden`，也不用 `display:none`**：从隐藏切到可见再写字，部分读屏不播报。
- **空时视觉隐藏（负责人 10-30 已定）**：节点常驻，空的时候用 clip 写法隐藏，不占 grid 的行和 gap，布局与 `a65a367` 一致；有内容时恢复普通流：

```css
.pc-status:empty {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: 0;
  padding: 0;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
```
- 「已发表。」「请填写昵称。」这类文字写进去就会以 polite 方式播报。表单校验错误另外把焦点移到第一个出错的字段（`aria-invalid="true"`），这是建议，不阻塞。
- 记录（P2，不处理）：`.pc-count` 现在带 `aria-live="polite"`，每输入一个字都会播报字数，噪音大。建议以后只在接近上限（warn / over）时播报。

## 4. 暗色标题与发表按钮（审计 P1-5）

- `.pc-panel-brand strong { color: var(--pc-ink); }`：显式写颜色，宿主的 `strong{color}` 不再透进来。auto 模式和 `data-pc-theme` 两种情况都适用。
- 暗色发表按钮：`background: color-mix(in srgb, var(--pc-mark) 78%, #000)`，悬停 66%，白字分别是 4.78 / 6.19。亮色不变。选择器沿用暗色变量块的那几组，并在 4284e64 上加 `.pc-shell[data-pc-theme="dark"]`：

```css
/* 与暗色变量块相同的条件：宿主暗色类 / data-theme、prefers-color-scheme: dark（html 无主题标记时）、data-pc-theme="dark" */
html[data-theme="dark"] .pc-shell:not([data-pc-theme]) .pc-form button[type="submit"], /* …其余宿主暗色选择器同变量块… */
.pc-shell[data-pc-theme="dark"] .pc-form button[type="submit"] {
  background: color-mix(in srgb, var(--pc-mark) 78%, #000);
}
/* :hover:not(:disabled) 同组选择器 → 66% */
```

## 5. 给 cf-frontend 的实现清单（product-comments，基于 `cf/fe-pc-form-only` `4284e64`）

1. `.pc-shell` 亮色回退：`--pc-muted: var(--muted, #625e59)`、`--pc-faint: var(--faint, #6e6a65)`、`--pc-focus: var(--focus, #356aea)`。
2. 两个暗色变量块（宿主暗色选择器块、`@media (prefers-color-scheme: dark)` 块）：`--pc-muted: var(--muted, #ada59b)`、`--pc-faint: var(--faint, #969088)`、`--pc-focus: var(--focus, #6b8ef5)`。
3. `.pc-shell[data-pc-theme="light"]` / `[data-pc-theme="dark"]` 两个写死块里的同名三项，改成与 1、2 相同的值。
4. `.pc-form input, .pc-form textarea`：`border: 1px solid color-mix(in srgb, var(--pc-ink) 50%, var(--pc-field))`。
5. 输入框聚焦按 §2：删除 `outline: none` 和光晕，加 `border-color: var(--pc-focus)`，再加 `:focus-visible` 的 2px / 2px 外框。
6. 第 834–840 行那组按钮的 `:focus-visible` 外框改用 `var(--pc-focus)` 实色；`a.pc-name`、`.pc-av-link`、`.pc-cooked img.pc-zoomable`，以及 `.pc-more-earlier`、`.pc-reply-cancel`、`.pc-session-login a`（负责人 10-30 已定）也统一用 `var(--pc-focus)`。
7. `.pc-panel-brand strong` 加 `color: var(--pc-ink)`。
8. 暗色发表按钮底和悬停按 §4。
9. `widget.js`：`.pc-status` 按 §3 改（role/live/atomic，常驻，不用 hidden / display:none）；`widget.css` 加 §3 的 `.pc-status:empty` 视觉隐藏（负责人 10-30 已定）。
10. （负责人 10-30 已定）暗色 `.pc-status[data-kind="err"]` → `#fb923c`、`.pc-count-warn` → `#fbbf24`、`.pc-count-over` → `#fbbf24`（后者负责人 10-30 已定），选择器沿用现有暗色 `.pc-status[data-kind="ok"]` 那组。
    - 待新团队复议：暗色下 `.pc-count-warn` 与 `.pc-count-over` 同为 #fbbf24，视觉上无法区分；本轮按负责人决定不改值（第 10 条定稿不动）。
11. **宿主变量**：回退值只在宿主没提供 `--muted / --faint / --focus / --ink / --mark` 时生效。实现前查 CocoBook 主题和 WP 插件有没有设这些变量，把实际值附在 PR 里。设了的话，用 `pc_a11y_colors.py` 同法复算。**宿主若设了不达标的 `--muted` / `--faint` / `--focus`，在 PR 里列出（宿主、变量、值、对比度），由负责人另排宿主修改，挂件不迁就**（不为个别宿主改回退值，也不在挂件里覆盖宿主值）。
    - **负责人 10-30 已定**（采纳 cf-audit 提议）：设了 `data-pc-theme="light|dark"` 时，宿主 `--muted` / `--faint` / `--focus` 一律不读，和 `--ink` / `--paper` 同处理，固定用本表新值（即 `.pc-shell[data-pc-theme=…]` 块写死全部 `--pc-*`，见清单第 3 条）。宿主变量只在 auto / 未设 `data-pc-theme` 时生效。
12. **截图对比**：这次是**有意改色**。逐像素比对只要求**布局不变**（盒子位置和尺寸一致），颜色差异是预期的。**cocobook、WP 文章评论、forum（wpcy / sharecms 话题页）三处**都要拍改前 / 改后对比：桌面 / 移动 × 亮 / 暗，另加一张输入框聚焦态、一张「已发表。」状态。
13. ASSET_V 由负责人按发版流程升，cf-frontend 不部署。合入后请 cf-audit 用 `fixture-run.js` 重跑两站。

## 6. 预览

[`pc-a11y-preview.html`](pc-a11y-preview.html)（样式在 `pc-a11y-preview.css`，只为对照用，不进挂件）：亮旧 / 亮新 / 暗旧 / 暗新四块并排，每块都有面板头、导语、登录条、空态、表单（含聚焦态输入框）、提示和状态。截图 `screenshots/PC-a11y-old-new.png`。
