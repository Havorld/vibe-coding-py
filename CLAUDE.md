# Agent Root Instructions

## 1. 项目目标

- 本仓库是通用 Agent Vibe Coding 模板，优先保障协作过程可恢复、可审计、可自动化。
- 所有实现应保持高内聚、低耦合，避免引入与模板定位无关的业务代码。
- 关注点分离：模板工具固定在 `tools/vibe/`（脚手架，勿掺业务）；业务代码写在 `src/<your_app>/`。两者命名空间隔离，不得互相依赖。

## 2. 文档更新规则（三维正交）

- `docs/handoff/feature_list.json`：功能状态真相源（按 feature 维度，累积状态）。
- `docs/handoff/progress.md`：会话流水日志（按 session 维度，事件记录）。
- `docs/handoff/checklist.md`：会话末门禁检查（仓库维度，瞬时快照）。

约束：

- 不允许在 `progress.md` 复制完整 feature 状态。
- 不允许在 `checklist.md` 保存长期状态。
- `passing` 必须附带证据。

## 3. 自动化命令

- 启动功能：`python -m tools.vibe.cli start <feature_id>`
- 标记通过：`python -m tools.vibe.cli pass <feature_id> --evidence "验证说明"`
- 设置状态：`python -m tools.vibe.cli status <feature_id> <status>`
- 同步摘要：`python -m tools.vibe.cli sync`
- 门禁检查：`python -m tools.vibe.cli check`
- 上下文恢复：`python -m tools.vibe.cli load-context`
- 收尾自动保存：`python -m tools.vibe.cli auto-save`
- 质量命令：`python -m tools.vibe.cli lint` / `fmt` / `test`

## 3.1 自动更新机制（双轨制）

- 触发层：`.claude/settings.json` 的 Claude Code hooks —— `SessionStart` 自动跑 `load-context`，`Stop` 自动跑 `auto-save`。
- 执行层：`vibe` CLI 是唯一被允许写 handoff 文档的工具，禁止手工编辑锚点区块。
- 约束层：本 `CLAUDE.md` 规定 Agent 必须经 CLI 改状态，不得直接手改 `feature_list.json`。

## 4. 会话工作流

1. 会话开始：hooks 自动触发 `load-context`；Agent 再读 `progress.md` 与 `feature_list.json`。
2. 开始任务：执行 `start <feature_id>`；状态变更只经 CLI，不跨文档重复维护。
3. 完成任务：执行 `pass <feature_id> --evidence "..."` 附证据。
4. 会话结束：hooks 自动触发 `auto-save`（= `sync` + `check`）；门禁未过需修复后再收尾。

## 5. 质量要求

- 修改代码后至少执行一次语法或最小验证命令。
- 新增文件遵循统一注释规范，函数提供清晰中文注释。
- 代码质量统一由 `pyproject.toml` 规则驱动（Ruff 负责 lint 与格式化，不用 Black）：`.py` 写入由 PostToolUse 钩子自动 `ruff --fix` + `ruff format`；提交前由 `.pre-commit-config.yaml`（ruff + 卫生检查 + mypy）把关；远程由 `.github/workflows/ci.yml`（lint + test + build + security）校验。
- 新增/修改 `tools/vibe` 逻辑必须配套更新 `tests/` 并保证 `vibe test` 通过；本地可用 `vibe lint` / `vibe test` / `mypy tools/vibe` 自检。
- 若规则冲突，以“避免状态漂移和冗余”为最高优先级。
