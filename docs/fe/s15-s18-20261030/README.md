# S15–S18 + P2 前端实现 · VM 实测（cf-frontend · 2026-10-30 Asia/Shanghai）

- 依据：design `9275572`（`cf/design-round2`）`docs/design/round-2/spec-s15-s18.md` + `s15-s18-shop-pm.css`。
- 代码：`cf/fe-batch1` `60fd4e7`（S15–S18 + P2，0.4.4）、`601a349`（S16 网格只按 `:has(侧栏)` 改）。
- `cf-tokens.css` 没动：与 `3a54b94`、`9275572` 逐字节一致（`cmp`）。
- 本地检查：`sass` 1.94 编译两份 SCSS 通过；`node --check` 侧栏 JS 通过；`ruby -c plugin.rb` 通过。

## VM 环境

- Parallels VM `wenpai`，Discourse dev `2026.10.0`（核心 `a4a98d5a`），经 SSH 隧道 `127.0.0.1:3000` 访问。插件已同步为 `601a349` 的已提交文件（0.4.4，md5 与 `git archive` 一致）。
- 改动前的插件文件全量备份在 VM 的 `~/discourse-dev/cffe-bak-20261030-0.4.2/`（版本 0.4.2，md5 清单 `~/discourse-dev/cffe-bak-20261030-0.4.2.md5`）。
- 登录：dev 专用路由 `/session/<username>/become`。这条路由要求 `DISCOURSE_DEV_ALLOW_ANON_TO_IMPERSONATE=1`，所以临时带这个变量重启了容器里的 `bin/dev`，截图完成后已去掉变量再重启（见报告）。没有改密码、没有新建用户、帖子或设置。
- 用户：`cfa_buyer`、`cfa_merchant`；话题：PM topic 8（5 楼，收件群组 `shop-cfa-demo`）。
- **侧栏数据**：VM 没有配 `chat_proxy_token`，`commerce-context.json` 真实返回 **404**，侧栏按设计不挂（`*-real.png`）。空态和失败态是在**浏览器里拦截这一个接口**造的（Playwright `route.fulfill`，不写 VM）：
  - 空态：200 `{ok:true, role, orders:[]}`（商家另带 `buyer`、`thread_kind`）；
  - 失败态：502 `{ok:false, code:"upstream_error"}`。
- 普通 PM 对照：VM 唯一另一个 PM（topic 7）只有 admins 群组能看，VM 没有管理员账号，不能新建。改用 `plainpm` 模拟：失败态 502 + 在浏览器里把 topic 8 页面 HTML 和 `/t/8.json` 里的 `data-mc-` 全部改成 `data-zz-`，让页面上没有系统卡，相当于一个普通 PM。

## 截图（1440×900 桌面 / iPhone 13 移动 / 1024 窄桌面 × 亮/暗）

| 文件 | 内容 |
|---|---|
| `desktop-{light,dark}-{buyer,merchant}-none.png` | ≥68rem 右栏空态 |
| `desktop-{light,dark}-{buyer,merchant}-error.png` | ≥68rem 右栏失败态（h2「当前订单」+ 读取失败 + 重试） |
| `mobile-{light,dark}-{buyer,merchant}-none.png` | <68rem 摘要条，默认收起 |
| `mobile-light-{buyer,merchant}-none-open.png` | 点开摘要条后 |
| `mobile-{light,dark}-{buyer,merchant}-error.png` | 摘要条失败态：「订单信息　读取失败　重试」，没有箭头 |
| `narrow1024-{light,dark}-merchant-none[-open].png` | 57.8125–68rem：摘要条在正文上方，时间轴在右 |
| `desktop-light-{buyer,merchant}-real.png` | 不拦截：接口 404，不挂侧栏，也不留右栏 |
| `desktop-light-{buyer,merchant}-plainpm.png` | 普通 PM 模拟 + 502：不挂失败态 |

原始数据：`probe-results.json`、`narrow-results.json`。截图左侧的竖条工具栏是 Discourse dev 自带的开发工具栏，不属于插件。

## S16 布局 / a11y 实测

| 项 | 结果 |
|---|---|
| 挂载点 | 所有挂了侧栏的情形，`aside` 都是 `.container.posts` 的第一个子元素 |
| ≥68rem | `grid-template-areas: "posts side" "posts timeline"`，列宽 `720.56px 320px`（20rem）；侧栏 x=1080、宽 320；时间轴在侧栏下方（y 从 523/625 开始） |
| 57.8125–68rem（1024） | `"side timeline" "posts timeline"`；摘要条宽 587 高 46；时间轴仍在右（x=917） |
| <57.8125rem（手机） | `"side" "posts"`；摘要条 367×44（= `--cf-hit-touch`），正文紧接在下方 |
| 摘要条默认态 | `aria-expanded="false"`、`aria-controls="cf-side-body"`，正文区隐藏；点一次变 `true`、正文显示，再点回 `false` |
| ≥68rem | 摘要条隐藏，正文区始终显示 |
| 失败态 | `aria-label="订单信息"`；toggle `disabled`；摘要「读取失败」带 `role="status"`；手机上条里的重试按钮可见，桌面上正文区里的重试按钮可见 |
| 重试后焦点 | 桌面：留在正文区的重试按钮；手机：留在条上的重试按钮（都在 aside 里，不回到页首） |
| 失败态只在 shop_pm | topic 8（有系统卡，`html.mc-commerce-pm`）挂失败态；`plainpm` 模拟（没有系统卡）502 时等了约 1.5 秒，不挂 |
| 接口 404 | 不挂侧栏；`.container.posts` 保持核心的 `"posts timeline"`，正文宽 852（修正前会留一条 20rem 的空右栏，见偏离 1） |
| 标题顺序 | H1 话题标题 → 侧栏 H2（买家：当前订单 / 事件；商家：客户 / 当前状态 / 事件）→ 核心各楼 H2。侧栏里没有 h3 |

## S17 / P2 选择器实测（`document.querySelectorAll`，topic 8，桌面亮色空态；手机只渲染 3 楼，数量对应减少，结论相同）

「总数 / 可见数」，买家和商家结果相同。

**要藏的**

| 选择器 | 总数/可见 | 说明 |
|---|---|---|
| `.topic-map__contents` | 2 / 0 | 已藏 |
| `.post-action-menu__double-button` | 0 / 0 | VM 装了 reactions 插件，核心点赞按钮不渲染 |
| `.post-action-menu__like` | 0 / 0 | 同上 |
| `.post-action-menu__like-count` | 0 / 0 | 同上 |
| `.discourse-reactions-actions` | 3 / 0 | **点赞按钮和计数实际在这里**，已藏 |
| `.double-button:has(.post-action-menu__read)` | 0 / 0 | VM 上没有渲染阅读计数按钮 |
| `.who-read` | 5 / 0 | 已藏 |
| `.post-infos .read-state` | 5 / 0 | 已藏 |
| `.topic-meta-data .reply-to-tab` | 0 / 0 | topic 8 没有「回复给」 |
| `.names .user-title` | 0 / 0 | 两个夹具用户都没有头衔，没法实测可见性（不造数据） |

**要留的**

| 选择器 | 总数/可见 | 说明 |
|---|---|---|
| `.post-info.post-date`（楼层时间） | 5 / 5 | 可见 |
| `.timeline-container`（楼层位置 1/5） | 1 / 1 | 可见（手机用核心进度条） |
| `.post-action-menu__copy-link` | 5 / 5 | 可见 |
| `.post-action-menu__show-more` | 5 / 5 | 可见 |
| `.post-action-menu__reply` | 5 / 5 | 可见 |
| `.topic-map__private-message-map`（参与者） | 2 / 2 | 可见 |
| `.more-topics__container` | 1 / 1 | 可见 |
| `.topic-meta-data .names .first`（用户名） | 5 / 5 | 可见 |
| `.names .new-user` | 0 / 0 | 夹具用户是 TL1，没有这个类；规则已删，所以新用户名不会再被藏 |
| `.post-info.edits`（已编辑） | 0 / 0 | topic 8 没有编辑过的帖子（版本都是 1），没法实测；隐藏它的两条规则已删 |
| `.post-action-menu__bookmark` / `__show-replies` | 0 / 0 | 核心在这个场景下不渲染 |
| `.cf-event` | 3 / 3 | 可见 |

**已删的旧选择器**（VM 命中都是 0）：`.topic-meta-data .new-user`、`.topic-meta-data .poster`、`.topic-map__contents .map`、`button.widget-button.like`、`.post-controls .actions .like`、`.post-controls .actions .btn-toggle-reaction`、`.topic-meta-data .post-info.edits`、`span.user-title`。

## S18

topic 8 的 5 楼都是普通帖子（post_type 1），**没有核心 small-action**，所以 S18 的样式没法在 VM 上实测。页面上唯一的 `.small-action` 是核心的「上次访问」分隔线（`.small-action.topic-post-visited`，只有商家视角有）；规则只把它的下边距改成 `--cf-space-4`，分隔线本身画在子元素上，不受影响。

## S15 计算色与对比度（`getComputedStyle`）

根上的 `--cf-color-text-tertiary` = `light-dark(#6b655d, #a0978b)`。

| 元素 | 亮色 前景 / 底 / 比 | 暗色 前景 / 底 / 比 |
|---|---|---|
| `.cf-event`（他人帖） | #6b655d / #ffffff / 5.76 | #a0978b / #222222 / 5.53 |
| `.cf-event`（本人帖，商家视角） | #6b655d / #e0f5ff / 5.12 | #a0978b / #022736 / 5.42 |
| `.cf-card__meta` | #6b655d / #ffffff / 5.76 | #a0978b / #222222 / 5.53 |
| `.cf-side__time` / `.cf-side__na` | #6b655d / #f8f8f8 / 5.43 | #a0978b / #282828 / 5.12 |
| `.cf-thumb--missing` | #6b655d / #e9e9e9 / 4.75 | #a0978b / #313131 / 4.52 |

全部 ≥4.5，和设计算出来的值一致。暗色缩略图底 4.52 的余量最小。

## 偏离 / 待定

1. **S16 网格作用域**：规范写的是 `html.mc-commerce-pm .container.posts` 加 `html:has(#cyberforums-mc-commerce-aside) .container.posts` 两条。VM 实测：接口 404、不挂侧栏时，前一条仍会把网格改成两栏，留出一条 20rem 的空右栏。所以只保留 `:has` 那条（`601a349`）。侧栏挂上以后效果不变。
2. **S17 / P2 / S18 作用域**：沿用 S14 的三条（`html.mc-commerce-pm`、`body.archetype-private_message:has([data-mc-event])`、`:has([data-mc-card])`）。参考 CSS 里 S18 只写了第一条。
3. `.cf-side__retry` 写成 `.cf-side .cf-side__retry`，因为要压过插件里已有的 `.cf-side .cf-textbtn { padding: 0 }`。样式值和规范一样。
4. 「失败态只在 shop_pm」的判断：`html.mc-commerce-pm` 或正文里有 `.cooked [data-mc-event]` / `[data-mc-card]`；帖子流晚于接口返回时最多再等 10×150ms。没有在前端判断 `shop-` 群组前缀，因为这个前缀是服务端设置，前端拿不到。
5. 没在 VM 上实测的：S18 核心 small-action、「已编辑」、用户头衔、新用户名、「回复给」、核心点赞 / 阅读计数按钮（VM 装了 reactions）、正常态（有订单）。都是因为夹具里没有对应的数据，按负责人要求没有造。
