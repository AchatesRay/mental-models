#!/usr/bin/env python3
"""构建产物自检：页面数、死链、资源、外部脚本、品牌残留、sitemap 与按需加载。

用法：python tools/verify.py
设置 MM_SITE 构建后，sitemap 必须存在且覆盖全部页面；未设置时必须不存在。
"""
import os
import re
import sys
from html.parser import HTMLParser

from core import ROOT, load_all, load_people

DIST = ROOT / "dist"
BAIKE = "baike"  # 思维模型百科子站：独立产物，不参与站点页面结构与品牌规则检查
MODELS = load_all()
PEOPLE = load_people()[0]
SITE = os.environ.get("MM_SITE", "").strip().rstrip("/")
BAD = re.compile(r"qiaomu|joeseesun|vista8|umami|打赏|公众号|向阳乔木|tuijian|fonts\.googleapis|cdn\.jsdelivr", re.I)
issues = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.scripts, self.imgs = [], [], [], []
        self.meta = {}
        self.h1 = 0
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "img":
            self.imgs.append(a.get("src", ""))
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and a.get("name"):
            self.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel"):
            self.meta["link:" + a["rel"]] = a.get("href", "")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def in_baike(path):
    return path.relative_to(DIST).parts[0] == BAIKE


def clean(url):
    return url.split("#")[0].split("?")[0]


def main():
    if not DIST.exists():
        issues.append("dist/ 不存在，请先运行 python tools/build.py")
        return report()

    pages = {}
    for f in DIST.rglob("*.html"):
        if in_baike(f):
            continue
        page = Page()
        page.feed(f.read_text("utf-8", errors="replace"))
        pages[f] = page

    expected_pages = len(MODELS) + len(PEOPLE) + 3  # 首页 + 人物索引 + 404
    if len(pages) != expected_pages:
        issues.append(f"HTML 页面数 {len(pages)}，期望 {expected_pages}")
    if not (DIST / "404.html").exists():
        issues.append("缺少 dist/404.html")
    if not (DIST / BAIKE / "html" / "index.html").is_file():
        issues.append("缺少 dist/baike/html/index.html（思维模型百科未打包）")
    if (DIST / "search.json").exists():
        issues.append("search.json 已不再生成，但 dist/ 中仍存在")

    for f, page in pages.items():
        rel = f.relative_to(DIST).as_posix()
        if page.h1 != 1:
            issues.append(f"{rel} h1={page.h1}")
        if not page.title.strip():
            issues.append(f"{rel} 缺 title")
        segments = rel.split("/")
        if segments[0] == "p" and len(segments) == 3 and any("vendor/" in s for s in page.scripts):
            issues.append(f"{rel} 人物页不应加载 vendor 图表库")
        if segments[0] == "m" and len(segments) == 3 and not any("vendor/" in s for s in page.scripts):
            issues.append(f"{rel} 模型页缺少 vendor 图表库")
        if f.name == "404.html":
            if page.meta.get("robots") != "noindex":
                issues.append("404.html 缺少 noindex")
            if any("vendor/" in s for s in page.scripts):
                issues.append("404.html 不应加载图表库")

    for f, page in pages.items():
        rel = f.relative_to(DIST).as_posix()
        for href in page.links:
            if href.startswith(("http://", "https://", "mailto:", "javascript:", "#")):
                continue
            target = clean(href)
            if not target:
                continue
            tp = (f.parent / target).resolve()
            try:
                tp.relative_to(DIST.resolve())
            except ValueError:
                continue  # 指向站点上一级（驾驶舱首页），不在产物内，无法做死链检查
            if tp.is_dir():
                tp = tp / "index.html"
            if not tp.exists():
                issues.append(f"{rel} 死链 {href}")
                continue
            anchor = href.split("#")[1] if "#" in href else ""
            if anchor and tp.suffix == ".html" and tp in pages and anchor not in pages[tp].ids:
                issues.append(f"{rel} 锚点不存在 {href}")
        for src in page.imgs + page.scripts:
            if src.startswith(("http://", "https://", "data:")):
                continue
            tp = (f.parent / clean(src)).resolve()
            if not tp.exists():
                issues.append(f"{rel} 资源缺失 {src}")

    external = sorted({s for page in pages.values() for s in page.scripts if s.startswith("http")})
    if external:
        issues.append(f"存在外部脚本：{external}")
    for f in DIST.rglob("*"):
        if f.is_file() and f.suffix in {".html", ".js", ".css", ".json", ".xml", ".txt"} and not in_baike(f):
            text = f.read_text("utf-8", errors="replace")
            for match in BAD.finditer(text):
                issues.append(f"{f.relative_to(DIST).as_posix()} 残留品牌/域名：{match.group(0)}")

    if SITE:
        sitemap = DIST / "sitemap.xml"
        if not sitemap.exists():
            issues.append("设置 MM_SITE 后缺少 sitemap.xml")
        else:
            locs = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text("utf-8"))
            expected = len(MODELS) + len(PEOPLE) + 2  # 首页 + 模型 + 人物 + 人物索引
            if len(locs) != expected:
                issues.append(f"sitemap URL 数 {len(locs)}，期望 {expected}")
            if not any(f"{SITE}/p/" == loc for loc in locs):
                issues.append("sitemap 缺少 /p/ 人物索引")
            if not any(f"{SITE}/" == loc for loc in locs):
                issues.append("sitemap 缺少首页")
    else:
        if (DIST / "sitemap.xml").exists():
            issues.append("未设置 MM_SITE 时不应生成 sitemap.xml")
        for f, page in pages.items():
            if "link:canonical" in page.meta:
                issues.append(f"{f.relative_to(DIST).as_posix()} 不应有 canonical")

    if not any("site.js" in s for page in pages.values() for s in page.scripts):
        issues.append("页面未加载 site.js")

    return report()


def report():
    page_count = sum(1 for f in DIST.rglob('*.html') if not in_baike(f)) if DIST.exists() else 0
    print(f"页面 {page_count}，模型 {len(MODELS)}，人物 {len(PEOPLE)}，"
          f"404 {(DIST / '404.html').exists()}，sitemap {(DIST / 'sitemap.xml').exists()}")
    if issues:
        print(f"发现 {len(issues)} 个问题：")
        for item in issues[:30]:
            print("  -", item)
        return 1
    print("产物自检通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
