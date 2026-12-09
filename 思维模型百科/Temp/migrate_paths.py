"""迁移配套脚本（2026-09-06）：批量把脚本中硬编码的项目绝对路径由 Output 改为 Project。

背景：项目目录整体迁移 D:/Qagent/Output/思维模型百科 -> D:/Qagent/Project/思维模型百科，
Temp/ 与 .qagent/workflow-scripts/ 下 20 个 .py 硬编码了旧绝对路径，需同步替换。
本脚本为一次性迁移工具，自身包含的旧路径字符串仅为查找模式，勿视为残留。
"""
import io
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根

OLD_F = "D:/Qagent/Output/思维模型百科"
NEW_F = "D:/Qagent/Project/思维模型百科"
OLD_B = OLD_F.replace("/", "\\")
NEW_B = NEW_F.replace("/", "\\")
SELF = os.path.abspath(__file__)


def replace_in_file(p):
    s = io.open(p, encoding="utf-8", newline="").read()
    n = s.count(OLD_F) + s.count(OLD_B)
    if n:
        s = s.replace(OLD_F, NEW_F).replace(OLD_B, NEW_B)
        io.open(p, "w", encoding="utf-8", newline="").write(s)
    return n


# ---- 1. 收集目标：Temp/ 与 .qagent/workflow-scripts/ 下全部 .py（递归，排除自身）----
targets = []
for sub in ("Temp", os.path.join(".qagent", "workflow-scripts")):
    d = os.path.join(ROOT, sub)
    for dirpath, dirnames, filenames in os.walk(d):
        for fn in filenames:
            if fn.endswith(".py"):
                p = os.path.abspath(os.path.join(dirpath, fn))
                if p != SELF:
                    targets.append(p)

changed_files = 0
total_hits = 0
for p in sorted(targets):
    n = replace_in_file(p)
    if n:
        changed_files += 1
        total_hits += n
        print("UPDATED  %-56s %d 处" % (os.path.relpath(p, ROOT), n))

print()
print("目标 .py 共 %d 个，改写 %d 个，合计替换 %d 处" % (len(targets), changed_files, total_hits))

# ---- 2. 删除陈旧字节码缓存（co_filename 指向旧路径，import 时自动重建）----
cache = os.path.join(ROOT, "Temp", "__pycache__")
if os.path.isdir(cache):
    shutil.rmtree(cache)
    print("removed  Temp/__pycache__/（陈旧缓存，已删除）")

# ---- 3. 全项目复扫，确认 0 残留 ----
residue = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in (".cache", "__pycache__")]
    for fn in filenames:
        fp = os.path.abspath(os.path.join(dirpath, fn))
        if fp == SELF:
            continue
        try:
            t = io.open(fp, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if OLD_F in t or OLD_B in t:
            residue.append(os.path.relpath(fp, ROOT))

print()
if residue:
    print("!! 仍有旧路径残留：")
    for r in residue:
        print("   -", r)
    sys.exit(1)
print("复扫通过：全项目 0 残留（.cache 运行时缓存迁移前已确认无旧路径）")
