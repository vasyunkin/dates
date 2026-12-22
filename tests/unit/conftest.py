import json
import subprocess

import pytest


@pytest.fixture
def call_storage(php, site_dir):
    def call(expression, *, query=None, timezone="Etc/GMT-7", **arguments):
        payload = json.dumps({"query": query or {}, "args": arguments})
        script = (
            'require $argv[1]; '
            '$input = json_decode(stream_get_contents(STDIN), true, '
            '512, JSON_THROW_ON_ERROR); '
            '$_GET = $input["query"]; '
            '$_SERVER["PHP_SELF"] = "/index.php"; '
            '$args = $input["args"]; '
            f'echo json_encode({expression}, JSON_THROW_ON_ERROR);'
        )
        result = subprocess.run(
            [
                php,
                "-d",
                f"date.timezone={timezone}",
                "-d",
                "display_errors=stderr",
                "-d",
                "error_reporting=-1",
                "-r",
                script,
                str(site_dir / "storage.php"),
            ],
            input=payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )
        assert result.returncode == 0, result.stderr
        assert not result.stderr, result.stderr
        return json.loads(result.stdout)

    return call


@pytest.fixture
def saved_query():
    return {
        "saved": [
            "2024-01-01,2024-01-31",
            "2024-02-28,2024-03-01",
        ]
    }


@pytest.fixture
def saved_records():
    return [
        {"date_from": "2024-01-01", "date_to": "2024-01-31", "diff": 30},
        {"date_from": "2024-02-28", "date_to": "2024-03-01", "diff": 2},
    ]
