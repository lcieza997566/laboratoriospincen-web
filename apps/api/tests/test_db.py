from app.db import make_engine
from app.settings import Settings


def test_default_database_url_works_with_sync_engine(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.chdir(tmp_path)
    settings = Settings(_env_file=None)

    engine = make_engine(settings.database_url)
    try:
        with engine.connect() as connection:
            assert connection.exec_driver_sql("select 1").scalar_one() == 1
    finally:
        engine.dispose()
