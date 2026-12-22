from datetime import datetime, timedelta

import pytest


@pytest.mark.parametrize("query", [{}, {"saved": []}])
def test_get_saved_returns_empty_list_without_records(call_storage, query):
    expected = []

    actual = call_storage("getSaved()", query=query)

    assert actual == expected


def test_get_saved_preserves_order(call_storage, saved_query, saved_records):
    expected = saved_records

    actual = call_storage("getSaved()", query=saved_query)

    assert actual == expected


def test_get_saved_accepts_single_query_value(call_storage, saved_records):
    query = {"saved": "2024-01-01,2024-01-31"}
    expected = [saved_records[0]]

    actual = call_storage("getSaved()", query=query)

    assert actual == expected


@pytest.mark.parametrize(
    "invalid_record",
    [
        "",
        "2024-01-01",
        "2024-01-01,2024-01-31,2024-02-01",
        "2023-02-29,2024-01-31",
        "2024-01-01\x00,2024-01-31",
        ["2024-01-01,2024-01-31"],
    ],
)
def test_get_saved_skips_invalid_records_without_losing_valid_ones(
    call_storage, saved_query, saved_records, invalid_record
):
    saved_query["saved"].insert(1, invalid_record)

    actual = call_storage("getSaved()", query=saved_query)

    assert actual == saved_records


def test_get_saved_trims_whitespace_around_dates(call_storage, saved_records):
    query = {"saved": [" 2024-01-01 , 2024-01-31 "]}
    expected = [saved_records[0]]

    actual = call_storage("getSaved()", query=query)

    assert actual == expected


def test_get_saved_preserves_duplicate_records(call_storage, saved_records):
    query = {"saved": ["2024-01-01,2024-01-31"] * 2}
    expected = [saved_records[0], saved_records[0]]

    actual = call_storage("getSaved()", query=query)

    assert actual == expected


def test_get_saved_recalculates_relative_dates_against_past_date(
    call_storage, server_timezone
):
    before = datetime.now(server_timezone).date()
    target = before - timedelta(days=7)
    query = {"saved": [f"today,{target.isoformat()}"]}

    actual = call_storage("getSaved()", query=query)

    after = datetime.now(server_timezone).date()
    assert len(actual) == 1
    assert actual[0]["date_from"] == "today"
    assert actual[0]["date_to"] == target.isoformat()
    assert actual[0]["diff"] in {
        abs((target - before).days),
        abs((target - after).days),
    }
