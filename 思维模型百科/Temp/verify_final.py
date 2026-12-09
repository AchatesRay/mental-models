# -*- coding: utf-8 -*-
import io
import os

base = r'D:/Qagent/Project/思维模型百科'
z = io.open(os.path.join(base, '总览.md'), encoding='utf-8').read()
print('总览: 速查卡合集链接', '速查卡合集.html' in z, '| 演示页链接', 'demo-enhanced.html' in z, '| 场景反查', '场景反查' in z)

idx = io.open(os.path.join(base, 'html', 'index.html'), encoding='utf-8').read()
print('首页: 速查卡入口', '速查卡合集.html' in idx, '| 模型地图', 'model-map.svg' in idx, '| 场景卡数', idx.count('class="scene"'))

svgs = len([f for f in os.listdir(os.path.join(base, 'assets')) if f.endswith('.svg')])
htmls = os.listdir(os.path.join(base, 'html'))
print('assets SVG:', svgs, '| html 页面数:', len(htmls), '| 速查卡合集存在:', '速查卡合集.html' in htmls)

plan = io.open(os.path.join(base, '内容增强方案.md'), encoding='utf-8').read()
print('方案文档: 完成标记', '落地状态（2026-09-06）：已全量完成' in plan)
