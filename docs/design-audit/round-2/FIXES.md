# 设计审计 round-2 · 新屏 + S8/landmark 修复复查

审计：cf-audit（只读，未改稿）· 2026-10-30（Asia/Shanghai）  
对象：`docs/design/round-2/` @ **`79a7f6b`**（分支 `cf/design-round2`，worktree `~/Projects/cf-design-round2-wt`）  
基线：round-1 复审 3（`bcc594b` 对 `a2592d5`）分数 92 / 91 / 88，必改全关；遗留 **S8 heading-order**、**presales-states landmark-unique**。

## 结论：91/100，及格（≥85）；本轮目标两项已关，可继续交前端

| 项 | 分 | 说明 |
|---|---|---|
| 信息层级 | 18/20 | 快捷回复 / 离线通知 / 未读筛选信息清楚；订单卡 `__main`/`__state`/`__more` 与 README 一致。扣分：商家三栏桌面仍双 h1（预览壳 + PM 标题）带来阅读顺序噪音 |
| 对比度 | 20/20 | selfcheck token 表：亮文字最低 4.88、暗 4.98；非文字亮 3.35、暗 3.06；AA 全过。暗色卡面规则沿用 round-1 |
| 无障碍 | 19/20 | axe 19 屏 × 手机/桌面 × 亮/暗 = **76** 状态，**serious/critical 0**。S8 与 landmark-unique **已清零**。扣分：剩 moderate heading-order 14 状态（商家三栏桌面 + parts） |
| 质感对标（淘宝 IM / Intercom） | 22/25 | 无渐变、无粗色条、无大圆角阴影、无营销实心大钮；发送钮仍是 brand-subtle 线框感。旧卡过渡采纳 ac07eb5。扣分：品牌感仍偏克制（与 round-1 同） |
| 移动 | 12/15 | 三新屏各四套截图齐全。扣分：selfcheck 第 11 条点击区在本机因找不到 Chrome 跳过（沿用 round-1 实测）；对比度表骨架仍待 Discourse 默认亮/暗 VM 实测 |

## 本轮必核（相对 round-1 复审 3）

| 项 | 结果 |
|---|---|
| S8：子页小节改 h2 后 heading-order | **已关**。`aftersale-page` 可见标题为 h1 → h2×3（售后进度 / 关联订单 / 怎么退款）；`presales-states` 仅 1 个 h1。axe 列表中 **无** aftersale-page / order-detail 的 heading-order |
| presales-states landmark-unique | **已关**。axe landmark-unique **0**；selfcheck「同屏重名 0」 |
| 新屏 merchant-qr / offline-notice / inbox-unread | 三屏均在 HTML；截图各桌面/移动 × 亮/暗共 12 张已入库。offline-notice axe 干净；merchant-qr、inbox-unread **仅桌面** 继承商家三栏 heading-order（见下） |
| 暗色挂点 / token | README 定稿：Discourse 接配色变量；挂件 `[data-theme=dark]` + `prefers-color-scheme`。组件 CSS 无硬编码色（色值只在 tokens.css）；插件 `cf-tokens.css` 与 docs tokens.css 字节一致 |
| `__main` / `__state` / `__more` | README：包裹层无 `data-mc-part`；件数用 `__more` + part `item-count`（非 `__count`）。与 hook 白名单一致 |
| 旧卡过渡 | 采纳 ac07eb5；建议 `.mc-sys-card__btn:hover` 补 underline（不阻塞） |
| selfcheck | **全过**（含第 17 条 S8、第 18 条新 screen） |

## axe 明细（puppeteer-core@23 + axe-core@4.10.2，Chrome `/usr/bin/google-chrome`）

- 标签：wcag2a / wcag2aa / wcag22aa / best-practice  
- 屏：原 16 + merchant-qr + offline-notice + inbox-unread = **19**；状态 **76**  
- 汇总：仅 `heading-order:moderate` × **14**；其余规则 0；serious/critical **0**

**heading-order 仍报的状态（均 moderate）：**

- `merchant-aftersale|merchant-inquiry|merchant-order|merchant-qr|inbox-unread` × desktop × light/dark（10）  
  可见树：sr-only **h1** → inbox **h2** → PM 标题 **h1** → 侧栏 **h3**…（双 h1 + h2 后再跳 h3）  
- `parts` × mobile/desktop × light/dark（4）：h1 → h3（展示页）

手机端商家屏收起 inbox 后不再报（仅双 h1，axe 未计为 order 违规）。

## AI 味复查

未发现新 AI 味：无 gradient / backdrop-blur / 上浮 translateY；`box-shadow` 仅 focus 环；圆角 token ≤8px（另有 pill）；发送与未读徽标用 brand-subtle，非实心营销块。

## 建议（不卡上线）

1. **S9（沿用商家壳）**：商家三栏（含 merchant-qr / inbox-unread）预览页：PM 标题不要再用第二个 h1，改为 h2（或把 sr-only 屏名降为非标题），侧栏块标题用 h3 挂在唯一页面 h1 下，清掉桌面 heading-order。  
2. **S10**：`parts` 展示页区块标题 h1→h3 改为 h2，或保持展示页豁免并在 README 注明。  
3. **S11（设计已写）**：旧卡 `.mc-sys-card__btn:hover { text-decoration: underline }`，交 cf-frontend 补，不改 3c0d05a 时可跟双 class 白名单同一新提交。  
4. **S12**：Discourse 默认亮/暗两套下状态色 AA 与 role/aria 白名单保留，等 fe VM 双 class 补完后由审计重截重算（round-1 已预告）。

## 方法

- Mac 真源确认：`cf-design-round2-wt` HEAD = `79a7f6b`。  
- `git archive 79a7f6b` → 本机临时包 → CopyToBox → box 只读跑 selfcheck + axe（不改业务文件）。  
- 人工审 README / tokens / base.css / 新屏 HTML 钩子。

## 相对 round-1

不修改 `docs/design-audit/round-1/FIXES.md`（`bcc594b`）。本文件只追加 round-2 结论。
