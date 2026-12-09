# -*- coding: utf-8 -*-
"""演示页移除实战练习模块（模块 C）"""
import io, re

p = r"D:/Qagent/Project/思维模型百科/html/demo-enhanced.html"
s = io.open(p, encoding='utf-8').read()
n0 = len(s)

# 1. 移除 5 个实战练习 mod 块（从模块 C 标题到下一个 mod/quickref/section 边界）
pat = re.compile(
    r'[ \t]*<div class="mod">\s*<div class="mod-t"><span class="pill">模块 C</span>✍️ 实战练习</div>.*?(?=\n  <div class="mod">|\n  <div class="quickref">|\n</section>)',
    re.S)
s, cnt = pat.subn('', s)
print("removed quiz mod blocks:", cnt)

# 2. 移除 quiz CSS
s, c2 = re.subn(r'/\* quiz \*/.*?\.quiz-tip\{[^}]*\}\n', '', s, flags=re.S)
print("removed quiz css:", c2)

# 3. hero 文案与 chips
s = s.replace('本页在其后追加六个补充模块', '本页在其后追加五个补充模块')
s = s.replace('<span>✍️ 实战练习</span>', '')

# 4. legend 卡片
s = s.replace('  <div class="lg"><b>✍️ 实战练习</b><small>情景选择 + 应用 + 辨析三题型，折叠参考答案</small></div>\n', '')

# 5. 各模型 oneline 描述
for a, b in [('+ 练习 + 模板 + 速查卡', '+ 模板 + 速查卡'),
             ('对话实录 + 练习 + 检查卡', '对话实录 + 速查卡'),
             ('+ 练习 + 排程模板 + 速查卡', '+ 排程模板 + 速查卡'),
             ('+ 练习 + 诊断画布 + 速查卡', '+ 诊断画布 + 速查卡')]:
    if a in s:
        s = s.replace(a, b)
    else:
        print("oneline NOT FOUND:", a)

# 6. footer 提到模块数
s = s.replace('图解 + 对话实录 + 模板工具卡 + 易混辨析 + 速查卡', '图解 + 对话实录 + 模板工具卡 + 易混辨析 + 速查卡')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print("OK", n0, "->", len(s))
assert '实战练习' not in s, "still has 实战练习"
assert 'quiz-q' not in s, "still has quiz css class"
print("clean")
