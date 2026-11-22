# Academic LaTeX CI

Herramientas y scripts en Python para la auditoría tipográfica automatizada de documentos LaTeX y PDFs académicos, y sincronización con Microsoft Word (.docx).

## Características y Valor Técnico

- **Auditoría de Maquetación Tipográfica:** Scripts de validación que analizan archivos PDF generados por LaTeX detectando desbordamientos de margen (overfull/underfull hbox), prevención de líneas viudas y huérfanas, y páginas finales con baja cobertura de espacio.
- **Sincronización Bidireccional:** Pipeline de conversión limpia y extracción de texto estructurado para sincronizar proyectos de Overleaf con entornos Word manteniendo la integridad de fórmulas y tablas.
- **Integración en CI/CD:** Diseñado para ejecutarse como comprobación automatizada previa a entregas académicas, memorias técnicas o publicaciones científicas.

## Stack Técnico

- **Lenguaje:** Python 3.10+
- **Herramientas:** PyMuPDF / pdfplumber, Pandoc, Pytest

## Uso Local

```bash
git clone https://github.com/eneekoruiz/academic-latex-ci.git
cd academic-latex-ci

python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -e .

# Ejecutar auditoría sobre un documento PDF
python -m academic_latex_ci.audit informe.pdf
```
