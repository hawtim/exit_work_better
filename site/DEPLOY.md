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

文章尾部预留隐藏广告容器。当前未启用广告；可选统计直接接入 Google Analytics 4，默认不加载，读者允许后才加载。自定义统计不收集计算器输入/结果或搜索词。主题与统计偏好保存在本地。上线第三方广告前核对图片授权、平台条款、隐私披露、同意管理和安全策略，不在计算器页面嵌入广告脚本。

## Git 提交身份

仅使用本人允许的个人邮箱或 GitHub noreply 邮箱；禁止公司邮箱及未经同意的私人信息。保持既有历史，不做 force push。

## 流量统计（GA4）

数据流：exit_work_better，Stream ID：16469409279，衡量 ID：`G-3YKQN491FW`。本地 `site/static/analytics.js` 在读者允许统计时才加载 Google tag (gtag.js)，并初始化 dataLayer 和同意状态。拒绝时不加载第三方统计。广告相关同意默认拒绝；禁用 Google Signals 和广告个性化。不再加载之前的 GTM 容器，避免重复统计。无需在 GTM 创建或发布额外标签。

通过 GA4 管理 → 数据流 → exit_work_better，检查增强型衡量设置，建议关闭表单互动、站内搜索和自动滚动事件，保留页面浏览；确保没有其他 Google Tag 或 GTM 注入。不要配置采集表单输入、DOM 内容或私人信息的功能。页面浏览 URL 由代码设置为不含 query/hash 的地址。

以下自定义事件由 gtag 直接发送到该衡量 ID，不需要额外 GTM Event 标签。若希望在 GA4 探索报告中按 calculator_type 或 percent_scrolled 分组，可在管理 → 自定义定义中注册相应事件范围的自定义维度（percent_scrolled 也可按需求注册自定义指标）。

| Event | 参数 | 含义 |
| --- | --- | --- |
| calculator_start | calculator_type | 首次编辑计算器 |
| calculator_complete | calculator_type | 成功计算（不含金额） |
| site_search | 无 | 打开搜索窗口，不含搜索词 |
| chapter_navigation | 无 | 点击目录或前后章 |
| scroll_depth | percent_scrolled | 正文区域达到25/50/75/90% |
| support_open | 无 | 点击支持入口 |
| support_qr_click / wechat_qr_click | 无 | 点击二维码原图，不代表实际支付或加好友 |

验证：访问网站，允许统计，打开浏览器 Network 检查 gtag/js?id=G-3YKQN491FW 及 GA4 collect 请求；通过 Tag Assistant 调试，再到 GA4 实时报告确认页面浏览。拒绝统计时不应加载 Google tag。广告拦截、网络及拒绝同意会使统计少于真实访问数。

CSP 仅为无广告 GA4 放行相应网络端点；不启用 unsafe-inline / unsafe-eval。其他营销标签或预览工具需要另行核对 CSP 和隐私要求。参考：https://developers.google.com/tag-platform/security/guides/consent 、https://developers.google.com/tag-platform/security/guides/csp 。

## 站点维护

- 正文继续在原有 Markdown 目录中编辑。新增章节沿用两位数字前缀，保留已有的显式锚点。首页和侧栏会按文件名排序，标题取自每篇文档的一级标题。
- 首页的阶段入口、工具快捷链接和站点导航在 `site/layout.py` 中维护。版本信息仍读取根目录 README。计算器表单位于 `site/calculators.py`，计算逻辑位于 `site/static/calc.js`。
- `site/build.py` 按二级、三级标题生成搜索条目。浏览器首次打开搜索时读取 `search.json`，请通过 HTTP 预览。按 ⌘ K 或 Ctrl K 打开搜索，使用方向键和回车选择结果。
- `site/check.py` 会检查内部链接、重复 ID、章节锚点、首页目录和搜索索引覆盖情况。发布前再用手机和桌面浏览器检查目录、主题、清单和三个计算表单。
- 统计许可入口位于页脚。清单勾选只在当前页面有效，不写入浏览器存储。
