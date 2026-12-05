# gate-pipes-export-git 任务

## 1. 实现

- [x] 1.1 `app/services/pipe_export.py`：新增 `_export_git_enabled()`（读 `PIPES_EXPORT_GIT`，接受 `1`/`true` 大小写不敏感）；`run_export` 在分支校验后短路：门禁关闭时 run_log 记 done + error 注明原因，不写文件不提交
- [x] 1.2 TDD：先在 `tests/services/test_pipe_export.py` 写门禁用例（未配置跳过 / `=1` 走完整流程 / `=0` 跳过），跑红再实现转绿

## 2. 验证

- [x] 2.1 `uv run pytest tests/services/test_pipe_export.py -q` 全绿
- [x] 2.2 全量 `uv run pytest -q` 无回归
- [x] 2.3 `openspec validate gate-pipes-export-git --strict` 通过
