# 部署说明

> 当前部署环境：个人服务器 `124.223.83.69` 上的安全驾驶舱。站点受统一登录保护。
> 最后更新：2026-12-09。

## 线上地址

- 入口：`https://book.leich.top:8090/mental-models/`
- 驾驶舱首页：`https://book.leich.top:8090/`
- 服务器目录：`/home/ubuntu/.hermes/profiles/zhuanjia/workspace/hub/mental-models/`

站点是纯静态页面，由现有 `hub-server` 直接提供文件；不新增服务、端口或数据库。

## 思维模型百科子站

- 主站顶部「思维模型百科」入口指向 `/mental-models/baike/html/index.html`。
- 构建时把 `思维模型百科/html` 与 `思维模型百科/assets` 整体复制到 `dist/baike/`，随主站一起上传，不需要单独部署。
- 它仍在 `/mental-models/` 白名单内，不需要修改服务器白名单。
- 子站内容更新后，重新执行构建并上传 `dist/` 即可同步。

## 部署步骤

1. 在本地依次运行内容校验、单元测试、构建和产物自检。
2. 只上传 `dist/` 的内容，不上传 `data/`、`tools/`、`.git/`。
3. 先上传到临时目录，确认文件数量与关键页面齐全后，再替换正式目录。
4. 新的栏目目录必须在服务器主程序 `hub/server_with_ua.py` 的公开前缀白名单里放行，否则会返回 404。
5. 修改主程序后重启 `hub-server`；只改静态页面不需要重启。

## 白名单

- 线上放行路径：`/mental-models/`
- 本地正本：`D:\Qagent\Project\Stocks\deploy\hub\server_with_ua.py`
- 以后部署股票项目时，这份正本会一起同步；不要把这条白名单覆盖掉。

## 验收

- 服务器本机访问首页、条目页、人物页、`site.js`、`style.css`、`graph.json` 均返回 200。
- 公网未登录访问新站返回 401，登录后可正常打开。
- 驾驶舱首页存在「思维模型 Wiki」卡片，点击进入新站。
- 站内顶部「思维模型百科」可打开子站首页；房子按钮可返回驾驶舱首页。
- 原有栏目、登录与股票接口不受影响。
- 敏感路径仍返回 404。

## 回滚

首次部署的线上备份在：

`/home/ubuntu/backups/mental-models-deploy_20261209_155819/`

回滚时恢复同目录下的 `index.html` 与 `server_with_ua.py`，重启 `hub-server`，再移除或改名 `hub/mental-models/` 即可。

## 其他说明

- 站内链接均为相对路径，放在 `/mental-models/` 子目录下可以直接使用。
- 服务器未给该目录单独配置站内 404 页面；正常页面不受影响，未知路径使用服务器默认 404。
- 静态文件未设置单独缓存策略，沿用现有站点的响应头。
