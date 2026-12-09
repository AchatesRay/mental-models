# 架构与维护边界

## 定位

思维模型 Wiki 是纯静态站点。内容存在 `data/`，Python 标准库把数据渲染成 `dist/`，部署时只需要上传 `dist/`。没有后端、数据库或 Node 构建链。

## 数据流

```text
data/models/*.json ─┐
data/people/*.json ─┼─> tools/core.py（读取与校验）─> tools/build.py（编排与写盘）─> dist/
data/links/*.json  ─┤                                      ├─ layout.py（页面骨架与共享常量）
data/roster.json   ─┘                                      └─ views.py（页面视图）

产物：首页与知识图谱、模型页 /m/<slug>/、人物页 /p/<slug>/、人物索引 /p/、404.html、graph.json、robots.txt。
```

设置 `MM_SITE` 时额外生成 `canonical`、`og:url`、`sitemap.xml` 和 robots 里的 Sitemap 行；不设置时这些绝对地址全部省略。

## 目录职责

| 路径 | 职责 |
|---|---|
| `data/models/*.json` | 模型内容唯一真源，8 个内容区块都在这里 |
| `data/people/*.json` | 人物档案，按姓名或别名与模型关联 |
| `data/roster.json` | 规划清单，决定首页排序与生成器上下文 |
| `data/links/` | 出处直链；`resolved.json` 是核实脚本的生成结果 |
| `tools/core.py` | 路径、领域枚举（领域顺序唯一真源）、读取与 schema 校验 |
| `tools/build.py` | 构建入口：加载数据、校验、写盘与 sitemap 编排 |
| `tools/layout.py` | 页面骨架、资源哈希、领域常量与共享渲染工具 |
| `tools/views.py` | 首页、条目页、人物页、人物索引与 404 视图 |
| `tools/check.py` | 单条或全量内容校验 |
| `tools/test_core.py` | 公共层单元测试（数据规模、schema、二选一与领域顺序一致性） |
| `tools/verify.py` | 构建产物自检 |
| `tools/gen.py` | 单条内容生成与局部修改 |
| `tools/batch.py` | 按 roster 批量生成 |
| `tools/resolve_links.py` | 用 Crossref / Google Books 核实出处 |
| `static/` | 样式、站点运行时、可玩演示、练一练 |
| `static/vendor/` | Pele 与 ECharts 本地副本 |
| `deploy/` | Nginx 静态托管示例 |
| `docs/` | 风格、人物 schema、架构说明 |
| `dist/` | 构建产物，禁止手改 |

## 内容约束

- 每个模型必须包含：`hook`、`principle`、`evidence`、`drill` 或 `play`、`howto`、`limits`、`related`、`sources`。
- `drill` 为 3 到 4 道情境判断题；`play` 为 6 种可玩演示之一。两者二选一，不能同时存在。
- 文本禁止破折号；证据分级只能是 `verified`、`secondary`、`draft`。
- Mermaid 不写样式，ECharts 不写颜色，统一由站点 token 注入。
- 人物档案只写有把握的事实，不编造引语；在世者不写终年。

## 日常命令

```powershell
python tools/check.py
python -m unittest discover -s tools -p "test_*.py"
python tools/build.py
python tools/verify.py
node --check static/site.js
node --check static/play.js
node --check static/drill.js
```

Windows 使用 `python`，不要使用 `python3`。本地预览进入 `dist/` 后运行 `python -m http.server 8000`。

## 维护边界

- 改内容只改 `data/`，不要改 `dist/` 里的 HTML。
- 改页面内容与版式改 `tools/views.py`；改页面壳、SEO 或资源引用改 `tools/layout.py`；改构建流程与写盘改 `tools/build.py`。
- 领域顺序以 `tools/core.py` 的 `DOMAINS` 为准，`layout.py` 常量、`static/site.js` 的 `DOMS` 与 `static/style.css` 的 `--pele-series-*` 必须同序，单元测试会检查。
- 改校验规则先跑全量回归。
- 改行为必须同步更新 `README.md`、`AGENTS.md` 与 `docs/`。
- `dist/` 是产物；需要发布时整体重建，不做局部手改。
- `static/vendor/` 是本地依赖，必须随仓库提交；否则新克隆的站点会缺少 Mermaid / ECharts。
