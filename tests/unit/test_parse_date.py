from datetime import datetime

import pytest


@pytest.mark.parametrize(
    "value",
    ["2000-02-29", "2024-02-29", "2024-01-01"],
)
def test_parse_date_accepts_valid_calendar_dates(call_storage, value):
    expected = value

    actual = call_storage(
        'parseDate($args["value"])?->format("Y-m-d")', value=value
    )

    assert actual == expected


@pytest.mark.parametrize(
    "value",
    [
        "1900-02-29",
        "2023-02-29",
        "2024-04-31",
        "2024-00-01",
        "2024-13-01",
        "2024-01-00",
        "2024-01-32",
        "2024-01-5",
        "2024-1-05",
        "24-01-05",
        "2024/01/05",
        "2024-01-05 15:30",
        " 2024-01-05",
        "2024-01-05 ",
        "2024-01-05\x00",
        "tomorrow",
        "",
        "not-a-date",
    ],
)
def test_parse_date_rejects_invalid_input(call_storage, value):
    expected = None

    actual = call_storage(
        'parseDate($args["value"])?->format("Y-m-d")', value=value
    )

    assert actual is expected


@pytest.mark.parametrize("value", ["today", "TODAY"])
def test_parse_date_resolves_today_in_server_timezone(
    call_storage, server_timezone, value
):
    before = datetime.now(server_timezone).date().isoformat()

    actual = call_storage(
        'parseDate($args["value"])?->format("Y-m-d")', value=value
    )

    after = datetime.now(server_timezone).date().isoformat()
    assert actual in {before, after}
