#!/usr/bin/env bash
# PostToolUse 钩子：对刚被 Write/Edit/MultiEdit 写入的 .py 文件执行 ruff check --fix + ruff format。
# 执行顺序与 .pre-commit-config.yaml 保持一致，避免"保存"与"提交"两次产生 diff。
#
# 设计原则：
# - 仅处理 .py 文件，其它文件直接跳过。
# - 工具未安装或执行失败都不阻断编辑流程（始终 exit 0）。
# - 从 stdin 的 JSON（tool_input.file_path）解析目标文件。

input="$(cat)"

# 解析被编辑的文件路径（依赖 python，标准库即可）。
file="$(printf '%s' "$input" | python3 -c \
  "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('file_path', ''))" \
  2>/dev/null)"

# 非 .py 或文件不存在则跳过。
case "$file" in
  *.py) ;;
  *) exit 0 ;;
esac
[ -f "$file" ] || exit 0

# 先自动修复 lint 可修项，再格式化；缺工具时静默跳过。
if command -v ruff >/dev/null 2>&1; then
  ruff check --fix -q "$file" >/dev/null 2>&1
  ruff format -q "$file" >/dev/null 2>&1
fi

exit 0
