import pytest


def test_add_saved_appends_record_without_replacing_existing(
    call_storage, saved_query, saved_records
):
    new_record = {
        "date_from": "2024-06-01",
        "date_to": "2024-06-30",
        "diff": 29,
    }
    expected = saved_records + [new_record]

    actual = call_storage(
        'addSaved($args["date_from"], $args["date_to"])',
        query=saved_query,
        date_from=new_record["date_from"],
        date_to=new_record["date_to"],
    )

    assert actual == expected


@pytest.mark.parametrize(
    ("date_from", "date_to"),
    [
        ("2024-01-01", ""),
        ("2024-1-5", "2024-01-31"),
    ],
)
def test_add_saved_rejects_invalid_dates_without_losing_records(
    call_storage, saved_query, saved_records, date_from, date_to
):
    arguments = {"date_from": date_from, "date_to": date_to}

    actual = call_storage(
        'addSaved($args["date_from"], $args["date_to"])',
        query=saved_query,
        **arguments,
    )

    assert actual == saved_records


def test_add_saved_allows_intentional_duplicates(
    call_storage, saved_query, saved_records
):
    expected = saved_records + [saved_records[0]]

    actual = call_storage(
        'addSaved("2024-01-01", "2024-01-31")', query=saved_query
    )

    assert actual == expected


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        (
            'addSaved(date("Y-m-d"), date("Y-m-d"))',
            [{"date_from": "today", "date_to": "today", "diff": 0}],
        ),
        (
            'addSaved("today", "today")',
            [{"date_from": "today", "date_to": "today", "diff": 0}],
        ),
    ],
)
def test_add_saved_stores_current_dates_as_today(
    call_storage, expression, expected
):
    actual = call_storage(expression)

    assert actual == expected
