"""收尾门禁校验服务：对仓库做瞬时一致性检查。

落地"门禁校验它"原则：核对结构完整性与状态约束，输出可读检查项与退出码，
可直接用于会话收尾或 CI。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ..core.models import IN_PROGRESS, PASSING
from ..utils import io, paths


@dataclass
class CheckResult:
    """单项检查结果。"""

    name: str
    passed: bool
    detail: str = ""


@dataclass
class GateReport:
    """门禁汇总报告。"""

    results: list[CheckResult] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """是否全部通过。"""
        return all(r.passed for r in self.results)

    def add(self, name: str, passed: bool, detail: str = "") -> None:
        self.results.append(CheckResult(name, passed, detail))


def run_checks(root: Path | None = None) -> GateReport:
    """执行全部门禁检查并返回报告。"""
    root = root or paths.repo_root()
    report = GateReport()

    # 1. 结构完整性：三类 handoff 文档必须存在。
    required = {
        "feature_list.json": paths.feature_list_path(root),
        "progress.md": paths.progress_path(root),
        "checklist.md": paths.checklist_path(root),
    }
    for name, path in required.items():
        report.add(f"文档存在：{name}", path.exists(), str(path))

    feature_file = required["feature_list.json"]
    if not feature_file.exists():
        return report

    data = io.read_json(feature_file)
    features = data.get("features", [])

    # 2. 同区域单活跃：每个 area 最多一个 in_progress。
    active_by_area: dict[str, list[str]] = {}
    for feature in features:
        if feature.get("status") == IN_PROGRESS:
            active_by_area.setdefault(feature.get("area", ""), []).append(feature["id"])
    overflow = {area: ids for area, ids in active_by_area.items() if len(ids) > 1}
    report.add(
        "同区域单活跃约束",
        not overflow,
        f"冲突区域：{overflow}" if overflow else "无冲突",
    )

    # 3. passing 必须带证据。
    missing_evidence = [
        f["id"] for f in features if f.get("status") == PASSING and not f.get("evidence")
    ]
    report.add(
        "passing 均附带证据",
        not missing_evidence,
        f"缺证据：{missing_evidence}" if missing_evidence else "全部合规",
    )

    # 4. last_updated 不应保留占位符。
    last_updated = data.get("last_updated", "")
    report.add(
        "last_updated 已填写",
        last_updated not in ("", "YYYY-MM-DD"),
        f"当前值：{last_updated}",
    )

    return report
