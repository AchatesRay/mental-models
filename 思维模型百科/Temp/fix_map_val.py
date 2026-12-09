# -*- coding: utf-8 -*-
"""修复：1) gen_map 路径文字过长 2) 验证器跳过旋转文字误报"""
import io

# ---- 1. gen_map.py：缩短路径文案 ----
p1 = r"D:/Qagent/Project/思维模型百科/Temp/gen_map.py"
s = io.open(p1, encoding='utf-8').read()
old_paths = """PATHS = [
    ('🎯 重大决策', '3.4 双向门 → 3.2 10/10/10 → 3.1 决策矩阵 → 1.5 二阶思维 → 3.3 事前验尸'),
    ('📄 写方案 / 标书', '1.4 5W2H → 1.3 金字塔 → 2.1 SCQA → 10.3 证据金字塔 → 8.5 峰终定律'),
    ('🗣️ 艰难对话', '2.4 3F 倾听 → 2.3 非暴力沟通 → 2.2 乔哈里视窗 → 11.3 应对双路径'),
    ('📉 业绩长期低迷', '12.4 系统基模 → 12.1 回路 → 12.5 杠杆点 → 6.3 PDCA'),
    ('📚 学新技能', '4.2 刻意练习 → 4.1 费曼 → 4.3 间隔重复 → 8.4 心流'),
    ('⏰ 天天救火', '5.1 四象限 → 5.3 时间块 → 5.5 GTD → 5.4 深度工作'),
    ('🤝 说服客户', '9.1 六原则 → 9.4 框架效应 → 9.5 故事化 → 15.3 AIDA'),
    ('🔍 信息甄别', '10.4 横向阅读 → 10.1 图尔敏 → 10.2 谬误清单 → 10.5 CRAAP'),
]"""
new_paths = """PATHS = [
    ('🎯 重大决策', '3.4 双向门 → 3.1 矩阵 → 1.5 二阶 → 3.3 验尸'),
    ('📄 写方案 / 标书', '1.4 5W2H → 1.3 金字塔 → 2.1 SCQA → 8.5 峰终'),
    ('🗣️ 艰难对话', '2.4 3F 倾听 → 2.3 非暴力沟通 → 11.3 双路径'),
    ('📉 业绩长期低迷', '12.4 基模 → 12.1 回路 → 12.5 杠杆点 → 6.3 PDCA'),
    ('📚 学新技能', '4.2 刻意练习 → 4.1 费曼 → 4.3 间隔重复'),
    ('⏰ 天天救火', '5.1 四象限 → 5.3 时间块 → 5.5 GTD'),
    ('🤝 说服客户', '9.1 六原则 → 9.4 框架 → 9.5 故事 → 15.3 AIDA'),
    ('🔍 信息甄别', '10.4 横向阅读 → 10.1 图尔敏 → 10.2 谬误'),
]"""
assert old_paths in s, "PATHS block not found"
s = s.replace(old_paths, new_paths, 1)
io.open(p1, 'w', encoding='utf-8', newline='\n').write(s)
print("gen_map.py fixed")

# ---- 2. validate_enhance.py：跳过带 transform 的旋转文字 ----
p2 = r"D:/Qagent/Project/思维模型百科/Temp/validate_enhance.py"
s2 = io.open(p2, encoding='utf-8').read()
old = """            size = float(el.get('font-size', 12))
            if size < 9.5:
                problems.append('%s 字号过小 %.1fpx：%s' % (tag, size, txt[:18]))
            w = est_width(txt, size)"""
new = """            size = float(el.get('font-size', 12))
            if size < 9.5:
                problems.append('%s 字号过小 %.1fpx：%s' % (tag, size, txt[:18]))
            if 'transform' in el.attrib:
                continue  # 旋转/平移文字不做水平溢出判断
            w = est_width(txt, size)"""
assert old in s2, "validator block not found"
s2 = s2.replace(old, new, 1)
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2)
print("validate_enhance.py fixed")
