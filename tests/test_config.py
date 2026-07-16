from config import Config


def test_track_modifications_disabled():
    assert Config.SQLALCHEMY_TRACK_MODIFICATIONS is False


def test_database_uri_is_configured():
    assert Config.SQLALCHEMY_DATABASE_URI
    assert Config.SQLALCHEMY_DATABASE_URI.startswith("sqlite:///")
