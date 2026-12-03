"""Core HTML primitives, icons, statuses, cards, rows, and order rail."""
import itertools
import re

_n = itertools.count(1)


def uid(prefix):
    return f"{prefix}-{next(_n)}"


def svg(path, sw="1.4", vb="16"):
    return (f'<svg viewBox="0 0 {vb} {vb}" width="{vb}" height="{vb}" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')


ICON = {
    "back": svg('<path d="M10 3L5 8l5 5"/>', "1.6"),
    "image": svg('<rect x="1.5" y="2.5" width="13" height="11" rx="1"/><circle cx="5.5" cy="6" r="1.2"/><path d="M2 12l4-4 3 3 2-2 3 3"/>'),
    "order": svg('<rect x="2.5" y="1.5" width="11" height="13" rx="1"/><path d="M5 5h6M5 8h6M5 11h3"/>'),
    "pkg": svg('<path d="M12 2.8l8 4.4v9.6l-8 4.4-8-4.4V7.2z"/><path d="M4 7.2l8 4.4 8-4.4M12 11.6v9.6"/>', "1.2", "24"),
    "chev": svg('<path d="M4 6l4 4 4-4"/>'),
}

STATUS = {  # Woo status 原样 → 中文 + 五档色
    "pending": ("待付款", "warning"), "processing": ("处理中", "info"), "on-hold": ("保留", "warning"),
    "completed": ("已完成", "success"), "cancelled": ("已取消", "neutral"), "refunded": ("已退款", "neutral"),
    "failed": ("付款失败", "danger"),
}
# 契约 2.1：actions[] 由后端按 Woo status 给出，前端只渲染；全部是跳 Woo 的链接，聊天内不改单
ACTIONS = {"pending": ["view", "pay"], "failed": ["view", "pay"], "on-hold": ["view", "refund"],
           "processing": ["view", "refund"], "completed": ["view", "refund"], "cancelled": ["view"], "refunded": ["view"]}
ACTION_LABEL = {"pay": "去支付", "view": "查看订单", "refund": "申请退款"}
LONG = "WP 多站点内容同步插件 Pro（含 WooCommerce 商品 / 订单双向同步扩展、多语言站点映射与 3 年优先技术支持）"


def status(code, raw=False):
    label, tone = STATUS[code]
    r = f'<code class="cf-status__raw" data-mc-part="status-raw">{code}</code>' if raw else ""
    return (f'<span class="cf-status" data-mc-part="status" data-mc-status="{code}" data-mc-tone="{tone}">'
            f'<span class="cf-status__dot" aria-hidden="true"></span><span class="cf-status__label">{label}</span></span>{r}')


def tag(label, tone, part, extra=""):
    return (f'<span class="cf-status" data-mc-part="{part}" data-mc-tone="{tone}"{extra}>'
            f'<span class="cf-status__dot" aria-hidden="true"></span><span class="cf-status__label">{label}</span></span>')


def thumb(size="md"):
    return f'<span class="cf-thumb cf-thumb--{size}" data-mc-part="thumb" role="img" aria-label="商品图（示例占位）">{ICON["pkg"]}</span>'


def thumb_missing(ch="单"):
    """缺 thumb 的降级：灰底占位 + 商品首字，不留破图。"""
    return f'<span class="cf-thumb cf-thumb--sm cf-thumb--missing" data-mc-part="thumb" data-mc-state="missing" aria-hidden="true">{ch}</span>'


def skel(w="m"):
    return f'<span class="cf-skeleton cf-skeleton--{w}" aria-hidden="true"></span>'


def actions_html(code, mode="ok", merchant=False):
    """mode: ok = 按 actions[] 渲染；fallback = 缺 actions，只给 view_url；none = 无公网 url，不渲染操作。"""
    if mode == "none":
        return '<p class="cf-card__hint" data-mc-part="actions-none">订单链接暂不可用，请到店铺「我的账户 › 订单」查看。</p>'
    if merchant:
        return '<a class="cf-link" data-mc-part="action" data-mc-action="view" href="#woo-admin-order">在 Woo 后台查看</a>'
    keys = ["view"] if mode == "fallback" else ACTIONS[code]
    out = []
    for k in keys:
        cls = "cf-btn cf-btn--outline" if k == "pay" else "cf-link"
        out.append(f'<a class="{cls}" data-mc-part="action" data-mc-action="{k}" href="#woo-{k}">{ACTION_LABEL[k]}</a>')
    return "".join(out)


def suffix_landmark_label(html, label):
    """给根 nav / aside / section / form 换可区分的 aria-label（同页多个同类 landmark 时用）。"""
    html = re.sub(r'\saria-labelledby="[^"]*"', "", html, count=1)
    if re.search(r'aria-label="[^"]*"', html):
        return re.sub(r'aria-label="[^"]*"', f'aria-label="{label}"', html, count=1)
    return re.sub(
        r"<(nav|aside|section|form)(\s[^>]*)?>",
        lambda m: f'<{m.group(1)}{m.group(2) or ""} aria-label="{label}">',
        html,
        count=1,
    )


def L(html, label):
    return suffix_landmark_label(html, label)


def kv(k, v, mono=False):
    m = " cf-side__mono" if mono else ""
    return f'<div class="cf-side__row"><dt class="cf-side__k">{k}</dt><dd class="cf-side__v{m}">{v}</dd></div>'


# ---------- 询商卡 ----------
def inquiry_card(title="WP 多站点内容同步插件 Pro", state="ok", nospec=False):
    spec = "" if nospec else '<p class="cf-inquiry-card__spec" data-mc-part="spec">单站授权 · 1 年更新</p>'
    head = '''<div class="cf-card__head" data-mc-part="head">
    <span class="cf-card__label" data-mc-part="label">咨询商品</span>
    <span class="cf-card__meta cf-inquiry-card__shop" data-mc-part="shop">文派示例店</span>
  </div>'''
    if state == "loading":
        box = '<span class="cf-thumb cf-thumb--md cf-skeleton-box" aria-hidden="true"></span>'
        return f'''<div class="cf-card cf-inquiry-card" data-mc-card="inquiry" data-mc-state="loading" aria-busy="true">
  {head}
  <div class="cf-card__body" data-mc-part="body"><div class="cf-inquiry-card__product">{box}<div class="cf-inquiry-card__info">{skel("l")}{skel("s")}{skel("m")}</div></div></div>
  <p class="cf-visually-hidden">商品信息加载中</p>
</div>'''
    if state == "error":
        return f'''<div class="cf-card cf-inquiry-card" data-mc-card="inquiry" data-mc-state="error">
  {head}
  <div class="cf-card__body" data-mc-part="body"><p class="cf-card__error" data-mc-part="error">商品信息暂时读不到（可能已下架或接口超时）。</p></div>
  <div class="cf-card__actions" data-mc-part="actions"><a class="cf-link" href="#">打开商品链接</a><button class="cf-textbtn" type="button">重试</button></div>
</div>'''
    return f'''<div class="cf-card cf-inquiry-card" data-mc-card="inquiry" data-mc-product="1201">
  {head}
  <div class="cf-card__body" data-mc-part="body">
    <div class="cf-inquiry-card__product" data-mc-part="product">
      {thumb("md")}
      <div class="cf-inquiry-card__info" data-mc-part="info">
        <p class="cf-inquiry-card__title" data-mc-part="title" title="{title}">{title}</p>
        {spec}
        <p class="cf-inquiry-card__facts" data-mc-part="facts">
          <span class="cf-inquiry-card__price" data-mc-part="price"><span class="cf-inquiry-card__currency">¥</span>199.00</span>
          <span class="cf-inquiry-card__sku" data-mc-part="sku">SKU WPS-PRO-1</span>
        </p>
      </div>
    </div>
    <p class="cf-inquiry-card__note" data-mc-part="note">您好，想确认这款支持 WordPress 6.6 吗？单站授权能换域名吗？</p>
  </div>
  <div class="cf-card__actions" data-mc-part="actions">
    <a class="cf-link" data-mc-part="action" data-mc-action="view" href="#">查看商品</a>
  </div>
</div>'''


# ---------- 订单卡（对话流内） ----------
def order_card(code="processing", no="10077", item="WP 多站点内容同步插件 Pro", count=1, amount="¥199.00",
               time="10-29 21:38", state="ok", nothumb=False, noitem=False, nocount=False, actions="ok", merchant=False, contract=False):
    """contract=True 表示订单数据带契约 actions[]；正文订单卡默认只有「查看订单」。"""
    head = f'''<div class="cf-card__head" data-mc-part="head">
    <span class="cf-card__label" data-mc-part="label">订单</span>
    <span class="cf-order-card__no" data-mc-part="order-no">#{no}</span>
    <time class="cf-card__meta" data-mc-part="created">{time} 下单</time>
  </div>'''
    if state == "loading":
        return f'''<div class="cf-card cf-order-card" data-mc-card="order" data-mc-state="loading" aria-busy="true">
  <div class="cf-card__head" data-mc-part="head"><span class="cf-card__label">订单</span>{skel("s")}</div>
  <div class="cf-card__body" data-mc-part="body"><div class="cf-order-card__main"><span class="cf-thumb cf-thumb--sm cf-skeleton-box" aria-hidden="true"></span><div class="cf-order-card__info">{skel("l")}{skel("s")}</div></div></div>
  <p class="cf-visually-hidden">订单加载中</p>
</div>'''
    if state == "error":
        return f'''<div class="cf-card cf-order-card" data-mc-card="order" data-mc-state="error">
  {head}
  <div class="cf-card__body" data-mc-part="body"><p class="cf-card__error" data-mc-part="error">订单详情暂时读不到，请稍后重试。</p></div>
  <div class="cf-card__actions" data-mc-part="actions"><button class="cf-textbtn cf-textbtn--link" type="button">重试</button></div>
</div>'''
    if noitem:
        title = '<p class="cf-order-card__title cf-order-card__title--fallback" data-mc-part="first-item" data-mc-state="missing">商品明细见订单页</p>'
    else:
        title = f'<p class="cf-order-card__title" data-mc-part="first-item" title="{item}">{item}</p>'
    more = "" if (nocount or count <= 1) else f'<span class="cf-order-card__more" data-mc-part="item-count">共 {count} 件</span>'
    th = thumb_missing("单" if noitem else item[0]) if (nothumb or noitem) else thumb("sm")
    st = {"ok": "", "fallback": ' data-mc-state="actions-fallback"', "none": ' data-mc-state="actions-none"'}[actions]
    acts = actions_html(code, actions if (contract or actions != "ok") else "fallback", merchant)
    foot = "" if merchant else f'<div class="cf-card__actions" data-mc-part="actions">{acts}</div>'
    if merchant:   # 商家视角：订单号即 admin_url 链接；「在 Woo 后台查看」只在右栏保留一处（S5）
        head = head.replace(f'<span class="cf-order-card__no" data-mc-part="order-no">#{no}</span>',
                            f'<a class="cf-link cf-order-card__no" data-mc-part="order-no" data-mc-action="view" href="#woo-admin-order">#{no}</a>')
    return f'''<div class="cf-card cf-order-card" data-mc-card="order" data-mc-order="{no}" data-mc-status="{code}"{st}>
  {head}
  <div class="cf-card__body" data-mc-part="body">
    <div class="cf-order-card__main">
      {th}
      <div class="cf-order-card__info">{title}{more}</div>
      <div class="cf-order-card__state">{status(code)}<span class="cf-order-card__amount" data-mc-part="amount"><span class="cf-order-card__amount-k">实付</span>{amount}</span></div>
    </div>
  </div>
  {foot}
</div>'''


# ---------- 订单行：my-orders 与 commerce-context.orders[] / vendor-orders 同构 ----------
def order_row(code="processing", no="10077", item="", count=1, amount="", date="", state="ok", nothumb=False,
              noitem=False, nocount=False, actions="ok", merchant=False, compact=False):
    cls = "cf-order-row" + (" cf-order-row--compact" if compact else "")
    if state == "loading":
        return (f'<li class="{cls}" data-mc-card="order-row" data-mc-state="loading" aria-busy="true">'
                f'<div class="cf-order-row__head" data-mc-part="head">{skel("s")}</div>'
                f'<div class="cf-order-row__body" data-mc-part="body"><span class="cf-thumb cf-thumb--sm cf-skeleton-box" aria-hidden="true"></span>'
                f'<div class="cf-order-row__info">{skel("l")}{skel("m")}</div></div><span class="cf-visually-hidden">订单加载中</span></li>')
    if noitem:
        title = '<p class="cf-order-row__title cf-order-row__title--fallback" data-mc-part="first-item" data-mc-state="missing">商品明细见订单页</p>'
    else:
        title = f'<p class="cf-order-row__title" data-mc-part="first-item" title="{item}">{item}</p>'
    cnt = "" if nocount else f'<p class="cf-order-row__count" data-mc-part="item-count">共 {count} 件</p>'
    th = thumb_missing("单" if noitem else item[0]) if (nothumb or noitem) else thumb("sm")
    st = {"ok": "", "hide": "", "fallback": ' data-mc-state="actions-fallback"', "none": ' data-mc-state="actions-none"'}[actions]
    foot = "" if (actions == "hide" or merchant) else f'<div class="cf-order-row__actions" data-mc-part="actions">{actions_html(code, actions, merchant)}</div>'
    no_html = (f'<a class="cf-link cf-order-row__no" data-mc-part="order-no" data-mc-action="view" href="#woo-admin-order">#{no}</a>' if merchant
               else f'<span class="cf-order-row__no" data-mc-part="order-no">#{no}</span>')
    return f'''<li class="{cls}" data-mc-card="order-row" data-mc-order="{no}" data-mc-status="{code}"{st}>
  <div class="cf-order-row__head" data-mc-part="head">{no_html}<time class="cf-order-row__date" data-mc-part="created">{date}</time><span class="cf-order-row__status">{status(code)}</span></div>
  <div class="cf-order-row__body" data-mc-part="body">{th}<div class="cf-order-row__info">{title}{cnt}</div><span class="cf-order-row__amount" data-mc-part="amount">{amount}</span></div>
  {foot}
</li>'''


def order_list(rows="", state="ok", label="订单"):
    if state == "empty":
        return '<div class="cf-order-list__msg" data-mc-part="list-empty" data-mc-state="empty"><p>在本店还没有订单。</p><a class="cf-link" href="#">去逛逛</a></div>'
    if state == "empty-merchant":
        return '<div class="cf-order-list__msg" data-mc-part="list-empty" data-mc-state="empty"><p>该客户在本店还没有订单。</p></div>'
    if state == "error":
        return ('<div class="cf-order-list__msg cf-order-list__msg--error" data-mc-part="list-error" data-mc-state="error">'
                '<p>订单暂时读不到，请稍后重试。</p><button class="cf-textbtn cf-textbtn--link" type="button">重试</button></div>')
    if state == "loading":
        rows = order_row(state="loading") + order_row(state="loading")
    return f'<ul class="cf-order-list" data-mc-part="order-list" aria-label="{label}">{rows}</ul>'


# ---------- 系统事件：居中一行浅灰小字（只用契约现有事件类型） ----------
def event(kind, no, text, time, st=None):
    """st = 系统卡自带的 woo_status：status_changed 用 to_status，order_paid 记 processing，order_card 记发卡时状态。"""
    subj = f"订单 #{no} " if no else ""
    sa = f' data-mc-status="{st}"' if st else ""
    oa = f' data-mc-order="{no}"' if no else ""
    return (f'<p class="cf-event" data-mc-event="{kind}"{oa}{sa} role="status">'
            f'<span class="cf-event__text">{subj}{text}</span><span class="cf-event__sep" aria-hidden="true">·</span>'
            f'<time class="cf-event__time">{time}</time></p>')


# ---------- 订单芯片条 ----------
CHIPS = [("10077", "completed", "¥199.00", True), ("10052", "on-hold", "¥89.00", False), ("10031", "completed", "¥318.00", False),
         ("10019", "pending", "¥39.00", False), ("10008", "cancelled", "¥129.00", False), ("9987", "refunded", "¥59.00", False),
         ("9970", "failed", "¥19.90", False)]


def chip(no, code, amount, tagged=False, current=False):
    t = '<span class="cf-order-chip__tag" data-mc-part="chip-tag">本商品</span>' if tagged else ""
    cur = ' aria-current="true"' if current else ""
    return (f'<button class="cf-order-chip" data-mc-part="order-chip" data-mc-order="{no}" type="button"{cur} aria-label="把订单 #{no} 发到对话">'
            f'<span class="cf-order-chip__no">#{no}</span>{status(code)}<span class="cf-order-chip__amount">{amount}</span>{t}</button>')


def order_rail(state="ok", n=3):
    label = '<span class="cf-order-rail__label">我的订单</span>'
    if state == "empty":
        inner = f'{label}<p class="cf-order-rail__msg" data-mc-part="rail-empty">在本店还没有订单</p><a class="cf-link cf-order-rail__all" href="#">去逛逛</a>'
    elif state == "loading":
        sk = "".join('<span class="cf-order-chip cf-order-chip--skeleton" aria-hidden="true"></span>' for _ in range(3))
        inner = f'{label}<div class="cf-order-rail__chips" aria-busy="true">{sk}</div><span class="cf-visually-hidden">订单加载中</span>'
    elif state == "error":
        inner = f'{label}<p class="cf-order-rail__msg cf-order-rail__msg--error" data-mc-part="rail-error">订单加载失败</p><button class="cf-textbtn cf-textbtn--link" type="button">重试</button>'
    elif state == "collapsed":
        inner = (f'<button class="cf-order-rail__toggle" type="button" aria-expanded="false" data-mc-part="rail-toggle">我的订单 · {len(CHIPS)} 单{ICON["chev"]}</button>'
                 f'<span class="cf-order-rail__peek">最近：#10077 {status("completed")}</span>')
    else:
        chips = "".join(chip(no, c, a, tagged=t, current=t) for no, c, a, t in CHIPS[:n])
        alln = f" {n}" if n > 5 else ""
        inner = f'{label}<div class="cf-order-rail__chips" data-mc-part="rail-chips">{chips}</div><a class="cf-link cf-order-rail__all" data-mc-part="rail-all" href="#my-orders">全部{alln}</a>'
    return f'<nav class="cf-order-rail" data-mc-part="order-rail" data-mc-state="{state}" aria-label="我的订单（本店）">{inner}</nav>'
