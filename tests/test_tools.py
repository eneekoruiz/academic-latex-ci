"""Herramientas externas: sin instalar, SKIP honesto, nunca falso ok."""
from pathlib import Path

from academic_latex_ci.core import tools


def test_missing_tool_is_skip_not_ok(monkeypatch):
    monkeypatch.setattr(tools.shutil, "which", lambda _: None)
    ok, out = tools.compile_latex(Path("main.tex"))
    assert ok is False and "SKIP" in out
    ok, out = tools.lint_tex([Path("main.tex")])
    assert ok is False and "SKIP" in out
    ok, out = tools.convert_pandoc(Path("a.docx"), Path("a.tex"))
    assert ok is False and "SKIP" in out
    ok, out = tools.diff_tex(Path("a.tex"), Path("b.tex"), Path("d.tex"))
    assert ok is False and "SKIP" in out
    ok, out = tools.validate_pdfa(Path("main.pdf"))
    assert ok is False and "SKIP" in out
