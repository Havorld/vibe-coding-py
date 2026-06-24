# 产品需求文档 (PRD)

## 1. 文档目标
- 说明产品要解决的问题、目标用户与业务价值。
- 作为需求基线，指导 `docs/DESIGN.md` 与 `docs/DECISIONS.md`。

## 2. 产品范围
### 2.1 背景与问题
- 背景：需要一个可复用的 Agent Vibe Coding 项目模板。
- 问题：多人 / 多 Agent 协作时，上下文同步与状态更新成本高，文档易漂移。

### 2.2 目标用户
- 开发者：需要快速创建可持续协作的工程模板。
- Agent：需要稳定、可机读的状态和流程信息。

### 2.3 目标与非目标
- 目标：
  - 提供规范化目录、文档、自动化命令与钩子能力。
  - 保证功能状态、会话流水、收尾门禁三者分离且可审计。
- 非目标：
  - 不在模板阶段实现具体业务功能。
  - 不绑定特定业务领域或 UI 框架。

## 3. 核心能力
### 3.1 能力列表
- 初始化标准项目骨架与分包结构。
- 维护功能状态（`docs/handoff/feature_list.json`）。
- 维护会话流水（`docs/handoff/progress.md`）。
- 执行收尾检查（`docs/handoff/checklist.md`）。
- 自动化上下文恢复与收尾提示（Claude Code hooks + `vibe` CLI）。

### 3.2 用户故事示例
- 作为开发者，我希望执行 `vibe start <feature_id>` 后，目标功能自动进入 `in_progress`。
- 作为接手的 Agent，我希望在会话开始时自动读取当前上下文，避免重复沟通。
- 作为维护者，我希望通过 `vibe check` 快速判断仓库是否可干净收尾。

## 4. 验收标准
- 以下文档必须存在且职责明确：
  - `docs/PRD.md`、`docs/DESIGN.md`、`docs/DECISIONS.md`
  - `docs/handoff/feature_list.json`、`docs/handoff/progress.md`、`docs/handoff/checklist.md`
- CLI 命令可运行并输出可读结果。
- Claude Code hooks 可触发上下文读取与收尾提示。

## 5. 里程碑示例
- M1：模板骨架与文档基线完成。
- M2：CLI 状态流转命令可用。
- M3：Hooks 自动化联动可用。

## 6. 附录
- 术语：
  - Feature：功能条目，长期状态对象。
  - Session：单轮协作记录，时间流水对象。
  - Gate：收尾门禁，瞬时检查对象。
