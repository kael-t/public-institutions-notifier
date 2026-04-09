## ADDED Requirements

### Requirement: HTTP 客户端支持重试与编码检测
系统 SHALL 提供基于 `requests.Session` 的 HTTP 客户端，支持以下能力：
- 最大 3 次重试，采用指数退避策略
- 请求超时默认 30 秒
- User-Agent 轮换池（至少 3 个不同 UA）
- 自动检测页面编码：优先 UTF-8，回退 GBK/GB2312
- 可配置跳过 SSL 证书验证
- 自动设置 Referer 为目标 URL
- 请求间隔控制（默认 1 秒）

#### Scenario: 正常请求成功
- **WHEN** 发送 GET 请求到目标 URL 且网络正常
- **THEN** 返回响应内容，自动检测并正确解码为 UTF-8 字符串

#### Scenario: 网络超时自动重试
- **WHEN** 请求超时或连接失败
- **THEN** 自动重试最多 3 次，每次间隔指数增长（1s → 2s → 4s）
- **THEN** 全部重试失败后抛出异常

#### Scenario: 政府网站 GBK 编码处理
- **WHEN** 目标页面返回 GBK 或 GB2312 编码内容
- **THEN** 客户端自动检测编码并正确转换为 UTF-8

### Requirement: 爬虫基类定义统一接口
系统 SHALL 定义抽象基类 `BaseCrawler`，规定所有爬虫实现必须遵循的接口：
- `fetch_announcements() -> List[Announcement]`：获取最新公告列表
- `get_source_name() -> str`：返回来源名称字符串

#### Scenario: 子类继承基类
- **WHEN** 创建新的爬虫类继承 BaseCrawler
- **THEN** 必须实现 fetch_announcements 和 get_source_name 方法
- **THEN** 未实现时在实例化阶段抛出 TypeError

### Requirement: 番禺区政府爬虫实现
系统 SHALL 实现 `PanyuGovCrawler` 类，具备以下能力：
- 解析番禺区政府招考信息页面的 HTML 内容
- 使用多组 CSS 选择器容错匹配公告列表元素
- 从文本中正则提取发布日期
- 自动将相对 URL 转换为绝对 URL
- 检测到疑似 JS 动态渲染特征时记录警告日志

#### Scenario: 成功解析公告列表
- **WHEN** 页面结构符合预期选择器
- **THEN** 返回包含 title、url、publish_date、source 的 Announcement 列表

#### Scenario: 页面结构变化时容错
- **WHEN** 首选 CSS 选择器未匹配到元素
- **THEN** 自动尝试备用选择器列表中的下一个选择器
- **THEN** 所有选择器均失败时返回空列表并记录错误日志

#### Scenario: 相对路径转绝对路径
- **WHEN** 公告链接为相对路径（如 `/zwgk/xxx.html`）
- **THEN** 自动拼接目标网站域名前缀生成完整 URL

### Requirement: HTML 解析工具函数
系统 SHALL 提供通用解析工具：
- 日期字符串解析与标准化（支持 "2024-01-15"、"2024年01月15日"、"01/15/2024" 等格式）
- 文本清洗（去除多余空白、HTML 实体解码）

#### Scenario: 多种日期格式解析
- **WHEN** 输入 "2024-01-15" 或 "2024年01月15日" 或 "2024.01.15"
- **THEN** 统一返回 datetime 对象
