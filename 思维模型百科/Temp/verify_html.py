# -*- coding: utf-8 -*-
"""验证 v2 生成的 HTML：页签完整性、链接有效性、速查表行数、模型卡数量"""
import os
import re
import io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_DIR = os.path.join(BASE, 'html')

pages = ['index.html'] + [f for f in sorted(os.listdir(HTML_DIR))
                          if f != 'index.html' and f.endswith('.html')]
print('页面数:', len(pages), '（应为 16）')
ok = len(pages) == 16

all_anchors = {}
total_cards = 0
for p in pages[1:]:
    html = io.open(os.path.join(HTML_DIR, p), encoding='utf-8').read()
    ids = set(re.findall(r'id="(m-\d+-\d+)"', html))
    all_anchors[p] = ids
    cards = html.count('<section class="m-card tab-panel')
    btns = html.count('<button class="tab-btn')
    secs = len(re.findall(r'<h3><span class="sec-ic">', html))
    total_cards += cards
    expect = 6 if p.startswith('13-') else 5
    flag = 'OK' if (cards == expect and btns == expect and secs == expect * 6) else '!!'
    print('%s %-28s 页签按钮 %d, 模型面板 %d, 小节 %d' % (flag, p, btns, cards, secs))
    if flag == '!!':
        ok = False

idx = io.open(os.path.join(HTML_DIR, 'index.html'), encoding='utf-8').read()
rows = len(re.findall(r'<tr><td><b>', idx))
hrefs = re.findall(r'href="(\d{2}-\w+\.html)#(m-\d+-\d+)"', idx)
dcards = idx.count('class="d-card"')
print('index: 领域卡 %d, 速查表行 %d, 锚点链接 %d' % (dcards, rows, len(hrefs)))
if dcards != 15 or rows != 76 or len(hrefs) != 152:
    print('  !! 期望 15 卡 / 76 行 / 152 链接')
    ok = False
for target, anchor in hrefs:
    if target not in all_anchors or anchor not in all_anchors[target]:
        print('  !! 失效链接: %s#%s' % (target, anchor)); ok = False

for p in pages[1:]:
    html = io.open(os.path.join(HTML_DIR, p), encoding='utf-8').read()
    for t in re.findall(r'href="(\d{2}-\w+\.html)"', html):
        if t not in pages:
            print('  !! %s 引用不存在的页面 %s' % (p, t)); ok = False
    if 'tab-btn' in html and 'function act(id' not in html:
        print('  !! %s 缺少页签 JS' % p); ok = False

print('\n模型面板总数: %d（应为 76）' % total_cards)
if total_cards != 76:
    ok = False
print('\n结论:', 'ALL OK' if ok else '存在问题，见上')