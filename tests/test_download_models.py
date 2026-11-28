import os
import stat
from pathlib import Path

from download_models import download_file


def test_downloaded_release_model_is_readable_by_container_user(monkeypatch, tmp_path):
    def fake_download(url, filename):
        Path(filename).write_bytes(b"sample model bytes")

    monkeypatch.setattr("download_models.urllib.request.urlretrieve", fake_download)
    destination = tmp_path / "model.onnx"
    assert download_file("https://example.test/model.onnx", str(destination))
    assert destination.read_bytes() == b"sample model bytes"
    if os.name == "posix":
        assert stat.S_IMODE(destination.stat().st_mode) == 0o644
