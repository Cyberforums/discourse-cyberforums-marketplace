"""Merchant 3-column inbox, customer sidebar, and PM thread."""
from .primitives import (
    ICON,
    LONG,
    event,
    inquiry_card,
    kv,
    L,
    order_card,
    order_list,
    order_row,
    skel,
    status,
    tag,
    thumb,
    uid,
)
from .widget_pages import composer, quick_replies, steps, timeline, TIMELINE

# ---------- ④ 商家三栏（Discourse PM） ----------
INBOX = [
    ("aftersale", "chen.m", "售后", "这单里的字体包想退掉，可以吗？", "09:41", 1, True),
    ("presales", "访客 · 7f3a9c", "售前", "想做一个中英双语站，插件怎么搭配比较好？预算 500 以内，最好今天能给个方案", "09:30", 1, True),
    ("order", "lin_dev", "订单", "昨晚付的款，授权码还没收到，麻烦看下。", "09:20", 0, True),
    ("inquiry", "xiaowang", "询商", "另外有没有教育优惠？", "昨天", 2, True),
    ("inquiry", "zhou_wp", "询商", "你：单站版可以随时升级多站，差价补齐即可。", "昨天", 0, False),
    ("order", "访客 · 2b91e0", "订单", "你：授权码已重新发送，请查收邮箱。", "10-27", 0, False),
]


def inbox(current="inquiry", state="ok", nounread=True):   # unread 字段未补前不显示角标
    head = ('<header class="cf-inbox__head" data-mc-part="inbox-head"><h2 class="cf-inbox__title">店铺私信</h2>'
            '<div class="cf-inbox__filters" role="group" aria-label="筛选">'
            '<button class="cf-inbox__filter" type="button" aria-pressed="false">待回复 4</button>'
            '<button class="cf-inbox__filter" type="button" aria-pressed="true">全部</button></div></header>')
    if state == "empty":
        body = '<div class="cf-inbox__msg" data-mc-part="inbox-empty"><p>还没有私信。买家从挂件或论坛发起咨询后会出现在这里。</p></div>'
    elif state == "error":
        body = ('<div class="cf-inbox__msg cf-inbox__msg--error" data-mc-part="inbox-error"><p>收件箱读取失败。</p>'
                '<button class="cf-textbtn cf-textbtn--link" type="button">重试</button></div>')
    elif state == "loading":
        one = f'<li><span class="cf-inbox__row cf-inbox__row--skeleton" aria-hidden="true"><span class="cf-avatar cf-inbox__avatar cf-skeleton-box"></span>{skel("m")}{skel("s")}{skel("l")}</span></li>'
        body = f'<ul class="cf-inbox__list" data-mc-part="inbox-list" aria-busy="true">{one * 4}</ul><p class="cf-visually-hidden">收件箱加载中</p>'
    else:
        items, seen = [], False
        for kind, name, label, ex, t, unread, pending in INBOX:
            cur = ""
            if kind == current and not seen:
                cur, seen = ' aria-current="page"', True
            un = (f'<span class="cf-inbox__unread" data-mc-part="unread">{unread}<span class="cf-visually-hidden"> 条未读</span></span>' if (unread and not nounread) else "")
            pd = tag("待回复", "warning", "pending") if pending else ""
            items.append(f'''<li><a class="cf-inbox__row" href="#" data-mc-part="inbox-row" data-mc-thread="{kind}"{cur}>
        <span class="cf-avatar cf-inbox__avatar" aria-hidden="true">{name[0]}</span>
        <span class="cf-inbox__who"><span class="cf-inbox__name">{name}</span><span class="cf-inbox__kind">{label}</span></span>
        <time class="cf-inbox__time">{t}</time>
        <span class="cf-inbox__excerpt" data-mc-part="excerpt" title="{ex}">{ex}</span>
        <span class="cf-inbox__flags">{un}{pd}</span>
      </a></li>''')
        lis = "".join(items)
        body = f'<ul class="cf-inbox__list" data-mc-part="inbox-list">{lis}</ul>'
    return f'<nav class="cf-inbox" data-mc-part="inbox" data-mc-state="{state}" aria-label="店铺私信收件箱">{head}{body}</nav>'


MSIDE = {   # 历史订单来自 vendor-orders，已排除当前订单（F5）
    "inquiry": dict(user="xiaowang", email="x***@example.com", kind=("询商", "inquiry"), current=None,
                    timeline=[("10-29 21:30", "发起咨询", "inquire", None), ("10-29 21:30", "带商品快照", "product_ctx", None)],
                    orders=[("on-hold", "10102", "WooCommerce 微信支付网关", 1, "¥89.00", "10-26"),
                            ("refunded", "9950", "古腾堡区块合集", 1, "¥59.00", "10-02")]),
    "order": dict(user="lin_dev", email="l***@example.org", kind=("订单", "order"), current=("10088", "processing", "¥199.00"),
                  timeline=[("10-29 21:38", "发订单卡", "order_card", "pending"), ("10-29 21:42", "已付款", "order_paid", "processing")],
                  orders=[("completed", "10035", "SEO 结构化数据插件", 1, "¥39.00", "10-12"),
                          ("failed", "9961", "图片压缩插件", 1, "¥19.90", "10-05")]),
    "aftersale": dict(user="chen.m", email="c***@example.net", kind=("售后", "aftersale"), current=("10064", "completed", "¥318.00"),
                      esc=("pending", "10-30 09:41"),
                      timeline=[("10-28 09:58", "发订单卡", "order_card", "pending"), ("10-28 10:00", "已付款", "order_paid", "processing"),
                                ("10-28 10:35", "状态更新为「已完成」", "status_changed", "completed")],
                      orders=[("cancelled", "10045", LONG, 1, "¥129.00", "10-02")]),
}


def merchant_side(topic, sid, guest=False, orders_state="ok"):
    c = MSIDE[topic]
    if guest:
        who = '<span data-mc-part="buyer-guest">访客 · <span class="cf-side__hash">7f3a9c</span></span>'
        ident = "加盐邮箱哈希（前 6 位）"
    else:
        user = c["user"]
        who = f'<a class="cf-link" href="#" data-mc-part="buyer-user">@{user}</a>'
        ident = "论坛用户"
    em = c["email"]
    email = f'<span data-mc-part="email-masked">{em}</span>'
    kl, kc = c["kind"]
    cur = kv("会话类型", kl)
    esc = c.get("esc")
    if esc:
        cur += kv("售后进度", "处理中")
    if c["current"]:
        no, code, amt = c["current"]
        cur += kv("订单号", f"#{no}", True) + kv("订单状态", status(code)) + kv("实付", amt, True)
        extra = '<a class="cf-link" href="#woo-admin-order" data-mc-action="view">在 Woo 后台查看</a>'
    else:
        extra = '<p class="cf-side__empty">这次咨询还没有关联订单。</p>'
    if orders_state == "ok":
        hist = order_list("".join(order_row(*o, compact=True, merchant=True) for o in c["orders"]), label="历史订单")
    elif orders_state == "empty":
        hist = order_list(state="empty-merchant")
    else:
        hist = order_list(state="error")
    buyer = kv("买家", who) + kv("标识", ident) + kv("邮箱", email, True)
    tl = timeline(c["timeline"])
    return f'''<aside class="cf-side" id="{sid}" data-mc-part="side" aria-label="客户与订单">
  <section class="cf-side__section" data-mc-part="side-buyer"><h3 class="cf-side__title">客户</h3><dl class="cf-side__facts">{buyer}</dl></section>
  <section class="cf-side__section" data-mc-part="side-current"><h3 class="cf-side__title">当前状态</h3><dl class="cf-side__facts">{cur}</dl>{extra}</section>
  <section class="cf-side__section" data-mc-part="side-timeline"><h3 class="cf-side__title">事件</h3>{tl}</section>
  <section class="cf-side__section" data-mc-part="side-orders"><h3 class="cf-side__title">该客户在本店的历史订单</h3>{hist}</section>
</aside>'''


def pm_post(name, role, time, body):
    r = f'<span class="cf-pm-post__role" data-mc-part="role">{role}</span>' if role else ""
    return f'''<li class="cf-pm-post" data-mc-part="pm-post">
      <p class="cf-pm-post__meta"><span class="cf-avatar cf-avatar--sm" aria-hidden="true">{name[0]}</span><span class="cf-pm-post__name">{name}</span>{r}<time class="cf-pm-post__time">{time}</time></p>
      <div class="cf-pm-post__body" data-mc-part="pm-body">{body}</div>
    </li>'''


HINT = ('<p class="cf-pm__hint" data-mc-part="pm-hint">改单、退款请在 Woo 后台处理，处理后的状态会自动同步到这里。'
        '</p>')


def pm_conf(topic):
    if topic == "inquiry":
        stock = tag("有货", "success", "stock", ' data-mc-stock="instock"')
        ctx = (f'<div class="cf-pm-ctx" data-mc-part="ctx-product" data-mc-product="1201">{thumb("sm")}<div class="cf-pm-ctx__info">'
               f'<p class="cf-pm-ctx__title">WP 多站点内容同步插件 Pro</p><p class="cf-pm-ctx__meta"><span class="cf-pm-ctx__price">¥199.00</span>{stock}'
               '<span data-mc-part="snapshot">快照 10-29 21:30 · 价格以商品页为准</span></p></div><a class="cf-link" href="#">查看商品</a></div>')
        stream = (pm_post("xiaowang", "买家", "10-29 21:30", inquiry_card())
                  + pm_post("文派示例店", "商家（你）", "10-29 21:33", "<p>支持 6.6，已在 6.6.2 上测过。单站授权可以在后台自助换绑一次域名。</p>")
                  + pm_post("xiaowang", "买家", "10-29 21:35", "<p>现在下单今天能拿到授权码吗？</p>")
                  + pm_post("xiaowang", "买家", "10-29 21:36", "<p>另外有没有教育优惠？</p>"))
        return dict(crumb="私信 · 询商", title="咨询：WP 多站点内容同步插件 Pro", buyer="xiaowang", ctx=ctx, stream=stream, hint="",
                    peek='询商 · 无关联订单')
    if topic == "order":
        ctx = ""   # F5：不再置顶当前订单，流内订单卡 + 右栏当前状态已足够
        stream = (pm_post("lin_dev", "买家", "10-29 21:38", order_card("processing", no="10088", time="10-29 21:38", merchant=True))
                  + '<li class="cf-pm__events">' + event("order_paid", "10088", "已付款", "10-29 21:42", "processing") + "</li>"
                  + pm_post("lin_dev", "买家", "10-30 09:20", "<p>昨晚付的款，授权码还没收到，麻烦看下。</p>"))
        return dict(crumb="私信 · 订单", title="订单咨询：WP 多站点内容同步插件 Pro", buyer="lin_dev", ctx=ctx, stream=stream, hint=HINT,
                    peek="#10088 " + status("processing") + " · ¥199.00")
    c2 = order_card("completed", no="10064", item="中文字体包 · 思源宋体商用授权", count=3, amount="¥318.00", time="10-28 09:58", nothumb=True, merchant=True)
    ctx = steps("pending")
    stream = (pm_post("chen.m", "买家", "10-28 09:58", c2)
              + '<li class="cf-pm__events">' + event("order_paid", "10064", "已付款", "10-28 10:00", "processing")
              + event("status_changed", "10064", "状态更新为「已完成」", "10-28 10:35", "completed") + "</li>"
              + pm_post("chen.m", "买家", "10-30 09:41", "<p>这单里的字体包想退掉，可以吗？</p>"))
    return dict(crumb="私信 · 售后", title="售后咨询：中文字体包 · 思源宋体商用授权", buyer="chen.m", ctx=ctx, stream=stream, hint=HINT,
                peek="售后处理中 · #10064 " + status("completed"))


def merchant_pm(topic, sid):
    c = pm_conf(topic)
    i = uid("cf-pm-input")
    ctx_html = f'<div class="cf-pm__context" data-mc-part="topic-context">{c["ctx"]}</div>' if c["ctx"] else ""
    return f'''<section class="cf-pm" data-mc-surface="shop-pm" data-mc-topic="{topic}" aria-label="店铺私信（精简皮肤）">
  <header class="cf-pm__head" data-mc-part="pm-head">
    <div class="cf-pm__headrow">
      <a class="cf-link cf-mc__back" href="#" data-mc-part="back-inbox">{ICON["back"]}收件箱</a>
      <div class="cf-pm__headmain"><p class="cf-pm__crumb">{c["crumb"]}</p><h2 class="cf-pm__title">{c["title"]}</h2></div>
      <button class="cf-btn cf-btn--outline cf-mc__sidetoggle" type="button" aria-expanded="false" aria-controls="{sid}" data-mc-part="side-toggle">客户与订单</button>
    </div>
    <p class="cf-pm__peek" data-mc-part="side-peek">{c["peek"]}</p>
  </header>
  {ctx_html}
  <ol class="cf-pm__stream" data-mc-part="pm-stream">{c["stream"]}</ol>
  <form class="cf-pm__composer" data-mc-part="pm-composer" onsubmit="return false">
    <label class="cf-visually-hidden" for="{i}">回复</label>
    <input id="{i}" class="cf-pm__input" placeholder="回复 @{c["buyer"]}…" />
    <button class="cf-btn cf-btn--send" type="submit">发送</button>
  </form>
  {c["hint"]}
</section>'''


def merchant(topic):
    sid = uid("mc-side")
    return f'''<div class="cf-mc" data-mc-surface="merchant-pm" data-mc-topic="{topic}">
  <header class="cf-mc__bar" data-mc-part="mc-bar"><span class="cf-mc__brand">Cyberforums</span><span>私信 › 店铺收件箱</span><span class="cf-mc__whoami">文派示例店 · 商家</span></header>
  <div class="cf-mc__cols">{inbox(topic)}{merchant_pm(topic, sid)}{merchant_side(topic, sid)}</div>
</div>'''
