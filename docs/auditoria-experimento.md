# Auditoría del experimento — tests de funciones puras (Python/CI)

> **No final. Experimento abierto, sin fusionar.** Rama `experimento/python-tests-ci`.
> Para Claude: auditar exigentemente valor, riesgos, veredicto y cierre.
> Nada de esto debe darse por bueno sin correr los tests.

## Qué se ha hecho

- Un solo archivo nuevo de tests: `tests/test_pure_functions.py` (14 tests).
- Este documento. **Cero cambios en código de producción**: comportamiento intacto.
- Objetivo: cubrir las funciones puras de `academic_latex_ci/audits/reconciliation.py`
  que hoy no tienen cobertura directa:
  - `tokenize` — importada en `tests/test_reconciliation.py` pero nunca asertada.
  - `similarity_ratio` — sin ningún test.
  - `clean_text` — solo un caso parcial existente; aquí se fijan subíndices
    Unicode, comillas/guiones tipográficos, griego Unicode y macros, `\cite`/
    referencias numéricas, `\caption` vs `\label`, espaciado de `hz`,
    numeración inicial (`Taula`/`irudia`, `(b)`) e idempotencia.
- Estado previo verificado por lectura (API de GitHub, `main` en
  `46f8bfbb9af5d332571824c825d7ba2bf75bbe1e`): ya existían 5 tests
  (3 en `test_code_lint.py`, 2 en `test_reconciliation.py`), `pyproject.toml`
  declara `pytest>=7.0.0` en el extra `dev`, Python `>=3.10`, y **no hay
  `.github/workflows/`**: ningún CI corre la suite hoy.

## Qué NO se ha hecho (y por qué)

- **Los tests no se han ejecutado.** El clon local falló una comprobación de
  riesgo de ejecución, así que no se corrió código del repo ni git dentro de
  él; la inspección fue lectura de texto vía API de GitHub y cada aserción se
  derivó trazando el código a mano. Pueden contener un error de trazado:
  tratarlos como no verificados hasta verlos en verde.
- **No se añadió workflow de GitHub Actions**, aunque era la otra mitad del
  experimento: un workflow ejecutaría el código del repo al hacer push, y eso
  queda pendiente de un sí explícito de Eneko tras el aviso de riesgo. Es,
  paradójicamente, la pieza de más valor (ver abajo) y la primera del cierre.
- No se tocó `main`, ni se fusiona nada: PR abierta para auditoría.

## Valor (a auditar)

1. `clean_text`/`tokenize`/`similarity_ratio` son el corazón de la
   reconciliación LaTeX↔Word: si la normalización deriva, la auditoría da
   falsos positivos/negativos en silencio. Tests de caracterización baratos
   (sin fixtures, sin red, sin dependencias opcionales: `docx`/`pypdfium2` se
   importan con `try/except` en ese módulo) fijan ese contrato.
2. Detectan regresiones de regex al tocar macros, griego o subíndices, que es
   exactamente el tipo de cambio que este repo hará al crecer.
3. Coste de mantenimiento bajo: funciones puras, entradas/salidas literales.

## Riesgos y puntos débiles (a auditar)

1. **Sin ejecutar**: hasta correr `pytest`, esto es una hipótesis, no una red
   de seguridad. Un test mal trazado daría rojo falso y erosionaría confianza.
2. **Caracterización ≠ corrección**: se fija el comportamiento actual, incluido
   uno discutible — `similarity_ratio("", "") == 0.0` en vez de `1.0` — marcado
   en el propio test para que cambiarlo sea decisión consciente. Claude:
   pronunciarse sobre si ese 0.0 es deseable en `audit_reconciliation`
   (allí se compara `< 0.7`, así que vacío cuenta como no coincidente).
3. **Import con efectos**: importar `academic_latex_ci.audits.reconciliation`
   ejecuta `academic_latex_ci/__init__.py`, que importa `core.overleaf`,
   `core.gdocs` y `audits.layout`. Hoy solo stdlib + opcionales con
   `try/except`, pero un import duro futuro rompería estos tests «puros» por
   la puerta de atrás. Valorar si conviene aligerar `__init__.py` (fuera de
   este experimento: cambiaría comportamiento de importación).
4. **Cobertura estrecha a propósito**: `layout.py` (colisiones 2D, márgenes) y
   `cli.py` siguen sin tests; son lo más valioso del repo y lo menos cubierto.
   Este experimento no debe venderse como «repo testeado».
5. Sin CI, los tests solo protegen si alguien los corre a mano: valor real
   condicionado al cierre.

## Veredicto propuesto (a auditar)

Mantener la rama como experimento útil y de bajo riesgo **si** la suite pasa
en verde tal cual; si algún aserto falla por trazado erróneo, corregir el test
(no el código) y dejar constancia. No fusionar sin CI que lo corra: tests que
nadie ejecuta son documentación cara.

## Cierre (criterios)

1. Eneko confirma si se puede ejecutar el código del repo (local o vía CI)
   tras el aviso de riesgo de ejecución del clon.
2. Correr `pip install -e ".[dev]" && pytest -q`: los 5 tests previos + 14
   nuevos en verde, o corregir trazados y anotarlo aquí.
3. Añadir `.github/workflows/tests.yml` mínimo: `push`/`pull_request`,
   Python 3.10 y 3.12, `pip install -e ".[dev]"`, `pytest -q`, permisos
   `contents: read`. Ver el run en verde en la PR.
4. Claude audita este documento y la PR: valor, riesgos, el caso
   `similarity_ratio("", "")` y si merece fusión o cierre sin fusionar.
5. Solo entonces, con sí de Eneko: fusionar o cerrar la rama y borrarla.
