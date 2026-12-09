# -*- coding: utf-8 -*-
"""生成打印版速查卡合集：html/速查卡合集.html
从 md/ 各领域文件提取每个模型的「### 速查卡」小节，
复用 generate_html 的解析与渲染函数，输出打印友好的单页 HTML。
"""
import io
import os
import sys

TEMP = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(TEMP)
HTML_DIR = os.path.join(BASE, 'html')
sys.path.insert(0, TEMP)

import generate_html as gh  # noqa: E402


def collect():
    data = []
    for d in gh.DOMAINS:
        path = os.path.join(gh.MD_DIR, d['md'])
        _, models = gh.parse_domain_md(path)
        cards = []
        for m in models:
            qr = None
            for title, lines in m['sections']:
                if title == '速查卡':
                    qr = lines
                    break
            cards.append((m, qr))
        data.append((d, cards))
    return data


CSS = '''
:root{--text:#1e293b;--muted:#64748b;--border:#e2e8f0}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,-apple-system,"Segoe UI","Microsoft YaHei","PingFang SC",sans-serif;
color:var(--text);line-height:1.7;font-size:14px;background:#f5f6fa;padding:26px 18px 60px}
.cover{max-width:900px;margin:0 auto 26px;text-align:center}
.cover h1{font-size:26px;letter-spacing:.5px}
.cover .sub{color:var(--muted);font-size:13.5px;margin-top:6px}
.wrap{max-width:900px;margin:0 auto}
.dom{margin-bottom:26px}
.dom-h{display:flex;align-items:center;gap:10px;padding:10px 16px;border-radius:12px;
color:#fff;font-weight:800;font-size:16px;margin-bottom:12px}
.dom-h small{font-weight:500;opacity:.85;margin-left:auto;font-size:12px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:720px){.grid{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid var(--border);border-radius:12px;padding:14px 18px;
box-shadow:0 1px 2px rgba(15,23,42,.05);border-left:4px solid var(--accent, #6366f1)}
.card .t{font-weight:800;font-size:15px;margin-bottom:6px;display:flex;align-items:baseline;gap:8px}
.card .t .no{font-size:11.5px;color:var(--accent);letter-spacing:.5px;font-weight:700}
.card .body{font-size:12.8px}
.card .body p{margin:5px 0}
.card .body ul,.card .body ol{margin:5px 0 5px 18px}
.card .body li{margin:3px 0}
.card .body strong{color:var(--text)}
@media print{
  body{background:#fff;padding:0;font-size:12.5px}
  .cover{page-break-after:always;margin-bottom:0;padding-top:40px}
  .dom{page-break-inside:avoid;margin-bottom:14px}
  .dom-h{margin-bottom:10px}
  .card{box-shadow:none;break-inside:avoid}
  .grid{gap:10px}
}
'''


def build():
    data = collect()
    total = sum(len(c) for _, c in data)
    parts = []
    a = parts.append
    a('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">')
    a('<meta name="viewport" content="width=device-width, initial-scale=1.0">')
    a('<title>速查卡合集 · 思维模型百科</title>')
    a('<style>' + CSS + '</style>\n</head>\n<body>')
    a('<div class="cover"><h1>🧭 思维模型速查卡合集</h1>')
    a('<p class="sub">15 大领域 · %d 个模型 · 每张卡：步骤 / 救急话术 / 开工自检 / 陷阱提醒</p>' % total)
    a('<p class="sub">打印建议：A4 纵向，双面；或浏览器"打印 → 另存为 PDF"随身携带</p></div>')
    a('<div class="wrap">')
    for d, cards in data:
        a('<section class="dom">')
        a('<div class="dom-h" style="background:%s">%s %s <small>%d 张</small></div>' % (d['color'], d['icon'], d['name'], len(cards)))
        a('<div class="grid">')
        for m, qr in cards:
            if qr is None:
                continue
            body = gh.render_blocks(qr)
            a('<div class="card" style="--accent:%s">' % d['color'])
            a('<div class="t"><span class="no">%s</span>%s</div>' % (gh.esc(m['num']), gh.esc(m['zh'])))
            a('<div class="body">%s</div></div>' % body)
        a('</div></section>')
    a('</div>\n</body>\n</html>')
    out = '\n'.join(parts)
    dst = os.path.join(HTML_DIR, '速查卡合集.html')
    io.open(dst, 'w', encoding='utf-8').write(out)
    print('OK ->', dst, len(out), 'chars,', total, 'cards')


if __name__ == '__main__':
    build()
