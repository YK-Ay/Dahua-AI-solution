"""SQLite 连接生命周期回归。

python 的 `with sqlite3.connect(...) as conn` 只提交事务、不关闭连接。
业务层历史上因此在每次埋点/会话读写后泄漏一个连接，长跑会占住
data/*.sqlite 文件句柄。managed() 必须保证：正常提交、异常回滚、始终关闭。
"""
from __future__ import annotations

import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path

from app.sqlite_util import managed


class ManagedConnectionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "t.sqlite"
        self.lock = threading.RLock()
        self.opened: list[sqlite3.Connection] = []

        def factory() -> sqlite3.Connection:
            conn = sqlite3.connect(str(self.db))
            conn.execute("CREATE TABLE IF NOT EXISTS t(v TEXT)")
            self.opened.append(conn)
            return conn

        self.factory = factory

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _rows(self) -> list[tuple]:
        conn = sqlite3.connect(str(self.db))
        try:
            return conn.execute("SELECT v FROM t").fetchall()
        finally:
            conn.close()

    def test_commits_and_closes(self) -> None:
        with managed(self.lock, self.factory) as conn:
            conn.execute("INSERT INTO t VALUES('ok')")
        self.assertEqual(self._rows(), [("ok",)])
        with self.assertRaises(sqlite3.ProgrammingError):
            self.opened[0].execute("SELECT 1")

    def test_rolls_back_and_closes_on_error(self) -> None:
        with self.assertRaises(RuntimeError):
            with managed(self.lock, self.factory) as conn:
                conn.execute("INSERT INTO t VALUES('bad')")
                raise RuntimeError("boom")
        self.assertEqual(self._rows(), [])
        with self.assertRaises(sqlite3.ProgrammingError):
            self.opened[0].execute("SELECT 1")

    def test_no_connection_leak_across_many_calls(self) -> None:
        for i in range(30):
            with managed(self.lock, self.factory) as conn:
                conn.execute("INSERT INTO t VALUES(?)", (str(i),))
        self.assertEqual(len(self.opened), 30)
        self.assertEqual(len(self._rows()), 30)
        for conn in self.opened:
            with self.assertRaises(sqlite3.ProgrammingError):
                conn.execute("SELECT 1")


if __name__ == "__main__":
    unittest.main()
