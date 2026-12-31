"""Wrappers opcionales sobre herramientas externas maduras.

No reinventamos lo que ya existe: compilar es de latexmk (local) o
xu-cheng/latex-action (CI), el lint del fuente de ChkTeX/TeXtidote, la
conversión docx<->tex de Pandoc, el diff de latexdiff y la conformidad
PDF/A de veraPDF. Cada wrapper devuelve (ok, salida) y, si la
herramienta no está instalada, lo dice sin fingir que ha corrido.
"""

import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

Result = Tuple[bool, str]
SKIPPED = "[SKIP]"


def _run(cmd: Sequence[str], cwd: Optional[Path] = None) -> Result:
    exe = shutil.which(cmd[0])
    if exe is None:
        return False, f"{SKIPPED} {cmd[0]} no está instalado; no se ha ejecutado."
    proc = subprocess.run(
        [exe, *cmd[1:]], cwd=str(cwd) if cwd else None,
        stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=600,
    )
    # latexdiff y pandoc escriben el resultado por stdout: los avisos no deben mezclarse con él.
    return proc.returncode == 0, (proc.stdout if proc.returncode == 0 and proc.stdout.strip() else proc.stdout + proc.stderr).strip()


def compile_latex(main_tex: Path, out_dir: Optional[Path] = None) -> Result:
    """Compila con latexmk -pdf. Devuelve ok y la salida del compilador."""
    main_tex = Path(main_tex)
    cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error"]
    if out_dir:
        cmd.append(f"-outdir={Path(out_dir).resolve()}")
    cmd.append(main_tex.name)
    return _run(cmd, cwd=main_tex.parent)


def lint_tex(tex_files: List[Path]) -> Result:
    """ChkTeX sobre el fuente; si falta, prueba TeXtidote."""
    if not tex_files:
        return False, f"{SKIPPED} No hay archivos .tex que revisar."
    if shutil.which("chktex"):
        return _run(["chktex", "-q", *[str(f) for f in tex_files]])
    if shutil.which("textidote"):
        return _run(["textidote", "--check", "es", str(tex_files[0])])
    return False, f"{SKIPPED} Ni chktex ni textidote están instalados; lint no ejecutado."


def convert_pandoc(src: Path, dst: Path) -> Result:
    """Conversión docx<->tex con Pandoc (estructura, no maquetación)."""
    return _run(["pandoc", str(src), "-o", str(dst)])


def diff_tex(old: Path, new: Path, out: Path) -> Result:
    """latexdiff entre dos versiones del fuente."""
    ok, text = _run(["latexdiff", str(old), str(new)])
    if not ok:
        return False, text
    Path(out).write_text(text + "\n", encoding="utf-8")
    return True, f"Diff escrito en {out}"


def validate_pdfa(pdf: Path) -> Result:
    """Conformidad PDF/A con veraPDF (solo si el destino la exige)."""
    return _run(["verapdf", "--format", "text", str(pdf)])
