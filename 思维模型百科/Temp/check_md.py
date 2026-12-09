# -*- coding: utf-8 -*-
"""校验已完成领域 MD 的结构：每领域 5 模型、每模型 6 小节、速览表"""
import os
import re
import io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_DIR = os.path.join(BASE, 'md')

FILES = ['04-学习成长.md', '05-时间与效率.md', '06-目标与管理.md', '14-学会提问.md']

ok = True
for fn in FILES:
    p = os.path.join(MD_DIR, fn)
    if not os.path.exists(p):
        print('[MISS] %s' % fn); ok = False; continue
    text = io.open(p, encoding='utf-8').read()
    if text.startswith('﻿'):
        text = text[1:]
    heads = re.findall(r'^## (\d+\.\d+) (.+)$', text, re.M)
    secs = re.findall(r'^### (.+)$', text, re.M)
    onelines = re.findall(r'^> \*\*一句话\*\*：', text, re.M)
    tables = len(re.findall(r'^\| 速览 \|', text, re.M))
    zh_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    flag = 'OK ' if (len(heads) == 5 and len(secs) == 30 and len(onelines) == 5 and tables == 5) else '!! '
    print('%s %s  模型 %d, 小节 %d, 一句话 %d, 速览表 %d, 汉字 %d'
          % (flag, fn, len(heads), len(secs), len(onelines), tables, zh_chars))
    if flag == '!! ':
        ok = False
        for h in re.findall(r'^### .+$', text, re.M)[:40]:
            print('   ', h)

print('\n结论:', 'ALL OK' if ok else '存在问题')