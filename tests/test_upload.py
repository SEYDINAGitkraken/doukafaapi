import pytest

from src import upload


class _FakeFile:
    def __init__(self, filename):
        self.filename = filename
        self.saved_to = None

    def save(self, path):
        self.saved_to = path


@pytest.mark.parametrize(
    "filename,expected",
    [
        ("photo.png", True),
        ("photo.PNG", True),
        ("document.pdf", True),
        ("image.jpeg", True),
        ("image.jpg", True),
        ("animation.gif", True),
        ("notes.txt", True),
        ("archive.zip", False),
        ("script.py", False),
        ("noextension", False),
        ("", False),
    ],
)
def test_allowed_file(filename, expected):
    assert upload.allowed_file(filename) is expected


def test_upload_file_empty_filename_returns_false():
    assert upload.upload_file(_FakeFile(""), "users") is False


def test_upload_file_disallowed_extension_returns_none():
    # Disallowed extensions never reach ``file.save`` and fall through to ``None``.
    fake = _FakeFile("malware.exe")
    assert upload.upload_file(fake, "users") is None
    assert fake.saved_to is None


def test_allowed_extensions_constant():
    assert upload.ALLOWED_EXTENSIONS == {"txt", "pdf", "png", "jpg", "jpeg", "gif"}
