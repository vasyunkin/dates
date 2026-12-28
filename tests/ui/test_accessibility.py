import re

import pytest
from playwright.sync_api import expect


def relative_luminance(color):
    channels = [
        float(value) / 255 for value in re.findall(r"\d+(?:\.\d+)?", color)[:3]
    ]
    linear = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]
    return sum(
        value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722))
    )


def contrast_ratio(foreground, background):
    light, dark = sorted(
        (relative_luminance(foreground), relative_luminance(background)),
        reverse=True,
    )
    return (light + 0.05) / (dark + 0.05)


@pytest.mark.parametrize(
    ("selector", "saved"),
    [
        ('label[for="date_from"]', False),
        ('button[name="save"]', False),
        (".card h2", False),
        (".empty-state", False),
        (".delete-link", True),
    ],
    ids=[
        "field-label", "save-button", "saved-heading", "empty-list", "delete-link"
    ],
)
def test_text_is_visible_on_solid_background(page, site_url, selector, saved):
    url = f"{site_url}?saved[]=2024-01-01,2024-01-31" if saved else site_url
    page.goto(url)
    element = page.locator(selector)
    expect(element).to_be_visible()

    style = element.evaluate("""element => {
        const text = getComputedStyle(element);
        const card = getComputedStyle(element.closest('.card'));
        return {
            foreground: text.color,
            background: text.backgroundColor === 'rgba(0, 0, 0, 0)'
                ? card.backgroundColor : text.backgroundColor
        };
    }""")
    ratio = contrast_ratio(style["foreground"], style["background"])

    assert ratio > 1, (
        f"Text and background have no luminance contrast ({ratio:.2f}:1)"
    )


def test_date_fields_have_accessible_names(page, site_url):
    page.goto(site_url)

    expect(page.locator("#date_from")).to_have_accessible_name("Начальная дата")
    expect(page.locator("#date_to")).to_have_accessible_name("Конечная дата")


def test_keyboard_focus_is_visible(page, site_url):
    page.goto(site_url)
    field = page.get_by_label("Начальная дата")
    before = field.evaluate("element => getComputedStyle(element).borderColor")

    page.keyboard.press("Tab")
    expect(field).to_be_focused()

    expect(field).not_to_have_css("border-color", before)
