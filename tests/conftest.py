import shutil
from datetime import timedelta, timezone
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def php():
    executable = shutil.which("php")
    if executable is None:
        pytest.fail("PHP CLI is required and must be available on PATH.")
    return executable


@pytest.fixture(scope="session")
def site_dir():
    path = (
        Path(__file__).resolve().parents[1]
        / "rrrfer"
        / "php"
        / "lessons_example"
        / "diff_dates_finished"
    )
    if not (path / "storage.php").is_file():
        pytest.fail(f"Storage module not found: {path / 'storage.php'}")
    return path


@pytest.fixture(scope="session")
def server_timezone():
    return timezone(timedelta(hours=7))
