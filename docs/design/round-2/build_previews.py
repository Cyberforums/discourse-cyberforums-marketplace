#!/usr/bin/env python3
"""生成 direction-A.html（round-1 第二批）。
组件 DOM、class 与 data-mc-* 钩子是给 cf-frontend 的唯一标记契约；B / C 以后只换 direction-*.css。
字段按 ~/grokbot-memory/teams/cyberforums/API-CONTRACT-cf-woo-r1.md（负责人 10-30 00:35 确认）对齐。
用法：python3 build_previews.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from preview_lib import *  # noqa: E402, F401, F403


def page():
    secs = [
        ("inquiry", "mobile", "① 咨询商品（data-mc-thread=inquiry）", widget("inquiry")),
        ("aftersales", "mobile", "② 订单售后（data-mc-thread=order；进入售后后 thread_kind 变 aftersale）", widget("order")),
        ("presales", "mobile", "③ 售前留资（data-mc-thread=presales；无商品、无订单）", widget("presales")),
        ("presales-states", "desktop", "③ 留资表单 · 全部状态", presales_states()),
        ("merchant-inquiry", "desktop", "④ 商家三栏 · 询商私信（data-mc-topic=inquiry）", merchant("inquiry")),
        ("merchant-order", "desktop", "④ 商家三栏 · 订单私信（data-mc-topic=order）", merchant("order")),
        ("merchant-aftersale", "desktop", "④ 商家三栏 · 售后私信（data-mc-topic=aftersale）", merchant("aftersale")),
        ("post-qa", "mobile", "帖子 · 问答帖（data-mc-topic=qa）", topic_qa()),
        ("post-product", "mobile", "帖子 · 商品发布帖（data-mc-topic=product；商品卡由 JS 实时渲染）", topic_product()),
        ("post-discussion", "mobile", "帖子 · 普通讨论帖（data-mc-topic=discussion；Discourse 默认，只套 token）", topic_discussion()),
        ("my-orders", "mobile", "子页 · 我的订单", page_my_orders()),
        ("order-detail", "mobile", "子页 · 订单详情", page_order_detail()),
        ("aftersale-page", "mobile", "子页 · 售后", page_aftersale()),
        ("parts", "desktop", "组件与边缘态（一）", parts1()),
        ("parts3", "desktop", "帖子组件：商品卡各状态 / cooked 占位 / 问答未解决", parts3()),
        ("parts2", "desktop", "组件与边缘态（二）：订单行降级 / 收件箱 / 商家侧栏 / 售后进度", parts2()),
        ("merchant-qr", "desktop", "N2 商家快捷回复（店铺级；变量仅订单号与商品名）", screen_merchant_qr()),
        ("offline-notice", "desktop", "N1 离开后通知（角标 / 已读分隔 / 订单动态 / 邮件）", screen_offline()),
        ("inbox-unread", "desktop", "N3 未读与待回复（筛选 / 标已读已处理 / 新消息分隔）", screen_inbox_unread()),
    ]
    body = "\n".join(f'''<section class="cf-preview__section" data-mc-screen="{s}" data-mc-vp="{vp}">
    <h2 class="cf-preview__h">{t}</h2>
    <h1 class="cf-sr-only">{t.split("（")[0]}</h1>
    {h}
  </section>''' for s, vp, t, h in secs)
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-direction="A" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>方向 A · 货架 IM - Cyberforums 商务界面 round-2</title>
<script>if (new URLSearchParams(location.search).get("theme") === "dark") document.documentElement.setAttribute("data-theme", "dark");</script>
<link rel="stylesheet" href="tokens.css" />
<link rel="stylesheet" href="preview.css" />
<link rel="stylesheet" href="base.css" />
<link rel="stylesheet" href="direction-A.css" />
</head>
<body class="cf-preview">
<header class="cf-preview__bar">
  <div class="cf-preview__intro">
    <p class="cf-preview__kicker"><a class="cf-link" href="index.html">round-2 总览</a> · 方向 A · round-2</p>
    <h1 class="cf-preview__title">货架 IM</h1>
    <p class="cf-preview__desc">round-2：在方案 A 定稿上补 S8 / landmark，并新增快捷回复、离开后通知、未读筛选。克制、token、无 AI 味。</p>
  </div>
  <div class="cf-preview__tools">
    <span class="cf-preview__sample">示例数据</span>
    <button class="cf-btn cf-btn--outline" type="button" data-mc-action="theme">切换亮 / 暗</button>
    <button class="cf-btn cf-btn--outline" type="button" data-mc-action="viewport">桌面 / 移动宽度</button>
  </div>
</header>
<main class="cf-preview__stage" data-viewport="desktop">
{body}
</main>
{SCRIPT}
</body>
</html>
'''


if __name__ == "__main__":
    (HERE / "direction-A.html").write_text(page(), encoding="utf-8")
    print("wrote direction-A.html")
