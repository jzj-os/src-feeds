# gate-pipes-export-git

## Why

pipe_export 会在任何一台跑 feed-curator 的机器上自动 commit + push `docs/pipes.json`。开发机与 mac-mini 都部署了服务，而两台机器 DB 里的管道配置已经分叉，于是两边的自动导出互相提交、互相 rebase，`docs/pipes.json` 冲突反复出现，git 状态被搅乱（2026-12-05 实际发生，开发机被搅到 detached HEAD + 卡死的 rebase）。

## What Changes

- 新增环境变量 `PIPES_EXPORT_GIT` 门禁：只有显式配置为 `1`（或 `true`）时，导出才执行写文件 + git 提交 + push；**默认关闭**——未配置时跳过整个 git 流程（不写文件、不提交），run_log 记录一次 done 并注明原因。
- 部署语义：mac-mini（生产，推送方）在 `.env` 加 `PIPES_EXPORT_GIT=1` 恢复推送；开发机不配置，天然不再参与 git 竞争。
- 手动按钮与每日自动两种触发都受同一门禁约束；生成 JSON 的纯读能力（`build_pipes_json`）不受影响。

## Capabilities

- **Modified Capabilities**: `pipe-export`（新增门禁 requirement，调整"推送到 GitHub 仓库"与触发场景的前置条件）

## Impact

- `app/services/pipe_export.py`：`run_export` 开头读环境变量并短路。
- `tests/services/test_pipe_export.py`：新增门禁用例。
- 部署：mac-mini 的 `.env` 需要加一行（PR 合并后人工操作）；开发机零配置。
