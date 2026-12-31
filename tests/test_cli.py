"""The commands end to end, over PDFs written by hand: no LaTeX needed."""
import json
import os
import subprocess
import sys

import pytest

from academic_latex_ci import cli
from academic_latex_ci.core import tools


def write_pdf(path, lines):
    """One A4 page with each (x, y, text) in 12 pt Helvetica."""
    stream = "\n".join(f"BT /F1 12 Tf {x} {y} Td ({text}) Tj ET" for x, y, text in lines).encode()
    objects = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
        b"<</Length %d>>stream\n%s\nendstream" % (len(stream), stream),
        b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj%s endobj\n" % (number, body)
    table = b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    path.write_bytes(out + b"xref\n0 6\n0000000000 65535 f \n%strailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % (table, len(out)))


FINE = [(72, 700, "Title"), (72, 660, "Ada Lovelace"), (72, 640, "Alan Turing"), (72, 620, "Grace Hopper")]


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(tools.shutil, "which", lambda _: None)

    def call(*argv):
        monkeypatch.setattr(sys, "argv", ["academic-ci", *argv])
        with pytest.raises(SystemExit) as end:
            cli.main()
        return end.value.code, capsys.readouterr().out

    return call


def test_verify_audits_the_pdf_that_sync_downloads(run, tmp_path):
    write_pdf(tmp_path / "overleaf_downloaded.pdf", [(72, 700, "Title"), (500, 600, "This line runs off the page")])
    code, out = run("verify")
    assert code == 1 and "overflows right margin" in out


def test_verify_prefers_the_pdf_compiled_here(run, tmp_path):
    write_pdf(tmp_path / "overleaf_downloaded.pdf", [(500, 600, "This line runs off the page")])
    write_pdf(tmp_path / "main.pdf", FINE)
    assert run("verify")[0] == 0


def test_verify_says_so_when_there_was_no_pdf_to_audit(run):
    code, out = run("verify")
    assert code == 0 and "no PDF was audited" in out


def test_lines_that_run_into_each_other_are_found_and_ordinary_text_is_not(run, tmp_path):
    paragraph = [(72, 700, "Happy typography, e.g. gypsy jazz. Quietly, yes."), (72, 688, "Tall lines below: Il fjord, half, [l] {k} (f)."), (345, 704.5, "2")]
    write_pdf(tmp_path / "main.pdf", paragraph)
    assert run("verify")[0] == 0
    write_pdf(tmp_path / "main.pdf", [paragraph[0], (72, 694, "Tall lines below: Il fjord, half")])
    code, out = run("verify")
    assert code == 1 and "COLLISION" in out


def test_margins_can_be_set_for_each_document(run, tmp_path):
    write_pdf(tmp_path / "main.pdf", FINE)
    assert run("verify", "--right-margin", "100")[0] == 1


def test_cover_spacing_only_looks_at_the_names_it_is_given(run, tmp_path):
    write_pdf(tmp_path / "main.pdf", [*FINE[:3], (72, 590, "Grace Hopper")])
    assert run("verify")[0] == 0
    code, out = run("verify", "--author", "Lovelace, Turing, Hopper")
    assert code == 1 and "COVER DEFECT" in out


def test_report_tells_apart_what_is_fine_what_is_wrong_and_what_did_not_run(run, tmp_path):
    write_pdf(tmp_path / "main.pdf", FINE)
    code, out = run("report", "--pdf", "main.pdf", "--pdfa", "--json", "report.json", "--out", "report.md")
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert code == 0 and report["ok"] is True
    assert {name: section["ok"] for name, section in report["sections"].items()} == {"layout_2d": True, "lint": None, "pdfa": None}
    assert "**pdfa**: no se ha ejecutado" in out and "**pdfa**" in (tmp_path / "report.md").read_text(encoding="utf-8")


def test_report_fails_without_anything_to_audit(run):
    assert "Falta qué auditar" in run("report")[0]
    code, out = run("report", "--main", "main.tex", "--docx", "gone.docx")
    assert code == 1 and "La compilación con latexmk ha fallado." in out and "Word no encontrado" in out


def test_the_output_can_be_saved_to_a_file_on_windows(tmp_path):
    env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}
    done = subprocess.run([sys.executable, "-c", "from academic_latex_ci.cli import main; main()", "verify"], cwd=tmp_path, env=env, capture_output=True)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    assert "✅" in done.stdout.decode("utf-8")


def test_lint_without_files_does_not_wait_for_the_keyboard(monkeypatch):
    monkeypatch.setattr(tools.shutil, "which", lambda name: name)
    monkeypatch.setattr(tools.subprocess, "run", lambda *_, **__: pytest.fail("nothing to run"))
    assert tools.lint_tex([])[1].startswith(tools.SKIPPED)


def test_the_sources_are_only_judged_when_there_are_any(run, tmp_path):
    write_pdf(tmp_path / "main.pdf", FINE)
    assert run("verify")[0] == 0
    (tmp_path / "main.tex").write_text(r"\documentclass{article}\begin{document}Hi\end{document}", encoding="utf-8")
    code, out = run("verify")
    assert code == 1 and "MISSING TYPOGRAPHICAL PENALTIES" in out
