"""File > Save, and the automatic saving after it."""
import pytest

from kinds import all_kinds, text_kinds
from pages.base_page import wait_until
from pages.browser_files import CANCEL

pytestmark = pytest.mark.save

# VEXcode writes changes by itself: text projects about 5 s after the change,
# Blocks projects about 55 s after the last write (measured 2026-12-24).
AUTO_SAVE = {"python": 15, "cpp": 15, "blocks": 80}


@pytest.mark.case("FT-05")
@all_kinds
def test_save_new_project(file_menu, site, kind):
    """FT-05: Save on a new project opens the save window with this type's
    file extension, writes the project, and shows its name and "Saved"."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.expect_unsaved(content)
    file = file_menu.save("My First Project")
    file_menu.expect_save_windows(1)
    assert file_menu.files.save_windows()[0].endswith(site.extensions[kind])
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-06")
@all_kinds
def test_automatic_saving(file_menu, kind):
    """FT-06: a change after saving shows "Saving..." then "Saved", and
    reaches the file by itself, without a save window."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Auto Saved")
    seen = file_menu.capture_save_status_transitions(file_menu.edit)
    assert "Saving..." in seen, f"The status never showed 'Saving...': {seen}"
    file_menu.expect_file(file, file_menu.content(), AUTO_SAVE[kind], "The change was not saved automatically")
    file_menu.expect_save_windows(1)


@pytest.mark.case("FT-23")
@pytest.mark.known_bug("'Saved' is shown seconds before the change is in the file (text about 5 s, Blocks about 55 s)")
@all_kinds
def test_saved_means_in_the_file(file_menu, kind):
    """FT-23: when the status says "Saved", the last change is in the file."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Really Saved")
    seen = file_menu.capture_save_status_transitions(file_menu.edit)
    if "Saving..." not in seen:
        pytest.fail(f"The status never changed: {seen}")
    assert file_menu.file_content(file) == file_menu.content(), "'Saved' is shown, but the change isn't in the file yet"


@pytest.mark.case("FT-54")
@all_kinds
def test_ctrl_s_writes_at_once(file_menu, kind):
    """FT-54: Ctrl+S on a saved project puts the change in the file at once."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Saved By Key")
    content = file_menu.edit()
    file_menu.write_now()
    file_menu.expect_file(file, content, 3, "Ctrl+S didn't write the change")
    file_menu.expect_save_windows(1)


@pytest.mark.case("FT-08")
@all_kinds
def test_save_and_reopen(file_menu, kind):
    """FT-08: save, start a new project, open the file: the same project."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.save("Round Trip")
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    file_menu.files.next_open(file)
    file_menu.choose("Open")
    file_menu.expect_opened("Round Trip", content, kind)


@pytest.mark.case("FT-33")
@all_kinds
def test_cancel_save_then_save(file_menu, kind):
    """FT-33: cancelling the save window keeps the unsaved work, and the next
    Save works."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.files.next_save(CANCEL)
    file_menu.choose("Save")
    file_menu.expect_save_windows(1)
    file_menu.expect_unsaved(content)
    file = file_menu.save("Second Try")
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-31")
@all_kinds
def test_first_save_blocked(file_menu, kind):
    """FT-31: saving where writing isn't allowed shows a message with "Save to
    New Location"; the work is kept and can be saved elsewhere."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.files.block_writing(True)
    file_menu.files.next_save(file_menu.file_name("Read Only"))
    file_menu.choose("Save")
    file_menu.expect_message(file_menu.CANNOT_SAVE_HERE)
    file_menu.files.block_writing(False)
    file = file_menu.file_name("Other Folder")
    file_menu.files.next_save(file)
    file_menu.window_button("Save to New Location").click()
    file_menu.expect_saved_as("Other Folder")
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-32")
@pytest.mark.known_bug("A later save that fails still shows 'Saved', with no message -- the work can be lost")
@all_kinds
def test_failed_save_is_reported(file_menu, kind):
    """FT-32: if a later save fails (file read-only, drive removed), VEXcode
    must not say "Saved"."""
    file_menu.start(kind)
    file_menu.edit()
    file_menu.save("Drive Removed")
    file_menu.files.block_writing(True)
    try:
        file_menu.edit()
        file_menu.write_now()
        file_menu.page.wait_for_timeout(2500)
        now = file_menu.state()
        assert now["window"] or now["status"] != "Saved", "The save failed, but VEXcode shows 'Saved' and no message"
    finally:
        file_menu.files.block_writing(False)


@pytest.mark.case("FT-24")
@all_kinds
def test_open_right_after_a_change_keeps_it(file_menu, kind):
    """FT-24: change a saved project and open another at once: the last
    change is in the first file, and the opened file is untouched."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Last Change")
    name, sample = file_menu.have_file(kind)
    content = file_menu.edit()
    file_menu.page.keyboard.press("Control+o")
    file_menu.expect_opened(name, sample, kind)
    file_menu.expect_file(file, content, why="The last change before Open was lost")
    file_menu.expect_file(name + file_menu.site.extensions[kind], sample)


@pytest.mark.case("FT-57")
@all_kinds
def test_saving_status_is_shown(file_menu, kind):
    """FT-57: while a slow save is being written the status is "Saving...",
    then "Saved"."""
    file_menu.start(kind)
    file_menu.edit()
    file_menu.files.slow_writing(800)
    seen = file_menu.capture_save_status_transitions(lambda: file_menu.save("Slow Drive"))
    assert "Saving..." in seen and seen[-1] == "Saved", seen


@pytest.mark.fresh_page("closes the browser tab")
@pytest.mark.case("FT-29")
@all_kinds
@pytest.mark.parametrize("state", ["unsaved", "saved"])
def test_closing_the_tab(file_menu, kind, state):
    """FT-29: closing the tab with unsaved work asks first (the browser's
    "Leave site?"); with everything saved it just closes."""
    file_menu.start(kind)
    content = file_menu.edit()
    if state == "saved":
        file = file_menu.save("Closed Tab")
        file_menu.expect_file(file, content)
        # VEXcode often writes a second time just after the first "Saved", for
        # about 30 ms, and rightly asks if the tab closes during that.
        file_menu.page.wait_for_timeout(1000)
    page, asked = file_menu.page, []
    page.on("dialog", lambda d: (asked.append(d.type), d.dismiss()))     # dismiss = stay on the page
    page.close(run_before_unload=True)
    if state == "unsaved":
        wait_until(lambda: asked or page.is_closed() or page.wait_for_timeout(100), 5, "Nothing happened")
        assert asked == ["beforeunload"], "The tab closed without a warning: the work is lost"
        file_menu.expect_content(content)
    else:
        try:
            page.wait_for_event("close", timeout=5000)
        except Exception:
            assert page.is_closed(), f"A saved project should close at once. Asked: {asked}"
        assert not asked


@pytest.mark.case("FT-40")
@text_kinds
def test_special_characters(file_menu, kind):
    """FT-40: accents, other scripts, emoji, quotes and tabs come back
    exactly after saving and opening."""
    file_menu.start(kind)
    c = {"python": "#", "cpp": "//"}[kind]
    file_menu.focus_project()
    file_menu.page.keyboard.insert_text(
        f"\n{c} é ñ தமிழ் 日本 العربية 😀\n{c} \"double\" 'single' \\n \\t & <b> {{}} %d\n\t{c} tab")
    content = file_menu.content()
    assert "தமிழ் 日本 العربية 😀" in content
    file = file_menu.save("Special Characters")
    file_menu.expect_file(file, content)
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    file_menu.files.next_open(file)
    file_menu.choose("Open")
    file_menu.expect_opened("Special Characters", content, kind)


@pytest.mark.case("FT-45")
@all_kinds
@pytest.mark.parametrize("name", ["My Robot v2.1 (A&B) é", "L" * 120], ids=["symbols", "120-letters"])
def test_file_names(file_menu, kind, name):
    """FT-45: file names with symbols, and very long ones, can be saved."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.file_name(name)
    file_menu.files.next_save(file)
    file_menu.choose("Save")
    file_menu.expect_saved_status("Saved")
    file_menu.expect_no_window()
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-46")
@text_kinds
def test_empty_code(file_menu, kind):
    """FT-46: a text project with all code deleted can be saved and opened
    again. VEXcode puts its own robot configuration part back, nothing else."""
    file_menu.start(kind)
    file_menu.focus_project()
    file_menu.page.keyboard.press("Control+a")
    file_menu.page.keyboard.press("Delete")
    file = file_menu.save("Empty")
    file_menu.expect_file(file, "")
    file_menu.new_project(kind)
    file_menu.answer_new_project(kind)
    file_menu.files.next_open(file)
    file_menu.choose("Open")
    file_menu.expect_saved_as("Empty")
    assert "endregion" in file_menu.content().split("\n")[-1], "The deleted start code came back"
