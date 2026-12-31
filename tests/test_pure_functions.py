"""Unit tests for the pure text helpers in audits.reconciliation.

Experiment (branch experimento/python-tests-ci): characterization tests only.
They pin the current behaviour of clean_text / tokenize / similarity_ratio
without changing any production code, so a future refactor of the
LaTeX<->Word reconciliation normalisation fails loudly instead of silently
drifting. No files, network or optional dependencies are involved:
reconciliation imports docx/pypdfium2 optionally.
"""

from academic_latex_ci.audits.reconciliation import (
    clean_text,
    similarity_ratio,
    tokenize,
)


def test_clean_text_subscript_digits():
    assert clean_text("v₀ + v₁ + cᵢ") == "v0 + v1 + ci"


def test_clean_text_quotes_and_dashes():
    assert clean_text("“hola” – mundo—fin") == '"hola" - mundo-fin'
    assert clean_text("it’s") == "it's"


def test_clean_text_greek_unicode_and_macros():
    assert clean_text("θ β ω") == "theta beta omega"
    assert clean_text(r"$\theta = \arctan(c_1)$") == "theta = arctan(c1)"


def test_clean_text_strips_markup_cites_and_refs():
    raw = r"\textbf{hola} \cite{clave2024} [1, 2] $x_1$"
    assert clean_text(raw) == "hola x1"


def test_clean_text_caption_kept_label_dropped():
    raw = r"\caption{Titulo} \label{fig:x} texto"
    assert clean_text(raw) == "Titulo texto"


def test_clean_text_hz_spacing():
    assert clean_text("50hz") == "50 hz"
    assert clean_text("50HZ") == "50 hz"
    assert clean_text("50 hz") == "50 hz"


def test_clean_text_leading_numbering_and_enumeration():
    assert clean_text("1.2 Taula. Datuak") == "Datuak"
    assert clean_text("3.4 irudia Emaitza") == "Emaitza"
    assert clean_text("(b) Emaitza") == "Emaitza"


def test_clean_text_collapses_whitespace_and_is_idempotent():
    raw = r"  \textit{hola}   mundua  ·  $v_0$ "
    once = clean_text(raw)
    assert once == "hola mundua v0"
    assert clean_text(once) == once


def test_tokenize_lowercases_and_keeps_accents():
    assert tokenize("HOLA, mundua! 123 ñandú") == ["hola", "mundua", "123", "ñandú"]


def test_tokenize_empty_and_punctuation_only():
    assert tokenize("") == []
    assert tokenize(".,;:!?") == []


def test_similarity_ratio_identical_and_disjoint():
    assert similarity_ratio("a b c", "a b c") == 1.0
    assert similarity_ratio("a b c", "x y z") == 0.0


def test_similarity_ratio_empty_is_zero():
    # Characterization, possibly surprising: even two empty texts score 0.0,
    # not 1.0. Pinned so any change is a deliberate decision, not an accident.
    assert similarity_ratio("", "a b") == 0.0
    assert similarity_ratio("a b", "") == 0.0
    assert similarity_ratio("", "") == 0.0


def test_similarity_ratio_partial_overlap():
    # Tokens a b c d vs a b x d: 3 matching tokens, ratio = 2*3 / (4+4).
    assert similarity_ratio("a b c d", "a b x d") == 0.75


def test_similarity_ratio_ignores_markup_differences():
    assert similarity_ratio(r"$\theta$ eta $\omega$", "theta eta omega") == 1.0
