"""File > About."""
import re

import pytest

from kinds import all_kinds

pytestmark = pytest.mark.about


@pytest.mark.case("FT-21")
@pytest.mark.case("FT-51")
@all_kinds
def test_about(file_menu, site, kind):
    """FT-21, FT-51: About shows the product and its version. Privacy Policy
    opens VEX's page in a new tab, Acknowledgements the license list. The
    unsaved work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    about = file_menu.open_about()
    about.expect_links_present()
    text = about.root.inner_text()
    assert site.product in text and re.search(r"\d+\.\d+\.\d+", text), f"No product and version: {text!r}"

    with file_menu.page.context.expect_page() as info:
        about.privacy_policy_link.click()
    tab = info.value
    tab.wait_for_load_state("commit")
    address = tab.url
    tab.close()
    assert "vexrobotics.com" in address and "privacy-policy" in address, address

    licenses = about.open_credits_panel()
    licenses.expect_scrollable()
    licenses.close_by_clicking_outside()
    file_menu.close_everything()
    file_menu.expect_unsaved(content)
