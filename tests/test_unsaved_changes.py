"""The "Your project was never saved. Save now?" question on File > New."""
import pytest

from kinds import all_kinds, change
from pages.browser_files import CANCEL

pytestmark = pytest.mark.unsaved_changes


@pytest.mark.parametrize("start, to", [
    change("python", "python", "FT-02a"), change("python", "cpp", "FT-02b"),
    change("cpp", "cpp", "FT-02c"), change("cpp", "python", "FT-02d"),
    change("blocks", "blocks", "FT-02f"), change("python", "blocks", "FT-02g"), change("cpp", "blocks", "FT-02h"),
    change("blocks", "python", "FT-38"), change("blocks", "cpp", "FT-38"),
])
def test_new_discard(file_menu, start, to):
    """FT-02: unsaved project > New > Discard: a new project starts and
    nothing was saved."""
    file_menu.start(start)
    file_menu.edit()
    file_menu.new_project(to)
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.answer_new_project(to)
    file_menu.expect_save_windows(0)
    assert file_menu.files.names() == [], "Discard saved a file"
    assert file_menu.recent_projects() == [], "The discarded project is in Open Recent"


@pytest.mark.parametrize("start, to", [
    change("python", "cpp", "FT-03a"), change("cpp", "python", "FT-03b"),
    change("python", "python", "FT-03c"), change("cpp", "cpp", "FT-03d"),
    change("blocks", "blocks", "FT-03e"), change("python", "blocks", "FT-03f"), change("cpp", "blocks", "FT-03g"),
    change("blocks", "python", "FT-38"), change("blocks", "cpp", "FT-38"),
])
def test_new_save(file_menu, start, to):
    """FT-03: unsaved project > New > Save: the project is saved with its
    changes and a new project starts."""
    file_menu.start(start)
    content = file_menu.edit()
    file = file_menu.file_name("Saved First")
    file_menu.files.next_save(file)
    file_menu.new_project(to)
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.answer_new_project(to)
    file_menu.expect_save_windows(1)
    file_menu.expect_file(file, content)


@pytest.mark.requires("language_dialog")
@pytest.mark.case("FT-02e")
@all_kinds
def test_new_discard_cancel_language_keeps_project(file_menu, kind):
    """FT-02e: unsaved project > New Text Project > Discard > Cancel in the
    language window: the old work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.new_project("python")
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.language_window.expect_visible()
    file_menu.language_window.cancel()
    file_menu.expect_unsaved(content)


@pytest.mark.case("FT-35")
@all_kinds
def test_click_outside_question_keeps_project(file_menu, kind):
    """FT-35: a click outside "Save now?" closes it; the work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.new_project(kind)
    file_menu.prompt.expect_visible()
    file_menu.page.mouse.click(30, 850)
    file_menu.expect_unsaved(content)
    file_menu.expect_save_windows(0)


@pytest.mark.case("FT-36")
@all_kinds
def test_new_save_then_cancel_save_window(file_menu, kind):
    """FT-36: New > Save > cancel the save window: no new project, the work
    is still there and still unsaved."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.files.next_save(CANCEL)
    file_menu.new_project(kind)
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_save_windows(1)
    file_menu.expect_unsaved(content)


@pytest.mark.requires("language_dialog")
@pytest.mark.case("FT-37")
@all_kinds
def test_new_save_then_cancel_language(file_menu, kind):
    """FT-37: New Text Project > Save > Cancel in the language window: the
    project is saved and stays open."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.file_name("Saved Then Cancelled")
    file_menu.files.next_save(file)
    file_menu.new_project("python")
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.language_window.expect_visible()
    file_menu.language_window.cancel()
    file_menu.expect_saved_as("Saved Then Cancelled")
    file_menu.expect_content(content)
    file_menu.expect_file(file, content)
