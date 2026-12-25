"""File > New Blocks Project / New Text Project, without the "Save now?" question
(for that see test_unsaved_changes.py)."""
import re

import pytest
from playwright.sync_api import expect

from kinds import all_kinds, arm_kinds, change, kind_param

pytestmark = pytest.mark.new_project


@pytest.mark.case("FT-52")
@all_kinds
def test_new_project_starts_empty(file_menu, site, kind):
    """FT-52: a new project has the default name, isn't saved and holds only
    the start code / the one "when started" block."""
    file_menu.start(kind)
    if kind == "blocks":
        expect(file_menu.blocks_toolbox).to_be_visible()
        expect(file_menu.edit_menu_button).to_be_hidden()
        assert len(file_menu.content()) == 1
    else:
        expect(file_menu.edit_menu_button).to_be_visible()
        expect(file_menu.page.get_by_text("Errors")).to_be_visible()
        assert site.text_markers[kind] in file_menu.content()


@pytest.mark.case("FT-53")
@pytest.mark.requires("language_dialog")
@all_kinds
def test_language_window(file_menu, site, kind):
    """FT-53: File > New Text Project offers this product's languages and
    Cancel. Cancel on an untouched project changes nothing."""
    file_menu.start(kind)
    before = file_menu.content()
    file_menu.new_project("python")
    window = file_menu.language_window
    window.expect_visible()
    expect(window.python_card).to_be_visible()
    if site.supports("cpp"):
        expect(window.cpp_card).to_be_visible()
    window.cancel()
    file_menu.expect_unsaved(before)


@pytest.mark.case("FT-04")
@pytest.mark.requires("language_dialog")
@all_kinds
def test_saved_new_cancel_keeps_project(file_menu, kind):
    """FT-04: saved project > New Text Project > Cancel: the saved project stays."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.save("Kept Project")
    file_menu.new_project("python")
    file_menu.language_window.expect_visible()
    file_menu.language_window.cancel()
    file_menu.expect_saved_as("Kept Project")
    file_menu.expect_content(content)


@pytest.mark.case("FT-04b")
@all_kinds
def test_saved_new_has_no_question(file_menu, kind):
    """FT-04b: saved project > New: no "Save now?", a new project starts and
    the saved file is unchanged."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.save("Finished Project")
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)       # fails if "Save now?" is in the way
    file_menu.expect_save_windows(1)
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-25")
@all_kinds
def test_new_project_leaves_old_file_alone(file_menu, kind):
    """FT-25: working in a new project doesn't change the project saved before."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.save("Old Project")
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    file_menu.edit()
    file_menu.edit()
    file_menu.page.wait_for_timeout(7000)    # longer than automatic saving takes
    file_menu.expect_file(file, content, why="The new project was written into the old file")


@pytest.mark.case("FT-58")
@pytest.mark.parametrize("kind", [
    kind_param("blocks", pytest.mark.known_bug("The new project is labelled 'Saved' about a second after New")),
    kind_param("python"), kind_param("cpp")])
def test_new_right_after_a_change_is_not_saved(file_menu, kind):
    """FT-58: saved project, one more change, New at once: the new project
    says "Not Saving" and stays that way."""
    file_menu.start(kind)
    file_menu.edit()
    file_menu.save("Before")
    file_menu.edit()
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    file_menu.page.wait_for_timeout(2500)
    file_menu.expect_new_project(kind)


@pytest.mark.case("FT-28")
@all_kinds
@pytest.mark.parametrize("then", ["new", "open"])
def test_undo_does_not_bring_back_old_project(file_menu, kind, then):
    """FT-28: Ctrl+Z after New / Open must not bring back the project before it."""
    file_menu.start(kind)
    file_menu.edit()
    file_menu.save("Before")
    if then == "new":
        file_menu.new_project(kind)
        file_menu.answer_new_project(kind)
        expected = file_menu.content()
    else:
        name, expected = file_menu.have_file(kind)
        file_menu.choose("Open")
        file_menu.expect_opened(name, expected, kind)
    file_menu.focus_project()
    for _ in range(5):
        file_menu.page.keyboard.press("Control+z")
    file_menu.page.wait_for_timeout(500)
    file_menu.expect_content(expected, "Undo changed the project that was just opened")


@pytest.mark.parametrize("start, to", [
    change("python", "cpp", "FT-39"), change("cpp", "python", "FT-39"),
    change("blocks", "python", "FT-39"), change("python", "blocks", "FT-39"),
])
def test_file_type_follows_project_type(file_menu, site, start, to):
    """FT-39: after changing the project type, the save window offers the new
    type's file extension."""
    file_menu.start(start)
    file_menu.edit()
    file_menu.save("First Type")
    file_menu.new_project(to)
    file_menu.answer_new_project(to)
    file_menu.edit()
    file_menu.save("Second Type")
    offered = file_menu.files.save_windows()
    assert offered[0].endswith(site.extensions[start]) and offered[1].endswith(site.extensions[to]), offered
    file_menu.expect_file("Second Type" + site.extensions[to], file_menu.content())


@pytest.mark.case("FT-22")
@pytest.mark.requires("arm")
@arm_kinds
def test_exp_arm_project(file_menu, site, kind):
    """FT-22: EXP > New > 6-Axis Arm starts an arm project with its own file
    type. In a text project C++ has no arm choice."""
    file_menu.start(kind)
    if kind == "python":
        file_menu.new_project("cpp")
        file_menu.language_window.pick("cpp")
        arm = file_menu.window_button("6-Axis Arm")
        expect(arm).to_have_class(re.compile(r"\bdisabled\b"))     # greyed out by style only
        arm.click(force=True)            # force: VEXcode lets clicks fall through this button
        file_menu.page.wait_for_timeout(500)
        expect(arm).to_be_visible()                                 # nothing happened
        file_menu.window_button("Cancel").click()
        file_menu.expect_no_window()
    file_menu.new_project(kind)
    if kind == "python":
        file_menu.language_window.pick(kind)
    file_menu.window_button("6-Axis Arm").click()
    file_menu.expect_no_window()
    expect(file_menu.page.get_by_text("6-Axis Arm", exact=True).first).to_be_visible(timeout=10000)
    file_menu.files.next_save("Arm" + site.arm_extensions[kind])
    file_menu.choose("Save")
    file_menu.expect_saved_as("Arm")
    assert file_menu.files.save_windows()[-1].endswith(site.arm_extensions[kind])
