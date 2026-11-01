# 0.4.5 S16 复查夹具（cf-audit · 2026-11-02）

独立复查 `cf/fe-batch1` `96f9e2a`+`d1056c6`，对照 `cf/design-round2` `c2f87a8` 失败态节。不改插件、不连 Discourse、不部署。

```bash
FE_ROOT=~/Projects/cf-fe-batch1-wt node recheck.mjs
~/.local/pipx/venvs/playwright/bin/python recheck.py
```

`measure.json` 与 png 是本次跑出来的证据。`harness.*` / `tokens.css` / `cf045-browser.js` 由 `recheck.mjs` 生成，不入库。
