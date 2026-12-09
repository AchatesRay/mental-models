# -*- coding: utf-8 -*-
import io
import re

for f in ['m3-5.svg', 'm13-3.svg', 'm8-4.svg', 'm1-1.svg', 'm7-1.svg', 'm10-4.svg']:
    s = io.open(r'D:/Qagent/Project/思维模型百科/assets/' + f, encoding='utf-8').read()
    texts = re.findall(r'<text[^>]*>([^<]+)</text>', s)
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    print('%-12s viewBox=%-18s text=%2d 行=%d' % (f, vb, len(texts), s.count('\n')))
    if texts:
        print('    标题:', texts[0][:34])
        print('    尾注:', texts[-1][:44])
