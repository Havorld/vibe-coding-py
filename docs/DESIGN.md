# 系统架构与设计文档 (DESIGN)

## 1. 设计目标
- 让模板具备高内聚、低耦合、可演进的协作能力。
- 建立“状态存一处、流水引用它、门禁校验它”的工程约束。

## 2. 模块划分
模板工具（脚手架）集中在 `tools/vibe/`，与业务代码 `src/` 物理隔离：

- `tools/vibe/core`：核心抽象与领域模型（如功能状态常量）。
- `tools/vibe/services`：状态追踪、Git 采集、流水写入、门禁校验等服务。
- `tools/vibe/utils`：路径定位、文件读写、时间等通用能力。
- `tools/vibe/cli.py`：统一命令入口（`vibe` / `python -m tools.vibe.cli`）。
- `src/<your_app>/`：业务代码，由使用者填充，可自由使用自己的 core/services/utils。

> 关注点分离：`tools/vibe/` 不随产品打包、几乎不改动；`src/` 是持续迭代的业务层。
> 运行时在仓库根目录以 `python -m tools.vibe.cli` 调用，或 `pip install -e .` 后用 `vibe`。

## 3. 文档治理模型
- `docs/handoff/feature_list.json`：功能状态唯一真相源（按 feature 维度，累积时态）。
- `docs/handoff/progress.md`：会话流水（按 session 维度，时间时态）。
- `docs/handoff/checklist.md`：收尾门禁（按仓库维度，瞬时时态）。

## 4. 数据流设计
```mermaid
flowchart TD
    userCommand[UserOrAgentCommand] --> vibeCli[VibeCLI]
    vibeCli --> trackerService[FeatureTrackerService]
    trackerService --> featureFile[feature_list_json]
    vibeCli --> gitService[GitClientService]
    vibeCli --> progressWriter[ProgressWriterService]
    gitService --> progressWriter
    trackerService --> progressWriter
    progressWriter --> progressFile[progress_md]
    hookStart[HookSessionStart] --> loadContext[load_context]
    loadContext --> featureFile
    loadContext --> progressFile
    hookStop[HookStop] --> autoSave[auto_save]
    autoSave --> progressWriter
    autoSave --> gateCheck[checklist_gate]
```

## 5. 关键约束
- 每个 `area` 同时最多一个 `in_progress`（由 `FeatureTracker.start` 强制）。
- `passing` 必须包含可审计证据（由 `FeatureTracker.mark_pass` 强制）。
- `progress.md` 只在锚点区块 `<!-- HANDOFF:BEGIN/END -->` 内自动覆盖，会话流水不被改写。
- `checklist.md` 只用于会话末检查，不作为长期状态存储。

## 6. 可扩展点
- 接入 CI：将 `vibe check` 融入流水线（非零退出码即阻断）。
- 接入 MCP：自动聚合外部验证证据写入 `evidence`。
- 扩展状态：在 `src/core/models.py` 增加 `needs_review`、`deferred` 等状态。
