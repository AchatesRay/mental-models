#!/usr/bin/env python3
"""静态构建入口：data/ → dist/。页面骨架见 layout.py，页面视图见 views.py。

产出：首页（报头 + 今日模型 + 图谱 + 领域分栏 + 人物）、/m/<slug>/ 条目页、/p/<slug>/ 人物页、/p/ 人物索引、
404 页、graph.json、robots；另把 思维模型百科 的 html 与 assets 复制到 dist/baike/；设置 MM_SITE 时额外生成 canonical 与 sitemap。
数据：data/models/*.json（条目）、data/people/*.json（人物，可缺：缺了就只显示名字不链接）、
data/links/*.json（出处链接，键为 "<slug>#<序号>"，可缺：缺了就给一个搜索链接）。
引用不存在的条目 → 红链（虚线节点），并进入首页待写清单与图谱幽灵节点。
"""
import json
import shutil
import sys
from collections import defaultdict
from datetime import date

from core import DATA, DIST, ROOT, load_all, load_links, load_people, load_roster, validate, validate_person
from layout import SITE, STATIC
from views import index_page, model_page, not_found_page, people_index, person_page


def roster_order(models):
    try:
        order = [m['slug'] for m in load_roster() if m['slug'] in models]
    except Exception:
        order = []
    return order + [s for s in models if s not in order]


def main():
    models = load_all()
    bad = {s: validate(d, models) for s, d in models.items()}
    bad = {s: p for s, p in bad.items() if p}
    if bad:
        for s, p in bad.items():
            print(f'[校验失败] {s}', *p, sep='\n  - ')
        sys.exit(1)
    order = roster_order(models)
    people, by_name, _ = load_people()
    bad_people = {slug: validate_person(p) for slug, p in people.items()}
    bad_people = {slug: probs for slug, probs in bad_people.items() if probs}
    if bad_people:
        for slug, probs in bad_people.items():
            print(f'[人物校验失败] {slug}', *probs, sep='\n  - ')
        sys.exit(1)
    links = load_links()
    usage = defaultdict(list)  # 人物 slug → [(他在该模型里的角色, 模型)]
    for s in order:
        for x in models[s]['experts']:
            if x['name'] in by_name:
                usage[by_name[x['name']]].append((x['role'], models[s]))

    ghosts = defaultdict(list)
    edges = []
    for s, d in models.items():
        for r in d['related']:
            edges.append({'source': s, 'target': r['slug']})
            if r['slug'] not in models:
                ghosts[r['slug']].append(s)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST)

    baike = ROOT / '思维模型百科'
    if not (baike / 'html' / 'index.html').is_file():
        sys.exit('缺少 思维模型百科/html/index.html，无法构建百科子站入口')
    (DIST / 'baike').mkdir()
    shutil.copytree(baike / 'html', DIST / 'baike' / 'html')
    shutil.copytree(baike / 'assets', DIST / 'baike' / 'assets')

    for s, d in models.items():
        out = DIST / 'm' / s
        out.mkdir(parents=True)
        (out / 'index.html').write_text(model_page(d, models, order, by_name, links), 'utf-8')
    (DIST / 'p').mkdir(exist_ok=True)
    for slug, p in people.items():
        out = DIST / 'p' / slug
        out.mkdir(parents=True)
        (out / 'index.html').write_text(person_page(p, usage), 'utf-8')
    (DIST / 'p' / 'index.html').write_text(people_index(people, usage), 'utf-8')

    graph = {
        'nodes': [{'id': s, 'name': d['title'], 'domain': d['domain'], 'ghost': False} for s, d in models.items()]
                 + [{'id': g, 'name': g, 'domain': 'systems', 'ghost': True} for g in ghosts],
        'links': edges,
    }
    (DIST / 'graph.json').write_text(json.dumps(graph, ensure_ascii=False), 'utf-8')
    def file_date(p):
        try:
            return date.fromtimestamp(p.stat().st_mtime).isoformat()
        except OSError:
            return date.today().isoformat()

    if SITE:
        model_dates = {s: file_date(DATA / f'{s}.json') for s in models}
        people_dir = ROOT / 'data' / 'people'
        people_dates = {slug: file_date(people_dir / f'{slug}.json') for slug in people}
        home_date = max(model_dates.values(), default=date.today().isoformat())
        people_index_date = max(people_dates.values(), default=home_date)
        (DIST / 'sitemap.xml').write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'<url><loc>{SITE}/</loc><lastmod>{home_date}</lastmod><priority>1.0</priority></url>\n'
            + ''.join(f'<url><loc>{SITE}/m/{s}/</loc><lastmod>{model_dates[s]}</lastmod></url>\n' for s in models)
            + ''.join(f'<url><loc>{SITE}/p/{s}/</loc><lastmod>{people_dates[s]}</lastmod></url>\n' for s in people)
            + f'<url><loc>{SITE}/p/</loc><lastmod>{people_index_date}</lastmod></url>\n'
            + '</urlset>\n', 'utf-8')
    robots = 'User-agent: *\nAllow: /\n'
    if SITE:
        robots += f'Sitemap: {SITE}/sitemap.xml\n'
    (DIST / 'robots.txt').write_text(robots, 'utf-8')
    (DIST / '404.html').write_text(not_found_page(), 'utf-8')
    (DIST / 'index.html').write_text(index_page(models, ghosts, order, people, usage), 'utf-8')
    suffix = f'，站点地址 {SITE}' if SITE else '，未设置 MM_SITE（跳过 canonical / sitemap）'
    print(f'构建完成：{len(models)} 个条目，{len(people)} 位人物，{len(links)} 条出处直链，{len(ghosts)} 个待写{suffix} -> {DIST}')


if __name__ == '__main__':
    main()
