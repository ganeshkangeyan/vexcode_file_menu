"""
Shared fixtures for the VEXcode File menu suite.

Headed Chromium by default (Cloudflare in front of the VEXcode sites blocks
headless Chrome -- see README). The same tests run on every product
(--base-url, or --sites for several) and on every project type: Blocks,
Python, C++.

Which tests run:  -m <area>, --project=blocks|python|cpp, --cases / --skip-cases.

One VEXcode tab is shared by the tests of a run, because loading the site
takes longer than most tests. file_menu.start(...) gives every test an
untouched project, no files and an empty Open Recent list. After a failed
test, and for tests marked fresh_page, a new browser profile is opened.
"""
import base64
import os

import pytest

import sign_in
from kinds import KINDS
from pages.base_page import BasePage
from pages.browser_files import BrowserFiles
from pages.file_menu_page import FileMenuPage
from sites import SiteConfig, site_for_url

# The live Feedback server. A browser switch, so no test can ever reach it.
BLOCK_FEEDBACK_SERVER = "--host-resolver-rules=MAP *feedback*.vexcode.cloud ~NOTFOUND"


# --- Browser / context configuration -----------------------------------

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args, pytestconfig):
    # --slowmo is pytest-playwright's own built-in flag (default 0). We
    # raise that default to 500ms so a human watching the headed browser
    # can actually follow along, but an explicit --slowmo=N still wins.
    # Note: because pytest-playwright's default is 0 (not None), we can't
    # tell "user didn't pass --slowmo" apart from "user passed --slowmo=0"
    # -- if you genuinely want zero delay, use --slowmo=1.
    slow_mo = pytestconfig.getoption("--slowmo") or int(os.environ.get("VEX_SLOWMO", 500))
    # Headed by default; VEX_HEADLESS=1 runs headless (e.g. Jenkins/CI).
    headless = os.environ.get("VEX_HEADLESS", "0").lower() in ("1", "true", "yes")
    BasePage.watching = slow_mo > 50     # highlights and pauses only help a person
    return {
        **browser_type_launch_args,
        "headless": headless,
        "slow_mo": slow_mo,  # ms pause before every Playwright action -- see --slowmo
        "args": [*browser_type_launch_args.get("args", []), BLOCK_FEEDBACK_SERVER],
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1600, "height": 900}}


# --- CLI / env options ---------------------------------------------------

def pytest_addoption(parser):
    parser.addoption(
        "--sites",
        action="store",
        default=None,
        help="Comma-separated list of site base URLs to run the ENTIRE "
             "suite against, once per site -- e.g. "
             "'https://codev5.vex.com/,https://codeexp.vex.com/'. Falls "
             "back to the VEX_SITES env var. If neither is set, behaves "
             "exactly as before: a single run against --base-url (see "
             "pytest.ini). Use this when the same File menu test cases "
             "need to be verified across multiple VEX product sites that "
             "share this UI.",
    )
    parser.addoption(
        "--site",
        action="store",
        default=None,
        help="Which VEXcode product the site under test is: v5, 123, go, exp "
             "or iq. Falls back to the VEX_SITE env var. Only needed for a "
             "test build whose URL doesn't show it (e.g. "
             "codev5-staging.vex.com, an IP, a preview host) -- production "
             "hosts and their subdomains (staging.codev5.vex.com) are "
             "recognised automatically.",
    )
    parser.addoption(
        "--project", action="store", default=None,
        help="Project types to test: blocks, python, cpp or a comma list. Falls back to "
             "VEX_PROJECT. A test that goes from one type to another counts as the type it starts in.",
    )
    parser.addoption(
        "--cases", action="store", default=None,
        help="Run only these case IDs, e.g. FT-05,FT-09a (see TEST_CASES.md). Falls back to VEX_CASES.",
    )
    parser.addoption(
        "--skip-cases", action="store", default=None,
        help="Leave these case IDs out. Falls back to VEX_SKIP_CASES.",
    )


def _list_option(config, name: str) -> list:
    raw = config.getoption(f"--{name}") or os.environ.get("VEX_" + name.upper().replace("-", "_")) or ""
    return [x.strip() for x in raw.split(",") if x.strip()]


def pytest_collection_modifyitems(config, items):
    kinds = [k.lower() for k in _list_option(config, "project") if k.lower() != "all"]
    only = {c.upper() for c in _list_option(config, "cases")}
    skip = {c.upper() for c in _list_option(config, "skip-cases")}
    if set(kinds) - set(KINDS):
        raise pytest.UsageError(f"--project: use {', '.join(KINDS)} -- not {', '.join(set(kinds) - set(KINDS))}")
    ids = {item: {c.upper() for m in item.iter_markers("case") for c in m.args} for item in items}
    unknown = (only | skip) - set().union(*ids.values()) if items else set()
    if unknown:
        raise pytest.UsageError(f"No test has the case ID {', '.join(sorted(unknown))} (see TEST_CASES.md)")
    keep = [i for i in items
            if (not kinds or any(i.get_closest_marker(k) for k in kinds))
            and (not only or ids[i] & only) and not ids[i] & skip]
    config.hook.pytest_deselected(items=[i for i in items if i not in set(keep)])
    items[:] = keep


def _requested_sites(config) -> list:
    raw = config.getoption("--sites") or os.environ.get("VEX_SITES")
    if not raw:
        return []
    return [s.strip().rstrip("/") + "/" for s in raw.split(",") if s.strip()]


def pytest_generate_tests(metafunc):
    """When --sites / VEX_SITES lists more than one URL, parametrize the
    `base_url` fixture (the one pytest-playwright's `page` fixture reads
    to resolve page.goto("/")) across all of them, so every test that uses
    `file_menu` (and therefore `page` and therefore `base_url`) runs once
    per site automatically -- no test code changes needed. With zero or one
    site configured this is a no-op and --base-url behaves as always.
    """
    if "base_url" not in metafunc.fixturenames:
        return
    sites = _requested_sites(metafunc.config)
    if len(sites) > 1:
        metafunc.parametrize("base_url", sites, scope="session")


# --- App-specific fixtures ------------------------------------------------

@pytest.fixture
def site(base_url, pytestconfig) -> SiteConfig:
    """The per-site settings (extensions, languages, examples, fixtures)
    for whichever site this test is running against -- see sites.py.
    --site / VEX_SITE overrides the product for a test-build URL."""
    override = pytestconfig.getoption("--site") or os.environ.get("VEX_SITE")
    return site_for_url(base_url, override)


def _site_has(site: SiteConfig, feature: str) -> bool:
    if feature == "language_dialog":
        return site.language_dialog
    if feature == "arm":
        return bool(site.arm_extensions)
    if feature == "slots":
        return site.has_slots
    return site.supports(feature)  # "blocks" / "python" / "cpp"


@pytest.fixture(autouse=True)
def _apply_markers(request):
    """requires(...) skips a test on products without that feature.
    known_bug(...) marks a problem reported to VEX: the test is expected to
    fail, and the run turns red when it starts to pass (the bug is fixed).
    With site="123" it is expected to fail only on that product."""
    if "base_url" not in request.fixturenames:
        return
    node, site = request.node, request.getfixturevalue("site")
    for m in node.iter_markers("requires"):
        for feature in m.args:
            if not _site_has(site, feature):
                pytest.skip(f"{site.product} has no {feature}")
    for m in node.iter_markers("known_bug"):
        if m.kwargs.get("site", site.key) == site.key:
            node.add_marker(pytest.mark.xfail(reason=m.args[0], strict=True, raises=AssertionError))


@pytest.fixture(scope="session")
def _shared_pages():
    pages = {}      # base_url -> FileMenuPage
    yield pages
    for fm in pages.values():
        _close(fm)


@pytest.fixture(scope="session")
def _noted() -> set:
    return set()        # sites whose version is already in the report


def _close(fm):
    try:
        fm.page.context.close()
    except Exception:
        pass    # already closed or crashed


def _open_vexcode(browser, context_args, base_url, site) -> FileMenuPage:
    page = browser.new_context(**context_args, **sign_in.context_args(base_url)).new_page()
    page.set_default_timeout(15000)
    try:
        BrowserFiles.install(page)              # before goto
        sign_in.open_page(page, base_url)
        fm = FileMenuPage(page, site)
        fm.wait_until_loaded()
        fm.close_startup_whats_new()
        return fm
    except Exception:
        page.context.close()
        raise



def _note_version(record, site, page):
    """The VEXcode version under test, for the JUnit report."""
    version = page.evaluate("() => Object.entries(localStorage).find(([k]) => /version$/i.test(k))?.[1] || ''")
    record("vexcode_version", f"{site.key} {version}")


@pytest.fixture
def file_menu(request, browser, browser_context_args, base_url, site, _shared_pages, _noted,
              record_testsuite_property) -> FileMenuPage:
    """VEXcode, ready for file_menu.start("blocks" / "python" / "cpp")."""
    own_page = request.node.get_closest_marker("fresh_page") or os.environ.get("VEX_FRESH_PAGE") == "1"
    fm = None if own_page else _shared_pages.pop(base_url, None)
    if fm is not None:
        try:
            fm.close_everything()
        except Exception:
            _close(fm)
            fm = None
    if fm is None:
        fm = _open_vexcode(browser, browser_context_args, base_url, site)
        if base_url not in _noted:
            _noted.add(base_url)
            _note_version(record_testsuite_property, site, fm.page)
    request.node.file_menu = fm
    yield fm
    if own_page or getattr(request.node, "failed", True) or fm.page.is_closed():
        _close(fm)
    else:
        _shared_pages[base_url] = fm


# --- Screenshot-on-failure for the pytest-html report ----------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On a failed test, grab a screenshot of whatever the browser was
    showing at the moment of failure and embed it directly in the
    pytest-html report (run with --html=report.html --self-contained-html).

    Fires for the setup and "call" phases (fixture setup, e.g. the site
    loading, and the test body -- not teardown) and only when they failed -- a passing test gets no
    screenshot, keeping the report small.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        item.failed = call.excinfo is not None      # the file_menu fixture then drops this page

    # Setup too: a site that never finished loading (slow, or a Cloudflare
    # check page) fails in the file_menu fixture, and the picture is the
    # quickest way to tell which.
    if report.when not in ("setup", "call") or not report.failed:
        return

    fm = getattr(item, "file_menu", None)
    if fm is None:
        return
    page = fm.page

    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is None:
        return  # --html wasn't passed this run -- nothing to attach to

    try:
        screenshot_bytes = page.screenshot(full_page=True)
    except Exception:
        return  # page may already be closed/crashed -- don't mask the real failure

    screenshot_b64 = base64.b64encode(screenshot_bytes).decode("ascii")
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.image(screenshot_b64, mime_type="image/png"))
    report.extras = extras
