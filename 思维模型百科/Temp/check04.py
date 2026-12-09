# -*- coding: utf-8 -*-
import io
import re
import collections

s = io.open(r"D:/Qagent/Project/思维模型百科/html/04-learning.html", encoding='utf-8').read()

# 所有 h3 标题
heads = re.findall(r'<span class="sec-ic">([^<]*)</span>([^<]+)</h3>', s)
quick_heads = [h for ic, h in heads if '速查' in h]
print('速查标题:', quick_heads)

c = collections.Counter(re.findall(r'class="sec (sec-[a-z]+)"', s))
print('class 分布:', dict(c))

# 每个 m-card 的速查卡情况
for mid in ['m-4-1', 'm-4-2', 'm-4-3', 'm-4-4', 'm-4-5']:
    m = re.search(r'id="%s"[\s\S]*?</section>' % mid, s)
    seg = m.group(0) if m else ''
    print(mid, 'sec-qr:', 'sec sec-qr' in seg, '| h3:', re.findall(r'</span>([^<]+)</h3>', seg))
