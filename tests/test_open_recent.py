"""File > Open Recent. The list and the files are real (pages/browser_files.py)."""
import pytest

from kinds import all_kinds

pytestmark = pytest.mark.open_recent


@pytest.mark.case("FT-16d")
@all_kinds
def test_empty_list(file_menu, kind):
    """FT-16d: with nothing saved or opened yet the list says "No Recent
    Projects", and clicking that does nothing."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.open_recent_menu()
    assert file_menu.recent_menu.inner_text().strip() == "No Recent Projects"
    file_menu.recent_menu.get_by_text("No Recent Projects", exact=True).click()
    file_menu.page.wait_for_timeout(500)
    file_menu.close_menu()
    file_menu.expect_open_windows(0)
    file_menu.expect_unsaved(content)


@pytest.mark.case("FT-47")
@all_kinds
def test_list_order(file_menu, site, kind):
    """FT-47: Save, Save As and Open put the file on top of the list, with its
    extension. Examples are not added."""
    file_menu.start(kind)
    file_menu.edit()
    saved = file_menu.save("Saved")
    saved_as = file_menu.save_as("Saved As")
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    expected = [name + site.extensions[kind], saved_as, saved]
    assert file_menu.recent_projects() == expected
    file_menu.expect_example_opened(file_menu.open_examples().choose_project())
    assert file_menu.recent_projects() == expected, "Opening an example changed the list"


@pytest.mark.case("FT-16f")
@pytest.mark.case("FT-16e")
@all_kinds
def test_list_keeps_newest_five(file_menu, kind):
    """FT-16f, FT-16e: after six files only the newest five are listed, also
    in a new project."""
    file_menu.start(kind)
    file_menu.edit()
    files = [file_menu.save_as(f"Project {i}") for i in range(1, 7)]
    newest = files[:0:-1]
    assert file_menu.recent_projects() == newest
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    assert file_menu.recent_projects() == newest


def _two_projects(file_menu, kind):
    """A saved "Wanted" project in the list, and another new project open."""
    file_menu.start(kind)
    wanted = file_menu.edit()
    file = file_menu.save("Wanted")
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    return file, wanted


@pytest.mark.case("FT-16")
@all_kinds
def test_saved_then_recent_is_direct(file_menu, kind):
    """FT-16: saved project > Open Recent > file: opens at once, without a
    question and without the open window."""
    file, wanted = _two_projects(file_menu, kind)
    file_menu.edit()
    file_menu.edit()
    file_menu.save("Current")
    file_menu.choose_recent(file)
    file_menu.expect_opened("Wanted", wanted, kind)
    file_menu.expect_open_windows(0)


@pytest.mark.case("FT-16b")
@all_kinds
def test_unsaved_recent_save(file_menu, kind):
    """FT-16b: unsaved project > Open Recent > Save: it is saved, then the file opens."""
    file, wanted = _two_projects(file_menu, kind)
    file_menu.edit()
    content = file_menu.edit()
    mine = file_menu.file_name("Mine")
    file_menu.files.next_save(mine)
    file_menu.choose_recent(file)
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_opened("Wanted", wanted, kind)
    file_menu.expect_file(mine, content)


@pytest.mark.case("FT-16c")
@all_kinds
def test_unsaved_recent_discard(file_menu, kind):
    """FT-16c: unsaved project > Open Recent > Discard: the file opens, nothing is saved."""
    file, wanted = _two_projects(file_menu, kind)
    file_menu.edit()
    file_menu.edit()
    file_menu.choose_recent(file)
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.expect_opened("Wanted", wanted, kind)
    file_menu.expect_save_windows(1)        # only "Wanted" itself
    assert file_menu.files.names() == [file]


@pytest.mark.case("FT-48")
@all_kinds
def test_recent_file_was_deleted(file_menu, kind):
    """FT-48: a listed file that was deleted shows "could not be found", the
    current project stays, and the file leaves the list."""
    file, _ = _two_projects(file_menu, kind)
    file_menu.edit()
    content = file_menu.edit()
    other = file_menu.save("Current")
    file_menu.files.delete(file)
    file_menu.choose_recent(file)
    file_menu.expect_message(file_menu.NOT_FOUND)
    file_menu.close_message()
    file_menu.expect_saved_as("Current")
    file_menu.expect_content(content)
    assert file_menu.recent_projects() == [other]
