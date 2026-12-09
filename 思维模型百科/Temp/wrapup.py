# -*- coding: utf-8 -*-
"""收尾：1) 总览与首页加入速查卡合集/演示页链接 2) 方案文档加完成标记"""
import io

# ---- 1a. generate_html.py: overview_md 文件结构与使用说明 ----
p = r"D:/Qagent/Project/思维模型百科/Temp/generate_html.py"
s = io.open(p, encoding='utf-8').read()

def rep(old, new):
    global s
    assert old in s, 'NOT FOUND: ' + old[:60]
    s = s.replace(old, new, 1)

rep("""    a('- **HTML 版（推荐）**：用浏览器打开 `html/index.html`，由总目录页进入各领域页面；每个领域页以 5 个页签呈现模型，支持锚点直达与离线浏览')""",
    """    a('- **HTML 版（推荐）**：用浏览器打开 `html/index.html`，由总目录页进入各领域页面；每个领域页以 5 个页签呈现模型，支持锚点直达与离线浏览')
    a('- **速查卡合集（打印版）**：`html/速查卡合集.html`——76 张一页速查卡的独立合集页，打印建议 A4 纵向双面，或"打印 → 另存为 PDF"随身携带')
    a('- **增强格式演示**：`html/demo-enhanced.html`——5 个代表模型的增强模块完整形态样例')""")

rep("""    a('    ├── index.html           ← 总目录 + 全模型速查索引')""",
    """    a('    ├── index.html           ← 总目录 + 全模型速查索引 + 场景反查 + 模型地图')
    a('    ├── 速查卡合集.html        ← 76 张速查卡打印版')
    a('    ├── demo-enhanced.html    ← 增强格式演示页')""")

# ---- 1b. index_page 首页 hero 下加速查卡入口 ----
rep("""<div class="stats">
<div class="stat"><b>15</b><span>大领域</span></div>
<div class="stat"><b>%d</b><span>个主流模型</span></div>
<div class="stat"><b>76</b><span>张核心图解</span></div>
<div class="stat"><b>100%%</b><span>可离线浏览</span></div>
</div>""",
    """<div class="stats">
<div class="stat"><b>15</b><span>大领域</span></div>
<div class="stat"><b>%d</b><span>个主流模型</span></div>
<div class="stat"><b>76</b><span>张核心图解</span></div>
<div class="stat"><b>100%%</b><span>可离线浏览</span></div>
</div>
<p style="margin-top:16px"><a href="速查卡合集.html" style="display:inline-block;background:#fff;border:1px solid var(--border);
border-radius:99px;padding:7px 20px;font-size:13.5px;font-weight:700;color:var(--accent);box-shadow:var(--shadow)">🖨 速查卡合集 · 打印版（76 张）</a></p>""")

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
import ast
ast.parse(io.open(p, encoding='utf-8').read())
print('generate_html.py updated + syntax OK')

# ---- 2. 内容增强方案.md 加完成标记 ----
p2 = r"D:/Qagent/Project/思维模型百科/内容增强方案.md"
s2 = io.open(p2, encoding='utf-8').read()
old2 = '> 📌 **执行决策（2026-09-05）**：经确认，**实战练习模块（原模块 C）不落地**；其余模块（核心图解、对话实录、模板工具卡、易混淆辨析、速查卡）与全书级增强**全量执行**。本文各模型条目中出现的"练习"设计仅作可选参考。'
new2 = (old2 + '\n>\n> ✅ **落地状态（2026-09-06）：已全量完成**——76 张核心图解、34 段对话实录、76 张模板工具卡、24 组易混淆辨析、76 张速查卡、模型地图、场景反查索引、打印版速查卡合集（`html/速查卡合集.html`）全部交付并通过校验；HTML 管线已升级支持图解与新小节。')
assert old2 in s2, 'plan anchor not found'
s2 = s2.replace(old2, new2, 1)
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2)
print('内容增强方案.md 已加完成标记')
