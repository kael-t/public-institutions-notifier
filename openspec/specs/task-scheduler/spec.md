## ADDED Requirements

### Requirement: APScheduler 定时任务调度
系统 SHALL 基于 APScheduler BlockingScheduler 实现定时调度：
- 支持 Cron 表达式配置执行时间
- 默认每天上午 9:00 执行一次
- 支持通过命令行参数自定义小时和分钟
- 优雅处理 KeyboardInterrupt 停止信号（scheduler.shutdown()）

#### Scenario: 定时模式启动
- **WHEN** 以 `--mode schedule --hour 9 --minute 0` 启动
- **THEN** scheduler 开始阻塞运行，每天 09:00 触发任务执行

#### Scenario: Ctrl+C 优雅停止
- **WHEN** scheduler 运行中收到 KeyboardInterrupt 信号
- **THEN** 优雅关闭 scheduler，不残留僵尸进程

#### Scenario: 自定义执行时间
- **WHEN** 用户传入 `--hour 10 --minute 30`
- **THEN** 任务在每天 10:30 执行
