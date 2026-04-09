## ADDED Requirements

### Requirement: 通知基类定义统一接口
系统 SHALL 定义抽象基类 `BaseNotifier`，规定所有通知渠道必须遵循的接口：
- `send(announcements: List[Announcement]) -> bool`：发送通知，返回是否成功
- `get_name() -> str`：返回渠道名称
- 配置缺失时（对应环境变量为空）自动跳过，不报错

#### Scenario: 渠道配置为空时跳过
- **WHEN** 某通知渠道所需的环境变量全部为空
- **THEN** 调用 send 时直接返回 True（视为成功跳过），不发送任何请求

#### Scenario: 单渠道发送失败不影响其他渠道
- **WHEN** 某渠道发送过程中抛出异常
- **THEN** 异常被捕获并记录日志
- **THEN** 返回 False 表示该渠道失败
- **THEN** 不影响其他渠道的正常发送

### Requirement: 邮件通知 (EmailNotifier)
系统 SHALL 实现 SMTP 邮件通知渠道：
- 通过 SMTP SSL 连接邮件服务器
- 消息格式为 HTML 表格（标题 / 链接 / 发布日期 / 来源）
- 所需配置：SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_RECIPIENT

#### Scenario: 邮件发送成功
- **WHEN** SMTP 配置正确且有新公告
- **THEN** 发送包含所有新公告信息的 HTML 表格邮件至收件人

### Requirement: 企业微信通知 (WechatWorkNotifier)
系统 SHALL 实现企业微信群机器人 Webhook 通知：
- 通过 HTTP POST 发送 Markdown 格式消息
- 所需配置：WECHAT_WEBHOOK_URL

#### Scenario: 企业微信推送成功
- **WHEN** WECHAT_WEBHOOK_URL 已配置且有新公告
- **THEN** 向 Webhook URL POST Markdown 格式的公告摘要

### Requirement: 钉钉通知 (DingtalkNotifier)
系统 SHALL 实现钉钉机器人 Webhook 通知：
- 支持 Webhook + 签名验证方式
- 消息格式为 Markdown
- 所需配置：DINGTALK_WEBHOOK_URL, DINGTALK_SECRET

#### Scenario: 钉钉推送带签名
- **WHEN** DINGTALK_SECRET 已配置
- **THEN** 请求头中包含正确的签名信息

### Requirement: 手机推送 (PushNotifier)
系统 SHALL 实现手机推送通知，支持两种后端：
- **Server酱**：通过 HTTP POST 发送文本消息，所需配置 SERVERCHAN_SENDKEY
- **Bark**：通过 HTTP GET 发送推送，所需配置 BARK_URL
- 根据配置自动判断使用哪种后端

#### Scenario: Server酱推送
- **WHEN** 仅配置了 SERVERCHAN_SENDKEY
- **THEN** 使用 Server酱 API 推送文本消息

#### Scenario: Bark 推送
- **WHEN** 仅配置了 BARK_URL
- **THEN** 使用 Bark API 推送通知
