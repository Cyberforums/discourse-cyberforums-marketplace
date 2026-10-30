# 登录态 PM 视觉 · 差异清单（cf-frontend，只读推导）

- 时间：2026-10-30 约 19:10（UTC+8）
- 对象：`~/Projects/cf-fe-batch1-wt` · `cf/fe-batch1` · HEAD `829987b` · plugin 0.4.2（git status 干净）
- 对照 Discourse 核心：wenpai VM `~/discourse-dev/discourse`（`a4a98d5a`，2026.10.0）源码只读 grep
- 对照夹具/规范：cf-audit `docs/design-audit/round-2/screens/vm-*`（fixture.html + VM color_definitions）、cf-design `docs/design/round-2/README.md`（`945b68a`）

## 0. 本地复现结论

- 本地实例：Parallels VM **WenPai**（`ssh wenpai`，10.211.55.16），`~/discourse-dev`，Discourse dev 在 VM 内 `127.0.0.1:3000` / `:9292` **在跑**（未重启、未改）。
- **未能登录态复现**：
  1. 站内无 cooked PM 样本（审计 8f9bd00 已记：仅 Welcome 等空帖）；造 PM = 写库。
  2. 无现成已登录会话；dev 的 become/登录需建会话，属「登录」，按规则不做；不输密码。
  3. VM `plugins-src` 仍是 **0.4.1**（`plugin.rb`、`cf-discourse-color-bridge.scss` md5 与 Mac tip 不同；tokens/侧栏 scss/两份 JS 一致），且审计记 stylesheet-cache 为旧包。同步 = 改 VM，未做。
- 故改为：插件源码 × VM 核心 2026.10 模板（glimmer post/menu、topic.gjs、topic-map）推导 + 审计夹具对比。无截图。

## 1. 差异清单

| # | 元素 / 选择器 | 登录态真实表现（推导） | 夹具 / 规范预期 | 影响 | 建议修法（只改本插件、只引 token） | 优先级 | 需真登录确认 |
|---|---|---|---|---|---|---|---|
| 1 | 侧栏双挂：插件 `#PANEL_ID` + hk 主题组件 id=45 `mc-commerce-pm-sidebar-hotfix`（reconcile §38） | 侧栏只在登录态 PM 出（匿名 404），hotfix 仍 enabled → 两套 initializer 同 id 互删/双请求，竞态下闪烁或出旧样式 | 只有插件一套 | 视觉闪烁 / 可能旧硬编码色 | 不改插件；负责人走 D 清理（禁用 id=45）。插件侧可选：mount 前 `data-mc-owner="plugin"` 判重（待拍板） | **P0** | 是 |
| 2 | 精简皮肤隐藏表 `.post-controls .actions .share` | 2026.10 默认 `post_menu = read\|like\|copyLink\|flag\|edit\|bookmark\|delete\|admin\|reply`，**无 share**；`post-action-menu__copy-link` 未在隐藏表 → 每楼仍有「复制链接」 | 规范：只留回复 | 噪音 | 隐藏表加 `.post-action-menu__copy-link`；`.share` 保留兼容 | P1 | 是（看 hk 实际 post_menu 设置） |
| 3 | `.post-controls .actions .show-more-actions` 被隐藏 | 编辑/删除/书签/举报/admin 都收在 show-more 里 → 商家/买家**无法编辑自己帖、无法举报**，staff 无 admin 菜单 | 规范只说藏点赞/楼层噪音 | 功能回归 | 不藏 show-more；改为只藏其中的 `.post-action-menu__bookmark`/`__flag`（若设计要藏）。需 cf-design 定 | P1 | 是 |
| 4 | 点赞：`.post-controls .actions .like` / `.post-action-menu__like` | 已赞时 class 是 `has-like` 不是 `like`，靠 `__like` 兜住；但 `post-action-menu__like-count`（double-button）与 `post-action-menu__read`（已读计数）未藏 | 无点赞痕迹 | 噪音（小） | 加 `.post-action-menu__like-count`；`__read` 是否留（IM「已读」有价值）交设计定 | P2 | 是 |
| 5 | 无效选择器 `.topic-meta-data .poster`、`.topic-map__contents .map`、`button.widget-button.like` | 2026.10 无这些 class（names 是 `.names`；topic-map 用 `.topic-map__stats/__views/__likes/__users`）→ 不生效；登录态 PM 顶部 topic-map 的浏览/赞/用户统计仍在 | 规范：隐藏楼层/统计噪音 | 噪音 | 换成 `.topic-map__stats`（保留 `.topic-map__private-message-map` 参与者与「添加参与者」）；删掉死选择器 | P1 | 是 |
| 6 | 「楼层噪音」：`.topic-timeline` / `#topic-progress`（`.topic-navigation`）、`.post-date` 楼层链、`.reply-to-tab`、`.read-state`、`.post-notice`、`.post-info.edits` | 登录态独有/增强：timeline「n / m」、未读蓝点 `read-state`、回复给 @x 标签；当前皮肤只藏 edits | IM 皮：无楼层号、无时间轴 | 噪音 | 在 `html.mc-commerce-pm` 下藏 `.reply-to-tab`、`.read-state`、`.post-notice`；timeline 是否藏交设计（桌面可留导航） | P1 | 是 |
| 7 | `.small-action`（PM 系统行：「邀请了 @x」「移除」「归档」） | 与插件 `.cf-event` 居中浅灰事件行**两套系统行样式并存**（small-action 带图标+头像，左对齐） | 规范：系统事件一种样式 | 视觉不一致 | 皮肤下 `.small-action` 只引 token 收敛为与 `.cf-event` 同字号/色（`--cf-font-size-caption`、`--cf-color-text-tertiary`），不改结构 | P1 | 是 |
| 8 | 皮肤开关 `html.mc-commerce-pm`（decorate `syncCommercePmFlag`）+ `body.archetype-private_message:has(...)` | ① 检测含 `.d-editor-preview`，且 `onlyStream:false` → 公开帖/composer 预览里出现 data-mc 卡时**非 PM 页也被精简**；② post-stream cloak 长 PM 时首帖卡出 DOM → class 被下一次 decorate 撤掉，滚动中皮肤忽开忽关；侧栏 `collectTimeline()` 也只读当前 DOM，事件不全 | 只在 shop_pm 串生效、整串稳定 | 噪音 / 功能 | flag 只在 `topic.isPrivateMessage` 且 commerce-context 200 时设（侧栏 load 成功时置位，onPageChange 清），不再按 DOM 扫；时间线以接口数据为准 | P1 | 是（需长 PM） |
| 9 | 侧栏挂载 `mountPanel`：`.topic-above-posts` | 2026.10 里这是 PluginOutlet 名不是 class → 永远落到 `#topic-title/.title-wrapper` 后，**整块插在标题下、帖子上**，宽 `--cf-size-sidebar` 左对齐；登录态还叠 topic-map 参与者/编辑标题铅笔 | 规范：右栏；<68rem 折叠为「客户与订单」按钮（aria-expanded/controls）+ 一行摘要 | 布局 / 移动首屏被侧栏占满 | 改用 `api.renderInOutlet("topic-above-posts")` 或右侧挂点；补 <68rem 折叠（间距/断点引 token）；先由设计给 Discourse 内落位稿 | P1 | 是（桌面+移动） |
| 10 | 侧栏标题 `h3.cf-side__title` | Discourse 话题标题是 `h1`，中间无 h2 → h1→h3 跳级 | 规范：PM `h2` → 侧栏 `h3`（商家三栏壳） | AA/无障碍（heading-order） | Discourse 内改 `h2` 或 `role=heading aria-level=2`；视觉不变 | P2 | 否（源码可定），axe 需真页 |
| 11 | 用户偏好配色（登录用户可选 亮/暗/自动、自定义 scheme） | bridge 跟 `--scheme-type` + `light-dark()`；自动模式两份 color_definitions 带 media，理论 OK；但自定义 scheme 的 `--secondary` 若非 #fff/#222，状态色 light-dark 固定值对 card-bg 的 AA 未测 | 夹具只测 light-default / Dark#13 | AA | 登录后各 scheme 跑一轮 axe；必要时状态 bg 改 `color-mix` 基于 `--secondary`（需设计/token 出值） | P1 | 是 |
| 12 | bridge 内 `light-dark(#hex, #hex)` | 色值是从 cf-tokens 抄的硬编码，tokens 改了 bridge 不跟 | 规范：一律引 token；tokens 唯一来源 | 维护 / 漂移 | 让 cf-design 的 `build_tokens.py` 产出 `--cf-color-*-light/-dark` 对，bridge 改 `light-dark(var(..-light), var(..-dark))` | P2 | 否 |
| 13 | 商家侧栏访客显示 `display_name \|\| "访客"` | 访客显示原名或「访客」 | 规范：「访客 · 哈希前 6 位」 | 信息层级 / 一致性 | 用 BFF 返回的短哈希拼；需 cf-woo 确认字段 | P2 | 是（商家账号） |
| 14 | composer（登录态独有）：`.d-editor-preview` 内卡片 | 卡样式进预览 OK；但 composer 本体、`.reply-to` 头、草稿保存提示仍是 Discourse 默认，和 IM 皮落差大 | 规范 `.cf-pm__composer` | 视觉 | 本轮不动；等 PM 整页 IM 化方案拍板 | P2 | 是 |
| 15 | `.more-topics__container`（PM 底部「其他消息」） | 登录态 PM 底部列出用户其它私信 | IM 皮无此块 | 噪音 | 设计定是否藏 | P2 | 是 |

## 2. 需真登录才能确认

#1 #2 #3 #4 #5 #6 #7 #8 #9 #11 #13 #14 #15（共 13 条）。前提二选一，都需用户批：
- a) VM 本地：同步 0.4.2 到 `~/discourse-dev/plugins-src` + 重编样式 + 用 dev 测试账号造 1 买家 1 商家 shop_pm（写**本地**库）；
- b) 现网 meta 由用户本人登录看 `/t/2593`，审计按清单截四套。

## 3. 未做

未改代码、未 commit/push、未写 hk/VM、未登录任何站、未起新环境、无截图。
