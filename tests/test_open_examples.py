"""File > Open Examples."""
import json
from collections import Counter

import pytest

from kinds import all_kinds
from pages.browser_files import CANCEL

pytestmark = pytest.mark.open_examples


@pytest.mark.case("FT-17")
@all_kinds
def test_examples_match_production(file_menu, site, kind):
    """FT-17: the examples screen has the right title, and every tab and
    example matches the list recorded from production.

    Order doesn't count. Against a test build, a difference can be intended:
    check the list in the failure message, and record the new list with
    tools/capture_examples.py once the release is live."""
    path = site.examples_baseline_path(kind)
    assert path.exists(), f"No examples list for {site.product} {kind}: run tools/capture_examples.py"
    baseline = json.loads(path.read_text(encoding="utf-8"))
    file_menu.start(kind)
    actual = file_menu.open_examples().catalog()          # open_examples() checks the title
    problems = [f"Tab missing: {t!r}" for t in baseline["tabs"] if t not in actual]
    problems += [f"New tab: {t!r}" for t in actual if t not in baseline["tabs"]]
    problems += [f"Empty tab: {t!r}" for t, names in actual.items() if not names]
    for tab in actual.keys() & baseline["tabs"].keys():
        expected, now = Counter(baseline["tabs"][tab]), Counter(actual[tab])
        problems += [f"{tab}: missing {n!r}" for n in sorted((expected - now).elements())]
        problems += [f"{tab}: added {n!r}" for n in sorted((now - expected).elements())]
    assert not problems, (f"{site.product} {kind} examples differ from {baseline['site']} "
                          f"(recorded {baseline['captured']}):\n  " + "\n  ".join(problems))


@pytest.mark.case("FT-55")
@all_kinds
def test_examples_open_the_chosen_project(file_menu, kind):
    """FT-55: two different examples each open the project named on the card."""
    file_menu.start(kind)
    for n in (0, 1):
        file_menu.expect_example_opened(file_menu.open_examples().choose_project(n))


@pytest.mark.case("FT-18")
@all_kinds
def test_back_keeps_project(file_menu, kind):
    """FT-18: Back returns to the unsaved work; the examples can be opened again."""
    file_menu.start(kind)
    content = file_menu.edit()
    for _ in range(2):
        file_menu.open_examples().go_back()
        file_menu.expect_unsaved(content)


@pytest.mark.case("FT-19")
@all_kinds
def test_example_discard(file_menu, kind):
    """FT-19: unsaved project > example > Discard: the example opens, nothing is saved."""
    file_menu.start(kind)
    file_menu.edit()
    name = file_menu.open_examples().choose_project()
    file_menu.prompt.expect_visible()
    file_menu.prompt.discard()
    file_menu.expect_example_opened(name)
    file_menu.expect_save_windows(0)


@pytest.mark.case("FT-19b")
@all_kinds
def test_example_save(file_menu, kind):
    """FT-19b: unsaved project > example > Save: it is saved, then the example opens."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.file_name("Mine")
    file_menu.files.next_save(file)
    name = file_menu.open_examples().choose_project()
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_example_opened(name)
    file_menu.expect_file(file, content)


@pytest.mark.case("FT-19c")
@pytest.mark.case("FT-49")
@all_kinds
def test_saved_project_then_example(file_menu, kind):
    """FT-19c, FT-49: saved project > example: opens without a question.
    Changing the example and saving it asks for a new file; the first file
    is untouched."""
    file_menu.start(kind)
    content = file_menu.edit()
    file = file_menu.save("Mine")
    name = file_menu.open_examples().choose_project()
    file_menu.expect_example_opened(name)
    changed = file_menu.edit()
    copy = file_menu.save("Changed Example")
    file_menu.expect_save_windows(2)
    file_menu.expect_file(copy, changed)
    file_menu.expect_file(file, content, why="The example was written into the old project")


@pytest.mark.case("FT-50")
@all_kinds
def test_example_save_then_cancel(file_menu, kind):
    """FT-50: example > Save > cancel the save window: the examples stay on
    screen, and the work is still there after Back."""
    file_menu.start(kind)
    content = file_menu.edit()
    file_menu.files.next_save(CANCEL)
    examples = file_menu.open_examples()
    examples.choose_project()
    file_menu.prompt.expect_visible()
    file_menu.prompt.save()
    file_menu.expect_save_windows(1)
    file_menu.expect_no_window()
    examples.expect_visible()
    examples.go_back()
    file_menu.expect_unsaved(content)
