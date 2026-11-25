"""自动修正审计记录回归。

graph.update_state() 写入不在 AgentState schema 里的字段时，LangGraph 会
静默丢弃，导致「AI 自动修正留痕」功能失效。这里锁住 schema 声明与序列化出口。
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent import service as S  # noqa: E402
from agent.state import AgentState  # noqa: E402


class AutoFixAuditTest(unittest.TestCase):
    def test_schema_declares_auto_fix_log(self) -> None:
        self.assertIn("auto_fix_log", AgentState.__annotations__)

    def test_serialize_exposes_audit_record(self) -> None:
        log = {"type": "storage_nvr_capacity", "message": "NVR 2 -> 4 台"}
        data = S.serialize({"auto_fix_log": log, "outputs": {}}, "t-audit")
        self.assertEqual(data.get("auto_fix_log"), log)


if __name__ == "__main__":
    unittest.main()
