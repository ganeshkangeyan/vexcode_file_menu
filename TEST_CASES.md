# File Menu — Test Cases

84 cases in this repo. Each runs for the project types ticked below, on every
product that has that type: V5, IQ and EXP (Blocks, Python, C++), GO (Blocks,
Python) and 123 (Blocks). A case that changes the project type counts as the
type it starts in. "—" means the case doesn't apply to that type.

Run one case with `pytest --cases=FT-05`, one type with `pytest --project=python`.

**Verified:** the Python and C++ cases on V5, IQ, EXP and GO on 2026-12-24, the
Blocks cases on V5, IQ, EXP, GO and 123 on 2026-12-25.

## Automated

### The File menu

`tests/test_menu.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-01 | the File menu shows this product's items, in order. | ✅ | ✅ | ✅ | `test_file_menu_items` |

### New project

`tests/test_new_project.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-04 | saved project > New Text Project > Cancel: the saved project stays. | ✅ | ✅ | ✅ | `test_saved_new_cancel_keeps_project` |
| FT-04b | saved project > New: no "Save now?", a new project starts and the saved file is unchanged. | ✅ | ✅ | ✅ | `test_saved_new_has_no_question` |
| FT-22 | EXP > New > 6-Axis Arm starts an arm project with its own file type. In a text project C++ has no arm choice. | ✅ | ✅ | — | `test_exp_arm_project` |
| FT-25 | working in a new project doesn't change the project saved before. | ✅ | ✅ | ✅ | `test_new_project_leaves_old_file_alone` |
| FT-28 | Ctrl+Z after New / Open must not bring back the project before it. | ✅ | ✅ | ✅ | `test_undo_does_not_bring_back_old_project` |
| FT-39 | Blocks → Python, C++ → Python, Python → Blocks, Python → C++: after changing the project type, the save window offers the new type's file extension. | ✅ | ✅ | ✅ | `test_file_type_follows_project_type` |
| FT-58 | ❌ saved project, one more change, New at once: the new project says "Not Saving" and stays that way. **Known VEXcode bug, Blocks only:** The new project is labelled 'Saved' about a second after New | ✅ | ✅ | ✅ | `test_new_right_after_a_change_is_not_saved` |
| FT-52 | a new project has the default name, isn't saved and holds only the start code / the one "when started" block. | ✅ | ✅ | ✅ | `test_new_project_starts_empty` |
| FT-53 | File > New Text Project offers this product's languages and Cancel. Cancel on an untouched project changes nothing. | ✅ | ✅ | ✅ | `test_language_window` |

### New project with unsaved changes ("Save now?")

`tests/test_unsaved_changes.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-02a | Python → Python: unsaved project > New > Discard: a new project starts and nothing was saved. | — | ✅ | — | `test_new_discard` |
| FT-02b | Python → C++: unsaved project > New > Discard: a new project starts and nothing was saved. | — | ✅ | — | `test_new_discard` |
| FT-02c | C++ → C++: unsaved project > New > Discard: a new project starts and nothing was saved. | — | — | ✅ | `test_new_discard` |
| FT-02d | C++ → Python: unsaved project > New > Discard: a new project starts and nothing was saved. | — | — | ✅ | `test_new_discard` |
| FT-02e | unsaved project > New Text Project > Discard > Cancel in the language window: the old work is still there. | ✅ | ✅ | ✅ | `test_new_discard_cancel_language_keeps_project` |
| FT-02f | Blocks → Blocks: unsaved project > New > Discard: a new project starts and nothing was saved. | ✅ | — | — | `test_new_discard` |
| FT-02g | Python → Blocks: unsaved project > New > Discard: a new project starts and nothing was saved. | — | ✅ | — | `test_new_discard` |
| FT-02h | C++ → Blocks: unsaved project > New > Discard: a new project starts and nothing was saved. | — | — | ✅ | `test_new_discard` |
| FT-03a | Python → C++: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | ✅ | — | `test_new_save` |
| FT-03b | C++ → Python: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | — | ✅ | `test_new_save` |
| FT-03c | Python → Python: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | ✅ | — | `test_new_save` |
| FT-03d | C++ → C++: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | — | ✅ | `test_new_save` |
| FT-03e | Blocks → Blocks: unsaved project > New > Save: the project is saved with its changes and a new project starts. | ✅ | — | — | `test_new_save` |
| FT-03f | Python → Blocks: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | ✅ | — | `test_new_save` |
| FT-03g | C++ → Blocks: unsaved project > New > Save: the project is saved with its changes and a new project starts. | — | — | ✅ | `test_new_save` |
| FT-35 | a click outside "Save now?" closes it; the work is still there. | ✅ | ✅ | ✅ | `test_click_outside_question_keeps_project` |
| FT-36 | New > Save > cancel the save window: no new project, the work is still there and still unsaved. | ✅ | ✅ | ✅ | `test_new_save_then_cancel_save_window` |
| FT-37 | New Text Project > Save > Cancel in the language window: the project is saved and stays open. | ✅ | ✅ | ✅ | `test_new_save_then_cancel_language` |
| FT-38 | Blocks → C++, Blocks → Python: unsaved project > New > Discard: a new project starts and nothing was saved. | ✅ | — | — | `test_new_discard`, `test_new_save` |

### Open

`tests/test_open.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-09a | unsaved project > Open > Save: it is saved, then the file opens. | ✅ | ✅ | ✅ | `test_unsaved_open_save` |
| FT-09b | unsaved project > Open > Discard: the file opens, nothing is saved. | ✅ | ✅ | ✅ | `test_unsaved_open_discard` |
| FT-09c | unsaved > Open > Save, then cancel the open window: the project is saved and stays. | ✅ | ✅ | ✅ | `test_unsaved_open_save_cancel_open` |
| FT-09d | unsaved > Open > Discard, then cancel the open window: the work is still there. | ✅ | ✅ | ✅ | `test_unsaved_open_discard_cancel_open` |
| FT-09e | unsaved > Open > Save, then cancel the save window: the open window doesn't appear and the work is still there. | ✅ | ✅ | ✅ | `test_unsaved_open_save_cancel_save` |
| FT-09f | saved project > Open: straight to the open window, no question. | ✅ | ✅ | ✅ | `test_saved_open_is_direct` |
| FT-09g | saved, then changed > Open: no question, and the change is in the first file. | ✅ | ✅ | ✅ | `test_saved_and_changed_open_is_direct` |
| FT-09h | Open on an untouched new project asks nothing and loads the file. | ✅ | ✅ | ✅ | `test_open_from_untouched_project` |
| FT-10 | C++ → Python, Python → C++: opening a file of another project type switches the editor to that type. | — | ✅ | ✅ | `test_open_another_project_type` |
| FT-11 | Blocks → C++, Blocks → Python, C++ → Blocks, Python → Blocks: opening a file of another project type switches the editor to that type. | ✅ | ✅ | ✅ | `test_open_another_project_type` |
| FT-12 | another product's file shows "Unsupported project" and the current work stays. | ✅ | ✅ | ✅ | `test_open_other_products_file` |
| FT-13 | a file with the right extension but other content shows "Unsupported project"; the current work stays. | ✅ | ✅ | ✅ | `test_open_not_a_project` |
| FT-14 | cancelling the open window leaves the saved project as it was. | ✅ | ✅ | ✅ | `test_cancel_open` |
| FT-15 | a change to an opened project is saved in that same file, without a save window. | ✅ | ✅ | ✅ | `test_change_an_opened_file` |
| FT-59 | ❌ the blocks of an opened project are next to the block list, not hidden under it. **Known VEXcode bug, 123 only:** The opened blocks jump under the block list and stay there | ✅ | — | — | `test_opened_blocks_are_not_under_the_block_list` |
| FT-41 | the project's devices and its slot are saved with it. A new project is back in slot 1. | ✅ | ✅ | ✅ | `test_devices_and_slot_are_kept` |
| FT-42 | a project with 5,000 extra lines opens complete and saves changes. | — | ✅ | ✅ | `test_open_5000_lines` |
| FT-43 | an empty file, half a project and a .txt note show "might be corrupt"; the current work stays. | ✅ | ✅ | ✅ | `test_open_damaged_file` |
| FT-44 | a good project whose file extension is wrong still opens as what it is. | ✅ | ✅ | ✅ | `test_open_good_project_with_wrong_extension` |

### Open Recent

`tests/test_open_recent.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-16 | saved project > Open Recent > file: opens at once, without a question and without the open window. | ✅ | ✅ | ✅ | `test_saved_then_recent_is_direct` |
| FT-16b | unsaved project > Open Recent > Save: it is saved, then the file opens. | ✅ | ✅ | ✅ | `test_unsaved_recent_save` |
| FT-16c | unsaved project > Open Recent > Discard: the file opens, nothing is saved. | ✅ | ✅ | ✅ | `test_unsaved_recent_discard` |
| FT-16d | with nothing saved or opened yet the list says "No Recent Projects", and clicking that does nothing. | ✅ | ✅ | ✅ | `test_empty_list` |
| FT-16e | after six files only the newest five are listed, also in a new project. | ✅ | ✅ | ✅ | `test_list_keeps_newest_five` |
| FT-16f | after six files only the newest five are listed, also in a new project. | ✅ | ✅ | ✅ | `test_list_keeps_newest_five` |
| FT-47 | Save, Save As and Open put the file on top of the list, with its extension. Examples are not added. | ✅ | ✅ | ✅ | `test_list_order` |
| FT-48 | a listed file that was deleted shows "could not be found", the current project stays, and the file leaves the list. | ✅ | ✅ | ✅ | `test_recent_file_was_deleted` |

### Open Examples

`tests/test_open_examples.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-17 | the examples screen has the right title, and every tab and example matches the list recorded from production | ✅ | ✅ | ✅ | `test_examples_match_production` |
| FT-18 | Back returns to the unsaved work; the examples can be opened again. | ✅ | ✅ | ✅ | `test_back_keeps_project` |
| FT-19 | unsaved project > example > Discard: the example opens, nothing is saved. | ✅ | ✅ | ✅ | `test_example_discard` |
| FT-19b | unsaved project > example > Save: it is saved, then the example opens. | ✅ | ✅ | ✅ | `test_example_save` |
| FT-19c | saved project > example: opens without a question. Changing the example and saving it asks for a new file; the first file is untouched. | ✅ | ✅ | ✅ | `test_saved_project_then_example` |
| FT-49 | saved project > example: opens without a question. Changing the example and saving it asks for a new file; the first file is untouched. | ✅ | ✅ | ✅ | `test_saved_project_then_example` |
| FT-50 | example > Save > cancel the save window: the examples stay on screen, and the work is still there after Back. | ✅ | ✅ | ✅ | `test_example_save_then_cancel` |
| FT-55 | two different examples each open the project named on the card. | ✅ | ✅ | ✅ | `test_examples_open_the_chosen_project` |

### Save and automatic saving

`tests/test_save.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-05 | Save on a new project opens the save window with this type's file extension, writes the project, and shows its name and "Saved". | ✅ | ✅ | ✅ | `test_save_new_project` |
| FT-06 | a change after saving shows "Saving..." then "Saved", and reaches the file by itself, without a save window. | ✅ | ✅ | ✅ | `test_automatic_saving` |
| FT-08 | save, start a new project, open the file: the same project. | ✅ | ✅ | ✅ | `test_save_and_reopen` |
| FT-23 | ❌ when the status says "Saved", the last change is in the file. **Known VEXcode bug:** 'Saved' is shown seconds before the change is in the file (text about 5 s, Blocks about 55 s) | ✅ | ✅ | ✅ | `test_saved_means_in_the_file` |
| FT-24 | change a saved project and open another at once: the last change is in the first file, and the opened file is untouched. | ✅ | ✅ | ✅ | `test_open_right_after_a_change_keeps_it` |
| FT-29 | closing the tab with unsaved work asks first (the browser's "Leave site?"); with everything saved it just closes. | ✅ | ✅ | ✅ | `test_closing_the_tab` |
| FT-31 | saving where writing isn't allowed shows a message with "Save to New Location"; the work is kept and can be saved elsewhere. | ✅ | ✅ | ✅ | `test_first_save_blocked` |
| FT-32 | ❌ if a later save fails (file read-only, drive removed), VEXcode must not say "Saved". **Known VEXcode bug:** A later save that fails still shows 'Saved', with no message -- the work can be lost | ✅ | ✅ | ✅ | `test_failed_save_is_reported` |
| FT-33 | cancelling the save window keeps the unsaved work, and the next Save works. | ✅ | ✅ | ✅ | `test_cancel_save_then_save` |
| FT-40 | accents, other scripts, emoji, quotes and tabs come back exactly after saving and opening. | — | ✅ | ✅ | `test_special_characters` |
| FT-45 | file names with symbols, and very long ones, can be saved. | ✅ | ✅ | ✅ | `test_file_names` |
| FT-46 | a text project with all code deleted can be saved and opened again. VEXcode puts its own robot configuration part back, nothing else. | — | ✅ | ✅ | `test_empty_code` |
| FT-54 | Ctrl+S on a saved project puts the change in the file at once. | ✅ | ✅ | ✅ | `test_ctrl_s_writes_at_once` |
| FT-57 | while a slow save is being written the status is "Saving...", then "Saved". | ✅ | ✅ | ✅ | `test_saving_status_is_shown` |

### Save As

`tests/test_save_as.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-07 | Save As writes the project under a new name and the name on screen changes; the first file stays. | ✅ | ✅ | ✅ | `test_save_as_new_name` |
| FT-26 | after Save As, changes go into the new file only. | ✅ | ✅ | ✅ | `test_changes_go_to_the_new_file` |
| FT-27 | cancelling Save As changes nothing: same name, and changes still go into the same file. | ✅ | ✅ | ✅ | `test_cancel_save_as` |

### What's New

`tests/test_whats_new.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-20 | What's New shows this product's name and some news, closes with Close, and the unsaved work is still there. | ✅ | ✅ | ✅ | `test_whats_new` |

### About

`tests/test_about.py`

| ID | Case | Blocks | Python | C++ | Test |
|---|---|:-:|:-:|:-:|---|
| FT-21 | About shows the product and its version. Privacy Policy opens VEX's page in a new tab, Acknowledgements the license list. The unsaved work is still there. | ✅ | ✅ | ✅ | `test_about` |
| FT-51 | About shows the product and its version. Privacy Policy opens VEX's page in a new tab, Acknowledgements the license list. The unsaved work is still there. | ✅ | ✅ | ✅ | `test_about` |

## By hand

| ID | Case | Why |
|---|---|---|
| FT-30 | Refresh the page (F5) and carry on | Cloudflare stops the automated browser after a refresh |
| FT-34 | Ctrl+S twice, quickly, on a new project: the save window opens once; the second Ctrl+S saves the same file without a window | The test's save window answers at once, a real one waits for the user. In a quick check IQ, EXP and GO asked for a second window |
| — | Start / Stop / Download with a Brain | Needs a robot |

## Only for text projects

FT-40 (special characters), FT-42 (5,000 lines) and FT-46 (no code) have no
Blocks version: a Blocks project has no code to type.

## Findings to raise with VEX

| Case | Finding |
|---|---|
| FT-32 | **A later save that fails still shows "Saved".** File read-only or drive removed: no message, and the work is not in the file. |
| FT-23 | **"Saved" appears before the change is in the file:** about 5 seconds early in a text project, about 55 seconds in a Blocks project. If the browser or PC stops in that time, the change is not in the file. Ctrl+S writes at once. |
| FT-58 | Blocks: change a saved project and click New within about half a second. The new, never-saved project is labelled "Saved" about a second later. "Save now?" is still asked, so no work is lost. |
| FT-59 | **123: an opened project or example is hidden under the block list.** The blocks appear in the right place, then jump left after about a second and stay under the list until the user scrolls. Seen at 1366x768, 1600x900 and 1920x1080. |
| FT-34 | Ctrl+S twice quickly on a new project asks for two save windows (IQ, EXP, GO). Needs a check by hand. |
| FT-16d | "No Recent Projects" is not greyed out; clicking it does nothing. |
| FT-21 | About shows "© 2025". |
