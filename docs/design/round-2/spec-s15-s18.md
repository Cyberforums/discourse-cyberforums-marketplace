# S15–S18 + P2 规范（cf-design · round-2 · 2026-10-30）

依据：审计 FIXES **`0c3b5be`**（`cf/audit-round2`，`docs/design-audit/round-2/FIXES.md`「登录态店铺 PM · `43a2ba5`」一节 + VM 附录）；插件现状 fe **`43a2ba5`**（0.4.3）。
Discourse 类名：按 **GitHub tag `v2026.10.0`（`05445c3`，`lib/version.rb` = 2026.10.0）** 源码只读核对。审计 VM 核心是 `a4a98d5a`，本稿没有逐文件对照，差异归「待真登录复核」。
参考实现：[`s15-s18-shop-pm.css`](s15-s18-shop-pm.css)（只引用 `--cf-*` token，前端照搬进插件 SCSS）。预览：[`s16-shop-pm.html`](s16-shop-pm.html)，截图 `screenshots/S16-*.png`。
S16「失败态（读屏与文案）」一节依据复审 FIXES **`9eb4bc6`**（`cf/audit-round2`，复审 `d3c1aa4` 的 P2 第 1–4 条）。0.4.5 实现 `96f9e2a`+`d1056c6` 已复审通过，见 [`REVIEW-0.4.5.md`](REVIEW-0.4.5.md)。
tokens：**本轮不改 `tokens.json`**，已有 token 够用；`tokens.css` 和插件 `cf-tokens.css` 不变。

作用域沿用 S14：`html.mc-commerce-pm`（插件 JS 按正文里有 `[data-mc-event]` / `[data-mc-card]` 设）；S16 侧栏网格**只**用 `html:has(#cyberforums-mc-commerce-aside)`（见 S16「网格生效条件」）。

---

## S15 三级灰字（P1）

**改法（一行）**：`cf-discourse-color-bridge.scss` 的 `:root` 里

```css
/* 删：--cf-color-text-tertiary: var(--primary-medium); */
--cf-color-text-tertiary: light-dark(var(--cf-color-text-tertiary-light), var(--cf-color-text-tertiary-dark));
```

分名变量 `--cf-color-text-tertiary-light`（`#6b655d`）/ `-dark`（`#a0978b`）在 `3a54b94` 的生成物里已有，不需要新增 token。业务 SCSS 里的 8 条规则继续写 `var(--cf-color-text-tertiary)`，不用逐条改。审计数出的 15 处实例都来自这 8 条规则。

### 逐处映射

| # | 选择器（插件 SCSS） | 位置 / 内容 | 实际背景（Discourse 变量） | 改用 token |
|---|---|---|---|---|
| 1 | `.cf-event` | 事件行正文 `.cf-event__text`（继承） | 帖底 `--secondary`；本人帖 `--tertiary-very-low`；版主帖 `--highlight-low` | `--cf-color-text-tertiary` → light-dark(tertiary-light, tertiary-dark) |
| 2 | `.cf-event`（`.cf-event__time` 继承） | 事件行时间 | 同上 | 同上 |
| 3 | `.cf-event__sep` | 事件行分隔点（`aria-hidden`） | 同上 | 同上 |
| 4 | `.cf-card__meta` | 卡片头右侧：店名 / 「10-30 19:12 下单」 | 卡底 `--cf-color-card-bg` = `--secondary` | 同上 |
| 5 | `.cf-side__time` | 侧栏事件时间线的时间列 | 侧栏底 `--cf-color-bg-subtle` = `--primary-very-low` | 同上 |
| 6 | `.cf-side__na` | 侧栏「—」占位 | 同上 | 同上 |
| 7 | `.cf-order-row__date` | 侧栏历史订单日期 | 订单行底 `--cf-color-card-bg` = `--secondary` | 同上 |
| 8 | `.cf-thumb` / `.cf-thumb--missing` | 缩略图占位图标 / 「无图」字 | `--cf-color-bg-muted` = `--primary-low` | 同上 |

### 对比度（文字 ≥4.5；背景取 VM 拉下的 color_definitions：light-default / Dark #13）

| 背景 | 亮色底值 | 改前 `--primary-medium` `#919191` | **改后 `#6b655d`** | 暗色底值 | 改前 `#909090` | **改后 `#a0978b`** |
|---|---|---|---|---|---|---|
| 帖底 / 卡底 `--secondary` | `#ffffff` | 3.15 ✗ | **5.76** | `#222222` | 4.98 | **5.53** |
| 侧栏底 `--primary-very-low` | `#f8f8f8` | 2.97 ✗ | **5.43** | `#282828` | 4.62 | **5.12** |
| 缩略图底 `--primary-low` | `#e9e9e9` | 2.60 ✗ | **4.75** | `#313131` | 4.07 ✗ | **4.52** |
| 本人帖 `--tertiary-very-low` | `#e0f5ff` | 2.80 ✗ | **5.12** | `#022736` | 4.89 | **5.42** |
| 版主帖 `--highlight-low` | `#ffffca` | 3.06 ✗ | **5.60** | `#22170b` | 5.50 | **6.10** |
| 选中 `--d-selected` | `#d1f0ff` | 2.64 ✗ | **4.83** | `#052e3d` | 4.49 ✗ | **4.98** |

全部 ≥4.5。暗色缩略图底 4.52 余量最小（只影响「无图」占位字），留意。
用户自选暗色配色抽算（暗档 `#a0978b`）：Solarized Dark `#002b36` 5.21、Dracula `#282a36` 4.95 / 卡面 `#2d303e` 4.55，均过。WCAG Light / WCAG Dark 没有拿到配色值，**未实测**。
`light-dark()` 随 bridge 已有的 `color-scheme: var(--scheme-type, light)` 走，Dark #13 不加 `data-theme` 也落暗档（同 S13b）。

---

## S16 侧栏右栏 + 窄屏折叠（P1）

### 布局

| 视口 | `.container.posts` 网格（只在侧栏真挂上时改） | 侧栏形态 |
|---|---|---|
| **≥68rem** | `grid-template-areas: "posts side" "posts timeline"`；列 `minmax(0, 1fr) var(--cf-size-commerce-side)`（20rem）；行 `auto 1fr`；`column-gap: var(--cf-space-6)` | **右栏**完整侧栏；核心时间轴（楼层位置 `1 / N`）在侧栏**下方**，保持核心 sticky |
| 57.8125rem–68rem（核心 925 宽时间轴阈值） | `"side timeline" "posts timeline"` | 正文列上方一条**摘要条**，默认收起；时间轴照旧在右 |
| <57.8125rem（含手机） | `"side" "posts"` | 正文上方一条摘要条，默认收起；**首屏先给正文**（条高 = `--cf-hit-touch`） |

- **网格生效条件（负责人 10-30 定，对齐 `cf/fe-batch1` `601a349`）**：网格规则只写 `html:has(#cyberforums-mc-commerce-aside) .container.posts`，**不用** `html.mc-commerce-pm .container.posts`。原因：接口 404 时不挂侧栏，若按 `html.mc-commerce-pm` 改网格会留一条 20rem 空右栏（VM 实测）；502 失败态侧栏只在 shop_pm 串里挂，挂上后照样占右栏。`:has` 也顺带覆盖长 PM 被 cloak、正文卡片不在 DOM 导致 flag 丢失的情况。
- **shop_pm 判定**：`html.mc-commerce-pm`，或正文里有系统卡（`[data-mc-event]` / `[data-mc-card]`）。前端拿不到 `shop-` 前缀，先按此判定（写进前端 README）。
- 断点不能写成 CSS 变量：`68rem` 是本组件阈值；`57.8125rem` = 核心 `925px`（媒体查询里 rem 按浏览器默认 16px 算，不受站点字号影响）。
- 侧栏本身不 sticky（第一版）；右栏下方的时间轴继续 sticky。
- **挂载点要改**（JS）：`mountPanel` 把 `aside.cf-side` 插成 `.container.posts` 的**第一个子元素**（才能当网格项），找不到 `.container.posts` 时才退回原来的 `.topic-above-posts` / `#topic-title` 后。
- 侧栏盒子保留现有样式（`bg-subtle` 底、hairline 边、`radius-lg`）；宽度由网格给（`width: auto`），去掉原 `width: var(--cf-size-sidebar)` 的约束。

### 结构（JS 输出）

```html
<aside class="cf-side" id="cyberforums-mc-commerce-aside" data-mc-part="side"
       data-mc-state="(空)|none|error" data-mc-expanded="false" aria-label="客户与订单">
  <div class="cf-side__bar">
    <button class="cf-side__toggle" type="button" aria-expanded="false" aria-controls="cf-side-body">
      <span class="cf-side__bar-label">客户与订单</span>
      <span class="cf-side__bar-sum">#10077 <span class="cf-status" data-mc-tone="info">处理中</span> ¥399.00</span>
      <svg class="cf-side__chev" aria-hidden="true">…</svg>
    </button>
    <span class="cf-side__bar-title">订单信息</span><!-- 仅 error 显示 -->
    <p class="cf-side__live" data-mc-part="bar-status" role="status" aria-live="polite" aria-atomic="true"></p><!-- 常驻 -->
    <button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button">重试</button><!-- 仅 error 显示 -->
  </div>
  <div class="cf-side__body" id="cf-side-body">
    <div class="cf-side__section cf-side__notice" data-mc-part="side-notice"><!-- 常驻 -->
      <h2 class="cf-side__title cf-side__notice-title">订单信息</h2><!-- 仅 error 显示 -->
      <p class="cf-side__live" data-mc-part="side-status" role="status" aria-live="polite" aria-atomic="true"></p><!-- 常驻 -->
      <button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button">重试</button><!-- 仅 error 显示 -->
    </div>
    <div class="cf-side__content" data-mc-part="side-content"><!-- 只替换这里 -->
      <section class="cf-side__section" data-mc-part="…"><h2 class="cf-side__title">…</h2>…</section>
    </div>
  </div>
</aside>
```

- 摘要条只在 <68rem 显示（`.cf-side__bar { display: none }`，媒体查询里改 `flex`）；≥68rem 时 `.cf-side__body` 始终显示，`aria-expanded` 不起作用。
- <68rem：`data-mc-expanded="false"` 时 `.cf-side__body` 隐藏；点条切换 `aria-expanded` 与 `data-mc-expanded`；**每次进页默认收起**，不记忆。
- 尺寸 / 间距 token：条 `min-height: var(--cf-hit-touch)`，`padding: 0 var(--cf-space-5)`，字号 `--cf-font-size-body-sm`；标签 `--cf-font-weight-semibold` + `text-primary`；摘要 `text-secondary`、`tabular-nums`、单行省略；箭头 `--cf-size-icon`，展开时旋转 180°（`--cf-motion-duration-fast`）；条与正文间距 `--cf-space-5`；右栏侧栏下边距 `--cf-space-6`；展开后条底一条 hairline `border-default`。无阴影、无色条。

### 各状态在两种形态下的样子

| 状态 | 右栏（≥68rem） | 折叠条（<68rem，收起） | 展开后 |
|---|---|---|---|
| 正常 | 客户 / 当前订单 / 事件（商家另有历史订单） | 「客户与订单　#10077 [处理中] ¥399.00　⌄」 | 同右栏各节 |
| 空态 `data-mc-state="none"` | 商家：客户 + 当前订单「这次咨询还没有关联订单。」；买家：只有当前订单空态 | 「客户与订单　还没有关联订单　⌄」（买家标签「订单当前态」） | 同右栏 |
| **读取失败** `data-mc-state="error"` | 一节：`h2`「订单信息」+ danger 字「订单信息读取失败。」+「重试」 | 「订单信息　订单信息读取失败。　重试」：**不是按钮**（普通容器），无箭头、无 `aria-expanded`；重试是独立按钮。详见下文「失败态（读屏与文案）」 | 不展开（没有更多内容） |

> **VM 复现注意（负责人 10-30）**：本地 VM 没配上游地址和 token，商务侧栏会走**读取失败 / 空态**。前端复现以侧栏**空态 / 失败态**为准，对照上表与截图 `S16-*-error-*` / `S16-*-empty-*`；正常态只看预览。

### a11y

- `aside` 的 `aria-label` 不变：商家「客户与订单」，买家「订单当前态」，失败态（角色未知）「订单信息」。
- 节标题仍是 **`h2`**（S14）；摘要条 toggle 是 `button`，**不做成标题**，不新增标题层级。现 `renderError()` 里还是 `h3`，要改成 `h2`。
- toggle：`aria-expanded` + `aria-controls="cf-side-body"`；焦点环 `--cf-shadow-focus`；点区 ≥ `--cf-hit-touch`。
- 重试的焦点与播报见下文「失败态（读屏与文案）」，不跳到页首。
- 现状风险：接口非 404 失败时（上游不通），JS 会在**任意 PM** 挂失败态侧栏。已定（0.4.4）：失败态只在 shop_pm 串挂（判定见上），普通 PM 不挂。

### 失败态（读屏与文案）

来源：审计 **`9eb4bc6`**（`cf/audit-round2`，复审 `d3c1aa4`）的 **P2 第 1–4 条**：① 失败态摘要条是 disabled 按钮套 `role=status`，读屏读不到「读取失败」；② 重试时侧栏整块替换，桌面失败文字没有播报属性；③ 手机「重试」点区 50×24；④ 失败文案两处不一致。本节取代上文旧写法（toggle `disabled`、摘要 `role="status"`、`h2`「当前订单」、「读取 Woo 订单失败。」）。

**1. 结构（失败时摘要条不再是按钮）**

- 摘要条（<68rem）：普通容器，依次是标题文字 `span.cf-side__bar-title`「订单信息」、状态文字（即常驻播报区 `p.cf-side__live`）、单独的 `<button type="button" class="cf-textbtn cf-textbtn--link cf-side__retry">重试</button>`。
- 失败态**不显示** `.cf-side__toggle`：不用 `disabled`。展开 / 收起**只在成功态（含空态）**存在。节点**常驻**，失败时 CSS `display:none`（0.4.5 裁定：窄屏重试成功要把焦点交回 toggle，节点须在 DOM；「不渲染」与「不显示」取后者）。失败态 toggle 即使还在 DOM 也不响应点击。
- 侧栏（≥68rem）：常驻节 `.cf-side__notice` 里依次是 `h2.cf-side__title`「订单信息」、状态文字（常驻播报区）、「重试」按钮。`.cf-side__content` 为空。失败节标题是 **h2**（旧 `renderError` 的 h3 已改）。
- 显隐只靠 `data-mc-state="error"` 切换（见 `s15-s18-shop-pm.css`），JS 不另行增删这些节点。

**2. 播报（常驻 live region）**

- 侧栏和摘要条**各有一个**常驻 `<p class="cf-side__live" role="status" aria-live="polite" aria-atomic="true">`（`data-mc-part="side-status"` / `"bar-status"`）。它们在 `mountPanel` 时随 `aside` 一起建好，**此后不重建**；重试、成功、失败时只改 `textContent`。
- 重试**不重建 `aside`**，也不整块替换 `.cf-side__body`，只替换 `.cf-side__content` 的内容和 toggle 里的摘要文字（修 P2-2）。
- 同一时刻只有一个播报区可见：≥68rem 时摘要条 `display:none`，<68rem 失败态时侧栏正文 `display:none`；`display:none` 的区域不播报，不会双播。两个区域写同一句话。
- 文字顺序：

| 时刻 | 播报区文字 | `data-mc-tone` | 视觉 |
|---|---|---|---|
| 首次挂载即失败 | 订单信息读取失败。 | `danger` | danger 字，可见 |
| 点「重试」后 | 正在重新读取订单信息… | （无） | `text-secondary`，可见 |
| 重试仍失败 | 订单信息读取失败。 | `danger` | danger 字，可见 |
| 重试成功 | 订单信息已更新。（先写文字，再渲染内容、去掉 `data-mc-state="error"`） | （无） | 只给读屏（非失败态播报区视觉隐藏） |

- 焦点：点重试后**焦点留在重试按钮上**。进行中**不设 `disabled`**（设了会丢焦点），重复点击由 JS 忽略。重试仍失败：焦点不动。
- 重试成功：重试按钮随状态消失，焦点移到侧栏内容的**第一个 `h2.cf-side__title`**，给它加 `tabindex="-1"` 后 `focus()`。<68rem 时侧栏正文默认收起、`h2` 不可聚焦，焦点改到摘要条 `.cf-side__toggle`（这时它已恢复成按钮，`aria-expanded="false"`）。
- 首次挂载即失败时不强制播报（区域与文字同时插入）；文字是普通段落，读屏浏览模式能读到（修 P2-1）。

**3. 统一文案（桌面侧栏和手机摘要条同一套）**

| 用途 | 文案 |
|---|---|
| 标题（摘要条标题、侧栏 `h2`、失败态 `aside` 的 `aria-label`） | 订单信息 |
| 失败 | 订单信息读取失败。 |
| 按钮 | 重试 |
| 进行中 | 正在重新读取订单信息… |
| 成功（只播报） | 订单信息已更新。 |
| 成功态「当前订单」链接 | 查看订单详情 |
| 订单卡读取失败（`build_previews.py` `order_card(state="error")`） | 订单详情暂时读不到，请稍后重试。 |
| 我的订单 / 商家历史订单列表读取失败（`order_list(state="error")`） | 订单暂时读不到，请稍后重试。 |
| 商品卡读取失败（`product_card("error")`） | 价格和库存暂时读不到，请稍后重试。 |
| parts 侧栏示例读取失败（`side("error")`，标题和 `aria-label` 也改「订单信息」） | 订单信息读取失败。 |

- **买家看得到的文案不出现后端系统名；商家侧指向他们自己操作的后台时可以写。**（负责人 10-30 定）买家可见包括读屏文字、`aria-label`、按钮与链接文字、错误提示；错误提示一律写「暂时读不到 / 读取失败 + 请稍后重试」，不写「Woo 接口未响应」。商家侧保留「在 Woo 后台查看」和「改单、退款请在 Woo 后台处理…」。商品名、帖子正文等示例用户内容（如「WooCommerce 9.3」）不在此列。旧文案「读取失败」「当前订单 / 读取 Woo 订单失败。」作废（修 P2-4）。代码注释、类名、`href` 占位、开发说明里的技术名可保留。
- 成功态「当前订单」节的订单链接文案统一为**「查看订单详情」**（原「在 Woo 查看订单」，负责人 10-30 定），与失败态同口径。
- `.cf-side__bar-sum--error` 不再使用。

**4. 点区**

- 「重试」在手机和桌面上点区都 **≥44×44 CSS px**（点区最小 44px，WCAG 2.5.5）。用现有 token `--cf-hit-touch`（= 44px）：`min-block-size: var(--cf-hit-touch); min-inline-size: var(--cf-hit-touch)`。不新增 token。
- 视觉仍是文字按钮（`cf-textbtn--link`，不做实心大按钮、不加底色和边框）。摘要条上 `padding: 0 var(--cf-space-5)`，靠右（`margin-left: auto`）；侧栏里 `padding: 0`，文字与 `h2` 左对齐，点区向右 / 上下延伸。焦点环 `--cf-shadow-focus`。

**5. 交接**

- 第 1、2、4 条和第 3 条（点区）已由 **cf-frontend** 在 `cf/fe-batch1` **0.4.5**（`96f9e2a`+`d1056c6`）完成；设计复审见 [`REVIEW-0.4.5.md`](REVIEW-0.4.5.md)。不合 main、不部署 hk。
- 审计 P2 第 5 条（长 PM 被 cloak 时可能判不出 shop_pm，502 失败态不挂）、第 6 条（前端缺暗色展开态、手机普通 PM 对照、焦点环截图）**只记录，不处理**。0.4.5 补了失败态焦点环和暗色失败截图；暗色展开 / 手机普通 PM 仍缺。
- 预览：`s16-shop-pm.html?state=error`（点「重试」仍失败）、`?state=error&retry=ok`（重试成功）；截图 `S16-desktop-error-light.png`、`S16-mobile-error-dark.png` 已按本节重拍。

---

## S17 统计与楼层噪音（P1）

只藏下列元素，全部限定在 `html.mc-commerce-pm`（沿用 S14 的三条作用域）。

| 要藏的 | 2026.10 源码（`frontend/discourse/app/components/…`） | 选择器 | 实证 |
|---|---|---|---|
| 话题统计：浏览 / 回复 / 赞 / 链接 / 用户、阅读时长、总结按钮 | `topic-map/index.gjs` `section.topic-map__contents` → `topic-map-summary.gjs` `.topic-map__stats` / `.topic-map__buttons` | `.topic-map__contents` | 源码 ✓ |
| 点赞按钮 + 点赞计数（S14 已定，换成新类名） | `post/menu/buttons/like.gjs` `.post-action-menu__double-button` / `.post-action-menu__like`；`post/menu/liked-users-list.gjs` `.post-action-menu__like-count` | `.post-action-menu__double-button`、`.post-action-menu__like`、`.post-action-menu__like-count` | 源码 ✓ |
| 帖子阅读计数（审计 P2：核心色对比 1.88） | `post/menu/buttons/read.gjs` `.double-button` 内 `.post-action-menu__read`；`post/menu.gjs` `.who-read` | `.double-button:has(.post-action-menu__read)`、`.who-read` | 源码 ✓ |
| 帖子未读蓝点 | `post/meta-data/read-indicator.gjs` `.read-state` | `.post-infos .read-state` | 源码 ✓ |
| 「回复给 xx」标签（两人对话里是噪音） | `post/meta-data/reply-to-tab.gjs` `.reply-to-tab` | `.topic-meta-data .reply-to-tab` | 源码 ✓ |
| Reactions 插件按钮（若装） | 不在核心 | `.discourse-reactions-actions` | **未实测** |

**不藏**：楼层号 / 发帖时间 `.post-info.post-date`、时间轴 `.timeline-container`（楼层位置与跳转，负责人已定楼层号不藏）、复制链接 `.post-action-menu__copy-link`、更多 `.post-action-menu__show-more`（编辑 / 删除 / 举报 / 书签在里面）、书签 `.post-action-menu__bookmark`、回复、「N 条回复」`.post-action-menu__show-replies`、参与者区 `.topic-map__private-message-map`（邀请入口）、底部「其他消息」`.more-topics__container`（商家要切会话；审计 P2，本轮不藏）。

**现皮肤要删的旧选择器**（`43a2ba5` 末段）：

| 旧选择器 | 原因 |
|---|---|
| `.topic-meta-data .post-info.edits`、`.topic-post .post-info .edits` | P2：「已编辑」要保留 |
| `.topic-meta-data .new-user` | **误伤**：2026.10 里 `new-user` 是**用户名本身**的类（`poster-name.gjs`），会把新用户的名字藏掉 |
| `.topic-meta-data .poster`、`.topic-map__contents .map`、`button.widget-button.like` | 2026.10 匹配 0 个（审计已证） |
| `.post-controls .actions .like`、`.post-controls .actions .btn-toggle-reaction` | 由 `.post-action-menu__like` 取代 |
| `.topic-meta-data .user-title`、`span.user-title` | 收成一条 `.names .user-title`（见 P2） |

---

## S18 系统行与事件行合一（P1）

**保留插件事件行 `.cf-event` 作为唯一视觉**（居中一行、`--cf-font-size-caption`、`--cf-color-text-tertiary`、`tabular-nums`、点分隔）。理由：它带 Woo 状态、已走 token、在白名单内，也是侧栏时间线的数据源；核心 small-action 的 DOM 归核心，带不了订单状态。没有发现反过来更合理的理由。

核心 small-action（邀请、关闭等）在 shop_pm 串里**只改样式不动 DOM**，套事件行的字号 / 色 / 间距 / 图标：

| 核心元素（`post/small-action.gjs`） | 映射 |
|---|---|
| `.small-action` | 去边框、透明底，`margin-bottom: var(--cf-space-4)`（手机端核心加的边框也去掉） |
| `.small-action .topic-avatar`（大图标列） | 隐藏（事件行无图标） |
| `.small-action-contents .avatar` | 隐藏（事件行无头像，「谁」在描述文字里） |
| `.small-action-desc` | `flex: 1`、居中，`padding: var(--cf-space-3) 0`，去边框 / 底色 / 负外边距 |
| `.small-action-contents` | 居中、换行，`gap: var(--cf-space-2)`，`--cf-font-size-caption`，`--cf-line-height-snug`，`--cf-color-text-tertiary`，`tabular-nums` |
| `.small-action-contents a`（用户名链接） | `--cf-color-text-secondary` + 下划线（12px 灰字里靠下划线认链接） |
| `.small-action-custom-message` | `--cf-font-size-body-sm`、`text-secondary` |
| `.small-action-buttons`（管理员编辑 / 删除） | 不动（S14：不藏操作） |

已知核心问题（不改 DOM 就修不了）：small-action 的 `p[aria-hidden="true"]` 里有链接（axe `aria-hidden-focus`），归核心。
没做：只含 `.cf-event` 的 system 帖外面还有头像 + 用户名 + 时间那层帖子外壳，和事件行「一行」的观感还有差距。要收需 `:has()` 判断「正文只有事件行」，放下一轮，先看真登录截图再定。

---

## P2 结论

- **「已编辑」保留可见**：商务对话需要知道消息被改过。删掉皮肤里的 `.topic-meta-data .post-info.edits` 和 `.topic-post .post-info .edits` 两条即可，不需要新选择器（`post/meta-data/edits-indicator.gjs` `.post-info.edits`）。
- **用户头衔在 shop_pm 串藏掉**：`html.mc-commerce-pm .names .user-title { display: none }`（`post/meta-data/poster-name.gjs` `span.user-title`）。身份由商家 / 买家徽章表示；若当前还没有徽章，先只藏头衔，徽章另排。

## 不确定项

1. S17 / S18 类名按 GitHub `v2026.10.0` 源码核对，**没有在 VM 或 hk 实测渲染**；审计 VM 核心 `a4a98d5a` 与 tag `05445c3` 是否一致未比对。
2. `.discourse-reactions-actions` 只在装了 reactions 插件时存在，未实测。
3. 自选配色 WCAG Light / WCAG Dark 没有配色值，S15 对比度未实测。
4. S16 预览是静态模拟（核心帖子 DOM 简化），真实宽度要等前端实现后在 VM 复核，68rem 时正文列约 45.75rem（1088 − 20 − 320 − 16 ≈ 732px），核心帖子宽度 `--topic-body-width` 可能需要收缩，需看实测。
