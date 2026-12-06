import pytest

from glosario import glosario


@pytest.fixture(autouse=True)
def reset_language():
    """Language is module-level state; restore it around every test."""
    original = glosario.__language__
    glosario.__language__ = 'en'
    yield
    glosario.__language__ = original


def test_glossary_loads():
    assert isinstance(glosario.raw, list)
    assert len(glosario.raw) > 100


def test_every_entry_has_a_slug():
    assert all(entry.get('slug') for entry in glosario.raw)
    assert len(glosario.Terms) == len(glosario.raw)


def test_languages_available_include_english_and_spanish():
    languages = glosario.get_languages_available()
    assert languages['en'] > 0
    assert languages['es'] > 0
    assert 'slug' not in languages
    assert 'ref' not in languages


def test_define_known_slug_returns_english_definition():
    expected = glosario.Terms['data_frame']['en']['def']
    assert glosario.define('data_frame') == expected
    assert 'tabular' in expected


def test_set_language_changes_definition():
    english = glosario.define('data_frame')
    glosario.set_language('es')
    spanish = glosario.define('data_frame')
    assert spanish == glosario.Terms['data_frame']['es']['def']
    assert spanish != english


def test_unknown_language_leaves_language_unchanged():
    glosario.set_language('es')
    glosario.set_language('not-a-language')
    assert glosario.__language__ == 'es'
