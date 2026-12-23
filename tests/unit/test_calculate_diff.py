from datetime import datetime, timedelta

import pytest


@pytest.mark.parametrize(
    ("date_from", "date_to", "expected"),
    [
        ("2024-01-01", "2024-01-31", 30),
        ("2024-01-31", "2024-01-01", 30),
        ("2024-01-31", "2024-02-01", 1),
        ("2024-02-28", "2024-03-01", 2),
        ("2023-02-28", "2023-03-01", 1),
        ("2024-12-31", "2025-01-01", 1),
        ("2024-01-01", "2025-01-01", 366),
    ],
)
def test_calculate_diff_counts_calendar_days(
    call_storage, date_from, date_to, expected
):
    arguments = {"date_from": date_from, "date_to": date_to}

    actual = call_storage(
        'calculateDiff($args["date_from"], $args["date_to"])',
        **arguments,
    )

    assert actual == expected


@pytest.mark.parametrize(
    ("date_from", "date_to"),
    [("2024-03-09", "2024-03-11"), ("2024-11-02", "2024-11-04")],
)
def test_calculate_diff_ignores_daylight_saving_changes(
    call_storage, date_from, date_to
):
    expected = 2

    actual = call_storage(
        'calculateDiff($args["date_from"], $args["date_to"])',
        timezone="America/New_York",
        date_from=date_from,
        date_to=date_to,
    )

    assert actual == expected


@pytest.mark.parametrize(
    "day_offset", [0, 1, -1], ids=["same-date", "tomorrow", "yesterday"]
)
def test_calculate_diff_with_current_date(
    call_storage, server_timezone, day_offset
):
    today = datetime.now(server_timezone).date()
    target = today + timedelta(days=day_offset)

    actual = call_storage(
        'calculateDiff($args["date_from"], $args["date_to"])',
        date_from=today.isoformat(),
        date_to=target.isoformat(),
    )

    assert actual == abs(day_offset)


def test_calculate_diff_between_today_tokens(call_storage):
    # Arrange
    expected = 0

    # Act
    actual = call_storage('calculateDiff("today", "today")')

    # Assert
    assert actual == expected
