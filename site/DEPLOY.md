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

文章尾部预留隐藏广告容器。当前不加载广告或分析 SDK，不收集计算器输入；主题偏好仅保存在本地。上线第三方广告前核对图片授权、平台条款、隐私披露、同意管理和安全策略，不在计算器页面嵌入广告脚本。

## Git 提交身份

仅使用本人允许的个人邮箱或 GitHub noreply 邮箱；禁止公司邮箱及未经同意的私人信息。保持既有历史，不做 force push。
