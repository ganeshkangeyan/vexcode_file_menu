"""File > Save As."""
import pytest

from kinds import all_kinds
from pages.browser_files import CANCEL

pytestmark = pytest.mark.save_as


@pytest.mark.case("FT-07")
@all_kinds
def test_save_as_new_name(file_menu, kind):
    """FT-07: Save As writes the project under a new name and the name on
    screen changes; the first file stays."""
    file_menu.start(kind)
    content = file_menu.edit()
    first = file_menu.save_as("First Name")
    second = file_menu.save_as("Second Name")
    file_menu.expect_save_windows(2)
    file_menu.expect_file(first, content)
    file_menu.expect_file(second, content)


@pytest.mark.case("FT-26")
@all_kinds
def test_changes_go_to_the_new_file(file_menu, kind):
    """FT-26: after Save As, changes go into the new file only."""
    file_menu.start(kind)
    old = file_menu.edit()
    first = file_menu.save("Version 1")
    second = file_menu.save_as("Version 2")
    new = file_menu.edit()
    file_menu.write_now()
    file_menu.expect_file(second, new)
    file_menu.expect_file(first, old, why="Save As still changes the old file")


@pytest.mark.case("FT-27")
@all_kinds
def test_cancel_save_as(file_menu, kind):
    """FT-27: cancelling Save As changes nothing: same name, and changes
    still go into the same file."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Still Me")
    file_menu.files.next_save(CANCEL)
    file_menu.choose("Save As")
    file_menu.expect_save_windows(2)
    file_menu.expect_saved_as("Still Me")
    content = file_menu.edit()
    file_menu.write_now()
    file_menu.expect_file(file, content)
    file_menu.expect_save_windows(2)
