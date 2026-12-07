"""Look up technical terms in Glosario, the multilingual glossary.

The quickest way in is :func:`define`::

    import glosario
    glosario.define('data frame', lang='es')

:class:`Glossary` gives access to everything else: the full
:class:`Entry` for a term, the list of slugs, and the languages
available.
"""

from importlib.metadata import PackageNotFoundError, version

from .core import Entry, Glossary, TermNotFoundError, define

try:
    __version__ = version('glosario')
except PackageNotFoundError:  # running from a source tree that is not installed
    __version__ = '0.0.0'

# Present the public names as living here, so that tracebacks and the
# documentation show glosario.Glossary rather than glosario.core.Glossary.
for _public in (Entry, Glossary, TermNotFoundError, define):
    _public.__module__ = __name__
del _public

__all__ = ['Entry', 'Glossary', 'TermNotFoundError', 'define', '__version__']
