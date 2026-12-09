# -*- coding: utf-8 -*-
"""将 Temp/enhance/{DD}-{K}.md 增强片段组装进 md/ 领域文件。

插入规则（每个模型内部）：
  核心图解   -> 插在 ### 核心原理 之前
  对话实录   -> 插在 ### 适用与不适用 之前
  模板工具卡 -> 插在 ### 适用与不适用 之前（位于对话实录之后）
  易混淆辨析 -> 插在 ### 常见误区 之前
  速查卡     -> 插在模型结束的 --- 分隔线之前（无分隔线则插在模型末尾）
幂等：模型内已存在的同名小节自动跳过。
"""
import io
import os
import re
import sys

BASE = r"D:/Qagent/Project/思维模型百科"
FRAG_DIR = os.path.join(BASE, "Temp", "enhance")
MD_DIR = os.path.join(BASE, "md")

DOMAIN_FILES = {
    '01': '01-思考与思维.md', '02': '02-沟通表达.md', '03': '03-决策判断.md',
    '04': '04-学习成长.md', '05': '05-时间与效率.md', '06': '06-目标与管理.md',
    '07': '07-创新方法.md', '08': '08-心理认知.md', '09': '09-影响力与说服.md',
    '10': '10-信息甄别与批判性思维.md', '11': '11-情绪与压力管理.md',
    '12': '12-系统思考.md', '13': '13-育儿理念.md', '14': '14-学会提问.md',
    '15': '15-销售沟通.md',
}

INSERT_BEFORE = [
    ('核心图解', '### 核心原理'),
    ('对话实录', '### 适用与不适用'),
    ('模板工具卡', '### 适用与不适用'),
    ('易混淆辨析', '### 常见误区'),
]

SEC_RE = re.compile(r'^###\s+(.+?)\s*$', re.M)


def split_sections(text):
    """把片段文本拆成 [(标题, 正文)]，正文保留内部空行。"""
    secs, cur_title, cur = [], None, []
    for line in text.split('\n'):
        m = re.match(r'^###\s+(.+?)\s*$', line)
        if m:
            if cur_title is not None:
                secs.append((cur_title, '\n'.join(cur).strip()))
            cur_title, cur = m.group(1), []
        else:
            cur.append(line)
    if cur_title is not None:
        secs.append((cur_title, '\n'.join(cur).strip()))
    return secs


def model_span(md, dom, k):
    """返回模型小节在全文中的 (start, end)。"""
    heading_re = re.compile(r'^## %d\.%d\s' % (int(dom), int(k)), re.M)
    m = heading_re.search(md)
    if not m:
        return None
    start = m.start()
    nxt = re.compile(r'^##\s', re.M).search(md, m.end())
    return start, (nxt.start() if nxt else len(md))


def assemble_one(dom, k, frag_path):
    """把一个片段组装进对应领域文件，返回 (插入数, 跳过数, 消息列表)。"""
    frag = io.open(frag_path, encoding='utf-8').read()
    if not frag.lstrip().startswith('### '):
        return 0, 0, ['片段必须以 ### 开头']
    secs = split_sections(frag)
    titles = [t for t, _ in secs]
    if '核心图解' not in titles:
        return 0, 0, ['缺少 核心图解 小节']

    # 校验图片资源
    msgs = []
    img_m = re.search(r'!\[[^\]]*\]\((\.\./assets/[^)]+)\)', frag)
    if img_m:
        asset = os.path.join(BASE, img_m.group(1).replace('../', ''))
        if not os.path.exists(asset):
            msgs.append('警告：图片不存在 %s' % img_m.group(1))
    else:
        msgs.append('警告：核心图解缺少图片引用')

    md_path = os.path.join(MD_DIR, DOMAIN_FILES[dom])
    md = io.open(md_path, encoding='utf-8').read()
    inserted = skipped = 0

    for title, body in secs:
        span = model_span(md, dom, k)
        if span is None:
            msgs.append('找不到模型 %s.%s' % (int(dom), k))
            break
        start, end = span
        if re.search(r'^###\s+%s\s*$' % re.escape(title), md[start:end], re.M):
            skipped += 1
            continue
        block = '\n'.join(['### ' + title, '', body]) + '\n\n'
        if pos > 0 and md[pos - 1] != '\n':
            block = '\n\n' + block
        if title == '速查卡':
            sep = re.compile(r'^---\s*$', re.M).search(md, start, end)
            pos = sep.start() if sep else end
        else:
            anchor = None
            for t, a in INSERT_BEFORE:
                if t == title:
                    anchor = a
                    break
            if anchor is None:
                msgs.append('未知小节：%s（跳过）' % title)
                continue
            am = re.compile(r'^%s\s*$' % re.escape(anchor), re.M).search(md, start, end)
            if am is None:
                msgs.append('找不到锚点 %s（小节 %s 跳过）' % (anchor, title))
                continue
            pos = am.start()
        md = md[:pos] + block + md[pos:]
        inserted += 1

    if inserted:
        io.open(md_path, 'w', encoding='utf-8', newline='\n').write(md)
    return inserted, skipped, msgs


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    frags = sorted(f for f in os.listdir(FRAG_DIR) if re.match(r'^\d{2}-\d\.md$', f))
    total_ins = total_skip = done = 0
    for f in frags:
        if only and only not in f:
            continue
        dom, k = f[:-3].split('-')
        try:
            ins, skip, msgs = assemble_one(dom, k, os.path.join(FRAG_DIR, f))
        except Exception as e:
            print('[FAIL] %s -> %s' % (f, e))
            continue
        total_ins += ins
        total_skip += skip
        done += 1
        print('[OK] %s.%s  插入 %d 小节%s' % (int(dom), k, ins, ('（跳过 %d 个已存在）' % skip) if skip else ''))
        for msg in msgs:
            print('     ' + msg)
    print('--- 共 %d 个片段，插入 %d 小节，跳过 %d' % (done, total_ins, total_skip))


if __name__ == '__main__':
    main()
