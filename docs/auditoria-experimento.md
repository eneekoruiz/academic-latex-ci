# Auditoría para Claude: arreglo academic-latex-ci (no final, no fusionar sin auditar)

Rama `arreglo/maquetacion-completa` — el nombre quedó de la
primera orden; corrección de Eneko (2026-12-31 14:07): **la cookie se
queda**, él la utiliza. No se ha quitado el cliente Overleaf.

## Hecho

- Verificado: ningún valor personal de cookie publicado. En el historial
  solo hay referencias de código (`overleaf_session2=` como prefijo a
  quitar/poner) y ningún fichero `.olauth`/cookie/sesión. `.gitignore`
  ya lo excluía. Purgar historial no hace falta porque no hay secreto;
  si Claude encuentra uno, issue antes de reescribir nada.
- Pieza diferencial conservada y parametrizada: auditoría 2D del PDF
  (colisiones, márgenes, portada, páginas) sin nombres personales
  codificados (`--author`), y reconciliación docx↔tex.
- Reutilización de herramientas existentes (`core/tools.py`): latexmk,
  ChkTeX/TeXtidote, Pandoc, latexdiff, veraPDF; en CI,
  xu-cheng/latex-action (plantilla en `examples/`).
- Maquetación completa: `academic-ci build` (compilar→auditar) y
  `academic-ci report` (compilar→auditar→informe Markdown/JSON, con
  reconciliación y PDF/A opcionales). Herramienta ausente = SKIP
  honesto, nunca falso ok.
- README honesto: herramienta personal no oficial, dependencias reales.
- CI propia del repo: workflow de tests (Python 3.10/3.12) escrito pero NO subido: la integración de GitHub devuelve 403 al crear `.github/workflows/ci.yml` (sin permiso de workflows). Subirlo a mano o dar ese permiso.

## No hecho / a auditar

- `sync` por cookie sigue siendo vía no oficial y frágil ante cambios
  web de Overleaf; Eneko la usa y se queda. Valorar Git oficial de
  Overleaf como alternativa, sin imponerla.
- ChkTeX en la plantilla CI va con `|| true`: decidir si debe bloquear.
- Márgenes por defecto (516/45/585 pt) siguen siendo de su plantilla;
  parametrizar por documento si Claude lo ve necesario.
- Tests de layout con PDF real: faltan fixtures; los de herramientas
  cubren el SKIP y los puros la reconciliación.

## Veredicto pedido

Fusionar, seguir probando, archivar o borrar, con criterio de cierre
verificable y valor real frente a mantener el repo tal cual estaba.
