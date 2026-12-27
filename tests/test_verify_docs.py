# -*- coding: utf-8 -*-
"""verify_docs.py: the checks that hold this repository to spacemission.

Each is fed the wrong answer it exists for.  The rest of that file is run
whole, on every push, by CI.
"""

import os
import re
import shutil
import subprocess
import sys

import pytest
import spacemission

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import master  # noqa: E402
import verify_docs  # noqa: E402
from modules import _runtime  # noqa: E402

ENGINE = spacemission.ES_CORE_VERSION


@pytest.fixture
def root(tmp_path):
    """requirements-rust.txt, free to be edited."""
    shutil.copy(os.path.join(REPO, "requirements-rust.txt"), tmp_path)
    return tmp_path


def edit_all(path, old, new):
    """Replace every `old` in the file; there must be one."""
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new), encoding="utf-8")


def edit(path, old, new):
    """Replace `old` in the file, once; it must be there."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (old, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_the_rust_pins_agree(root):
    assert verify_docs.rust_pin_findings(str(root), ENGINE) == []


def test_every_line_is_named_when_the_model_uses_another_engine(root):
    """A repin of spacemission whose Rust changed, with these lines forgotten."""
    found = verify_docs.rust_pin_findings(str(root), "9.9.9")
    assert len(found) == 4 and all("es_core 9.9.9" in one for one in found)


@pytest.mark.parametrize("line", [
    "spacemission@engine-%s#subdirectory=rust/es_core",
    "/engine-%s/es_core-{0}-cp312-abi3-win_amd64.whl",
    "/engine-{0}/es_core-%s-cp312-abi3-win_amd64.whl",
    "/engine-%s/es_core-{0}-cp312-abi3-manylinux_2_28_aarch64.whl"])
def test_an_engine_of_another_release_is_named(root, line):
    line = line.format(ENGINE)
    edit(root / "requirements-rust.txt", line % ENGINE, line % "0.0.1")
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert len(found) == 1 and "0.0.1" in found[0] and ENGINE in found[0]


@pytest.mark.parametrize("of", ["/engine-%s/", "spacemission@engine-%s#"])
def test_an_engine_from_the_models_own_release_is_named(root, of):
    """Where it was until spacemission 0.6.0, whose releases have no files."""
    edit_all(root / "requirements-rust.txt", of % ENGINE, of.replace("engine-%s", "v0.6.0"))
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert found and all("v0.6.0" in one for one in found)


@pytest.mark.parametrize("old, new", [
    ("#sha256=", "#md5="),                       # pip would take any file
    ("es_core @ git+", "./rust/es_core #"),      # what it said while the engine was here
    ("es_core @ git+", "another @ git+"),
    ("-cp312-abi3-win", "0-cp312-abi3-win"),     # 1.0.00 is not 1.0.0
    (" ; ", " # ")])                             # installed everywhere, so nowhere else
def test_a_line_that_is_neither_a_checked_file_nor_the_pinned_build_is_named(root, old, new):
    path = root / "requirements-rust.txt"
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert len(found) == 1 and "from source" in found[0]


@pytest.mark.parametrize("old, new", [
    ('"win32" and platform_machine == "AMD64"', '"linux" and platform_machine == "x86_64"'),
    ('platform_machine == "aarch64"', 'platform_machine == "arm64"')])
def test_a_file_offered_to_another_system_is_named(root, old, new):
    edit(root / "requirements-rust.txt", old, new)
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert len(found) == 1 and "another system" in found[0]


@pytest.mark.parametrize("ending", ["win_amd64", "manylinux_2_28_x86_64", "manylinux_2_28_aarch64"])
def test_a_system_whose_file_is_not_listed_is_named(root, ending):
    path = root / "requirements-rust.txt"
    path.write_text("".join(line for line in path.read_text(encoding="utf-8").splitlines(True)
                            if ending + ".whl" not in line), encoding="utf-8")
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert len(found) == 1 and ending in found[0]


def test_one_checksum_on_two_files_is_named(root):
    path = root / "requirements-rust.txt"
    text = path.read_text(encoding="utf-8")
    first, second = re.findall("sha256=([0-9a-f]{64})", text)[:2]
    path.write_text(text.replace(first, second), encoding="utf-8")
    found = verify_docs.rust_pin_findings(str(root), ENGINE)
    assert len(found) == 1 and second in found[0]


def test_an_engine_nobody_can_install_is_named(root):
    path = root / "requirements-rust.txt"
    path.write_text("".join(l for l in path.read_text(encoding="utf-8").splitlines(True)
                            if l.startswith("#")), encoding="utf-8")
    assert len(verify_docs.rust_pin_findings(str(root), ENGINE)) == 1


def test_a_missing_file_is_a_finding(root):
    (root / "requirements-rust.txt").unlink()
    assert verify_docs.rust_pin_findings(str(root), ENGINE) == [
        "requirements-rust.txt is missing"]


@pytest.fixture
def pins(root):
    """Every requirements file with a pin in it, and nothing wrong with any."""
    for name in set(_runtime.PINNED_IN.values()):
        shutil.copy(os.path.join(REPO, name), root)
    assert verify_docs.pinned_once_findings(str(root)) == []
    return root


@pytest.mark.parametrize("package, home", _runtime.PINNED_IN.items())
def test_a_pin_typed_twice_or_nowhere_is_named(pins, package, home):
    """A second copy is where a repin starts missing places."""
    line = "%s @ %s\n" % (package, _runtime.PIP_SPEC[package])
    (pins / "ui.py").write_text("SPEC = '%s'\n" % line.strip(), encoding="utf-8")
    found = verify_docs.pinned_once_findings(str(pins))
    assert len(found) == 1 and package in found[0] and home in found[0] and "ui.py" in found[0]
    (pins / "ui.py").unlink()
    edit(pins / home, line, "")
    found = verify_docs.pinned_once_findings(str(pins))
    assert len(found) == 1 and package in found[0] and found[0].endswith("found: none")


@pytest.mark.parametrize("doc", ["README.md", "CLAUDE.md", "CITATIONS.md"])
@pytest.mark.parametrize("says", [
    "imports spacevalue, pinned to tag `v9.9.9`, for its installer",
    "**spacecost is pinned to a tagged release**, `v9.9.9`, in one place",
    "spacemission is pinned to\n  tag `v9.9.9`."])
def test_a_tag_a_document_states_is_named(pins, doc, says):
    (pins / doc).write_text("# Title\n\n%s\n" % says, encoding="utf-8")
    found = verify_docs.pinned_once_findings(str(pins))
    assert len(found) == 1 and doc in found[0] and "v9.9.9" in found[0]


def test_what_a_number_was_measured_at_is_not_a_pin(pins):
    (pins / "README.md").write_text(
        "`data-2026-12-03` at calc 1.50.1 (spacecost `v0.24.0`, spacevalue `v0.10.1`).\n"
        "It is pinned by one line in `requirements.txt`, and had `v0.3.0` before.\n",
        encoding="utf-8")
    assert verify_docs.pinned_once_findings(str(pins)) == []


def test_a_destination_stage_4_cannot_fly_is_named(monkeypatch, capsys):
    assert verify_docs.check_destination_lists()
    fewer = dict(master.DELIVERY_ARCHITECTURES)
    del fewer["gto"]
    monkeypatch.setattr(master.calc, "DELIVERY_ARCHITECTURES", fewer)
    assert not verify_docs.check_destination_lists()
    assert "gto" in capsys.readouterr().out


@pytest.mark.parametrize("name, old, new", [
    ("menu.py", '"geo", "gto")', '"geo")'),
    ("README.md", "`gto`", "`geo`")])
def test_a_menu_that_lost_a_destination_is_named(name, old, new, tmp_path,
                                                 monkeypatch, capsys):
    for doc in ("menu.py", "README.md"):
        shutil.copy(os.path.join(REPO, doc), tmp_path)
    text = (tmp_path / name).read_text(encoding="utf-8")
    assert old in text
    if name == "README.md":
        row = next(l for l in text.splitlines()
                   if l.startswith("| `MASTER_CONFIG.delivery_destination`"))
        text = text.replace(row, row.replace(old, new))
    else:
        text = text.replace(old, new)
    (tmp_path / name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(verify_docs, "REPO", str(tmp_path))
    assert not verify_docs.check_destination_lists()
    assert name.split(".")[0] in capsys.readouterr().out


@pytest.mark.parametrize("name, old, new, said", [
    ("menu.py", '("inputs", "Inputs"', '("files", "Inputs"', "run.bat accepts 'files'"),
    ("README.md", "\nrun.bat help ", "\nrun.bat flags ", "README documents 'run.bat flags'"),
    ("run.sh", '= "setup"', '= "install"', "./run.sh accepts 'install'")])
def test_an_option_and_its_line_in_the_readme_are_held_together(
        name, old, new, said, tmp_path):
    for doc in ("menu.py", "run.sh", "README.md"):
        shutil.copy(os.path.join(REPO, doc), tmp_path)
    text = (tmp_path / name).read_text(encoding="utf-8")
    assert old in text
    assert verify_docs.launcher_option_findings(str(tmp_path)) == []
    (tmp_path / name).write_text(text.replace(old, new), encoding="utf-8")
    assert any(said in line for line in verify_docs.launcher_option_findings(str(tmp_path)))


def test_the_configs_checked_are_the_ones_that_run():
    """A stage loaded a second time under another name answers with its own copy."""
    assert verify_docs.load_modules()["calc"].CONFIG is master.CALC_CONFIG


NOTES = "https://github.com/loggger101/economicspace/blob/notes-v0.0.1/versions.md"


@pytest.fixture
def tagged(tmp_path):
    """A repository whose old notes are at the tag notes-v0.0.1 and gone from disk."""
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t",
                        "-c", "user.email=t@example.invalid", *args],
                       check=True, capture_output=True)
    git("init", "-q")
    (tmp_path / "versions.md").write_text("# History\n\n## calc v1.0.0\n", encoding="utf-8")
    git("add", "versions.md")
    git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "notes")
    git("-c", "tag.gpgsign=false", "tag", "-a", "notes-v0.0.1", "-m", "notes")
    (tmp_path / "versions.md").write_text("# History\n", encoding="utf-8")
    return tmp_path


def notes(root, text):
    """What the check says of a README holding `text`."""
    (root / "README.md").write_text(text, encoding="utf-8")
    return verify_docs.notes_link_findings(str(root), ["README.md"])


def test_a_link_to_a_note_at_the_tag_is_read_there(tagged):
    assert notes(tagged, "[a](%s) and [b](%s#calc-v100)" % (NOTES, NOTES)) == ([], 2)


@pytest.mark.parametrize("link, named", [
    (NOTES + "#calc-v200", "calc-v200"),
    (NOTES.replace("versions.md", "LESSONS.md"), "LESSONS.md"),
    (NOTES.replace("v0.0.1", "v0.0.2"), "git fetch origin tag notes-v0.0.2")])
def test_a_link_to_a_note_that_is_not_there_is_named(tagged, link, named):
    found, _ = notes(tagged, "[good](%s) [bad](%s)" % (NOTES, link))
    assert len(found) == 1 and "README.md" in found[0] and named in found[0]


def test_no_link_to_the_older_notes_is_a_finding(tagged):
    found, n = notes(tagged, "nothing here")
    assert n == 0 and len(found) == 1


def test_this_repository_points_at_its_older_notes():
    assert verify_docs.check_notes_links()
