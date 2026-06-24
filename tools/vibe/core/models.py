"""功能状态领域模型与常量。

集中定义合法状态集合，供 services 层校验与状态流转复用，
避免在多处硬编码字符串导致漂移。
"""

from __future__ import annotations

# 合法状态集合（与 feature_list.json 的 status_legend 保持一致）。
NOT_STARTED = "not_started"
IN_PROGRESS = "in_progress"
BLOCKED = "blocked"
PASSING = "passing"

VALID_STATUSES: frozenset[str] = frozenset({NOT_STARTED, IN_PROGRESS, BLOCKED, PASSING})


def is_valid_status(status: str) -> bool:
    """判断给定状态是否合法。"""
    return status in VALID_STATUSES
