=====
Usage
=====

Defining a term
---------------

:func:`glosario.define` returns the definition of a term as a string. Pass
``lang`` to get it in another language::

    import glosario

    glosario.define('data frame')
    glosario.define('data frame', lang='es')

The word can be a slug (``data_frame``), the term itself (``data frame``) or
an acronym (``CSV``). Case does not matter, and spaces, hyphens and
underscores are treated alike.

A close misspelling is accepted, with a warning that names the term it was
matched to. If a term has not been translated into the language you asked
for, the English definition is returned with a warning; pass
``fallback=False`` to get an error instead.

Working with a glossary
-----------------------

A :class:`glosario.Glossary` gives access to more than the definition.
:meth:`~glosario.Glossary.lookup` returns an :class:`glosario.Entry` with the
term, its definition, its acronym and the slugs of related terms::

    from glosario import Glossary

    glossary = Glossary()

    entry = glossary.lookup('csv')
    entry.term        # 'comma-separated values'
    entry.acronym     # 'CSV'
    entry.definition
    entry.ref         # slugs of related terms

    glossary.slugs()                  # every slug in the glossary
    glossary.languages()              # how many terms each language has
    glossary.languages('data frame')  # the languages one term is defined in
    'data frame' in glossary          # True

A glossary can be passed to :func:`glosario.define` with the ``glossary``
argument.

When a term is not found
------------------------

A word that is not in the glossary raises :class:`glosario.TermNotFoundError`.
Its ``suggestions`` attribute lists the slugs of similar terms, if there are
any::

    from glosario import TermNotFoundError

    try:
        glosario.define('frame')
    except TermNotFoundError as error:
        print(error)              # 'frame' is not in the glossary. Did you mean: ...
        print(error.suggestions)  # ['readme', 'root_mean_squared_error', 'data_frame']

Asking for a language that no term is defined in raises ``ValueError``.

The original interface
----------------------

The module-level interface from earlier versions still works. It keeps one
current language for the session and prints messages instead of raising
errors::

    from glosario import glosario

    glosario.set_language('es')
    glosario.define('data frame')
