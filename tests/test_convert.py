"""Tests for the conversion and for private data in the repository."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from website import create_app


def atom(name, residue, element):
    return f"ATOM      1 {name:<4} {residue:>3} A   1      11.104   6.134  -6.504  1.00  0.00          {element:>2}\n"


@pytest.fixture
def convert(tmp_path, monkeypatch):
    """Send lines through the real upload page."""
    monkeypatch.chdir(tmp_path)
    app = create_app()
    app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", LOGIN_DISABLED=True, TESTING=True)
    monkeypatch.setattr("website.views.render_template", lambda *a, **k: "ok")

    def run(*lines):
        (tmp_path / "in.pdb").write_text("".join(lines))
        with (tmp_path / "in.pdb").open("rb") as source:
            reply = app.test_client().post("/", data={"file": (source, "in.pdb")})
        assert reply.status_code == 200
        return (tmp_path / "converted_DNA_fromin.pdb").read_text().splitlines(keepends=True)

    return run


def test_residue_names_and_columns(convert):
    out = convert(*[atom(" P", r, "P") for r in "ACGU"])
    assert [line[17:20] for line in out] == [" DA", " DC", " DG", " DT"]
    assert all(line[21] == "A" and line[30:38] == "  11.104" for line in out)


def test_the_two_prime_oxygen_and_its_hydrogen_disappear(convert):
    assert convert(atom(" O2'", "G", "O"), atom("HO2'", "G", "H"), atom(" O3'", "G", "O"))[0][12:16] == " O3'"


def test_only_uracil_gets_a_methyl_carbon(convert):
    uracil, cytosine = convert(atom(" H5", "U", "H"), atom(" H5", "C", "H"))
    assert (uracil[12:16], uracil[76:78]) == (" C7 ", " C")
    assert (cytosine[12:16], cytosine[76:78]) == (" H5 ", " H")


def test_no_database_in_the_repository():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    assert files and not [name for name in files if name.endswith((".db", ".sqlite"))]


def test_session_key_is_not_a_fixed_text():
    assert create_app().config["SECRET_KEY"] != create_app().config["SECRET_KEY"]
