## Why

政府招考信息分散在各个政府网站，用户需要频繁手动检查才能获取最新公告，效率低且容易遗漏。需要一套自动化系统，定时爬取目标网站公告、检测新增内容并通过多渠道（邮件/企业微信/钉钉/手机推送）即时通知用户，解决"信息获取不及时、人工成本高"的核心痛点。

## What Changes

- **新建完整项目**：政府网站公告爬取与通知服务 (`public-institutions-notifier`)
- **爬虫模块**：实现番禺区政府招考信息页面的 HTML 解析与数据提取，支持基类扩展以适配其他政府网站
- **增量检测机制**：基于 JSON 文件持久化已处理公告 ID，每次运行仅推送新增公告
- **多渠道通知**：支持邮件 (SMTP)、企业微信 (Webhook)、钉钉 (Webhook+签名)、Server酱/Bark 手机推送共 5 种通知方式
- **定时调度**：基于 APScheduler 的 Cron 定时任务，默认每日上午 9:00 执行
- **Docker 容器化部署**：提供 Dockerfile 与 docker-compose.yml，支持云服务器一键部署
- **双模式运行**：`once`（单次调试）和 `schedule`（定时循环）两种运行模式

## Capabilities

### New Capabilities

- `web-crawler`: 政府网站公告爬取模块，包含 HTTP 客户端（重试/编码检测/反爬）、HTML 解析器、多选择器容错匹配
- `announcement-storage`: 公告数据持久化层，JSON 文件存储 + 增量去重检测
- `multi-channel-notifier`: 多渠道通知系统，策略模式设计，5 种通知渠道独立运行互不干扰
- `task-scheduler`: APScheduler 定时任务封装，Cron 表达式配置执行时间
- `monitor-service`: 核心编排服务，串联 爬取→增量过滤→多渠道通知→标记已处理 的完整流程
- `config-management`: Pydantic Settings 统一配置管理，从 .env 文件和环境变量加载所有配置项

### Modified Capabilities

（无 — 新建项目，不存在已有能力变更）

## Impact

- **技术栈**：Python 3.9+ / requests / BeautifulSoup4 / lxml / pydantic / pydantic-settings / APScheduler
- **依赖引入**：6 个核心 Python 第三方库（见 requirements.txt）
- **外部依赖**：SMTP 邮件服务器、企业微信机器人 Webhook、钉钉机器人 Webhook、Server酱 API、Bark 推送服务
- **基础设施**：需要云服务器或本地机器运行 Docker 容器；需配置 `.env` 文件填入各通知渠道凭证
- **目标网站**：广州市番禺区政府招考信息页面 (`http://www.panyu.gov.cn/zwgk/rsgk/zkxx/`)
