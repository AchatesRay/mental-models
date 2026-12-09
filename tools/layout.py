#!/usr/bin/env python3
"""站点骨架与共享渲染：资源哈希、页面壳、领域常量、图形符号与出处链接。"""
import hashlib
import html
import os
import re
from urllib.parse import quote

from core import ROOT


STATIC = ROOT / 'static'
LEVEL_LABEL = {'verified': '一手核实', 'secondary': '可靠二手', 'draft': '草稿示意'}
# 站点地址是可选项：设置后生成 canonical / og:url / sitemap；不设置则完全省略这些绝对地址。
SITE = os.environ.get('MM_SITE', '').strip().rstrip('/')
CDN = ('<script src="{up}vendor/pele.global.js?v={v}"></script>'
       '<script src="{up}vendor/echarts.min.js?v={v}"></script>')
# 字体使用系统衬线回退，不请求外部字体服务。

e = html.escape


def asset_version():
    h = hashlib.sha1()
    for rel in ('style.css', 'site.js', 'play.js', 'drill.js',
                'vendor/pele.global.js', 'vendor/echarts.min.js'):
        p = STATIC / rel
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()[:8]


ASSET_V = asset_version()

GLYPHS = {
    'physics': '<ellipse cx="50" cy="50" rx="44" ry="16"/><ellipse cx="50" cy="50" rx="44" ry="16" transform="rotate(60 50 50)"/><ellipse cx="50" cy="50" rx="44" ry="16" transform="rotate(120 50 50)"/><circle class="f" cx="50" cy="50" r="5"/><circle class="f" cx="92" cy="44" r="3"/><circle class="f" cx="22" cy="26" r="3"/>',
    'biology': '<circle cx="50" cy="50" r="42"/><circle cx="36" cy="42" r="15"/><circle cx="62" cy="62" r="9"/><circle class="f" cx="36" cy="42" r="4"/><circle class="f" cx="64" cy="34" r="3"/><path d="M14 68 C30 78 44 80 58 78"/>',
    'economics': '<path d="M12 10 V88 H92"/><path d="M18 78 C42 72 62 34 90 16"/><path d="M18 20 C42 32 62 70 90 82"/><circle class="f" cx="54" cy="49" r="4.5"/><path d="M54 49 V88 M54 49 H12" stroke-dasharray="2 4"/>',
    'game': '<rect x="12" y="12" width="76" height="76" rx="3"/><path d="M50 12 V88 M12 50 H88"/><circle class="f" cx="31" cy="31" r="6"/><circle class="f" cx="69" cy="69" r="6"/><path d="M62 28 L76 42 M76 28 L62 42" stroke-width="2.4"/><path d="M24 62 L38 76 M38 62 L24 76" stroke-width="2.4"/>',
    'psychology': '<circle cx="38" cy="40" r="27"/><circle cx="62" cy="40" r="27"/><circle cx="50" cy="63" r="27"/><circle class="f" cx="50" cy="48" r="3.5"/>',
    'systems': '<path d="M50 18 L18 70 L82 70 Z M50 18 L50 50 M18 70 L50 50 M82 70 L50 50 M50 18 L90 32 M82 70 L90 32 M18 70 L10 34 M50 18 L10 34"/><circle class="f" cx="50" cy="18" r="5"/><circle class="f" cx="18" cy="70" r="5"/><circle class="f" cx="82" cy="70" r="5"/><circle class="f" cx="50" cy="50" r="4"/><circle class="f" cx="90" cy="32" r="3.5"/><circle class="f" cx="10" cy="34" r="3.5"/>',
    'strategy': '<rect x="10" y="10" width="80" height="80" rx="3"/><path d="M30 10 V90 M50 10 V90 M70 10 V90 M10 30 H90 M10 50 H90 M10 70 H90"/><path d="M20 80 L40 60 H60 L80 20" stroke-width="2.4"/><circle class="f" cx="80" cy="20" r="5"/><circle class="f" cx="20" cy="80" r="3.5"/>',
}
DOMAIN_INTRO = {
    'physics': '力、能量、熵：世界运转的底层规律',
    'biology': '演化、生态、免疫：生命系统怎么活下去',
    'economics': '激励、稀缺、博弈：资源为什么这样流动',
    'game': '互动、承诺、信号：你的最优选择，取决于别人怎么选',
    'psychology': '偏误、动机、说服：人怎么看、怎么想、怎么选',
    'systems': '反馈、涌现、瓶颈：整体为什么不等于部分之和',
    'strategy': '取舍、护城河、先手：在不确定里下注',
}
# 钩子和原理图永远排前两位；其余按领域气质排：心理先看反例，物理系统先动手，经济战略先看数据
ORDERS = {
    'physics': ['practice', 'evidence', 'howto', 'limits', 'related', 'sources'],
    'biology': ['evidence', 'practice', 'howto', 'limits', 'related', 'sources'],
    'economics': ['evidence', 'howto', 'practice', 'limits', 'related', 'sources'],
    'game': ['practice', 'evidence', 'howto', 'limits', 'related', 'sources'],
    'psychology': ['practice', 'limits', 'evidence', 'howto', 'related', 'sources'],
    'systems': ['practice', 'evidence', 'howto', 'limits', 'related', 'sources'],
    'strategy': ['evidence', 'howto', 'practice', 'limits', 'related', 'sources'],
}
LABELS = {'hook': '场景', 'principle': '原理', 'evidence': '证据', 'practice': '练习',
          'howto': '用法', 'limits': '边界', 'related': '关联', 'sources': '出处'}


def glyph(domain):
    return f'<span class="glyph" aria-hidden="true"><svg viewBox="0 0 100 100">{GLYPHS[domain]}</svg></span>'


def badge(level):
    return f'<span class="lv lv-{level}">{LEVEL_LABEL[level]}</span>'


def page(title, body, desc='', depth=0, extra='', path='', nav='', noindex=False, with_libs=True):
    up = '../' * depth
    home = up + '../'  # 站点上一级：线上为驾驶舱首页
    canonical = ''
    og_url = ''
    robots = '<meta name="robots" content="noindex">' if noindex else ''
    if SITE and not noindex:
        url = f'{SITE}/{path}' if path else SITE + '/'
        canonical = f'<link rel="canonical" href="{url}">'
        og_url = f'<meta property="og:url" content="{url}">'
    lib_tags = CDN.format(up=up, v=ASSET_V) if with_libs else ''
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
{canonical}{robots}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">{og_url}
<meta name="twitter:card" content="summary">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23111'/%3E%3Ctext x='32' y='46' font-size='38' font-family='serif' font-weight='700' text-anchor='middle' fill='%23fff'%3E思%3C/text%3E%3C/svg%3E"><link rel="stylesheet" href="{up}style.css?v={ASSET_V}">{lib_tags}</head>
<body data-root="{up}">
<a class="skip-link" href="#main">跳到正文</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{up}index.html">思维模型 Wiki</a>
<nav aria-label="主导航"><a href="{up}baike/html/index.html">思维模型百科</a><a href="{up}index.html#graph" class="{'on' if nav == 'models' else ''}" {'aria-current="page"' if nav == 'models' else ''}>模型</a><a href="{up}p/index.html" class="{'on' if nav == 'people' else ''}" {'aria-current="page"' if nav == 'people' else ''}>人物</a></nav>
<a class="home-link" href="{home}" aria-label="返回驾驶舱首页" title="返回驾驶舱首页"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9.5V21h13V9.5"/><path d="M9.5 21v-6.5h5V21"/></svg></a>
<button class="theme-toggle" type="button" data-theme-toggle aria-label="切换明暗主题">◐</button>
</div></header>
<a id="main" tabindex="-1"></a>
{body}
<footer class="site-footer"><div class="wrap">
<div>网页与图谱都从同一份数据生成。出处分三级：一手核实、可靠二手、草稿示意。</div>
</div></footer>
<script src="{up}site.js?v={ASSET_V}"></script>{extra}
</body></html>"""


def not_found_page():
    body = """<main class="wrap" style="padding:120px 0 140px;text-align:center">
<p class="label">404</p><h1>页面不存在</h1>
<p class="sub" style="margin-top:14px">这个地址没有对应的模型或人物，可能是链接过期或拼写有误。</p>
<p style="margin-top:28px"><a class="btn-line" href="index.html">返回首页</a></p></main>"""
    return page('页面不存在 · 思维模型 Wiki', body, '页面不存在', path='404.html', noindex=True, with_libs=False)


# ---------- 数据加载 ----------

def roster_order(models):
    try:
        order = [m['slug'] for m in load_roster() if m['slug'] in models]
    except Exception:
        order = []
    return order + [s for s in models if s not in order]


def source_link(key, title, links):
    if key in links:
        return f'<a class="go" href="{e(links[key])}" target="_blank" rel="noopener">查看原文 ↗</a>'
    m = re.search(r'《([^》]+)》', title)
    if m:
        return (f'<a class="go find" href="https://search.douban.com/book/subject_search?search_text={quote(m.group(1))}" '
                'target="_blank" rel="noopener">豆瓣搜索 ↗</a>')
    q = quote(re.sub(r'[（(][^）)]*[）)]', '', title)[:80])
    return f'<a class="go find" href="https://cn.bing.com/search?q={q}" target="_blank" rel="noopener">搜索原文 ↗</a>'


def surname(name):
    """人物页水印：取名字最后一段（芒格、塔勒布），最多 4 个字。"""
    last = re.split(r'[·・\s]', name.strip())[-1]
    return last[:4] or name[:2]


def mono(name):
    """人物卡上的大字姓氏：字数越多字号越小，保证一行放得下。"""
    sn = surname(name)
    size = {1: 46, 2: 44, 3: 34, 4: 27}.get(len(sn), 27)
    return f'<span class="mono" style="font-size:{size}px">{e(sn)}</span>'
