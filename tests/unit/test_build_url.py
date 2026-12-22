from urllib.parse import parse_qs, urlsplit


def test_build_url_preserves_records_and_order(call_storage, saved_records):
    expected = ["2024-01-01,2024-01-31", "2024-02-28,2024-03-01"]

    actual = call_storage('buildUrl($args["records"])', records=saved_records)

    url = urlsplit(actual)
    assert url.path == "/index.php"
    assert parse_qs(url.query) == {"saved[]": expected}


def test_build_url_without_records_removes_saved_parameters(call_storage):
    records = []

    actual = call_storage('buildUrl($args["records"])', records=records)

    url = urlsplit(actual)
    assert url.path == "/index.php"
    assert not url.query


def test_build_url_encodes_reserved_characters(call_storage):
    records = [{"date_from": "a&extra=1#fragment", "date_to": "b+c d"}]

    actual = call_storage('buildUrl($args["records"])', records=records)

    url = urlsplit(actual)
    assert parse_qs(url.query) == {"saved[]": ["a&extra=1#fragment,b+c d"]}
    assert not url.fragment


def test_build_url_preserves_today_token(call_storage):
    records = [{"date_from": "today", "date_to": "2027-01-01", "diff": 10}]

    actual = call_storage('buildUrl($args["records"])', records=records)

    assert parse_qs(urlsplit(actual).query) == {
        "saved[]": ["today,2027-01-01"]
    }
