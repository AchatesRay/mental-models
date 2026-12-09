# -*- coding: utf-8 -*-
"""修复 index_page 尾段：挂载场景反查与模型地图（span 拼接版，无 re.sub 转义风险）"""
import io, re, ast

p = r"D:/Qagent/Project/思维模型百科/Temp/generate_html.py"
s = io.open(p, encoding='utf-8').read()

pat = re.compile(
    r"</tbody></table></div>\s*\n"
    r"(<p style=\"color:#94a3b8;font-size:13px;margin-top:26px\">💡.*?</p>)'''"
    r"\s*%\s*\(total, total, '\\n'\.join\(cards\), '\\n'\.join\(idx_rows\)\)")

m = pat.search(s)
assert m, "pattern not found"

para = m.group(1).replace(
    "每个领域页面以及页签呈现 5 个模型；每个模型包含：速览卡（提出者 / 上手难度 / 最佳用途）→ 核心原理 → 使用方法 → 适用与不适用 → 实例 → 延伸与组合 → 常见误区。",
    "每个领域页以页签呈现模型；每个模型：速览卡 → 核心图解 → 核心原理 → 使用方法 →（对话实录 → 模板工具卡）→ 适用与不适用 → 实例 → 延伸与组合 →（易混淆辨析）→ 常见误区 → 速查卡。括号内为按模型类型启用的增强模块。")

new_block = ("</tbody></table></div>\n%s%s\n" + para
             + "''' % (total, total, '\\n'.join(cards), '\\n'.join(idx_rows), scenes_html, map_html)")

s = s[:m.start()] + new_block + s[m.end():]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
ast.parse(io.open(p, encoding='utf-8').read())
print("patched + syntax OK")
print("verify:", "scenes_html, map_html)" in io.open(p, encoding='utf-8').read())
