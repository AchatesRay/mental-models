# -*- coding: utf-8 -*-
"""修复组装产生的"粘行标题"（### 未位于行首）问题 + 修正组装脚本防止复发"""
import io
import os
import re

BASE = r"D:/Qagent/Project/思维模型百科"
MD_DIR = os.path.join(BASE, "md")

files = ['01-思考与思维.md', '02-沟通表达.md', '03-决策判断.md', '04-学习成长.md',
         '05-时间与效率.md', '06-目标与管理.md', '07-创新方法.md', '08-心理认知.md',
         '09-影响力与说服.md', '10-信息甄别与批判性思维.md', '11-情绪与压力管理.md',
         '12-系统思考.md', '13-育儿理念.md', '14-学会提问.md', '15-销售沟通.md']

fixed = 0
for fn in files:
    p = os.path.join(MD_DIR, fn)
    s = io.open(p, encoding='utf-8').read()
    # 找出所有未位于行首的 ### 标题（前一个字符不是 \n）
    hits = [m for m in re.finditer(r'(?<!\n)###\s', s)]
    if not hits:
        continue
    for m in hits:
        # 在 ### 前插入两个换行
        pass
    # 从后往前替换，避免位置偏移
    for m in reversed(hits):
        s = s[:m.start()] + '\n\n' + s[m.start():]
        fixed += 1
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    for m in hits:
        print('%s: 修复粘行标题（%s 后）' % (fn, s[max(0, m.start()-20):m.start()].strip()[-12:]))

print('共修复', fixed, '处')

# ---- 修正组装脚本：插入块前确保换行分隔 ----
ap = os.path.join(BASE, "Temp", "assemble_enhance.py")
a = io.open(ap, encoding='utf-8').read()
old = "        block = '\\n'.join(['### ' + title, '', body]) + '\\n\\n'"
new = ("        block = '\\n'.join(['### ' + title, '', body]) + '\\n\\n'\n"
       "        if pos > 0 and md[pos - 1] != '\\n':\n"
       "            block = '\\n\\n' + block")
assert old in a, 'assembler anchor not found'
a = a.replace(old, new, 1)
io.open(ap, 'w', encoding='utf-8', newline='\n').write(a)
print('assemble_enhance.py 已加固')
