# -*- coding: utf-8 -*-
# 回归验证 v2：用管线权威解析器（只读）验证 md/01-思考与思维.md
import sys, importlib.util

spec = importlib.util.spec_from_file_location('gen', 'Temp/generate_html.py')
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

path = 'md/01-思考与思维.md'
intro, models = gen.parse_domain_md(path)
scenes = gen.parse_domain_scenes(path)

print('models parsed:', len(models))
BASE = {'核心原理', '使用方法', '适用与不适用', '实例', '延伸与组合', '常见误区'}
EXTRA = {'核心图解', '对话实录', '模板工具卡', '易混淆辨析', '速查卡'}
ok = len(models) == 5
for m in models:
    titles = [t for t, _ in m['sections']]
    tset = set(titles)
    missing = BASE - tset
    unknown = tset - BASE - EXTRA
    dup = len(titles) != len(tset)
    good = not missing and not unknown and not dup
    ok = ok and good
    print('  %s %s | %d 节 %s' % (m['num'], m['zh'], len(titles),
          'OK' if good else 'BAD missing=%s unknown=%s dup=%s' % (missing, unknown, dup)))

print('scenes parsed:', len(scenes))
ok = ok and len(scenes) == 7
for i, (title, lines) in enumerate(scenes, 1):
    n = len([l for l in lines if l.strip()])
    good = bool(title.strip()) and n >= 3
    ok = ok and good
    print('  %d. %s | %d 行有效内容 %s' % (i, title, n, 'OK' if good else 'BAD'))

names = [m['zh'] for m in models]
print('model zh names:', names)
ok = ok and names == ['第一性原理', '六顶思考帽', '金字塔原理', '5W2H 分析法', '第二序思维']

# 场景卡动线中模型名 chip 可解析（与 links 键一致）
NAMES = ['第一性原理', '六顶思考帽', '金字塔原理', '5W2H 分析法', '第二序思维']
for title, lines in scenes:
    dong = [l for l in lines if l.startswith('- **动线**')]
    if dong:
        hits = sorted([(dong[0].find(n), n) for n in NAMES if n in dong[0]])
        print('动线:', title, '->', '→'.join(n for _, n in hits))

print('REGRESSION:', 'PASS' if ok else 'FAIL')
