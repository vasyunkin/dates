from urllib.parse import parse_qs, urlsplit


def test_build_url_preserves_records_and_order(call_storage, saved_records):
    records = saved_records + [
        {"date_from": "today", "date_to": "2027-01-01", "diff": 10}
    ]
    expected = [
        "2024-01-01,2024-01-31",
        "2024-02-28,2024-03-01",
        "today,2027-01-01",
    ]

    actual = call_storage('buildUrl($args["records"])', records=records)

    url = urlsplit(actual)
    assert url.path == "/index.php"
    assert parse_qs(url.query) == {"saved[]": expected}


def test_build_url_without_records_removes_saved_parameters(call_storage):
    records = []

    actual = call_storage('buildUrl($args["records"])', records=records)

    url = urlsplit(actual)
    assert url.path == "/index.php"
    assert not url.query
