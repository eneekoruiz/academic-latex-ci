# Academic LaTeX CI

[![Tests](https://github.com/eneekoruiz/academic-latex-ci/actions/workflows/ci.yml/badge.svg)](https://github.com/eneekoruiz/academic-latex-ci/actions/workflows/ci.yml)

Herramienta **personal** (no oficial de ninguna universidad ni de
Overleaf) para la maquetación completa de documentos LaTeX: compilar,
auditar el PDF ya compilado en 2D y generar un informe.

## Qué hace de verdad, y qué reutiliza

Lo diferencial de este repo es solo esto:

- **Auditoría 2D del PDF compilado** (`audits/layout.py`, pypdfium2):
  colisiones verticales entre líneas, desbordamiento de márgenes,
  espaciado irregular del bloque de autores de portada (nombres
  parametrizables con `--author`) y presupuesto de páginas.
- **Reconciliación docx↔tex** (`audits/reconciliation.py`): paridad de
  metadatos y párrafos entre el Word que devuelve el tutor y el fuente.

El resto se reutiliza de herramientas maduras, no se reinventa:

| Pieza | Herramienta |
|---|---|
| Compilar local | `latexmk` |
| Compilar en CI | [xu-cheng/latex-action](https://github.com/xu-cheng/latex-action) |
| Lint del fuente | ChkTeX / [TeXtidote](https://github.com/sylvainhalle/textidote) |
| Conversión docx↔tex | [Pandoc](https://pandoc.org) |
| Diff entre versiones | [latexdiff](https://github.com/ftilmann/latexdiff) |
| Conformidad PDF/A | [veraPDF](https://verapdf.org) (solo si el destino la exige) |
| Compilar en Overleaf | cliente propio por cookie de sesión (`sync`), uso personal |

## Uso

```bash
pip install -e .

# Flujo completo: compilar -> auditar PDF -> informe
academic-ci report --main main.tex --expected-pages 40 \
  --author "Apellido1,Apellido2" --out informe.md --json informe.json

academic-ci build --main main.tex        # latexmk + auditoría 2D
academic-ci verify                        # solo auditorías: main.pdf o, si no está, el que baja sync
academic-ci lint main.tex                # ChkTeX/TeXtidote
academic-ci convert memoria.docx memoria.tex   # Pandoc
academic-ci diff v1.tex v2.tex           # latexdiff
academic-ci sync --project-id <id>       # compilar en Overleaf (cookie local .olauth, nunca se sube)
```

Para CI en el repo de un documento, plantilla lista en
[`examples/github-actions-documento.yml`](examples/github-actions-documento.yml).

La cookie de Overleaf vive solo en `.olauth` local (en `.gitignore`);
ningún valor de cookie forma parte de este repositorio.

Los márgenes por defecto (45 y 516 pt) son los de una plantilla concreta. Para
otro documento, `--left-margin` y `--right-margin`, en puntos.

## Pruebas

```bash
pip install -e ".[dev]"
pytest
```
