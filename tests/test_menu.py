"""The File menu itself."""
import pytest

from kinds import all_kinds

pytestmark = pytest.mark.menu


@pytest.mark.case("FT-01")
@all_kinds
def test_file_menu_items(file_menu, site, kind):
    """FT-01: the File menu shows this product's items, in order."""
    file_menu.start(kind)
    assert file_menu.menu_labels() == list(site.menu_items)
    file_menu.close_menu()
