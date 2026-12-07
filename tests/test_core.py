import subprocess
import sys
import warnings
from collections import Counter

import pytest

import glosario
from glosario import Entry, Glossary, TermNotFoundError

SMALL = [
    {
        'slug': 'data_frame',
        'ref': ['tidy_data'],
        'en': {'term': 'data frame', 'def': 'A table of data.\n'},
        'es': {'term': 'marco de datos', 'def': 'Una tabla de datos.\n'},
    },
    {
        'slug': 'tidy_data',
        'en': {'term': 'tidy data', 'def': 'Tabular data in a tidy shape.\n'},
    },
    {
        'slug': 'csv',
        'en': {
            'term': 'comma-separated values',
            'acronym': 'CSV',
            'def': 'A text format for tabular data.\n',
        },
    },
    {
        'slug': 'solo_fr',
        'fr': {'term': 'seulement', 'def': 'Uniquement en francais.\n'},
    },
]


@pytest.fixture
def small():
    return Glossary(SMALL)


@pytest.fixture(scope='module')
def bundled():
    return Glossary()


# -- construction and introspection ------------------------------------

def test_default_glossary_is_the_bundled_one(bundled):
    assert len(bundled) > 100
    assert 'data_frame' in bundled.slugs()


def test_custom_entries(small):
    assert len(small) == 4
    assert small.slugs() == ['data_frame', 'tidy_data', 'csv', 'solo_fr']


def test_repr_counts_terms_and_languages(small):
    assert repr(small) == '<Glossary: 4 terms, 3 languages>'


def test_entries_need_a_slug():
    with pytest.raises(ValueError, match='slug'):
        Glossary([{'en': {'term': 'x', 'def': 'y'}}])


def test_duplicate_slugs_are_rejected():
    entry = {'slug': 'a', 'en': {'term': 'a', 'def': 'b'}}
    with pytest.raises(ValueError, match='more than once'):
        Glossary([entry, dict(entry)])


def test_languages_counts_entries_per_language(small):
    assert small.languages() == Counter({'en': 3, 'es': 1, 'fr': 1})


def test_languages_for_one_term(small):
    assert small.languages('data frame') == ['en', 'es']


def test_contains_is_exact_only(small):
    assert 'data_frame' in small
    assert 'Data Frame' in small
    assert 'CSV' in small
    assert 'data frme' not in small
    assert 42 not in small


# -- lookup ------------------------------------------------------------

def test_lookup_returns_an_entry(small):
    entry = small.lookup('data frame')
    assert entry == Entry(
        slug='data_frame',
        lang='en',
        term='data frame',
        definition='A table of data.',
        acronym=None,
        ref=('tidy_data',),
    )


def test_entry_is_immutable(small):
    entry = small.lookup('csv')
    assert entry.acronym == 'CSV'
    assert entry.ref == ()
    with pytest.raises(AttributeError):
        entry.term = 'other'


@pytest.mark.parametrize('key', ['data_frame', 'Data Frame', 'data-frame', '  DATA_FRAME '])
def test_lookup_normalizes_case_and_separators(small, key):
    assert small.lookup(key).slug == 'data_frame'


def test_lookup_by_term_in_requested_language(small):
    entry = small.lookup('marco de datos', lang='es')
    assert (entry.slug, entry.lang) == ('data_frame', 'es')
    assert entry.definition == 'Una tabla de datos.'


def test_lookup_by_acronym(small):
    assert small.lookup('csv').slug == 'csv'
    assert small.lookup('CSV').term == 'comma-separated values'


def test_exact_match_does_not_warn(small):
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        small.lookup('data frame')
        small.define('marco de datos', lang='es')


def test_fuzzy_match_warns_and_names_the_term(small):
    with pytest.warns(UserWarning, match="No exact match for 'data frme'; using 'data frame'"):
        assert small.lookup('data frme').slug == 'data_frame'


def test_missing_translation_falls_back_to_english_with_a_warning(small):
    with pytest.warns(UserWarning, match="No 'es' definition for 'tidy_data'"):
        entry = small.lookup('tidy data', lang='es')
    assert entry.lang == 'en'
    assert entry.definition == 'Tabular data in a tidy shape.'


def test_missing_translation_without_fallback_raises(small):
    with pytest.raises(TermNotFoundError, match="no 'es' definition") as excinfo:
        small.lookup('tidy data', lang='es', fallback=False)
    assert excinfo.value.suggestions == []


def test_fallback_needs_an_english_definition(small):
    with pytest.raises(TermNotFoundError):
        small.lookup('solo_fr', lang='es')


def test_not_found_raises_with_suggestions(small):
    with pytest.raises(TermNotFoundError) as excinfo:
        small.lookup('frame')
    assert excinfo.value.suggestions == ['data_frame']
    assert 'Did you mean: data_frame?' in str(excinfo.value)
    assert isinstance(excinfo.value, LookupError)


def test_not_found_without_suggestions(small):
    with pytest.raises(TermNotFoundError) as excinfo:
        small.lookup('dazzxcvsssxcfraczxxme')
    assert excinfo.value.suggestions == []
    assert 'Did you mean' not in str(excinfo.value)


def test_unknown_language_is_a_value_error(small):
    with pytest.raises(ValueError, match="'xx'.*3 languages"):
        small.lookup('data frame', lang='xx')


def test_define_returns_the_definition_string(small):
    assert small.define('data frame') == 'A table of data.'
    assert small.define('data frame', lang='es') == 'Una tabla de datos.'


# -- top-level function ------------------------------------------------

def test_top_level_define_uses_the_bundled_glossary(bundled):
    assert glosario.define('data frame') == bundled.define('data_frame')
    assert 'tabular' in glosario.define('data frame')


def test_top_level_define_takes_a_language(bundled):
    spanish = glosario.define('data frame', lang='es')
    assert spanish == bundled.lookup('data_frame', lang='es').definition
    assert spanish != glosario.define('data frame')


def test_top_level_define_takes_a_glossary(small):
    assert glosario.define('csv', glossary=small) == 'A text format for tabular data.'


def test_top_level_define_passes_fallback(small):
    with pytest.raises(TermNotFoundError):
        glosario.define('tidy data', lang='es', glossary=small, fallback=False)


def test_top_level_define_raises_for_nonsense():
    with pytest.raises(TermNotFoundError):
        glosario.define('dazzxcvsssxcfraczxxme')


def test_warning_points_at_the_caller(small):
    with pytest.warns(UserWarning) as record:
        glosario.define('data frme', glossary=small)
    assert record[0].filename == __file__


def test_version_is_a_string():
    assert isinstance(glosario.__version__, str)
    assert glosario.__version__


def test_importing_the_package_does_not_parse_the_glossary():
    code = (
        'import sys, glosario; '
        "assert 'yaml' not in sys.modules, 'yaml imported'; "
        "assert 'glosario.glosario' not in sys.modules; "
        "glosario.define('data frame'); "
        "assert 'yaml' in sys.modules"
    )
    result = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
