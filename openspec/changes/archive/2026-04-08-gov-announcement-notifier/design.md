## Context

新建项目 `public-institutions-notifier`，目标是从零构建一套政府网站公告爬取与通知服务。当前无已有代码库，需完成完整的项目搭建。

**核心约束**：
- 目标网站为政府站点，存在编码异常（GBK/GB2312）、反爬限制、页面结构可能变化等问题
- 部署环境为云服务器 Docker 容器化
- 通知渠道配置可选（至少启用一种即可运行）
- 需支持后续扩展新的政府网站和通知渠道

## Goals / Non-Goals

**Goals:**
- 实现番禺区政府招考信息页面的定时爬取与增量检测
- 支持 5 种通知渠道，各渠道独立运行、互不干扰
- 提供容器化部署方案，一键启动
- 架构具备良好的扩展性：新增爬虫/通知渠道/存储后端只需继承基类

**Non-Goals:**
- 不实现用户管理/认证系统（单用户工具）
- 不实现 Web 管理界面或 API 服务
- 不做分布式爬取或大规模并发
- 不处理需要 JS 渲染的动态页面（当前目标页面为静态 HTML）
- 不实现数据库存储（JSON 文件满足需求）

## Decisions

### D1: 策略模式设计通知系统

**选择**: 所有通知渠道继承 `BaseNotifier` 基类，统一接口 `send(announcements)`。
**替代方案**: 函数式分发 / 条件分支判断
**理由**: 策略模式天然支持"开闭原则"，新增通知渠道只需创建新类并注册，无需修改核心逻辑；各渠道独立 try-catch 保证互不干扰。

### D2: JSON 文件作为持久化方案

**选择**: 基于 JSON 文件存储已处理公告 ID 集合。
**替代方案**: SQLite / MySQL / Redis
**理由**: 单用户场景数据量极小（公告数量有限），JSON 文件零依赖、易调试、可直接查看内容；预留 `BaseStorage` 接口便于未来升级到数据库。

### D3: BeautifulSoup + 多选择器容错解析

**选择**: 使用 BeautifulSoup4 + lxml 解析器，配合多 CSS 选择器容错匹配。
**替代方案**: Scrapy 框架 / Selenium
**理由**: 目标页面为静态 HTML，无需重量级框架；多选择器容错应对政府网站频繁变更的 DOM 结构；Selenium 引入浏览器开销过大。

### D4: Pydantic Settings 统一配置管理

**选择**: pydantic-settings 从 `.env` 加载所有配置项，类型安全且自动校验。
**替代方案**: 直接读取 os.environ / dotenv 手动解析
**理由**: Pydantic 提供类型提示、默认值、校验规则一站式管理，减少配置错误；`.env` 文件方便 Docker 部署时通过环境变量覆盖。

### D5: APScheduler 作为定时调度引擎

**选择**: APScheduler BlockingScheduler + Cron 触发器。
**替代方案**: 系统 Cron 调用 Python 脚本 / Celery Beat
**理由**: 内置于 Python 进程中，无需额外配置系统级 Cron；支持优雅停止信号处理；Celery 对于单任务场景过重。

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| **政府网站编码异常** (GBK/GB2312) | HttpClient 自动检测 `apparent_encoding`，优先 UTF-8 回退 GBK |
| **反爬限制导致请求失败** | User-Agent 轮换池、Session 保持、Referer 设置、请求间隔控制 |
| **页面 DOM 结构变更导致解析失败** | 多 CSS 选择器容错匹配 + 日志告警 + 宽松解析逻辑 |
| **网络不稳定** | 3 次重试 + 指数退避 + 30 秒超时控制 |
| **SSL 证书问题** | 对政府网站可配置跳过证书验证 |
| **通知渠道凭证泄露风险** | `.env` 文件纳入 `.gitignore`，Docker Secrets 可选 |
| **JSON 文件并发写入冲突** | 单进程模型天然避免；每次更新立即 fsync 到磁盘 |
