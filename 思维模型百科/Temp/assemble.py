# -*- coding: utf-8 -*-
"""组装脚本：将 Temp/parts/ 下的 55 个模型片段拼接为 11 个领域 MD 文件
用法：python assemble.py          （拼接所有片段齐全的领域）
      python assemble.py --list   （仅检查片段完整性）
"""
import os
import re
import sys
import io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_DIR = os.path.join(BASE, 'md')
PARTS_DIR = os.path.join(BASE, 'Temp', 'parts')

DOMAINS = [
    dict(no='01', name='思考与思维', file='01-思考与思维.md',
         intro='思考模型是「思考的脚手架」：面对复杂、模糊、无先例可循的问题时，它们提供结构化的思考路径，防止你被直觉带偏或陷入信息海洋。本领域与「决策判断」的边界在于：这里管的是如何把问题想透，而非在方案之间抉择。'),
    dict(no='02', name='沟通表达', file='02-沟通表达.md',
         intro='沟通模型解决「信息如何无损传递」的问题：怎么说对方才听得进，怎么听才听得到真话。本领域聚焦单次交互的信息质量，与「影响力与说服」（改变态度）和「销售沟通」（成交流程）相区分，覆盖说、听、问三个环节。'),
    dict(no='03', name='决策判断', file='03-决策判断.md',
         intro='决策模型对抗两个天敌：选择困难（信息过载不敢拍板）和直觉偏差（拍得太快）。本领域覆盖从多方案比较、时间权衡、风险预演到不可逆性分类、期望值计算的完整决策工具箱，让每个决定透明、可审计、可复盘。'),
    dict(no='07', name='创新方法', file='07-创新方法.md',
         intro='创新不是等灵感，而是有结构的思考程序：按流程创新（设计思维）、按清单创新（SCAMPER）、按群体创新（头脑风暴）、按反向创新（逆向思维）、按矛盾消解创新（TRIZ）。五个框架互补，覆盖从模糊需求到落地方案的完整创新链路。'),
    dict(no='08', name='心理认知', file='08-心理认知.md',
         intro='心理模型帮你理解「人为什么会这样」——包括你自己。认识动机、偏差、信念、体验状态与记忆规律，是其他一切模型生效的底层操作系统：不懂人，就用不好任何面向人的方法。'),
    dict(no='09', name='影响力与说服', file='09-影响力与说服.md',
         intro='说服模型研究「如何改变他人的态度与行为」。与「沟通表达」（信息无损传递）的边界在于：说服解决的是心理阻力，用的是心理杠杆——互惠、承诺、社会认同、框架与故事。这些杠杆既能帮你推动共识，也能帮你识别被推动的自己。'),
    dict(no='10', name='信息甄别与批判性思维', file='10-信息甄别与批判性思维.md',
         intro='信息模型回答「这条信息该不该信」：论证如何拆解、谬误长什么样、证据如何分级、信源如何核查。在 AI 生成内容泛滥、真假难辨的时代，这套工具是知识工作者的护城河——输入的质量决定了你全部思考的质量。'),
    dict(no='11', name='情绪与压力管理', file='11-情绪与压力管理.md',
         intro='情绪模型解决「如何与自己的情绪共处」：理解情绪的产生机制（ABC）、改写解读方式（认知重评）、选择应对路径（问题/情绪聚焦）、锻造韧性（4C）、在挫败时善待自己（自我关怀）。管理情绪不是压抑它，而是学会与它协作。'),
    dict(no='12', name='系统思考', file='12-系统思考.md',
         intro='系统思考帮你看见「结构如何决定行为」：个体层面的道德劝说无法改变的顽疾，往往是系统结构的产物。回路、存量、滞延、基模与杠杆点，是分析复杂因果、找到真正下手处的五件工具。'),
    dict(no='13', name='育儿理念', file='13-育儿理念.md',
         intro='育儿模型回答「如何做有依据的父母」：依恋关系是地基（依恋理论）、教养风格是战略（四类型）、日常互动是战术（正面管教、PET），而自主、胜任、归属三大心理营养（自我决定理论）是贯穿始终的底层燃料。'),
    dict(no='15', name='销售沟通', file='15-销售沟通.md',
         intro='销售模型回答「如何以客户为中心完成价值交换」：用提问挖需求（SPIN）、按结构呈现价值（FABE）、牵引注意力旅程（AIDA）、经营长期信任（信任方程式）、化解异议（LAER）。销售不是话术攻防，而是帮客户完成决策的专业服务。'),
]


def clean_part(text, expect_no, expect_k):
    """清洗片段：剥 BOM、丢弃 ## 之前的杂行、剥尾部 ---，返回清洗后文本或 None（不合格）"""
    if text.startswith('﻿'):
        text = text[1:]
    lines = text.replace('\r\n', '\n').split('\n')
    start = None
    for i, l in enumerate(lines):
        if l.startswith('## '):
            start = i
            break
    if start is None:
        return 'no_h2'
    lines = lines[start:]
    while lines and (lines[-1].strip() == '' or lines[-1].strip() == '---'):
        lines.pop()
    text = '\n'.join(lines).rstrip() + '\n'
    # 编号规范化：## 01.1 -> ## 1.1（10-15 两位数领域不受影响）
    text = re.sub(r'^## 0(\d)\.', r'## \1.', text, flags=re.M)
    # 结构校验（编号已规范化为 1.1 格式）
    norm_no = str(int(expect_no))
    h2 = re.findall(r'^## (%s\.%d) ' % (norm_no, expect_k), text, re.M)
    secs = re.findall(r'^### ', text, re.M)
    tbl = re.findall(r'^\| 速览 \|', text, re.M)
    oneline = re.findall(r'^> \*\*一句话\*\*：', text, re.M)
    if not h2:
        return 'wrong_h2'
    if len(secs) != 6:
        return 'sections_%d' % len(secs)
    if not tbl or not oneline:
        return 'no_table_or_oneline'
    return text


def main():
    only_list = '--list' in sys.argv
    ok_domains = 0
    for d in DOMAINS:
        parts, problems = [], []
        for k in range(1, 6):
            p = os.path.join(PARTS_DIR, '%s-%d.md' % (d['no'], k))
            if not os.path.exists(p):
                problems.append('%s-%d 缺失' % (d['no'], k))
                continue
            raw = io.open(p, encoding='utf-8').read()
            cleaned = clean_part(raw, d['no'], k)
            if isinstance(cleaned, str) and cleaned in ('no_h2', 'wrong_h2') or \
               (isinstance(cleaned, str) and cleaned.startswith(('sections_', 'no_table'))):
                problems.append('%s-%d 格式异常(%s)' % (d['no'], k, cleaned))
                continue
            parts.append(cleaned)
        if problems:
            print('[SKIP] %s %s —— %s' % (d['no'], d['name'], '; '.join(problems)))
            continue
        if only_list:
            print('[READY] %s %s —— 5 片段齐全' % (d['no'], d['name']))
            ok_domains += 1
            continue
        out = '# %s %s\n\n> %s\n\n' % (d['no'], d['name'], d['intro'])
        out += '\n\n---\n\n'.join(parts)
        out += '\n'
        # 结构校验
        n_h2 = len(re.findall(r'^## \d+\.\d+ ', out, re.M))
        n_sec = len(re.findall(r'^### ', out, re.M))
        n_tbl = len(re.findall(r'^\| 速览 \|', out, re.M))
        zh = len(re.findall(r'[\u4e00-\u9fff]', out))
        if n_h2 != 5 or n_sec != 30 or n_tbl != 5:
            print('[FAIL] %s 拼接后结构异常: h2=%d sec=%d tbl=%d' % (d['file'], n_h2, n_sec, n_tbl))
            continue
        with io.open(os.path.join(MD_DIR, d['file']), 'w', encoding='utf-8') as f:
            f.write(out)
        print('[OK]   %-32s 5 模型 / 30 小节 / 汉字 %d' % (d['file'], zh))
        ok_domains += 1
    print('\n就绪领域: %d / %d' % (ok_domains, len(DOMAINS)))


if __name__ == '__main__':
    main()