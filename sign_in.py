"""
Sign-in for protected VEXcode test sites (e.g. https://test-codeexp.vex.com/),
which ask for a username and password before the page opens.

The password is never in the code. It comes from the environment
(VEX_SITE_USER, VEX_SITE_PASSWORD) or from one file in the user's home folder,
vexcode_test_sites.env, so runs from a terminal and from Jenkins share it:

    VEX_SITE_USER=...
    VEX_SITE_PASSWORD=...

It is sent only to the site under test, and only if that is https://*.vex.com:
TEST_URL can be typed by anyone who may start a build. This file is the same
in all four VEXcode test repositories.
"""
import os
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Error, Page

SETTINGS_FILE = Path.home() / "vexcode_test_sites.env"


class _Secret(str):
    """Text that error reports show as '***'."""
    def __repr__(self):
        return "'***'"


def _setting(name: str) -> str:
    if os.environ.get(name):
        return os.environ[name].strip()
    if SETTINGS_FILE.exists():
        for line in SETTINGS_FILE.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == name:
                return value.strip()
    return ""


def context_args(base_url: str) -> dict:
    """Extra browser.new_context() arguments for this site ({} = no sign-in)."""
    url = urlsplit(base_url)
    user, password = _setting("VEX_SITE_USER"), _setting("VEX_SITE_PASSWORD")
    if not (user and password and url.scheme == "https" and (url.hostname or "").endswith(".vex.com")):
        return {}
    return {"http_credentials": {"username": _Secret(user), "password": _Secret(password),
                                 "origin": f"{url.scheme}://{url.netloc}"}}


def open_page(page: Page, url: str):
    """page.goto(), with a clear message if the site refuses the sign-in."""
    try:
        answer = page.goto(url, timeout=60000)      # heavy apps: 30 s is not always enough
        refused = answer is not None and answer.status == 401
    except Error as e:
        if "ERR_INVALID_AUTH_CREDENTIALS" not in str(e):
            raise
        refused = True
    if refused:
        pytest.exit("This test site asks for a username and password. Put the right VEX_SITE_USER and "
                    f"VEX_SITE_PASSWORD in {SETTINGS_FILE}", returncode=3)
