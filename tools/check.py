#!/usr/bin/env python3
"""单条或全量校验：python tools/check.py [slug ...]；不带参数则同时校验条目与人物。"""
import sys

from core import load_all, load_people, validate, validate_person

models = load_all()
args = sys.argv[1:]
slugs = args or list(models)
bad = 0
bad_people = 0
for s in slugs:
    if s not in models:
        print(f'[未找到] {s}')
        bad += 1
        continue
    problems = validate(models[s], models)
    if problems:
        bad += 1
        print(f'[不通过] {s}', *problems, sep='\n  - ')
print(f'校验 {len(slugs)} 个，{bad} 个不通过')

bad_people = 0
if not args:
    people, _, duplicates = load_people()
    for slug in duplicates:
        print(f'[人物重复 slug] {slug}')
        bad_people += 1
    for slug, person in people.items():
        problems = validate_person(person)
        if problems:
            bad_people += 1
            print(f'[人物不通过] {slug}', *problems, sep='\n  - ')
    print(f'人物校验 {len(people)} 位，{bad_people} 位不通过')

sys.exit(1 if bad or bad_people else 0)
