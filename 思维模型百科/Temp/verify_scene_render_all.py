# -*- coding: utf-8 -*-
"""渲染级验证：15 领域页的场景页签 / 卡数 / chip / 占位残留 / 泄漏（临时验证脚本）"""
import io
import os
import re

BASE = r"D:/Qagent/Project/思维模型百科"
HTML = os.path.join(BASE, "html")

EXPECT = {
    '01-thinking.html': 7, '02-communication.html': 24, '03-decision.html': 7,
    '04-learning.html': 6, '05-efficiency.html': 6, '06-management.html': 6,
    '07-innovation.html': 6, '08-psychology.html': 7, '09-persuasion.html': 6,
    '10-critical.html': 6, '11-emotion.html': 6, '12-systems.html': 6,
    '13-parenting.html': 7, '14-questioning.html': 6, '15-sales.html': 6,
}

total_cards, total_chip, ok = 0, 0, 0
for fn, want in EXPECT.items():
    h = io.open(os.path.join(HTML, fn), encoding='utf-8').read()
    no = fn.split('-')[0]
    panel = len(re.findall(r'<section class="tab-panel" id="sc-%s">' % no, h))
    btn = len(re.findall(r'data-tab="sc-%s"' % no, h))
    seg = re.search(r'<section class="tab-panel" id="sc-%s">(.*?)</section>\s*<nav' % no, h, re.S)
    cards = len(re.findall(r'<div class="dsc-card"[ >]', seg.group(1))) if seg else 0
    chips = len(re.findall(r'class="dsc-chip" href="([^"]+)"', seg.group(1))) if seg else 0
    inner = len(re.findall(r'class="dsc-chip" href="#m-', seg.group(1))) if seg else 0
    cross = len(re.findall(r'class="dsc-chip" href="\d{2}-', seg.group(1))) if seg else 0
    ph = h.count('\x00')
    cur = seg.group(1)
    fields = {f: cur.count('<strong>%s</strong>' % f) for f in ['何时用', '动线', '话术', '避坑']}
    stat = 'OK' if (panel == 1 and btn == 1 and cards == want and ph == 0
                    and all(v == want for v in fields.values())) else 'FAIL'
    if stat == 'OK':
        ok += 1
    total_cards += cards
    total_chip += chips
    print('%s %-22s 页签:%d 面板:%d 卡:%d/%d chip:%d(内%d+跨%d) 字段:%s 占位:%d %s'
          % (no, fn, btn, panel, cards, want, chips, inner, cross,
             '/'.join(str(fields[f]) for f in ['何时用', '动线', '话术', '避坑']), ph, stat))

# 02 领域专项：对象分类筛选条 + 徽章 + data-tag 分布
h02 = io.open(os.path.join(HTML, '02-communication.html'), encoding='utf-8').read()
seg02 = re.search(r'<section class="tab-panel" id="sc-02">(.*?)</section>\s*<nav', h02, re.S).group(1)
filters = re.findall(r'<button[^>]*data-ftag="([^"]*)">([^<]+)</button>', seg02)
tags = re.findall(r'class="dsc-tag">([^<]+)</span>', seg02)
datatags = re.findall(r'<div class="dsc-card" data-tag="([^"]+)"', seg02)
from collections import Counter
WANT = {'对领导': 5, '对同事': 4, '对客户': 2, '对伴侣': 3, '对家人': 3, '对朋友': 4, '泛场景': 3}
cnt = Counter(datatags)
print()
print('02 分类验证：筛选条 %d 按钮（%s）；徽章 %d 个；data-tag 分布 %s' % (
    len(filters), '、'.join(f[0] or '全部' for f in filters), len(tags),
    '、'.join('%s×%d' % (k, v) for k, v in sorted(cnt.items()))))
assert len(filters) == 8 and filters[0][0] == '' and '全部' in filters[0][1], '筛选按钮应为 8（全部+7 类）'
assert dict(Counter(tags)) == WANT, '徽章分布不符'
assert dict(cnt) == WANT, 'data-tag 分布不符'
assert seg02.count('对象：') == 0 and 'dsc-tag' in seg02, '对象行应剥离不进正文'
assert 'dsc-filter' in h02 and h02.count(".dsc-filter") >= 1, '筛选 CSS 未注入'
assert 'data-ftag' in h02, '筛选 JS 未注入'
# 其它领域页不应有筛选条（向后兼容）
for fn in EXPECT:
    if fn == '02-communication.html':
        continue
    s = io.open(os.path.join(HTML, fn), encoding='utf-8').read()
    assert 'dsc-filter">' not in s.replace('.dsc-filter{', ''), '%s 不应出现筛选条' % fn
print('02 分类验证：断言全部通过')

# 泄漏检查：index.html 与 速查卡合集 不应含场景面板内容
leak = []
for fn in ['index.html', '速查卡合集.html', 'demo-enhanced.html']:
    p = os.path.join(HTML, fn)
    if os.path.exists(p):
        s = io.open(p, encoding='utf-8').read()
        if 'dsc-intro' in s or re.search(r'id="sc-\d"', s):
            leak.append(fn)
print()
print('合计：场景卡 %d / chip %d / 页面通过 %d/%d' % (total_cards, total_chip, ok, len(EXPECT)))
print('内容泄漏检查：' + ('无（index/合集/demo 无场景面板）' if not leak else '泄漏->' + ','.join(leak)))