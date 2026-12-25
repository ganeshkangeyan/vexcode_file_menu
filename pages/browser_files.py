"""
Real project files for the Save / Open tests, without the Windows file window.

VEXcode saves and opens through the browser's own file windows
(showSaveFilePicker / showOpenFilePicker). Those are Windows windows that no
browser test can click, so only the *window* is replaced here: the test says
which file name the "user" picks. Everything after that is real -- VEXcode
gets a genuine FileSystemFileHandle and writes and reads an actual file. The
files live in the test browser's private storage (navigator.storage), so
nothing lands in the user's Documents folder and each browser starts empty.

Because the handles are real, automatic saving, Open Recent and "the file was
deleted" work exactly as for a user, and a test can read back what VEXcode
really wrote.
"""
import json
from typing import Optional

from playwright.sync_api import Page

CANCEL = "\0cancel"   # next_save(CANCEL): the user closes the save window

_SCRIPT = r"""
(() => {
  const t = window.__vexFiles = {saveName: null, openName: null, saves: [], opens: 0, fail: false, delay: 0};
  // What Chrome reports when the user closes the window. VEXcode compares
  // the message: any other text shows "An unexpected error occurred".
  const cancelled = () => new DOMException('The user aborted a request.', 'AbortError');
  const folder = () => navigator.storage.getDirectory();
  window.showSaveFilePicker = async (options) => {
    t.saves.push((options && options.suggestedName) || '');
    if (t.saveName === '\0cancel') throw cancelled();
    return (await folder()).getFileHandle(t.saveName || t.saves.at(-1), {create: true});
  };
  window.showOpenFilePicker = async () => {
    t.opens++;
    if (!t.openName) throw cancelled();
    return [await (await folder()).getFileHandle(t.openName)];
  };
  if (window.FileSystemFileHandle) {
    const create = FileSystemFileHandle.prototype.createWritable;
    FileSystemFileHandle.prototype.createWritable = async function (...args) {
      if (t.fail) throw new DOMException(
        'The request is not allowed by the user agent or the platform in the current context.', 'NotAllowedError');
      const w = await create.apply(this, args);
      if (t.delay) {
        const close = w.close.bind(w);
        w.close = async () => { await new Promise(r => setTimeout(r, t.delay)); return close(); };
      }
      return w;
    };
  }
})();
"""


class BrowserFiles:
    def __init__(self, page: Page):
        self.page = page

    @staticmethod
    def install(page: Page):
        """Must run BEFORE page.goto()."""
        page.add_init_script(_SCRIPT)

    # --- What the user picks in the file window ---------------------------
    def next_save(self, name: Optional[str]):
        """File name typed in the save window (None = the name VEXcode
        suggests, CANCEL = the window is closed)."""
        self.page.evaluate("n => { __vexFiles.saveName = n; }", name)

    def next_open(self, name: Optional[str]):
        """File chosen in the open window (None = the window is closed)."""
        self.page.evaluate("n => { __vexFiles.openName = n; }", name)

    def save_windows(self) -> list:
        """The name VEXcode suggested in every save window so far."""
        return self.page.evaluate("__vexFiles.saves")

    def open_windows(self) -> int:
        return self.page.evaluate("__vexFiles.opens")

    # --- Trouble ----------------------------------------------------------
    def block_writing(self, on: bool):
        """Every write is refused, like a read-only folder or a removed USB drive."""
        self.page.evaluate("on => { __vexFiles.fail = on; }", on)

    def slow_writing(self, ms: int):
        self.page.evaluate("ms => { __vexFiles.delay = ms; }", ms)

    def allow_everything(self):
        """Writing works again and nothing is picked in the next window."""
        self.page.evaluate("() => { Object.assign(__vexFiles, {saveName: null, openName: null, fail: false, delay: 0}); }")

    # --- The files --------------------------------------------------------
    def put(self, name: str, content: str):
        self.page.evaluate("""async ([name, text]) => {
            const h = await (await navigator.storage.getDirectory()).getFileHandle(name, {create: true});
            const w = await h.createWritable(); await w.write(text); await w.close();
        }""", [name, content])

    def read(self, name: str) -> Optional[str]:
        """The file's text, or None if there is no such file."""
        return self.page.evaluate("""async (name) => {
            try {
                const h = await (await navigator.storage.getDirectory()).getFileHandle(name);
                return await (await h.getFile()).text();
            } catch (e) { return null; }
        }""", name)

    def project(self, name: str) -> dict:
        """The saved project as VEXcode wrote it (JSON)."""
        text = self.read(name)
        assert text, f"{name!r} was not saved (the file is {'empty' if text == '' else 'missing'})"
        return json.loads(text)

    def names(self) -> list:
        return self.page.evaluate("""async () => {
            const names = [];
            for await (const n of (await navigator.storage.getDirectory()).keys()) names.push(n);
            return names;
        }""")

    def delete(self, name: str):
        self.page.evaluate("async n => (await navigator.storage.getDirectory()).removeEntry(n)", name)

    def reset(self):
        """No files, no Open Recent list, no choices left from an earlier test."""
        self.page.evaluate("""async () => {
            Object.assign(__vexFiles, {saveName: null, openName: null, saves: [], opens: 0, fail: false, delay: 0});
            const dir = await navigator.storage.getDirectory(), names = [];
            for await (const n of dir.keys()) names.push(n);
            for (const n of names) await dir.removeEntry(n);
            if (!(await indexedDB.databases()).some(d => d.name === 'project-storage-db')) return;
            const db = await new Promise((ok, no) => {
                const q = indexedDB.open('project-storage-db'); q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); });
            if (db.objectStoreNames.contains('recent-projects-store')) await new Promise((ok, no) => {
                const tx = db.transaction('recent-projects-store', 'readwrite');
                tx.objectStore('recent-projects-store').clear(); tx.oncomplete = ok; tx.onerror = () => no(tx.error); });
            db.close();
        }""")
