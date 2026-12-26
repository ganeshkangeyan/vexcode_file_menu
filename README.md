# VEXcode — File Menu Regression Suite

Playwright + pytest. One set of tests for the File menu of every VEXcode web
product and every project type:

| Site | Product | Blocks | Python | C++ |
|---|---|---|---|---|
| `https://codev5.vex.com/` (default) | VEXcode V5 | ✅ | ✅ | ✅ |
| `https://codeiq.vex.com/` | VEXcode IQ | ✅ | ✅ | ✅ |
| `https://codeexp.vex.com/` | VEXcode EXP | ✅ | ✅ | ✅ |
| `https://codego.vex.com/` | VEXcode GO | ✅ | ✅ | — |
| `https://code123.vex.com/` | VEXcode 123 | ✅ | — | — |

[`TEST_CASES.md`](TEST_CASES.md) lists every case with its ID. What differs per
product lives in [`sites.py`](sites.py).

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Run

```bash
pytest
```

Choose what runs:

```bash
pytest --project=python                 # only Python projects (blocks, python, cpp, or a comma list)
pytest -m open                          # one area of the File menu
pytest --cases=FT-05,FT-09a             # only these cases
pytest --skip-cases=FT-42               # everything else
```

A test that changes from one project type to another counts as the type it
**starts** in.

Runs headed Chromium. **Headless does not work against the live VEX sites**:
Cloudflare serves headless Chrome a "Performing security verification" page.
On a Linux CI agent use `xvfb-run`, or ask the VEX web team to allow-list the
test runner. Do not disguise headless Chrome to get past the check.

`VEX_SLOWMO=<ms>` sets the pause between actions (default 500 ms so a human
can follow along; use `VEX_SLOWMO=1` for unattended
runs: it also switches off the highlights and pauses that only help a person).

## Running against a test build

Point `--base-url` at the build -- nothing else in the suite is tied to
production:

```bash
pytest --base-url=https://staging.codev5.vex.com/
```

The suite also needs to know *which product* the build is, to load its
settings from `sites.py`. A production host or any subdomain of it
(`staging.codev5.vex.com`, `test.code123.vex.com`) is recognised
automatically. For any other URL, name the product with `--site` (or the
`VEX_SITE` env var) -- one of `v5`, `123`, `go`, `exp`, `iq`:

```bash
pytest --base-url=https://codev5-staging.vex.com/ --site=v5
VEX_SITE=iq pytest --base-url=http://10.0.0.5:8080/
```

Without it, an unrecognised URL stops the run straight away with a message
saying to pass `--site`.

**A test site that asks for a username and password** (such as `https://test-codeexp.vex.com/`): create `vexcode_test_sites.env` in your user folder (`C:\Users\<you>\`) with the two lines below. Runs from a terminal and from Jenkins on the same account use it. Never put it in Git.

```
VEX_SITE_USER=
VEX_SITE_PASSWORD=
```

### Are the test build's examples the same as production?

Case FT-17 opens File > Open Examples on the build under test, reads every tab and every example name, and compares them with
`tests/fixtures/<site>/examples.json` (Blocks), `examples.python.json` and
`examples.cpp.json` -- snapshots of production's catalog. On a difference it fails and lists exactly what changed:

```
VEXcode 123 examples differ from the production baseline (https://code123.vex.com/, captured 2026-11-25):
  Tab missing: 'Motion' (1 examples)
  All: missing 'Fake Release Example'
  Sensing: missing 'Old Name Example'
  Sensing: added 'Avoiding Obstacles'
```

(Order on screen is ignored.) A difference on a test build may be intended
-- e.g. new examples for the upcoming release -- so read the list, don't
just re-run. The comparison uses a saved snapshot rather than opening
production in the same run, so the pipeline doesn't depend on production
being reachable, and results are repeatable.

**Refresh the snapshot from production after each release goes live:**

```bash
python tools/capture_examples.py https://codev5.vex.com/ https://code123.vex.com/ https://codego.vex.com/ https://codeexp.vex.com/ https://codeiq.vex.com/
```

It only reads the cards. Add `--project=python,cpp` to record only those.
Commit the updated files. Run only this check with `pytest --cases=FT-17`.

Run against another product, or several at once:

```bash
pytest --base-url=https://codeiq.vex.com/
pytest --sites="https://codev5.vex.com/,https://code123.vex.com/,https://codego.vex.com/,https://codeexp.vex.com/,https://codeiq.vex.com/"
# or
VEX_SITES="https://codev5.vex.com/,https://codeexp.vex.com/" pytest
```

With `--sites`, every test runs once per site.

## Per-site settings

[`sites.py`](sites.py) has one `SiteConfig` per product. Every value in it
was captured from the live site, not guessed:

| | V5 | 123 | GO | EXP | IQ |
|---|---|---|---|---|---|
| Blocks file | `.v5blocks` | `.123blocks` | `.goblocks` | `.expblocks` | `.iqblocks` |
| Python | `.v5python` | — | `.gopython` | `.exppython` | `.iqpython` |
| C++ | `.v5cpp` | — | — | `.expcpp` | `.iqcpp` |
| New Text Project | language dialog | not in menu | straight to Python | dialog, then *EXP Brain* | dialog |

Tests for a feature a product doesn't have are **skipped, not failed**, via
`@pytest.mark.requires("cpp")`: `blocks`, `python`, `cpp`, `language_dialog`,
`arm` (EXP 6-Axis Arm), `slots`.

### Fixture files per site

Each product only opens its own file types, so each has its own real project
files in `tests/fixtures/<key>/` (`v5/`, `123/`, `go/`, `exp/`, `iq/`). The
V5 ones were exported by hand; the others were produced by the app itself
with:

```bash
python tools/capture_fixtures.py https://codeiq.vex.com/
```

It saves built-in example programs (nothing is saved on the site) and writes a
`manifest.json` that `sites.py` reads. Which Python / C++ example each product
uses is in `TEXT_EXAMPLES` in that script; `--text-only` leaves the Blocks file
as it is. Re-run it if VEX changes a product's project format.

### Adding a new site

1. Add a `SiteConfig` to `SITES` in `sites.py` (open the site and check its
   extensions, File menu items and New Text Project flow).
2. `python tools/capture_fixtures.py https://<new site>/`
3. `python tools/capture_examples.py https://<new site>/`
4. Run the suite with `--base-url=https://<new site>/`.

No test code changes needed.

## Running a subset with markers

Every `tests/test_*.py` file carries a module-level `pytestmark` for its File
menu feature area (registered in `pytest.ini`, `--strict-markers` enabled so a
typo in `-m` fails loudly instead of silently matching nothing):

```bash
pytest -m save_as          # just File > Save As
pytest -m "about or whats_new"   # About + What's New only
pytest --markers            # list all registered markers with descriptions
```

Available markers: `menu`, `new_project`, `unsaved_changes`, `open`, `open_recent`,
`open_examples`, `save`, `save_as`, `whats_new`, `about`, and the project types
`blocks`, `python`, `cpp`.

## Running against other browsers

`pytest.ini` deliberately does **not** hardcode `--browser=chromium` in
`addopts` -- pytest-playwright's `--browser` flag is *additive*
(`action="append"`), not an override. Confirmed live (2026-08-25): with
`--browser=chromium` baked into `addopts`, passing another `--browser=...` on
the CLI ran the suite against **two** browser instances (`chromium0`/
`chromium1`) instead of replacing the default, and one of them crashed. With
nothing hardcoded, omitting `--browser` entirely gets pytest-playwright's own
default (Chromium) with zero flags, and passing exactly one `--browser=...`
on the CLI is the only browser that runs.

```bash
pytest                                              # Chromium (default)
pytest --browser=firefox                            # Firefox
pytest --browser=chromium --browser-channel=msedge   # Edge (Chromium engine, msedge channel)
```

**Known cross-browser limitations, confirmed live (2026-08-25/26) -- not bugs
in this suite:**

- **Firefox cannot run VEXcode V5 at all.** The app itself shows a real,
  intentional gate on load: `.black_vca_lightbox` containing *"Web-based
  VEXcode V5 is not supported on this browser. Please use Google Chrome to
  use the web-based VEXcode V5 site."* Every File-menu click after that just
  times out retrying against the permanent overlay -- confirmed by isolating
  the exact same test file on Chromium alone (3/3 passed) vs. Firefox alone
  (3/3 failed on the identical overlay). This is correct app behavior, not a
  suite defect. **Proposed follow-up test case** (not yet written): load the
  app in Firefox and assert the gate message appears -- turns this known
  limitation into an actual regression check instead of just a note.
- **Edge failed to launch in this environment.** `--browser=chromium
  --browser-channel=msedge` against the system-installed Edge
  (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`) produces
  `TargetClosedError: Target page, context or browser has been closed` --
  the process launches (has a PID) and exits immediately (`exitCode=0`), so
  it isn't a suite/selector problem. `playwright install msedge` refused to
  proceed non-destructively (it would require removing the existing system
  Edge installation first via `--force`, which was deliberately NOT run here
  since it would touch the machine's real, in-use browser). Unresolved --
  needs either a machine with a Playwright-managed Edge already present, or
  an explicit decision to `--force` reinstall.
## Jenkins

The repo has a ready `Jenkinsfile`. It sets up Python and calls
`tools/run_ci.py`, which runs the selected sites **two at a time** and writes one report set per site to `reports/`.

### Build parameters

| Parameter | Default (used by the nightly schedule) | Meaning |
|---|---|---|
| `SITES` | `all` | `all`, or a comma list of `v5, 123, go, exp, iq` |
| `TEST_URL` | *(empty)* | A test-build URL to run instead of production. Set `SITES` to exactly that product. |
| `BROWSER` | `chromium` | `chromium` or `msedge` (Firefox isn't offered: VEXcode refuses to run in it) |
| `MARKERS` | *(empty = everything)* | A pytest `-m` expression, e.g. `save or save_as` |
| `PROJECT` | `all` | Project type: `blocks`, `python`, `cpp` |
| `CASES` / `SKIP_CASES` | *(empty)* | Case IDs to run / to leave out, e.g. `FT-05,FT-09a` |

The schedule is weekday nights around 1 AM (`cron('H 1 * * 1-5')`) with the
defaults, so all five production sites in Chromium. The
Python and C++ tests of V5, IQ, EXP and GO take about 25 minutes (measured
2026-12-24); the Blocks tests add 6 to 10 minutes per product (all five
measured 2026-12-25).

### Results

- **Test Results** page: every test, prefixed by site (`v5.tests.test_open...`,
  `iq.tests.test_open...`), so the same test on different sites shows
  separately, with history across builds.
- **Build Artifacts**: `reports/<site>.html` (a screenshot embedded for every
  failure) and `reports/<site>.log` (full pytest output).
- **VEXcode version** under test: property `vexcode_version` in `reports/<site>.xml`.
- **Build status**: SUCCESS when everything passed; UNSTABLE when some
  tests failed; FAILED when a run couldn't happen at all (bad parameter, a
  marker that matches nothing, Python/browser setup broken).

### One-time setup

1. **Agent.** The browsers must run **headed**, because Cloudflare in front of the VEXcode
   sites blocks headless Chrome.
   - *Windows agent*: Python 3.10+ on PATH. Run the Jenkins agent in a
     logged-in desktop session (e.g. auto-logon + agent started at login),
     **not** as a Windows service: a service has no desktop to draw the
     browser on.
   - *Linux agent*: Python 3.10+, `apt-get install xvfb`, and once as root
     `python3 -m playwright install-deps chromium`. The Jenkinsfile runs
     the tests inside `xvfb-run` (a virtual screen) automatically.
   - For `BROWSER=msedge`, Microsoft Edge must be installed on the agent.
   - Give that agent the label **`vexcode-ui`** (or change `agent { label ... }`
     in the Jenkinsfile).

   The alternative to headed runs is asking VEX to allow-list the agent's IP
   in Cloudflare, then setting `VEX_HEADLESS=1` in the Jenkinsfile's
   `environment` block. Don't try to disguise headless Chrome as a real
   browser.
2. **Job.** New Item → *Pipeline* → "Pipeline script from SCM" → Git, this repo,
   branch `main`, script path `Jenkinsfile`. Add credentials if the repo is
   private.
3. **Parameters.** Click *Build Now* once. Jenkins only learns the parameters
   and the schedule from the Jenkinsfile after its first run, so that run
   uses the defaults. *Build with Parameters* appears afterwards.

Plugins used: Pipeline, Git, JUnit (all in Jenkins' suggested set).

### Same thing from a terminal

```bash
python tools/run_ci.py                                    # all sites
python tools/run_ci.py --sites=v5,iq --markers="save or save_as"
python tools/run_ci.py --sites=v5 --test-url=https://codev5-staging.vex.com/
python tools/run_ci.py --browser=msedge
python tools/run_ci.py --project=python,cpp --parallel=1  # one site after another
```

Or call pytest directly, as in the sections above, for one-off runs.

## Project layout

```
conftest.py               options (--project, --cases, --site...), the file_menu fixture, screenshots
kinds.py                  project types: how one test covers Blocks, Python and C++
sites.py                  what differs per product
pages/
  file_menu_page.py       FileMenuPage: start(), edit(), save(), content(), expect_...; the windows
  open_examples_page.py   the examples screen
  browser_files.py        real files instead of the Windows file window
  base_page.py            shared helpers
tests/test_*.py           one file per File menu area
tests/fixtures/<site>/    real project files and the recorded example lists
tools/run_ci.py           runs several products, one report each
tools/capture_*.py        record fixtures / example lists again
```

## How a test works

```python
@pytest.mark.case("FT-05")
@all_kinds                                    # runs for Blocks, Python and C++
def test_save_new_project(file_menu, site, kind):
    """FT-05: Save on a new project ..."""
    file_menu.start(kind)                     # untouched new project, no files, empty Recent list
    content = file_menu.edit()                # one more block / one more comment line
    file = file_menu.save("My First Project")
    file_menu.expect_file(file, content)      # the file on disk holds exactly this project
```

- **A test fails** when the expected result doesn't appear within its time
  limit. The message says what was expected and what was on screen; the HTML
  report has a screenshot. The other tests still run.
- **Known VEXcode bugs** carry `@pytest.mark.known_bug("...")`: they are
  reported as "expected failure", and the run turns red once VEX fixes the bug,
  as a reminder to remove the marker.
- **One VEXcode tab is shared** by the tests of a run, because loading the site
  takes longer than most tests. After a failed test a new browser profile is
  opened. `VEX_FRESH_PAGE=1` opens a new one for every test (slow).
- **Feedback can never be sent**: the browser is started so that it can't find
  VEX's feedback server.

### Save and Open without the Windows file window

No browser test can click the Windows Save / Open window. `browser_files.py`
replaces only that window: the test says which name the "user" picks
(`files.next_save(...)`, `files.next_open(...)`, `CANCEL`). The rest is real:
VEXcode writes and reads real files in the test browser's private storage, so
automatic saving, Open Recent, deleted files and read-only folders can be
tested, and the tests read back what was written.

## Locator strategy

The app is a Blockly/canvas SPA with no `data-testid` hooks on menu items,
so locators are text/role-based (`get_by_text`, `get_by_role(name=...)`),
matched against the *real* DOM/accessible text confirmed by inspecting the
live app — not just how it looks on screen. Two things bit us during
development and are worth knowing before adding more locators:

- **CSS text-transform lies.** The Download button reads "DOWNLOAD" on
  screen but its real accessible name is `"Download"` (mixed case) —
  `text-transform: uppercase` is styling, not content. Always verify the
  real accessible name (e.g. via the browser's accessibility tree) rather
  than reading it off a screenshot.
- **Duplicate/hidden elements break exact-text matches.** This app keeps
  several off-screen or unrelated elements in the DOM with identical text to
  what you're trying to click — e.g. a hidden "Convert to Text" feature also
  has "Python"/"C++" buttons, and an unrelated project-rename dropdown also
  has its own "Cancel" and "Save" buttons, all simultaneously present
  (and even simultaneously *visible* by bounding-box, just positioned
  elsewhere) alongside the ones you actually want. An unscoped
  `get_by_text`/`get_by_role` will hit Playwright's strict-mode violation
  ("resolved to N elements") on these. The fix used throughout
  `file_menu_page.py` is to scope dialog locators to the modal's own
  container (`.prompt_window`) rather than searching the whole page.
- Same CSS-uppercase trap hit the **Build** button (only visible in
  text/code editor mode) as hit Download -- real accessible name is
  `"Build"`.

If test IDs get added later, swap to `get_by_test_id(...)` — the page
objects centralize every locator so that's a one-file change.

## The "What's New" popup on load

`https://codev5.vex.com/` can show a "VEXcode V5 - What's New" modal
automatically on load — gated by a `v5version` value in `localStorage`
(shown once per new version / fresh profile). It's the identical dialog
content as File > What's New, just auto-triggered. Since every pytest run
gets a brand-new browser context with no `localStorage` history, this can
appear on every run, and if left unhandled it sits on top
of the page and blocks the first real interaction (e.g. clicking File).

`BasePage.wait_until_loaded()` (called by the `file_menu` fixture on every
test) checks for it first and clicks Close before doing anything else. The
dialog's Close button is scoped to its own container (`.whatsnew_window`)
because — same pattern as everywhere else in this app — there's a second,
hidden "Close" button elsewhere in the DOM with identical text that an
unscoped locator would also match.

## Adding a case

1. Add a test to the file of its area, with `@pytest.mark.case("FT-nn")`, a
   one-sentence docstring that starts with the ID, and `@all_kinds` (or
   `@text_kinds` if Blocks doesn't have the feature).
2. Add a row to `TEST_CASES.md`.
3. Check it can fail: break the thing it tests and run it once.
