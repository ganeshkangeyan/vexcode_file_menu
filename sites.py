"""
Per-site settings for every VEXcode web product this suite runs against.

The tests and page objects are shared across all sites -- the File menu
works the same way everywhere. Only the *data* differs between products
(file extensions, which text languages exist, the File menu items, etc.), and that data lives here, one SiteConfig per site.

Every value below was captured from the live site (2026-10-24) by driving
the real app with the suite's own Save/Open mocks -- e.g. extensions are
the `suggestedName` the app itself passed to showSaveFilePicker().

Adding a new site = add one SiteConfig entry + capture its fixture files
with tools/capture_fixtures.py. No test code changes needed.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

FIXTURES_ROOT = Path(__file__).parent / "tests" / "fixtures"


@dataclass(frozen=True)
class SiteConfig:
    key: str                 # short id, also the fixtures sub-folder name
    product: str             # e.g. "VEXcode V5" -- page <title>
    extensions: dict         # mode -> file extension; only modes the site supports

    # --- New Text Project flow ---
    # True: File > New Text Project opens the "Select a Project Language"
    # dialog. False: it goes straight into the only text language (GO).
    language_dialog: bool = True
    # Some products ask "Select a Project Type" (EXP: EXP Brain / 6-Axis
    # Arm) after the language on New Text Project AND on every New Blocks
    # Project. The button to pick, or None when the product doesn't ask.
    project_type_choice: Optional[str] = None
    # Text that must appear in a fresh project's boilerplate, per language.
    text_markers: dict = field(default_factory=dict)

    # File > New ... > 6-Axis Arm (EXP only): its own file types.
    arm_extensions: dict = field(default_factory=dict)

    # File menu, in order.
    menu_items: tuple = ("New Blocks Project", "New Text Project", "Open", "Open Recent", "Open Examples",
                         "Save", "Save As", "What's New", "About")
    has_slots: bool = True         # a Slot button in the toolbar (projects remember their slot)

    # --- Fixture files (real projects exported from the app) ---
    # mode -> filename for the File > Open tests.
    open_fixtures: dict = field(default_factory=dict)

    # ---------------------------------------------------------------
    @property
    def text_languages(self) -> list:
        return [m for m in self.extensions if m != "blocks"]

    def supports(self, mode: str) -> bool:
        return mode in self.extensions

    def mode_for_file(self, path: Path) -> str:
        for mode, ext in self.extensions.items():
            if path.suffix == ext:
                return mode
        raise ValueError(f"{path.name} is not a {self.product} project file")

    @property
    def fixtures_dir(self) -> Path:
        return FIXTURES_ROOT / self.key

    def fixture(self, mode: str) -> Path:
        return self.fixtures_dir / self.open_fixtures[mode]

    def examples_baseline_path(self, kind: str = "blocks") -> Path:
        """Every Open Examples tab and project name for one project type,
        recorded from production by tools/capture_examples.py."""
        return self.fixtures_dir / ("examples.json" if kind == "blocks" else f"examples.{kind}.json")


PY_VEX = "from vex import *"
CPP_VEX = '#include "vex.h"'

SITES = {
    "codev5.vex.com": SiteConfig(
        key="v5",
        product="VEXcode V5",
        extensions={"blocks": ".v5blocks", "python": ".v5python", "cpp": ".v5cpp"},
        text_markers={"python": PY_VEX, "cpp": CPP_VEX},
        open_fixtures={
            "blocks": "Printing Lines and Shapes.v5blocks",
            "python": "Changing Velocities.v5python",
            "cpp": "Complex Decisions (AND OR NOT).v5cpp",
        },
    ),
    "code123.vex.com": SiteConfig(
        key="123",
        product="VEXcode 123",
        extensions={"blocks": ".123blocks"},  # blocks only -- no New Text Project
        menu_items=("New Blocks Project", "Open", "Open Recent", "Open Examples",
                    "Save", "Save As", "What's New", "About"),
        has_slots=False,
        language_dialog=False,
    ),
    "codego.vex.com": SiteConfig(
        key="go",
        product="VEXcode GO",
        extensions={"blocks": ".goblocks", "python": ".gopython"},
        language_dialog=False,  # New Text Project goes straight to Python
        has_slots=False,
        text_markers={"python": "from go import *"},
    ),
    "codeexp.vex.com": SiteConfig(
        key="exp",
        product="VEXcode EXP",
        extensions={"blocks": ".expblocks", "python": ".exppython", "cpp": ".expcpp"},
        project_type_choice="EXP Brain",
        arm_extensions={"blocks": ".cteblocks", "python": ".ctepython"},   # no C++ for the arm
        text_markers={"python": PY_VEX, "cpp": CPP_VEX},
    ),
    "codeiq.vex.com": SiteConfig(
        key="iq",
        product="VEXcode IQ",
        extensions={"blocks": ".iqblocks", "python": ".iqpython", "cpp": ".iqcpp"},
        text_markers={"python": PY_VEX, "cpp": CPP_VEX},
    ),
}


def _with_captured_fixtures(cfg: SiteConfig) -> SiteConfig:
    """Sites other than V5 use fixtures captured by tools/capture_fixtures.py,
    which writes a manifest.json next to them -- read it so this file
    doesn't have to repeat the captured filenames by hand."""
    if cfg.open_fixtures:
        return cfg
    manifest = cfg.fixtures_dir / "manifest.json"
    if not manifest.exists():
        return cfg
    import json
    from dataclasses import replace
    data = json.loads(manifest.read_text(encoding="utf-8"))
    return replace(cfg, open_fixtures=data["open"])


def site_by_name(name: str) -> SiteConfig:
    """Look a site up by its short key ("v5", "123", "go", "exp", "iq")
    or its production host ("codev5.vex.com")."""
    name = name.strip().lower()
    for host, cfg in SITES.items():
        if name in (cfg.key, host):
            return _with_captured_fixtures(cfg)
    known = ", ".join(cfg.key for cfg in SITES.values())
    raise KeyError(f"Unknown site {name!r}. Use one of: {known}.")


def site_for_url(url: str, override: Optional[str] = None) -> SiteConfig:
    """Settings for the site at `url`.

    `override` (from --site / VEX_SITE) names the product directly, for a
    test build whose URL doesn't reveal it -- e.g. codev5-staging.vex.com,
    an IP address, or a preview host. Without it the product is worked out
    from the host: its production host, or any subdomain of it
    (staging.codev5.vex.com)."""
    if override:
        return site_by_name(override)
    host = urlparse(url).hostname or ""
    for known, cfg in SITES.items():
        if host == known or host.endswith("." + known):
            return _with_captured_fixtures(cfg)
    known_keys = ", ".join(cfg.key for cfg in SITES.values())
    raise KeyError(
        f"Can't tell which VEXcode product {host!r} is. For a test build, pass "
        f"--site=<{known_keys.replace(', ', '|')}> (or set VEX_SITE); for a new "
        f"product, add a SiteConfig for it in sites.py."
    )
