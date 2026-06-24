"""CLI 端到端测试：通过 main([...]) 验证退出码与状态变更。"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.vibe.cli import main


@pytest.fixture(autouse=True)
def _chdir(handoff_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """让 CLI 默认的 repo_root() 定位到临时仓库。"""
    monkeypatch.chdir(handoff_repo)


def test_start_then_pass_flow() -> None:
    assert main(["start", "f-001"]) == 0
    assert main(["pass", "f-001", "--evidence", "已验证"]) == 0


def test_check_passes_on_clean_repo() -> None:
    assert main(["check"]) == 0


def test_pass_missing_evidence_returns_error() -> None:
    # 缺 --evidence 触发 argparse 错误（SystemExit），而非 0。
    with pytest.raises(SystemExit):
        main(["pass", "f-001"])


def test_unknown_feature_returns_nonzero(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["start", "nope"]) == 1
    assert "功能不存在" in capsys.readouterr().err
