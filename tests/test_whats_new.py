"""File > What's New. The same window also opens by itself in a new browser
profile; the suite closes that one (BasePage.auto_dismiss_whats_new)."""
import pytest

from kinds import all_kinds

pytestmark = pytest.mark.whats_new


@pytest.mark.case("FT-20")
@pytest.mark.fresh_page("switches off the automatic closing of What's New")
@all_kinds
def test_whats_new(file_menu, site, kind):
    """FT-20: What's New shows this product's name and some news, closes with
    Close, and the unsaved work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    window = file_menu.open_whats_new()
    window.expect_title_contains_whats_new()
    text = window.root.inner_text()
    assert site.product in text, f"Expected {site.product!r} in the title: {text[:100]!r}"
    news = [line for line in text.split("\n") if line.strip() and "What's New" not in line and line != "Close"]
    assert news, f"No news in the window: {text!r}"
    window.close()
    file_menu.expect_unsaved(content)
