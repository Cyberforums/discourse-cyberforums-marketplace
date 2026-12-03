"""Round-2 screens: quick replies, offline notices, and unread inbox filters."""
from .layout import cell, frame, grid
from .merchant import INBOX, inbox, merchant_side, pm_conf, pm_post
from .primitives import ICON, event, inquiry_card, L, order_card, order_rail, status, tag, uid
from .widget_pages import SHOP_SUB, composer, convo, msg, widget_shell

# ---------- round-2 · 分隔线 / 角标 / 快捷回复 / 离线通知 / 未读 ----------
def thread_sep(text, kind="reply"):
    """kind=reply|order；居中克制分隔，不用色块。"""
    return (f'<p class="cf-thread-sep" data-mc-part="thread-sep" data-mc-sep="{kind}" role="separator">'
            f'<span class="cf-thread-sep__text">{text}</span></p>')


def launcher(unread=0):
    badge = ""
    if unread:
        badge = (f'<span class="cf-launcher__badge" data-mc-part="unread">{unread}'
                 f'<span class="cf-visually-hidden"> 条未读</span></span>')
    return (f'<button class="cf-launcher" type="button" data-mc-part="launcher" aria-label="打开店铺会话">'
            f'<span class="cf-launcher__label">咨询商家</span>{badge}</button>')


def qr_panel(state="list"):
    """商家快捷回复浮层（店铺级）。变量仅 {订单号} {商品名}。"""
    if state == "empty":
        body = ('<p class="cf-qr__empty" data-mc-part="qr-empty">还没有快捷回复。</p>'
                '<button class="cf-textbtn cf-textbtn--link" type="button" data-mc-part="qr-manage">去管理</button>')
    elif state == "manage":
        body = ('<p class="cf-qr__note" data-mc-part="qr-note">每店最多 30 条。可用变量：'
                '<code class="cf-qr__var">{订单号}</code>、<code class="cf-qr__var">{商品名}</code>。'
                '替换失败时保留原文，并在插入处标黄提示。</p>'
                '<p class="cf-qr__count" data-mc-part="qr-count">已用 4 / 30</p>'
                '<button class="cf-textbtn cf-textbtn--link" type="button">返回列表</button>')
    else:
        rows = [
            ("授权码已发", "您好，订单 {订单号} 的授权码已发到下单邮箱，请查收。"),
            ("教育优惠", "教育优惠需提供有效学生证，审核通过后补差价升级。"),
            ("发货时效", "付款后约 10 分钟内自动发送；若超时请回复本对话。"),
            ("变量失败示例", "关于「{商品名}」与「{未知变量}」的说明如下。"),
        ]
        lis = "".join(
            f'<li><button class="cf-qr__item" type="button" data-mc-part="qr-item">'
            f'<span class="cf-qr__item-title">{t}</span>'
            f'<span class="cf-qr__item-body">{b}</span></button></li>'
            for t, b in rows
        )
        body = (f'<ul class="cf-qr__list" data-mc-part="qr-list">{lis}</ul>'
                '<div class="cf-qr__foot"><span class="cf-qr__count" data-mc-part="qr-count">4 / 30</span>'
                '<button class="cf-textbtn cf-textbtn--link" type="button" data-mc-part="qr-manage">管理</button></div>')
    return (
        f'<div class="cf-qr" data-mc-part="qr-panel" data-mc-state="{state}" role="dialog" aria-label="快捷回复">'
        f'<div class="cf-qr__head"><p class="cf-qr__title">快捷回复</p>'
        f'<button class="cf-iconbtn" type="button" aria-label="关闭快捷回复">{ICON["back"]}</button></div>'
        f'{body}</div>'
    )


def merchant_composer_with_qr(buyer="xiaowang", qr_state="list", warn=False):
    i = uid("cf-pm-input")
    warn_html = ""
    val = ""
    if warn:
        val = "关于「WP 多站点内容同步插件 Pro」与「{未知变量}」的说明如下。"
        warn_html = (
            '<p class="cf-qr__warn" data-mc-part="qr-warn" data-mc-tone="warning" role="status">'
            '有变量未能替换，已保留原文（标黄）。请改成 {订单号} 或 {商品名}，或删掉该段。</p>'
        )
    panel = qr_panel(qr_state)
    return (
        f'<div class="cf-pm__composer-wrap" data-mc-part="pm-composer-wrap">'
        f'{panel}'
        f'<form class="cf-pm__composer" data-mc-part="pm-composer" onsubmit="return false">'
        f'<div class="cf-composer__tools">'
        f'<button class="cf-iconbtn" type="button" aria-label="快捷回复" aria-expanded="true" data-mc-part="qr-toggle">{ICON["order"]}</button>'
        f'</div>'
        f'<label class="cf-visually-hidden" for="{i}">回复</label>'
        f'<textarea id="{i}" class="cf-pm__input cf-pm__input--area" rows="2" placeholder="回复 @{buyer}…">{val}</textarea>'
        f'<button class="cf-btn cf-btn--send" type="submit">发送</button>'
        f'</form>{warn_html}</div>'
    )


def screen_merchant_qr():
    """N2 商家快捷回复（店铺级）。"""
    sid = uid("mc-side")
    c = pm_conf("inquiry")
    stream = c["stream"]
    pm = (
        f'<section class="cf-pm" data-mc-surface="shop-pm" data-mc-topic="inquiry" aria-label="店铺私信（精简皮肤）· 快捷回复">'
        f'<header class="cf-pm__head" data-mc-part="pm-head">'
        f'<div class="cf-pm__headrow">'
        f'<a class="cf-link cf-mc__back" href="#" data-mc-part="back-inbox">{ICON["back"]}收件箱</a>'
        f'<div class="cf-pm__headmain"><p class="cf-pm__crumb">{c["crumb"]}</p><h2 class="cf-pm__title">{c["title"]}</h2></div>'
        f'<button class="cf-btn cf-btn--outline cf-mc__sidetoggle" type="button" aria-expanded="false" aria-controls="{sid}" data-mc-part="side-toggle">客户与订单</button>'
        f'</div>'
        f'<p class="cf-pm__peek" data-mc-part="side-peek">{c["peek"]}</p>'
        f'</header>'
        f'<div class="cf-pm__context" data-mc-part="topic-context">{c["ctx"]}</div>'
        f'<ol class="cf-pm__stream" data-mc-part="pm-stream">{stream}</ol>'
        f'{merchant_composer_with_qr("xiaowang", "list", warn=True)}'
        f'</section>'
    )
    manage = frame(qr_panel("manage"), "cf-preview__frame--thread")
    empty = frame(qr_panel("empty"), "cf-preview__frame--thread")
    shell = (
        f'<div class="cf-mc" data-mc-surface="merchant-pm" data-mc-topic="inquiry">'
        f'<header class="cf-mc__bar" data-mc-part="mc-bar"><span class="cf-mc__brand">Cyberforums</span>'
        f'<span>私信 / 快捷回复</span><span class="cf-mc__whoami">文派示例店 · 商家</span></header>'
        f'<div class="cf-mc__cols">{L(inbox("inquiry", nounread=False), "店铺私信收件箱（快捷回复）")}'
        f'{pm}{L(merchant_side("inquiry", sid), "客户与订单（快捷回复）")}</div></div>'
    )
    return grid([
        cell("商家三栏 · 输入区打开快捷回复（插入 + 变量失败标黄）", frame(shell), wide=True),
        cell("快捷回复 · 空态", empty),
        cell("快捷回复 · 管理说明（每店 ≤30）", manage),
    ])


def email_template():
    return (
        '<div class="cf-mail" data-mc-part="mail-preview" aria-label="离开后通知邮件预览">'
        '<p class="cf-mail__meta">触发：挂件超过 2 分钟无心跳视为已离开；商家回复或订单事件后 10 分钟仍未读才发；同会话 30 分钟内合并。</p>'
        '<div class="cf-mail__card">'
        '<p class="cf-mail__from">文派示例店</p>'
        '<p class="cf-mail__subject">你有 2 条新回复 · 订单 #10077 已付款</p>'
        '<p class="cf-mail__body">离开期间，商家回复了 1 条，另有 1 条订单动态。打开会话查看详情。</p>'
        '<p class="cf-mail__actions"><a class="cf-link" href="#">打开会话</a></p>'
        '<p class="cf-mail__foot">这是服务通知，不是营销邮件。你可在店铺会话里关闭邮件提醒。</p>'
        '</div></div>'
    )


def screen_offline():
    """N1 离线通知：角标、已读分隔、订单动态分隔、邮件预览。"""
    thread = (
        f'<p class="cf-daychip" data-mc-part="daychip">昨天 21:36</p>'
        f'{msg("mine", "好的，我去拍。", "21:36")}'
        f'{thread_sep("你离开后商家回复了 1 条", "reply")}'
        f'{msg("theirs", "付款后 10 分钟内自动发到邮箱；若没收到回复本对话即可。", "09:12")}'
        f'{thread_sep("订单 #10077 已付款", "order")}'
        f'{event("order_paid", "10077", "已付款", "09:15", "processing")}'
        f'{thread_sep("订单 #10077 状态更新为「已完成」", "order")}'
        f'{event("status_changed", "10077", "状态更新为「已完成」", "09:27", "completed")}'
    )
    qr = [("invoice", "开发票"), ("view", "查看订单")]
    w = widget_shell(convo(thread, qr), top=order_rail("ok", 3), thread="order", sub="", label="离开后重开")
    entry = (
        '<div class="cf-offline-entry" data-mc-part="offline-entry">'
        f'{launcher(2)}'
        '<p class="cf-page__note">页面加载时读取未读数；不常驻轮询。角标显示未读条数。</p>'
        '</div>'
    )
    return grid([
        cell("挂件入口 · 未读角标", frame(entry)),
        cell("重新打开 · 商家回复分隔 + 订单动态分隔", frame(w), wide=True),
        cell("离开后通知邮件（静态预览）", frame(email_template()), wide=True),
    ])


def inbox_filtered(mode="unread"):
    """mode=unread|pending|all；含标为已读 / 已处理。"""
    filters = [
        ("unread", "未读 3", mode == "unread"),
        ("pending", "待回复 4", mode == "pending"),
        ("all", "全部", mode == "all"),
    ]
    btns = "".join(
        f'<button class="cf-inbox__filter" type="button" data-mc-filter="{k}" '
        f'aria-pressed="{"true" if on else "false"}">{lab}</button>'
        for k, lab, on in filters
    )
    head = (
        '<header class="cf-inbox__head" data-mc-part="inbox-head"><h2 class="cf-inbox__title">店铺私信</h2>'
        f'<div class="cf-inbox__filters" role="group" aria-label="筛选">{btns}</div></header>'
    )
    tools = (
        '<div class="cf-inbox__tools" data-mc-part="inbox-tools">'
        '<button class="cf-textbtn cf-textbtn--link" type="button" data-mc-part="mark-read">标为已读</button>'
        '<button class="cf-textbtn cf-textbtn--link" type="button" data-mc-part="mark-done">标为已处理</button>'
        '</div>'
    )
    items = []
    for kind, name, label, ex, t, unread, pending in INBOX:
        if mode == "unread" and not unread:
            continue
        if mode == "pending" and not pending:
            continue
        un = (
            f'<span class="cf-inbox__unread" data-mc-part="unread">{unread}'
            f'<span class="cf-visually-hidden"> 条未读</span></span>' if unread else ""
        )
        pd = tag("待回复", "warning", "pending") if pending else ""
        items.append(
            f'<li><a class="cf-inbox__row" href="#" data-mc-part="inbox-row" data-mc-thread="{kind}">'
            f'<span class="cf-avatar cf-inbox__avatar" aria-hidden="true">{name[0]}</span>'
            f'<span class="cf-inbox__who"><span class="cf-inbox__name">{name}</span>'
            f'<span class="cf-inbox__kind">{label}</span></span>'
            f'<time class="cf-inbox__time">{t}</time>'
            f'<span class="cf-inbox__excerpt" data-mc-part="excerpt" title="{ex}">{ex}</span>'
            f'<span class="cf-inbox__flags">{un}{pd}</span></a></li>'
        )
    mode_label = {"unread": "未读", "pending": "待回复", "all": "全部"}[mode]
    lis = "".join(items) or (
        '<li><div class="cf-inbox__msg" data-mc-part="inbox-empty"><p>没有符合筛选的会话。</p></div></li>'
    )
    return (
        f'<nav class="cf-inbox" data-mc-part="inbox" data-mc-state="ok" '
        f'aria-label="店铺私信收件箱（{mode_label}）">{head}{tools}'
        f'<ul class="cf-inbox__list" data-mc-part="inbox-list">{lis}</ul></nav>'
    )


def screen_inbox_unread():
    """N3 未读 / 待回复筛选 + 中栏新消息分隔。"""
    sid = uid("mc-side")
    c = pm_conf("order")
    i = uid("cf-pm-input")
    stream = (
        c["stream"]
        + f'<li class="cf-pm__events">{thread_sep("新消息", "reply")}</li>'
        + pm_post("lin_dev", "买家", "09:28", "<p>刚又看了下邮箱，还是没有，麻烦再发一次。</p>")
    )
    pm = (
        f'<section class="cf-pm" data-mc-surface="shop-pm" data-mc-topic="order" aria-label="店铺私信（精简皮肤）· 未读">'
        f'<header class="cf-pm__head" data-mc-part="pm-head">'
        f'<div class="cf-pm__headrow">'
        f'<a class="cf-link cf-mc__back" href="#" data-mc-part="back-inbox">{ICON["back"]}收件箱</a>'
        f'<div class="cf-pm__headmain"><p class="cf-pm__crumb">{c["crumb"]}</p><h2 class="cf-pm__title">{c["title"]}</h2></div>'
        f'<button class="cf-btn cf-btn--outline cf-mc__sidetoggle" type="button" aria-expanded="false" aria-controls="{sid}" data-mc-part="side-toggle">客户与订单</button>'
        f'</div>'
        f'<p class="cf-pm__peek" data-mc-part="side-peek">{c["peek"]}</p>'
        f'</header>'
        f'<ol class="cf-pm__stream" data-mc-part="pm-stream">{stream}</ol>'
        f'<form class="cf-pm__composer" data-mc-part="pm-composer" onsubmit="return false">'
        f'<label class="cf-visually-hidden" for="{i}">回复</label>'
        f'<input id="{i}" class="cf-pm__input" placeholder="回复 @lin_dev…" />'
        f'<button class="cf-btn cf-btn--send" type="submit">发送</button>'
        f'</form>{c["hint"]}</section>'
    )
    shell = (
        f'<div class="cf-mc" data-mc-surface="merchant-pm" data-mc-topic="order">'
        f'<header class="cf-mc__bar" data-mc-part="mc-bar"><span class="cf-mc__brand">Cyberforums</span>'
        f'<span>私信 / 未读筛选</span><span class="cf-mc__whoami">文派示例店 · 商家</span></header>'
        f'<div class="cf-mc__cols">{inbox_filtered("unread")}{pm}'
        f'{L(merchant_side("order", sid), "客户与订单（未读）")}</div></div>'
    )
    return grid([
        cell("商家收件箱 · 未读筛选 + 标为已读 / 已处理；中栏「新消息」分隔", frame(shell), wide=True),
        cell("筛选 · 待回复", frame(inbox_filtered("pending"))),
        cell("筛选 · 全部（角标复用未读数）", frame(inbox_filtered("all"))),
    ])
