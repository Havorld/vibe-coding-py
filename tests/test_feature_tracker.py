"""FeatureTracker 状态流转测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.vibe.services.feature_tracker import FeatureError, FeatureTracker


def test_start_sets_in_progress(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.start("f-001")
    assert feature["status"] == "in_progress"
    # 持久化生效。
    assert tracker.load()["features"][0]["status"] == "in_progress"


def test_start_rejects_second_active_in_same_area(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    tracker.start("f-001")
    # 同 area（alpha）再激活另一条应被拒绝；这里把 f-002 改到 alpha 制造冲突。
    data = tracker.load()
    data["features"][1]["area"] = "alpha"
    tracker.save(data)
    with pytest.raises(FeatureError, match="已存在进行中"):
        tracker.start("f-002")


def test_mark_pass_requires_evidence(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="必须提供非空 evidence"):
        tracker.mark_pass("f-001", "   ")


def test_mark_pass_appends_evidence(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.mark_pass("f-001", "已验证")
    assert feature["status"] == "passing"
    assert feature["evidence"] == ["已验证"]


def test_set_status_rejects_invalid(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="非法状态"):
        tracker.set_status("f-001", "done")


def test_find_missing_feature(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="功能不存在"):
        tracker.start("nope")
