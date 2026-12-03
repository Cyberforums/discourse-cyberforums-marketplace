"""Preview grid layout helpers, parts1/parts2/presales_states, and interactive SCRIPT."""
from .merchant import inbox, merchant_side
from .primitives import (
    ICON,
    LONG,
    STATUS,
    event,
    inquiry_card,
    L,
    order_card,
    order_list,
    order_rail,
    order_row,
    status,
    uid,
)
from .widget_pages import (
    detail_items,
    lead_form,
    product_strip,
    side,
    steps,
    timeline,
)

# ---------- 预览页 ----------
def cell(cap, html, wide=False):
    w = " cf-preview__cell--wide" if wide else ""
    return f'<div class="cf-preview__cell{w}"><p class="cf-preview__cap">{cap}</p>{html}</div>'


def frame(html, cls=""):
    return f'<div class="cf-preview__frame {cls}">{html}</div>'


def grid(cells):
    return '<div class="cf-preview__grid">' + "".join(cells) + "</div>"


def parts1():
    multi = "".join([event("order_paid", "10031", "已付款", "10-28 10:00", "processing"),
                     event("status_changed", "10031", "状态更新为「保留」", "10-28 10:01", "on-hold"),
                     event("status_changed", "10031", "状态更新为「处理中」", "10-28 10:20", "processing"),
                     event("status_changed", "10031", "状态更新为「已完成」", "10-28 10:35", "completed"),
                     event("status_changed", "10031", "状态更新为「已退款」", "10-30 11:02", "refunded")])
    statuses = "".join(f'<span class="cf-preview__status">{status(k, raw=True)}</span>' for k in STATUS)
    return grid([
        cell("芯片条 · 无订单", frame(L(order_rail("empty"), "我的订单（示例：无订单）"))),
        cell("芯片条 · 加载中", frame(L(order_rail("loading"), "我的订单（示例：加载中）"))),
        cell("芯片条 · 接口失败", frame(L(order_rail("error"), "我的订单（示例：接口失败）"))),
        cell("芯片条 · 7 单（横向滚动；「全部」进我的订单）", frame(L(order_rail("ok", 7), "我的订单（示例：7 单）"), "cf-preview__frame--narrow")),
        cell("芯片条 · 7 单收起态（移动端默认）", frame(L(order_rail("collapsed"), "我的订单（示例：收起）"), "cf-preview__frame--narrow")),
        cell("对话 · 空", frame('<div class="cf-thread cf-thread--empty" data-mc-state="empty"><p class="cf-thread__empty">向商家提问吧，商家会尽快回复。</p></div>')),
        cell("商品条 · 未发送（带「发给商家」）", frame(product_strip())),
        cell("商品条 · 询商卡已发出 → 收成一行（S3）", frame(product_strip(sent=True))),
        cell("询商卡 · 商品名超长（两行截断）", inquiry_card(LONG)),
        cell("询商卡 · 加载中", inquiry_card(state="loading")),
        cell("询商卡 · 读取失败 / 已下架", inquiry_card(state="error")),
        cell("订单卡 · 默认（正文无 actions[]）→ 只有查看订单", order_card("pending", no="10019", item="SEO 结构化数据插件", amount="¥39.00")),
        cell("订单卡 · 待付款 + 带 actions[] → 查看订单 + 去支付（唯一描边按钮）", order_card("pending", no="10019", item="SEO 结构化数据插件", amount="¥39.00", contract=True)),
        cell("订单卡 · 处理中 + 带 actions[] → 查看订单 / 申请退款（都跳 Woo）", order_card("processing", contract=True)),
        cell("订单卡 · 已完成 + 多件", order_card("completed", no="10031", item="中文字体包 · 思源宋体商用授权", count=3, amount="¥318.00", time="10-28 09:58")),
        cell("订单卡 · 已取消 + 超长名 → 只有查看订单", order_card("cancelled", no="10008", item=LONG, amount="¥129.00", time="10-27 15:12")),
        cell("订单卡 · 加载中", order_card(state="loading")),
        cell("订单卡 · 读取失败", order_card(state="error")),
        cell("订单卡 · 缺 thumb → 灰底首字", order_card("refunded", no="9987", item="古腾堡区块合集", amount="¥59.00", time="10-20 11:02", nothumb=True)),
        cell("系统事件 · 同一单多次变状态（每次一行，不改旧行）", frame(multi, "cf-preview__frame--thread")),
        cell("侧栏 · 无关联订单", L(side("none"), "订单当前态（示例：无关联订单）")),
        cell("侧栏 · 读取失败", L(side("error"), "订单当前态（示例：读取失败）")),
        cell("Woo 状态 → 中文（五档）", f'<p class="cf-preview__statuses">{statuses}</p>', wide=True),
    ])


def parts2():
    R = lambda **kw: order_list(order_row(**kw))
    base = dict(code="processing", no="10077", item="WP 多站点内容同步插件 Pro", count=1, amount="¥199.00", date="10-29 21:38")
    many = detail_items(["思源宋体商用授权", "思源黑体商用授权", "霞鹜文楷商用授权", "站酷字体包", "阿里巴巴普惠体包", "文派字体子集化工具"], total=8)
    return grid([
        cell("订单行 · 处理中（actions = 查看订单 / 申请退款）", R(**base)),
        cell("订单行 · 待付款（去支付 = 唯一描边按钮）", R(**dict(base, code="pending", no="10019", item="SEO 结构化数据插件", amount="¥39.00"))),
        cell("订单行 · 缺 thumb → 灰底首字", R(**dict(base, nothumb=True))),
        cell("订单行 · 缺 first_item → 「商品明细见订单页」", R(**dict(base, noitem=True))),
        cell("订单行 · 缺 item_count → 不显示件数", R(**dict(base, nocount=True))),
        cell("订单行 · 缺 actions → 只给 view_url「查看订单」", R(**dict(base, actions="fallback"))),
        cell("订单行 · 无公网 url → 不渲染操作", R(**dict(base, actions="none"))),
        cell("订单行 · 四个可选字段全缺", R(**dict(base, noitem=True, nocount=True, actions="fallback"))),
        cell("我的订单 · 加载中", order_list(state="loading")),
        cell("我的订单 · 空", frame(order_list(state="empty"))),
        cell("我的订单 · 读取失败", frame(order_list(state="error"))),
        cell("订单卡 · 付款失败 + 带 actions[] → 查看订单 + 去支付", order_card("failed", no="9970", item="图片压缩插件", amount="¥19.90", time="10-18 13:05", contract=True)),
        cell("订单卡 · 缺 first_item（无 actions[] → 只有查看订单）", order_card("refunded", no="9987", amount="¥59.00", time="10-20 11:02", noitem=True, actions="fallback")),
        cell("订单详情 · 超过 6 件（items[] 截 6，item_count 给真实件数）", many),
        cell("售后进度 · 处理中", f'<div class="cf-page__section">{steps("pending")}</div>'),
        cell("售后进度 · 已完成", f'<div class="cf-page__section">{steps("done")}</div>'),
        cell("收件箱 · 加载中", frame(L(inbox(state="loading"), "店铺私信收件箱（示例：加载中）"))),
        cell("收件箱 · 空", frame(L(inbox(state="empty"), "店铺私信收件箱（示例：空）"))),
        cell("收件箱 · 读取失败", frame(L(inbox(state="error"), "店铺私信收件箱（示例：读取失败）"))),
        cell("商家侧栏 · 访客（短哈希；邮箱只给脱敏值）", frame(L(merchant_side("order", uid("mc-side"), guest=True), "客户与订单（示例：访客）"))),
        cell("商家侧栏 · 历史订单为空", frame(L(merchant_side("inquiry", uid("mc-side"), orders_state="empty"), "客户与订单（示例：历史订单为空）"))),
        cell("商家侧栏 · 历史订单读取失败", frame(L(merchant_side("inquiry", uid("mc-side"), orders_state="error"), "客户与订单（示例：历史订单读取失败）"))),
        cell("收件箱 · 以后 merchant/threads 补上 unread 后显示未读数", frame(L(inbox("order", nounread=False), "店铺私信收件箱（示例：有 unread）"))),
        cell("询商卡 · 缺 variant_label → 不显示规格行", inquiry_card(nospec=True)),
        cell("挂件头 · reply_hint 为空 → 整行隐藏，只显示店名", frame('<header class="cf-widget__head" data-mc-part="widget-head"><button class="cf-iconbtn" type="button" aria-label="返回">' + ICON["back"] + '</button><div class="cf-widget__who"><p class="cf-widget__name">文派示例店</p></div></header>')),
        cell("事件时间线 · 真正缺值时状态列「—」（正常用系统卡自带的 woo_status）", frame('<div class="cf-side__section">' + timeline([("10-29 21:38", "发订单卡", "order_card", None), ("10-29 21:42", "已付款", "order_paid", None)]) + "</div>")),
    ])


def presales_states():
    caps = [("idle", "待填写"), ("invalid", "校验错误（aria-invalid + 错误说明）"), ("submitting", "提交中"),
            ("error", "提交失败（内容保留，可重试）"), ("success", "成功（回显脱敏邮箱）"), ("bridge", "已登录（session/bridge 免填）")]
    cells = []
    for s, c in caps:
        short = c.split("（")[0]
        cells.append(cell(c, frame(L(lead_form(s), f"留下联系方式（{short}）"), "cf-preview__frame--thread")))
    return grid(cells)


SCRIPT = '''<script>
(function () {
  var html = document.documentElement, stage = document.querySelector(".cf-preview__stage");
  var q = new URLSearchParams(location.search), screen = q.get("screen");
  if (q.get("vp") === "mobile") stage.setAttribute("data-viewport", "mobile");
  if (screen) {
    document.body.setAttribute("data-screen", screen);
    document.querySelectorAll("[data-mc-screen]").forEach(function (s) {
      if (s.getAttribute("data-mc-screen") === screen) s.setAttribute("data-active", "");
    });
  }
  document.querySelectorAll(".cf-thread, .cf-pm__stream").forEach(function (t) { t.scrollTop = t.scrollHeight; });
  document.querySelector('[data-mc-action="theme"]').addEventListener("click", function () {
    html.setAttribute("data-theme", html.getAttribute("data-theme") === "dark" ? "light" : "dark");
  });
  document.querySelector('[data-mc-action="viewport"]').addEventListener("click", function () {
    stage.setAttribute("data-viewport", stage.getAttribute("data-viewport") === "mobile" ? "desktop" : "mobile");
  });
  if (q.get("audit") === "hit") {   // 点击区实测：a / button / summary 的命中区（含 ::after 扩展）
    var cs = getComputedStyle(html), min = parseFloat(cs.getPropertyValue("--cf-hit-min")), touch = parseFloat(cs.getPropertyValue("--cf-hit-touch"));
    var need = q.get("vp") === "mobile" ? touch : min, bad = [], n = 0;
    document.querySelectorAll("[data-active] a, [data-active] button, [data-active] summary").forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (!r.width || !r.height || el.closest(".cf-visually-hidden, [aria-hidden=true]")) return;
      n++;
      var a = getComputedStyle(el, "::after"), ext = 0;
      if (a.position === "absolute" && a.content !== "none") ext = Math.max(0, -parseFloat(a.top) || 0) + Math.max(0, -parseFloat(a.bottom) || 0);
      if (r.height + ext + 0.5 < need || r.width + 0.5 < min) bad.push((el.textContent.trim().slice(0, 6) || el.getAttribute("aria-label")) + "=" + Math.round(r.width) + "x" + Math.round(r.height + ext));
    });
    var out = document.createElement("pre"); out.id = "hit-audit";
    out.textContent = "HIT " + (bad.length ? "FAIL" : "OK") + " need=" + need + " n=" + n + (bad.length ? " " + bad.join(" | ") : "");
    document.body.appendChild(out);
  }
})();
</script>'''
