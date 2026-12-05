# gate-pipes-export-git 设计

## Context

`run_export`（app/services/pipe_export.py）现有流程：建 run_log → 校验分支为 main → 写 docs/pipes.json → 无变化跳过 → commit → push（失败回退 pull --rebase 再 push）。触发两处：main.py lifespan 的 auto（24h 到期）与 /admin 手动按钮。两台机器都跑服务时各自提交，配置分叉后互相 rebase 冲突。

## Goals / Non-Goals

- Goals：默认不碰 git；显式开启才恢复完整推送链路；run_log 可观测（能看出是门禁跳过而非失败）。
- Non-Goals：不做两机配置同步/对齐工具；不改导出 JSON 格式；不改触发调度逻辑。

## Decisions

1. **门禁点放在 `run_export` 入口（分支校验之后、写文件之前）**，而非 `maybe_start_export`：手动按钮也应能看到"门禁关闭"的明确回执，且 run_log 统一记录，行为可测。
2. **环境变量 `PIPES_EXPORT_GIT`，默认关闭，接受 `1`/`true`（大小写不敏感）**。
   - 备选"默认开启、开发机关闭"：新克隆或忘配 .env 的机器会默认参与 git 竞争，正是本次要消除的故障模式，故选默认关闭（fail-safe）。
   - 备选"按主机名判断"：隐式魔法，换机器名即失效，排除。
3. **跳过时不写文件**：写文件会留下脏工作区，与"开发机不参与"的目标矛盾。需要 JSON 时走 `build_pipes_json`（纯读，不受影响）。
4. **复用 run_log 的 error 字段记跳过原因**（status 仍为 done）：与既有"内容无变化跳过"的记录方式一致，/admin 界面无需改动。

## Risks / Trade-offs

- [mac-mini 忘配 `PIPES_EXPORT_GIT=1`，生产导出静默停摆] → run_log 的 error 字段持续注明门禁关闭，/admin 可见；PR 描述与部署备忘写明这一步。
- [docs/pipes.json 在门禁关闭期间过时] → 该文件本就是导出产物而非运行时配置，导入方按需以生产最新导出为准。

## Migration Plan

1. 合并 PR 后，mac-mini `.env` 增加 `PIPES_EXPORT_GIT=1` 并重启服务；开发机不配置，无操作。
2. 回滚：删除环境变量即回到"完全关闭"，或 revert 提交回到旧行为。

## Open Questions

（无）
