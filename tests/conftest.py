"""pytest 公共夹具：构造隔离的临时 handoff 仓库。

被测服务均支持 root 入参，故所有测试在 tmp_path 下重建 docs/handoff 结构，
彼此隔离、不触碰真实仓库文件。
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

# 最小可用的功能清单：两条不同 area 的 not_started 功能。
_FEATURE_DATA = {
    "project": "test-project",
    "last_updated": "2026-05-29",
    "rules": {
        "single_active_feature_per_area": True,
        "passing_requires_evidence": True,
    },
    "status_legend": {
        "not_started": "未开始",
        "in_progress": "进行中",
        "blocked": "受阻",
        "passing": "通过",
    },
    "features": [
        {
            "id": "f-001",
            "area": "alpha",
            "title": "功能一",
            "status": "not_started",
            "evidence": [],
        },
        {"id": "f-002", "area": "beta", "title": "功能二", "status": "not_started", "evidence": []},
    ],
}

_PROGRESS_TEXT = (
    "# 进度日志\n\n"
    "<!-- HANDOFF:BEGIN -->\n占位\n<!-- HANDOFF:END -->\n\n"
    "## 会话流水\n手写内容不应被覆盖\n"
)


@pytest.fixture
def handoff_repo(tmp_path: Path) -> Path:
    """在 tmp_path 下建立 docs/handoff 三件套，返回仓库根路径。"""
    handoff = tmp_path / "docs" / "handoff"
    handoff.mkdir(parents=True)
    (handoff / "feature_list.json").write_text(
        json.dumps(_FEATURE_DATA, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (handoff / "progress.md").write_text(_PROGRESS_TEXT, encoding="utf-8")
    (handoff / "checklist.md").write_text("# 门禁清单\n", encoding="utf-8")
    return tmp_path
