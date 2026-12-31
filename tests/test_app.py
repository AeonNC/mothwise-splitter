import io
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def upload(text, name="chat.txt"):
    return client.post("/upload/", files={"file": (name, text.encode(), "text/plain")})


def unzip(response):
    archive = zipfile.ZipFile(io.BytesIO(response.content))
    return {n: archive.read(n).decode() for n in archive.namelist()}


def test_day_first_dates():
    out = unzip(upload("03/04/26, a\n25/04/26, b\nmore\n"))
    assert out == {"2026-04.txt": "03/04/26, a\n25/04/26, b\nmore\n"}


def test_month_first_and_four_digit_year():
    assert list(unzip(upload("12/25/2026, a\n"))) == ["2026-12.txt"]


def test_bracketed_timestamp():
    assert list(unzip(upload("[25/04/2026, 10:00:00] a\n"))) == ["2026-04.txt"]


def test_bad_lines_are_kept_not_dropped():
    out = unzip(upload("header\n25/04/26, ok\n31/02/26, bad\n"))
    assert out["skipped_lines.txt"] == "header\n31/02/26, bad\n"


def test_simultaneous_uploads_stay_separate():
    texts = [f"25/04/26, user{i}\n" for i in range(20)]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda t: unzip(upload(t)), texts))
    assert [r["2026-04.txt"] for r in results] == texts


def test_files_are_deleted():
    before = set(Path(tempfile.gettempdir()).glob("monthwise_*"))
    upload("25/04/26, a\n")
    upload("no dates\n")
    assert set(Path(tempfile.gettempdir()).glob("monthwise_*")) == before


def test_rejections(monkeypatch):
    assert upload("25/04/26, a\n", "chat.csv").status_code == 400
    assert upload("no dates\n").status_code == 400
    monkeypatch.setattr(main, "MAX_BYTES", 5)
    assert upload("25/04/26, a\n").status_code == 413
