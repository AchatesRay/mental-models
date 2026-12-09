# -*- coding: utf-8 -*-
"""最终核验：HTML 页面中每个模型的图解引用、图片存在性、小节统计"""
import io
import os
import re

BASE = r"D:/Qagent/Project/思维模型百科"
HTML = os.path.join(BASE, 'html')
ASSETS = os.path.join(BASE, 'assets')

report = []
total_models = 0
total_figs = 0
missing = []

for fn in sorted(os.listdir(HTML)):
    if not fn.endswith('.html') or fn == 'demo-enhanced.html':
        continue
    s = io.open(os.path.join(HTML, fn), encoding='utf-8').read()
    models = re.findall(r'<section class="m-card tab-panel(?: active)?" id="(m-[\d-]+)"', s)
    figs = re.findall(r'<figure class="fig"><img src="([^"]+)"', s)
    secs = re.findall(r'<h3><span class="sec-ic">[^<]*</span>([^<]+)</h3>', s)
    qr = len(re.findall(r'<div class="sec sec-qr">', s))
    dlg = len(re.findall(r'<div class="sec sec-dlg">', s))
    for src in figs:
        p = os.path.normpath(os.path.join(BASE, 'html', src))
        if not os.path.exists(p):
            missing.append('%s -> %s' % (fn, src))
    total_models += len(models)
    total_figs += len(figs)
    report.append('%-24s 模型%2d  图解%2d  速查卡%2d  对话%2d  小节%2d' % (fn, len(models), len(figs), qr, dlg, len(secs)))

print('\n'.join(report))
print('-' * 60)
print('合计：模型 %d，图解 %d，缺失图片 %d' % (total_models, total_figs, len(missing)))
for m in missing:
    print(' 缺失:', m)
print('OK' if not missing and total_models == 76 and total_figs == 76 else 'PROBLEM')