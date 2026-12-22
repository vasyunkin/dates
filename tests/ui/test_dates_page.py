from datetime import date, datetime, timedelta
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect


def fill_dates(page, date_from, date_to):
    page.get_by_label("Начальная дата").fill(date_from)
    page.get_by_label("Конечная дата").fill(date_to)


def save_dates(page, date_from, date_to):
    fill_dates(page, date_from, date_to)
    page.get_by_role("button", name="Сохранить").click()


def expect_saved_rows(page, records):
    rows = page.locator("tbody tr")
    expect(rows).to_have_count(len(records))
    for index, (date_from, date_to, diff) in enumerate(records):
        expect(rows.nth(index).locator("td:not(:last-child)")).to_have_text(
            [date_from, date_to, f"{diff} дней"]
        )


def test_initial_dates_and_empty_saved_list(page, site_url, server_timezone):
    before = datetime.now(server_timezone).date()

    page.goto(site_url)

    after = datetime.now(server_timezone).date()
    assert page.get_by_label("Начальная дата").input_value() in {
        before.isoformat(),
        after.isoformat(),
    }
    assert page.get_by_label("Конечная дата").input_value() in {
        date(before.year + 1, 1, 1).isoformat(),
        date(after.year + 1, 1, 1).isoformat(),
    }
    expect(page.get_by_text("Нет сохранённых расчётов")).to_be_visible()


@pytest.mark.parametrize(
    ("date_from", "date_to", "days"),
    [
        ("2024-01-01", "2024-01-31", 30),
        ("2024-01-31", "2024-01-01", 30),
        ("2024-01-01", "2024-01-01", 0),
    ],
    ids=["forward", "reverse", "same-date"],
)
def test_calculate_difference(page, site_url, date_from, date_to, days):
    page.goto(site_url)
    fill_dates(page, date_from, date_to)

    page.get_by_role("button", name="Рассчитать").click()

    expect(page.locator(".result span")).to_have_text(f"{days} дней")
    expect(page.get_by_label("Начальная дата")).to_have_value(date_from)
    expect(page.get_by_label("Конечная дата")).to_have_value(date_to)
    expect(page.locator("tbody tr")).to_have_count(0)


def test_saved_calculations_survive_reload(page, site_url):
    page.goto(site_url)
    save_dates(page, "2024-01-01", "2024-01-31")
    save_dates(page, "2024-02-28", "2024-03-01")
    expected = [
        ("2024-01-01", "2024-01-31", 30),
        ("2024-02-28", "2024-03-01", 2),
    ]
    expect_saved_rows(page, expected)

    page.reload()

    expect_saved_rows(page, expected)
    assert parse_qs(urlsplit(page.url).query) == {
        "saved[]": ["2024-01-01,2024-01-31", "2024-02-28,2024-03-01"]
    }


def test_saved_url_can_be_opened_in_another_browser_context(
    page, browser, site_url
):
    page.goto(site_url)
    save_dates(page, "2024-01-01", "2024-01-31")
    shared_url = page.url

    with browser.new_context() as context:
        other_page = context.new_page()
        other_page.goto(shared_url)

        expect_saved_rows(other_page, [("2024-01-01", "2024-01-31", 30)])


def test_delete_saved_calculation(page, site_url):
    page.goto(site_url)
    save_dates(page, "2024-01-01", "2024-01-31")
    save_dates(page, "2024-02-28", "2024-03-01")

    page.locator("tbody tr").first.get_by_role("link").click()

    expect_saved_rows(page, [("2024-02-28", "2024-03-01", 2)])

    page.locator("tbody tr").first.get_by_role("link").click()

    expect(page.get_by_text("Нет сохранённых расчётов")).to_be_visible()
    expect(page.locator("tbody tr")).to_have_count(0)


def test_calculation_with_empty_date(page, site_url):
    page.goto(site_url)
    fill_dates(page, "2024-01-01", "2024-01-31")
    page.get_by_role("button", name="Рассчитать").click()
    expect(page.locator(".result span")).to_have_text("30 дней")

    page.get_by_label("Конечная дата").fill("")
    page.get_by_role("button", name="Рассчитать").click()

    expect(page.locator(".result")).to_have_count(0)


def test_saving_with_empty_date_preserves_existing_records(page, site_url):
    page.goto(site_url)
    save_dates(page, "2024-01-01", "2024-01-31")

    save_dates(page, "2024-02-01", "")

    expect_saved_rows(page, [("2024-01-01", "2024-01-31", 30)])


def test_save_current_date_as_today(page, site_url, server_timezone):
    today = datetime.now(server_timezone).date()
    past = (today - timedelta(days=1)).isoformat()
    page.goto(site_url)

    save_dates(page, today.isoformat(), past)

    expect_saved_rows(page, [("today", past, 1)])
    assert parse_qs(urlsplit(page.url).query) == {"saved[]": [f"today,{past}"]}


def test_calculate_with_keyboard(page, site_url):
    page.goto(site_url)
    fill_dates(page, "2024-01-01", "2024-01-31")

    page.get_by_role("button", name="Рассчитать").focus()
    page.keyboard.press("Enter")

    expect(page.locator(".result span")).to_have_text("30 дней")


def test_save_and_delete_in_mobile_viewport(page, site_url):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url)

    save_dates(page, "2024-01-01", "2024-01-31")

    expect_saved_rows(page, [("2024-01-01", "2024-01-31", 30)])
    expect(page.get_by_text("ОТ", exact=True)).to_be_visible()
    expect(page.get_by_text("ДО", exact=True)).to_be_visible()

    page.locator("tbody tr").first.get_by_role("link").click()

    expect(page.get_by_text("Нет сохранённых расчётов")).to_be_visible()
