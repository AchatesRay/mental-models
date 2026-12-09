# -*- coding: utf-8 -*-
"""校验项目 AGENTS.md 中引用的路径与命令序列有效性"""
import io
import os
import re

BASE = r"D:/Qagent/Project/思维模型百科"
s = io.open(os.path.join(BASE, 'AGENTS.md'), encoding='utf-8').read()

checks = [
    ('全局正本', r"C:\Users\LeiChuanhou\AppData\Roaming\QAgentWork\qagent-share\gateway\user_sso\05e0b07df010253e\AGENTS-GLOBAL.md"),
    ('父工作区 AGENTS', r"D:\Qagent\AGENTS.md"),
    ('父工作区 MEMORY', r"D:\Qagent\MEMORY.md"),
    ('项目记忆', os.path.join(BASE, 'AGENTS.md')),
    ('总览', os.path.join(BASE, '总览.md')),
    ('方案文档', os.path.join(BASE, '内容增强方案.md')),
    ('模型地图', os.path.join(BASE, 'assets', 'model-map.svg')),
    ('速查卡合集', os.path.join(BASE, 'html', '速查卡合集.html')),
    ('演示页', os.path.join(BASE, 'html', 'demo-enhanced.html')),
    ('管线 generate_html', os.path.join(BASE, 'Temp', 'generate_html.py')),
    ('管线 assemble_enhance', os.path.join(BASE, 'Temp', 'assemble_enhance.py')),
    ('管线 validate_enhance', os.path.join(BASE, 'Temp', 'validate_enhance.py')),
    ('管线 final_check', os.path.join(BASE, 'Temp', 'final_check.py')),
    ('管线 gen_map', os.path.join(BASE, 'Temp', 'gen_map.py')),
    ('管线 gen_quickref_book', os.path.join(BASE, 'Temp', 'gen_quickref_book.py')),
    ('SVG 规范正本', os.path.join(BASE, 'Temp', 'svg-templates.md')),
    ('黄金样例 02-3', os.path.join(BASE, 'Temp', 'enhance', '02-3.md')),
    ('黄金样例 01-3', os.path.join(BASE, 'Temp', 'enhance', '01-3.md')),
    ('工作流模板', os.path.join(BASE, '.qagent', 'workflow-scripts', 'workflow_enhance_v4.py')),
]
ok = True
for name, p in checks:
    e = os.path.exists(p)
    ok = ok and e
    print('%s %s -> %s' % ('✅' if e else '❌', name, p))

# md/ 15 个文件与 assets 数量
mds = [f for f in os.listdir(os.path.join(BASE, 'md')) if f.endswith('.md')]
svgs = [f for f in os.listdir(os.path.join(BASE, 'assets')) if f.endswith('.svg')]
print('%s md/ 领域文件 %d 个（应为 15）' % ('✅' if len(mds) == 15 else '❌', len(mds)))
print('%s assets/ SVG %d 个（应为 77）' % ('✅' if len(svgs) == 77 else '❌', len(svgs)))

# AGENTS.md 不含被禁止复制的全局规则关键词（指针原则）
leaks = [k for k in ['红线规则', 'Word 文档处理永久行为规范', '文件产出存放规则'] if k in s]
print('%s 未复制全局规则内容（指针原则）' % ('✅' if not leaks else '❌ 检出：' + ','.join(leaks)))
print('---', 'ALL OK' if ok and len(mds) == 15 and len(svgs) == 77 and not leaks else 'HAS PROBLEM')
