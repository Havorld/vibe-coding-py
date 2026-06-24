# vibe-coding-py

面向 Agent Vibe Coding 的通用 Python 模板，内置文档治理规范、状态流转 CLI 与会话自动化 Hooks。

## 项目结构

```text
.
├── CLAUDE.md
├── README.md
├── pyproject.toml
├── tools/
│   └── vibe/              # 模板工具（脚手架，不随产品打包）
│       ├── cli.py
│       ├── core/
│       ├── services/
│       └── utils/
├── src/                  # 你的业务代码（与模板工具隔离）
│   └── <your_app>/       # 例：core/ services/ utils/
└── docs/
    ├── PRD.md
    ├── DESIGN.md
    ├── DECISIONS.md
    └── handoff/
        ├── feature_list.json
        ├── progress.md
        └── checklist.md
```

> 关注点分离：`tools/vibe/` 是治理协作流程的脚手架，几乎不改动；`src/` 留给会持续迭代的业务代码，两者命名空间互不干扰。

## 文档分层规则

- 静态文档（低频更新）：`docs/PRD.md`、`docs/DESIGN.md`、`docs/DECISIONS.md`
- 动态文档（高频更新）：`docs/handoff/feature_list.json`、`docs/handoff/progress.md`、`docs/handoff/checklist.md`

核心原则：状态存一处，流水引用它，门禁校验它。

## 快速开始

```bash
python -m pip install -e .
vibe --help
```

如果不安装包，也可以在仓库根目录直接运行：

```bash
python -m tools.vibe.cli --help
```

## CLI 命令

- `vibe start <feature_id>`：将目标功能置为 `in_progress`。
- `vibe pass <feature_id> --evidence "..."`：将目标功能置为 `passing` 并记录证据。
- `vibe status <feature_id> <status>`：设置任意合法状态（如 `blocked`）。
- `vibe check`：检查结构完整性与状态一致性（未通过返回非零退出码）。
- `vibe sync`：将 Git 摘要写入 `progress.md` 的交接锚点区块。
- `vibe load-context`：输出会话恢复上下文。
- `vibe auto-save`：先同步交接摘要，再执行收尾门禁检查。
- `vibe lint` / `vibe fmt` / `vibe test`：ruff 检查 / ruff 修复+格式化 / 运行 pytest。

## Hooks 自动化（Claude Code）

自动化以 Claude Code hooks 为触发机制，配置位于 `.claude/settings.json`：

- `SessionStart`：自动执行 `vibe load-context`，帮助会话接手上下文。
- `Stop`：自动执行 `vibe auto-save`，自动同步交接摘要并提示收尾门禁状态。
- `PostToolUse`（`Write|Edit|MultiEdit`）：对刚写入的 `.py` 文件自动执行 `ruff format` + `ruff --fix`（见 `.claude/hooks/format.sh`）。

三者分工：**hooks 决定“何时触发”，CLI 负责“实际写文件”，`CLAUDE.md` 约束“Agent 行为边界”**，共同实现“该更新的文件自动更新”。

## 代码质量与依赖

依赖分两层：`requirements.txt`（运行时）与 `requirements-dev.txt`（开发工具：ruff/pytest/mypy/pip-audit/bandit/pre-commit）；`pyproject.toml` 的 `[project.optional-dependencies].dev` 与后者保持一致。质量规则（Ruff lint+format、pytest、mypy、bandit）统一定义在 `pyproject.toml`，供 hook / pre-commit / CI / 本地命令共用。Ruff 同时承担 lint 与格式化，不再使用 Black。

三道质量关卡：

1. **编辑即修复**：Claude Code `PostToolUse` 钩子自动对 `.py` 跑 `ruff --fix` + `ruff format`。
2. **提交门禁**：`.pre-commit-config.yaml` 在 commit 前跑 `ruff` + `ruff-format` + 卫生检查（尾空格/文件结尾/yaml-json-toml 合法性/合并冲突/大文件）+ `mypy`。
   ```bash
   pip install -r requirements-dev.txt
   pre-commit install          # 启用提交钩子
   pre-commit run --all-files  # 手动全量检查
   ```
3. **远程 CI**：`.github/workflows/ci.yml`（push / PR / 手动触发）四个 Job——`lint`（ruff + ruff-format + mypy）、`test`（pytest + 覆盖率）、`build`（compileall）、`security`（pip-audit + bandit）。

本地常用命令（与 hook / pre-commit / CI 同源，亦可用 `vibe` 子命令）：

```bash
vibe lint    # = ruff check tools src + ruff format --check tools src
vibe fmt     # = ruff check --fix tools src + ruff format tools src
vibe test    # = pytest
mypy tools/vibe
```

依赖更新由 `.github/dependabot.yml` 每周自动提 PR（GitHub Actions + pip）。

## 推荐工作流

1. 新会话开始：执行或自动触发 `vibe load-context`。
2. 选择功能：执行 `vibe start <feature_id>`。
3. 完成功能并验证：执行 `vibe pass <feature_id> --evidence "..."`。
4. 收尾：执行 `vibe check`，通过后执行 `vibe sync`。
