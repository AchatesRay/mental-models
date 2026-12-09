# -*- coding: utf-8 -*-
"""生成模型地图 assets/model-map.svg：15 领域 76 模型全景 + 高频组合路径"""
import io
import os
import sys

TEMP = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(TEMP)
sys.path.insert(0, TEMP)

import generate_html as gh  # noqa: E402

W, H = 1480, 1330
CARD_W, CARD_H, GAP_X, GAP_Y = 340, 210, 26, 26
START_X, START_Y = 30, 108
COLS = 4

PATHS = [
    ('🎯 重大决策', '3.4 双向门 → 3.1 矩阵 → 1.5 二阶 → 3.3 验尸'),
    ('📄 写方案 / 标书', '1.4 5W2H → 1.3 金字塔 → 2.1 SCQA → 8.5 峰终'),
    ('🗣️ 艰难对话', '2.4 3F 倾听 → 2.3 非暴力沟通 → 11.3 双路径'),
    ('📉 业绩长期低迷', '12.4 基模 → 12.1 回路 → 12.5 杠杆点 → 6.3 PDCA'),
    ('📚 学新技能', '4.2 刻意练习 → 4.1 费曼 → 4.3 间隔重复'),
    ('⏰ 天天救火', '5.1 四象限 → 5.3 时间块 → 5.5 GTD'),
    ('🤝 说服客户', '9.1 六原则 → 9.4 框架 → 9.5 故事 → 15.3 AIDA'),
    ('🔍 信息甄别', '10.4 横向阅读 → 10.1 图尔敏 → 10.2 谬误'),
]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def domain_card(x, y, d, models):
    o = []
    c = d['color']
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="14" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>' % (x, y, CARD_W, CARD_H))
    o.append('<rect x="%d" y="%d" width="%d" height="46" rx="14" fill="%s"/>' % (x, y, CARD_W, c))
    o.append('<rect x="%d" y="%d" width="%d" height="23" fill="%s"/>' % (x, y + 23, CARD_W, c))
    o.append('<text x="%d" y="%d" font-size="15.5" font-weight="800" fill="#ffffff">%s %s</text>'
             % (x + 16, y + 30, d['icon'], esc(d['name'])))
    o.append('<text x="%d" y="%d" font-size="11" fill="#ffffff" opacity=".9" text-anchor="end">%d 模型</text>'
             % (x + CARD_W - 14, y + 29, len(models)))
    for i, m in enumerate(models):
        cx = x + 12 + (i % 2) * 162
        cy = y + 58 + (i // 2) * 48
        o.append('<rect x="%d" y="%d" width="152" height="40" rx="9" fill="#ffffff" stroke="%s" stroke-width="1.3"/>' % (cx, cy, c))
        label = '%s %s' % (m['num'], m['zh'])
        if len(label) > 13:
            label = label[:12] + '…'
        o.append('<text x="%d" y="%d" font-size="11" font-weight="600" fill="#334155">%s</text>'
                 % (cx + 10, cy + 25, esc(label)))
    return o


def legend_card(x, y):
    o = []
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="14" fill="#f8fafc" stroke="#c7d2fe" stroke-width="1.5"/>' % (x, y, CARD_W, CARD_H + 262))
    o.append('<text x="%d" y="%d" font-size="15.5" font-weight="800" fill="#312e81">🧭 高频组合路径</text>' % (x + 16, y + 30))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#64748b">遇到场景，按序取用（编号见各领域卡片）</text>' % (x + 16, y + 48))
    ty = y + 76
    for name, path in PATHS:
        o.append('<text x="%d" y="%d" font-size="12" font-weight="700" fill="#1e293b">%s</text>' % (x + 16, ty, name))
        o.append('<text x="%d" y="%d" font-size="10.5" fill="#475569">%s</text>' % (x + 26, ty + 19, esc(path)))
        ty += 48
    return o


def main():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
           'font-family="system-ui,\'Segoe UI\',\'Microsoft YaHei\',sans-serif">' % (W, H)]
    out.append('<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H))
    out.append('<text x="%d" y="46" text-anchor="middle" font-size="24" font-weight="900" fill="#1e293b">思维模型地图 · 15 领域 · 76 模型</text>' % (W // 2))
    out.append('<text x="%d" y="74" text-anchor="middle" font-size="13" fill="#64748b">每个模型：七段式详解 + 核心图解 / 对话实录 / 模板工具卡 / 易混淆辨析 / 一页速查卡</text>' % (W // 2))

    slot = 0
    for d in gh.DOMAINS:
        path = os.path.join(gh.MD_DIR, d['md'])
        _, models = gh.parse_domain_md(path)
        x = START_X + (slot % COLS) * (CARD_W + GAP_X)
        y = START_Y + (slot // COLS) * (CARD_H + GAP_Y)
        out.extend(domain_card(x, y, d, models))
        slot += 1

    lx = START_X + (slot % COLS) * (CARD_W + GAP_X)
    ly = START_Y + (slot // COLS) * (CARD_H + GAP_Y)
    out.extend(legend_card(lx, ly))

    out.append('</svg>')
    svg = '\n'.join(out)
    dst = os.path.join(BASE, 'assets', 'model-map.svg')
    io.open(dst, 'w', encoding='utf-8', newline='\n').write(svg)
    print('OK ->', dst, len(svg), 'chars')


if __name__ == '__main__':
    main()