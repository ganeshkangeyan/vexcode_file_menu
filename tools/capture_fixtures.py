"""
Record real project files from a VEXcode site, for the Open tests.

    python tools/capture_fixtures.py [--text-only] https://codeiq.vex.com/ [more sites...]

Every product opens only its own files, so each has its own set in
tests/fixtures/<site key>/. They are VEXcode's own example programs:
the first Blocks example, and the Python / C++ examples in TEXT_EXAMPLES
(--text-only leaves the Blocks file as it is). The files are read from the test browser's private storage (pages/browser_files.py);
nothing is saved on the site. manifest.json tells sites.py which file is which.

Runs headed: Cloudflare blocks headless Chrome on these sites (see README).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from pages.browser_files import BrowserFiles  # noqa: E402
from pages.file_menu_page import FileMenuPage  # noqa: E402
from sites import site_for_url  # noqa: E402

# Full programs that also have devices, so the Open tests compare real code.
# A product that isn't listed uses its first example.
TEXT_EXAMPLES = {
    ("iq", "python"): "Clawbot Controller with Events",
    ("iq", "cpp"): "Clawbot Controller with Events",
    ("exp", "python"): "Clawbot Controller with Events",
    ("exp", "cpp"): "Complex Decisions",
    ("go", "python"): "Turning Accurately",
}


def capture(url: str, text_only: bool = False):
    site = site_for_url(url)
    out = site.fixtures_dir
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "manifest.json"
    files = json.loads(manifest.read_text(encoding="utf-8"))["open"] if text_only else {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_context(viewport={"width": 1600, "height": 900}).new_page()
        BrowserFiles.install(page)
        page.goto(url, timeout=60000)
        fm = FileMenuPage(page, site)
        fm.watching = False
        fm.wait_until_loaded()
        fm.close_startup_whats_new()

        def keep(name: str) -> str:
            file = fm.save_as(name)
            (out / file).write_text(fm.files.read(file), encoding="utf-8")
            print(f"  {file}")
            return file

        for kind in site.text_languages if text_only else site.extensions:
            fm.start(kind)
            examples = fm.open_examples()
            wanted = TEXT_EXAMPLES.get((site.key, kind))
            name = (examples.open_project_by_index(examples.card_names().index(wanted)) if wanted
                    else examples.choose_project())
            fm.expect_example_opened(name)
            # A period in a file name is refused by VEXcode in some versions
            files[kind] = keep(name.replace(".", " "))
        browser.close()

    manifest.write_text(json.dumps({"site": url, "open": files}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    urls = [a for a in sys.argv[1:] if a != "--text-only"]
    if not urls:
        raise SystemExit(__doc__)
    for site_url in urls:
        print(site_url)
        capture(site_url, text_only="--text-only" in sys.argv)
