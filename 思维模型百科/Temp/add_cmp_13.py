# -*- coding: utf-8 -*-
"""给 01-3 黄金样例补易混淆辨析（vs PREP）"""
import io

p = r"D:/Qagent/Project/思维模型百科/Temp/enhance/01-3.md"
s = io.open(p, encoding='utf-8').read()

anchor = "### 速查卡"
block = """### 易混淆辨析

与 **PREP 结构化表达（2.5）** 的一句话区分：金字塔管整篇文档的骨架（多层支撑的静态结构），PREP 管 30 秒即席发言（单层小闭环）；前者是写作架构，后者是说话模板。

| 维度 | 金字塔原理 | PREP 结构化表达 |
|---|---|---|
| 使用场景 | 文档、方案、汇报材料 | 即席发言、快速表态 |
| 结构 | 多层级、可向下延伸 | 单层四步、首尾闭合 |
| 训练目标 | 想清楚、写清楚 | 张口就能说 |

### 速查卡"""

assert anchor in s and "### 易混淆辨析" not in s
s = s.replace(anchor, block, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print("OK")
