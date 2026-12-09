#!/usr/bin/env python3
"""页面视图：条目页、人物页、人物索引、首页与 404。"""
import json
import re

from core import DOMAINS
from layout import ASSET_V, DOMAIN_INTRO, LABELS, ORDERS, badge, e, glyph, mono, page, source_link, surname


def not_found_page():
    body = """<main class="wrap" style="padding:120px 0 140px;text-align:center">
<p class="label">404</p><h1>页面不存在</h1>
<p class="sub" style="margin-top:14px">这个地址没有对应的模型或人物，可能是链接过期或拼写有误。</p>
<p style="margin-top:28px"><a class="btn-line" href="index.html">返回首页</a></p></main>"""
    return page('页面不存在 · 思维模型 Wiki', body, '页面不存在', path='404.html', noindex=True, with_libs=False)


# ---------- 条目页 ----------

def model_page(d, all_models, order, people_by_name, links):
    s, dom = d['slug'], d['domain']
    idx = order.index(s)
    no = f'№ {idx + 1:03d}'
    ev, play = d['evidence'], d.get('play')
    drill = None if play else d.get('drill')
    labels = dict(LABELS, practice='练习' if drill else '演示')

    def expert_chip(x):
        inner = f'<b>{e(x["name"])}</b>{e(x["role"])}'
        slug = people_by_name.get(x['name'])
        return f'<a class="expert" href="../../p/{slug}/">{inner}</a>' if slug else f'<div class="expert">{inner}</div>'
    experts = ''.join(expert_chip(x) for x in d['experts'])
    series_types = {x.get('type') for x in ev['echarts'].get('series', [])}
    single_bar = len(ev['echarts'].get('series', [])) == 1 and series_types == {'bar'}

    def sec(key, i, inner):
        cls = ' sources' if key == 'sources' else ''
        anchor = 'demo' if key == 'practice' else key
        return f'<section class="sec{cls}" id="s-{anchor}"><p class="sec-label">{i:02d} · {labels[key]}</p>{inner}</section>'

    def b_hook():
        short = len(d['hook']['story']) < 232
        cls = 'hook-quote' if short else 'hook-prose'
        return f'<h2>{e(d["hook"]["title"])}</h2><div class="{cls}"><p>{e(d["hook"]["story"])}</p></div>'

    def b_principle():
        return ('<h2>一张图看懂它怎么运转</h2><div class="plate"><div class="plate-bar"><span><b>FIG.</b> 原理图</span>'
                f'<span>{e(d["title"])} · {e(d["en"])}</span></div><div id="mermaid"></div>'
                f'<p class="plate-cap">{e(d["principle"]["caption"])}</p></div>')

    def b_evidence():
        h = f'<h2>{e(ev["title"])}{badge(ev["level"])}</h2>'
        src = f'<p class="src">来源：{e(ev["source"])}</p>'
        if single_bar:
            return (h + '<div class="ev-split"><div><p class="takeaway">' + e(ev['takeaway']) + '</p>' + src +
                    '</div><div id="chart" class="figure chart"></div></div>')
        return h + f'<p class="takeaway-wide">{e(ev["takeaway"])}</p><div id="chart" class="figure chart"></div><p class="caption">来源：{e(ev["source"])}</p>'

    def b_practice():
        if play:
            return (f'<h2>{e(play["title"])}</h2><div class="practice-box play-box"><div id="play" class="play"></div>'
                    f'<p class="takeaway">{e(play["takeaway"])}</p></div>')
        return (f'<h2>练一练：{len(drill)} 道题，看你会不会用</h2><div class="practice-box drill-box"><div id="drill" class="drill"></div></div>')

    def b_howto():
        items = ''.join(f'<li><b>{e(h["step"])}</b><span>{e(h["detail"])}</span></li>' for h in d['howto'])
        return f'<h2>照着做，一共 {len(d["howto"])} 步</h2><ol class="steps">{items}</ol>'

    def b_limits():
        if len(d['limits']) <= 4:
            cards = ''.join(
                f'<div class="limit"><p class="sit">{e(r["situation"])}</p>'
                f'<p class="says"><small>模型会说</small>{e(r["model_says"])}</p>'
                f'<p class="real"><small>现实是</small>{e(r["reality"])}</p></div>' for r in d['limits'])
            return f'<h2>什么时候它会坑你</h2><div class="limit-cards">{cards}</div>'
        rows = ''.join(f'<tr><td>{e(r["situation"])}</td><td>{e(r["model_says"])}</td><td>{e(r["reality"])}</td></tr>' for r in d['limits'])
        return ('<h2>什么时候它会坑你</h2><div class="table-wrap"><table class="limits"><thead><tr><th>情境</th><th>模型会说</th><th>现实是</th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div>')

    def b_related():
        cards = ''
        for r in d['related']:
            if r['slug'] in all_models:
                t = all_models[r['slug']]
                cards += (f'<a class="rel-card dom-{t["domain"]}" href="../{r["slug"]}/"><b><span class="dot"></span>{e(t["title"])}</b>'
                          f'<span>{e(r["relation"])}</span></a>')
            else:
                cards += f'<div class="rel-card"><b><span class="redlink" title="待写">{e(r["slug"])}</span></b><span>{e(r["relation"])}</span></div>'
        prev_s = order[idx - 1] if idx > 0 else None
        next_s = order[idx + 1] if idx + 1 < len(order) else None
        pager = '<div class="pager">' + (
            f'<a href="../{prev_s}/"><small>← 上一个</small><b>{e(all_models[prev_s]["title"])}</b></a>' if prev_s else '<span></span>') + (
            f'<a href="../{next_s}/"><small>下一个 →</small><b>{e(all_models[next_s]["title"])}</b></a>' if next_s else '<span></span>') + '</div>'
        return f'<h2>顺着这条线，接着读</h2><div id="mini-graph" class="figure mini"></div><div class="rel-grid">{cards}</div><div style="height:34px"></div>{pager}'

    def b_sources():
        items = ''.join(
            f'<li><span>{e(x["title"])}{badge(x["level"])}</span>{source_link(f"{s}#{i}", x["title"], links)}</li>'
            for i, x in enumerate(d['sources']))
        return f'<h2>出处与延伸阅读</h2><ol>{items}</ol>'

    builders = {'hook': b_hook, 'principle': b_principle, 'evidence': b_evidence, 'practice': b_practice,
                'howto': b_howto, 'limits': b_limits, 'related': b_related, 'sources': b_sources}
    rest = list(ORDERS[dom])
    if play:  # 可玩演示紧跟原理图
        rest.remove('practice')
        rest.insert(0, 'practice')
    keys = ['hook', 'principle'] + rest
    body_secs = ''.join(sec(k, i + 1, builders[k]()) for i, k in enumerate(keys))
    toc = ''.join(f'<a href="#s-{"demo" if k == "practice" else k}"><i>{i + 1:02d}</i>{labels[k]}</a>' for i, k in enumerate(keys))
    payload = json.dumps({
        'slug': s, 'title': d['title'], 'domain': dom,
        # 横向流程图在窄栏里会被缩到看不清，一律竖排渲染（源数据不动）
        'mermaid': re.sub(r'^(\s*flowchart\s+)LR', r'\1TD', d['principle']['mermaid'], flags=re.M),
        'echarts': ev['echarts'], 'play': play, 'drill': drill,
        'related': [{'slug': r['slug'], 'title': all_models.get(r['slug'], {}).get('title', r['slug']),
                     'domain': all_models.get(r['slug'], {}).get('domain', dom),
                     'exists': r['slug'] in all_models} for r in d['related']],
    }, ensure_ascii=False).replace('</', '<\\/')
    body = f"""<div class="dom-{dom}">
<header class="cover">{glyph(dom)}
<div class="wrap"><div class="cover-inner">
<p class="crumb"><a href="../../index.html">首页</a><span>/</span><a href="../../index.html#d-{dom}">{e(DOMAINS[dom])}</a><span>/</span><span class="no">{no}</span></p>
<h1>{e(d['title'])}</h1><p class="en">{e(d['en'])}</p>
<p class="tagline">{e(d['tagline'])}</p>
<div class="experts">{experts}</div>
</div></div></header>
<div class="wrap layout"><aside class="toc"><p class="label h">本页内容</p>{toc}</aside>
<main class="article">{body_secs}</main></div></div>
<script type="application/json" id="mm-data">{payload}</script>"""
    return page(f'{d["title"]} · 思维模型 Wiki', body, d['tagline'], depth=2, path=f'm/{s}/',
                extra=(f'<script src="../../play.js?v={ASSET_V}"></script>' if play else '')
                      + (f'<script src="../../drill.js?v={ASSET_V}"></script>' if drill else ''), nav='models')


# ---------- 人物页 ----------

def person_dom(p, usage):
    ms = usage.get(p['slug'], [])
    return ms[0][1]['domain'] if ms else 'strategy'


def person_page(p, usage):
    ms = usage.get(p['slug'], [])
    dom = person_dom(p, usage)
    pills = ''.join(f'<span>{e(x)}</span>' for x in ([p.get('years', '')] + p.get('identity', [])) if x)
    story = ''.join(f'<p>{e(x)}</p>' for x in p.get('story', []))
    facts = ''.join(f'<div><b>{i:02d}</b>{e(f["text"])}</div>' for i, f in enumerate(p.get('facts', []), 1))
    tl = ''.join(f'<li><b>{e(t["year"])}</b><span>{e(t["text"])}</span></li>' for t in p.get('timeline', []))
    mods = ''.join(
        f'<a class="mlink dom-{m["domain"]}" href="../../m/{m["slug"]}/"><b><span class="dot"></span>{e(m["title"])}</b><span>{e(role)}</span></a>'
        for role, m in ms)
    works = ''.join(f'<li>{e(w["title"])}<em>{e(w.get("year", ""))}</em></li>' for w in p.get('works', []))
    parts = [f'<div class="pstory">{story}</div>']
    if facts:
        parts.append(f'<div class="pstory"><h2>你可能不知道</h2></div><div class="facts-list">{facts}</div>')
    if tl:
        parts.append(f'<div class="pstory"><h2>人生年表</h2></div><ul class="timeline">{tl}</ul>')
    if p.get('thinking'):
        parts.append(f'<div class="pstory"><h2>他怎么想问题</h2><p>{e(p["thinking"])}</p></div>')
    body = f"""<div class="dom-{dom}"><header class="pcover"><span class="big" aria-hidden="true">{e(surname(p['name']))}</span>
<div class="wrap"><div class="cover-inner">
<p class="crumb"><a href="../../index.html">首页</a><span>/</span><a href="../index.html">人物</a><span>/</span><span class="no">{e(DOMAINS[dom])}</span></p>
<h1>{e(p['name'])}</h1><p class="en">{e(p.get('en', ''))}</p>
<p class="epi">{e(p.get('epithet', ''))}</p><div class="pmeta">{pills}</div>
</div></div></header>
<div class="wrap pbody"><main>{''.join(parts)}</main>
<aside class="aside"><div class="blk"><h3>他的思维模型</h3>{mods}</div>
{'<div class="blk"><h3>代表作</h3><ul class="works">' + works + '</ul></div>' if works else ''}</aside></div></div>"""
    return page(f'{p["name"]} · 思维模型 Wiki', body, p.get('epithet', ''), depth=2, path=f'p/{p["slug"]}/', nav='people', with_libs=False)


def people_index(people, usage):
    secs = ''
    for k, v in DOMAINS.items():
        ps = [p for p in people.values() if person_dom(p, usage) == k and usage.get(p['slug'])]
        if not ps:
            continue
        cards = ''.join(
            f'<a class="pcard dom-{k}" href="{p["slug"]}/">{mono(p["name"])}<b>{e(p["name"])}</b>'
            f'<span>{e(p.get("epithet", ""))}</span></a>' for p in ps)
        secs += (f'<section class="domain-sec dom-{k}"><div class="domain-head">{glyph(k)}<div><h2>{v}</h2></div>'
                 f'<span class="n">{len(ps)} 人</span></div><div class="people-strip" style="margin-top:22px">{cards}</div></section>')
    body = f"""<main class="wrap people-index"><header class="masthead"><p class="issue">PEOPLE</p><h1>人物</h1>
<p class="sub">{len(people)} 位思想的提出者与推动者</p></header><hr class="rule">{secs or '<p class="empty">人物档案正在整理中</p>'}</main>"""
    return page('人物 · 思维模型 Wiki', body, '思维模型背后的人和他们的故事', depth=1, path='p/', nav='people', with_libs=False)


# ---------- 首页 ----------

def index_page(models, ghosts, order, people, usage):
    def card(s):
        d = models[s]
        by = '、'.join(x['name'] for x in d['experts'])
        return (f'<a class="card dom-{d["domain"]}" data-domain="{d["domain"]}" data-q="{e(d["title"] + d["en"] + d["tagline"] + by).lower()}" '
                f'data-slug="{s}" data-title="{e(d["title"])}" data-en="{e(d["en"])}" data-tag="{e(d["tagline"])}" data-no="№ {order.index(s) + 1:03d}" '
                f'data-by="{e(by)}" href="m/{s}/">'
                f'{glyph(d["domain"])}<span class="no">№ {order.index(s) + 1:03d}</span>'
                f'<h3>{e(d["title"])}</h3><div class="en">{e(d["en"])}</div><p>{e(d["tagline"])}</p>'
                f'<span class="who">{e(by)}</span></a>')
    secs = ''
    for k, v in DOMAINS.items():
        ms = [s for s in order if models[s]['domain'] == k]
        secs += (f'<section class="domain-sec dom-{k}" id="d-{k}" data-domain-sec="{k}"><div class="domain-head">{glyph(k)}'
                 f'<div><h2>{v}</h2><p>{DOMAIN_INTRO[k]}</p></div><span class="n">{len(ms)} 个模型</span></div>'
                 f'<div class="grid">{"".join(card(s) for s in ms)}</div></section>')
    tabs = '<a class="tab on" href="#all" data-f="all">全部</a>' + ''.join(
        f'<a class="tab dom-{k}" href="#d-{k}" data-f="{k}">{v}</a>' for k, v in DOMAINS.items())
    legend = ''.join(f'<a class="dom-{k}" href="#d-{k}"><span class="dot"></span>{v}</a>' for k, v in DOMAINS.items())
    first = models[order[0]]
    todo = ''.join(
        f'<li><span class="redlink">{e(g)}</span> 被 {"、".join(e(models[r]["title"]) for r in refs)} 引用</li>'
        for g, refs in ghosts.items())
    todo_sec = f'<section class="domain-sec" id="todo"><div class="sec-head"><h2>待写清单</h2></div><ul class="todo">{todo}</ul></section>' if todo else ''
    n_links = sum(len(d['related']) for d in models.values())
    ranked = sorted((p for p in people.values() if usage.get(p['slug'])), key=lambda p: (-len(usage[p['slug']]), p['slug']))[:12]
    people_sec = ''
    if ranked:
        pc = ''.join(f'<a class="pcard dom-{person_dom(p, usage)}" href="p/{p["slug"]}/">{mono(p["name"])}'
                     f'<b>{e(p["name"])}</b><span>{e(p.get("epithet", ""))}</span></a>' for p in ranked)
        people_sec = (f'<section id="people"><div class="sec-head"><h2>背后的人</h2><span>{len(people)} 位</span></div>'
                      f'<div class="people-strip">{pc}</div><a class="more" href="p/index.html">浏览全部人物 →</a></section>')
    body = f"""<main class="wrap" id="all">
<header class="masthead"><p class="issue">MENTAL MODELS · WIKI</p>
<h1>思维模型 <i>Wiki</i></h1>
<p class="sub">{len(models)} 个模型 · {len(DOMAINS)} 门学科 · {n_links} 条关联</p></header>
<hr class="rule">
<div class="toolbar" id="toolbar"><div class="search"><svg viewBox="0 0 20 20"><circle cx="9" cy="9" r="6"/><path d="M14 14l4 4"/></svg><input id="q" type="search" placeholder="搜模型、英文名、人名，比如「芒格」" autocomplete="off" aria-label="搜索"><kbd>/</kbd></div>
<nav class="tabs">{tabs}</nav></div>
<section class="lead dom-{first['domain']}" id="today">
<a class="lead-art" href="m/{order[0]}/">{glyph(first['domain'])}<span class="no">今日模型 · № 001</span><span class="nm">{e(first['title'])}</span></a>
<div class="lead-text"><p class="kicker">今日模型</p><h2>{e(first['title'])}</h2><div class="en">{e(first['en'])}</div>
<p>{e(first['tagline'])}</p><div class="by">{e('、'.join(x['name'] for x in first['experts']))}</div>
<a class="btn-line" href="m/{order[0]}/">开始阅读 →</a></div></section>
<section id="graph"><div class="sec-head" style="padding-top:48px"><h2>知识图谱</h2><span>点击节点进入 · 滚轮缩放 · 可拖动</span></div>
<div id="home-graph" class="home-graph"></div><div class="legend">{legend}</div></section>
{secs}<p class="empty" id="empty" hidden>没有找到匹配的模型</p>
{people_sec}
{todo_sec}
</main>"""
    return page('思维模型 Wiki', body, '用图讲清全球专家的思维框架', nav='models')
