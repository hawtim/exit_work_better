#!/usr/bin/env python3
"""Build the public handbook from the repository Markdown, without a backend."""
import html, json, os, posixpath, re, shutil
from pathlib import Path
from urllib.parse import urlsplit, unquote, quote
from markdown_it import MarkdownIt
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist'
HERE = Path(__file__).resolve().parent
E = html.escape
MD = MarkdownIt('commonmark', {'html': True}).enable(['table','strikethrough'])
GROUPS = [('正文','docs'),('专题','research'),('行动清单','checklists'),('模板','templates'),('参考资料','references'),('案例','cases')]
PAGES = {'README.md':'index.html','CONTRIBUTING.md':'contributing.html','calculators/compensation.md':'calculators/compensation.html'}
for _, folder in GROUPS:
    for p in sorted((ROOT/folder).glob('*.md')):
        rel = p.relative_to(ROOT).as_posix(); PAGES[rel] = rel[:-3]+'.html'
PAGES['calculators/cashflow.html']='calculators/cashflow.html'
TITLES = {}
RAW = {}
for k in PAGES:
    if k.endswith('.md'):
        RAW[k]=(ROOT/k).read_text(encoding='utf-8')
        TITLES[k]=re.search(r'^#\s+(.+)',RAW[k],re.M).group(1)
TITLES.update({'README.md':'首页','calculators/compensation.md':'经济补偿计算器','calculators/cashflow.html':'离职现金流计算器'})

def link(src,dest):
    u=urlsplit(dest)
    if u.scheme or u.netloc or dest.startswith('#'): return dest
    target=posixpath.normpath(posixpath.join(posixpath.dirname(src),unquote(u.path)))
    if target in PAGES: target=PAGES[target]
    elif not target.startswith('assets/'):
        raise ValueError(f'Unmapped local link: {src} -> {dest}')
    elif not (ROOT/target).is_file(): raise ValueError(f'Missing asset: {target}')
    rel=posixpath.relpath(target,posixpath.dirname(PAGES[src]) or '.')
    return quote(rel,safe='/-._~')+('?' + u.query if u.query else '')+('#'+u.fragment if u.fragment else '')

def href(src,target): return E(posixpath.relpath(target,posixpath.dirname(PAGES[src]) or '.'),quote=True)

def render(src):
    source=re.sub(r'(?m)^<a id="([\w-]+)"></a>\s*$', r'<div id="\1"></div>\n', RAW[src])
    tokens=MD.parse(source); toc=[]; pending=None; num=0
    for i,t in enumerate(tokens):
        if t.type=='html_block':
            m=re.fullmatch(r'\s*<div id="([\w-]+)"></div>\s*',t.content)
            if not m: raise ValueError(f'Unexpected raw HTML in {src}')
            pending=m.group(1)
        if t.type=='heading_open' and t.tag in ('h2','h3'):
            num+=1; ident=pending or f'section-{num}'
            if not pending:t.attrSet('id',ident)
            pending=None
            toc.append((ident,tokens[i+1].content,t.tag))
        for c in t.children or []:
            for attr in ('href','src'):
                v=c.attrGet(attr)
                if v:c.attrSet(attr,link(src,v))
            if c.type=='image': c.attrSet('loading','lazy'); c.attrSet('decoding','async')
            if c.type=='link_open' and c.attrGet('href') and c.attrGet('href').startswith(('https://','http://')):c.attrSet('rel','noopener noreferrer')
            if c.type=='html_inline': raise ValueError(f'Unexpected inline HTML in {src}')
    return MD.renderer.render(tokens,MD.options,{}),toc

def nav(src):
    def a(k):return f'<a class="nav-item{" active" if src==k else ""}" href="{href(src,PAGES[k])}"'+(' aria-current="page"' if src==k else '')+f'>{E(TITLES[k])}</a>'
    groups=[('阅读',['README.md']),('工具',['calculators/compensation.md','calculators/cashflow.html'])]+[(label,[k for k in PAGES if k.startswith(folder+'/')]) for label,folder in GROUPS]+[('关于',['CONTRIBUTING.md'])]
    return ''.join('<div class="nav-group"><p>'+E(label)+'</p>'+''.join(a(k) for k in keys)+'</div>' for label,keys in groups)

def ad_slot():return '<aside class="ad-slot" data-ad-slot="article-end" hidden aria-label="广告"></aside>'

def shell(src,body,toc,title=None,kind='article'):
    title=title or TITLES[src]; base=href(src,'_site'); root=href(src,'index.html'); privacy=href(src,'privacy.html'); support=href(src,'support.html')
    desc='离职准备、补偿谈判、社会保障、现金流和下一阶段选择。'
    right=''.join(f'<a class="{tag}" href="#{E(ident)}">{E(label)}</a>' for ident,label,tag in toc)
    ordered=[k for k in PAGES if k.startswith('docs/')]; pager=''
    if src in ordered:
        idx=ordered.index(src); pager='<nav class="pager">'+(f'<a href="{href(src,PAGES[ordered[idx-1]])}">← {E(TITLES[ordered[idx-1]])}</a>' if idx else '<span></span>')+(f'<a href="{href(src,PAGES[ordered[idx+1]])}">{E(TITLES[ordered[idx+1]])} →</a>' if idx+1<len(ordered) else '')+'</nav>'
    canonical=os.getenv('SITE_URL','').rstrip('/')
    canon=f'<link rel="canonical" href="{E(canonical+"/"+PAGES[src])}">' if canonical else ''
    if kind=='support': canon += '<meta name="robots" content="noindex,nofollow">'
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><script src="{base}/analytics.js" defer></script><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} | 高性价比离职指南</title><meta name="description" content="{desc}">{canon}<link rel="stylesheet" href="{base}/style.css"><script src="{base}/app.js" defer></script></head><body data-root="{E(href(src,'search.json'))}"><a class="skip" href="#main">跳到正文</a><header class="top"><button class="iconbtn mobile" id="menu" aria-controls="sidebar" aria-expanded="false" aria-label="打开目录">☰</button><a class="brand" href="{root}"><span class="logo">E</span><span>高性价比离职指南<small>EXIT WORK BETTER</small></span></a><div class="topactions"><button class="search-btn" id="search-open">搜索 <kbd>⌘ K</kbd></button><button class="iconbtn" id="theme" aria-label="切换深浅主题">◐</button><a class="github" href="https://github.com/hawtim/exit_work_better" rel="noopener noreferrer">GitHub ↗</a></div></header><div class="layout"><aside id="sidebar" class="sidebar" aria-label="章节目录">{nav(src)}</aside><main id="main" class="main {kind}"><div class="article-wrap"><div class="breadcrumb"><a href="{root}">首页</a> / {E(title)}</div>{body}{pager}{ad_slot() if kind=='article' else ''}<footer>高性价比离职指南 · <a href="{privacy}">隐私与广告说明</a> · <button type="button" class="analytics-settings" id="analytics-settings">统计设置</button> · <a class="footer-support" href="{support}">支持 / 交流</a> · <a href="https://github.com/hawtim/exit_work_better">项目源码</a></footer></div></main><aside class="toc">{('<p>本页目录</p>'+right) if right else ''}</aside></div><dialog id="search-dialog"><div class="search-head"><input id="search-input" type="search" placeholder="搜索补偿、股权、签证、现金流…" aria-label="搜索全站"><button id="search-close" class="iconbtn" aria-label="关闭搜索">×</button></div><div id="search-results" aria-live="polite"></div></dialog><aside class="analytics-notice" id="analytics-notice" aria-label="访问统计设置" hidden><p>允许网站访问统计？用于了解哪些页面和工具更受欢迎，不影响阅读。<a href="{privacy}">详情</a></p><div class="analytics-actions"><button type="button" class="secondary" id="analytics-deny">不允许</button><button type="button" class="primary" id="analytics-allow">允许统计</button></div></aside></body></html>'''

def put(path,content):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content,encoding='utf-8')

def home(src,body):
    cards=[('刚收到裁员通知','先核对协议、补偿与交接','checklists/exit-day.html'),('正在考虑离职','比较离职方式与准备事项','docs/02-exit-decision.html'),('已经离职','手续、医保和现金流','docs/06-social-security.html'),('准备 Gap 或转型','签证、旅居和下一份工作','research/gap-visa-strategy.html')]
    return '<section class="hero"><span class="eyebrow">一本可以随时翻阅的离职手册</span><h1>高性价比<br>离职指南</h1><p>从离职前的准备、补偿谈判，到离职后的生活和下一份工作。</p><div class="hero-actions"><a class="primary" href="docs/01-understanding-work.html">开始阅读 →</a><a class="secondary" href="calculators/cashflow.html">计算现金流</a></div></section><div class="quick-grid">'+''.join(f'<a class="quick" href="{p}"><strong>{t}</strong><span>{d}</span><b>→</b></a>' for t,d,p in cards)+'</div><section class="tools-strip"><h2>实用工具</h2><a href="calculators/compensation.html">经济补偿计算器 →</a><a href="calculators/cashflow.html">离职现金流计算器 →</a></section><div class="prose">'+re.sub(r'^<h1>.*?</h1>\s*','',body,count=1,flags=re.S).replace('（下载后用浏览器打开）','')+'</div>'

def number(i,label,default='',minv=0,maxv=None,step='any'):
    return f'<label>{E(label)}<input id="{i}" type="number" min="{minv}"'+(f' max="{maxv}"' if maxv is not None else '')+f' step="{step}" value="{default}" required inputmode="decimal"></label>'

def compensation(body):
    return '''<h1>经济补偿计算器</h1><p class="lede">输入工龄、工资及当地社平工资，估算一般情形下的法定补偿。所有计算在浏览器内完成。</p><form id="comp-form" class="calc-panel" autocomplete="off"><div class="fields">'''+number('years','完整工龄（年）','',0,60,1)+number('months','剩余工龄（月）','0',0,11,1)+number('wage','解除前12个月平均应得工资（元）','',0)+number('social','当地上年度职工月平均工资（元）','',1)+number('minimum','当地月最低工资（元；已确认后填）','',0)+number('last','上月工资（元，计算代通知金用）','0')+'''<label>解除情形<select id="mode"><option value="n">假设依法应支付 N</option><option value="notice">第40条适用且未提前30日书面通知</option><option value="illegal">假设违法解除且选择赔偿金 2N</option><option value="none">普通个人辞职（通常无）</option></select></label>'''+number('extra','另行协商的额外补偿（元）','0')+'''</div><p class="muted">额外协商款与法定项目分别列示；此处为税前金额，个税请使用下方独立工具。</p><button class="primary" type="submit">计算补偿</button><button class="secondary" type="reset">清空</button></form><section id="comp-result" class="result" aria-live="polite" hidden></section><h2>一次性解除补偿个税计算器</h2><p class="lede">仅估算已确认符合政策的一次性解除补偿。请独立填写当地税务机关公布的免税额度，不自动将工资、奖金、代通知金或股权等计入。</p><form id="tax-form" class="calc-panel" autocomplete="off"><div class="fields">'''+number('taxcomp','符合规定的一次性解除补偿（元）','',0)+number('taxlimit','当地当期个税免税额度（元）','',1)+'''</div><p class="muted">超额部分独立按年度综合所得税率表计算；未考虑其他依法允许的扣除，不是整个离职结算的税后金额。</p><button class="primary" type="submit">估算个税</button><button class="secondary" type="reset">清空</button></form><section id="tax-result" class="result" aria-live="polite" hidden></section><div class="prose">'''+re.sub(r'^<h1>.*?</h1>\s*','',body,count=1,flags=re.S)+'''</div><script src="../_site/calc.js" defer></script>'''

def cashflow():
    return '''<h1>离职现金流计算器</h1><p class="lede">按月模拟余额，查看储备何时不足。输入值不上传、不保存，也不会写入网址。</p><form id="cash-form" class="calc-panel" autocomplete="off"><div class="fields">'''+number('cash','可动用现金（元）','')+number('comp','未计入现金的已到账补偿（元）','0')+number('living','每月生活及固定费用（含利息，元）','',1)+number('income','每月确定净收入（元）','0')+number('annual','年度额外费用（保险等，元）','0')+number('annualmonth','年度费用首次支付月份','12',1,12,1)+number('debt','到期本金及一次性支出（元）','0')+number('debtmonth','到期支付月份','1',1,120,1)+number('reserve','独立应急储备（元）','0')+number('benefit','每月已确认失业金（元）','0')+number('duration','剩余领取月数','0',0,120,1)+number('horizon','模拟月数','36',1,120,1)+'''</div><p class="muted">按月末净额计算；月内资金先后顺序需另行检查。一次性债务仅支持一个合计到期项，多笔债务请使用逐月预算模板。不计投资回报或未到账补偿。</p><button class="primary" type="submit">计算现金流</button><button class="secondary" type="reset">清空</button></form><section id="cash-result" class="result" aria-live="polite" hidden></section><p><a href="../templates/cashflow.html">逐月预算模板</a> · <a href="../docs/07-cashflow.html">现金流章节</a></p><script src="../_site/calc.js" defer></script>'''

def build():
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir();shutil.copytree(ROOT/'assets',OUT/'assets');shutil.copytree(HERE/'static',OUT/'_site')
    index=[]
    for src,dest in PAGES.items():
        if src=='calculators/cashflow.html':body,toc=cashflow(),[];kind='calculator'
        else:
            body,toc=render(src);kind='article'
            if src=='README.md':body=home(src,body);kind='home'
            elif src=='calculators/compensation.md':body=compensation(body);kind='calculator'
            else:body='<article class="prose">'+body+'</article>'
        put(dest,shell(src,body,toc,kind=kind))
        plain=re.sub(r'<[^>]+>',' ',body);plain=re.sub(r'\s+',' ',html.unescape(plain))
        if src in RAW:
            sections=re.split(r'(?m)^<a id="([\w-]+)"></a>\s*$',RAW[src])
            for j in range(1,len(sections),2):
                ident,part=sections[j:j+2]; heading=re.search(r'^##\s+(.+)',part,re.M)
                if heading:index.append({'title':heading.group(1),'page':TITLES[src],'url':dest+'#'+ident,'text':part[:2500]})
        index.append({'title':TITLES[src],'page':'','url':dest,'text':plain[:5000]})
    put('search.json',json.dumps(index,ensure_ascii=False,separators=(',',':')))
    privacy='''<article class="prose"><h1>隐私与广告说明</h1><p>这是静态阅读网站。计算器的输入和结果只在当前浏览器页面内计算，不发送给服务器、不写入 URL 或本地存储。主题偏好可能保存在浏览器本地。网站提供可选的 Google Tag Manager / Google Analytics 访问统计。仅在你选择允许后加载统计脚本。统计服务可能处理页面地址、来源、浏览器或设备、互动事件及相关标识符；本网站没有启用广告标签。</p><p>托管平台可能处理访问请求所必需的网络信息；外部链接由各自网站的政策管理。可通过每页底部的“统计设置”修改选择。拒绝统计后将重新载入页面，不再加载统计容器；此前已收集的数据及 Google 设置的 Cookie 不会因此自动删除。网站自定义事件不发送计算器输入、结果、搜索词或微信身份。统计服务的数据处理详见 <a href="https://policies.google.com/privacy">Google 隐私政策</a>。</p><p><a href="https://github.com/hawtim/exit_work_better/issues">反馈问题</a></p></article>'''
    PAGES['privacy']='privacy.html';TITLES['privacy']='隐私与广告说明';put('privacy.html',shell('privacy',privacy,[]));del PAGES['privacy']
    support_body='''<article class="support-page"><h1>支持与交流</h1><p class="lede">如果这份小册对你有帮助，欢迎请我喝杯咖啡。也可以交个朋友，聊聊离职、工作和生活。</p><div class="support-grid"><section class="support-card"><h2>交个朋友</h2><p>微信扫码添加，备注一下来意即可。</p><a class="support-code" href="assets/wechat-contact.png" aria-label="查看完整微信联系二维码"><img src="assets/wechat-contact.png" width="288" height="288" alt="微信联系二维码"></a></section><section class="support-card"><h2>Buy me a coffee</h2><p>如果愿意，可以扫码随意赞赏。感谢支持。</p><a class="support-code" href="assets/wechat-thanks.webp" aria-label="查看完整微信赞赏码"><img src="assets/wechat-thanks.webp" width="288" height="288" alt="微信赞赏码"></a></section></div><p class="muted">赞赏完全自愿，小册内容始终免费阅读。</p></article>'''
    PAGES['support']='support.html';TITLES['support']='支持与交流'
    put('support.html',shell('support',support_body,[],kind='support'))
    del PAGES['support']
    home_url = os.getenv('SITE_URL','').rstrip('/') + '/index.html' if os.getenv('SITE_URL') else 'index.html'
    put('404.html',f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>页面未找到</title><h1>页面未找到</h1><a href="{E(home_url)}">返回首页</a></html>')
    put('.nojekyll','')
    put('_headers','/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Content-Security-Policy: default-src \'self\'; script-src \'self\' https://www.googletagmanager.com; style-src \'self\'; img-src \'self\' data: https:; connect-src \'self\' https://www.googletagmanager.com https://*.google-analytics.com https://*.google.com; frame-src https://www.googletagmanager.com; object-src \'none\'; base-uri \'self\'; form-action \'self\'; frame-ancestors \'none\'\n')
    site=os.getenv('SITE_URL','').rstrip('/')
    put('robots.txt','User-agent: *\nAllow: /\n'+(f'Sitemap: {site}/sitemap.xml\n' if site else ''))
    if site:put('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(site+'/'+p)+'</loc></url>' for p in list(PAGES.values())+['privacy.html'])+'</urlset>')
    print(f'Built {len(PAGES)+1} pages; {len(index)} search entries -> {OUT}')
if __name__=='__main__':build()
