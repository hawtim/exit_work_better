#!/usr/bin/env python3
"""Build the public handbook from the repository Markdown, without a backend."""

import html
import json
import os
import posixpath
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from layout import GROUPS, REPO, Layout
from markdown_it import MarkdownIt

from calculators import cashflow, compensation

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
HERE = Path(__file__).resolve().parent
E = html.escape
MD = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
PAGES = {
    "README.md": "index.html",
    "CONTRIBUTING.md": "contributing.html",
    "calculators/compensation.md": "calculators/compensation.html",
}
for folder in GROUPS:
    for p in sorted((ROOT / folder).glob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        PAGES[rel] = rel[:-3] + ".html"
PAGES["calculators/cashflow.html"] = "calculators/cashflow.html"
TITLES = {}
RAW = {}
for k in PAGES:
    if k.endswith(".md"):
        RAW[k] = (ROOT / k).read_text(encoding="utf-8")
        TITLES[k] = re.search(r"^#\s+(.+)", RAW[k], re.MULTILINE).group(1)
TITLES.update(
    {
        "README.md": "首页",
        "calculators/compensation.md": "经济补偿计算器",
        "calculators/cashflow.html": "离职现金流计算器",
    }
)


def link(src, dest):
    u = urlsplit(dest)
    if u.scheme or u.netloc or dest.startswith("#"):
        return dest
    target = posixpath.normpath(posixpath.join(posixpath.dirname(src), unquote(u.path)))
    if target == "site/DEPLOY.md":
        return f"{REPO}/blob/main/site/DEPLOY.md"
    if target in PAGES:
        target = PAGES[target]
    elif not target.startswith("assets/"):
        raise ValueError(f"Unmapped local link: {src} -> {dest}")
    elif not (ROOT / target).is_file():
        raise ValueError(f"Missing asset: {target}")
    rel = posixpath.relpath(target, posixpath.dirname(PAGES[src]) or ".")
    return (
        quote(rel, safe="/-._~")
        + ("?" + u.query if u.query else "")
        + ("#" + u.fragment if u.fragment else "")
    )


def render(src):
    source = re.sub(
        r'(?m)^<a id="([\w-]+)"></a>\s*$', r'<div id="\1"></div>\n', RAW[src]
    )
    tokens = MD.parse(source)
    toc = []
    pending = None
    num = 0
    for i, t in enumerate(tokens):
        if t.type == "html_block":
            m = re.fullmatch(r'\s*<div id="([\w-]+)"></div>\s*', t.content)
            if not m:
                raise ValueError(f"Unexpected raw HTML in {src}")
            pending = m.group(1)
            t.content = ""
        if t.type == "heading_open" and t.tag in ("h2", "h3"):
            num += 1
            ident = pending or f"section-{num}"
            t.attrSet("id", ident)
            pending = None
            toc.append((ident, tokens[i + 1].content, t.tag))
        for c in t.children or []:
            for attr in ("href", "src"):
                v = c.attrGet(attr)
                if v:
                    c.attrSet(attr, link(src, v))
                    url = urlsplit(v)
                    if (
                        attr == "href"
                        and not url.scheme
                        and not url.netloc
                        and url.path.endswith(".csv")
                    ):
                        c.attrSet("download", posixpath.basename(url.path))
            if c.type == "image":
                c.attrSet("loading", "lazy")
                c.attrSet("decoding", "async")
            if (
                c.type == "link_open"
                and c.attrGet("href")
                and c.attrGet("href").startswith(("https://", "http://"))
            ):
                c.attrSet("rel", "noopener noreferrer")
            if c.type == "html_inline":
                raise ValueError(f"Unexpected inline HTML in {src}")
    body = MD.renderer.render(tokens, MD.options, {})
    # The web reader supplies its own chapter navigation.
    if src.startswith("docs/"):
        body = re.sub(
            r"(<h1>.*?</h1>)\s*<p>(?:<a [^>]+>(?:总目录|上一章|下一章)</a> · )+(.*?)</p>",
            lambda match: (
                match[1]
                if match[2].endswith(">来源索引</a>")
                else match[1] + "<p>" + match[2] + "</p>"
            ),
            body,
            count=1,
        )
    body = re.sub(
        r"(<li>\s*(?:<p>)?)\[ \] ",
        r'\1<label class="task"><input type="checkbox" autocomplete="off"><span>',
        body,
    )
    body = re.sub(
        r'(<label class="task">.*?)(</p>|</li>)', r"\1</span></label>\2", body
    )
    return body, toc


def put(path, content):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def search_items(dest, title, body):
    """Index every heading, including sections without Markdown anchors."""

    def plain(fragment):
        text = html.unescape(re.sub(r"<[^>]+>", " ", fragment))
        return " ".join(text.split())

    parts = re.split(r'<h[23] id="([^"]+)">(.*?)</h[23]>', body)
    yield {"title": title, "page": "", "url": dest, "text": plain(parts[0])}
    for i in range(1, len(parts), 3):
        ident, label, content = parts[i : i + 3]
        yield {
            "title": plain(label),
            "page": title,
            "url": dest + "#" + ident,
            "text": plain(content),
        }


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(HERE / "static", OUT / "_site")
    layout = Layout({dest: TITLES[src] for src, dest in PAGES.items()})
    layout.titles.update(
        {"privacy.html": "隐私与广告说明", "support.html": "支持与交流"}
    )
    index = []
    for src, dest in PAGES.items():
        if src == "README.md":
            # Validate the Markdown navigation even though the landing page has its own layout.
            render(src)
            version = re.search(r"^版本：.*", RAW[src], re.MULTILINE)
            body = layout.home(version.group(0) if version else "")
            put(dest, layout.shell(dest, body, [], "home"))
            continue
        kind = "article"
        if src == "calculators/cashflow.html":
            body, toc = cashflow(), []
            kind = "calculator"
        else:
            body, toc = render(src)
            if src == "calculators/compensation.md":
                body = compensation(body)
                toc = [
                    ("comp-form", "计算经济补偿", "h2"),
                    ("tax-calculator", "计算个税", "h2"),
                    ("calculation", "补偿计算说明", "h2"),
                ] + toc
                kind = "calculator"
            else:
                body = '<article class="prose">' + body + "</article>"
        put(dest, layout.shell(dest, body, toc, kind))
        index.extend(search_items(dest, TITLES[src], body))
    put("search.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    privacy = """<article class="prose"><h1>隐私与广告说明</h1><p>这是静态阅读网站。计算器的输入和结果只在当前浏览器页面内计算，不发送给服务器、不写入 URL 或本地存储。主题和统计偏好可能保存在浏览器本地。清单勾选仅保留在当前页面。网站提供可选的 Google Analytics 4 访问统计。仅在你选择允许后加载统计脚本。统计服务可能处理页面地址、来源、浏览器或设备、互动事件及相关标识符；本网站没有启用广告标签。</p><p>托管平台可能处理访问请求所必需的网络信息；外部链接由各自网站的政策管理。可通过每页底部的“统计设置”修改选择。拒绝统计后将重新载入页面，不再加载统计脚本；此前已收集的数据及 Google 设置的 Cookie 不会因此自动删除。网站自定义事件不发送计算器输入、结果、搜索词或微信身份。统计服务的数据处理详见 <a href="https://policies.google.com/privacy">Google 隐私政策</a>。</p><p><a href="https://github.com/hawtim/exit_work_better/issues">反馈问题</a></p></article>"""
    put("privacy.html", layout.shell("privacy.html", privacy, []))
    support_body = """<article class="support-page"><h1>支持与交流</h1><p class="lede">欢迎聊聊离职、工作和生活。</p><div class="support-grid"><section class="support-card"><h2>加微信</h2><p>扫码添加，请备注来意。</p><a class="support-code" href="assets/wechat-contact.png" aria-label="查看完整微信联系二维码"><img src="assets/wechat-contact.png" width="288" height="288" alt="微信联系二维码"></a></section><section class="support-card"><h2>请我喝杯咖啡</h2><p>扫码赞赏，金额随意。谢谢支持。</p><a class="support-code" href="assets/wechat-thanks.webp" aria-label="查看完整微信赞赏码"><img src="assets/wechat-thanks.webp" width="288" height="288" alt="微信赞赏码"></a></section></div><p class="muted">指南免费阅读，赞赏自愿。</p></article>"""
    put("support.html", layout.shell("support.html", support_body, [], kind="support"))
    home_url = (
        os.getenv("SITE_URL", "").rstrip("/") + "/index.html"
        if os.getenv("SITE_URL")
        else "index.html"
    )
    put(
        "404.html",
        f'''<!doctype html><html lang="zh-CN"><head>
        <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
        <title>页面未找到 | 高性价比离职指南</title>
        <link rel="stylesheet" href="{E(home_url.removesuffix("index.html"))}_site/style.css">
        </head><body><main class="wrap missing">
            <div class="eyebrow">404</div>
            <h1>页面未找到</h1>
            <p>请回首页搜索关键词。</p>
            <a class="primary" href="{E(home_url)}">返回首页</a>
        </main></body></html>''',
    )
    put(".nojekyll", "")
    put(
        "_headers",
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Content-Security-Policy: default-src 'self'; script-src 'self' https://www.googletagmanager.com; style-src 'self'; img-src 'self' data: https:; connect-src 'self' https://www.googletagmanager.com https://*.google-analytics.com https://*.google.com; frame-src https://www.googletagmanager.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'\n",
    )
    site = os.getenv("SITE_URL", "").rstrip("/")
    put(
        "robots.txt",
        "User-agent: *\nAllow: /\n"
        + (f"Sitemap: {site}/sitemap.xml\n" if site else ""),
    )
    if site:
        put(
            "sitemap.xml",
            '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(
                "<url><loc>" + E(site + "/" + p) + "</loc></url>"
                for p in list(PAGES.values()) + ["privacy.html"]
            )
            + "</urlset>",
        )
    print(f"Built {len(PAGES) + 3} pages; {len(index)} search entries -> {OUT}")


if __name__ == "__main__":
    build()
