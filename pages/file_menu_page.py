"""
Page objects for the VEXcode File menu, shared by V5, 123, GO, EXP and IQ and
by Blocks, Python and C++ projects. What differs per product comes from
SiteConfig (sites.py).

VEXcode has no test ids, so the locators use the real ids, classes and texts
found by inspecting the live app.
"""
import difflib
import re
import time
from typing import Optional

from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from pages.base_page import BasePage, wait_until
from pages.browser_files import BrowserFiles
from sites import SiteConfig

# Button text on the "Select a Project Language" dialog, per project type.
LANGUAGE_BUTTONS = {"python": "Python", "cpp": "C++"}
COMMENT = {"python": "# ", "cpp": "// "}


class NewProjectLanguageDialog(BasePage):
    """The 'Select a Project Language' modal that appears after
    File > New Text Project.

    All locators are scoped to the modal's own container (.prompt_window).
    This app keeps other, non-visible/unrelated elements with the exact same
    text permanently in the DOM (e.g. a hidden "Convert to Text" Python/C++
    pair, and an unrelated project-rename dropdown's own "Cancel" button) --
    confirmed by inspecting the live DOM, both were still real strict-mode
    matches for an unscoped get_by_role/get_by_text. Scoping to the modal
    container is what actually disambiguates them.
    """

    TITLE_TEXT = "Select a Project Language"
    MODAL_ROOT_SELECTOR = ".prompt_window"

    @property
    def root(self):
        return self.page.locator(self.MODAL_ROOT_SELECTOR)

    @property
    def title(self):
        return self.root.get_by_text(self.TITLE_TEXT)

    @property
    def python_card(self):
        return self.root.get_by_role("button", name="Python", exact=True)

    @property
    def cpp_card(self):
        return self.root.get_by_role("button", name="C++", exact=True)

    @property
    def cancel_button(self):
        return self.root.get_by_role("button", name="Cancel", exact=True)

    def expect_visible(self):
        expect(self.title).to_be_visible(timeout=5000)

    def pick(self, language: str):
        """Python or C++. (EXP asks a second question, "Select a Project
        Type", in the same window -- see FileMenuPage.answer_new_project.)"""
        self.root.get_by_role("button", name=LANGUAGE_BUTTONS[language], exact=True).click()

    def cancel(self):
        self.cancel_button.click()
        expect(self.title).to_be_hidden(timeout=5000)


class UnsavedChangesDialog(BasePage):
    """The 'Your project was never saved. Save now?' prompt shown when
    File > New Blocks Project / New Text Project is triggered while there
    are unsaved changes. Confirmed on the live app to have exactly two
    buttons -- Discard and Save -- no Cancel option.

    Locators are scoped to the modal container (.prompt_window): confirmed
    on the live DOM that an unrelated, simultaneously-visible "Save" button
    elsewhere on the page also matches an unscoped get_by_role("button",
    name="Save"), which would otherwise cause a strict-mode violation.
    """

    MESSAGE_TEXT = "Your project was never saved. Save now?"
    MODAL_ROOT_SELECTOR = ".prompt_window"

    @property
    def root(self):
        return self.page.locator(self.MODAL_ROOT_SELECTOR)

    @property
    def message(self):
        return self.root.get_by_text(self.MESSAGE_TEXT)

    @property
    def discard_button(self):
        return self.root.get_by_role("button", name="Discard", exact=True)

    @property
    def save_button(self):
        return self.root.get_by_role("button", name="Save", exact=True)

    def expect_visible(self):
        expect(self.message).to_be_visible(timeout=10000)
        expect(self.discard_button).to_be_visible()
        expect(self.save_button).to_be_visible()

    def discard(self):
        self.discard_button.click()
        expect(self.message).to_be_hidden(timeout=5000)

    def save(self):
        """Opens the save window (see pages/browser_files.py)."""
        self.save_button.click()


class WhatsNewDialog(BasePage):
    """The 'VEXcode V5 - What's New' panel, opened via File > What's New
    (same dialog auto-shown on load -- see BasePage.auto_dismiss_whats_new).

    Confirmed live (2026-08-23): centered on screen inside a
    .vca_lightbox.flex_row.active modal wrapper, root container
    .whatsnew_window, title in .whatsnew_title. Content below the title is a
    dynamic changelog list -- per the confirmed test plan we only assert the
    title contains "What's New", not the changelog body.
    """

    MODAL_ROOT_SELECTOR = ".whatsnew_window"
    TITLE_SUBSTRING = "What's New"

    @property
    def root(self):
        return self.page.locator(self.MODAL_ROOT_SELECTOR)

    @property
    def title(self):
        return self.root.locator(".whatsnew_title")

    @property
    def close_button(self):
        return self.root.get_by_role("button", name="Close", exact=True)

    def expect_visible(self):
        expect(self.root).to_be_visible(timeout=10000)

    def expect_title_contains_whats_new(self):
        expect(self.title).to_contain_text(self.TITLE_SUBSTRING)

    def close(self):
        self.close_button.click()
        expect(self.root).not_to_be_visible(timeout=5000)


class CreditsPanel(BasePage):
    """The open-source credits/license list opened by clicking
    Acknowledgements inside AboutPanel.

    Confirmed live (2026-08-23): NOT a new browser tab (unlike Privacy
    Policy) -- an in-app panel, root .credits_window. The panel element
    itself does not scroll (scrollHeight == clientHeight); the real scroll
    container is the inner .credits div (confirmed scrollHeight ~427000px
    vs clientHeight ~480px, overflow-y: scroll -- genuinely large content,
    not just visually clipped). Closes on a click anywhere outside the
    panel (confirmed: no explicit Close button was found/needed).
    """

    ROOT_SELECTOR = ".credits_window"
    SCROLL_CONTAINER_SELECTOR = ".credits"

    @property
    def root(self):
        return self.page.locator(self.ROOT_SELECTOR)

    @property
    def scroll_container(self):
        return self.root.locator(self.SCROLL_CONTAINER_SELECTOR)

    def expect_visible(self):
        expect(self.root).to_be_visible(timeout=10000)

    def expect_scrollable(self, timeout_s: float = 10):
        # The license list is filled in after the panel opens -- confirmed
        # (2026-10-24) that reading it immediately can see an empty panel
        # (scrollHeight == clientHeight == 480) even though it fills to
        # ~427000px a moment later, so poll instead of reading once.
        deadline = time.monotonic() + timeout_s
        while True:
            metrics = self.scroll_container.evaluate(
                "el => ({ scrollHeight: el.scrollHeight, clientHeight: el.clientHeight })"
            )
            if metrics["scrollHeight"] > metrics["clientHeight"] or time.monotonic() > deadline:
                break
            self.page.wait_for_timeout(250)
        assert metrics["scrollHeight"] > metrics["clientHeight"], (
            f"Expected the credits panel's content to overflow (be scrollable), got {metrics}"
        )

    def close_by_clicking_outside(self):
        # Confirmed live: any click outside the panel's own bounds closes
        # it -- (20, 20) is just a point far from the centered panel.
        self.page.mouse.click(20, 20)
        expect(self.root).not_to_be_visible(timeout=5000)


class AboutPanel(BasePage):
    """The About panel, opened via File > About.

    Confirmed live (2026-08-23): centered on screen, root .about_window.
    Contains two links -- Privacy Policy and Acknowledgements -- both bare
    <a> elements with no href attribute (JS-driven, not plain navigation):
      - Privacy Policy: confirmed opens a real new browser tab to
        vexrobotics.com/software-privacy-policy.
      - Acknowledgements: confirmed opens an in-app CreditsPanel, NOT a new
        tab -- see CreditsPanel above. (Verified this the hard way: an
        earlier check only looked for a new tab/navigation and wrongly
        concluded the link did nothing.)
    """

    MODAL_ROOT_SELECTOR = ".about_window"

    @property
    def root(self):
        return self.page.locator(self.MODAL_ROOT_SELECTOR)

    @property
    def privacy_policy_link(self):
        return self.root.locator("a", has_text="Privacy Policy")

    @property
    def acknowledgements_link(self):
        return self.root.locator("a", has_text="Acknowledgements")

    def expect_visible(self):
        expect(self.root).to_be_visible(timeout=10000)

    def expect_links_present(self):
        expect(self.privacy_policy_link).to_be_visible()
        expect(self.acknowledgements_link).to_be_visible()

    def open_credits_panel(self) -> "CreditsPanel":
        """Click Acknowledgements. Opens the CreditsPanel in-app -- unlike
        Privacy Policy (clicked directly via privacy_policy_link, which
        opens a real new browser tab), no new tab is involved here."""
        self.acknowledgements_link.click()
        panel = CreditsPanel(self.page)
        panel.expect_visible()
        return panel


class FileMenuPage(BasePage):
    """VEXcode with a project open. The same calls work for a Blocks, Python
    or C++ project, so one test can cover all three:

        fm.start("python"); fm.edit(); fm.save("My Project"); fm.content()
    """
    # In every product's text project; the "from vex import *" part differs
    # per product (SiteConfig.text_markers).
    BOILERPLATE_HEADER = "VEXcode Generated Robot Configuration"
    NEW_PROJECT_NAME = "VEXcode Project"
    CORRUPT = "The selected project file might be corrupt"
    NOT_FOUND = "The project file could not be found"
    CANNOT_SAVE_HERE = "Cannot save the project because the selected location does not allow saving"

    def __init__(self, page: Page, site: SiteConfig):
        super().__init__(page)
        self.site = site
        self.files = BrowserFiles(page)
        self.kind = "blocks"      # what the last start() / open made current
        self._edits = 0
        self._empty = {}          # content of a new project, per type
        self.prompt = UnsavedChangesDialog(page)
        self.language_window = NewProjectLanguageDialog(page)

    # --- On screen --------------------------------------------------------
    @property
    def file_menu_button(self):
        return self.page.locator("#top_menu_file_button")

    @property
    def menu_options(self):
        # Direct children only: a submenu (Open Recent) has its own .option rows
        return self.page.locator("#file_menu .option:not(.submenu .option)")

    @property
    def recent_menu(self):
        return self.page.locator(".dropdownmenu_options.submenu.active")

    @property
    def blocks_toolbox(self):
        return self.page.locator(".blocklyToolboxDiv").first

    @property
    def code_editor(self):
        return self.page.locator(".monaco-editor").first

    @property
    def edit_menu_button(self):
        return self.page.get_by_text("Edit", exact=True)     # text projects only

    @property
    def project_name_field(self):
        return self.page.locator("input.for_name")

    @property
    def saved_indicator(self):
        return self.page.locator(".project_saving_status")   # Not Saving / Saving... / Saved

    @property
    def windows(self):
        """Any message or question window on top of the page."""
        return self.page.locator(".prompt_window, .vca_lightbox.active").filter(visible=True)

    def state(self) -> dict:
        """What is on screen now: name, status, text (True = code editor) and
        window (the text of an open message, or "") -- all read in one go."""
        return self.page.evaluate("""() => {
            const seen = e => e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
            const windows = [...document.querySelectorAll('.prompt_window, .vca_lightbox.active')].filter(seen)
                .map(e => e.innerText.replace(/\\s+/g, ' ').trim()).filter(Boolean);
            return {name: document.querySelector('input.for_name')?.value ?? '',
                    status: document.querySelector('.project_saving_status')?.innerText.trim() ?? '',
                    text: seen(document.querySelector('.monaco-editor')) || false,
                    window: windows[0] || ''};
        }""")

    def window_text(self) -> str:
        return self.state()["window"]

    def window_button(self, name: str):
        return self.windows.get_by_role("button", name=name, exact=True).first

    # --- The menu ---------------------------------------------------------
    # A closed menu is still "visible" to Playwright; its class tells.
    def menu_is_open(self) -> bool:
        return "active" in (self.page.locator("#file_menu").get_attribute("class") or "").split()

    def open_menu(self):
        if not self.menu_is_open():
            self.file_menu_button.click()
        expect(self.page.locator("#file_menu")).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

    def close_menu(self):
        # After a click in the Open Recent list the first click on File only
        # closes that list.
        for _ in range(3):
            if not self.menu_is_open():
                return
            self.file_menu_button.click()
            self.page.wait_for_timeout(300)
        assert not self.menu_is_open(), "The File menu doesn't close"

    def menu_labels(self) -> list:
        self.open_menu()
        return [t.split("\n")[0].strip() for t in self.menu_options.all_inner_texts()]

    def choose(self, item: str):
        """File > `item`. Tries once more if the menu closed under the click
        (the late What's New popup can do that)."""
        option = self.menu_options.filter(
            has_text=re.compile(rf"^\s*{re.escape(item)}(\s*(Ctrl.*|>))?\s*$", re.DOTALL)).first
        self.open_menu()
        try:
            self.highlight_and_click(option, timeout=10000)
        except PlaywrightTimeoutError:
            self.page.keyboard.press("Escape")
            self.open_menu()
            self.highlight_and_click(option)

    # --- Starting a project -------------------------------------------------
    def new_project(self, kind: str):
        """Only the menu click: File > New Blocks Project / New Text Project."""
        self.choose("New Blocks Project" if kind == "blocks" else "New Text Project")

    def answer_new_project(self, kind: str):
        """Answer the windows that follow (language, then EXP's project type)
        and wait for the new, empty project."""
        if kind != "blocks" and self.site.language_dialog:
            self.language_window.expect_visible()
            self.language_window.pick(kind)
        if self.site.project_type_choice:
            window = self.windows.filter(has_text="Select a Project Type").first
            expect(window).to_be_visible(timeout=10000)
            window.get_by_role("button", name=self.site.project_type_choice, exact=True).click()
        self.expect_new_project(kind)

    def start(self, kind: str):
        """Begin a test: an untouched new project of this type, no saved
        files, an empty Open Recent list -- whatever was open before."""
        self.close_everything()
        self.files.allow_everything()
        # VEXcode's late save of a changed Blocks project marks the NEXT
        # project "Saved" about a second after New (case FT-58). Tests need a
        # clean start: wait for that, and choose New once more.
        late_label = not self.is_text() and self.state()["status"] != "Not Saving"
        self.new_project(kind)
        new_since, deadline = None, time.monotonic() + 30
        while time.monotonic() < deadline:
            state = self.state()
            text = state["window"]
            if "Save now?" in text:
                self.prompt.discard()
            elif "Select a Project Language" in text:
                self.language_window.pick(kind)
            elif "Select a Project Type" in text:
                self.window_button(self.site.project_type_choice).click()
            else:
                if late_label and (state["name"], state["status"]) == (self.NEW_PROJECT_NAME, "Saved"):
                    late_label = False
                    self.new_project(kind)
                # Still new after half a second: no question is on its way.
                elif text or not self._looks_new(kind, state):
                    new_since = None
                elif new_since is None:
                    new_since = time.monotonic()
                elif time.monotonic() - new_since > (1.8 if late_label else 0.5):
                    break
            self.page.wait_for_timeout(100)
        self.expect_new_project(kind)
        self.files.reset()
        self._edits = 0

    def close_everything(self):
        """Close whatever an earlier test left on screen."""
        for _ in range(8):
            back = self.page.locator("#scene_back_button").filter(visible=True)
            if back.count():
                back.first.click()
            elif self.window_text():
                for name in ("OK", "Close", "Cancel", "Discard"):
                    if self.window_button(name).count():
                        self.window_button(name).click()
                        break
                else:
                    self.page.mouse.click(20, 850)
            else:
                break
            self.page.wait_for_timeout(300)
        self.close_menu()

    # --- The current project ------------------------------------------------
    def is_text(self) -> bool:
        return self.state()["text"]

    def content(self):
        """All of the current project: the full code of a text project, the
        list of blocks (in order) of a Blocks project."""
        return clean(self.code()) if self.is_text() else block_types(self.workspace_xml())

    def workspace_xml(self) -> str:
        """The same text VEXcode writes in a saved Blocks project."""
        return self.page.evaluate(
            "() => Blockly.Xml.domToText(Blockly.Xml.workspaceToDom(Blockly.getMainWorkspace()))")

    def code(self) -> str:
        """The full code. The page only holds the lines on screen, so this
        selects everything and asks the editor for its copy text -- without
        the computer's clipboard, which two runs at a time would share."""
        self.page.locator(".monaco-editor textarea.inputarea").first.focus()
        self.page.keyboard.press("Control+a")
        text = self.page.evaluate("""() => {
            const data = new DataTransfer();
            document.activeElement.dispatchEvent(
                new ClipboardEvent('copy', {clipboardData: data, bubbles: true, cancelable: true}));
            return data.getData('text/plain');
        }""")
        self.page.keyboard.press("Control+End")
        return text

    def file_content(self, name: str):
        """The same as content(), read from a saved file."""
        project = self.files.project(name)
        return block_types(project["workspace"]) if project.get("mode") == "Blocks" else clean(project["textContent"])

    def file_name(self, name: str, kind: Optional[str] = None) -> str:
        return name + self.site.extensions[kind or self.kind]

    # --- Changing it --------------------------------------------------------
    def focus_project(self):
        """Put the keyboard in the code / on the Blocks workspace."""
        if self.is_text():
            self.page.locator(".monaco-editor .view-lines").first.click()
            self.page.keyboard.press("Control+End")
        else:
            self._click_workspace()

    def _click_workspace(self):
        # A raw mouse click on an empty spot.
        box = self.page.locator(".blocklySvg").first.bounding_box()
        self.page.mouse.click(box["x"] + box["width"] * 0.75, box["y"] + box["height"] * 0.7)

    def edit(self):
        """Change the project: a new comment line, or one more block. Returns
        the project's new content."""
        self._edits += 1
        if self.is_text():
            self.type_code(f"{COMMENT[self.kind]}change {self._edits}")
        else:
            before = len(self.content())
            if self._duplicate_first_hat():
                self._drop_duplicate(before)
            else:
                self._drag_block_from_list()
            wait_until(lambda: len(self.content()) > before, 5, "The new block didn't appear")
        return self.content()

    def _drop_duplicate(self, before: int):
        """A duplicated block follows the mouse until the next click. Click
        only once it does: a click that comes too early leaves the block on
        the mouse, and the next click outside the workspace deletes it. (If
        VEXcode redraws at that moment the copy is put down by itself.)"""
        box = self.page.locator(".blocklySvg").first.bounding_box()
        x, y = box["x"] + box["width"] * 0.75, box["y"] + box["height"] * 0.7
        moving = self.page.locator(".blocklyDragging")

        def follows():
            self.page.mouse.move(x - 20, y - 20)
            self.page.mouse.move(x, y)
            return moving.count() > 0
        try:
            wait_until(follows, 3, "The duplicated block didn't follow the mouse")
        except AssertionError:
            if len(self.content()) > before:
                return
            raise
        self.page.mouse.click(x, y)
        wait_until(lambda: moving.count() == 0, 5, "The duplicated block didn't drop")

    def _drag_block_from_list(self):
        """Drag the first block of the block list to an empty spot."""
        block = self.page.locator(".blocklyFlyout .blocklyDraggable .blocklyText").first.bounding_box()
        box = self.page.locator(".blocklySvg").first.bounding_box()
        self.page.mouse.move(block["x"] + 5, block["y"] + block["height"] / 2)
        self.page.mouse.down()
        self.page.mouse.move(box["x"] + box["width"] * 0.75, box["y"] + box["height"] * 0.7, steps=12)
        self.page.mouse.up()

    def blocks_are_hidden(self) -> bool:
        """The project's first block lies under the block list."""
        return self.page.evaluate("""() => {
            const first = Blockly.getMainWorkspace().getTopBlocks(true)[0].getSvgRoot().getBoundingClientRect();
            return first.left < document.querySelector('.blocklyFlyout').getBoundingClientRect().right;
        }""")

    def _duplicate_first_hat(self) -> bool:
        """Right-click "when started" > Duplicate. False if that can't be
        done: some examples don't allow it for that block (GO), and on 123
        an opened project lies under the block list (FT-59)."""
        # Just after the workspace appears, it can redraw and close the
        # right-click menu before the click lands -- then right-click again.
        for attempt in range(3):
            try:
                self.page.get_by_text("when started", exact=True).first.click(button="right", timeout=3000)
                self.page.locator(".blocklyMenuItem", has_text="Duplicate").first.click(timeout=3000)
                return True
            except PlaywrightTimeoutError:
                if self.blocks_are_hidden():
                    return False
                if self.page.locator(".blocklyMenuItem").count():    # a menu without Duplicate
                    self.page.keyboard.press("Escape")
                    return False
                if attempt == 2:
                    raise

    def type_code(self, line: str):
        self.focus_project()
        self.page.keyboard.type("\n" + line)
        wait_until(lambda: line in self.visible_code(), 5, f"{line!r} didn't appear in the editor")

    def visible_code(self) -> str:
        return self.page.evaluate("""() => [...document.querySelectorAll('.monaco-editor .view-lines .view-line')]
            .map(l => l.textContent.replace(/\\u00a0/g, ' ')).join('\\n')""")

    # --- Save / Open --------------------------------------------------------
    def save(self, name: str) -> str:
        """File > Save with this name typed in the save window. Returns the
        file name, e.g. "Test.v5python"."""
        return self._save_with("Save", name)

    def save_as(self, name: str) -> str:
        return self._save_with("Save As", name)

    def _save_with(self, item: str, name: str) -> str:
        file = self.file_name(name)
        self.files.next_save(file)
        self.choose(item)
        self.expect_saved_as(name)
        return file

    def write_now(self):
        """Ctrl+S: VEXcode writes the file at once. (By itself it writes a
        text project about 5 s after a change, a Blocks project about 55 s.)"""
        self.focus_project()
        self.page.keyboard.press("Control+s")

    def have_file(self, kind: str) -> tuple:
        """Put this product's sample project of this type on the "disk" and
        pick it in the next open window. Returns (name, content)."""
        fixture = self.site.fixture(kind)
        self.files.put(fixture.name, fixture.read_text(encoding="utf-8"))
        self.files.next_open(fixture.name)
        return fixture.stem, self.file_content(fixture.name)

    def current_slot(self) -> int:
        return int(self.page.locator(".slot_number").inner_text())

    def choose_slot(self, number: int):
        self.page.locator(".slot_number").click()
        self.page.locator("#slot_menu.active .option").filter(has_text=re.compile(rf"^\s*{number}\s*$")).click()
        expect(self.page.locator(".slot_number")).to_have_text(str(number), timeout=5000)

    def open_recent_menu(self):
        self.choose("Open Recent")
        expect(self.recent_menu).to_be_visible(timeout=5000)

    def recent_projects(self) -> list:
        """File > Open Recent: the file names, top to bottom."""
        self.open_recent_menu()
        names = [t.strip() for t in self.recent_menu.locator(".option").all_inner_texts()]
        self.close_menu()
        return [n for n in names if n != "No Recent Projects"]

    def choose_recent(self, file: str):
        self.open_recent_menu()
        self.highlight_and_click(self.recent_menu.locator(".option").filter(has_text=file).first)

    # --- Other items ----------------------------------------------------------
    def open_examples(self, kind: Optional[str] = None):
        from pages.open_examples_page import OpenExamplesPage   # avoids a circular import
        self.choose("Open Examples")
        examples = OpenExamplesPage(self.page, self.site, kind or self.kind)
        examples.expect_visible()
        return examples

    def open_whats_new(self) -> WhatsNewDialog:
        # The auto-close for the popup stays on during the menu clicks (the
        # popup could block them) and is off once the window is open.
        self.choose("What's New")
        self.stop_auto_dismissing_whats_new()
        dialog = WhatsNewDialog(self.page)
        dialog.expect_visible()
        return dialog

    def open_about(self) -> AboutPanel:
        self.choose("About")
        panel = AboutPanel(self.page)
        panel.expect_visible()
        return panel

    def capture_save_status_transitions(self, action) -> list:
        """Run `action` and return every text the save status showed."""
        self.page.evaluate("""() => {
            const el = document.querySelector('.project_saving_status');
            window.__vexStatus = [el.innerText];
            window.__vexStatusObserver = new MutationObserver(() => window.__vexStatus.push(el.innerText));
            window.__vexStatusObserver.observe(el, {characterData: true, childList: true, subtree: true});
        }""")
        action()
        self.expect_saved_status("Saved")
        return self.page.evaluate("() => { __vexStatusObserver.disconnect(); return __vexStatus; }")

    # --- Checks -----------------------------------------------------------------
    def _looks_new(self, kind: str, state: Optional[dict] = None) -> bool:
        if (state or self.state()) != {"name": self.NEW_PROJECT_NAME, "status": "Not Saving",
                                       "text": kind != "blocks", "window": ""}:
            return False
        content = self.content()
        if kind in self._empty:
            return content == self._empty[kind]
        if kind == "blocks":
            return len(content) == 1
        return self.site.text_markers[kind] in content and self.BOILERPLATE_HEADER in content \
            and not re.search(r"(#|//) change \d", content)

    def expect_new_project(self, kind: str):
        """An empty project of this type: default name, not saved, only the
        start code / the one "when started" block."""
        wait_until(lambda: self._looks_new(kind), 15, lambda: (
            f"Expected a new, empty {kind} project. Got: {self.describe()}"
            + ("\n" + difference(self._empty[kind], self.content())
               if kind in self._empty and self.is_text() == (kind != "blocks") else "")))
        self._empty.setdefault(kind, self.content())
        self.kind = kind

    def expect_opened(self, name: str, content, kind: str):
        """This project is on screen, with exactly this code / these blocks."""
        wait_until(lambda: self.state() == {"name": name, "status": "Saved", "text": kind != "blocks", "window": ""}, 15,
                   lambda: f"Expected the {kind} project {name!r} to open. Got: {self.describe()}")
        self.kind = kind
        self.expect_content(content)

    def expect_example_opened(self, name: str):
        """An example is on screen: a never-saved project whose code (or
        yellow note) names the example."""
        wait_until(lambda: self.state() == {"name": self.NEW_PROJECT_NAME, "status": "Not Saving",
                                            "text": self.kind != "blocks", "window": ""}
                   and not self.page.locator("#scene_back_button").is_visible(), 15,
                   lambda: f"Expected the example {name!r} to open. Got: {self.describe()}")
        if self.kind == "blocks":
            from pages.open_examples_page import OpenExamplesPage
            example = OpenExamplesPage(self.page, self.site)
            wait_until(lambda: example.get_yellow_note_project_name() == name, 10, lambda: (
                f"Expected the example {name!r}, its note says {example.get_yellow_note_project_name()!r}"))
        else:
            wait_until(lambda: name in self.content(), 10, lambda: f"The code doesn't name the example {name!r}:\n{self.content()[:800]}")

    def expect_content(self, content, why: str = "The project on screen isn't the expected one"):
        wait_until(lambda: self.content() == content, 10, lambda: f"{why}.\n{difference(content, self.content())}")

    def expect_file(self, file: str, content, timeout: float = 5, why: str = "The saved file is not right"):
        """The file on disk holds exactly this project."""
        wait_until(lambda: self.files.read(file) and self.file_content(file) == content, timeout, lambda: (
            f"{why}: {file!r} after {timeout:.0f} s.\n"
            + (difference(content, self.file_content(file)) if self.files.read(file) else "It is missing or empty.")))

    def expect_saved_as(self, name: str):
        def saved():
            now = self.state()
            return (now["name"], now["status"], now["window"]) == (name, "Saved", "")
        wait_until(saved, 10, lambda: f"Expected the project to be saved as {name!r}. Got: {self.describe()}")

    def expect_saved_status(self, status: str):
        expect(self.saved_indicator).to_have_text(status, timeout=10000)

    def expect_unsaved(self, content):
        """Still the same never-saved project."""
        self.expect_no_window()
        expect(self.project_name_field).to_have_value(self.NEW_PROJECT_NAME)
        self.expect_saved_status("Not Saving")
        self.expect_content(content, "The unsaved work changed")

    def expect_no_window(self):
        wait_until(lambda: not self.window_text(), 5, lambda: f"A window is open: {self.window_text()!r}")

    def expect_message(self, text: str):
        wait_until(lambda: text in self.window_text(), 10, lambda: (
            f"Expected the message {text!r}. Got: {self.window_text() or 'no message'}"))

    def close_message(self):
        self.window_button("OK").click()
        self.expect_no_window()

    def expect_save_windows(self, count: int):
        """How many times VEXcode opened the save window in this test."""
        wait_until(lambda: len(self.files.save_windows()) >= count, 5, lambda: (
            f"Expected {count} save window(s), got {self.files.save_windows()}"))
        assert len(self.files.save_windows()) == count, (
            f"Expected {count} save window(s), got {self.files.save_windows()}")

    def expect_open_windows(self, count: int):
        wait_until(lambda: self.files.open_windows() >= count, 5, lambda: (
            f"Expected {count} open window(s), got {self.files.open_windows()}"))
        assert self.files.open_windows() == count, f"Expected {count} open window(s), got {self.files.open_windows()}"

    def describe(self) -> str:
        """What is on screen, for failure messages."""
        now = self.state()
        return (f"{'text' if now['text'] else 'Blocks'} project {now['name']!r}, status {now['status']!r}, "
                + (f"window: {now['window'][:200]!r}" if now["window"] else "no window"))


def clean(code: str) -> str:
    """Line ends and empty lines at the end don't count."""
    return code.replace("\r\n", "\n").replace("\u00a0", " ").strip()


def block_types(workspace_xml: str) -> list:
    """Every block's type, in order -- a Blocks project's content."""
    return re.findall(r'<(?:block|shadow) type="([^"]+)"', workspace_xml)


def difference(expected, actual) -> str:
    """Only the lines that differ."""
    rows = lambda c: c.split("\n") if isinstance(c, str) else list(c)
    lines = [l for l in difflib.unified_diff(rows(expected), rows(actual), "expected", "actual", lineterm="", n=0)]
    return "\n".join(lines[:40])
