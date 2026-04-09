## ADDED Requirements

### Requirement: Pydantic Settings 统一配置管理
系统 SHALL 使用 pydantic-settings 从 `.env` 文件和环境变量加载所有配置项，包含：

| 配置项 | 类型 | 说明 | 默认值 |
|--------|------|------|--------|
| TARGET_URL | str | 目标网站 URL | 番禺区政府招考信息页 |
| REQUEST_TIMEOUT | int | 请求超时秒数 | 30 |
| MAX_RETRIES | int | 最大重试次数 | 3 |
| SMTP_HOST | str | 邮件 SMTP 主机 | "" |
| SMTP_PORT | int | 邮件 SMTP 端口 | 465 |
| SMTP_USER | str | SMTP 用户名 | "" |
| SMTP_PASSWORD | str | SMTP 密码 | "" |
| EMAIL_RECIPIENT | str | 邮件收件人 | "" |
| WECHAT_WEBHOOK_URL | str | 企业微信 Webhook | "" |
| DINGTALK_WEBHOOK_URL | str | 钉钉 Webhook | "" |
| DINGTALK_SECRET | str | 钉钉签名密钥 | "" |
| SERVERCHAN_SENDKEY | str | Server酱 SendKey | "" |
| BARK_URL | str | Bark 推送地址 | "" |
| STORAGE_PATH | str | 数据存储路径 | data/announcements.json |
| SCHEDULE_HOUR | int | 定时任务小时 | 9 |
| SCHEDULE_MINUTE | int | 定时任务分钟 | 0 |

#### Scenario: 从 .env 加载配置
- **WHEN** 项目根目录存在 .env 文件且包含有效配置项
- **THEN** 所有配置项从 .env 文件加载，类型正确转换

#### Scenario: 使用默认值
- **WHEN** .env 文件中未设置某配置项
- **THEN** 使用上述表格中的默认值

#### Scenario: 配置校验
- **WHEN** REQUEST_TIMEOUT 设置为负数或非数字字符串
- **THEN** 启动时抛出校验错误提示用户修正
