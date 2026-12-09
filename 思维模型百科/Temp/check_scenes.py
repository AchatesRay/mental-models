# -*- coding: utf-8 -*-
"""全量校验 15 个领域的「## 场景」区块（2026-09-12 场景全量落地配套）。

检查项：
  1. 每领域区块存在
  2. 每领域场景卡数 6-24（下限 6 保质量，上限 24 防失控；02 沟通表达经用户决策两轮扩充至 24 卡，其余领域 6-8 卡）
  3. 每卡四要素齐全（何时用/动线/话术/避坑，各恰好 1 次）
  4. 直引号：无全角弯引号 “”‘’，无「」『』
  5. 禁项：HTML 标签、``` 代码块、卡内 --- 分隔线、表格行
  6. 模型名 chip 预演：动线中模型名必须精确命中 76 模型词典；
      另检测"疑似引用但未精确匹配"的常见短名（如 OKR / SPIN / SWOT / 金字塔）
  7. 对象标签（- **对象**：X，可选）：02 沟通表达必填且须命中白名单
     （对领导/对同事/对客户/对伴侣/对家人/对朋友/泛场景）；其它领域可选，
     非空时同样须命中白名单
退出码 0 = 全部通过
"""
import io
import os
import re
import sys

BASE = r"D:/Qagent/Project/思维模型百科"
sys.path.insert(0, os.path.join(BASE, "Temp"))
import generate_html as gh  # noqa: E402

MD_DIR = os.path.join(BASE, "md")

# 常见"短名"黑名单：若出现这些词而未匹配全名，提示疑似未 chip 化
SUSPECT_SHORTS = ['OKR', 'SPIN', 'SWOT', 'SMART', 'SCQA', 'PREP', 'FABE', 'AIDA',
                  'LAER', 'GROW', 'TRIZ', 'SCAMPER', 'PDCA', 'GTD', 'CRAAP',
                  '金字塔', '峰终', '心流', '留面子', '登门槛', '杠杆点', '时间滞延',
                  '事前验尸', '双向门', '刻意练习', '费曼', '间隔重复', '番茄',
                  '深度工作', '时间块', '艾森豪威尔', '乔哈里', '非暴力沟通',
                  '峰终定律', '成长型', '认知偏差', '马斯洛', '图尔敏', '逻辑谬误']

TAG_WHITELIST = {'对领导', '对同事', '对客户', '对伴侣', '对家人', '对朋友', '泛场景'}

errors, warns = [], []
summary = []

# ---- 构建 76 模型词典（与 generate_html 主流程同源） ----
model_names = {}
for d in gh.DOMAINS:
    path = os.path.join(MD_DIR, d['md'])
    _, models = gh.parse_domain_md(path)
    for m in models:
        model_names[m['zh']] = (d['no'], m['num'])

TOTAL_CARDS = 0
for d in gh.DOMAINS:
    path = os.path.join(MD_DIR, d['md'])
    text = io.open(path, encoding='utf-8').read()
    scenes = gh.parse_domain_scenes(path)
    tag = '%s %s' % (d['no'], d['name'])

    if not scenes:
        errors.append('%s：缺少 ## 场景 区块' % tag)
        continue

    # 区块必须在文件末尾：场景区之后不得再有模型标题
    m = re.search(r'^##\s+场景\s*$', text, re.M)
    if m and re.search(r'^##\s+\d+\.\d+', text[m.end():], re.M):
        errors.append('%s：场景区之后仍有模型标题（区块必须位于文件末尾）' % tag)

    n = len(scenes)
    TOTAL_CARDS += n
    if not (6 <= n <= 24):
        errors.append('%s：场景卡 %d 张（应为 6-24，02 领域两轮扩充至 24）' % (tag, n))

    hit_names = set()
    tags_seen = []
    for i, (title, lines, sc_tag) in enumerate(scenes, 1):
        body = '\n'.join(lines)
        # 3) 四要素
        for fld in ['何时用', '动线', '话术', '避坑']:
            cnt = len(re.findall(r'\*\*%s\*\*' % fld, body))
            if cnt != 1:
                errors.append('%s 第%d卡[%s]：字段 %s 出现 %d 次（应 1 次）' % (tag, i, title, fld, cnt))
        # 4) 弯引号 / 直角引号
        bad_q = re.findall(r'[“”‘’「」『』]', body)
        if bad_q:
            errors.append('%s 第%d卡[%s]：含禁用引号 %s' % (tag, i, title, ''.join(bad_q[:5])))
        # 5) 禁项
        if re.search(r'<[a-zA-Z/][^>]*>', body):
            errors.append('%s 第%d卡[%s]：含 HTML 标签' % (tag, i, title))
        if '```' in body:
            errors.append('%s 第%d卡[%s]：含代码块' % (tag, i, title))
        for ln in lines:
            if ln.strip() == '---':
                errors.append('%s 第%d卡[%s]：卡内含 --- 分隔线' % (tag, i, title))
            if ln.strip().startswith('|'):
                errors.append('%s 第%d卡[%s]：含表格行' % (tag, i, title))
        # 6) 模型名 chip 预演
        found = [nm for nm in model_names if nm in body]
        hit_names.update(found)
        if not found:
            errors.append('%s 第%d卡[%s]：未命中任何模型全名（chip 无法渲染）' % (tag, i, title))
        # 7) 对象标签
        if d['no'] == '02':
            if not sc_tag:
                errors.append('%s 第%d卡[%s]：缺少对象标签（- **对象**：X）' % (tag, i, title))
        if sc_tag and sc_tag not in TAG_WHITELIST:
            errors.append('%s 第%d卡[%s]：对象标签"%s"不在白名单' % (tag, i, title, sc_tag))
        if sc_tag:
            tags_seen.append(sc_tag)
        # 疑似短名提示
        route = ''
        mm = re.search(r'\*\*动线\*\*：(.*)', body)
        if mm:
            route = mm.group(1)
        for sp in SUSPECT_SHORTS:
            if sp in route:
                full_hit = any(nm in route for nm in model_names)
                if not full_hit:
                    warns.append('%s 第%d卡[%s]：动线含短名"%s"且未命中任何全名' % (tag, i, title, sp))

    summary.append((d['no'], d['name'], n, sorted(hit_names), tags_seen))

print('=' * 78)
print('场景区块全量校验：%d 领域 / %d 张卡' % (len(gh.DOMAINS), TOTAL_CARDS))
print('=' * 78)
for no, name, n, names, tg in summary:
    extra = ('  分类：' + '、'.join('%s×%d' % (t, tg.count(t)) for t in dict.fromkeys(tg))) if tg else ''
    print('  %s %-12s %d 卡  模型命中：%s%s' % (no, name, n, '、'.join(names) if names else '无', extra))
print('-' * 78)
if warns:
    print('警告 %d 条：' % len(warns))
    for w in warns:
        print('  [W]', w)
if errors:
    print('错误 %d 条：' % len(errors))
    for e in errors:
        print('  [E]', e)
    sys.exit(1)
print('全部通过')
sys.exit(0)