# 政府网站公告爬取与通知服务 - 技术方案

## 1. 项目概述

**目标**：每日定时爬取广州市番禺区政府招考信息页面 (`http://www.panyu.gov.cn/zwgk/rsgk/zkxx/`)，检测新公告并通过多渠道通知用户。

**技术栈**：Python 3.9+ / APScheduler / BeautifulSoup4 / Pydantic

**部署环境**：云服务器（Docker 容器化）

---

## 2. 项目目录结构

```
public-institutions-notifier/
├── main.py                         # 主入口（支持 once/schedule 两种模式）
├── requirements.txt                # Python 依赖
├── Dockerfile                      # Docker 构建文件
├── docker-compose.yml              # Docker 编排
├── .env.example                    # 环境变量模板
├── .gitignore
│
├── config/
│   ├── __init__.py
│   └── settings.py                 # Pydantic Settings 统一配置管理
│
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── announcement.py         # 公告数据模型（Pydantic）
│   │
│   ├── crawlers/
│   │   ├── __init__.py
│   │   ├── base.py                 # 爬虫抽象基类
│   │   ├── panyu_gov.py            # 番禺区政府爬虫实现
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── http_client.py      # HTTP客户端（重试/编码/反爬）
│   │       └── parser.py           # HTML解析工具函数
│   │
│   ├── storage/
│   │   ├── __init__.py
│   │   └── json_storage.py         # JSON文件持久化（增量检测核心）
│   │
│   ├── notifiers/
│   │   ├── __init__.py
│   │   ├── base.py                 # 通知基类
│   │   ├── email_notifier.py       # 邮件通知（SMTP）
│   │   ├── wechat_work_notifier.py # 企业微信机器人
│   │   ├── dingtalk_notifier.py    # 钉钉机器人
│   │   └── push_notifier.py        # 手机推送（Server酱/Bark）
│   │
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── task_scheduler.py       # APScheduler 定时任务封装
│   │
│   └── services/
│       ├── __init__.py
│       └── monitor_service.py      # 核心编排服务（爬取→检测→通知→存储）
│
└── data/                           # 运行时数据（gitignore）
    └── logs/
```

---

## 3. 核心模块设计

### 3.1 配置管理 (`config/settings.py`)

使用 `pydantic-settings` 从 `.env` 文件和环境变量加载配置，包含：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `TARGET_URL` | 目标网站 URL | 番禺区政府招考信息页 |
| `REQUEST_TIMEOUT` | 请求超时（秒） | 30 |
| `MAX_RETRIES` | 最大重试次数 | 3 |
| `SMTP_HOST/PORT/USER/PASSWORD` | 邮件 SMTP 配置 | 空 |
| `WECHAT_WEBHOOK_URL` | 企业微信 Webhook | 空 |
| `DINGTALK_WEBHOOK_URL/SECRET` | 钉钉机器人配置 | 空 |
| `SERVERCHAN_SENDKEY` | Server酱 SendKey | 空 |
| `BARK_URL` | Bark 推送地址 | 空 |
| `STORAGE_PATH` | 数据存储路径 | data/announcements.json |

### 3.2 数据模型 (`src/models/announcement.py`)

基于 Pydantic BaseModel 定义公告数据结构：

```python
class Announcement(BaseModel):
    title: str              # 公告标题
    url: str                # 公告链接
    publish_date: datetime  # 发布日期
    source: AnnouncementSource  # 来源枚举（可扩展）
    summary: Optional[str]  # 摘要内容

    @property
    def unique_id(self) -> str:
        # 基于来源 + URL 生成唯一标识，用于去重
        return f"{self.source.value}:{self.url}"
```

### 3.3 爬虫模块 (`src/crawlers/`)

#### 基类设计 (`base.py`)
- **BaseCrawler** 抽象基类，定义标准接口：
  - `fetch_announcements() -> List[Announcement]`：获取最新公告列表
  - `get_source_name() -> str`：返回来源名称

#### 番禺区爬虫 (`panyu_gov.py`)
- 使用 BeautifulSoup 解析 HTML
- 多选择器容错适配页面结构变化
- 自动处理相对路径转绝对路径
- 从文本中正则提取日期

#### HTTP 客户端 (`utils/http_client.py`)
- requests.Session + 重试策略（指数退避）
- User-Agent 轮换池
- 自动检测编码（应对政府网站的 GBK/GB2312）
- Referer 设置、请求间隔控制

#### 解析工具 (`utils/parser.py`)
- 日期字符串解析与标准化
- 文本清洗工具函数

### 3.4 存储层 (`src/storage/json_storage.py`)

基于 JSON 文件的轻量级持久化方案：

- 存储已处理的公告 ID 集合（Set）
- 提供 `is_processed()` / `mark_as_processed()` 接口
- 每次更新后立即持久化到磁盘，防止数据丢失

### 3.5 通知系统 (`src/notifiers/`)

采用策略模式设计，所有通知渠道继承统一基类：

| 通知渠道 | 类名 | 协议 | 消息格式 |
|----------|------|------|----------|
| 邮件 | EmailNotifier | SMTP SSL | HTML 表格 |
| 企业微信 | WechatWorkNotifier | Webhook | Markdown |
| 钉钉 | DingtalkNotifier | Webhook + 签名 | Markdown |
| Server酱 | PushNotifier (Server酱) | HTTP POST | 文本 |
| Bark | PushNotifier (Bark) | HTTP GET | 文本 |

**关键特性**：
- 各渠道独立运行，任一失败不影响其他渠道
- 统一的消息格式化方法，子类可覆写
- 配置为空时自动跳过该渠道（不报错）

### 3.6 定时任务 (`src/scheduler/task_scheduler.py`)

- 基于 APScheduler BlockingScheduler
- 支持 Cron 表达式配置执行时间
- 默认每天上午 9:00 执行
- 优雅处理 KeyboardInterrupt 停止信号

### 3.7 核心编排 (`src/services/monitor_service.py`)

**完整执行流程**：

```
爬取公告列表 → 增量过滤（排除已处理的） → 多渠道通知 → 标记已处理
```

**异常隔离机制**：
- 各步骤独立 try-catch，单步失败不中断整体流程
- 返回详细的执行结果统计（获取数 / 新增数 / 通知渠道 / 错误信息）

### 3.8 主入口 (`main.py`)

通过 argparse 支持两种运行模式：

```bash
# 单次执行（调试用）
python main.py --mode once

# 定时循环执行（生产用）
python main.py --mode schedule --hour 9 --minute 0
```

---

## 4. Python 依赖

```
requests>=2.28.0          # HTTP 请求
beautifulsoup4>=4.12.0     # HTML 解析
lxml>=4.9.0               # 高性能 XML/HTML 解析器
pydantic>=2.0.0           # 数据验证
pydantic-settings>=2.0.0  # 配置管理
apscheduler>=3.10.0       # 定时任务调度
```

安装命令：
```bash
pip install -r requirements.txt
```

---

## 5. 政府网站特殊问题应对策略

| 问题类型 | 应对策略 | 实现位置 |
|----------|----------|----------|
| **编码异常**（GBK/GB2312） | HttpClient 自动检测 `apparent_encoding`，优先 UTF-8 回退 GBK | `http_client.py` |
| **反爬限制** | User-Agent 轮换池、Session/Cookie 保持、Referer 设置、请求间隔控制 | `http_client.py` |
| **动态 JS 渲染** | 优先静态 HTML 解析；检测到 JS 特征时记录日志并预留扩展接口 | `panyu_gov.py` |
| **页面结构变化** | 多 CSS 选择器容错匹配、宽松解析逻辑、日志告警 | `panyu_gov.py` |
| **网络不稳定** | 3 次重试 + 指数退避 + 超时控制 | `http_client.py` |
| **SSL 证书问题** | 对政府网站可配置跳过证书验证 | `http_client.py` |

---

## 6. 扩展性设计

### 6.1 添加新的目标网站

只需创建新的爬虫类，继承 `BaseCrawler`：

```python
# src/crawlers/another_gov.py
class AnotherGovCrawler(BaseCrawler):
    def get_source_name(self):
        return "某某政府网站"

    def fetch_announcements(self):
        # 实现具体的爬取和解析逻辑
        pass
```

然后在 `MonitorService` 中注册即可。

### 6.2 添加新的通知渠道

继承 `BaseNotifier` 并实现 `send()` 方法：

```python
# src/notifiers/slack_notifier.py
class SlackNotifier(BaseNotifier):
    def get_name(self):
        return "Slack"

    def send(self, announcements):
        # 实现 Slack 通知逻辑
        pass
```

### 6.3 升级存储后端

实现存储接口，可无缝切换到 SQLite / MySQL / Redis：

```python
# src/storage/sqlite_storage.py
class SqliteStorage(BaseStorage):
    # 使用 SQLite 替代 JSON 文件存储
    pass
```

---

## 7. 部署方式

### 7.1 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 复制并编辑配置
cp .env.example .env
# 编辑 .env 填入你的配置信息

# 3. 单次测试
python main.py --mode once

# 4. 定时运行
python main.py --mode schedule --hour 9 --minute 0
```

### 7.2 Docker 部署

```bash
# 1. 复制并编辑配置
cp .env.example .env
# 编辑 .env 填入你的配置信息

# 2. 构建并启动
docker-compose up -d

# 3. 查看日志
docker-compose logs -f notifier
```

### 7.3 云服务器部署建议

- 使用 systemd 管理 Docker 容器，设置 `restart: unless-stopped`
- 配置 logrotate 防止日志文件过大
- 建议将定时任务设置为工作日上午 9:00-10:00（避开政府网站夜间维护期）

---

## 8. 注意事项

1. **首次运行前必须配置 `.env` 文件**，至少配置一种通知方式的凭证
2. **CSS 选择器需要根据实际网页调整** — 建议先用浏览器开发者工具分析目标页面 DOM 结构，如与默认选择器不符需修改 `panyu_gov.py`
3. **`.env` 文件包含敏感信息**，严禁提交到 Git（已在 `.gitignore` 中排除）
4. **日志文件会持续增长**，生产环境建议配置 logrotate 或使用 Docker 日志驱动
5. **政府网站可能变更页面结构**，如发现爬取失败需检查并更新选择器
