"""Glossary lookup: the :class:`Glossary` class and what it returns."""

import re
import warnings
from collections import Counter
from dataclasses import dataclass
from difflib import get_close_matches
from functools import lru_cache
from importlib.resources import files

# A fuzzy match at or above this similarity is accepted as the answer.
MATCH_CUTOFF = 0.85
# Weaker matches down to this similarity are only offered as suggestions.
SUGGESTION_CUTOFF = 0.6

# Keys of a raw glossary entry that are not language codes.
_NON_LANGUAGE_KEYS = ('slug', 'ref')


class TermNotFoundError(LookupError):
    """Raised when a word cannot be found in a glossary.

    Attributes
    ----------
    key: str
        The word that was asked for.
    suggestions: list of str
        Slugs of up to three terms with similar names. Empty when there
        are none.
    """

    def __init__(self, message, key=None, suggestions=()):
        super().__init__(message)
        self.key = key
        self.suggestions = list(suggestions)


@dataclass(frozen=True)
class Entry:
    """One glossary term in one language.

    Attributes
    ----------
    slug: str
        The identifier of the term, shared by all its translations.
    lang: str
        The language code of this entry, for example ``'en'``.
    term: str
        The term as written in that language.
    definition: str
        The definition in that language.
    acronym: str or None
        The acronym of the term, if it has one.
    ref: tuple of str
        Slugs of related terms. Empty when there are none.
    """

    slug: str
    lang: str
    term: str
    definition: str
    acronym: str | None = None
    ref: tuple[str, ...] = ()


def _normalize(text):
    """Lower-case a query and treat spaces, hyphens and underscores alike."""
    return re.sub(r'[\s_\-]+', ' ', str(text)).strip().casefold()


@lru_cache(maxsize=1)
def _bundled_entries():
    """Parse the glossary shipped with the package, once."""
    # Imported here so that importing glosario stays cheap.
    from yaml import safe_load

    path = files('glosario').joinpath('data', 'glossary.yml')
    return safe_load(path.read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def _default_glossary():
    """Return the shared Glossary built from the bundled file."""
    return Glossary()


class Glossary:
    """A set of terms with definitions in one or more languages.

    Parameters
    ----------
    entries: list of dict, optional
        Raw glossary entries, in the shape used by the glosario YAML
        file: each one has a ``slug``, optionally a ``ref`` list of
        related slugs, and one mapping per language code holding
        ``term``, ``def`` and optionally ``acronym``. When omitted, the
        glossary bundled with the package is used.

    Examples
    --------
    >>> from glosario import Glossary
    >>> glossary = Glossary()
    >>> glossary.define('data frame', lang='es')
    >>> glossary.lookup('csv').term
    >>> glossary.languages('data frame')
    """

    def __init__(self, entries=None):
        if entries is None:
            entries = _bundled_entries()

        self._entries = {}
        for entry in entries:
            if not isinstance(entry, dict) or not entry.get('slug'):
                raise ValueError(f'Every glossary entry needs a slug; got {entry!r}')
            slug = entry['slug']
            if slug in self._entries:
                raise ValueError(f'The slug {slug!r} appears more than once')
            self._entries[slug] = entry

        self._languages = Counter(
            key
            for entry in self._entries.values()
            for key in entry
            if key not in _NON_LANGUAGE_KEYS
        )
        self._index_cache = {}

    def __len__(self):
        return len(self._entries)

    def __contains__(self, key):
        if not isinstance(key, str):
            return False
        return _normalize(key) in self._index('en')

    def __repr__(self):
        return f'<Glossary: {len(self)} terms, {len(self._languages)} languages>'

    def slugs(self):
        """
        List the slug of every term in the glossary.

        Returns
        -------
        list of str
            The slugs, in glossary order.
        """
        return list(self._entries)

    def languages(self, key=None):
        """
        Report the languages definitions are available in.

        Parameters
        ----------
        key: str, optional
            A word to look up. When omitted, the whole glossary is
            summarized.

        Returns
        -------
        collections.Counter or list of str
            Without a key, a counter mapping each language code to the
            number of terms defined in it. With a key, the language
            codes that term is defined in.

        Raises
        ------
        TermNotFoundError
            If ``key`` is given and is not in the glossary.
        """
        if key is None:
            return Counter(self._languages)

        slug, _ = self._resolve(key, 'en')
        return [lang for lang in self._entries[slug] if lang not in _NON_LANGUAGE_KEYS]

    def lookup(self, key, lang='en', fallback=True):
        """
        Find a term and return everything known about it in one language.

        The word is matched, ignoring case and treating spaces, hyphens
        and underscores alike, against slugs and against terms and
        acronyms in the requested language and in English. A close
        misspelling is accepted with a warning that names the term it
        was matched to.

        Parameters
        ----------
        key: str
            The word you want to search: a slug, a term or an acronym.
        lang: str
            Language code to return the entry in.
        fallback: bool
            Whether to return the English entry, with a warning, when
            the term has not been translated into ``lang`` yet.

        Returns
        -------
        Entry
            The term, definition, acronym and related slugs.

        Raises
        ------
        TermNotFoundError
            If the word is not in the glossary, or it has no definition
            in ``lang`` and ``fallback`` is off (or there is no English
            definition to fall back to).
        ValueError
            If no term in the glossary is defined in ``lang``.

        Examples
        --------
        >>> from glosario import Glossary
        >>> Glossary().lookup('data frame', lang='fr').term
        """
        return self._lookup(key, lang, fallback, stacklevel=3)

    def define(self, key, lang='en', fallback=True):
        """
        Define a given word.

        Takes the same arguments as :meth:`lookup` and resolves the word
        the same way.

        Parameters
        ----------
        key: str
            The word you want to search: a slug, a term or an acronym.
        lang: str
            Language code to return the definition in.
        fallback: bool
            Whether to return the English definition, with a warning,
            when the term has not been translated into ``lang`` yet.

        Returns
        -------
        str
            The definition.

        Raises
        ------
        TermNotFoundError
            If the word is not in the glossary, or has no usable
            definition.
        ValueError
            If no term in the glossary is defined in ``lang``.

        Examples
        --------
        >>> from glosario import Glossary
        >>> Glossary().define('data frame', lang='es')
        """
        return self._lookup(key, lang, fallback, stacklevel=3).definition

    # -- internals -----------------------------------------------------

    def _index(self, lang):
        """Map every normalized name a term can be asked for to its slug.

        Names are added in priority order (slugs, then terms and acronyms
        in the given language, then English ones) and the first one wins.
        """
        if lang not in self._index_cache:
            index = {}
            for slug in self._entries:
                index.setdefault(_normalize(slug), slug)
            for code in dict.fromkeys([lang, 'en']):
                for slug, entry in self._entries.items():
                    names = entry.get(code) or {}
                    for field in ('term', 'acronym'):
                        if names.get(field):
                            index.setdefault(_normalize(names[field]), slug)
            self._index_cache[lang] = index
        return self._index_cache[lang]

    def _similar(self, key, lang, n, cutoff):
        """Return up to n slugs whose names are close to key, best first."""
        index = self._index(lang)
        names = get_close_matches(_normalize(key), list(index), n=n * 3, cutoff=cutoff)
        return list(dict.fromkeys(index[name] for name in names))[:n]

    def _check_language(self, lang):
        if lang not in self._languages:
            raise ValueError(
                f'Unknown language {lang!r}. This glossary has definitions in '
                f'{len(self._languages)} languages; see Glossary.languages().'
            )

    def _resolve(self, key, lang):
        """Find the slug for key.

        Returns the slug and whether the match was exact. Raises
        TermNotFoundError, carrying suggestions, when nothing is close
        enough.
        """
        match = self._index(lang).get(_normalize(key))
        if match is not None:
            return match, True

        close = self._similar(key, lang, n=1, cutoff=MATCH_CUTOFF)
        if close:
            return close[0], False

        suggestions = self._similar(key, lang, n=3, cutoff=SUGGESTION_CUTOFF)
        message = f'{key!r} is not in the glossary.'
        if suggestions:
            message += ' Did you mean: ' + ', '.join(suggestions) + '?'
        raise TermNotFoundError(message, key=key, suggestions=suggestions)

    def _display_term(self, slug, lang):
        """The term for slug in lang, else in English, else the slug."""
        entry = self._entries[slug]
        names = entry.get(lang) or entry.get('en') or {}
        return names.get('term', slug)

    def _entry(self, slug, lang):
        raw = self._entries[slug]
        names = raw[lang]
        return Entry(
            slug=slug,
            lang=lang,
            term=names['term'],
            definition=str(names['def']).strip(),
            acronym=names.get('acronym'),
            ref=tuple(raw.get('ref') or ()),
        )

    def _lookup(self, key, lang, fallback, stacklevel):
        self._check_language(lang)
        slug, exact = self._resolve(key, lang)

        if not exact:
            # Say what was matched so a wrong guess is visible.
            warnings.warn(
                f'No exact match for {key!r}; using '
                f'{self._display_term(slug, lang)!r} ({slug}).',
                UserWarning,
                stacklevel=stacklevel,
            )

        raw = self._entries[slug]
        if raw.get(lang):
            return self._entry(slug, lang)

        if fallback and raw.get('en'):
            warnings.warn(
                f'No {lang!r} definition for {slug!r} yet; using the English one.',
                UserWarning,
                stacklevel=stacklevel,
            )
            return self._entry(slug, 'en')

        raise TermNotFoundError(f'{slug!r} has no {lang!r} definition.', key=key)


def define(key, lang='en', glossary=None, fallback=True):
    """
    Define a given word.

    The word is matched, ignoring case and treating spaces, hyphens and
    underscores alike, against slugs and against terms and acronyms in
    the requested language and in English. A close misspelling is
    accepted with a warning that names the term it was matched to.

    Parameters
    ----------
    key: str
        The word you want to search: a slug, a term or an acronym.
    lang: str
        Language code to return the definition in.
    glossary: Glossary, optional
        The glossary to search. When omitted, the glossary bundled with
        the package is used.
    fallback: bool
        Whether to return the English definition, with a warning, when
        the term has not been translated into ``lang`` yet.

    Returns
    -------
    str
        The definition.

    Raises
    ------
    TermNotFoundError
        If the word is not in the glossary, or has no usable definition.
        Its ``suggestions`` attribute lists similar terms.
    ValueError
        If no term in the glossary is defined in ``lang``.

    Examples
    --------
    >>> import glosario
    >>> glosario.define('data frame')
    >>> glosario.define('data frame', lang='es')
    """
    if glossary is None:
        glossary = _default_glossary()
    return glossary._lookup(key, lang, fallback, stacklevel=3).definition
