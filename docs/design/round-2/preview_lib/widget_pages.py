"""Customer chat widget, lead form, and standalone order/aftersale pages."""
from .primitives import (
    ICON,
    LONG,
    _n,
    actions_html,
    event,
    inquiry_card,
    kv,
    L,
    order_card,
    order_list,
    order_rail,
    order_row,
    status,
    tag,
    thumb,
    thumb_missing,
    uid,
)

# ---------- 消息 ----------
def msg(side, text, time, inner=None, failed=False):
    who = "我" if side == "mine" else "文派示例店"
    initial = "我" if side == "mine" else "文"
    body = inner if inner else f'<div class="cf-bubble" data-mc-part="bubble">{text}</div>'
    meta = (f'<p class="cf-msg__meta cf-msg__meta--error" data-mc-part="msg-meta">发送失败 · <button class="cf-textbtn cf-textbtn--link" type="button">重发</button></p>'
            if failed else f'<p class="cf-msg__meta cf-visually-hidden" data-mc-part="msg-meta"><time>{time}</time></p>')
    st = ' data-mc-state="failed"' if failed else ""
    return f'''<div class="cf-msg cf-msg--{side}" data-mc-part="msg" data-mc-side="{side}"{st}>
      <span class="cf-avatar cf-msg__avatar" aria-hidden="true">{initial}</span>
      <div class="cf-msg__main"><p class="cf-msg__name" data-mc-part="msg-name">{who}</p>{body}{meta}</div>
    </div>'''


# ---------- 侧栏：事件时间线（事件 / Woo 状态分两列） ----------
def timeline(rows):
    trs = []
    for t, e, k, s in rows:
        st = status(s) if s else '<span class="cf-side__na">—</span>'
        trs.append(f'<tr data-mc-event="{k}"><td class="cf-side__time">{t}</td><td>{e}</td><td>{st}</td></tr>')
    body = "".join(trs)
    return ('<table class="cf-side__timeline"><thead><tr><th scope="col">时间</th><th scope="col">事件</th><th scope="col">订单状态</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')


TIMELINE = [("10-29 21:38", "发订单卡", "order_card", "pending"), ("10-29 21:42", "已付款", "order_paid", "processing"),
            ("10-30 09:27", "状态更新为「已完成」", "status_changed", "completed")]


def side(state="ok"):
    if state == "none":
        return '''<aside class="cf-side" data-mc-part="side" data-mc-state="none" aria-label="订单当前态">
  <section class="cf-side__section"><h2 class="cf-side__title">当前订单</h2><p class="cf-side__empty">这次咨询还没有关联订单。买家下单或发订单卡后会出现在这里。</p></section></aside>'''
    if state == "error":
        return '''<aside class="cf-side" data-mc-part="side" data-mc-state="error" aria-label="订单信息">
  <section class="cf-side__section"><h2 class="cf-side__title">订单信息</h2><p class="cf-side__empty cf-side__empty--error">订单信息读取失败。</p><button class="cf-textbtn cf-textbtn--link" type="button">重试</button></section></aside>'''
    facts = kv("订单号", "#10077", True) + kv("订单状态", status("completed")) + kv("实付", "¥199.00", True)
    return f'''<aside class="cf-side" data-mc-part="side" aria-label="订单当前态">
  <section class="cf-side__section" data-mc-part="side-current"><h2 class="cf-side__title">当前订单</h2><dl class="cf-side__facts">{facts}</dl><a class="cf-link" href="#woo-view">查看订单详情</a></section>
  <section class="cf-side__section" data-mc-part="side-timeline"><h2 class="cf-side__title">事件</h2>{timeline(TIMELINE)}</section>
</aside>'''


# ---------- 挂件部件 ----------
def product_strip(sent=False):
    if sent:   # 询商卡已发出：商品条收成一行，去掉「发给商家」，避免和卡片重复
        return ('<div class="cf-product-strip cf-product-strip--sent" data-mc-part="product-strip" data-mc-state="sent">'
                '<p class="cf-product-strip__title" title="WP 多站点内容同步插件 Pro">正在咨询：WP 多站点内容同步插件 Pro</p>'
                '<span class="cf-product-strip__price">¥199.00</span><span class="cf-product-strip__done">已发给商家</span></div>')
    return f'''<div class="cf-product-strip" data-mc-part="product-strip" aria-label="正在咨询的商品">
    {thumb("sm")}
    <div class="cf-product-strip__info"><p class="cf-product-strip__title" title="WP 多站点内容同步插件 Pro">WP 多站点内容同步插件 Pro</p><p class="cf-product-strip__price">¥199.00</p></div>
    <a class="cf-link cf-product-strip__send" data-mc-part="product-send" href="#">发给商家</a>
  </div>'''


def contact():
    return '''<details class="cf-contact" data-mc-part="contact">
    <summary class="cf-contact__summary">留联系方式<span class="cf-contact__hint">选填 · 回复会同时发到邮箱</span></summary>
    <div class="cf-contact__fields">
      <label class="cf-field"><span class="cf-field__label">称呼</span><input class="cf-field__input" name="name" autocomplete="nickname" /></label>
      <label class="cf-field"><span class="cf-field__label">邮箱</span><input class="cf-field__input" name="email" type="email" autocomplete="email" /></label>
      <button class="cf-btn cf-btn--outline" type="button">保存</button>
    </div>
  </details>'''


def quick_replies(items):
    out = []
    for k, t in items:
        if k in ("view", "refund"):   # 跳 Woo 的链接：不发消息、不产生事件行
            out.append(f'<a class="cf-quick__item" data-mc-part="quick" data-mc-quick="{k}" data-mc-action="{k}" href="#woo-{k}">{t}</a>')
        else:                          # 发一句固定文本
            out.append(f'<button class="cf-quick__item" data-mc-part="quick" data-mc-quick="{k}" type="button">{t}</button>')
    body = "".join(out)
    return f'<div class="cf-quick" data-mc-part="quick-replies" aria-label="快捷问题">{body}</div>'


def composer(qr, placeholder="输入消息，Enter 发送"):
    i = uid("cf-input")
    return f'''<div class="cf-composer-dock" data-mc-part="composer-dock">
  {quick_replies(qr)}
  <form class="cf-composer" data-mc-part="composer" onsubmit="return false">
    <div class="cf-composer__tools">
      <button class="cf-iconbtn" type="button" aria-label="发图片">{ICON["image"]}</button>
      <button class="cf-iconbtn" type="button" aria-label="选订单发送">{ICON["order"]}</button>
    </div>
    <label class="cf-visually-hidden" for="{i}">输入消息</label>
    <textarea id="{i}" class="cf-composer__input" rows="1" placeholder="{placeholder}"></textarea>
    <button class="cf-btn cf-btn--send cf-composer__send" type="submit">发送</button>
  </form>
  </div>'''


SHOP_SUB = '<span data-mc-part="reply-hint">工作日约 2 小时内回复</span>'   # shop.reply_hint（可选，空则整行隐藏）；不画任何在线状态


def widget_shell(main, title="文派示例店", sub=SHOP_SUB, top="", thread=None, page=None, label="挂件会话"):
    attrs = ' data-mc-surface="widget"'
    if thread:
        attrs += f' data-mc-thread="{thread}"'
    if page:
        attrs += f' data-mc-page="{page}"'
    sub_html = f'<p class="cf-widget__sub">{sub}</p>' if sub else ""
    return f'''<section class="cf-widget"{attrs} aria-label="{label}">
  <header class="cf-widget__head" data-mc-part="widget-head">
    <button class="cf-iconbtn" type="button" aria-label="返回">{ICON["back"]}</button>
    <div class="cf-widget__who"><h1 class="cf-widget__name">{title}</h1>{sub_html}</div>
  </header>
  {top}
  <div class="cf-widget__layout">
  <div class="cf-widget__main">
  {main}
  </div>
  </div>
</section>'''


def convo(thread_html, qr, placeholder="输入消息，Enter 发送"):
    return f'<div class="cf-thread" data-mc-part="thread" aria-live="polite">{thread_html}</div>{composer(qr, placeholder)}'


# ---------- ③ 留资表单 ----------
def field(fid, label, name, typ, value, auto, error=None):
    err_id = f"{fid}-err"
    inv = f' aria-invalid="true" aria-describedby="{err_id}"' if error else ""
    val = f' value="{value}"' if value else ""
    err = f'<p class="cf-field__error" id="{err_id}" data-mc-part="field-error">{error}</p>' if error else ""
    st = ' data-mc-state="invalid"' if error else ""
    return (f'<div class="cf-field" data-mc-part="field-{name}"{st}><label class="cf-field__label" for="{fid}">{label}<span class="cf-field__req">必填</span></label>'
            f'<input class="cf-field__input" id="{fid}" name="{name}" type="{typ}" autocomplete="{auto}" required{val}{inv} />{err}</div>')


def lead_form(state="idle"):
    n = next(_n)
    head = (f'<div class="cf-card__head" data-mc-part="head"><span class="cf-card__label" id="lf-t-{n}" data-mc-part="label">留下联系方式</span>'
            '<span class="cf-card__meta">回复会同时发到邮箱</span></div>')
    if state in ("success", "bridge"):
        if state == "success":
            body = '<p class="cf-alert" data-mc-tone="success" role="status" data-mc-part="lead-success">已保存。商家的回复会发到 x***@example.com，也会显示在这里。</p>'
            act = '<button class="cf-textbtn cf-textbtn--link" type="button">修改联系方式</button>'
        else:
            body = '<p class="cf-lead-form__bridge" data-mc-part="lead-bridge">已用论坛账号 xiaowang 登录，无需填写。回复会通知到论坛私信和邮箱。</p>'
            act = '<button class="cf-textbtn cf-textbtn--link" type="button">换个邮箱</button>'
        return f'''<section class="cf-card cf-lead-form" data-mc-card="lead-form" data-mc-state="{state}" aria-labelledby="lf-t-{n}">
  {head}
  <div class="cf-card__body" data-mc-part="body">{body}</div>
  <div class="cf-card__actions" data-mc-part="actions">{act}</div>
</section>'''
    name_v = "" if state == "idle" else "小王"
    email_v = {"idle": "", "invalid": "xiaowang@"}.get(state, "xiaowang@example.com")
    err = "邮箱格式不对，例如 name@example.com" if state == "invalid" else None
    alert = ('<p class="cf-alert" data-mc-tone="danger" role="alert" data-mc-part="lead-error">提交失败：网络或服务暂时不可用，填写的内容已保留。</p>'
             if state == "error" else "")
    hp = (f'<div class="cf-lead-form__hp" aria-hidden="true" data-mc-part="honeypot"><label for="lf-hp-{n}">网址（请留空）</label>'
          f'<input id="lf-hp-{n}" name="website" type="text" tabindex="-1" autocomplete="off" /></div>')
    hidden = '<input type="hidden" name="form_started_at" value="2026-10-30T09:28:00+08:00" />'
    btns = {"submitting": '<button class="cf-btn cf-btn--outline" type="submit" disabled>提交中…</button>',
            "error": '<button class="cf-btn cf-btn--outline" type="submit">重试提交</button>'}
    btn = btns.get(state, '<button class="cf-btn cf-btn--outline" type="submit">保存联系方式</button>')
    busy = ' aria-busy="true"' if state == "submitting" else ""
    f_name = field(f"lf-name-{n}", "称呼", "name", "text", name_v, "name")
    f_mail = field(f"lf-email-{n}", "邮箱", "email", "email", email_v, "email", err)
    return f'''<form class="cf-card cf-lead-form" data-mc-card="lead-form" data-mc-state="{state}" aria-labelledby="lf-t-{n}" novalidate{busy} onsubmit="return false">
  {head}
  <div class="cf-card__body" data-mc-part="body">
    {alert}{f_name}{f_mail}{hp}{hidden}
    <p class="cf-lead-form__note" data-mc-part="lead-note">只用于回复这次咨询，不公开、不群发。</p>
  </div>
  <div class="cf-card__actions" data-mc-part="actions">{btn}</div>
</form>'''


# ---------- ①②③ 挂件 ----------
def widget(kind):
    if kind == "inquiry":
        thread = f'''<p class="cf-daychip" data-mc-part="daychip">今天 21:30</p>
    {msg("mine", "", "21:30", inner=inquiry_card())}
    {msg("theirs", "支持 6.6，已在 6.6.2 上测过。单站授权可以在后台自助换绑一次域名。", "21:33")}
    {msg("mine", "现在下单今天能拿到授权码吗？", "21:35")}
    <p class="cf-daychip" data-mc-part="daychip">21:36</p>
    {msg("theirs", "可以，付款后 10 分钟内自动发到邮箱。", "21:36")}
    {msg("mine", "好的，我去拍。", "21:37", failed=True)}'''
        qr = [("stock", "问库存"), ("invoice", "能开发票吗"), ("deliver", "多久发货")]
        return widget_shell(convo(thread, qr), top=product_strip(sent=True) + contact(), thread="inquiry", label="咨询商品")
    if kind == "order":
        c2 = order_card("completed", no="10031", item="中文字体包 · 思源宋体商用授权", count=3, amount="¥318.00", time="10-28 09:58", nothumb=True, contract=True)
        thread = f'''<p class="cf-daychip" data-mc-part="daychip">10-29 21:38</p>
    {msg("mine", "", "21:38", inner=order_card("completed", time="10-29 21:38", contract=True))}
    {event("order_paid", "10077", "已付款", "10-29 21:42", "processing")}
    <p class="cf-daychip" data-mc-part="daychip">今天 09:20</p>
    {msg("mine", "昨晚付的款，授权码还没收到，麻烦看下。", "09:20")}
    {msg("theirs", "抱歉，邮件被拦截了。已重新发送，并同步放到「我的账户 › 下载」。", "09:26")}
    {event("status_changed", "10077", "状态更新为「已完成」", "09:27", "completed")}
    <p class="cf-daychip" data-mc-part="daychip">09:40</p>
    {msg("mine", "", "09:40", inner=c2)}
    {msg("mine", "这单里的字体包想退掉，可以吗？", "09:41")}
    {msg("theirs", "可以。点订单卡上的「申请退款」，在订单页提交就行，我这边 1 个工作日内处理。", "09:44")}'''
        qr = [("invoice", "开发票"), ("refund", "申请退款"), ("view", "查看订单")]
        return widget_shell(convo(thread, qr), top=order_rail("ok", 7), thread="order", sub="", label="订单售后")
    thread = f'''<p class="cf-daychip" data-mc-part="daychip">今天 09:28</p>
    {msg("theirs", "你好，这里是文派示例店。想了解哪款插件或主题？", "09:28")}
    {msg("theirs", "", "09:28", inner=lead_form("idle"))}'''
    qr = [("catalog", "有哪些插件"), ("invoice", "能开发票吗"), ("custom", "定制开发")]
    return widget_shell(convo(thread, qr, "也可以直接提问，发送时会带上联系方式"), thread="presales", label="售前咨询")


# ---------- 售后进度 ----------
def steps(esc="pending", since="10-30 09:41", vertical=False):
    st2 = "current" if esc == "pending" else "done"
    st3 = "todo" if esc == "pending" else "done"
    items = [("买家发起售后", "done", since), ("商家处理中", st2, ""), ("处理完成", st3, "10-30 11:02" if esc == "done" else "")]
    out = []
    for i, (label, s, t) in enumerate(items):
        if i:
            out.append('<li class="cf-steps__sep" aria-hidden="true">›</li>')
        tm = f'<time class="cf-steps__time">{t}</time>' if t else ""
        cur = ' aria-current="step"' if s == "current" else ""
        out.append(f'<li class="cf-steps__item" data-mc-part="step" data-mc-state="{s}"{cur}><span class="cf-steps__dot" aria-hidden="true"></span>{label}{tm}</li>')
    v = " cf-steps--vertical" if vertical else ""
    body = "".join(out)
    return f'<ol class="cf-steps{v}" data-mc-part="steps" data-mc-state="{esc}" aria-label="售后进度">{body}</ol>'


# ---------- 子页面 ----------
MY = [("completed", "10077", "WP 多站点内容同步插件 Pro", 1, "¥199.00", "10-29 21:38", {}),
      ("pending", "10019", "SEO 结构化数据插件", 1, "¥39.00", "10-29 08:12", {}),
      ("on-hold", "10052", "WooCommerce 微信支付网关", 1, "¥89.00", "10-28 19:40", {}),
      ("completed", "10031", "中文字体包 · 思源宋体商用授权", 3, "¥318.00", "10-28 09:58", {"nothumb": True}),
      ("cancelled", "10008", LONG, 1, "¥129.00", "10-27 15:12", {}),
      ("refunded", "9987", "古腾堡区块合集", 1, "¥59.00", "10-20 11:02", {}),
      ("failed", "9970", "图片压缩插件", 1, "¥19.90", "10-18 13:05", {})]


def page_my_orders():
    rows = "".join(order_row(*o[:6], **o[6]) for o in MY)
    main = (f'<div class="cf-page" data-mc-part="page">{order_list(rows, label="我的订单")}'
            '<p class="cf-page__note">付款、退款、改单会打开店铺的订单页。</p></div>')
    return widget_shell(main, title="我的订单", sub="文派示例店 · 7 单", page="my-orders", label="我的订单")


def detail_items(names, total=None):
    li = "".join(f'<li class="cf-page__item" data-mc-part="item">{thumb_missing(n[0])}<span class="cf-page__item-name" title="{n}">{n}</span></li>' for n in names)
    total = total or len(names)
    note = (f'<p class="cf-page__note">共 {total} 件，这里列出前 {len(names)} 件，完整清单见订单页。</p>' if total > len(names) else "")
    return f'''<section class="cf-page__section" data-mc-part="detail-items">
    <h2 class="cf-page__title">商品 · 共 {total} 件</h2>
    <ul class="cf-page__items">{li}</ul>{note}
  </section>'''


def page_order_detail():
    facts = kv("下单", "10-28 09:58", True) + kv("付款", "10-28 10:00", True) + kv("实付", "¥318.00", True)
    items = detail_items(["思源宋体商用授权（单机）", "思源黑体商用授权（单机）", "文派字体子集化工具 · 1 年"])
    main = f'''<div class="cf-page" data-mc-part="page">
  <section class="cf-page__section" data-mc-part="detail-status" data-mc-order="10031" data-mc-status="completed">
    <div class="cf-page__headrow"><span class="cf-page__no">#10031</span>{status("completed")}</div>
    <dl class="cf-side__facts">{facts}</dl>
  </section>
  {items}
  <p class="cf-page__note">订单状态以店铺订单页为准。付款、退款、改单会打开店铺的订单页。</p>
</div>
<div class="cf-page__dock" data-mc-part="actions">
  <button class="cf-textbtn cf-textbtn--link cf-page__dock-left" type="button" data-mc-action="send-card">发到对话</button>
  {actions_html("completed")}
</div>'''
    return widget_shell(main, title="订单 #10031", sub="文派示例店 · 10-28 下单", page="order-detail", label="订单详情")


def page_aftersale():
    row = order_list(order_row("completed", "10031", "中文字体包 · 思源宋体商用授权", 3, "¥318.00", "10-28 09:58", nothumb=True, actions="hide"))
    main = f'''<div class="cf-page" data-mc-part="page">
  <section class="cf-page__section" data-mc-part="aftersale-progress">
    <h2 class="cf-page__title">售后进度</h2>
    {steps("pending", vertical=True)}
    <p class="cf-page__note">转人工后商家会在对话里回复；退款完成后，这里会显示「已退款」。</p>
  </section>
  <section class="cf-page__section" data-mc-part="aftersale-order">
    <h2 class="cf-page__title">关联订单</h2>
    {row}
  </section>
  <section class="cf-page__section" data-mc-part="aftersale-howto">
    <h2 class="cf-page__title">怎么退款</h2>
    <p class="cf-page__note">点「申请退款」会打开店铺的订单页，在那里提交。</p>
  </section>
</div>
<div class="cf-page__dock" data-mc-part="actions">
  <a class="cf-link cf-page__dock-left" href="#">回到对话</a>
  <a class="cf-link" data-mc-action="view" href="#woo-view">查看订单</a>
  <a class="cf-btn cf-btn--outline" data-mc-action="refund" href="#woo-refund">申请退款</a>
</div>'''
    return widget_shell(main, title="售后 · 订单 #10031", sub="文派示例店", thread="aftersale", page="aftersale", label="售后")
