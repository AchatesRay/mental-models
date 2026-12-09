# -*- coding: utf-8 -*-
"""思维模型百科 HTML 生成器 v2（页签式）
从 md/ 目录的 15 个领域 Markdown 文件生成：
  html/index.html     总目录页（15 领域卡片 + 75 模型速查索引）
  html/0X-*.html      15 个领域页（每领域 5 个模型，页签切换）
  总览.md             全模型索引（根目录）
"""
import os
import re
import html as hm
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_DIR = os.path.join(BASE, 'md')
HTML_DIR = os.path.join(BASE, 'html')

DOMAINS = [
    dict(no='01', slug='01-thinking',        icon='🧠', color='#6366f1', name='思考与思维',         en='THINKING',          md='01-思考与思维.md'),
    dict(no='02', slug='02-communication',   icon='💬', color='#0284c7', name='沟通表达',           en='COMMUNICATION',     md='02-沟通表达.md'),
    dict(no='03', slug='03-decision',        icon='⚖️', color='#7c3aed', name='决策判断',           en='DECISION',          md='03-决策判断.md'),
    dict(no='04', slug='04-learning',        icon='📚', color='#059669', name='学习成长',           en='LEARNING',          md='04-学习成长.md'),
    dict(no='05', slug='05-efficiency',      icon='⏱️', color='#d97706', name='时间与效率',         en='EFFICIENCY',        md='05-时间与效率.md'),
    dict(no='06', slug='06-management',      icon='🎯', color='#e11d48', name='目标与管理',         en='MANAGEMENT',        md='06-目标与管理.md'),
    dict(no='07', slug='07-innovation',      icon='💡', color='#c026d3', name='创新方法',           en='INNOVATION',        md='07-创新方法.md'),
    dict(no='08', slug='08-psychology',      icon='🌱', color='#0d9488', name='心理认知',           en='PSYCHOLOGY',        md='08-心理认知.md'),
    dict(no='09', slug='09-persuasion',      icon='🎭', color='#dc2626', name='影响力与说服',       en='PERSUASION',        md='09-影响力与说服.md'),
    dict(no='10', slug='10-critical',        icon='🔍', color='#475569', name='信息甄别与批判性思维', en='CRITICAL THINKING', md='10-信息甄别与批判性思维.md'),
    dict(no='11', slug='11-emotion',         icon='🧘', color='#db2777', name='情绪与压力管理',     en='EMOTION',           md='11-情绪与压力管理.md'),
    dict(no='12', slug='12-systems',         icon='🔄', color='#2563eb', name='系统思考',           en='SYSTEMS',           md='12-系统思考.md'),
    dict(no='13', slug='13-parenting',       icon='👨‍👩‍👧', color='#ea580c', name='育儿理念',           en='PARENTING',         md='13-育儿理念.md'),
    dict(no='14', slug='14-questioning',     icon='❓', color='#0891b2', name='学会提问',           en='QUESTIONING',       md='14-学会提问.md'),
    dict(no='15', slug='15-sales',           icon='🤝', color='#65a30d', name='销售沟通',           en='SALES',             md='15-销售沟通.md'),
]

SECTION_ICONS = {'核心原理': '🔬', '使用方法': '🛠️', '适用与不适用': '🎯',
                 '实例': '📖', '延伸与组合': '🔗', '常见误区': '⚠️',
                 '核心图解': '📊', '对话实录': '🗣️', '模板工具卡': '🃏',
                 '易混淆辨析': '⚖️', '速查卡': '📌'}
TODAY = date.today().isoformat()

# ---------------------------------------------------------------- 基础工具

def esc(s):
    return hm.escape(s, quote=False)

def inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*\n]+?)\*(?!\*)', r'<em>\1</em>', s)
    s = re.sub(r'`([^`\n]+?)`', r'<code>\1</code>', s)
    return s

def split_zh_en(s):
    i = len(s)
    while i > 0 and not re.match(r'[\u4e00-\u9fff]', s[i - 1]):
        i -= 1
    return s[:i].strip(), s[i:].strip()

# ---------------------------------------------------------------- Markdown 解析

def parse_table_block(tlines):
    rows = []
    for ln in tlines:
        if re.match(r'^\|[\s:\-\|]+\|?$', ln):
            continue
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        rows.append(cells)
    return rows

def render_table(rows):
    if not rows:
        return ''
    head, body = rows[0], rows[1:]
    h = ['<div class="tbl-wrap"><table>', '<thead><tr>']
    for c in head:
        h.append('<th>%s</th>' % inline(c))
    h.append('</tr></thead><tbody>')
    for r in body:
        h.append('<tr>')
        for c in r:
            h.append('<td>%s</td>' % inline(c))
        h.append('</tr>')
    h.append('</tbody></table></div>')
    return ''.join(h)

def collect_list(lines, i):
    items = []
    while i < len(lines):
        m = re.match(r'^(\s*)([-*]|\d+\.)\s+(.*)$', lines[i])
        if m:
            indent = len(m.group(1).replace('\t', '    '))
            lvl = 1 if indent >= 2 else 0
            ordered = m.group(2).endswith('.')
            items.append((lvl, ordered, m.group(3)))
            i += 1
        elif lines[i].strip() == '':
            j = i + 1
            while j < len(lines) and lines[j].strip() == '':
                j += 1
            if j < len(lines) and re.match(r'^\s*([-*]|\d+\.)\s+', lines[j]):
                i = j
                continue
            break
        else:
            break

    def build(idx, level):
        if idx >= len(items) or items[idx][0] != level:
            return '', idx
        ordered = items[idx][1]
        tag = 'ol' if ordered else 'ul'
        out = ['<%s>' % tag]
        while idx < len(items) and items[idx][0] == level:
            txt = items[idx][2]
            idx += 1
            sub, idx2 = build(idx, level + 1)
            out.append('<li><span>%s</span>%s</li>' % (inline(txt), sub))
            idx = idx2
        out.append('</%s>' % tag)
        return ''.join(out), idx

    html, _ = build(0, 0)
    return html, i

FIG_RE = re.compile(r'^\s*!\[(.*?)\]\((.*?)\)\s*$')

def render_blocks(lines):
    out, i = [], 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.strip() == '---':
            i += 1
            continue
        m = FIG_RE.match(line)
        if m:
            cap, src = m.group(1).strip(), m.group(2).strip()
            out.append('<figure class="fig"><img src="%s" alt="%s">'
                       '<figcaption>%s</figcaption></figure>'
                       % (esc(src), esc(cap), inline(cap)))
            i += 1
            continue
        if line.strip().startswith('|'):
            tbl = []
            while i < n and lines[i].strip().startswith('|'):
                tbl.append(lines[i].strip())
                i += 1
            out.append(render_table(parse_table_block(tbl)))
        elif re.match(r'^\s*([-*]|\d+\.)\s+', line):
            h, i = collect_list(lines, i)
            out.append(h)
        else:
            para = []
            while (i < n and lines[i].strip() and lines[i].strip() != '---'
                   and not lines[i].strip().startswith('|')
                   and not FIG_RE.match(lines[i])
                   and not re.match(r'^\s*([-*]|\d+\.)\s+', lines[i])):
                para.append(lines[i].strip())
                i += 1
            out.append('<p>%s</p>' % inline(' '.join(para)))
    return '\n'.join(out)

# pre 内容缓存（parse 逐模型暂存，key=模型 mid）
PRECACHE = {}

# 领域场景区块标题（固定写法：## 场景；须位于领域 md 文件末尾）
SCENE_HEAD_RE = re.compile(r'^##\s+场景\s*$')

def parse_domain_md(path):
    """解析领域 MD：返回 (intro, models)；models 每项含 num/mid/zh/en/oneline/facts/sections"""
    with open(path, encoding='utf-8') as f:
        lines = f.read().replace('\r\n', '\n').split('\n')
    intro, models = [], []
    cur, cur_sec, pre = None, None, []
    for line in lines:
        if line.startswith('## ') and not line.startswith('###'):
            m = re.match(r'^##\s+(\d+\.\d+)\s+(.*)$', line)
            if not m:
                if SCENE_HEAD_RE.match(line):
                    break  # 「## 场景」区块开始：模型流终止，后续由 parse_domain_scenes 解析
                continue
            if cur is not None:
                PRECACHE[cur['mid']] = pre
            num = m.group(1)
            zh, en = split_zh_en(m.group(2))
            cur = dict(num=num, mid='m-' + num.replace('.', '-'), zh=zh, en=en,
                       oneline='', facts=[], sections=[])
            models.append(cur)
            cur_sec, pre = None, []
        elif line.startswith('### '):
            if cur is not None:
                cur_sec = (line[4:].strip(), [])
                cur['sections'].append(cur_sec)
        elif line.startswith('> '):
            txt = line[2:].strip()
            if cur is not None and '**一句话**' in txt and not cur['sections']:
                cur['oneline'] = re.sub(r'^\*\*一句话\*\*：?', '', txt).strip()
            elif cur is None:
                intro.append(txt)
        else:
            if cur_sec is not None:
                cur_sec[1].append(line)
            elif cur is not None:
                pre.append(line)
    if cur is not None:
        PRECACHE[cur['mid']] = pre
    for model in models:
        plines = PRECACHE.pop(model['mid'], [])
        rows = parse_table_block([l for l in plines if l.strip().startswith('|')])
        if rows and rows[0] and rows[0][0] == '速览':
            model['facts'] = [r for r in rows[1:] if len(r) >= 2]
    return ' '.join(intro), models

def parse_domain_scenes(path):
    """解析领域 md 末尾的「## 场景」区块，返回 [(场景名, 行列表, 对象标签)]；无区块返回 []。

    格式约束：区块必须位于文件末尾（最后一个模型之后）；每张场景卡以
    「### 场景名」起始，正文为「- **字段**：内容」列表（何时用/动线/话术/避坑）。
    可选首行「- **对象**：X」（交流对象分类，2026-09-15 起 02 沟通表达启用：
    对领导/对同事/对客户/对伴侣/对家人/对朋友/泛场景），解析时提取为 tag
    并从 lines 剔除（渲染成卡片徽章，不进正文）。
    """
    OBJ_RE = re.compile(r'^-\s*\*\*对象\*\*：(.+?)\s*$')
    with open(path, encoding='utf-8') as f:
        lines = f.read().replace('\r\n', '\n').split('\n')
    scenes, in_scene = [], False
    cur_title, cur, cur_tag = None, [], None
    for line in lines:
        if line.startswith('## ') and not line.startswith('###'):
            if SCENE_HEAD_RE.match(line):
                in_scene = True
                continue
            if in_scene:
                break  # 场景区之后不允许再出现二级标题（格式违规，截断防御）
        if not in_scene:
            continue
        m = re.match(r'^###\s+(.+?)\s*$', line)
        if m:
            if cur_title is not None:
                scenes.append((cur_title, cur, cur_tag))
            cur_title, cur, cur_tag = m.group(1), [], None
        elif cur_title is not None:
            om = OBJ_RE.match(line)
            if om and cur_tag is None:
                cur_tag = om.group(1)
            else:
                cur.append(line)
    if cur_title is not None:
        scenes.append((cur_title, cur, cur_tag))
    return scenes

# ---------------------------------------------------------------- CSS

CSS = '''
:root{--accent:#6366f1;--bg:#f5f6fa;--card:#fff;--text:#1e293b;--muted:#64748b;--border:#e2e8f0;
--radius:16px;--shadow:0 1px 2px rgba(15,23,42,.05),0 10px 30px rgba(15,23,42,.07)}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:system-ui,-apple-system,"Segoe UI","Microsoft YaHei","PingFang SC",sans-serif;
background:var(--bg);color:var(--text);line-height:1.75;font-size:15.5px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.topbar{position:sticky;top:0;z-index:100;background:rgba(255,255,255,.9);backdrop-filter:blur(12px);
border-bottom:1px solid var(--border)}
.topbar-in{max-width:1180px;margin:0 auto;padding:8px 22px;min-height:60px;display:flex;align-items:center;gap:6px 16px;flex-wrap:wrap}
.brand{font-weight:800;font-size:17px;color:var(--text);white-space:nowrap}
.brand .b-ic{margin-right:8px}
.topnav{display:flex;gap:3px;flex-wrap:wrap;flex:1;justify-content:flex-end}
.topnav a{padding:4px 10px;border-radius:99px;font-size:12.5px;color:var(--muted);white-space:nowrap;transition:.18s;background:#f1f3f9}
.topnav a:hover{background:color-mix(in srgb,var(--accent) 14%,#fff);color:var(--accent);text-decoration:none}
.topnav a.active{background:var(--accent);color:#fff;font-weight:600}
main{max-width:1180px;margin:0 auto;padding:34px 22px 70px}
.footer{border-top:1px solid var(--border);padding:26px 22px;text-align:center;color:var(--muted);font-size:13px;background:#fff}
/* ---------- hero ---------- */
.hero{background:linear-gradient(135deg,#fff,#fbfbff);border:1px solid var(--border);border-radius:18px;
padding:20px 26px 18px;margin-bottom:20px;position:relative;overflow:hidden;box-shadow:var(--shadow);
display:grid;grid-template-columns:auto 1fr;column-gap:16px;row-gap:4px;align-items:center}
.hero::before{content:"";position:absolute;right:-70px;top:-70px;width:260px;height:260px;border-radius:50%;
background:radial-gradient(circle,color-mix(in srgb,var(--accent) 18%,transparent),transparent 70%)}
.hero-badge{grid-row:span 2;width:52px;height:52px;border-radius:14px;display:flex;align-items:center;justify-content:center;
font-size:26px;background:color-mix(in srgb,var(--accent) 12%,#fff);border:1px solid color-mix(in srgb,var(--accent) 25%,#fff)}
.hero h1{font-size:24px;letter-spacing:.5px}
.hero-en{font-size:12px;letter-spacing:3px;text-transform:uppercase;color:var(--accent);font-weight:700;margin:0}
.hero-intro{grid-column:1/-1;max-width:900px;color:var(--muted);font-size:14px}
.hero-meta{grid-column:1/-1;margin-top:6px;display:flex;gap:10px;flex-wrap:wrap}
.pill{background:color-mix(in srgb,var(--accent) 10%,#fff);color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 30%,#fff);
padding:4px 14px;border-radius:99px;font-size:13px;font-weight:600}
/* ---------- 首页 ---------- */
.idx-hero{text-align:center;padding:32px 20px 26px}
.idx-hero h1{font-size:34px;font-weight:900;letter-spacing:1px;background:linear-gradient(120deg,#4f46e5,#0ea5e9 45%,#10b981);
-webkit-background-clip:text;background-clip:text;color:transparent}
.idx-hero .sub{color:var(--muted);font-size:15px;margin:10px 0 18px}
.idx-hero .sub span{display:block}
.stats{display:flex;gap:14px;justify-content:center;flex-wrap:wrap}
.stat{background:#fff;border:1px solid var(--border);border-radius:14px;padding:8px 20px;box-shadow:var(--shadow);min-width:132px;text-align:center}
.stat b{display:block;font-size:20px;color:var(--text)}
.stat span{font-size:12.5px;color:var(--muted)}
.sec-title{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:800;margin:32px 0 16px}
.sec-title .dot{width:10px;height:10px;border-radius:3px;background:linear-gradient(135deg,#6366f1,#0ea5e9)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.d-card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px;
box-shadow:var(--shadow);transition:.22s;position:relative;overflow:hidden}
.d-card:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--accent) 45%,var(--border))}
.d-card .dc-top{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.d-card .dc-ic{width:46px;height:46px;border-radius:13px;display:flex;align-items:center;justify-content:center;font-size:23px;
background:color-mix(in srgb,var(--accent) 12%,#fff);border:1px solid color-mix(in srgb,var(--accent) 24%,#fff)}
.d-card h3{font-size:18px}
.d-card h3 a{color:var(--text)}
.d-card .dc-en{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:var(--accent);font-weight:700}
.d-card .dc-intro{font-size:13.5px;color:var(--muted);margin-bottom:14px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.dc-chips{display:flex;flex-wrap:wrap;gap:6px}
.dc-chips a{font-size:12px;color:var(--muted);background:#f1f3f9;border:1px solid var(--border);
padding:3px 10px;border-radius:99px;transition:.15s}
.dc-chips a:hover{background:color-mix(in srgb,var(--accent) 12%,#fff);color:var(--accent);border-color:color-mix(in srgb,var(--accent) 35%,var(--border));text-decoration:none}
/* ---------- 速查总表 ---------- */
.tbl-wrap{overflow-x:auto}
.qi-table{width:100%;border-collapse:collapse;background:#fff;border-radius:var(--radius);overflow:hidden;
box-shadow:var(--shadow);font-size:14px}
.qi-table th{background:#f1f3f9;text-align:left;padding:12px 14px;font-size:13px;color:var(--muted);border-bottom:2px solid var(--border)}
.qi-table td{padding:11px 14px;border-bottom:1px solid #eef1f6;vertical-align:top}
.qi-table tr:last-child td{border-bottom:none}
.qi-table tr:hover td{background:#f8f9fd}
.tag{display:inline-block;padding:2px 10px;border-radius:99px;font-size:12px;font-weight:600;
background:color-mix(in srgb,var(--accent) 11%,#fff);color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 28%,#fff)}
/* ---------- 领域页：页签 ---------- */
.tabs{display:flex;gap:8px;overflow-x:auto;padding:6px 2px 10px;margin-bottom:22px;scrollbar-width:thin}
.tab-btn{border:1px solid var(--border);background:#fff;border-radius:12px;padding:9px 18px;font-size:14px;
cursor:pointer;white-space:nowrap;color:var(--muted);font-family:inherit;transition:.18s;box-shadow:var(--shadow)}
.tab-btn b{color:var(--accent);margin-right:7px;font-size:12.5px}
.tab-btn:hover{border-color:color-mix(in srgb,var(--accent) 40%,var(--border));color:var(--text)}
.tab-btn.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.tab-btn.active b{color:#fff}
.tab-panel{display:none}
.tab-panel.active{display:block;animation:fadein .28s}
@keyframes fadein{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
/* ---------- 模型卡 ---------- */
.m-card{background:var(--card);border:1px solid var(--border);border-radius:20px;box-shadow:var(--shadow);
margin-bottom:28px;overflow:hidden;scroll-margin-top:96px}
.m-head{padding:26px 30px 20px;background:linear-gradient(180deg,color-mix(in srgb,var(--accent) 6%,#fff),#fff);
border-bottom:1px solid var(--border)}
.m-title-row{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.m-num{display:inline-block;background:var(--accent);color:#fff;font-weight:800;font-size:13px;
padding:3px 11px;border-radius:9px;letter-spacing:.5px}
.m-head h2{font-size:25px;display:inline}
.m-en{color:var(--muted);font-size:13.5px;font-weight:600}
.m-oneline{margin-top:12px;font-size:15.5px;padding:12px 16px;border-left:4px solid var(--accent);
background:color-mix(in srgb,var(--accent) 6%,#fff);border-radius:0 12px 12px 0;color:var(--text)}
.m-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:14px}
.fact{background:#f8f9fd;border:1px solid var(--border);border-radius:12px;padding:10px 14px}
.fact .fk{display:block;font-size:11.5px;color:var(--muted);margin-bottom:2px;letter-spacing:.5px}
.fact .fv{font-size:13.5px;font-weight:600}
.fact .fv.gold{color:#d97706}
.m-body{padding:8px 30px 28px}
.sec{margin-top:22px}
.sec h3{font-size:17.5px;font-weight:800;display:flex;align-items:center;gap:9px;margin-bottom:12px;
padding-bottom:8px;border-bottom:2px solid color-mix(in srgb,var(--accent) 22%,transparent)}
.sec-ic{width:30px;height:30px;border-radius:9px;background:color-mix(in srgb,var(--accent) 12%,#fff);
display:inline-flex;align-items:center;justify-content:center;font-size:15px;border:1px solid color-mix(in srgb,var(--accent) 22%,#fff)}
.sec p{margin:10px 0;color:#334155}
.sec ul,.sec ol{margin:10px 0 10px 4px;list-style:none}
.sec ul>li{position:relative;padding-left:22px;margin:7px 0}
.sec ul>li::before{content:"";position:absolute;left:4px;top:11px;width:7px;height:7px;border-radius:50%;
background:color-mix(in srgb,var(--accent) 60%,#fff)}
.sec ol{counter-reset:oli}
.sec ol>li{position:relative;padding-left:34px;margin:9px 0;counter-increment:oli}
.sec ol>li::before{content:counter(oli);position:absolute;left:0;top:3px;width:22px;height:22px;border-radius:7px;
background:color-mix(in srgb,var(--accent) 13%,#fff);color:var(--accent);font-weight:800;font-size:12.5px;
display:flex;align-items:center;justify-content:center;border:1px solid color-mix(in srgb,var(--accent) 25%,#fff)}
.sec ul ul,.sec ol ul{margin:6px 0 2px}
.sec ul ul>li::before{background:color-mix(in srgb,var(--accent) 30%,#fff)}
.sec table{border-collapse:collapse;width:100%;margin:12px 0;background:#fff;font-size:14px;border-radius:12px;overflow:hidden}
.sec th{background:color-mix(in srgb,var(--accent) 9%,#fff);text-align:left;padding:9px 13px;font-size:13px;
border-bottom:2px solid color-mix(in srgb,var(--accent) 25%,var(--border))}
.sec td{padding:9px 13px;border-bottom:1px solid #eef1f6}
.sec tr:last-child td{border-bottom:none}
.sec code{background:#eef1f8;border:1px solid var(--border);border-radius:6px;padding:1px 7px;font-size:13px;
font-family:Consolas,"Microsoft YaHei",monospace;color:#c2410c}
.sec strong{color:var(--text)}
/* ---------- pager ---------- */
.pager{display:flex;gap:12px;margin-top:38px}
.pager a{display:block;flex:1;background:#fff;border:1px solid var(--border);border-radius:14px;padding:12px 18px;font-size:14px;
color:var(--text);box-shadow:var(--shadow);transition:.18s;text-align:center}
.pager a:hover{border-color:var(--accent);color:var(--accent);text-decoration:none;transform:translateY(-2px)}
.pager small{display:block;color:var(--muted);font-size:11.5px;margin-bottom:2px}
.pager b{font-size:14.5px}
@media (max-width:1080px){.grid{grid-template-columns:repeat(3,1fr)}}
@media (max-width:620px){.grid{grid-template-columns:1fr}}
@media (max-width:900px){
  .grid{grid-template-columns:repeat(2,1fr)}
  main{padding:22px 14px 50px}
  .hero{padding:30px 22px}
  .idx-hero h1{font-size:32px}
  .m-head,.m-body{padding-left:18px;padding-right:18px}
  .topbar-in{padding:8px 14px}
  .topnav{justify-content:flex-start;width:100%;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:2px}
  .pager{flex-direction:column}
}
/* ---------- 增强模块 ---------- */
.sec figure.fig{margin:14px 0}
.sec figure.fig img{width:100%;height:auto;border:1px solid var(--border);border-radius:12px;display:block}
.sec figure.fig figcaption{margin-top:10px;font-size:13px;color:#475569;background:#f8fafc;
border:1px dashed #cbd5e1;border-radius:10px;padding:11px 15px;line-height:1.7}
.sec-qr{border:2px solid color-mix(in srgb,var(--accent) 40%,transparent);border-radius:16px;
padding:6px 20px 12px;background:color-mix(in srgb,var(--accent) 3%,#fff)}
.sec-dlg .sec-body p:first-of-type{background:#fef2f2;border-radius:10px;padding:10px 14px}
.scene-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-bottom:8px}
@media (max-width:760px){.scene-grid{grid-template-columns:1fr}}
.scene{background:#fff;border:1px solid var(--border);border-radius:14px;padding:14px 18px;box-shadow:var(--shadow)}
.scene b{display:block;margin-bottom:8px;font-size:14.5px}
.scene .sc-chips{display:flex;flex-wrap:wrap;gap:6px}
.scene .sc-chips a{font-size:12px;color:var(--muted);background:#f1f3f9;border:1px solid var(--border);
padding:3px 10px;border-radius:99px;transition:.15s}
.scene .sc-chips a:hover{color:var(--accent);border-color:color-mix(in srgb,var(--accent) 35%,var(--border));text-decoration:none}
.map-wrap{background:#fff;border:1px solid var(--border);border-radius:14px;padding:10px;box-shadow:var(--shadow)}
.map-wrap img{width:100%;height:auto;border-radius:8px;display:block}
/* ---------- 领域页：使用场景页签 ---------- */
.dsc-intro{margin:2px 0 18px;color:var(--muted);font-size:14px;line-height:1.75;
background:color-mix(in srgb,var(--accent) 5%,#fff);border:1px dashed color-mix(in srgb,var(--accent) 30%,var(--border));
border-radius:12px;padding:12px 18px}
.dsc-card{background:var(--card);border:1px solid var(--border);border-radius:16px;box-shadow:var(--shadow);
padding:20px 26px;margin-bottom:16px}
.dsc-head{display:flex;align-items:center;gap:12px;margin-bottom:6px}
.dsc-no{flex:none;width:32px;height:32px;border-radius:10px;display:flex;align-items:center;justify-content:center;
font-weight:700;font-size:14.5px;color:var(--accent);
background:color-mix(in srgb,var(--accent) 12%,#fff);border:1px solid color-mix(in srgb,var(--accent) 30%,#fff)}
.dsc-card h4{margin:0;font-size:17px;color:var(--text)}
.dsc-card .sec-body ul{list-style:none;margin:4px 0 0;padding:0}
.dsc-card .sec-body li{position:relative;padding:8px 0 8px 20px;line-height:1.9;color:var(--text);
border-bottom:1px dashed #eef1f6}
.dsc-card .sec-body li:last-child{border-bottom:none}
.dsc-card .sec-body li::before{content:"";position:absolute;left:3px;top:17px;width:7px;height:7px;border-radius:50%;
background:color-mix(in srgb,var(--accent) 45%,#fff)}
.dsc-card .sec-body li strong{color:var(--accent);margin-right:5px}
a.dsc-chip{display:inline-block;padding:1px 9px;margin:0 1px;border-radius:99px;font-size:12.5px;font-weight:600;
background:color-mix(in srgb,var(--accent) 10%,#fff);color:var(--accent);
border:1px solid color-mix(in srgb,var(--accent) 30%,#fff);text-decoration:none;white-space:nowrap;cursor:pointer}
a.dsc-chip:hover{background:color-mix(in srgb,var(--accent) 20%,#fff)}
.dsc-tag{flex:none;padding:1px 10px;border-radius:99px;font-size:12px;font-weight:600;
background:color-mix(in srgb,var(--accent) 10%,#fff);color:var(--accent);
border:1px solid color-mix(in srgb,var(--accent) 30%,#fff)}
.dsc-filter{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
.dsc-filter button{border:1px solid var(--border);background:#fff;border-radius:999px;
padding:4px 14px;font-size:13px;color:var(--muted);cursor:pointer;font-family:inherit;line-height:1.5}
.dsc-filter button:hover{border-color:color-mix(in srgb,var(--accent) 40%,var(--border));color:var(--accent)}
.dsc-filter button.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
'''

JS_TAB = '''<script>
(function(){
  var tabs=document.querySelectorAll('.tab-btn');
  if(!tabs.length)return;
  function act(id,scroll){
    tabs.forEach(function(b){b.classList.toggle('active',b.dataset.tab===id);});
    var panels=document.querySelectorAll('.tab-panel');
    panels.forEach(function(p){p.classList.toggle('active',p.id===id);});
    if(scroll!==false){
      var t=document.querySelector('.tabs');
      var y=t.getBoundingClientRect().top+window.pageYOffset-84;
      window.scrollTo({top:y,behavior:'smooth'});
    }
  }
  tabs.forEach(function(b){
    b.addEventListener('click',function(){
      act(b.dataset.tab);
      history.replaceState(null,'','#'+b.dataset.tab);
    });
  });
  var h=location.hash?location.hash.slice(1):'';
  if(h&&document.getElementById(h)){act(h);}
  window.addEventListener('hashchange',function(){
    var hh=location.hash?location.hash.slice(1):'';
    if(hh&&document.getElementById(hh)){act(hh);}
  });
  var filters=document.querySelectorAll('.dsc-filter');
  filters.forEach(function(f){
    f.addEventListener('click',function(e){
      var b=e.target.closest('button');if(!b)return;
      f.querySelectorAll('button').forEach(function(x){x.classList.remove('on')});
      b.classList.add('on');
      var t=b.getAttribute('data-ftag');
      var panel=f.closest('.tab-panel')||document;
      panel.querySelectorAll('.dsc-card').forEach(function(c){
        c.style.display=(!t||c.getAttribute('data-tag')===t)?'':'none';
      });
    });
  });
})();
</script>'''

# ---------------------------------------------------------------- 页面模板

def topnav(cur_slug):
    links = ['<a href="index.html" class="%s">🏠 总览</a>' % ('active' if cur_slug is None else '')]
    for d in DOMAINS:
        cls = ' class="active"' if d['slug'] == cur_slug else ''
        links.append('<a href="%s.html"%s>%s %s</a>' % (d['slug'], cls, d['icon'], d['name']))
    return '\n'.join(links)

def page(title, body, cur_slug, accent='#6366f1', with_tabs=False):
    return ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            '<title>' + title + ' · 思维模型百科</title>\n<style>\n'
            + CSS + '\n</style>\n</head>\n<body style="--accent:' + accent + '">\n'
            '<header class="topbar"><div class="topbar-in">\n'
            '<a class="brand" href="index.html"><span class="b-ic">🧭</span>思维模型百科</a>\n'
            '<nav class="topnav">\n' + topnav(cur_slug) + '\n</nav>\n</div></header>\n<main>\n'
            + body + '\n</main>\n'
            '<div class="footer">思维模型百科 · 个人学习速查手册 · 生成于 ' + TODAY + '</div>\n'
            + (JS_TAB + '\n' if with_tabs else '')
            + '</body>\n</html>')

def facts_html(model):
    if not model['facts']:
        return ''
    cells = []
    for k, v in model['facts']:
        gold = ' gold' if '难度' in k else ''
        cells.append('<div class="fact"><span class="fk">%s</span><span class="fv%s">%s</span></div>'
                     % (esc(k), gold, inline(v)))
    return '<div class="m-facts">%s</div>' % ''.join(cells)

def model_card(model):
    secs = []
    SEC_CLS = {'核心图解': 'sec-fig', '对话实录': 'sec-dlg', '模板工具卡': 'sec-tpl',
               '易混淆辨析': 'sec-cmp', '速查卡': 'sec-qr'}
    for title, lines in model['sections']:
        icon = SECTION_ICONS.get(title, '📌')
        cls = 'sec %s' % SEC_CLS.get(title, '')
        secs.append('<div class="%s"><h3><span class="sec-ic">%s</span>%s</h3><div class="sec-body">%s</div></div>'
                    % (cls, icon, esc(title), render_blocks(lines)))
    en = '<span class="m-en">%s</span>' % esc(model['en']) if model['en'] else ''
    return '''<div class="m-head">
  <div class="m-title-row"><span class="m-num">%s</span><h2>%s</h2>%s</div>
  <div class="m-oneline">“%s”</div>
  %s
</div>
<div class="m-body">
%s
</div>''' % (esc(model['num']), esc(model['zh']), en,
             esc(model['oneline']), facts_html(model), '\n'.join(secs))

def linkify_scene_text(html_text, links, cur_slug):
    """场景卡 HTML 中，把模型中文名替换为可点击 chip。

    links: {模型中文名: (slug, mid)}；同领域模型生成页内锚点，跨领域生成跨页链接。
    两步占位替换（先全部换成 \x00i\x00 占位，再展开成链接），防止长名含短名时嵌套替换。
    """
    names = sorted(links.keys(), key=len, reverse=True)
    for i, name in enumerate(names):
        if name in html_text:
            html_text = html_text.replace(name, '\x00%d\x00' % i)
    for i, name in enumerate(names):
        ph = '\x00%d\x00' % i
        if ph in html_text:
            slug, mid = links[name]
            href = '#%s' % mid if slug == cur_slug else '%s.html#%s' % (slug, mid)
            html_text = html_text.replace(ph, '<a class="dsc-chip" href="%s">%s</a>' % (href, esc(name)))
    return html_text

def scenes_panel_html(d, scenes, links):
    """领域页「使用场景」页签面板：场景卡流 + 顶部导语；卡带「对象」标签时附分类筛选条。"""
    cards = []
    tag_order, tag_count = [], {}
    for n, (title, lines, tag) in enumerate(scenes, 1):
        body = linkify_scene_text(render_blocks(lines), links, d['slug'])
        badge = '<span class="dsc-tag">%s</span>' % esc(tag) if tag else ''
        data_attr = ' data-tag="%s"' % esc(tag) if tag else ''
        cards.append('<div class="dsc-card"%s><div class="dsc-head"><span class="dsc-no">%d</span>'
                     '%s<h4>%s</h4></div><div class="sec-body">%s</div></div>'
                     % (data_attr, n, badge, esc(title), body))
        if tag:
            tag_count[tag] = tag_count.get(tag, 0) + 1
            if tag not in tag_order:
                tag_order.append(tag)
    filter_html = ''
    if tag_order:
        chips = ['<button class="on" data-ftag="">全部 %d</button>' % len(scenes)]
        chips += ['<button data-ftag="%s">%s %d</button>' % (esc(t), esc(t), tag_count[t])
                  for t in tag_order]
        filter_html = '<div class="dsc-filter">%s</div>' % ''.join(chips)
    intro = ('按任务场景查用法：每张场景卡给出「何时用 → 动线 → 话术 → 避坑」四要素；'
             '动线中的模型名可点击直达对应详解页签。')
    return '<div class="dsc-intro">%s</div>%s%s' % (intro, filter_html, ''.join(cards))

def domain_page(d, intro, models, prev, nxt, scenes=None, links=None):
    btns, panels = [], []
    for i, m in enumerate(models):
        active = ' active' if i == 0 else ''
        btns.append('<button class="tab-btn%s" data-tab="%s"><b>%s</b>%s</button>'
                    % (active, m['mid'], esc(m['num']), esc(m['zh'])))
        panels.append('<section class="m-card tab-panel%s" id="%s">%s</section>'
                      % (active, m['mid'], model_card(m)))
    if scenes:
        btns.append('<button class="tab-btn" data-tab="sc-%s"><b>🗺</b>使用场景</button>' % d['no'])
        panels.append('<section class="tab-panel" id="sc-%s">%s</section>'
                      % (d['no'], scenes_panel_html(d, scenes, links or {})))

    def pg_link(dd, label, side):
        if dd is None:
            return '<div class="pg-side %s"></div>' % ('r' if side else '')
        return ('<div class="pg-side %s"><a href="%s.html"><small>%s</small><b>%s %s</b></a></div>'
                % ('r' if side else '', dd['slug'], label, dd['icon'], dd['name']))

    pager = ('<nav class="pager">%s<div class="pg-mid"><a href="index.html"><small>目录</small><b>🏠 返回总览</b></a></div>%s</nav>'
             % (pg_link(prev, '← 上一领域', False), pg_link(nxt, '下一领域 →', True)))

    body = '''<div class="hero" style="--accent:%s">
<div class="hero-badge">%s</div>
<h1>%s</h1>
<div class="hero-en">%s</div>
<p class="hero-intro">%s</p>
<div class="hero-meta"><span class="pill">%d 个模型</span><span class="pill">图解 · 模板 · 速查卡</span><span class="pill">页签切换</span></div>
</div>
<nav class="tabs">%s</nav>
%s
%s''' % (d['color'], d['icon'], d['name'], d['en'], esc(intro), len(models),
         ''.join(btns), '\n'.join(panels), pager)
    return page(d['name'], body, d['slug'], d['color'], with_tabs=True)

SCENES = [
    ('要做一个重大决定', [('3.4', '双向门决策'), ('3.2', '10/10/10 法则'), ('3.1', '加权决策矩阵'), ('1.5', '第二序思维'), ('3.3', '事前验尸法')]),
    ('要写一份方案 / 标书', [('1.4', '5W2H 分析法'), ('1.3', '金字塔原理'), ('2.1', 'SCQA 叙事框架'), ('10.3', '证据金字塔'), ('8.5', '峰终定律')]),
    ('要谈一场艰难的对话', [('2.4', '3F 倾听法'), ('2.3', '非暴力沟通'), ('2.2', '乔哈里视窗'), ('11.3', '应对双路径模型')]),
    ('团队业绩 / 流程长期低迷', [('12.4', '系统基模'), ('12.1', '增强回路与调节回路'), ('12.5', '杠杆点'), ('6.3', 'PDCA 循环')]),
    ('想学一门新技能', [('4.2', '刻意练习'), ('4.1', '费曼技巧'), ('4.3', '间隔重复'), ('8.4', '心流理论')]),
    ('时间不够用、天天救火', [('5.1', '艾森豪威尔矩阵'), ('5.3', '时间块工作法'), ('5.5', 'GTD 工作法'), ('5.4', '深度工作')]),
    ('要说服客户 / 领导', [('9.1', '影响力六原则'), ('9.4', '框架效应'), ('9.5', '故事化说服'), ('15.3', 'AIDA 模型')]),
    ('需要创新方案', [('7.1', '设计思维'), ('7.2', 'SCAMPER 奔驰法'), ('7.3', '头脑风暴法'), ('7.4', '逆向思维')]),
    ('情绪压力大、内耗', [('11.1', '情绪 ABC 理论'), ('11.2', '认知重评'), ('11.3', '应对双路径模型'), ('11.5', '自我关怀')]),
    ('信息不知道该不该信', [('10.4', '横向阅读法'), ('10.1', '图尔敏论证模型'), ('10.2', '常见逻辑谬误'), ('10.5', 'CRAAP 检验法')]),
    ('带团队 / 定目标', [('6.1', 'SMART 原则'), ('6.2', 'OKR'), ('6.5', '情境领导模型'), ('2.5', 'PREP 结构化表达')]),
    ('育儿冲突 / 辅导作业', [('13.3', '正面管教'), ('13.4', 'PET 父母效能训练'), ('13.2', '教养方式四类型'), ('13.5', '自我决定理论')]),
]

def scenes_html_for(domains_data):
    slug_by_no = {}
    for d, _ in domains_data:
        slug_by_no[d['no']] = d['slug']
    cards = []
    for title, models in SCENES:
        chips = []
        for num, name in models:
            slug = slug_by_no.get(num.split('.')[0].zfill(2), '')
            mid = 'm-' + num.replace('.', '-')
            chips.append('<a href="%s.html#%s">%s %s</a>' % (slug, mid, num, esc(name)))
        cards.append('<div class="scene"><b>%s</b><div class="sc-chips">%s</div></div>'
                     % (esc(title), ''.join(chips)))
    return ('<div class="sec-title"><span class="dot"></span>🗺 场景反查：遇到 X，用什么</div>'
            '<div class="scene-grid">%s</div>' % ''.join(cards))

def map_html_for():
    import os as _os
    path = _os.path.join(BASE, 'assets', 'model-map.svg')
    if not _os.path.exists(path):
        return ''
    return ('<div class="sec-title"><span class="dot"></span>🧩 模型地图：15 领域 76 模型全景</div>'
            '<div class="map-wrap"><img src="../assets/model-map.svg" '
            'alt="思维模型地图：15 个领域的 76 个模型及其组合路径"></div>')

def index_page(domains_data):
    cards = []
    idx_rows = []
    total = 0
    for d, (intro, models, scenes) in domains_data:
        chips = ''.join('<a href="%s.html#%s">%s %s</a>' % (d['slug'], m['mid'], esc(m['num']), esc(m['zh']))
                        for m in models)
        cards.append('''<div class="d-card" style="--accent:%s">
<div class="dc-top"><div class="dc-ic">%s</div><div><h3><a href="%s.html">%s</a></h3><div class="dc-en">%s</div></div></div>
<p class="dc-intro">%s</p>
<div class="dc-chips">%s</div>
</div>''' % (d['color'], d['icon'], d['slug'], d['name'], d['en'], esc(intro), chips))
        for m in models:
            total += 1
            idx_rows.append('<tr><td><b>%s</b></td><td><a href="%s.html#%s">%s</a></td>'
                            '<td><span class="tag" style="--accent:%s">%s</span></td><td>%s</td></tr>'
                            % (esc(m['num']), d['slug'], m['mid'], esc(m['zh']),
                               d['color'], d['name'], esc(m['oneline'])))
    scenes_html = scenes_html_for(domains_data)
    map_html = map_html_for()
    body = '''<div class="idx-hero">
<h1>思维模型百科</h1>
<p class="sub"><span>15 大领域 · %d 个最主流模型 · 个人学习速查手册</span><span>七段式详解 + 五类增强模块：核心图解 · 对话实录 · 模板工具卡 · 易混淆辨析 · 一页速查卡</span></p>
<div class="stats">
<div class="stat"><b>15</b><span>大领域</span></div>
<div class="stat"><b>%d</b><span>个主流模型</span></div>
<div class="stat"><b>76</b><span>张核心图解</span></div>
<div class="stat"><b>100%%</b><span>可离线浏览</span></div>
</div>
<p style="margin-top:16px"><a href="速查卡合集.html" style="display:inline-block;background:#fff;border:1px solid var(--border);
border-radius:99px;padding:7px 20px;font-size:13.5px;font-weight:700;color:var(--accent);box-shadow:var(--shadow)">🖨 速查卡合集 · 打印版（76 张）</a></p>
</div>
<div class="sec-title"><span class="dot"></span>十五大领域</div>
<div class="grid">
%s
</div>
<div class="sec-title"><span class="dot"></span>全模型速查索引</div>
<div class="tbl-wrap"><table class="qi-table">
<thead><tr><th style="width:64px">#</th><th style="width:200px">模型</th><th style="width:150px">领域</th><th>一句话定义</th></tr></thead>
<tbody>
%s
</tbody></table></div>
%s%s
<p style="color:#94a3b8;font-size:13px;margin-top:26px">💡 每个领域页以页签呈现模型；每个模型：速览卡 → 核心图解 → 核心原理 → 使用方法 →（对话实录 → 模板工具卡）→ 适用与不适用 → 实例 → 延伸与组合 →（易混淆辨析）→ 常见误区 → 速查卡。括号内为按模型类型启用的增强模块；部分领域页签末尾附「使用场景」——按高频任务给出模型组合动线、话术与避坑。</p>''' % (total, total, '\n'.join(cards), '\n'.join(idx_rows), scenes_html, map_html)
    return page('总览', body, None, '#6366f1')

def overview_md(domains_data):
    rows = []
    total = 0
    for d, (intro, models, scenes) in domains_data:
        for m in models:
            total += 1
            one = m['oneline'].replace('|', '／')
            rows.append('| %s | %s | [%s](html/%s.html#%s) | %s |'
                        % (m['num'], d['name'], m['zh'], d['slug'], m['mid'], one))
    lines = []
    a = lines.append
    a('# 思维模型百科 · 总览')
    a('')
    a('> **15 大领域 · %d 个主流思维模型 · 个人学习速查手册**（生成日期：%s）' % (total, TODAY))
    a('')
    a('## 📖 使用说明')
    a('')
    a('本手册收录 15 个领域共 %d 个主流思维模型，每个模型在统一七段式结构（速览卡 → 核心原理 → 使用方法 → 适用与不适用 → 实例 → 延伸与组合 → 常见误区）基础上，配备五类增强模块：' % total)
    a('**📊 核心图解**（一图还原模型结构 + "怎么看"导览）、**🗣️ 对话实录**（❌直觉版 vs ✅模型版，交互类模型）、**🃏 模板工具卡**（复制即填的工作表）、**⚖️ 易混淆辨析**（与相邻模型的对比）、**📌 一页速查卡**（复习用的 200 字浓缩版）。')
    a('')
    a('- **HTML 版（推荐）**：用浏览器打开 `html/index.html`，由总目录页进入各领域页面；每个领域页以 5 个页签呈现模型，支持锚点直达与离线浏览；部分领域（沟通表达）页签末尾附「使用场景」——按高频任务给出模型组合动线、话术与避坑')
    a('- **速查卡合集（打印版）**：`html/速查卡合集.html`——76 张一页速查卡的独立合集页，打印建议 A4 纵向双面，或"打印 → 另存为 PDF"随身携带')
    a('- **增强格式演示**：`html/demo-enhanced.html`——5 个代表模型的增强模块完整形态样例')
    a('- **Markdown 版**：各领域详解见 `md/` 目录下 15 个文件')
    a('- **模型组合建议**：先决策后执行——决策判断领域选工具拍板 → 目标与管理领域定目标建流程 → 时间与效率领域安排执行 → 学习成长领域持续精进')
    a('')
    a('## 🗂 模型总索引')
    a('')
    a('| # | 领域 | 模型 | 一句话定义 |')
    a('|---|------|------|-----------|')
    for r in rows:
        a(r)
    a('')
    a('## 🗺 场景反查：遇到 X，用什么')
    a('')
    a('| 场景 | 推荐模型组合（按使用顺序） |')
    a('|---|---|')
    for title, models in SCENES:
        a('| %s | %s |' % (title, ' → '.join('%s %s' % (n, m) for n, m in models)))
    a('')
    a('## 📁 文件结构')
    a('')
    a('```')
    a('思维模型百科/')
    a('├── 总览.md                  ← 本文件（全模型索引 + 场景反查）')
    a('├── 内容增强方案.md           ← 五类增强模块的设计规范与全模型规格')
    a('├── assets/                  ← 76 张核心图解 SVG + 模型地图')
    a('├── md/                      ← Markdown 版详解（15 个领域，含增强模块）')
    for d in DOMAINS:
        a('│   ├── %s' % d['md'])
    a('└── html/                    ← HTML 版（浏览器打开 index.html）')
    a('    ├── index.html           ← 总目录 + 全模型速查索引 + 场景反查 + 模型地图')
    a('    ├── 速查卡合集.html        ← 76 张速查卡打印版')
    a('    ├── demo-enhanced.html    ← 增强格式演示页')
    for d in DOMAINS:
        a('    ├── %s.html' % d['slug'])
    a('```')
    a('')
    return '\n'.join(lines)

# ---------------------------------------------------------------- 主流程

def main():
    os.makedirs(HTML_DIR, exist_ok=True)
    domains_data = []
    for d in DOMAINS:
        path = os.path.join(MD_DIR, d['md'])
        if not os.path.exists(path):
            raise SystemExit('缺少 MD 文件: %s' % path)
        intro, models = parse_domain_md(path)
        scenes = parse_domain_scenes(path)
        for j, (sc_title, sc_lines, _sc_tag) in enumerate(scenes, 1):
            if not sc_title.strip() or len([l for l in sc_lines if l.strip()]) < 3:
                raise SystemExit('[FAIL] %s 第 %d 张场景卡内容过少（%s）——需「何时用/动线/话术/避坑」至少三行'
                                 % (d['md'], j, sc_title or '无标题'))
        if len(models) not in (5, 6):
            raise SystemExit('[FAIL] %s 解析到 %d 个模型（应为 5-6 个）' % (d['md'], len(models)))
        BASE_SECTIONS = {'核心原理', '使用方法', '适用与不适用', '实例', '延伸与组合', '常见误区'}
        EXTRA_SECTIONS = {'核心图解', '对话实录', '模板工具卡', '易混淆辨析', '速查卡'}
        for m in models:
            titles = [s[0] for s in m['sections']]
            missing = BASE_SECTIONS - set(titles)
            unknown = set(titles) - BASE_SECTIONS - EXTRA_SECTIONS
            dup = set(t for t in titles if titles.count(t) > 1)
            if missing or unknown or dup:
                raise SystemExit('[FAIL] %s %s 小节异常（缺 %s / 未知 %s / 重复 %s），小节：%s'
                                 % (d['md'], m['num'],
                                    ','.join(sorted(missing)) or '-',
                                    ','.join(sorted(unknown)) or '-',
                                    ','.join(sorted(dup)) or '-',
                                    ' / '.join(titles)))
        domains_data.append((d, (intro, models, scenes)))

    # 全书模型名 -> 页签锚点映射（供场景卡模型 chip 链接）
    MODEL_LINKS = {}
    for d, (intro, models, scenes) in domains_data:
        for m in models:
            MODEL_LINKS[m['zh']] = (d['slug'], m['mid'])

    total = 0
    for i, (d, (intro, models, scenes)) in enumerate(domains_data):
        prev = domains_data[i - 1][0] if i > 0 else None
        nxt = domains_data[i + 1][0] if i < len(domains_data) - 1 else None
        html = domain_page(d, intro, models, prev, nxt, scenes, MODEL_LINKS)
        out = os.path.join(HTML_DIR, d['slug'] + '.html')
        with open(out, 'w', encoding='utf-8') as f:
            f.write(html)
        total += len(models)
        print('[OK] %-30s %d 个模型 -> %s.html' % (d['md'], len(models), d['slug']))

    idx = index_page(domains_data)
    with open(os.path.join(HTML_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(idx)
    print('[OK] %-30s %d 个模型 -> index.html' % ('总目录', total))

    with open(os.path.join(BASE, '总览.md'), 'w', encoding='utf-8') as f:
        f.write(overview_md(domains_data))
    print('[OK] 总览.md 已生成')
    print('\n汇总：%d 个领域 / %d 个模型 / %d 个 HTML 页面' % (len(DOMAINS), total, len(DOMAINS) + 1))

if __name__ == '__main__':
    main()