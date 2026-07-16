import os
import tempfile

# Point the app at an isolated temporary SQLite database *before* importing the
# application package so that ``config.Config`` picks it up at import time and we
# never touch the checked-in ``app.db``.
_db_fd, _db_path = tempfile.mkstemp(suffix=".db")
os.environ["DATABASE_URL"] = "sqlite:///" + _db_path

import pytest

from src import app as flask_app
from src import db


@pytest.fixture(scope="session", autouse=True)
def _cleanup_temp_db():
    yield
    os.close(_db_fd)
    try:
        os.remove(_db_path)
    except OSError:
        pass


@pytest.fixture()
def app():
    flask_app.config.update(TESTING=True)
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def app_context(app):
    """Convenience fixture yielding an active application context."""
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def request_context(app):
    """Active request context so helpers such as ``url_for`` can build URLs."""
    with app.test_request_context():
        yield app
