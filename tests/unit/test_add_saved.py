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


def test_add_saved_rejects_empty_date_without_losing_records(
    call_storage, saved_query, saved_records
):
    actual = call_storage(
        'addSaved("2024-01-01", "")',
        query=saved_query,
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


def test_add_saved_stores_current_dates_as_today(call_storage):
    expected = [{"date_from": "today", "date_to": "today", "diff": 0}]

    actual = call_storage('addSaved(date("Y-m-d"), date("Y-m-d"))')

    assert actual == expected
