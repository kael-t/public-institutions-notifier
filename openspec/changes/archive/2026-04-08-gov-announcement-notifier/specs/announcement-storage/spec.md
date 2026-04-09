## ADDED Requirements

### Requirement: JSON 文件持久化存储
系统 SHALL 基于 JSON 文件实现公告去重存储，提供以下接口：
- `is_processed(unique_id: str) -> bool`：检查公告是否已处理
- `mark_as_processed(unique_id: str) -> None`：标记公告为已处理
- 每次更新后立即写入磁盘（防止数据丢失）
- 存储路径可通过配置项 `STORAGE_PATH` 指定，默认 `data/announcements.json`
- 存储目录不存在时自动创建

#### Scenario: 首次运行存储初始化
- **WHEN** 存储文件不存在且调用 is_processed
- **THEN** 自动创建空存储文件（包含空的已处理 ID 集合）
- **THEN** 返回 False（该公告未被处理过）

#### Scenario: 标记已处理并持久化
- **WHEN** 调用 mark_as_processed("panyu:http://example.com/123")
- **THEN** 该 ID 被加入已处理集合
- **THEN** 数据立即写入磁盘文件
- **THEN** 后续调用 is_processed("panyu:http://example.com/123") 返回 True

#### Scenario: 增量过滤新公告
- **WHEN** 输入 10 条公告，其中 7 条已被处理过
- **THEN** 仅返回 3 条新公告（未被处理的）

### Requirement: 唯一标识生成规则
系统 SHALL 基于公告来源和 URL 生成唯一标识符用于去重：
- 格式：`{source_value}:{url}`
- 示例：`panyu_gov:http://www.panyu.gov.cn/zwgk/xxx/123.html`

#### Scenario: 同一公告重复出现
- **WHEN** 同一条公告（相同 source + url）多次出现在爬取结果中
- **THEN** 生成的 unique_id 相同，第二次被过滤为"已处理"
