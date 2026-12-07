"""The original module-level interface.

It keeps one current language for the whole session and prints messages
instead of raising errors or warnings. It is a thin layer over
:mod:`glosario.core`; new code can use :func:`glosario.define` and
:class:`glosario.Glossary` directly.
"""

from .core import (  # noqa: F401  (the cutoffs are re-exported)
    MATCH_CUTOFF,
    SUGGESTION_CUTOFF,
    TermNotFoundError,
    _bundled_entries,
    _default_glossary,
)

_glossary = _default_glossary()

raw = _bundled_entries()
Terms = {term['slug']: term for term in raw}

__language__ = 'en'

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
    return _glossary.languages()

def set_language(language, verbose=False):
    """
    Set the language definitions are returned in.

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
    try:
        match, exact = _glossary._resolve(slug, __language__)
    except TermNotFoundError as error:
        print('We couldn\'t find this word in the dictionary')
        if error.suggestions:
            print('Did you mean: ' + ', '.join(error.suggestions) + '?')
        return None

    if not exact:
        # Say what was matched so a wrong guess is visible.
        names = Terms[match].get(__language__) or Terms[match]['en']
        print(f'No exact match for \'{slug}\'; showing \'{names["term"]}\'.')

    word_definition = Terms[match].get(__language__)
    if word_definition is None:
        print(f'No \'{__language__}\' definition for \'{match}\' yet; showing the English one.')
        word_definition = Terms[match]['en']

    return word_definition['def']
