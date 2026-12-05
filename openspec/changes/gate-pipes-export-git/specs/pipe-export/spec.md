# pipe-export 增量：git 导出门禁

## ADDED Requirements

### Requirement: git 导出按环境变量门禁
系统 SHALL 仅在环境变量 `PIPES_EXPORT_GIT` 配置为 `1` 或 `true` 时执行导出的 git 流程（写 docs/pipes.json、提交、push）；未配置或配置为其他值时，SHALL 跳过整个 git 流程——不写文件、不产生提交，run_log（kind='export'）SHALL 记录一次 done 并注明因门禁关闭跳过。门禁 SHALL 同时约束手动与自动两种触发。生成 JSON 的纯读函数 MUST 不受门禁影响。

#### Scenario: 未配置环境变量时跳过
- **WHEN** 环境变量 `PIPES_EXPORT_GIT` 未设置，任一方式触发导出
- **THEN** docs/pipes.json 不被改写，仓库无新提交，run_log 记录 done 且 error 字段注明门禁关闭

#### Scenario: 显式开启后恢复推送
- **WHEN** 环境变量 `PIPES_EXPORT_GIT=1`，管道列表有变化，触发导出
- **THEN** docs/pipes.json 更新并提交、push，行为与既有推送需求一致

#### Scenario: 配置为其他值视同关闭
- **WHEN** 环境变量 `PIPES_EXPORT_GIT=0`
- **THEN** 与未配置时行为一致，跳过 git 流程
