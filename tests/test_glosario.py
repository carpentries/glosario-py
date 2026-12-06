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


def _en(slug):
    return glosario.Terms[slug]['en']['def']


def test_define_nonsense_returns_none(capsys):
    # Issue #14: an unrelated string used to return an arbitrary definition.
    assert glosario.define('dazzxcvsssxcfraczxxme') is None
    assert "couldn't find" in capsys.readouterr().out


@pytest.mark.parametrize('query', ['data frame', 'Data Frame', 'data-frame', '  DATA_FRAME '])
def test_define_normalizes_case_and_separators(query):
    assert glosario.define(query) == _en('data_frame')


def test_define_matches_term_in_current_language():
    glosario.set_language('es')
    term = glosario.Terms['data_frame']['es']['term']
    assert glosario.define(term) == glosario.Terms['data_frame']['es']['def']


def test_define_matches_acronym():
    slug, acronym = next(
        (slug, entry['en']['acronym'])
        for slug, entry in glosario.Terms.items()
        if entry['en'].get('acronym')
    )
    assert glosario.define(acronym) == _en(slug)


def test_define_tolerates_a_small_typo(capsys):
    assert glosario.define('data frme') == _en('data_frame')
    # A fuzzy match names the term it picked.
    assert glosario.Terms['data_frame']['en']['term'] in capsys.readouterr().out


def test_define_exact_match_prints_nothing(capsys):
    glosario.define('data frame')
    assert capsys.readouterr().out == ''


def test_define_does_not_guess_on_a_weak_match(capsys):
    assert glosario.define('frame') is None
    assert 'Did you mean' in capsys.readouterr().out


def test_define_falls_back_to_english_when_translation_missing(capsys):
    slug = next(s for s, entry in glosario.Terms.items() if 'es' not in entry)
    glosario.set_language('es')
    assert glosario.define(slug) == _en(slug)
    assert 'English' in capsys.readouterr().out
