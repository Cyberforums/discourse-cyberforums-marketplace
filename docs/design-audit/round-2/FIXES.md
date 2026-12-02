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

---

## VM 实测 · `8f9bd00`（cf/fe-batch1，插件 0.4.0）· 2026-10-30 Asia/Shanghai

审计：cf-audit（只读，未改业务代码 / 未写库 / 未碰生产 hk）  
对象：Discourse 开发实例 wenpai `discourse_dev`（`http://127.0.0.1:3000`，容器 Up）+ tip **`8f9bd00`**

### Tip / 环境确认

| 项 | 结果 |
|---|---|
| Mac worktree `~/Projects/cf-fe-batch1-wt` | `8f9bd00` · `cf/fe-batch1` ≡ `origin/cf/fe-batch1` · plugin.rb **0.4.0** |
| VM `~/discourse-dev/plugins-src/discourse-cyberforums-marketplace` | 关键文件 MD5 与 Mac tip **一致**（`cf-tokens.css` / `cyberforums-commerce-pm-sidebar.scss` / decorate JS / markdown 白名单 / `plugin.rb`） |
| 站点 | `/latest` **200**；compiled plugin CSS 已挂载（`stylesheets/discourse-cyberforums-marketplace_*.css`） |
| Discourse 默认配色（VM rails） | 亮：`light-default`（`--secondary #fff` / `--primary #222`）；暗：scheme **Dark #13**（`--secondary #222` / `--primary #ddd`） |
| cooked PM 样本 | **无**（站内仅 Welcome 等空帖）；故用 **VM 拉下的 color_definitions + 编译插件 CSS** 做同 CSS 夹具复现卡片（不写库） |

夹具与截图：`docs/design-audit/round-2/screens/vm-8f9bd00/`（含 `fixture.html`、`d-light.css`、`d-dark.css`、`plugin-cf.css`、`measure.json`、六张 PNG）。

### 状态色 AA（放在实际卡片底 `card-bg` 上的徽章/状态标签 · 文字 4.5:1）

方法：Chrome headless 量 `getComputedStyle` 前景/背景相对亮度比；旧卡 `.mc-badge--*` 与新 `.cf-status[data-mc-tone]`。

| 状态 | 亮（light-default + cf `:root`） | 暗（Dark#13 + `data-theme=dark`） |
|---|---|---|
| pending / hold · warning | **6.21 PASS** | **7.77 PASS** |
| processing · info | **5.57 PASS** | **6.68 PASS** |
| done · success | **5.63 PASS** | **8.09 PASS** |
| fail · danger | **6.32 PASS** | **7.45 PASS** |
| cancel / refund / draft / muted · neutral | **6.76 PASS** | **7.33 PASS** |
| 卡正文 `text-primary` / `card-bg`（token 表） | 17.57 PASS | 11.85 PASS |
| 链接 `text-link` / `card-bg`（修正透明底） | 6.37 PASS | 6.73 PASS |

徽章浅底相对卡面对比约 1.1（非文字 3:1 不要求；识别靠字色，与 round-1 一致）。

### 暗色挂点缺口（S13，不改 Discourse 自带配色）

插件暗色 token **仅**挂 `[data-theme=dark]`；编译 CSS **无** `prefers-color-scheme`、**无** `html.dark-scheme` / `--scheme-type` 桥接。

| 场景 | 观感 | 徽章 AA | axe |
|---|---|---|---|
| `dark`：Dark#13 + 人为加 `data-theme=dark` | 暗卡 + 暗状态色（设计意图） | 全 PASS | link-in-text-block×1（夹具链靠近正文，非生产必现） |
| `dark-gap`：Dark#13 **不加** `data-theme`（更接近线上 Discourse 暗色） | **白卡/亮色徽章浮在深灰页上** | 徽章字色仍 PASS（仍是亮 token） | **color-contrast×1** + link-in-text-block×1 |

**建议（亮/暗各自取值，不改 Discourse 配色表）：**

1. **S13（前端）**：在插件 CSS 把 Discourse 暗色挂到同一套暗 token，例如：
   - `html.dark-scheme` / `html[data-color-scheme="dark"]` / `:root[style*="--scheme-type: dark"]` 与 `[data-theme="dark"]` 共用暗色变量块；或  
   - 按 README 已写的方案：帖内/侧栏底字边接 `--primary`/`--secondary`，状态色用 `dark-light-choose()`。  
2. 在有真实 shop_pm cooked 帖后再跑一轮 axe（本站暂无样本）。

### axe / role / aria / 旧卡 class / hover

| 项 | 结果 |
|---|---|
| 白名单双 class（markdown `div[class=mc-sys-card mc-sys-card--*]` / `span[class=mc-badge mc-badge--*]`） | tip 源码在；夹具双 class 选择器命中 `mc-sys-card--paid` / `--status` / `mc-badge--pending` |
| decorate 回补 role/aria | 源码：`role=article`（卡根）、`role=status`（事件行）、缩略图 `role=img`+`aria-label`、缺图 `aria-hidden`；夹具复现 article×4 / status×1 / img×1 |
| `.mc-sys-card__btn:hover` | 编译 CSS 含 `text-decoration: underline`；三主题 hover 实测均为 **underline** |
| axe（wcag2a/aa/22aa） | 见上表；无 card role 被剥的证据（夹具层） |

### 相对 S12

S12（Discourse 默认亮/暗状态色 AA + 白名单保留）在 tip `8f9bd00` 上：**亮全过；暗在补上 `data-theme` 桥后全过**；**未桥接时暗色观感错误（S13）**，需 cf-frontend 补挂点后再 spot-check。

---

## Spot-check · `6e1733f`（S9/S10 双 h1 / parts 跳级）· 2026-10-30 Asia/Shanghai

审计：cf-audit（只读）· 对象：`docs/design/round-2/` @ **`6e1733f`**（`cf/design-round2`，worktree `~/Projects/cf-design-round2-wt`）  
背景：feicode SSH:2222 拒连 / HTTPS 502，远端未推上；负责人改口 **直接看本地 tip**，不必等 origin。

### 确认

| 项 | 结果 |
|---|---|
| `git rev-parse HEAD` | `6e1733f242cd96a9ff4a2c49321e386f25e8f681`（`design: S9/S10 清商家双 h1 与 parts 标题跳级`） |
| 分支 | `cf/design-round2` · ahead origin 1（推送仍阻） |
| 方法 | `git archive` → `~/.cf-audit-bundle.tgz` → CopyToBox → `/workspace/cf-audit-tmp/a2` 只读跑 |

### selfcheck

round-2 `selfcheck.sh`：**全过**（含 S8 / 新 screen / tokens 字节一致）。点击区第 11 条在 box 无 Mac Chrome 路径，跳过实测（与既往一致）。

### axe · heading-order（本轮重点）

- 工具：puppeteer-core@23 + axe-core@4.10.2 + `/usr/bin/google-chrome`
- 19 屏 × mobile/desktop × light/dark = **76** 状态
- 汇总：**violations 空表**；`heading-order` **0**；serious/critical **0**
- 相对 `79a7f6b` 遗留的 moderate heading-order ×14：**已清零**

激活屏可见标题树（sr-only 屏名仍为唯一 h1）：

| 屏 | 树（要点） | 判定 |
|---|---|---|
| merchant-* / merchant-qr / inbox-unread | `h1[sr]` → inbox `h2` → PM 标题 **`h2`** → 侧栏 `h3`… | **S9 已关**（不再双 h1） |
| parts / parts2 / parts3 | `h1[sr]` → 区块 **`h2`**（parts2 侧栏再 `h3`） | **S10 已关**（不再 h1→h3） |
| aftersale-page | `h1` → `h2`×3（售后进度 / 关联订单 / 怎么退款） | S8 仍稳 |

### 残余

- axe moderate / serious / critical：**无**（本 tip 静态预览）
- 未关项仍有效：S11 hover 已在 fe `8f9bd00` 关；**S13** 暗色 `data-theme` 挂点仍待前端（见上一节 VM 实测）
- 本 tip 远端未推：服务恢复后由负责人代推 `6e1733f`；审计结论以本地 tip 为准

### 方法补充

- 未改业务稿；仅追加本小节到 `docs/design-audit/round-2/FIXES.md`（分支 `cf/audit-round2`）。

---

## Spot-check · S13 暗色挂点 · tip `423df96`（声称 `fd08917`）· 2026-10-30 Asia/Shanghai

审计：cf-audit（只读）· 对象：`cf/fe-batch1` worktree `~/Projects/cf-fe-batch1-wt`  
背景：feicode 拒推；前端报 `fd08917` / 0.4.1，本地 tip 已再 amend 为 **`423df96`**（同 message；`fd08917`/`260bade` 为同父 `8f9bd00` 的弃用 tip，非祖先）。

### 确认

| 项 | 结果 |
|---|---|
| 声称哈希 | `fd08917`（light-dark 初版） |
| **实际 tip** | **`423df961fc08074a8da08f0aeb666eb2a309edc3`** · `fe(batch1): S13 Discourse 暗色挂点桥接配色变量` · 0.4.1 |
| 分支 | `cf/fe-batch1` · ahead origin 1 |
| 新增 | `assets/stylesheets/common/cf-discourse-color-bridge.scss`；`plugin.rb` 在 tokens 之后、业务样式之前 `register_asset` |
| `cf-tokens.css` | **未改**（md5 `d0f6d4a1…` 与 design round-2 tokens 一致） |
| VM `plugins-src` | bridge 源码 md5 与 tip 一致；**stylesheet-cache 仍是旧包**（无 bridge / 无 `light-dark`），未兑现「VM 编译已过」的缓存产物 |

### 对照 round2 README

| README | tip `423df96` |
|---|---|
| Discourse：底/字/边接 `--primary`/`--secondary`（及 low/medium） | **是**（bridge `:root`） |
| 状态色 `dark-light-choose()` | **运行时等价用 CSS `light-dark()`**（注释说明：插件 CSS 只编一次，Sass `dark-light-choose` 会烤死亮档；Discourse 该函数确按编译期 `$primary/$secondary` 亮度二选一） |
| 挂件仍 `[data-theme]` / prefers | **是**（未改 tokens 生成物） |
| 不依赖 `[data-theme=dark]` 吃 Discourse 暗色 | **卡底/正文：是；状态色：否（见残余）** |

### 夹具方法（同 8f9bd00 复审）

- 复用 VM 已拉的 `color_definitions` Dark#13 / light-default + 旧编译插件 CSS，**追加** tip bridge（纯 CSS，无需再编 Sass）
- 目录：`docs/design-audit/round-2/screens/vm-s13-423df96/`（fixture / measure.json / 六张 PNG）
- 工具：puppeteer-core@23 + axe-core@4.10.2 + Mac Chrome；不写库、不部署

### 观感与 AA

| 场景 | 卡底 | 状态徽章 | 徽章字色 AA | axe |
|---|---|---|---|---|
| light（Discourse light-default，无 data-theme） | 白 `#fff` | 亮档（设计） | 全 PASS（≥5.57） | **color-contrast×3**（链接，见下） |
| dark（Dark#13 + `data-theme=dark`） | 暗 `#222`（`--secondary`） | **暗档**（light-dark 暗值 / 与 token 暗表同色） | 全 PASS（≥6.68） | link-in-text-block×1（夹具链，非生产必现） |
| **dark-gap**（Dark#13 **不加** data-theme） | **暗 `#222`（白卡已消）** | **仍亮档浅底深字**（「亮色徽章」） | 字色仍 PASS | 无 color-contrast；link-in-text-block×1 |

**dark-gap 残余根因：** `cf-tokens.css` 的 `:root` 写死 `color-scheme:light`（及 `--csstools-color-scheme--light:initial`），盖掉 Discourse Dark#13 的 `color-scheme:dark`。bridge 的 `light-dark()` 因此在无 `data-theme` 时仍取亮档。卡底/正文因直接 `var(--secondary)/var(--primary)` 已随配色表变暗，不受影响。

**亮色链接回归（bridge 引入）：** `--cf-color-text-link: var(--tertiary)` → light-default `#0088cc` 相对白底 **3.89:1**（原 token `#2b58c4` 约 6.3+）。三条 `.mc-sys-card__btn` / `.cf-link`。

### 建议（仍不改 Discourse 配色表 / 不改 tokens 生成物语义）

1. **S13 收尾（前端）**：在 bridge 于 tokens 之后恢复 scheme 跟随，例如  
   `color-scheme: var(--scheme-type, light);`  
   并视需要同步 `--csstools-color-scheme--light`，使无 `data-theme` 的 Dark#13 下 `light-dark()` 走暗档（消「亮色徽章」）。
2. **链接色**：bridge 不要把 `--cf-color-text-link` 绑到 Discourse `--tertiary`（或仅暗色绑），保留 token 链接色以免亮底 AA 回退。
3. VM：清/重编 `stylesheet-cache` 后再目测；当前缓存仍无 bridge。
4. tip 对外请报 **`423df96`**（勿再报 `fd08917`）。

### 判定

- **S13 主诉「白卡」：已关**（Dark#13 无 data-theme 时卡底随 `--secondary`）。
- **S13 「亮色徽章」+ 亮链 AA：未关** → 记 **S13b**，等前端补 bridge 后再 spot-check。
- 挂件 `data-theme` 路径未回归（tokens 未改）。

### 方法补充

- 仅追加本小节到 `docs/design-audit/round-2/FIXES.md`；夹具目录未强制入库。feicode 通后由负责人代推本审计 tip。

---

## Spot-check · S13b · tip `829987b`（0.4.2）· 对照 README `945b68a` · 2026-10-30 Asia/Shanghai

审计：cf-audit（只读）· 对象：`cf/fe-batch1` worktree `~/Projects/cf-fe-batch1-wt`  
对照：`cf/design-round2` README tip **`945b68a`**（worktree `~/Projects/cf-design-round2-wt`）  
背景：feicode 拒推；前端报 tip `829987b` / 0.4.2；以本地 HEAD 为准。

### 确认

| 项 | 结果 |
|---|---|
| **实际 tip** | **`829987b1973f117ef1caf7ef737db8b60ef25114`** · `fe(batch1): S13b 松 color-scheme 锁并修链接 AA` · **0.4.2** |
| 声称 vs 实际 | **一致**（非上次 `fd08917`→amend `423df96` 的错报） |
| 分支 | `cf/fe-batch1` · ahead origin **2**（含未推 `423df96`） |
| 改动文件 | `cf-discourse-color-bridge.scss`、`plugin.rb`（version 0.4.1→0.4.2） |
| `cf-tokens.css` | **未改**（md5 `d0f6d4a1…` = design round-2 `tokens.css`） |
| bridge 声称 | `color-scheme: var(--scheme-type, light)`；`--cf-color-text-link: light-dark(#2b58c4, #93b0f5)`（不再 `var(--tertiary)`）→ **源码属实** |

### 对照 README `945b68a`

| README | tip `829987b` |
|---|---|
| Discourse 状态色运行时 `light-dark(亮,暗)` | **是**（bridge 保留；色值取 tokens 两档） |
| SCSS `dark-light-choose()` 会烤死 | **是**（bridge 注释 + 未用该函数） |
| bridge 跟站点 `color-scheme`，勿让 tokens `:root{color-scheme:light}` 盖住 | **是**（bridge 覆盖为 `var(--scheme-type, light)`；Dark#13 的 `--scheme-type: dark`） |
| tokens 生成物不动 | **是** |
| 挂件仍 `[data-theme]` / prefers | **是**（tokens `[data-theme=dark]` 仍在） |
| 亮底链接勿绑 `--tertiary` | **是**（改回 token `light-dark`） |

### 夹具方法（同 S13 / 8f9bd00）

- 复用 VM `color_definitions` light-default / Dark#13 + 旧编译插件 CSS，**替换** tip bridge 为 `829987b` 源码后追加
- 目录：`docs/design-audit/round-2/screens/vm-s13b-829987b/`（fixture / measure.json / 六张 PNG；未强制入库）
- 工具：puppeteer-core@23 + axe-core@4.10.2 + Mac Chrome；不写库、不部署
- 三主题：`light` / `dark`（+data-theme）/ **`dark-gap`（Dark#13 不加 data-theme）** × mobile/desktop

### 观感与 AA

| 场景 | 卡底 | `color-scheme` | 状态徽章 | 徽章字色 AA | axe color-contrast |
|---|---|---|---|---|---|
| light（无 data-theme） | 白 `#fff` | light | 亮档（设计） | 全 PASS（≥5.57） | **0**（链色已修） |
| dark（Dark#13 + data-theme） | 暗 `#222` | dark | 暗档 | 全 PASS（≥6.68） | 0 |
| **dark-gap**（Dark#13 **不加** data-theme） | **暗 `#222`** | **dark**（S13b 前为 light） | **暗档**（不再亮底浅标） | 全 PASS（≥6.68） | 0 |

**相对 `423df96` / S13b 前：**

| 项 | `423df96` | `829987b` |
|---|---|---|
| dark-gap `color-scheme` | light（tokens 锁死） | **dark**（跟 `--scheme-type`） |
| dark-gap 徽章 | 亮档浅底深字（如 warning `#fbf3e5`/`#80500a`） | **暗档**（如 warning `#2b2214`/`#e3ad62`，ratio 7.77） |
| 亮底链接 | `--tertiary` ≈ `#08c` → **3.89 FAIL**；axe color-contrast×3 | token `#2b58c4` → **6.37 PASS**；color-contrast **0** |

亮底链接抽样（desktop/light，相对卡底）：`.mc-sys-card__btn` / `.cf-link` → `rgb(43,88,196)` = `#2b58c4`，**textOnCard 6.37 ≥4.5**。  
暗底链接（dark-gap）：`#93b0f5` on `#222` → **7.40**。  
axe 残余仅夹具 `link-in-text-block`×1（非生产必现；与既往一致）。

### 判定

- **S13b（亮色徽章 + 亮链 AA）：已关**
- S13 白卡（此前已关）+ S13b 一并收尾；挂件 `data-theme` 路径未回归
- 线上仍未部署（feicode 拒）；结论以本地 tip 为准
- tip 对外请报 **`829987b`**（0.4.2）；design README **`945b68a`** 一并进代推

### 方法补充

- 仅追加本小节到 `docs/design-audit/round-2/FIXES.md`；夹具目录未强制入库。feicode 通后由负责人代推本审计 tip（及 fe/design ahead）。

---

## Spot-check · S13b **线上** · digest `6f8dac12` · tip `829987b` · 2026-10-30 Asia/Shanghai

审计：cf-audit（只读）· 线上 `meta.cyberforums.com` 热拷后 stylesheet 重编  
对照：本地 tip **`829987b`** / README **`945b68a`** / 前次夹具 `vm-s13b-829987b`（FIXES `4801d4f`）  
背景：feicode 仍拒推；负责人热拷 hk + 强制重编；PM `/t/2593` 匿名 404 正常，本组用夹具+线上 CSS，不做登录。

### 线上证据

| 项 | 结果 |
|---|---|
| 首页 CSS digest | **`discourse-cyberforums-marketplace_6f8dac12bc1d585b2708845a052f36349c79d4b6.css`**（已非旧 `2aeb940…`） |
| hk 插件源 | `plugin.rb` **0.4.2**；bridge md5 **`188f4e93…`** = 本地 `829987b` |
| 编译 CSS 特征 | `color-scheme: var(--scheme-type, light)`；`--cf-color-text-link: light-dark(#2b58c4, #93b0f5)`；**无**把链接绑 `--tertiary` |
| 方法 | 线上 digest CSS + 既有 Dark#13 `color_definitions` 夹具（`d-dark.css` tertiary `#099dd7`）；puppeteer-core@23 + axe-core@4.10.2；**不加** `data-theme` 的 dark-gap |

### 观感与 AA（desktop；与本地 `829987b` 对齐）

| 场景 | 卡底 | `color-scheme` | 徽章 | 徽章字色 AA | 链接 on 卡 | axe color-contrast |
|---|---|---|---|---|---|---|
| light | 白 `#fff` | light | 亮档 | ≥5.57 PASS | `#2b58c4` **6.37** | 0 |
| dark（+data-theme） | 暗 `#222` | dark | 暗档 | ≥6.68 PASS | `#93b0f5` **7.40** | 0 |
| **dark-gap**（Dark#13 **不加** data-theme） | **暗 `#222`** | **dark** | **暗档**（warning `#2b2214`/`#e3ad62` ratio 7.77） | **≥6.68 PASS** | `#93b0f5` **7.40** | 0 |

亮底链接抽样：`.mc-sys-card__btn` / `.cf-link` → `rgb(43,88,196)` = `#2b58c4`，textOnCard **6.37 ≥4.5**。  
axe 残余仅夹具 `link-in-text-block`×1（与既往本地一致，非 color-contrast）。

### 与本地结论

| 对照 | 线上 digest `6f8dac12` |
|---|---|
| 本地 tip `829987b` S13b 已关 | **对齐**（卡底/暗档徽章/亮链 AA 数字一致） |
| README `945b68a`（跟 scheme / light-dark / tokens 不动） | **对齐** |
| 差距 | 无功能差距；仅交付通道：线上已热拷生效，git 远端 tip 仍待 feicode 代推 |

### 判定

- **S13b 线上：已关**（Dark#13 无 data-theme：卡底暗 + 徽章暗档 AA≥6.68 + 亮链 AA 6.37）
- 登录态 PM 视觉未做（群内不可登录；匿名 PM 404 正常），若需，1:1 另开
- forum-embed B / 其它线不在本小节

### 方法补充

- 仅追加本小节到 `docs/design-audit/round-2/FIXES.md`；夹具/截图未强制入库。feicode 通后由负责人代推本审计 tip。

---

## Spot-check · 登录态店铺 PM（S14）· tip `43a2ba5`（0.4.3）· 对照 `829987b`（0.4.2）· 2026-10-30 Asia/Shanghai

审计：cf-audit（只读审计，仅记录核查结果，不触及业务代码与线上环境）  
**夹具推导，非真登录。** 版本标注：**插件 CSS/JS 取自 `43a2ba5`**（对照组取自 `829987b`，均 `git archive`）；**DOM 结构取自 VM 核心 `a4a98d5a`（2026.10.0）模板只读推导**；核心 CSS 与配色取自 VM 匿名 GET（`common_dfdb70e2`、`color_definitions` light-default / Dark#13 / WCAG Light / WCAG Dark / Dracula / Solarized Dark）。凡标「待复核」的条目可能受版本或夹具差异影响。

### 方法

- 插件 CSS：`cf-tokens.css` + 两份 SCSS，用 dart-sass 编译后，按 VM `frontend/asset-processor/postcss.js` 过一遍 `@csstools/postcss-light-dark-function` 和 `postcss-nesting`（与 Discourse 一致）。**管线校验：** 本地编译的 `829987b` 与 VM 编译的 `829987b`（`dfdb70e2`）跑同一套夹具，结果**完全一致**（badge/link/body/axe 全等）。
- 插件 JS：两份 initializer 原样加载（只去掉 `apiInitializer` 的 import），真实执行 `decorateMcCooked` / `syncCommercePmFlag` / `renderAside` / `collectTimeline` / `mountPanel`；commerce-context 用夹具 JSON（商家视角：客户 / 当前订单 #10077 处理中 / 2 条历史订单）。
- PM DOM：按 2026.10 `post.gjs` / `post/menu.gjs` / `menu/buttons/*` / `meta-data.gjs` / `small-action.gjs` / `a11y-heading.gjs` / `topic-map/index.gjs` 拼 6 楼（询商卡、small-action 邀请、文字回复、订单卡+事件行、system 付款/状态事件、买家回复带 reply-to-tab），帖子菜单按默认 `post_menu` / `post_menu_hidden_items`。
- Dark#13 **不加** `data-theme`；只换 color_definitions。
- 工具：puppeteer-core@23 + axe-core@4.10.2（wcag2a/aa/21a/21aa/22aa + best-practice）+ Mac Chrome。AA 抽样用前景/背景的合成色计算比值（徽章、链接、正文、侧栏、事件行）。
- 截图：`screens/pm-loggedin-43a2ba5/`（主四套 `merchant-{desktop,mobile}-{light,dark13}.png`，另有买家桌面两套、1024 宽一张、`measure.json`）；对照 `screens/pm-loggedin-829987b/`（另附 `measure-vmcss.json`，即 VM 编译 CSS 的对照结果）。

### tokens 生成物

| 项 | 结果 |
|---|---|
| `43a2ba5:assets/stylesheets/common/cf-tokens.css` vs `cf/design-round2` `3a54b94:docs/design/round-2/tokens.css` | **字节一致**（`cmp` 无差异；md5 `deab868a…`） |

### S14 三条核对

| # | 要求 | `829987b` | `43a2ba5` | 判定 |
|---|---|---|---|---|
| 1 | shop_pm 只藏点赞按钮和点赞计数；楼层号/时间保留；复制链接、编辑、删除、举报、书签都在 | `show-more` 被藏，编辑/删除/举报/书签**都看不到**；赞计数 `like-count` 仍可见 | 赞按钮与 `like-count` **都藏了**（0 可见）；`copy-link`×5、`show-more`×5（编辑/删除/举报/书签收在里面）、回复×5、`post-date`×5 可见 | **通过**（夹具层面）。附带：皮肤仍藏 `.post-info.edits`（已编辑标记）和 `user-title`，不在设计定的三条里，请设计确认是否保留（P2） |
| 2 | 侧栏标题改 h2，axe heading-order = 0 | h1→h3 · heading-order **1** | 标题树 `h1` → `h2` 侧栏×4 → `h2(sr)` 帖子… · heading-order **0**（13 个状态全为 0） | **通过** |
| 3 | bridge 的 `light-dark` 改为引用分名 token，不手写 hex；暗色不错位；AA 不低于 `829987b` | 手写 hex ×17 | bridge 规则里**无 hex**（只有注释提到函数名）；全部是 `light-dark(var(--cf-color-*-light), var(--cf-color-*-dark))`；Dark#13 不加 data-theme 时 `color-scheme: dark`，卡底 `#222`，徽章走暗档 | **通过**（数字见下表，与 `829987b` 完全持平） |

### AA（主四套，商家视角）

| 场景 | color-scheme | 徽章 min | 链接（卡片/侧栏） | 正文类最低值 | axe |
|---|---|---|---|---|---|
| 桌面·亮 | light | **5.57**（处理中）/ 待付款 6.21 / 已完成 5.63 / 已取消 6.76 | `#2b58c4` **6.37** / 侧栏底 6.00 | **2.80 ✗**（见 S15） | color-contrast×24、landmark-unique×1、region×1、target-size×9、aria-hidden-focus×1；**heading-order 0** |
| 桌面·Dark#13 | dark | **6.68** / 7.77 / 8.09 / 7.33 | `#93b0f5` **7.40** / 侧栏底 6.86 | 4.62 ✓ | link-in-text-block×1 + 同上核心项；**color-contrast 0、heading-order 0** |
| 移动·亮 | light | 5.57 | 6.37 | 2.80 ✗ | color-contrast×21、button-name×1 + 同上核心项；heading-order 0 |
| 移动·Dark#13 | dark | 6.68 | 7.40 | 4.62 ✓ | link-in-text-block×1、button-name×1 + 核心项；color-contrast 0、heading-order 0 |

与 `829987b` 对比：徽章、链接、正文**各数值完全一致**；axe 只少了 heading-order。  
用户自选配色（桌面·商家）：WCAG Dark 正文最低 4.77、AA 全过；Dracula 4.55 ✓；Solarized Dark 5.12 ✓；WCAG Light 有 2 处 4.48 ✗（事件行落在本人帖子的浅蓝底上）。徽章各配色都 ≥5.57（亮）/ ≥6.68（暗）。

axe 余项归属：`landmark-unique`（每楼 `post-menu-area` 的 aria-label 相同）、`aria-hidden-focus`（small-action 的 `p[aria-hidden]` 里有链接）、`target-size`（核心侧边栏链接、日期链接）都是 Discourse 核心模板带来的；`region` 和移动 `button-name` 是夹具里的页头/底部按钮没写全，属**夹具误差**；`link-in-text-block` 是正文里 Discourse 默认不加下划线的链接。以上都**不是插件问题**，均待复核。

### 新问题 · S15（P1，非本轮回归，自 `423df96` bridge 起就有）

bridge 把 `--cf-color-text-tertiary` 绑到 Discourse `--primary-medium`。在 light-default 下它是 `#919191`：白底 **3.15**、侧栏浅底 **2.97**、本人帖浅蓝底 **2.80**，都**不到 4.5**。受影响的有：事件行 `.cf-event__text/__time`、侧栏时间线时间列、卡片 meta（店名、「10-30 19:12 下单」）、历史订单日期，共 15 处，axe color-contrast×24 大多来自这里。token 原值 `#6b655d`（白底约 5.9）。Dark#13 下没有这个问题（4.62）。  
建议：tertiary 文字改为 `light-dark(var(--cf-color-text-tertiary-light), var(--cf-color-text-tertiary-dark))`，或至少改绑 `--primary-high`。以前几轮的抽样只覆盖徽章/链接/正文，**没有抽到 tertiary**，所以漏了，本轮补上。

### 视觉差异清单（对应 cf-frontend 15 条，夹具复现结果）

| 前端 # | 复现结果（`43a2ba5`） | 级别 | 需真登录 |
|---|---|---|---|
| 2/3/4 | 已由 S14 解决：`copy-link`、`show-more` 保留，赞和赞计数都已隐藏；阅读计数 `__read` 仍显示，核心色 `#bdbdbd`，对比度 1.88（核心问题，交设计决定藏不藏） | 无 / P2 | 是（hk 实际的 post_menu） |
| 5 | `.topic-map__contents .map` / `.topic-meta-data .poster` / `button.widget-button.like` / `.share` 在 2026.10 DOM 里**匹配 0 个**，是死选择器；浏览量/赞/用户统计 `.topic-map__stats` **仍可见** | P1 | 是 |
| 6 | `reply-to-tab`、`read-state`、桌面 timeline「1 / 6」都可见 | P1 | 是 |
| 7 | small-action 16px、左对齐、带头像图标；`.cf-event` 12px、居中、灰色。两套系统行**并存**，截图里能看出来 | P1 | 是 |
| 9 | 侧栏挂在 `#topic-title` 后、帖子之前，左对齐 18rem（290px），**不在右栏**；1024 宽时也**没有折叠控件**（无 aria-expanded）；**移动端**侧栏占 y153–903，首屏 844 全被侧栏占满，第一帖在 y919 | P1 | 是（桌面+移动） |
| 10 | 已由 S14 解决 | 无 | 否 |
| 11 | 自选配色见上；暗色系配色下徽章仍用固定暗档底（如 warning `#2b2214`），放在 Solarized `#002b36` / Dracula `#2d303e` 卡上色调不搭，但 AA 通过 | P2 | 是 |
| 12 | 已由 S14 解决 | 无 | 否 |
| 15 | 底部「其他消息」`.more-topics__container` 可见 | P2 | 是 |
| 1/8/13/14 | 夹具没法复现（hotfix 组件双挂、长 PM cloak、访客哈希、composer） | 待复核 | 是 |

### 设计已定、待前端实现后复核（负责人已同意）

- ① shop_pm 只藏点赞和计数，保留 copy-link、编辑、删除、举报、书签：**`43a2ba5` 已实现，夹具抽查通过**；真登录待复核。
- ② 侧栏标题统一用 h2：**`43a2ba5` 已实现，heading-order 0**。
- ③ bridge 的 light-dark 改为引用 token：**`43a2ba5` 已实现，无 hex**；S15 tertiary 那一项还没跟上。

### 对标打分（手机淘宝 IM / Intercom，及格 85）

**78 / 100（不及格）。** 卡片本身（询商卡、订单卡、徽章、链接）克制、不花哨，AA 稳定，这部分能拿 90 分左右。拖分的是页面层面：侧栏压在帖子上方、移动首屏被侧栏占满、两套系统行并存、论坛统计和时间轴噪音还在、亮色 tertiary 文字 AA 不过。  
「AI 味」：没有渐变、粗色条、大阴影。**轻度**问题有：侧栏里历史订单是带边框圆角的卡片，嵌在同样带边框圆角的侧栏里，形成「卡套卡」；侧栏小标题加了 letter-spacing 的「标签腔」。都是 P2。

### 判定

- **S14 抽查：通过**（三条全部落实；tokens 与 `3a54b94` 字节一致；AA 与 `829987b` 持平，heading-order 归零）。
- **可否部署：可以**。相对线上 `829987b` 没有回归，只改善。部署仍由负责人决定。
- 部署后需真登录复核：S14 ①（hk 实际 post_menu / hidden items）、#5 #6 #7 #9 #11 #15，以及 S15（亮色 tertiary AA，P1，建议下一批修）。

### 必须真登录才能确认的项

hk 实际的 `post_menu` / `post_menu_hidden_items`；hotfix 主题组件 id=45 是否双挂；长 PM 的 cloak 与皮肤开关是否稳定；commerce-context 真实返回（访客哈希、vendor_orders）；composer 与预览；本人帖浅蓝底是否真的存在（2026.10 的 current-user 样式）；用户自选配色的实际可选范围。

### 偏离与写入记录（如实）

- 本轮在收到改计划前，已对 **VM** 做过以下写入（未碰 hk/生产）：① 把 `829987b` 的 `plugin.rb` 和 `cf-discourse-color-bridge.scss` 同步到 `~/discourse-dev/plugins-src/…`（原 0.4.1 文件备份在 `~/discourse-dev/cfa-bak-20261030/`），清了 stylesheet 缓存，VM 现在编译出的是 `829987b`（`dfdb70e2`）；② 用 rails runner 建了夹具：用户 `cfa_buyer`、`cfa_merchant`（密码随机，仅 VM 内），群组 `shop-cfa-demo`，PM topic 8「【cfa 夹具】…」，打开了 VM 站点设置 `cyberforums_marketplace_pm_commerce_sidebar_enabled=true`；③ 在 `/src/tmp/` 下留了 `cfa-inspect.rb`、`cfa-fixture.rb`、`cfa-fixture.pw`。**之后没有再写 VM**；本节结论全部来自静态夹具，没有用到上述 VM 数据。是否回滚由负责人定。

### 方法补充

- 本次只追加本小节到 `FIXES.md`；截图逐个文件入库（主四套 × 两个 tip）。

---

## 附录：VM 夹具与回滚 · 2026-10-30 Asia/Shanghai

**负责人决定：VM 上的数据保留不动，留给前端复现用；VM 不再加任何东西，也不回滚。** 本节只做记录，下面的回滚步骤仅为文字说明，**未执行**。

背景：以下写入发生在「改用只读静态夹具」的计划变更**之前**（约 18:57–19:00），负责人已确认保留。对象是 Parallels VM `wenpai`（10.211.55.16）上的 `~/discourse-dev`，**未碰 hk/生产**。

### 1. 插件文件备份（19:17 后经 Mac `ssh wenpai ls -la` 只读核对）

备份目录：`~/discourse-dev/cfa-bak-20261030/`（即 `/home/parallels/discourse-dev/cfa-bak-20261030/`）

| 备份文件 | md5 | 对应 VM 原路径 |
|---|---|---|
| `plugin.rb`（`# version: 0.4.1`） | `1e6fbd3f…` | `~/discourse-dev/plugins-src/discourse-cyberforums-marketplace/plugin.rb` |
| `cf-discourse-color-bridge.scss` | `85fede73…` | `~/discourse-dev/plugins-src/discourse-cyberforums-marketplace/assets/stylesheets/common/cf-discourse-color-bridge.scss` |

备份目录里只有这两个文件。容器内对应路径是 `/src/plugins/discourse-cyberforums-marketplace/…`（符号链接到 `plugins-src`）。

### 2. VM 插件版本

VM 插件现在是 **0.4.2**：从 **0.4.1** 同步了 `829987b` 的上面两个文件（`plugin.rb` md5 `aeae068b…`，bridge md5 `188f4e93…`）。插件的其他文件当时已经和 `829987b` 一致，没有改动。同步后清了 stylesheet 缓存，VM 编译出的插件 CSS digest 是 `dfdb70e2`。**注意：不是 `43a2ba5`（0.4.3）。**

### 3. 夹具数据（rails runner `tmp/cfa-fixture.rb`，约 19:00 写入）

| 类型 | 内容 |
|---|---|
| 用户 | `cfa_buyer`（林小雨）、`cfa_merchant`（文派示例店·客服）。已激活、已批准，TL1；邮箱 `@cfa-fixture.invalid`。**密码只在 VM 里，本文不记录。** |
| 群组 | `shop-cfa-demo`（full_name「文派示例店」，`cfa_merchant` 为 owner，公开、所有人可 PM） |
| PM | **topic 8**「【cfa 夹具】WP 多站点内容同步插件 Pro 咨询」，**共 5 楼**（1 买家询商卡 / 2 商家回复 / 3 商家订单卡+事件行 / 4 system 付款与状态事件 / 5 买家回复），收件方为 `cfa_merchant` 和 `shop-cfa-demo` |
| 站点设置 | `cyberforums_marketplace_pm_commerce_sidebar_enabled` = **true**（原值 **false**，写入前的 runner 输出和插件默认值都是 false） |

`cyberforums_marketplace_chat_api_base` 和 `cyberforums_marketplace_chat_proxy_token` **没有改**。所以 VM 上的侧栏接口仍然取不到上游数据，侧栏会显示读取失败或空态；前端复现以侧栏空态为准。

### 4. 临时文件

- VM 容器内：`/src/tmp/cfa-inspect.rb`、`/src/tmp/cfa-fixture.rb`、`/src/tmp/cfa-fixture.pw`（宿主机路径 `~/discourse-dev/discourse/tmp/`；`.pw` 和 `fixture.rb` 权限 600）
- 另外，Mac 上也留了一份 `/tmp/cfa-fixture.pw`（造数据时生成的同一密码），回滚时一起删掉

### 5. 回滚步骤（仅说明，未执行；需负责人另行批准）

1. **还原文件并清样式缓存**：把备份目录里的 `plugin.rb` 和 `cf-discourse-color-bridge.scss` 拷回第 1 节表中的原路径。在容器里清 `tmp/stylesheet-cache` 和 `public/uploads/stylesheet-cache`，再用 rails runner 执行 `Stylesheet::Manager.cache.clear` 和 `Stylesheet::Manager.clear_plugin_cache!`，然后确认 `/latest` 引用的插件 CSS digest 已经变化，版本回到 0.4.1。
2. **删除夹具数据**：用 rails runner 依次删除：
   - topic 8：`PostDestroyer` 删除，或 `Topic.find(8).destroy` 后清理 posts
   - 群组 `shop-cfa-demo`：`Group.find_by(name: "shop-cfa-demo").destroy`
   - 用户 `cfa_buyer`、`cfa_merchant`：用 `UserDestroyer` 删除，删除前先确认没有其他帖子
3. **站点设置改回原值**：`SiteSetting.cyberforums_marketplace_pm_commerce_sidebar_enabled = false`。
4. **删除临时文件**：删掉 VM 的 `/src/tmp/cfa-inspect.rb`、`cfa-fixture.rb`、`cfa-fixture.pw`，以及 Mac 上的 `/tmp/cfa-fixture.pw`（**已由负责人删除（2026-10-30）**）；备份目录 `~/discourse-dev/cfa-bak-20261030/` 在确认回滚无误后再删。

### 备注

- 以上写入都发生在计划变更之前，负责人已定**保留**，供前端复现登录态 PM 时使用。
- S14 抽查的结论只来自静态夹具（见上一节），**没有用到这些 VM 数据**。

---

## 0.4.4 复审 d3c1aa4 · `cf/fe-batch1` `43a2ba5..d3c1aa4`（插件 0.4.4）· 2026-10-30 Asia/Shanghai

审计：cf-audit（只读审计；**没动 VM**，没有开 bin/dev、没有登录、没有改设置；不写 hk、不部署）  
规范基线：**`cf/design-round2` `e5636ca`**（父 `9275572`）`docs/design/round-2/spec-s15-s18.md`。e5636ca 已把 S16 网格改成只用 `html:has(#cyberforums-mc-commerce-aside)`，并补了「网格生效条件」和「shop_pm 判定」，与 `601a349` 一致，所以偏离 1 不再算偏离。  
对象：`60fd4e7`（S15–S18 + P2）、`601a349`（S16 网格只在侧栏挂上时生效）、`d3c1aa4`（前端截图 26 张、README、`probe-results.json` / `narrow-results.json`）。

### 结论：90/100，通过（及格 85）。无 P0、无 P1；P2 共 6 条，不阻塞

| 项 | 分 | 说明 |
|---|---|---|
| 信息层级 | 18/20 | 桌面右栏 + 侧栏下方时间轴，摘要条一行「客户与订单 #10077 [处理中] ¥199.00」。扣分：失败态桌面只有一节，跟摘要条文字不同（「当前订单 / 读取 Woo 订单失败。」对「订单信息 / 读取失败」），能看懂，但两处措辞没对齐 |
| 对比度 | 20/20 | S15 tertiary：亮色最低 **4.75**，暗色最低 **4.52**（都在缩略图「无图」占位底上），其余 ≥5.12；失败字 danger 亮 6.68、暗 6.63；重试链接亮 6.00、暗 6.86；焦点环 `--tertiary` 在条底上 ≥3:1 |
| 无障碍 | 17/20 | 标题顺序 H1 → 侧栏 H2 → 楼层 H2，侧栏没有 h3；toggle 的 aria-expanded / aria-controls 正确，Tab 能走到，`:focus-visible` 时有 2px 焦点环；S17 藏掉的元素也不在读屏树里。axe 的命中**都不在插件节点上**。扣分见 P2-1、P2-2、P2-3 |
| 质感对标（淘宝 IM / Intercom） | 22/25 | 没有渐变、粗色条、大阴影、营销式实心按钮；摘要条有 Intercom 侧栏折叠的克制感；S17 去掉噪音后楼层只剩时间、复制链接、更多、回复。扣分：历史订单仍是卡里套卡、小标题有 letter-spacing「标签腔」（上轮遗留 P2） |
| 移动 | 13/15 | 条高 44（= `--cf-hit-touch`），首屏先给正文（第一帖 y≈209，前端实测 y=330）。扣分：条上「重试」点区 50×24（P2-3）；前端截图缺暗色展开态和手机普通 PM 对照（P2-6，本审夹具已补） |

### 重点 1 · 侧栏与摘要条（通过）

| 检查 | 前端 VM 实测（`probe-results.json`） | 审计夹具（本节截图 / `measure.json`） | 判定 |
|---|---|---|---|
| ≥68rem 右栏 320px | 列 `720.56px 320px`，侧栏 x=1080 w=320，时间轴在侧栏下方 | 同：`"posts side" "posts timeline"`，aside 320 宽，时间轴 y 在侧栏底下 | ✓ |
| 57.8125–68rem（1024） | `"side timeline" "posts timeline"`，条 587×46，时间轴 x=917 | 同（587×46） | ✓ |
| <57.8125rem（手机） | `"side" "posts"`，条 367×44 | 同；正文紧接条下 | ✓ |
| aria-expanded 切换 | false → true → false，正文区随之显隐 | 点击后 true，展开区 h2 正确（商家：客户 / 当前状态 / 事件 / 历史订单；买家：当前订单 / 事件），再点回 false | ✓ |
| 可聚焦 + 焦点可见 | 前端没测 | **真键盘 Tab** 能走到 toggle / 重试，`:focus-visible` 为 true，`box-shadow: 0 0 0 2px`（亮 `#0088cc`、暗 `#099dd7`），截图 `focus-*.png` | ✓ |
| 侧栏没挂时不留空右栏 | 404：`"posts timeline"`，正文宽 852 | 404 与普通 PM：`"posts timeline"`，正文 852 | ✓（符合 e5636ca） |
| 挂载点 | `.container.posts` 第一个子元素 | 同（`firstChild: true`） | ✓ |
| 标题顺序 | H1 → 侧栏 H2 → 楼层 H2，无 h3 | 同；手机收起时侧栏 H2 不在可见树里（`display:none`），展开后才出现，顺序不变 | ✓ |
| 重试后焦点 | 留在 aside 内的重试按钮 | 同（`inAside: true`，接口确实重新请求了一次） | ✓ |

### 重点 2 · 失败态只在 shop_pm（通过）

- 判定与 e5636ca 一致：`isShopPm()` = `html.mc-commerce-pm` 或 `.cooked [data-mc-event]` / `[data-mc-card]`，帖子流晚到时最多再等 10×150ms。**前端 README「偏离 / 待定」第 4 条已写明**这个判定，也写了「前端拿不到 `shop-` 前缀」。
- 普通 PM 不挂：前端 VM 模拟（`data-mc-`→`data-zz-`，502）不挂；审计夹具桌面、手机 × 买家、商家都不挂，网格保持核心原样，S17 的皮肤也没有误套到普通 PM 上（点赞、阅读、统计都照常显示）。
- 文案：条上「订单信息　读取失败　重试」，无箭头，toggle 设了 disabled；桌面一节「当前订单 / 读取 Woo 订单失败。/ 重试」。
- 对比度：失败字亮 6.68、暗 6.63；重试亮 6.00、暗 6.86。
- aria：aside 的 label 是「订单信息」，摘要条有 `role="status"`。问题见 P2-1、P2-2。

### 重点 3 · S17 楼层噪音（通过）

| | 前端 VM（装了 reactions，topic 8） | 审计夹具（核心点赞 + reactions 两种都放） |
|---|---|---|
| 该藏的 | `.topic-map__contents` 2/0、`.discourse-reactions-actions` 3/0、`.who-read` 5/0、`.read-state` 5/0；核心点赞、阅读按钮在 VM 上不渲染（0/0） | 10 条全是 **0 可见**：`.post-action-menu__double-button` 3/0、`__like` 3/0、`__like-count` 3/0、`.double-button:has(__read)` 5/0、`.who-read` 5/0、`.read-state` 1/0、`.reply-to-tab` 1/0、`.discourse-reactions-actions` 5/0、`.names .user-title` 1/0、`.topic-map__contents` 1/0 |
| 该留的 | 楼层时间、复制链接、更多、回复、用户名 5/5；参与者、其他消息、时间轴、`.cf-event` 都可见 | 同为 5/5；**「已编辑」`.post-info.edits` 1/1 可见**（P2 保留，夹具上已验证）；`.new-user` 规则已删 |
| 读屏 | 前端没测 | 无障碍树里找不到「点赞 / 阅读者 / 读过的人 / 浏览量 / 回复给」（`display:none !important`，读屏也跟着隐藏）；普通 PM 里这些都还在，说明没有误伤 |

藏法用的是 `display:none !important`，作用域只有 S14 那三条，没有误伤要留的东西。`.discourse-reactions-actions` 整块都藏了，reactions 的计数也一起藏掉，符合 S14「点赞按钮 + 计数」的定案。

### S15 tertiary（通过）

前端实测（`getComputedStyle`）和审计夹具一致：`--cf-color-text-tertiary` = `light-dark(#6b655d, #a0978b)`。亮色最低 4.75（`#6b655d` 在 `#e9e9e9` 上），暗色最低 **4.52**（`#a0978b` 在 `#313131` 上，只有「无图」占位字），都 ≥4.5。余量很小，**以后换缩略图底色时要复算**。

### 截图是否齐

前端 26 张：桌面 / 手机 × 亮 / 暗 × 买家 / 商家 × 空态 / 失败态 **四套齐**；另有 1024 宽 4 张、手机亮色展开 2 张、404 共 2 张、普通 PM 2 张。缺：暗色展开态、手机普通 PM、正常有订单态（后者待真实数据）。本审夹具补了暗色展开、手机普通 PM 和正常态（夹具数据），见 `screens/fe-batch1-d3c1aa4/`。

### 待真实数据（不扣分）

S18 核心 small-action、「已编辑」、头衔、新用户名、「回复给」、核心点赞 / 阅读按钮、正常有订单态，VM 夹具里都没有。**审计夹具旁证**（2026.10 模板推导，不是真实登录）：small-action 12px、tertiary、居中，跟 `.cf-event` 一样，头像 0 可见；已编辑可见；头衔、回复给、核心点赞 / 阅读都 0 可见；正常态摘要条「客户与订单 #10077 [处理中] ¥199.00」，展开后四节 h2 都对。仍要等真实数据复核。

### 修改项

**P0**：无。  
**P1**：无。  
**P2**（不阻塞，下一批顺手做）：

1. **失败态摘要条是一个 disabled button，里面套了 `role="status"`**（e5636ca 规范就是这么写的，前端照着做了）。读屏只读出「订单信息，按钮，不可用」，「读取失败」不在按钮名里；disabled 的按钮也让人以为能点。建议（cf-design 定）：失败态条改成不可交互的 `div`，`读取失败` 单独做 status。
2. **失败态的播报不稳**：`role="status"` 是跟内容一起插进页面的，重试时又把整个 aside 换掉，多数读屏不会播报。桌面上条被隐藏，正文区的「读取 Woo 订单失败。」没有 live 属性，所以桌面完全不播报。建议：aside 外面放一个常驻的 live region，或者只更新文字，不整块替换。
3. **条上「重试」点区 50×24**（`--cf-hit-min`），过了 WCAG 2.5.8（24px），但手机条高 44，淘宝 IM 的点区标准是 44。建议 <68rem 时 `.cf-side__retry { min-height: var(--cf-hit-touch) }`。
4. **失败态措辞两处没对齐**：条上是「订单信息 / 读取失败」，桌面一节是「当前订单 / 读取 Woo 订单失败。」。建议 cf-design 统一一种。
5. **长 PM 被 cloak 时可能判不出 shop_pm**：`:has` 已经保证网格没问题，但如果正文卡片不在 DOM 里、`html.mc-commerce-pm` 又丢了，502 失败态就不会挂。概率低，记录在案，等真实长串复核。
6. **前端证据缺口**：没有暗色展开态、手机普通 PM 对照，也没测焦点环。本审夹具已补，下一轮前端截图请带上。
- 上轮遗留（P2，不变）：历史订单卡里套卡；侧栏小标题的 letter-spacing。

### 证据与局限

- **前端证据**：`cf/fe-batch1` `d3c1aa4:docs/fe/s15-s18-20261030/`（26 张 png、README、`probe-results.json`、`narrow-results.json`），只读 `git archive`；来源是 VM 核心 `a4a98d5a`，接口在浏览器里拦截打桩。
- **审计夹具**：`screens/fe-batch1-d3c1aa4/`（16 张截图 + `measure.json` + `run.js`）。插件 CSS 用 `d3c1aa4` 的 `cf-tokens.css` + 两份 SCSS，dart-sass 编译后再过 postcss 的 light-dark / nesting；核心 CSS 和配色用上轮从 VM 匿名 GET 拿到的 `common_dfdb70e2`、light-default / Dark #13；DOM 沿用上轮 2026.10 模板推导的 6 楼，另补了 reactions 和 who-read；JS 是 `d3c1aa4` 的两份 initializer（只去掉 `apiInitializer`），**真实走 `load()` / `mountError()` / `isShopPm()`**，只给 `fetch` 打桩（200 正常 / 200 空 / 502 / 404）。工具：puppeteer-core 23 + **axe-core 4.14.0** + Chrome 155（box），共 44 个状态。
- axe 余项都不是插件的：`aria-hidden-focus`（small-action 的 `p[aria-hidden]`，核心）、`color-contrast`（核心时间轴日期、楼层时间 `#919191`，本人帖里的核心链接）、`target-size`（核心）、`region` / 手机 `button-name`（夹具页头）、暗色 `link-in-text-block`（核心正文链接）。插件节点命中 **0**。
- 夹具没法证明的：真实 hk 的 post_menu 和 reactions 版本、真实长 PM 的 cloak、真实订单数据、用户自选配色。WCAG Light / Dark、Dracula、Solarized 这轮**没有重跑**（S15 只换了 tertiary 映射，暗档值沿用上轮抽算）。
- 过程记录：第一次跑夹具时，tar 带进来的 macOS `._*` 文件被当成配色表加载，Discourse 变量全空（焦点环一度显示为 none）。删掉后重跑，本节数字都来自重跑结果。

---

## 0.4.5 复查 96f9e2a+d1056c6 · S16 P2 1–4 · 2026-11-02 Asia/Shanghai

审计：cf-audit（只读；**没动 VM**，没有开 bin/dev、没有登录、没有改设置；范围限于只读核查，不触及线上环境）  
规范基线：**`cf/design-round2` `c2f87a8`** `docs/design/round-2/spec-s15-s18.md`「失败态（读屏与文案）」。design HEAD `6703705` 只在文案表加了卡/列表失败句，以及「商家后台可以写 Woo」；侧栏失败结构、播报、点区、买家链接与 `c2f87a8` 相同。  
对象：`cf/fe-batch1` **`96f9e2a`**（`cyberforums-commerce-pm-sidebar.js` / `.scss` / `plugin.rb` **0.4.5**）+ **`d1056c6`**（前端 `docs/fe/s16-error-20261102/`）。上轮 0.4.4 复审 **`9eb4bc6`**（90/100，P2×6）。

### 结论：94/100，通过。P2-1～4 关闭；两处焦点断点过；买家链接「查看订单详情」过。无 P0、无 P1

| 项 | 0.4.4 | 本轮 | 说明 |
|---|---|---|---|
| 信息层级 | 18/20 | 19/20 | 桌面/手机失败文案已统一为「订单信息 / 订单信息读取失败。」。扣 1：本轮无 Discourse VM，楼层标题层级未重测 |
| 对比度 | 20/20 | 20/20 | 未改 token；失败 danger 字与重试链沿用 0.4.4 |
| 无障碍 | 17/20 | 19/20 | P2-1/2/3 夹具关闭（无 disabled、两个常驻 live、重试 ≥44）。扣 1：无 VM axe |
| 质感对标 | 22/25 | 22/25 | 失败态仍是文字按钮，无实心大钮。上轮遗留（卡套卡、letter-spacing）未动 |
| 移动 | 13/15 | 14/15 | 手机重试 50×44（min 44）。扣 1：P2-6 暗色展开 / 手机普通 PM 仍缺（规范写只记录） |

相对 0.4.4 的 +4 来自 P2-1～4 与买家链接，不是新功能。

### 必核（HANDOFF §6 / §12）

| 项 | 结果 | 证据 |
|---|---|---|
| P2-1 失败态不再是 disabled 按钮套 status | **关**。toggle 常驻、失败时 `display:none`，无 `disabled`。status 在两个 `.cf-side__live` 上 | 桌面/手机 `toggle.vis=false`，`disabledCount=0`；HTML 有 `.cf-side__toggle` 无 ` disabled` |
| P2-2 重试不重建 aside / live | **关**。`sameAside=true` `sameLives=true`；只改 `textContent` 和 `.cf-side__content` | 桌面/手机重试成功夹具 |
| P2-3 重试点区 ≥44×44 | **关**。桌面可见重试 **44×44**，手机 **50×44**；CSS `min-block-size/min-inline-size: var(--cf-hit-touch)` | `measure.json` `desktop-error` / `mobile-error` |
| P2-4 文案统一 | **关**。两处 live 都是「订单信息读取失败。」；`aria-label`「订单信息」；无「读取 Woo 订单失败」 | 源码 + 夹具 live 文本 |
| 两处焦点断点 | **过**。重试成功后：1440 焦点在内容第一个 `h2.cf-side__title`（「当前订单」，`tabindex=-1`）；390 焦点在 `.cf-side__toggle`（`aria-expanded=false`） | `desktop-retry-success` / `mobile-retry-success` |
| 「查看订单详情」 | **过**。买家成功态链接文案即此；商家仍「在 Woo 后台查看」；买家 DOM 无 Woo | `renderAside` 契约 + 重试成功后 `links=["查看订单详情"]` |

同一时刻只有一个 live 可见：桌面 `side-status`，手机 `bar-status`。重试焦点环 `0px 0px 0px 2px rgb(43, 88, 196)`。`retryLock`：进行中连点两次，`fetch_n=1`。

### 修改项

**P0**：无。  
**P1**：无。  
**P2**（不阻塞；本轮按规范 **不处理** 5、6）：

1. ~~失败态摘要条 disabled 按钮套 status~~ **已关（0.4.5）**。
2. ~~重试整块换 aside、桌面不播报~~ **已关（0.4.5）**。
3. ~~条上「重试」50×24~~ **已关（0.4.5）**。桌面 44×44，手机 50×44。
4. ~~失败措辞两处不一致 / 买家「在 Woo 查看」~~ **已关（0.4.5）**。
5. **长 PM 被 cloak 时可能判不出 shop_pm**（0.4.4 原文）：`:has` 管网格；若正文卡片不在 DOM 且 `html.mc-commerce-pm` 丢失，502 失败态不挂。规范写只记录。本轮无 VM 长串，**仍记录**。
6. **前端证据缺口**：0.4.5 补了失败态焦点环和暗色失败截图（`d1056c6`）；本审补了重试成功两处焦点截图。仍缺暗色展开态、手机普通 PM 对照。规范写只记录。
- 上轮遗留（不变）：历史订单卡里套卡；侧栏小标题 letter-spacing。

### 证据与局限

- **前端证据**（只读）：`cf/fe-batch1` `96f9e2a` 三文件 + `d1056c6` `docs/fe/s16-error-20261102/`。审计本机重跑 `check.mjs` 全 PASS、`layout.py` `fails=[]`。
- **审计夹具**：`docs/design-audit/round-2/s16-045-20261102/`（`recheck.mjs` / `recheck.py` / `measure.json` / 6 张 png）。JS 去掉 `apiInitializer` 后在 Chromium 里真实走 `bindPanel` → `load({retry:true})` → `upsertPanel` → `focusAfterRetrySuccess`；`fetch` 在页内打桩（`file://` 拦不到 Playwright route）。工具：Node 23.11、sass、pipx playwright 1.64、Chromium。
- **没测**：Discourse VM 真 PM、hk 线上 0.4.5（尚未部署）、cloak 长串、axe 重跑、用户自选配色。
- 过程：第一次用 Playwright `page.route` 拦 `fetch`，`file://` 夹具匹配不到，live 停在「正在重新读取订单信息…」。改成页内 `window.fetch` stub 后重跑，本节数字都来自这一次。

