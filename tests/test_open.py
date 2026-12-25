"""File > Open. The files are real projects saved from VEXcode
(tests/fixtures/<site>/), and every test compares the whole project."""
import json

import pytest

from kinds import all_kinds, blocks_kind, change, text_kinds
from pages.browser_files import CANCEL
from sites import site_by_name

pytestmark = pytest.mark.open


@pytest.mark.case("FT-09h")
@all_kinds
def test_open_from_untouched_project(file_menu, kind):
    """FT-09h: Open on an untouched new project asks nothing and loads the file."""
    file_menu.start(kind)
    name, content = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, content, kind)
    file_menu.expect_open_windows(1)


@pytest.mark.case("FT-09a")
@all_kinds
def test_unsaved_open_save(file_menu, kind):
    """FT-09a: unsaved project > Open > Save: it is saved, then the file opens."""
    file_menu.start(kind)
    content = file_menu.edit()
    mine = file_menu.file_name("Mine")
    name, sample = file_menu.have_file(kind)
    file_menu.files.next_save(mine)
    file_menu.choose("Open")
    file_menu.prompt.expect_visible()
    file_menu.expect_open_windows(0)
    file_menu.prompt.save()
    file_menu.expect_opened(name, sample, kind)
    file_menu.expect_file(mine, content)


@pytest.mark.case("FT-09b")
@all_kinds
def test_unsaved_open_discard(file_menu, kind):
    """FT-09b: unsaved project > Open > Discard: the file opens, nothing is saved."""
    file_menu.start(kind)
    file_menu.edit()
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.expect_opened(name, sample, kind)
    file_menu.expect_save_windows(0)


@pytest.mark.case("FT-09c")
@all_kinds
def test_unsaved_open_save_cancel_open(file_menu, kind):
    """FT-09c: unsaved > Open > Save, then cancel the open window: the project
    is saved and stays."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.file_name("Mine")
    file_menu.files.next_save(file)
    file_menu.choose("Open")
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_open_windows(1)
    file_menu.expect_saved_as("Mine")
    file_menu.expect_content(content)
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-09d")
@all_kinds
def test_unsaved_open_discard_cancel_open(file_menu, kind):
    """FT-09d: unsaved > Open > Discard, then cancel the open window: the
    work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.choose("Open")
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.expect_open_windows(1)
    file_menu.expect_unsaved(content)


@pytest.mark.case("FT-09e")
@all_kinds
def test_unsaved_open_save_cancel_save(file_menu, kind):
    """FT-09e: unsaved > Open > Save, then cancel the save window: the open
    window doesn't appear and the work is still there."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.have_file(kind)
    file_menu.files.next_save(CANCEL)
    file_menu.choose("Open")
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_save_windows(1)
    file_menu.page.wait_for_timeout(1000)
    file_menu.expect_open_windows(0)
    file_menu.expect_unsaved(content)


@pytest.mark.case("FT-09f")
@all_kinds
def test_saved_open_is_direct(file_menu, kind):
    """FT-09f: saved project > Open: straight to the open window, no question."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.save("Mine")
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    file_menu.expect_open_windows(1)
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-09g")
@all_kinds
def test_saved_and_changed_open_is_direct(file_menu, kind):
    """FT-09g: saved, then changed > Open: no question, and the change is in
    the first file."""
    file_menu.start(kind)
    file_menu.edit()
    file = file_menu.save("Mine")
    content = file_menu.edit()
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    file_menu.expect_file(file, content, why="The change before Open was lost")


@pytest.mark.parametrize("start, to", [
    change("python", "cpp", "FT-10"), change("cpp", "python", "FT-10"),
    change("python", "blocks", "FT-11"), change("cpp", "blocks", "FT-11"),
    change("blocks", "python", "FT-11"), change("blocks", "cpp", "FT-11"),
])
def test_open_another_project_type(file_menu, start, to):
    """FT-10, FT-11: opening a file of another project type switches the
    editor to that type."""
    file_menu.start(start)
    name, content = file_menu.have_file(to)
    file_menu.choose("Open")
    file_menu.expect_opened(name, content, to)


@pytest.mark.case("FT-12")
@all_kinds
def test_open_other_products_file(file_menu, site, kind):
    """FT-12: another product's file shows "Unsupported project" and the
    current work stays."""
    other = site_by_name("iq" if site.key == "v5" else "v5").fixture(kind)
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.save("Mine")
    file_menu.files.put(other.name, other.read_text(encoding="utf-8"))
    file_menu.files.next_open(other.name)
    file_menu.choose("Open")
    file_menu.expect_message("Unsupported project")
    file_menu.expect_message("different version of VEXcode")
    file_menu.close_message()
    file_menu.expect_saved_as("Mine")
    file_menu.expect_content(content)


@pytest.mark.case("FT-13")
@all_kinds
def test_open_not_a_project(file_menu, kind):
    """FT-13: a file with the right extension but other content shows
    "Unsupported project"; the current work stays."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.save("Mine")
    file = file_menu.file_name("Other Content")
    file_menu.files.put(file, '{"not": "a real vexcode project"}')
    file_menu.files.next_open(file)
    file_menu.choose("Open")
    file_menu.expect_message("Unsupported project")
    file_menu.close_message()
    file_menu.expect_saved_as("Mine")
    file_menu.expect_content(content)


@pytest.mark.case("FT-43")
@all_kinds
@pytest.mark.parametrize("damage", ["empty", "cut", "text-file"])
def test_open_damaged_file(file_menu, site, kind, damage):
    """FT-43: an empty file, half a project and a .txt note show "might be
    corrupt"; the current work stays."""
    good = site.fixture(kind).read_text(encoding="utf-8")
    file, text = {"empty": ("Empty" + site.extensions[kind], ""),
                  "cut": ("Half" + site.extensions[kind], good[:len(good) // 2]),
                  "text-file": ("Notes.txt", "hello")}[damage]
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.save("Mine")
    file_menu.files.put(file, text)
    file_menu.files.next_open(file)
    file_menu.choose("Open")
    file_menu.expect_message(file_menu.CORRUPT)
    file_menu.close_message()
    file_menu.expect_saved_as("Mine")
    file_menu.expect_content(content)


@pytest.mark.case("FT-44")
@all_kinds
@pytest.mark.parametrize("ending", ["txt", "CAPITALS", "other-type"])
def test_open_good_project_with_wrong_extension(file_menu, site, kind, ending):
    """FT-44: a good project whose file extension is wrong still opens as
    what it is."""
    other = next((e for k, e in site.extensions.items() if k != kind), ".other")
    extension = {"txt": ".txt", "CAPITALS": site.extensions[kind].upper(), "other-type": other}[ending]
    file_menu.start(kind)
    file_menu.files.put("Renamed" + extension, site.fixture(kind).read_text(encoding="utf-8"))
    file_menu.files.next_open("Renamed" + extension)
    content = file_menu.file_content("Renamed" + extension)
    file_menu.choose("Open")
    file_menu.expect_opened("Renamed", content, kind)


@pytest.mark.case("FT-14")
@all_kinds
def test_cancel_open(file_menu, kind):
    """FT-14: cancelling the open window leaves the saved project as it was."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.save("Mine")
    file_menu.choose("Open")
    file_menu.expect_open_windows(1)
    file_menu.expect_saved_as("Mine")
    file_menu.expect_content(content)


@pytest.mark.case("FT-15")
@all_kinds
def test_change_an_opened_file(file_menu, site, kind):
    """FT-15: a change to an opened project is saved in that same file,
    without a save window."""
    file_menu.start(kind)
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    content = file_menu.edit()
    assert content != sample
    if kind == "blocks":
        file_menu.write_now()       # by itself it takes about a minute: FT-06 covers that
    file_menu.expect_file(name + site.extensions[kind], content, 15)
    file_menu.expect_save_windows(0)


@pytest.mark.case("FT-59")
@blocks_kind
@pytest.mark.known_bug("The opened blocks jump under the block list and stay there", site="123")
def test_opened_blocks_are_not_under_the_block_list(file_menu, kind):
    """FT-59: the blocks of an opened project are next to the block list, not
    hidden under it."""
    file_menu.start(kind)
    name, sample = file_menu.have_file(kind)
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    file_menu.page.wait_for_timeout(2500)       # they jump after about a second
    assert not file_menu.blocks_are_hidden(), "The first block is under the block list"


@pytest.mark.case("FT-41")
@all_kinds
def test_devices_and_slot_are_kept(file_menu, site, kind):
    """FT-41: the project's devices and its slot are saved with it. A new
    project is back in slot 1."""
    file_menu.start(kind)
    name, sample = file_menu.have_file(kind)
    file = name + site.extensions[kind]
    devices = file_menu.files.project(file)["robotConfig"]
    file_menu.choose("Open")
    file_menu.expect_opened(name, sample, kind)
    if site.has_slots:
        file_menu.choose_slot(3)
    copy = file_menu.save_as("With Devices")
    saved = file_menu.files.project(copy)
    assert saved["robotConfig"] == devices, "The devices changed"
    if site.has_slots:
        assert saved["slot"] == 2, f"Slot 3 is stored as 2, got {saved['slot']}"
        file_menu.new_project(kind)
        file_menu.answer_new_project(kind)
        assert file_menu.current_slot() == 1
        file_menu.files.next_open(copy)
        file_menu.choose("Open")
        file_menu.expect_opened("With Devices", sample, kind)
        assert file_menu.current_slot() == 3


@pytest.mark.case("FT-42")
@text_kinds
def test_open_5000_lines(file_menu, site, kind):
    """FT-42: a project with 5,000 extra lines opens complete and saves changes."""
    project = json.loads(site.fixture(kind).read_text(encoding="utf-8"))
    comment = {"python": "#", "cpp": "//"}[kind]
    project["textContent"] += "\n" + "\n".join(f"{comment} line {i}" for i in range(1, 5001))
    file = "Long Project" + site.extensions[kind]
    file_menu.start(kind)
    file_menu.files.put(file, json.dumps(project))
    file_menu.files.next_open(file)
    content = file_menu.file_content(file)
    file_menu.choose("Open")
    file_menu.expect_opened("Long Project", content, kind)
    content = file_menu.edit()
    file_menu.write_now()
    file_menu.expect_file(file, content)
