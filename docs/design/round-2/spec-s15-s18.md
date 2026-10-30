# S15–S18 + P2 规范（cf-design · round-2 · 2026-10-30）

依据：审计 FIXES **`0c3b5be`**（`cf/audit-round2`，`docs/design-audit/round-2/FIXES.md`「登录态店铺 PM · `43a2ba5`」一节 + VM 附录）；插件现状 fe **`43a2ba5`**（0.4.3）。
Discourse 类名：按 **GitHub tag `v2026.10.0`（`05445c3`，`lib/version.rb` = 2026.10.0）** 源码只读核对。审计 VM 核心是 `a4a98d5a`，本稿没有逐文件对照，差异归「待真登录复核」。
参考实现：[`s15-s18-shop-pm.css`](s15-s18-shop-pm.css)（只引用 `--cf-*` token，前端照搬进插件 SCSS）。预览：[`s16-shop-pm.html`](s16-shop-pm.html)，截图 `screenshots/S16-*.png`。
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
    <button class="cf-textbtn cf-textbtn--link cf-side__retry" type="button">重试</button><!-- 仅 error -->
  </div>
  <div class="cf-side__body" id="cf-side-body">
    <section class="cf-side__section" data-mc-part="…"><h2 class="cf-side__title">…</h2>…</section>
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
| **读取失败** `data-mc-state="error"` | 一节：`h2`「当前订单」+ danger 字「读取 Woo 订单失败。」+「重试」 | 「订单信息　读取失败　　重试」：**无箭头**，toggle 设 `disabled`，摘要 `role="status"`、danger 字；重试是条上独立按钮（不嵌在 toggle 里） | 不展开（没有更多内容） |

> **VM 复现注意（负责人 10-30）**：本地 VM 没配上游地址和 token，商务侧栏会走**读取失败 / 空态**。前端复现以侧栏**空态 / 失败态**为准，对照上表与截图 `S16-*-error-*` / `S16-*-empty-*`；正常态只看预览。

### a11y

- `aside` 的 `aria-label` 不变：商家「客户与订单」，买家「订单当前态」，失败态（角色未知）「订单信息」。
- 节标题仍是 **`h2`**（S14）；摘要条 toggle 是 `button`，**不做成标题**，不新增标题层级。现 `renderError()` 里还是 `h3`，要改成 `h2`。
- toggle：`aria-expanded` + `aria-controls="cf-side-body"`；焦点环 `--cf-shadow-focus`；点区 ≥ `--cf-hit-touch`。
- 重试后焦点留在重试按钮或回到 toggle，不跳到页首。
- 现状风险：接口非 404 失败时（上游不通），JS 会在**任意 PM** 挂失败态侧栏。已定（0.4.4）：失败态只在 shop_pm 串挂（判定见上），普通 PM 不挂。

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
