import pytest

from jobhunt.db import connect
from jobhunt.seed_demo import seed


def test_demo_seed_is_separate_and_never_overwrites(tmp_path):
    path = tmp_path / "demo.sqlite3"
    seed(path)
    db = connect(path)
    try:
        assert db.execute("SELECT COUNT(*) FROM applications").fetchone()[0] == 5
        assert db.execute("SELECT COUNT(*) FROM history").fetchone()[0] == 5
    finally:
        db.close()
    with pytest.raises(FileExistsError):
        seed(path)
