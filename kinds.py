"""The project types a test can run in, and helpers for tests that change from one to another."""
import pytest

KINDS = ("blocks", "python", "cpp")
TEXT_KINDS = ("python", "cpp")


def kind_param(kind: str, *marks):
    """One project type. Its marker (blocks / python / cpp) lets a run pick
    the type; requires(...) skips it on products that don't have it."""
    return pytest.param(kind, id=kind, marks=[getattr(pytest.mark, kind), pytest.mark.requires(kind), *marks])


def change(start: str, to: str, case: str):
    """A test that starts in one project type and ends in another. It belongs
    to the type it STARTS in (so --project=python includes Python to C++)."""
    return pytest.param(start, to, id=f"{start}-to-{to}", marks=[
        getattr(pytest.mark, start), pytest.mark.requires(start), pytest.mark.requires(to), pytest.mark.case(case)])


all_kinds = pytest.mark.parametrize("kind", [kind_param(k) for k in KINDS])
text_kinds = pytest.mark.parametrize("kind", [kind_param(k) for k in TEXT_KINDS])
blocks_kind = pytest.mark.parametrize("kind", [kind_param("blocks")])
arm_kinds = pytest.mark.parametrize("kind", [kind_param("blocks"), kind_param("python")])     # EXP 6-Axis Arm
