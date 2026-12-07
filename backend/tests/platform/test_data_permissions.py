"""Private data directory and database file permissions."""
from __future__ import annotations

import os
import stat

from core.store import Store


def test_data_directory_and_database_are_private(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(tmp_path / "data"))
    previous = os.umask(0o022)
    try:
        store = Store()
    finally:
        os.umask(previous)

    root_mode = stat.S_IMODE(store.root.stat().st_mode)
    db_mode = stat.S_IMODE(store.db_path.stat().st_mode)
    assert root_mode & 0o077 == 0, oct(root_mode)
    assert db_mode & 0o077 == 0, oct(db_mode)


def test_existing_directory_is_tightened(tmp_path, monkeypatch) -> None:
    root = tmp_path / "data"
    root.mkdir(mode=0o755)
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(root))
    store = Store()
    assert stat.S_IMODE(store.root.stat().st_mode) & 0o077 == 0
