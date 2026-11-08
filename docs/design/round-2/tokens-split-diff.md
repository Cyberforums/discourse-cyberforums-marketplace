# tokens 分名变量 前后对比（2026-10-30）

生成器 `build_tokens.py` 由 `tokens.json` 的 `color.light` / `color.dark` 派生 `--cf-color-<name>-light` / `-dark`，单独追加一个 `:root` 块（注释「供 Discourse light-dark() 引用」）。`tokens.json` 未改。基线为改动前 build 产物（重跑 build 与已提交内容无差异）。

| 生成物 | 声明数 前 | 后 | 现有声明变化 | 删除行 | 新增变量 |
|---|---|---|---|---|---|
| `docs/design/round-2/tokens.css` | 154 | 240 | 0 | 0 | 86 |
| `assets/stylesheets/common/cf-tokens.css` | 154 | 240 | 0 | 0 | 86 |

结论：两份生成物中，旧有的每个「选择器 × 变量」声明在新产物中全部存在且值相同（变化 0、删除行 0），diff 只有新增行；两份产物仍字节一致。

## 新增变量（86）

- `--cf-color-bg-canvas-dark`
- `--cf-color-bg-canvas-light`
- `--cf-color-bg-hover-dark`
- `--cf-color-bg-hover-light`
- `--cf-color-bg-muted-dark`
- `--cf-color-bg-muted-light`
- `--cf-color-bg-selected-dark`
- `--cf-color-bg-selected-light`
- `--cf-color-bg-subtle-dark`
- `--cf-color-bg-subtle-light`
- `--cf-color-bg-surface-dark`
- `--cf-color-bg-surface-light`
- `--cf-color-border-default-dark`
- `--cf-color-border-default-light`
- `--cf-color-border-focus-dark`
- `--cf-color-border-focus-light`
- `--cf-color-border-input-dark`
- `--cf-color-border-input-light`
- `--cf-color-border-strong-dark`
- `--cf-color-border-strong-light`
- `--cf-color-brand-border-dark`
- `--cf-color-brand-border-light`
- `--cf-color-brand-dark`
- `--cf-color-brand-hover-dark`
- `--cf-color-brand-hover-light`
- `--cf-color-brand-light`
- `--cf-color-brand-subtle-dark`
- `--cf-color-brand-subtle-light`
- `--cf-color-bubble-mine-bg-dark`
- `--cf-color-bubble-mine-bg-light`
- `--cf-color-bubble-mine-text-dark`
- `--cf-color-bubble-mine-text-light`
- `--cf-color-bubble-theirs-bg-dark`
- `--cf-color-bubble-theirs-bg-light`
- `--cf-color-bubble-theirs-text-dark`
- `--cf-color-bubble-theirs-text-light`
- `--cf-color-card-bg-dark`
- `--cf-color-card-bg-light`
- `--cf-color-card-border-dark`
- `--cf-color-card-border-light`
- `--cf-color-danger-bg-dark`
- `--cf-color-danger-bg-light`
- `--cf-color-danger-border-dark`
- `--cf-color-danger-border-light`
- `--cf-color-danger-fg-dark`
- `--cf-color-danger-fg-light`
- `--cf-color-info-bg-dark`
- `--cf-color-info-bg-light`
- `--cf-color-info-border-dark`
- `--cf-color-info-border-light`
- `--cf-color-info-fg-dark`
- `--cf-color-info-fg-light`
- `--cf-color-neutral-bg-dark`
- `--cf-color-neutral-bg-light`
- `--cf-color-neutral-border-dark`
- `--cf-color-neutral-border-light`
- `--cf-color-neutral-dot-dark`
- `--cf-color-neutral-dot-light`
- `--cf-color-neutral-fg-dark`
- `--cf-color-neutral-fg-light`
- `--cf-color-overlay-dark`
- `--cf-color-overlay-light`
- `--cf-color-success-bg-dark`
- `--cf-color-success-bg-light`
- `--cf-color-success-border-dark`
- `--cf-color-success-border-light`
- `--cf-color-success-fg-dark`
- `--cf-color-success-fg-light`
- `--cf-color-text-disabled-dark`
- `--cf-color-text-disabled-light`
- `--cf-color-text-link-dark`
- `--cf-color-text-link-light`
- `--cf-color-text-on-brand-dark`
- `--cf-color-text-on-brand-light`
- `--cf-color-text-primary-dark`
- `--cf-color-text-primary-light`
- `--cf-color-text-secondary-dark`
- `--cf-color-text-secondary-light`
- `--cf-color-text-tertiary-dark`
- `--cf-color-text-tertiary-light`
- `--cf-color-warning-bg-dark`
- `--cf-color-warning-bg-light`
- `--cf-color-warning-border-dark`
- `--cf-color-warning-border-light`
- `--cf-color-warning-fg-dark`
- `--cf-color-warning-fg-light`

## git diff --stat（提交前）

```
 assets/stylesheets/common/cf-tokens.css | 90 +++++++++++++++++++++++++++++++++
 docs/design/round-2/build_tokens.py     | 10 ++++
 docs/design/round-2/tokens.css          | 90 +++++++++++++++++++++++++++++++++
 3 files changed, 190 insertions(+)
```
