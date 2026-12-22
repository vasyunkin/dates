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
        (".empty-state", False),
        (".delete-link", True),
    ],
    ids=["field-label", "save-button", "empty-list", "delete-link"],
)
def test_text_contrast_on_solid_background(page, site_url, selector, saved):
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
                ? card.backgroundColor : text.backgroundColor,
            fontSize: parseFloat(text.fontSize),
            fontWeight: parseInt(text.fontWeight, 10)
        };
    }""")
    ratio = contrast_ratio(style["foreground"], style["background"])
    large_text = style["fontSize"] >= 24 or (
        style["fontSize"] >= 56 / 3 and style["fontWeight"] >= 700
    )
    minimum = 3 if large_text else 4.5

    assert ratio >= minimum, f"Text contrast {ratio:.2f}:1, required {minimum}:1"


def test_date_fields_have_accessible_names(page, site_url):
    page.goto(site_url)

    expect(page.locator("#date_from")).to_have_accessible_name("Начальная дата")
    expect(page.locator("#date_to")).to_have_accessible_name("Конечная дата")


def test_keyboard_focus_is_visible(page, site_url):
    page.goto(site_url)
    field = page.get_by_label("Начальная дата")
    focus_style = """element => {
        const style = getComputedStyle(element);
        return [style.borderColor, style.outline, style.boxShadow];
    }"""
    before = field.evaluate(focus_style)

    page.keyboard.press("Tab")
    expect(field).to_be_focused()

    after = field.evaluate(focus_style)
    assert after != before, "The focused date field has no visible style change"


def test_page_reflows_at_320_pixels(page, site_url):
    page.set_viewport_size({"width": 320, "height": 800})
    page.goto(f"{site_url}?saved[]=2024-01-01,2024-01-31")

    assert page.evaluate(
        "document.documentElement.scrollWidth <= "
        "document.documentElement.clientWidth"
    ), "The page requires horizontal scrolling at 320 CSS pixels"


def test_mobile_buttons_have_sufficient_touch_target_size(page, site_url):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url)

    for name in ("Рассчитать", "Сохранить"):
        button = page.get_by_role("button", name=name)
        box = button.bounding_box()
        assert box is not None, f"The {name} button is not visible"
        assert box["width"] >= 24 and box["height"] >= 24, (
            f"The {name} button is smaller than 24 x 24 CSS pixels"
        )


def test_mobile_delete_link_has_accessible_name(page, site_url):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}?saved[]=2024-01-01,2024-01-31")

    expect(page.locator(".delete-link")).to_have_accessible_name("Удалить")
