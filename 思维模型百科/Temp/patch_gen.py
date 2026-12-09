# -*- coding: utf-8 -*-
"""升级 generate_html.py：支持图解 figure、新增五个增强小节、场景反查索引、模型地图"""
import io, re

p = r"D:/Qagent/Project/思维模型百科/Temp/generate_html.py"
s = io.open(p, encoding='utf-8').read()

def rep(old, new, cnt=1):
    global s
    if old not in s:
        print("NOT FOUND:", old[:70])
        return False
    s = s.replace(old, new, cnt)
    return True

# ---------- 1. SECTION_ICONS ----------
rep("""SECTION_ICONS = {'核心原理': '🔬', '使用方法': '🛠️', '适用与不适用': '🎯',
                 '实例': '📖', '延伸与组合': '🔗', '常见误区': '⚠️'}""",
    """SECTION_ICONS = {'核心原理': '🔬', '使用方法': '🛠️', '适用与不适用': '🎯',
                 '实例': '📖', '延伸与组合': '🔗', '常见误区': '⚠️',
                 '核心图解': '📊', '对话实录': '🗣️', '模板工具卡': '🃏',
                 '易混淆辨析': '⚖️', '速查卡': '📌'}""")

# ---------- 2. render_blocks 支持 ![题注](path) ----------
rep("""def render_blocks(lines):
    out, i = [], 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.strip() == '---':
            i += 1
            continue
        if line.strip().startswith('|'):""",
    """FIG_RE = re.compile(r'^\\s*!\\[(.*?)\\]\\((.*?)\\)\\s*$')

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
        if line.strip().startswith('|'):""")

rep("""            para = []
            while (i < n and lines[i].strip() and lines[i].strip() != '---'
                   and not lines[i].strip().startswith('|')
                   and not re.match(r'^\\s*([-*]|\\d+\\.)\\s+', lines[i])):
                para.append(lines[i].strip())
                i += 1""",
    """            para = []
            while (i < n and lines[i].strip() and lines[i].strip() != '---'
                   and not lines[i].strip().startswith('|')
                   and not FIG_RE.match(lines[i])
                   and not re.match(r'^\\s*([-*]|\\d+\\.)\\s+', lines[i])):
                para.append(lines[i].strip())
                i += 1""")

# ---------- 3. model_card 按小节加专属 class ----------
rep("""    secs = []
    for title, lines in model['sections']:
        icon = SECTION_ICONS.get(title, '📌')
        secs.append('<div class="sec"><h3><span class="sec-ic">%s</span>%s</h3><div class="sec-body">%s</div></div>'
                    % (icon, esc(title), render_blocks(lines)))""",
    """    secs = []
    SEC_CLS = {'核心图解': 'sec-fig', '对话实录': 'sec-dlg', '模板工具卡': 'sec-tpl',
               '易混淆辨析': 'sec-cmp', '速查卡': 'sec-qr'}
    for title, lines in model['sections']:
        icon = SECTION_ICONS.get(title, '📌')
        cls = 'sec %s' % SEC_CLS.get(title, '')
        secs.append('<div class="%s"><h3><span class="sec-ic">%s</span>%s</h3><div class="sec-body">%s</div></div>'
                    % (cls, icon, esc(title), render_blocks(lines)))""")

# ---------- 4. CSS 追加 ----------
rep("""  .pager{flex-direction:column}
}
'''""",
    """  .pager{flex-direction:column}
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
'''""")

# ---------- 5. 领域页 pill ----------
rep('<span class="pill">%d 个模型</span><span class="pill">七段式详解</span><span class="pill">页签切换</span>',
    '<span class="pill">%d 个模型</span><span class="pill">图解 · 模板 · 速查卡</span><span class="pill">页签切换</span>')

# ---------- 6. 首页文案 + 场景反查 + 模型地图 ----------
rep('<p class="sub"><span>15 大领域 · %d 个最主流模型 · 个人学习速查手册</span><span>每个模型七段式详解：原理 · 方法 · 场景 · 实例 · 延伸 · 误区</span></p>',
    '<p class="sub"><span>15 大领域 · %d 个最主流模型 · 个人学习速查手册</span><span>七段式详解 + 五类增强模块：核心图解 · 对话实录 · 模板工具卡 · 易混淆辨析 · 一页速查卡</span></p>')

rep('<div class="stat"><b>7</b><span>段式统一结构</span></div>',
    '<div class="stat"><b>76</b><span>张核心图解</span></div>')

rep('''<p style="color:#94a3b8;font-size:13px;margin-top:26px">💡 每个领域页面以及页签呈现 5 个模型；每个模型包含：速览卡（提出者 / 上手难度 / 最佳用途）→ 核心原理 → 使用方法 → 适用与不适用 → 实例 → 延伸与组合 → 常见误区。</p>\\' % (total, total, '\\n'.join(cards), '\\n'.join(idx_rows))''',
    '''%s%s
<p style="color:#94a3b8;font-size:13px;margin-top:26px">💡 每个领域页以页签呈现模型；每个模型：速览卡 → 核心图解 → 核心原理 → 使用方法 →（对话实录 → 模板工具卡）→ 适用与不适用 → 实例 → 延伸与组合 →（易混淆辨析）→ 常见误区 → 速查卡。括号内为按模型类型启用的增强模块。</p>\\' % (total, total, '\\n'.join(cards), '\\n'.join(idx_rows), scenes_html, map_html)''')

# 场景数据 + 渲染函数（插入 index_page 之前）
rep('''def index_page(domains_data):''',
    '''SCENES = [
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
            slug = slug_by_no.get(num.split('.')[0], '')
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

def index_page(domains_data):''')

# index_page 内调用 scenes/map
rep("""    body = '''<div class="idx-hero">""",
    """    scenes_html = scenes_html_for(domains_data)
    map_html = map_html_for()
    body = '''<div class="idx-hero">""")

# ---------- 7. overview_md 更新 ----------
rep("""    a('本手册收录 15 个领域共 %d 个主流思维模型，每个模型按统一七段式结构编写：' % total)
    a('**速览卡（一句话定义 / 提出者 / 上手难度 / 最佳用途）→ 核心原理 → 使用方法 → 适用与不适用 → 实例 → 延伸与组合 → 常见误区**。')""",
    """    a('本手册收录 15 个领域共 %d 个主流思维模型，每个模型在统一七段式结构（速览卡 → 核心原理 → 使用方法 → 适用与不适用 → 实例 → 延伸与组合 → 常见误区）基础上，配备五类增强模块：' % total)
    a('**📊 核心图解**（一图还原模型结构 + "怎么看"导览）、**🗣️ 对话实录**（❌直觉版 vs ✅模型版，交互类模型）、**🃏 模板工具卡**（复制即填的工作表）、**⚖️ 易混淆辨析**（与相邻模型的对比）、**📌 一页速查卡**（复习用的 200 字浓缩版）。')""")

rep("""    a('## 📁 文件结构')""",
    """    a('## 🗺 场景反查：遇到 X，用什么')
    a('')
    a('| 场景 | 推荐模型组合（按使用顺序） |')
    a('|---|---|')
    for title, models in SCENES:
        a('| %s | %s |' % (title, ' → '.join('%s %s' % (n, m) for n, m in models)))
    a('')
    a('## 📁 文件结构')""")

rep("""    a('思维模型百科/')
    a('├── 总览.md                  ← 本文件（全模型索引）')
    a('├── md/                      ← Markdown 版详解（15 个领域 × 5 模型）')""",
    """    a('思维模型百科/')
    a('├── 总览.md                  ← 本文件（全模型索引 + 场景反查）')
    a('├── 内容增强方案.md           ← 五类增强模块的设计规范与全模型规格')
    a('├── assets/                  ← 76 张核心图解 SVG + 模型地图')
    a('├── md/                      ← Markdown 版详解（15 个领域，含增强模块）')""")

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print("patched, length:", len(s))
