# -*- coding: utf-8 -*-
"""抽验 02-communication.html 场景页签渲染质量（临时验证脚本）"""
import re
import io

h = io.open(r'html/02-communication.html', encoding='utf-8').read()

btns = re.findall(r'<button class="tab-btn" data-tab="sc-02">.*?</button>', h)
print('场景页签按钮:', btns)

m = re.search(r'<section class="tab-panel" id="sc-02">.*?</section>\s*<nav', h, re.S)
seg = m.group(0) if m else re.search(r'<section class="tab-panel" id="sc-02">.*', h, re.S).group(0)

titles = re.findall(r'<h4>([^<]+)</h4>', seg)
print('\n场景卡标题（%d 张）:' % len(titles))
for t in titles:
    print('  -', t)

chips = re.findall(r'<a class="dsc-chip" href="([^"]+)">([^<]+)</a>', seg)
print('\nchip 明细（%d 个）:' % len(chips))
for href, name in chips:
    print('  %s -> %s' % (name, href))

print()
for f in ['何时用', '动线', '话术', '避坑']:
    print('字段 <%s> 出现 %d 次' % (f, seg.count('<strong>' + f + '</strong>')))

print('\n占位符残留:', h.count('\x00'), '| 弯引号残留:', len(re.findall('[\u201c\u201d]', seg)))
print('话术引号样例:', re.findall(r'"[^"]{6,24}"', seg)[:2])
