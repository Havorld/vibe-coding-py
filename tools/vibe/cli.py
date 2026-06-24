"""vibe 命令统一入口。

提供功能状态流转、门禁检查、流水同步与会话上下文恢复等子命令，
是 Claude Code hooks 与开发者手动操作共用的自动化入口。

用法：
    vibe start <feature_id>
    vibe pass <feature_id> --evidence "验证说明"
    vibe status <feature_id> <status>
    vibe check
    vibe sync
    vibe load-context
    vibe auto-save
    vibe lint
    vibe fmt
    vibe test
"""

from __future__ import annotations

import argparse
import sys

from .core.models import IN_PROGRESS, VALID_STATUSES
from .services import git_client, progress_writer, quality
from .services.feature_tracker import FeatureError, FeatureTracker
from .services.gate_checker import run_checks


def _active_features(tracker: FeatureTracker) -> list[dict]:
    """返回当前所有 in_progress 功能。"""
    data = tracker.load()
    return [f for f in data.get("features", []) if f.get("status") == IN_PROGRESS]


def cmd_start(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    feature = tracker.start(args.feature_id)
    print(f"✅ 已将 {feature['id']} 置为 in_progress：{feature.get('title', '')}")
    return 0


def cmd_pass(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    feature = tracker.mark_pass(args.feature_id, args.evidence)
    print(f"✅ 已将 {feature['id']} 置为 passing，并记录证据。")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    feature = tracker.set_status(args.feature_id, args.status)
    print(f"✅ 已将 {feature['id']} 状态更新为 {feature['status']}。")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    report = run_checks()
    for result in report.results:
        mark = "✅" if result.passed else "❌"
        print(f"{mark} {result.name}：{result.detail}")
    print("—" * 20)
    print("门禁结果：通过 ✅" if report.ok else "门禁结果：未通过 ❌")
    return 0 if report.ok else 1


def cmd_sync(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    git = git_client.summary()
    path = progress_writer.sync_handoff(_active_features(tracker), git)
    print(f"✅ 已同步交接摘要至 {path}")
    return 0


def cmd_load_context(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    try:
        active = _active_features(tracker)
    except FeatureError as exc:
        print(f"⚠️  {exc}")
        return 0
    git = git_client.summary()
    print("=== 会话上下文恢复 ===")
    print(f"分支：{git['branch']}｜最近提交：{git['last_commit']}")
    if active:
        print("进行中的功能：")
        for feature in active:
            print(f"  - {feature['id']}：{feature.get('title', '')}")
    else:
        print("当前无进行中的功能，可执行 vibe start <feature_id> 开始。")
    print("建议：先读 docs/handoff/progress.md，再继续上一步动作。")
    return 0


def cmd_auto_save(args: argparse.Namespace) -> int:
    tracker = FeatureTracker()
    git = git_client.summary()
    progress_writer.sync_handoff(_active_features(tracker), git)
    print("📝 已自动同步交接摘要，开始收尾门禁检查：")
    return cmd_check(args)


def cmd_lint(args: argparse.Namespace) -> int:
    return quality.run_lint()


def cmd_fmt(args: argparse.Namespace) -> int:
    return quality.run_format()


def cmd_test(args: argparse.Namespace) -> int:
    return quality.run_tests()


def build_parser() -> argparse.ArgumentParser:
    """构建命令行解析器。"""
    parser = argparse.ArgumentParser(prog="vibe", description="Agent Vibe Coding 自动化入口")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="将功能置为 in_progress")
    p_start.add_argument("feature_id")
    p_start.set_defaults(func=cmd_start)

    p_pass = sub.add_parser("pass", help="将功能置为 passing 并记录证据")
    p_pass.add_argument("feature_id")
    p_pass.add_argument("--evidence", required=True, help="可审计的验证说明")
    p_pass.set_defaults(func=cmd_pass)

    p_status = sub.add_parser("status", help="设置任意合法状态")
    p_status.add_argument("feature_id")
    p_status.add_argument("status", choices=sorted(VALID_STATUSES))
    p_status.set_defaults(func=cmd_status)

    sub.add_parser("check", help="执行收尾门禁检查").set_defaults(func=cmd_check)
    sub.add_parser("sync", help="将 Git 摘要同步进 progress.md").set_defaults(func=cmd_sync)
    sub.add_parser("load-context", help="输出会话恢复上下文").set_defaults(func=cmd_load_context)
    sub.add_parser("auto-save", help="同步并执行收尾门禁").set_defaults(func=cmd_auto_save)
    sub.add_parser("lint", help="ruff 检查 + 格式化检查（只读）").set_defaults(func=cmd_lint)
    sub.add_parser("fmt", help="ruff 自动修复 + 格式化（就地修改）").set_defaults(func=cmd_fmt)
    sub.add_parser("test", help="运行 pytest").set_defaults(func=cmd_test)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI 主入口，返回进程退出码。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except FeatureError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
