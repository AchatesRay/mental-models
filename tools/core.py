#!/usr/bin/env python3
"""Mental Models Wiki 公共层：路径、领域/枚举、数据读取与 schema 校验。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'models'
DIST = ROOT / 'dist'

# 领域顺序是全站唯一顺序：首页分栏、人物索引、前端配色与 CSS 序列变量都按此排列。
DOMAINS = {
    'physics': '物理', 'biology': '生物', 'economics': '经济', 'game': '博弈',
    'psychology': '心理', 'systems': '系统', 'strategy': '战略',
}
DOMAIN_ORDER = tuple(DOMAINS)
PLAY_KINDS = ('gamble', 'survivors', 'chain', 'dilemma', 'commons', 'auction')  # 可玩演示的组件类型，对应 static/play.js
LEVELS = ('verified', 'secondary', 'draft')
SLUG_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
DASH_RE = re.compile('[—–]')
UNSAFE_HTML_RE = re.compile(r'<\s*(script|img|iframe|svg|object|embed|a)\b|javascript:', re.I)


def load_all():
    out = {}
    seen = {}
    for p in sorted(DATA.glob('*.json')):
        d = json.loads(p.read_text('utf-8'))
        slug = d.get('slug', p.stem)
        if slug in out:
            raise ValueError(f'重复 slug「{slug}」：{seen[slug].name} 与 {p.name}')
        out[slug] = d
        seen[slug] = p
    return out


def load_roster():
    """读取规划清单；文件缺失时返回空列表。"""
    p = ROOT / 'data' / 'roster.json'
    if not p.exists():
        return []
    return json.loads(p.read_text('utf-8')).get('models', [])


def load_people():
    """读取人物档案，返回 (people, by_name, duplicates)。"""
    people, by_name, duplicates = {}, {}, []
    d = ROOT / 'data' / 'people'
    if not d.exists():
        return people, by_name, duplicates
    for p in sorted(d.glob('*.json')):
        if p.name.startswith('_'):
            continue
        x = json.loads(p.read_text('utf-8'))
        x.setdefault('slug', p.stem)
        slug = x['slug']
        if slug in people:
            duplicates.append(slug)
            continue
        people[slug] = x
        for n in [x['name']] + x.get('aliases', []):
            by_name[n] = slug
    return people, by_name, duplicates


def load_links():
    """读取出处直链；以下划线开头的内部队列文件不参与。"""
    links = {}
    d = ROOT / 'data' / 'links'
    if d.exists():
        for p in sorted(d.glob('*.json')):
            if p.name.startswith('_'):
                continue
            for k, v in json.loads(p.read_text('utf-8')).items():
                url = v if isinstance(v, str) else v.get('url')
                if url and url.startswith('http'):
                    links[k] = url
    return links


def _strip_colors(o, path, problems):
    """ECharts 配置不得自带颜色，统一由站点 token 注入。"""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('color', 'itemStyle', 'lineStyle', 'areaStyle', 'backgroundColor', 'textStyle'):
                problems.append(f'{path}.{k} 不允许写样式/颜色（由站点 token 统一注入）')
            else:
                _strip_colors(v, f'{path}.{k}', problems)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            _strip_colors(v, f'{path}[{i}]', problems)


def validate(d, known_slugs=()):
    """返回问题列表；空列表 = 通过。"""
    P = []
    def need(obj, key, typ, path):
        if not isinstance(obj, dict) or key not in obj:
            P.append(f'缺少字段 {path}{key}')
            return None
        if not isinstance(obj[key], typ):
            P.append(f'{path}{key} 类型应为 {typ.__name__}')
            return None
        return obj[key]

    slug = need(d, 'slug', str, '')
    if slug and not SLUG_RE.match(slug):
        P.append('slug 只能是小写字母数字加连字符')
    need(d, 'title', str, '')
    need(d, 'en', str, '')
    dom = need(d, 'domain', str, '')
    if dom and dom not in DOMAINS:
        P.append(f'domain 必须是 {list(DOMAINS)} 之一')
    experts = need(d, 'experts', list, '')
    if experts is not None and not experts:
        P.append('experts 至少 1 人')
    for e in experts or []:
        need(e, 'name', str, 'experts[].')
        need(e, 'role', str, 'experts[].')
    tag = need(d, 'tagline', str, '')
    if tag and len(tag) > 20:
        P.append(f'tagline 超过 20 字（{len(tag)}）')

    hook = need(d, 'hook', dict, '')
    if hook:
        need(hook, 'title', str, 'hook.')
        s = need(hook, 'story', str, 'hook.')
        if s and len(s) < 120:
            P.append('hook.story 太短（<120 字），要一个具体的真实故事')

    pr = need(d, 'principle', dict, '')
    if pr:
        m = need(pr, 'mermaid', str, 'principle.')
        need(pr, 'caption', str, 'principle.')
        if m is not None:
            if not re.match(r'^\s*(flowchart|graph|sequenceDiagram|stateDiagram-v2|mindmap|timeline|quadrantChart)\b', m):
                P.append('principle.mermaid 必须以 flowchart/graph/sequenceDiagram/stateDiagram-v2/mindmap/timeline/quadrantChart 开头')
            if '```' in m:
                P.append('principle.mermaid 不要带 ``` 围栏')
            if re.search(r'\b(style|classDef|linkStyle)\b', m):
                P.append('principle.mermaid 不允许 style/classDef/linkStyle（颜色由站点 token 注入）')
            if m.count('\n') < 3:
                P.append('principle.mermaid 太简单（<4 行）')

    ev = need(d, 'evidence', dict, '')
    if ev:
        need(ev, 'title', str, 'evidence.')
        need(ev, 'takeaway', str, 'evidence.')
        opt = need(ev, 'echarts', dict, 'evidence.')
        lv = need(ev, 'level', str, 'evidence.')
        if lv and lv not in LEVELS:
            P.append(f'evidence.level 必须是 {LEVELS}')
        need(ev, 'source', str, 'evidence.')
        if opt is not None:
            if not isinstance(opt.get('series'), list) or not opt['series']:
                P.append('evidence.echarts.series 必须是非空数组')
            _strip_colors(opt, 'evidence.echarts', P)

    how = need(d, 'howto', list, '')
    if how is not None and not (3 <= len(how) <= 5):
        P.append('howto 需要 3 到 5 步')
    for h in how or []:
        need(h, 'step', str, 'howto[].')
        need(h, 'detail', str, 'howto[].')

    lim = need(d, 'limits', list, '')
    if lim is not None and len(lim) < 3:
        P.append('limits 至少 3 行反例对比')
    for r in lim or []:
        for k in ('situation', 'model_says', 'reality'):
            need(r, k, str, 'limits[].')

    rel = need(d, 'related', list, '')
    for r in rel or []:
        need(r, 'slug', str, 'related[].')
        need(r, 'relation', str, 'related[].')
        if r.get('slug') == slug:
            P.append('related 不能引用自己')
    if rel is not None and len(rel) < 2:
        P.append('related 至少 2 个')

    src = need(d, 'sources', list, '')
    if src is not None and not src:
        P.append('sources 至少 1 条')
    for s in src or []:
        need(s, 'title', str, 'sources[].')
        lv = need(s, 'level', str, 'sources[].')
        if lv and lv not in LEVELS:
            P.append(f'sources[].level 必须是 {LEVELS}')

    # 全文禁破折号（沿用 lex 站的写作规范）
    blob = json.dumps({k: v for k, v in d.items() if k != 'principle'}, ensure_ascii=False)
    if DASH_RE.search(blob):
        P.append('文本中出现破折号，请改用逗号或句号')
    if UNSAFE_HTML_RE.search(blob):
        P.append('文本中不允许出现 HTML 标签或 javascript: 链接')

    drill = d.get('drill')
    play = d.get('play')
    if (play is None) == (drill is None):
        P.append('play 与 drill 必须二选一')
    if drill is not None:
        if not isinstance(drill, list) or not 3 <= len(drill) <= 4:
            P.append('drill 需要 3 到 4 道题')
        else:
            for i, q in enumerate(drill):
                if not all(isinstance(q.get(k), str) and q[k] for k in ('scene', 'ask', 'explain')):
                    P.append(f'drill[{i}] 缺少 scene/ask/explain')
                o = q.get('options')
                if not isinstance(o, list) or not 3 <= len(o) <= 4 or not isinstance(q.get('answer'), int) or not 0 <= q['answer'] < len(o):
                    P.append(f'drill[{i}] options 需 3 到 4 项且 answer 在范围内')
    if play is not None:
        if not isinstance(play, dict) or play.get('kind') not in PLAY_KINDS:
            P.append(f'play.kind 必须是 {list(PLAY_KINDS)} 之一')
        else:
            need(play, 'title', str, 'play.')
            need(play, 'takeaway', str, 'play.')
    return P


def validate_person(p):
    """人物档案的最小 schema 校验；返回问题列表。"""
    P = []
    def need(key, typ, path=''):
        if key not in p:
            P.append(f'缺少字段 {path}{key}')
            return None
        if not isinstance(p[key], typ):
            P.append(f'{path}{key} 类型应为 {typ.__name__}')
            return None
        return p[key]

    slug = need('slug', str)
    if slug and not SLUG_RE.match(slug):
        P.append('人物 slug 只能是小写字母数字加连字符')
    need('name', str)
    for key in ('en', 'years', 'epithet', 'thinking'):
        if key in p and not isinstance(p[key], str):
            P.append(f'{key} 类型应为 str')
    for key in ('aliases', 'identity', 'story'):
        val = p.get(key)
        if val is not None and not (isinstance(val, list) and all(isinstance(x, str) for x in val)):
            P.append(f'{key} 必须是字符串数组')
    if not p.get('story'):
        P.append('story 至少 1 段')
    for key in ('facts', 'timeline', 'works'):
        val = p.get(key)
        if val is None:
            continue
        if not isinstance(val, list):
            P.append(f'{key} 必须是数组')
            continue
        for i, item in enumerate(val):
            if not isinstance(item, dict):
                P.append(f'{key}[{i}] 必须是对象')
    for i, f in enumerate(p.get('facts') or []):
        if isinstance(f, dict) and not isinstance(f.get('text'), str):
            P.append(f'facts[{i}].text 必须是字符串')
    for i, t in enumerate(p.get('timeline') or []):
        if isinstance(t, dict) and not all(isinstance(t.get(k), str) for k in ('year', 'text')):
            P.append(f'timeline[{i}] 需要 year/text 字符串')
    for i, w in enumerate(p.get('works') or []):
        if isinstance(w, dict) and not isinstance(w.get('title'), str):
            P.append(f'works[{i}].title 必须是字符串')
    blob = json.dumps(p, ensure_ascii=False)
    if DASH_RE.search(blob):
        P.append('人物文本中出现破折号，请改用逗号或句号')
    if UNSAFE_HTML_RE.search(blob):
        P.append('人物文本中不允许出现 HTML 标签或 javascript: 链接')
    return P
