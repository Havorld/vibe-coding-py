"""gate_checker 门禁检查测试。"""

from __future__ import annotations

from pathlib import Path

from tools.vibe.services.feature_tracker import FeatureTracker
from tools.vibe.services.gate_checker import run_checks


def _result(report, name_fragment: str):
    """按名称片段取检查项。"""
    return next(r for r in report.results if name_fragment in r.name)


def test_clean_repo_passes(handoff_repo: Path) -> None:
    assert run_checks(root=handoff_repo).ok


def test_missing_structure_fails(tmp_path: Path) -> None:
    # 没有 docs/handoff 的空目录应判失败。
    report = run_checks(root=tmp_path)
    assert not report.ok


def test_single_active_conflict(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    data = tracker.load()
    data["features"][0]["status"] = "in_progress"
    data["features"][1]["area"] = "alpha"
    data["features"][1]["status"] = "in_progress"
    tracker.save(data)
    assert not _result(run_checks(root=handoff_repo), "单活跃").passed


def test_passing_without_evidence_fails(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    data = tracker.load()
    data["features"][0]["status"] = "passing"  # evidence 为空
    tracker.save(data)
    assert not _result(run_checks(root=handoff_repo), "证据").passed


def test_placeholder_last_updated_fails(handoff_repo: Path) -> None:
    fl = handoff_repo / "docs" / "handoff" / "feature_list.json"
    text = fl.read_text(encoding="utf-8").replace("2026-05-29", "YYYY-MM-DD")
    fl.write_text(text, encoding="utf-8")
    assert not _result(run_checks(root=handoff_repo), "last_updated").passed
