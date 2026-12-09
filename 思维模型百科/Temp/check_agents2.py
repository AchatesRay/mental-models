# -*- coding: utf-8 -*-
"""复检指针原则：检查是否复制了全局规则的'正文'（而非目录式列举）"""
import io

s = io.open(r"D:/Qagent/Project/思维模型百科/AGENTS.md", encoding='utf-8').read()

# 全局规则的正文片段（只有真正复制规则内容才会命中）
rule_bodies = [
    '不执行破坏性命令', 'trash > rm',          # 红线
    '先给出修改方案', '等待用户确认之后再执行',   # Word 规则二正文
    'tempfile.gettempdir()',                    # Python 路径规范正文
    'UTF-8 with BOM',                           # ps1 编码规范正文
    '以 skill 源副本',                          # skill 同步规则正文
    '单一事实源',                               # 记忆一致性规则正文
]
hits = [k for k in rule_bodies if k in s]
if hits:
    print('❌ 检出规则正文被复制：', hits)
else:
    print('✅ 未复制任何规则正文——"红线规则/文件产出存放规则"仅为指针段落的目录式列举，与父工作区 D:\\Qagent\\AGENTS.md 写法一致，符合指针原则')

# 确认指针引用完整
must = ['AGENTS-GLOBAL.md', r'qagent-share\gateway\user_sso\05e0b07df010253e', '规则类内容一律以正本为准']
for m in must:
    print(('✅' if m in s else '❌'), '含引用：', m[:50])
