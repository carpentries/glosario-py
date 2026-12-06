import re
from collections import Counter
from difflib import get_close_matches
from importlib.resources import files

from yaml import safe_load

_GLOSSARY = files('glosario').joinpath('data', 'glossary.yml')
raw = safe_load(_GLOSSARY.read_text(encoding='utf-8'))
Terms = {term['slug']: term for term in raw}

__language__ = 'en'

# A fuzzy match at or above this similarity is accepted as the answer.
MATCH_CUTOFF = 0.85
# Weaker matches down to this similarity are only offered as suggestions.
SUGGESTION_CUTOFF = 0.6

_index_cache = {}

def get_languages_available():
    """
    Get all languages available part of the dictionary.

    Parameters
    ----------

    Returns
    -------
    Counter({})
      A counter object with the number of instances each language is present as an entry.

    Examples
    --------
    >>> from glosario import glosario
    >>> glosario.get_languages_available()
    """
    lang_dict = Counter()

    for _, values in Terms.items():
        keys = list(values.keys())
        for key in keys:
            if key != 'slug' and key != 'ref':
                lang_dict.update({key: 1})

    return lang_dict

def set_language(language, verbose=False):
    """
    Get all languages available part of the dictionary.

    Parameters
    ----------
    language: str
        Language to return the definitions in
    verbose: bool
        Whether to print verbal confirnmation of the change
    Returns
    -------

    Examples
    --------
    >>> from glosario import glosario
    >>> glosario.set_language('es')
    """
    langs_available = get_languages_available()

    if language not in langs_available.keys():
        if verbose:
            print('Currently we don\'t support this language.\nFeel free to submit definitions to this language at https://github.com/carpentries/glosario')
        return None
    else:
        global __language__
        if verbose:
            print(f'Current Language: {__language__}\nNew Language: {language}')
        __language__ = language

def __normalize__(text):
    '''Lower-case a query and treat spaces, hyphens and underscores alike.'''
    return re.sub(r'[\s_\-]+', ' ', str(text)).strip().casefold()

def __search_word__(slug):
    '''Look up a definition in a glossary by slug.'''
    definition = Terms.get(slug)
    return definition.get(__language__)

def __known_words__():
    '''Report all known definition slugs as a set.'''
    return Terms.keys()

def __build_index__(language):
    '''Map every normalized name a term can be asked for to its slug.

    Names are added in priority order (slugs, then terms and acronyms in
    the given language, then English ones) and the first one wins.
    '''
    if language not in _index_cache:
        index = {}
        for slug in Terms:
            index.setdefault(__normalize__(slug), slug)
        for lang in dict.fromkeys([language, 'en']):
            for slug, entry in Terms.items():
                names = entry.get(lang) or {}
                for key in ('term', 'acronym'):
                    if names.get(key):
                        index.setdefault(__normalize__(names[key]), slug)
        _index_cache[language] = index
    return _index_cache[language]

def __search_similar_word__(slug, n=1, cutoff=MATCH_CUTOFF):
    '''Return up to n slugs whose names are close to the query, best first.'''
    index = __build_index__(__language__)
    names = get_close_matches(__normalize__(slug), list(index), n=n * 3, cutoff=cutoff)
    return list(dict.fromkeys(index[name] for name in names))[:n]

def define(slug):
    """
    Define a given word

    The word is matched, ignoring case and treating spaces, hyphens and
    underscores alike, against glossary slugs and against terms and
    acronyms in the current language and in English. A close misspelling
    is accepted, and the term it was matched to is printed; anything
    weaker is reported as not found, with suggestions when there are any.

    Parameters
    ----------
    slug: str
        The word you want to search

    Returns
    -------
    str or None:
      The word definition in the current language, or in English if the
      term has not been translated yet. None if the word is not found.

    Examples
    --------
    >>> from glosario import glosario
    >>> glosario.define('data frame')
    """
    index = __build_index__(__language__)
    match = index.get(__normalize__(slug))

    if match is None:
        close = __search_similar_word__(slug)
        match = close[0] if close else None
        if match is not None:
            # Say what was matched so a wrong guess is visible.
            names = Terms[match].get(__language__) or Terms[match]['en']
            print(f'No exact match for \'{slug}\'; showing \'{names["term"]}\'.')

    if match is None:
        print('We couldn\'t find this word in the dictionary')
        suggestions = __search_similar_word__(slug, n=3, cutoff=SUGGESTION_CUTOFF)
        if suggestions:
            print('Did you mean: ' + ', '.join(suggestions) + '?')
        return None

    word_definition = __search_word__(match)
    if word_definition is None:
        print(f'No \'{__language__}\' definition for \'{match}\' yet; showing the English one.')
        word_definition = Terms[match]['en']

    return word_definition['def']
