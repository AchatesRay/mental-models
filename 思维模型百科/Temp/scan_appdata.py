"""迁移核验（2026-09-06）：在 QAgentWork 桌面端 AppData 中定位引用旧项目路径的文件（只读诊断，不修改任何内容）。"""
import os

TARGET = r"C:\Users\LeiChuanhou\AppData\Roaming\QAgentWork"
PATS = [
    "D:\\Qagent\\Output\\思维模型百科".encode("utf-8"),  # 普通反斜杠 + UTF-8 中文
    "D:/Qagent/Output/思维模型百科".encode("utf-8"),    # 正斜杠
    b"D:\\\\Qagent\\\\Output\\\\",                      # JSON 转义（双反斜杠）前缀
    b"D:/Qagent/Output/",                               # 正斜杠前缀（兼容 \\u 转义中文的存储）
]
SKIP_DIRS = {"Cache", "Code Cache", "GPUCache", "DawnCache", "ShaderCache",
             "Crashpad", "node_modules", ".git", "__pycache__"}
MAX_FILE = 20 * 1024 * 1024  # 跳过 >20MB 文件

hits = []
scanned = 0
skipped = 0
for dirpath, dirnames, filenames in os.walk(TARGET):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for fn in filenames:
        fp = os.path.join(dirpath, fn)
        try:
            if os.path.getsize(fp) > MAX_FILE:
                skipped += 1
                continue
            with open(fp, "rb") as f:
                data = f.read()
        except OSError:
            skipped += 1
            continue
        scanned += 1
        for pat in PATS:
            if pat in data:
                hits.append(fp)
                break

print("scanned=%d files, skipped=%d" % (scanned, skipped))
if hits:
    print("发现引用旧路径的文件 %d 个：" % len(hits))
    for fp in hits:
        print("  -", fp)
else:
    print("未发现任何引用旧路径的文件")
