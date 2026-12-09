# 思维模型 Wiki

专家思维的可视化解剖台。收集整理 114 个思维模型，每个模型讲清四件事：从哪来、怎么运转、什么时候用、什么时候失效。

## 每个条目包含 8 个区块

| 区块 | 内容 |
|---|---|
| 场景钩子 | 一个具体的真实故事 |
| 原理图 | Mermaid 流程图（由 [Pele](https://github.com/obsidianmd/pele) 渲染） |
| 数据证据 | ECharts 图表，数据分三级标注：一手核实 / 可靠二手 / 草稿示意 |
| 练习 / 演示 | 情境判断题（`drill`）或可玩演示（`play`），二选一 |
| 怎么用 | 3~5 步操作清单 |
| 失效边界 | 模型什么时候会坑人（反例对比表） |
| 关联模型 | 与其他模型的连接，构成一张 114 节点的知识图谱 |
| 出处 | 可核对的来源列表 |

## 架构

纯静态、无 Node 构建链，Python 标准库生成 `dist/`，Mermaid / ECharts 放在 `static/vendor`，本地加载，并随仓库提交。站点不内置作者品牌、打赏或统计脚本。

```text
data/roster.json     100 条规划清单（slug、领域、切入角度；实际条目 114）
data/models/*.json   唯一真实来源，每个文件一个条目（drill 或 play 二选一）
data/people/*.json   人物档案：每位专家一页，按姓名或别名与条目关联
data/links/          出处直链；resolved.json 由 tools/resolve_links.py 生成
tools/core.py        公共层：路径、领域枚举、数据读取与 schema 校验
tools/check.py       单条或全量校验（同时校验人物）
tools/test_core.py   公共层单元测试（标准库 unittest）
tools/verify.py      构建产物自检：死链、资源、页面结构、品牌残留、sitemap
tools/gen.py         内容生成 Agent：add / fix，校验不过自动带反馈重试
tools/batch.py       批量生成：按 roster 逐条生成，N 并发（默认 3）
tools/resolve_links.py   出处链接核实：Crossref / Google Books 接口
tools/build.py       构建入口：加载、校验、写盘与 sitemap 编排
tools/layout.py      页面骨架、资源哈希、领域常量与共享渲染工具
tools/views.py       首页、条目页、人物页、人物索引与 404 视图
static/              style.css、site.js、play.js、drill.js
static/vendor/       Pele 与 ECharts 本地副本
思维模型百科/        另一套 15 领域 76 模型手册；html 与 assets 构建时整体打包到 dist/baike/
deploy/              Nginx 安全头与缓存示例
requirements.txt     仅生成器需要的第三方依赖
docs/STYLE.md        文案风格守则
docs/PEOPLE.md       人物档案 schema 与事实边界
docs/ARCHITECTURE.md 当前架构、数据流与维护边界
docs/DEPLOY.md       线上部署、白名单、验收与回滚
dist/                构建产物（含百科子站 baike/，可直接静态托管）
```

条目页的版式由数据决定：钩子和原理图固定排前两位，其余区块按领域气质排序（心理先看反例，物理与系统先动手，经济与战略先看数据）；有 `play` 字段的条目，可玩演示紧跟原理图。

领域顺序以 `tools/core.py` 的 `DOMAINS` 为准：物理、生物、经济、博弈、心理、系统、战略。首页分栏、人物索引、前端配色数组与 CSS 序列变量都按这个顺序排列。

## 本地开发

```bash
python tools/check.py          # 全量校验（同时校验人物）
python -m unittest discover -s tools -p "test_*.py"   # 公共层单元测试
python tools/build.py          # 构建（默认不生成 canonical / sitemap）
MM_SITE=<站点地址> python tools/build.py   # 可选：生成 canonical / sitemap
python tools/verify.py         # 产物自检
cd dist && python -m http.server 8000   # 预览
```

仓库已配置 GitHub Actions：校验、构建、产物自检、JS 语法与 `dist` 同步检查。

Windows PowerShell 用 `$env:MM_SITE='<站点地址>'; python tools/build.py`。

## 线上部署

线上地址：`https://book.leich.top:8090/mental-models/`，挂在现有安全驾驶舱内，受统一登录保护。更新时只上传 `dist/`，具体步骤、白名单要求、验收和回滚见 [docs/DEPLOY.md](docs/DEPLOY.md)。

## 如何新增一个条目

`data/models/*.json` 是唯一真实来源。改 JSON 后重新 `build.py` 即可，校验不过会拦截构建。每个条目必须有 `drill` 或 `play`，不能同时存在。

用 LLM 辅助生成（需配置 Magpie API）：

```bash
python tools/gen.py add "锚定效应"        # 自动匹配 roster 里的预设角度
python tools/gen.py fix anchoring "换个故事"   # 局部修改
```

生成器需要设置 `MAGPIE_BASE_URL`、`MAGPIE_MODEL`、`MAGPIE_API_KEY`（或 macOS 钥匙串）。

生成内容有硬约束：禁止自带颜色（由站点 token 统一注入，保证明暗主题一致）、禁止破折号、练习/演示结构完整、数据必须标注可信级别。

## 领域分布

物理 13 · 生物 15 · 经济 17 · 博弈 14 · 心理 21 · 系统 16 · 战略 18，共 114 个。

## License

[MIT](LICENSE)
