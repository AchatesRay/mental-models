# -*- coding: utf-8 -*-
"""验证增强产物：
1. Temp/enhance/*.md 片段格式（小节顺序/图片引用/违禁语法/表格列数）
2. assets/*.svg XML 合法性 + 画布溢出启发式 + 字号下限
输出问题清单，退出码 0=全部通过，1=有问题
"""
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

BASE = r"D:/Qagent/Project/思维模型百科"
FRAG_DIR = os.path.join(BASE, "Temp", "enhance")
ASSET_DIR = os.path.join(BASE, "assets")

ORDER = ['核心图解', '对话实录', '模板工具卡', '易混淆辨析', '速查卡']
LEGACY_FIGS = {'m1-3-pyramid.svg', 'm5-1-eisenhower.svg', 'm4-3-spaced-repetition.svg',
               'm12-1-loops.svg', 'm2-3-nvc.svg'}

problems = []


def check_fragments():
    files = sorted(f for f in os.listdir(FRAG_DIR) if re.match(r'^\d{2}-\d\.md$', f))
    for fn in files:
        path = os.path.join(FRAG_DIR, fn)
        s = io.open(path, encoding='utf-8').read()
        tag = '[片段 %s]' % fn
        if not s.startswith('### 核心图解'):
            problems.append('%s 未以 ### 核心图解 开头' % tag)
        # 小节顺序
        titles = re.findall(r'^###\s+(.+?)\s*$', s, re.M)
        idx = [ORDER.index(t) for t in titles if t in ORDER]
        unknown = [t for t in titles if t not in ORDER]
        if unknown:
            problems.append('%s 未知小节：%s' % (tag, unknown))
        if idx != sorted(idx):
            problems.append('%s 小节顺序错误：%s' % (tag, titles))
        if '速查卡' not in titles:
            problems.append('%s 缺少速查卡' % tag)
        # 图片引用
        m = re.search(r'!\[[^\]]*\]\((\.\./assets/[^)]+)\)', s)
        if not m:
            problems.append('%s 缺少图片引用' % tag)
        else:
            ap = os.path.join(BASE, m.group(1).replace('../', ''))
            if not os.path.exists(ap):
                problems.append('%s 图片不存在：%s' % (tag, m.group(1)))
        # 违禁语法
        for i, line in enumerate(s.split('\n'), 1):
            if line.startswith('> '):
                problems.append('%s 第 %d 行出现引用行' % (tag, i))
            if line.strip() == '```':
                problems.append('%s 第 %d 行出现代码块' % (tag, i))
            if re.match(r'^\s*</?[a-zA-Z]', line):
                problems.append('%s 第 %d 行疑似 HTML 标签' % (tag, i))
        if s.rstrip().endswith('---'):
            problems.append('%s 以 --- 结尾' % tag)
        # 表格列数
        for tmatch in re.finditer(r'((?:^\|.*\|$\n?)+)', s, re.M):
            rows = [r for r in tmatch.group(1).strip().split('\n')]
            cols = [r.count('|') - 1 for r in rows if not re.match(r'^\|[\s:\-\|]+\|$', r)]
            if cols and len(set(cols)) > 1:
                problems.append('%s 表格列数不一致：%s' % (tag, cols))
    return len(files)


def est_width(txt, size):
    cjk = sum(1 for ch in txt if ord(ch) > 0x2E80)
    other = len(txt) - cjk
    return cjk * size + other * size * 0.58


def check_svgs():
    files = sorted(f for f in os.listdir(ASSET_DIR) if f.endswith('.svg'))
    for fn in files:
        path = os.path.join(ASSET_DIR, fn)
        tag = '[SVG %s]' % fn
        raw = io.open(path, encoding='utf-8').read()
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as e:
            problems.append('%s XML 解析失败：%s' % (tag, e))
            continue
        vb = root.get('viewBox')
        if not vb:
            problems.append('%s 缺少 viewBox' % tag)
            continue
        try:
            _, _, W, H = [float(x) for x in vb.split()]
        except ValueError:
            problems.append('%s viewBox 非法：%s' % (tag, vb))
            continue
        for el in root.iter():
            if el.tag.split('}')[-1] != 'text':
                continue
            txt = ''.join(el.itertext())
            if not txt.strip():
                continue
            size = float(el.get('font-size', 12))
            if size < 9.5:
                problems.append('%s 字号过小 %.1fpx：%s' % (tag, size, txt[:18]))
            if 'transform' in el.attrib:
                continue  # 旋转/平移文字不做水平溢出判断
            w = est_width(txt, size)
            x = float(el.get('x', 0))
            anchor = el.get('text-anchor', 'start')
            if anchor == 'middle':
                left, right = x - w / 2, x + w / 2
            elif anchor == 'end':
                left, right = x - w, x
            else:
                left, right = x, x + w
            if left < -2 or right > W + 2:
                problems.append('%s 文字疑似溢出画布(%s %.0f-%.0f/%.0f)：%s'
                                % (tag, anchor, left, right, W, txt[:18]))
    return len(files)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else None
    nf = check_fragments()
    ns = check_svgs()
    print('检查 %d 个片段 / %d 个 SVG' % (nf, ns))
    if problems:
        print('\n== 发现 %d 个问题 ==' % len(problems))
        for p in problems:
            print(' -', p)
        sys.exit(1)
    print('全部通过')
