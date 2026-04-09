## 1. 项目初始化与基础设施

- [x] 1.1 创建项目目录结构（config/, src/models/, src/crawlers/, src/crawlers/utils/, src/storage/, src/notifiers/, src/scheduler/, src/services/, data/logs/）
- [x] 1.2 创建 requirements.txt（requests, beautifulsoup4, lxml, pydantic, pydantic-settings, apscheduler）
- [x] 1.3 创建 .env.example 模板文件，包含所有配置项及注释说明
- [x] 1.4 创建 .gitignore（排除 .env, data/, __pycache__, *.pyc, .venv/）
- [x] 1.5 创建所有 __init__.py 文件

## 2. 配置管理模块 (config-management)

- [x] 2.1 实现 config/settings.py：基于 pydantic-settings 的 Settings 类，定义所有配置项及其类型、默认值
- [x] 2.2 验证配置加载：从 .env 文件正确读取、类型转换、校验逻辑

## 3. 数据模型 (models)

- [x] 3.1 实现 src/models/announcement.py：Announcement Pydantic 模型（title, url, publish_date, source, summary）
- [x] 3.2 实现 AnnouncementSource 枚举类
- [x] 3.3 实现 unique_id 属性（source_value:url 格式）

## 4. 爬虫模块 (web-crawler)

- [x] 4.1 实现 src/crawlers/base.py：BaseCrawler 抽象基类（fetch_announcements, get_source_name 抽象方法）
- [x] 4.2 实现 src/crawlers/utils/http_client.py：HTTP 客户端（Session + 重试/指数退避/UA轮换/编码检测/超时/SSL跳过/Referer/请求间隔）
- [x] 4.3 实现 src/crawlers/utils/parser.py：日期解析工具（多格式支持）、文本清洗函数
- [x] 4.4 实现 src/crawlers/panyu_gov.py：PanyuGovCrawler（BeautifulSoup 解析 / 多选择器容错 / 相对URL转绝对URL / 日期提取 / JS渲染警告）

## 5. 存储层 (announcement-storage)

- [x] 5.1 实现 src/storage/json_storage.py：JSON 文件持久化（is_processed / mark_as_processed / 自动创建文件 / 目录不存在时自动创建 / 立即写入磁盘）

## 6. 通知系统 (multi-channel-notifier)

- [x] 6.1 实现 src/notifiers/base.py：BaseNotifier 抽象基类（send, get_name 抽象方法 / 配置为空自动跳过）
- [x] 6.2 实现 src/notifiers/email_notifier.py：EmailNotifier（SMTP SSL / HTML 表格格式）
- [x] 6.3 实现 src/notifiers/wechat_work_notifier.py：WechatWorkNotifier（Webhook POST / Markdown 格式）
- [x] 6.4 实现 src/notifiers/dingtalk_notifier.py：DingtalkNotifier（Webhook + 签名 / Markdown 格式）
- [x] 6.5 实现 src/notifiers/push_notifier.py：PushNotifier（Server酱 POST / Bark GET / 自动判断后端）

## 7. 定时调度 (task-scheduler)

- [x] 7.1 实现 src/scheduler/task_scheduler.py：APScheduler BlockingScheduler 封装（Cron 触发器 / 默认 9:00 / 自定义时间 / KeyboardInterrupt 优雅停止）

## 8. 核心编排服务 (monitor-service)

- [x] 8.1 实现 src/services/monitor_service.py：MonitorService（爬取→增量过滤→多渠道通知→标记已处理 完整流程）
- [x] 8.2 实现异常隔离机制：各步骤独立 try-catch，单步失败不中断流程
- [x] 8.3 实现执行结果统计返回（fetched_count, new_count, notifier_results, errors）

## 9. 主入口与部署

- [x] 9.1 实现 main.py：argparse 命令行参数解析（--mode once|schedule / --hour / --minute），两种运行模式入口
- [x] 9.2 创建 Dockerfile（Python 3.9+ 基础镜像 / 安装依赖 / 复制代码 / 设置工作目录 / 启动命令）
- [x] 9.3 创建 docker-compose.yml（notifier 服务定义 / .env 文件挂载 / restart: unless-stopped / 日志驱动）

## 10. 测试与验证

- [x] 10.1 单次执行模式测试：`python main.py --mode once` 验证完整流程可跑通
- [x] 10.2 定时模式测试：`python main.py --mode schedule` 验证 scheduler 正常启动和停止
- [x] 10.3 Docker 构建测试：`docker-compose up -d` 验证容器正常启动
