"""Forum topic layouts (QA, product, discussion) and parts3."""
from .layout import cell, frame, grid
from .primitives import skel, tag, thumb, uid

# ---------- 论坛帖子版式：data-mc-topic = qa | product | discussion ----------
# 帖子正文（cooked）只用 9 个白名单属性；商品卡由 theme JS 读 products/{id} 实时渲染，插在 cooked 之外（.cf-post__embed）。
from html import escape


def post(name, role, time, cooked, embed="", accepted=False, extra=""):
    r = f'<span class="cf-post__role">{role}</span>' if role else ""
    acc = tag("已采纳", "success", "accepted") if accepted else ""
    emb = f'<div class="cf-post__embed" data-mc-part="embed">{embed}</div>' if embed else ""
    cls = "cf-post cf-post--accepted" if accepted else "cf-post"
    return f'''<li class="{cls}" data-mc-part="post">
  <p class="cf-post__meta"><span class="cf-avatar cf-avatar--sm" aria-hidden="true">{name[0]}</span><span class="cf-post__name">{name}</span>{r}{acc}<time class="cf-post__time">{time}</time></p>
  <div class="cf-post__cooked">{cooked}</div>{emb}
  <p class="cf-post__actions"><button class="cf-textbtn" type="button">回复</button>{extra}</p>
</li>'''


def topic(kind, title, crumb, meta, posts, top="", title_tag="h1"):
    i = uid("cf-topic-input")
    return f'''<div class="cf-topic" data-mc-surface="topic" data-mc-topic="{kind}">
  <header class="cf-topic__head" data-mc-part="topic-head"><p class="cf-topic__crumb">{crumb}</p><{title_tag} class="cf-topic__title">{title}</{title_tag}><p class="cf-topic__meta">{meta}</p></header>
  {top}
  <ol class="cf-topic__posts" data-mc-part="topic-posts">{posts}</ol>
  <form class="cf-topic__reply" data-mc-part="topic-reply" onsubmit="return false"><label class="cf-visually-hidden" for="{i}">回复本帖</label><input id="{i}" class="cf-pm__input" placeholder="回复本帖…" /><button class="cf-btn cf-btn--send" type="submit">回复</button></form>
</div>'''


def topic_qa(solved=True, title_tag="h1"):
    q = "<p>WP 多站点内容同步插件 Pro 在 WordPress 6.6 + PHP 8.3 下同步到子站时提示「REST 请求超时」，有人遇到过吗？</p><p>子站 3 个，商品约 2000 个。</p>"
    a1 = "<p>第一次全量同步 2000 个商品会超时。到「同步设置 › 批量大小」改成 50，再勾选「后台队列」，就不会卡在 REST 超时上。</p>"
    a2 = "<p>我这边也遇到过，改了批量大小后正常了。</p>"
    st = tag("已解决", "success", "qa-state") if solved else tag("待解答", "warning", "qa-state")
    meta = f"{st}<span>3 个回答 · 128 次浏览</span>"
    top = ('''<section class="cf-topic__solved" data-mc-part="solution" aria-label="已采纳的回答">
    <p class="cf-topic__solved-head"><span class="cf-topic__solved-label">已采纳的回答</span><span class="cf-post__name">文派示例店</span><span class="cf-post__role">商家</span></p>
    <p class="cf-topic__solved-body">第一次全量同步 2000 个商品会超时。到「同步设置 › 批量大小」改成 50，再勾选「后台队列」……</p>
    <a class="cf-link" href="#post-2">跳到这条回答</a>
  </section>''' if solved else "")
    pick = "" if solved else '<button class="cf-textbtn cf-textbtn--link" type="button">采纳为答案</button>'
    posts = (post("lin_dev", "提问者", "10-29 20:12", q) + post("文派示例店", "商家", "10-29 20:40", a1, accepted=solved, extra=pick)
             + post("zhou_wp", "", "10-29 21:05", a2))
    return topic("qa", "多站点同步 2000 个商品时 REST 请求超时怎么办？", "文派示例店 › 问答", meta, posts, top, title_tag=title_tag)


STOCK = {"instock": ("有货", "success"), "outofstock": ("缺货", "warning"), "onbackorder": ("可预订", "info")}


def product_card(state="ok", stock="instock", nospec=False):
    head = ('<div class="cf-card__head" data-mc-part="head"><span class="cf-card__label" data-mc-part="label">商品</span>'
            '<span class="cf-card__meta" data-mc-part="shop">文派示例店</span></div>')
    if state == "gone":   # products/{id} 返回 404：JS 不替换，cooked 里的占位链接原样保留
        return '<p><a class="cf-link" href="#" data-mc-card="product" data-mc-product="1201" data-mc-state="gone">WP 多站点内容同步插件 Pro</a></p>'
    if state == "loading":
        return f'''<div class="cf-card cf-product-card" data-mc-card="product" data-mc-product="1201" data-mc-state="loading" aria-busy="true">
  {head}
  <div class="cf-card__body" data-mc-part="body"><div class="cf-product-card__main"><span class="cf-thumb cf-thumb--lg cf-skeleton-box" aria-hidden="true"></span><div class="cf-product-card__info">{skel("l")}{skel("s")}{skel("m")}</div></div></div>
  <p class="cf-visually-hidden">商品信息加载中</p>
</div>'''
    if state == "error":
        return f'''<div class="cf-card cf-product-card" data-mc-card="product" data-mc-product="1201" data-mc-state="error">
  {head}
  <div class="cf-card__body" data-mc-part="body"><p class="cf-product-card__title" data-mc-part="title">WP 多站点内容同步插件 Pro</p><p class="cf-card__error" data-mc-part="error">价格和库存暂时读不到，请稍后重试。</p></div>
  <div class="cf-card__actions" data-mc-part="actions"><a class="cf-link" data-mc-part="action" data-mc-action="view" href="#">打开商品链接</a><button class="cf-textbtn cf-textbtn--link" type="button">重试</button></div>
</div>'''
    label, tone = STOCK[stock]
    stock_html = tag(label, tone, "stock", f' data-mc-stock="{stock}"')
    spec = "" if nospec else '<p class="cf-product-card__spec" data-mc-part="spec">单站授权 · 1 年更新</p>'
    return f'''<div class="cf-card cf-product-card" data-mc-card="product" data-mc-product="1201">
  {head}
  <div class="cf-card__body" data-mc-part="body">
    <div class="cf-product-card__main">{thumb("lg")}<div class="cf-product-card__info">
      <p class="cf-product-card__title" data-mc-part="title">WP 多站点内容同步插件 Pro</p>{spec}
      <p class="cf-product-card__facts"><span class="cf-product-card__price" data-mc-part="price"><span class="cf-inquiry-card__currency">¥</span>199.00</span>{stock_html}</p>
    </div></div>
  </div>
  <div class="cf-card__actions" data-mc-part="actions"><a class="cf-link" data-mc-part="action" data-mc-action="view" href="#">查看商品</a><a class="cf-btn cf-btn--outline" data-mc-part="action" data-mc-action="inquire" href="#">咨询商家</a></div>
</div>'''


def topic_product(state="ok"):
    intro = "<p>3.2 版支持 WooCommerce 9.3，多语言站点映射改成可视化配置。有问题直接在帖子里问。</p>"
    if state == "gone":
        first = post("文派示例店", "商家", "10-28 10:00", intro + product_card("gone"))
    else:
        first = post("文派示例店", "商家", "10-28 10:00", intro, embed=product_card(state))
    posts = (first + post("xiaowang", "", "10-29 21:20", "<p>老授权能免费升级到 3.2 吗？</p>")
             + post("文派示例店", "商家", "10-29 21:33", "<p>授权期内免费升级，到期后续费即可。</p>"))
    meta = '<span>商品发布 · 文派示例店</span><span>2 条回复 · 302 次浏览</span>'
    return topic("product", "WP 多站点内容同步插件 Pro 3.2 发布", "文派示例店 › 商品发布", meta, posts)


def topic_discussion():
    posts = (post("zhou_wp", "", "10-27 14:02", "<p>大家的 Woo 站都用什么缓存方案？我用对象缓存 + 页面缓存，购物车偶尔串号。</p>")
             + post("lin_dev", "", "10-27 15:30", "<p>购物车和结账页要排除页面缓存；带 <code>woocommerce_items_in_cart</code> Cookie 的请求也要绕过。</p>")
             + post("文派示例店", "商家", "10-27 16:10", "<p>补充一句：对象缓存一般没问题，串号多半出在页面缓存。</p>"))
    return topic("discussion", "Woo 站点缓存方案讨论", "综合讨论", "<span>3 条回复 · 56 次浏览</span>", posts)


def parts3():
    src = escape('<p><a href="https://…/product/wp-sync-pro" data-mc-card="product" data-mc-product="1201">WP 多站点内容同步插件 Pro</a></p>')
    return grid([
        cell("商品卡 · 有货（instock）", product_card("ok", "instock")),
        cell("商品卡 · 缺货（outofstock）", product_card("ok", "outofstock")),
        cell("商品卡 · 可预订（onbackorder）", product_card("ok", "onbackorder")),
        cell("商品卡 · 缺 variant_label → 整行隐藏", product_card("ok", "instock", nospec=True)),
        cell("商品卡 · 加载中（骨架）", product_card("loading")),
        cell("商品卡 · 读取失败（保留标题 + 打开链接 + 重试）", product_card("error")),
        cell("商品卡 · 已下架（404）→ 降级为普通链接", frame('<div class="cf-post__cooked cf-preview__pad">' + product_card("gone") + "</div>")),
        cell("cooked 占位：只用 data-mc-card / data-mc-product，JS 读 products/{id} 后在 cooked 之外插卡片", f'<pre class="cf-preview__code">{src}</pre>', wide=True),
        cell("问答帖 · 未解决（无采纳块；提问者可「采纳为答案」）", frame(topic_qa(False, title_tag="h2")), wide=True),
    ])
