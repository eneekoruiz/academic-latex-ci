# Academic LaTeX CI

Herramientas en Python para auditoría tipográfica de PDFs y validación de paridad entre fuentes LaTeX y Word (.docx).

## Qué hace

- **Auditoría tipográfica:** Extrae coordenadas de caracteres con `pypdfium2` para detectar desbordamientos de margen, solapamiento de texto y anomalías de espaciado.
- **Verificación de paridad:** Compara el texto generado en `.docx` con los archivos fuente `.tex` para asegurar coherencia en citas, autores y secciones.
- **Integración local:** Ejecución mediante scripts de línea de comandos integrables en flujos de revisión previos a la entrega.

## Instalación

```bash
pip install -e .
```

## Uso

```bash
python -m academic_latex_ci.audit --pdf ruta/al/documento.pdf
```
