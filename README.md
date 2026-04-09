# 政府网站公告爬取与通知服务

定时爬取政府网站公告，检测新内容并通过多渠道（邮件/企业微信/钉钉/手机推送）即时通知。

## 功能特性

- **定时爬取**：基于 APScheduler 的 Cron 定时任务，默认每天上午 9:00 执行
- **增量检测**：JSON 文件持久化已处理公告 ID，每次仅推送新增内容，避免重复通知
- **多渠道通知**：5 种通知渠道独立运行、互不干扰：
  - 邮件 (SMTP SSL) — HTML 表格格式
  - 企业微信群机器人 — Markdown 格式
  - 钉钉机器人 — Webhook + 签名验证
  - Server酱 — 手机推送（文本）
  - Bark — iOS 推送
- **异常隔离**：各步骤独立 try-catch，单步失败不中断整体流程
- **政府网站适配**：自动编码检测（UTF-8 / GBK / GB2312）、UA 轮换、重试退避、多选择器容错解析
- **Docker 部署**：一键容器化部署，支持 `restart: unless-stopped`
- **可扩展架构**：新增爬虫/通知渠道只需继承基类

## 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.9+ |
| HTTP | requests + Session 重试 |
| HTML 解析 | BeautifulSoup4 + lxml |
| 数据校验 | Pydantic v2 / pydantic-settings |
| 定时调度 | APScheduler v3 |
| 容器化 | Docker / docker-compose |

## 项目结构

```
public-institutions-notifier/
├── main.py                          # 主入口（once / schedule 两种模式）
├── requirements.txt                 # Python 依赖
├── Dockerfile                       # Docker 构建文件
├── docker-compose.yml               # Docker 编排
├── .env.example                     # 环境变量模板
├── .gitignore
│
├── config/
│   └── settings.py                  # Pydantic Settings 统一配置管理
│
├── src/
│   ├── models/
│   │   └── announcement.py          # 公告数据模型（Pydantic）
│   │
│   ├── crawlers/
│   │   ├── base.py                  # 爬虫抽象基类
│   │   ├── panyu_gov.py             # 番禺区政府爬虫实现
│   │   └── utils/
│   │       ├── http_client.py       # HTTP 客户端（重试/编码/反爬）
│   │       └── parser.py            # HTML 解析工具函数
│   │
│   ├── storage/
│   │   └── json_storage.py          # JSON 文件持久化（增量去重）
│   │
│   ├── notifiers/
│   │   ├── base.py                  # 通知基类
│   │   ├── email_notifier.py        # 邮件通知（SMTP）
│   │   ├── wechat_work_notifier.py  # 企业微信机器人
│   │   ├── dingtalk_notifier.py     # 钉钉机器人
│   │   └── push_notifier.py         # 手机推送（Server酱/Bark）
│   │
│   ├── scheduler/
│   │   └── task_scheduler.py        # APScheduler 定时任务封装
│   │
│   └── services/
│       └── monitor_service.py       # 核心编排服务（爬取→过滤→通知→存储）
│
└── data/                            # 运行时数据（gitignore）
    └── logs/
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入至少一种通知方式的凭证
```

### 3. 运行

```bash
# 单次执行（调试用）
python main.py --mode once

# 定时循环执行（生产用）
python main.py --mode schedule

# 自定义执行时间
python main.py --mode schedule --hour 10 --minute 30
```

## Docker 部署

```bash
# 1. 复制并编辑配置
cp .env.example .env
# 编辑 .env 填入配置信息

# 2. 构建并启动
docker-compose up -d --build

# 3. 查看日志
docker-compose logs -f notifier

# 4. 停止服务
docker-compose down
```

## 配置说明

在 `.env` 文件中配置以下项：

### 目标网站与 HTTP

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `TARGET_URL` | 目标网站 URL | `http://www.panyu.gov.cn/zwgk/rsgk/zkxx/` |
| `REQUEST_TIMEOUT` | 请求超时（秒） | `30` |
| `MAX_RETRIES` | 最大重试次数 | `3` |

### 邮件通知

| 变量 | 说明 |
|------|------|
| `SMTP_HOST` | SMTP 服务器地址 |
| `SMTP_PORT` | SMTP 端口（默认 465） |
| `SMTP_USER` | SMTP 登录用户名 |
| `SMTP_PASSWORD` | SMTP 登录密码/授权码 |
| `EMAIL_RECIPIENT` | 收件人邮箱（多个用逗号分隔） |

### 企业微信

| 变量 | 说明 |
|------|------|
| `WECHAT_WEBHOOK_URL` | 企业微信群机器人 Webhook URL |

### 钉钉

| 变量 | 说明 |
|------|------|
| `DINGTALK_WEBHOOK_URL` | 钉钉机器人 Webhook URL |
| `DINGTALK_SECRET` | 钉钉机器人签名密钥（可选） |

### 手机推送（二选一）

| 变量 | 说明 |
|------|------|
| `SERVERCHAN_SENDKEY` | Server酱 SendKey |
| `BARK_URL` | Bark 推送地址 |

### 存储与调度

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `STORAGE_PATH` | 数据存储路径 | `data/announcements.json` |
| `SCHEDULE_HOUR` | 定时执行小时（0-23） | `9` |
| `SCHEDULE_MINUTE` | 定时执行分钟（0-59） | `0` |

> 至少配置一种通知方式即可运行。未配置的渠道会自动跳过。

## 执行流程

```
爬取公告列表 → 增量过滤（排除已处理的） → 多渠道通知 → 标记已处理
     ↓              ↓                      ↓              ↓
  步骤 1/4      步骤 2/4               步骤 3/4        步骤 4/4
  独立try-catch  独立try-catch         各渠道独立       立即fsync磁盘
```

每步失败不影响其他步骤，最终输出结构化的执行结果统计。

## 扩展指南

### 添加新的目标网站

继承 `BaseCrawler` 并实现两个方法：

```python
# src/crawlers/another_gov.py
from src.crawlers.base import BaseCrawler
from src.models.announcement import Announcement, AnnouncementSource

class AnotherGovCrawler(BaseCrawler):
    def get_source_name(self):
        return "某某政府网站"

    def fetch_announcements(self):
        # 实现具体的爬取和解析逻辑
        pass
```

然后在 `src/services/monitor_service.py` 中注册即可。

### 添加新的通知渠道

继承 `BaseNotifier` 并实现 `send()` 方法：

```python
# src/notifiers/slack_notifier.py
from src.notifiers.base import BaseNotifier
from src.models.announcement import Announcement

class SlackNotifier(BaseNotifier):
    def get_name(self):
        return "Slack"

    def is_configured(self):
        return bool(settings.SLACK_WEBHOOK_URL)

    def send(self, announcements):
        # 实现 Slack 通知逻辑
        pass
```

在 `monitor_service.py` 的 `self.notifiers` 列表中添加实例即可启用。

## 注意事项

1. **首次运行前必须配置 `.env` 文件**，至少填入一种通知方式的凭证
2. **CSS 选择器需要根据实际网页调整** — 如目标页面 DOM 结构变化需修改 `panyu_gov.py` 中的选择器列表
3. **`.env` 包含敏感信息**，严禁提交到 Git（已在 `.gitignore` 中排除）
4. **日志会持续增长**，生产环境建议配置 logrotate 或使用 Docker 日志驱动（已配置 10MB × 3 个轮转）
5. **政府网站可能变更页面结构**，如发现爬取失败需检查并更新选择器
