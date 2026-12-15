"""Shared site navigation, landing page and reader layout."""

import os
import re
from html import escape as E

from icons import icon

REPO = "https://github.com/hawtim/exit_work_better"
NAME = "高性价比离职指南"
GROUPS = {
    "docs": "指南目录",
    "research": "专题研究",
    "calculators": "计算器",
    "checklists": "行动清单",
    "templates": "实用模板",
    "references": "参考资料",
    "cases": "案例",
    "about": "关于",
}
STAGES = [
    ("compass", "正在考虑离职", "权衡去留，比较方案", "docs/02-exit-decision.html"),
    ("papers", "刚收到裁员通知", "核对补偿，准备谈判", "checklists/exit-day.html"),
    ("case", "准备离职交接", "整理材料，交接工作", "checklists/before.html"),
    ("plant", "已经离职", "衔接社保，规划生活", "checklists/after.html"),
]
CALCULATORS = [
    ("calculator", "经济补偿计算器", "compensation.html"),
    ("percent", "一次性补偿个税计算器", "compensation.html#tax-calculator"),
    ("chart", "离职现金流计算器", "cashflow.html"),
]
TOP_LINKS = [
    ("", "首页"),
    ("guide", "指南目录"),
    ("topics", "专题研究"),
    ("tools", "工具箱"),
]


def group(path):
    return path.split("/")[0] if "/" in path else "about"


class Layout:
    def __init__(self, titles):
        self.titles = titles
        self.groups = {
            name: [p for p in titles if group(p) == name and p != "index.html"]
            for name in GROUPS
        }

    def home(self, version):
        cards = "".join(
            f'''
            <a class="stage {art}" href="{path}">
                <img src="_site/{art}.svg" width="66" height="60" alt="">
                {icon("up")}<strong>{title}</strong><span>{desc}</span>
            </a>'''
            for art, title, desc, path in STAGES
        )

        def rows(folder):
            links = []
            for i, path in enumerate(self.groups[folder], 1):
                label = re.sub(r"^\d+\. ", "", self.titles[path])
                number = f"<b>{i:02}</b>" if folder == "docs" else ""
                links.append(
                    f'<a class="nav-item" href="{path}">{number}{E(label)}{icon("next")}</a>'
                )
            return "".join(links)

        calculators = "".join(
            f'<a href="calculators/{url}">{icon(symbol)}{name}{icon("next")}</a>'
            for symbol, name, url in CALCULATORS
        )
        return f'''
        <section class="hero">
            <div class="wrap">
                <div class="eyebrow">EXIT WORK BETTER</div>
                <h1>高性价比<span>离职指南</span></h1>
                <p>离职前，算好补偿，谈清条件。<br>离职后，办好社保，规划收支。</p>
                <div class="actions">
                    <a class="primary" href="{self.groups["docs"][0]}">开始阅读 {icon("arrow")}</a>
                    <a class="secondary" href="#tools">{icon("tools")} 实用工具</a>
                </div>
            </div>
        </section>
        <div class="wrap">
            <section class="stages" id="section-1">
                <h2>你现在处于哪个阶段？</h2>
                <div class="cards">{cards}</div>
            </section>
            <div class="catalog">
                <div>
                    <section id="guide"><h2 id="section-2">{icon("book")}指南目录<small>共 {len(self.groups["docs"])} 章</small></h2>
                        <div class="rows">{rows("docs")}</div>
                    </section>
                    <section id="topics"><h2 id="section-3">专题研究</h2><div class="rows">{rows("research")}</div></section>
                </div>
                <section id="tools">
                    <h2 id="section-4">{icon("tools")}工具箱</h2>
                    <div class="tool-links">{calculators}</div>
                    <h3>行动清单</h3><div class="rows">{rows("checklists")}</div>
                    <h3>实用模板</h3><div class="rows">{rows("templates")}</div>
                </section>
            </div>
            <section class="notes" id="section-5">
                <h2>参考资料</h2>
                <p>劳动权益适用于中国大陆。政策以办理时的官方规定为准，算例仅供参考。</p>
                <a href="references/sources.html">来源与政策索引</a> · <a href="cases/README.html">案例库</a> ·
                <a href="https://github.com/eternity4719/HowToLiveBetter">参考项目 HowToLiveBetter</a>
                <p id="section-6">{E(version)} · <a href="contributing.html">贡献与更新规范</a> · <a href="{REPO}/blob/main/site/DEPLOY.md">部署说明</a></p>
            </section>
        </div>'''

    def sidebar(self, page, prefix):
        result = []
        for key, paths in self.groups.items():
            links = []
            for path in paths:
                current = ' aria-current="page"' if path == page else ""
                links.append(
                    f'<a class="nav-item" href="{prefix}{path}"{current}>{E(self.titles[path])}</a>'
                )
            result.append(f"<h3>{GROUPS[key]}</h3>" + "".join(links))
        return "".join(result)

    def reader(self, page, body, toc, kind, prefix):
        chapters = self.groups["docs"]
        pager = ""
        if page in chapters:
            i = chapters.index(page)
            links = []
            for pos, label in [(i - 1, "← 上一章"), (i + 1, "下一章 →")]:
                if pos in range(len(chapters)):
                    dest = chapters[pos]
                    links.append(
                        f'<a href="{prefix}{dest}"><small>{label}</small>{E(self.titles[dest])}</a>'
                    )
                else:
                    links.append(f'<a href="{prefix}index.html#guide">返回指南目录</a>')
            pager = '<nav class="pager">' + "".join(links) + "</nav>"
        index = "".join(
            f'<a class="{tag}" href="#{E(ident)}">{E(label)}</a>'
            for ident, label, tag in toc
        )
        mobile = (
            f'<details class="local"><summary>本页目录</summary>{index}</details>'
            if index
            else ""
        )
        aside = (
            f'<nav class="toc" aria-label="本页目录"><h3>本页目录</h3>{index}</nav>'
            if index
            else ""
        )
        ad = (
            '<aside data-ad-slot="article-end" class="ad-slot" aria-label="广告" hidden></aside>'
            if kind == "article"
            else ""
        )
        return f'''
        <div class="reader">
            <nav id="sidebar" aria-label="站点目录">{self.sidebar(page, prefix)}</nav>
            <main id="main" class="main {kind}">
                <div class="crumb"><a href="{prefix}index.html">首页</a>{icon("next")}{GROUPS[group(page)]}</div>
                {mobile}{body}{pager}{ad}
            </main>
            {aside}
        </div>'''

    def shell(self, page, body, toc, kind="article"):
        prefix = "../" * page.count("/")
        root = prefix + "index.html"
        base = prefix + "_site"
        is_home = page == "index.html"
        title = (
            NAME + " · Exit Work Better"
            if is_home
            else E(self.titles[page]) + " | " + NAME
        )
        site = os.getenv("SITE_URL", "").rstrip("/")
        canonical = f'<link rel="canonical" href="{E(site)}/{page}">' if site else ""
        if kind == "support":
            canonical += '<meta name="robots" content="noindex,nofollow">'
        active = {
            "docs": "guide",
            "research": "topics",
            "calculators": "tools",
            "checklists": "tools",
            "templates": "tools",
        }.get(group(page))
        if is_home:
            active = ""
        nav = ""
        for anchor, label in TOP_LINKS:
            current = ' aria-current="page"' if anchor == active else ""
            dest = root
            if anchor:
                dest = ("" if is_home else root) + "#" + anchor
            nav += f'<a href="{dest}"{current}>{label}</a>'
        content = (
            f'<main id="main" class="main home">{body}</main>'
            if is_home
            else self.reader(page, body, toc, kind, prefix)
        )
        return f'''<!doctype html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title>
    <meta name="description" content="离职准备、补偿谈判、社会保障、现金流和下一阶段选择。">
    {canonical}
    <link rel="icon" href="{base}/mark.svg">
    <script src="{base}/theme.js"></script>
    <link rel="stylesheet" href="{base}/style.css">
    <script src="{base}/analytics.js" defer></script>
    <script src="{base}/app.js" defer></script>
</head>
<body data-root="{prefix}search.json">
    <a class="skip" href="#main">跳到正文</a>
    <header>
        <div class="wrap top">
            <a class="brand" href="{root}"><img src="{base}/mark.svg" width="36" height="36" alt="">{NAME}</a>
            <nav class="desktop" aria-label="主导航">{nav}</nav>
            <div class="utilities">
                <button id="search-open" aria-label="搜索全站">{icon("search")}<span>搜索指南…</span><kbd>⌘ K</kbd></button>
                <button id="theme" aria-label="切换深浅主题">{icon("sun")}{icon("moon")}</button>
                <a class="github" aria-label="GitHub 项目" href="{REPO}">{icon("github")}</a>
                <button id="menu" aria-label="打开目录" aria-controls="drawer">{icon("menu")}</button>
            </div>
        </div>
    </header>
    {content}
    <footer class="wrap">
        <div class="footlinks"><strong>{NAME}</strong>
            <a href="{prefix}references/sources.html">来源索引</a>
            <a href="{prefix}privacy.html">隐私与广告说明</a>
            <button id="analytics-settings" aria-controls="analytics-notice">统计设置</button>
            <a class="footer-support" href="{prefix}support.html">支持与交流</a>
            <a href="{REPO}">GitHub</a>
        </div>
        <aside id="analytics-notice" aria-label="访问统计设置" hidden>
            <span>允许统计页面和工具的使用情况吗？<a href="{prefix}privacy.html">了解详情</a></span>
            <button id="analytics-deny">不允许</button><button id="analytics-allow">允许统计</button>
        </aside>
    </footer>
    <dialog id="drawer" aria-label="站点目录">
        <div class="dialog-head">站点目录<button aria-label="关闭目录">{icon("close")}</button></div>
        <nav>{nav}</nav>
    </dialog>
    <dialog id="search-dialog" aria-label="搜索指南">
        <div class="dialog-head">{icon("search")}
            <input id="search-input" type="search" placeholder="搜索补偿、社保、现金流…" aria-label="搜索全站" autofocus>
            <button aria-label="关闭搜索">{icon("close")}</button>
        </div>
        <div id="search-results" aria-live="polite"></div>
    </dialog>
</body>
</html>'''
