# Web 版部署

Markdown 是唯一正文来源，构建目录 dist 不提交。

## GitHub Pages

在 Settings → Pages 中选择 GitHub Actions，推送 main 或手动运行 Deploy handbook to GitHub Pages。CI 从 Pages 获取 base_url，构建并检查全部内部路径和章节锚点后部署。预期地址：https://hawtim.github.io/exit_work_better/ 。

## 本地预览

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r site/requirements.txt
    python site/build.py
    python site/check.py
    python -m http.server 8000 --directory dist

## Cloudflare Pages / Vercel

构建命令：python3 -m pip install -r site/requirements.txt && python3 site/build.py
输出目录：dist。设置 SITE_URL 为真实站点 URL。Vercel 商业用途应使用符合条款的计划；GitHub Pages 不适合以商业交易或商业 SaaS 为主要目的的网站。

## 广告与隐私

文章尾部预留隐藏广告容器。当前未启用广告；可选统计由 Google Tag Manager 管理，默认不加载，读者允许后才加载。自定义统计不收集计算器输入/结果或搜索词。主题与统计偏好保存在本地。上线第三方广告前核对图片授权、平台条款、隐私披露、同意管理和安全策略，不在计算器页面嵌入广告脚本。

## Git 提交身份

仅使用本人允许的个人邮箱或 GitHub noreply 邮箱；禁止公司邮箱及未经同意的私人信息。保持既有历史，不做 force push。

## 流量统计（GTM → GA4）

容器 ID：`GTM-KMRN4XQF`。本地 `site/static/analytics.js` 在读者允许统计时才加载容器，并初始化 dataLayer 和同意状态。拒绝时不加载 GTM（故不嵌入会绕过同意的 noscript iframe）。广告相关同意默认拒绝。

在 https://tagmanager.google.com/ 对应容器中添加 **Google Tag**，填入自己的 GA4 Web 数据流衡量 ID（G-...），触发条件 Initialization - All Pages，保留自动 page_view，避免另建重复的页面浏览标签。关闭广告功能、Google Signals，以及增强型衡量中的表单互动、站内搜索和可能重复的滚动事件；不配置抓取表单输入、DOM 内容或私人信息的变量/标签。统计标签须尊重 analytics_storage 同意状态。保存、预览并发布容器。

可选自定义事件（通过 Custom Event 触发器 + GA4 Event 标签映射同名事件；参数使用 Data Layer Variable）：

| Event | 参数 | 含义 |
| --- | --- | --- |
| calculator_start | calculator_type | 首次编辑计算器 |
| calculator_complete | calculator_type | 成功计算（不含金额） |
| site_search | 无 | 打开搜索窗口，不含搜索词 |
| chapter_navigation | 无 | 点击目录或前后章 |
| scroll_depth | percent_scrolled | 正文区域达到25/50/75/90% |
| support_open | 无 | 点击支持入口 |
| support_qr_click / wechat_qr_click | 无 | 点击二维码原图，不代表实际支付或加好友 |

验证：访问网站，允许统计，打开浏览器 Network 检查 gtm.js 及 GA4 collect 请求；通过 GTM Preview 或 Tag Assistant 调试，再到 GA4 实时报告确认页面浏览。拒绝统计时不应加载容器。广告拦截、网络及拒绝同意会使统计少于真实访问数。

CSP 仅为无广告 GA4 放行相应网络端点；不启用 unsafe-inline / unsafe-eval。其他营销标签或预览工具需要另行核对 CSP 和隐私要求。参考：https://developers.google.com/tag-platform/security/guides/consent 、https://developers.google.com/tag-platform/security/guides/csp 。
