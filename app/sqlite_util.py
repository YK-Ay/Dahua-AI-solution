"""SQLite 连接生命周期管理。

Python 的 sqlite3.Connection 作为 context manager 只负责 commit / rollback，
**不会关闭连接**。本项目每次操作都通过 *_conn() 新建连接，若不显式 close，
长跑的服务会持续泄漏文件句柄；在 Windows 上还会让 data/*.sqlite 一直被占用，
容易出现 database is locked、或备份/删除文件时失败。

统一用 managed() 取代 `with _lock, _conn() as conn:`，语义保持一致，只多一步关闭。
"""
from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from typing import Callable, Iterator


@contextmanager
def managed(
    lock: "threading.RLock",
    factory: Callable[[], sqlite3.Connection],
) -> Iterator[sqlite3.Connection]:
    """在锁内新建连接，正常退出提交、异常回滚，无论如何都关闭连接。"""
    with lock:
        conn = factory()
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()
