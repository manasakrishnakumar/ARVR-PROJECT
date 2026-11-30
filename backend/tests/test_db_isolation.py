from app.core.config import BACKEND_DIR, settings
from app.database.db import engine


def test_tests_never_use_the_real_database():
    real = (BACKEND_DIR / "arvr.db").as_posix()
    assert real not in settings.database_url
    assert real not in str(engine.url)
