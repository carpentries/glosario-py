## glosario

[![build](https://github.com/carpentries/glosario-py/actions/workflows/build.yml/badge.svg)](https://github.com/carpentries/glosario-py/actions/workflows/build.yml)
[![docs](https://github.com/carpentries/glosario-py/actions/workflows/docs.yml/badge.svg)](https://carpentries.github.io/glosario-py/)

This Python package enables programmatic access to the [glosario](https://github.com/carpentries/glosario) glossary of technical terms. These definitions are used in the context of Carpentries lessons, where newly introduced terms require clarification.

### Installation:

```
pip install glosario
```

Requires Python 3.10 or newer.

### Usage

Define a term, in English or in another language:

```python
>>> import glosario
>>> glosario.define('data frame')
'A two-dimensional data structure for storing tabular data in memory. ...'
>>> glosario.define('data frame', lang='es')
'Una estructura de datos bi-dimensional para guardar datos tabulares en memoria. ...'
```

Use a `Glossary` to get the whole entry for a term or to see what is available:

```python
>>> from glosario import Glossary
>>> glossary = Glossary()
>>> entry = glossary.lookup('csv')
>>> entry.term, entry.acronym, entry.slug
('comma-separated values', 'CSV', 'csv')
>>> glossary.languages('data frame')
['en', 'fr', 'es', 'sw']
```

A word that is not in the glossary raises `TermNotFoundError`, with suggestions when there are similar terms:

```python
>>> glosario.define('frame')
glosario.TermNotFoundError: 'frame' is not in the glossary. Did you mean: readme, root_mean_squared_error, data_frame?
```

The original interface, `from glosario import glosario` with `glosario.set_language()` and `glosario.define()`, still works.

### Features

- Defines technical terms in multiple languages
- Returns definitions in any available language, chosen per call
- Gives access to full entries (term, acronym, related terms) through a `Glossary` object
- Looks terms up by slug, term or acronym, ignoring case and separators
- Accepts close misspellings and suggests alternatives when a word is not found
- Falls back to the English definition when a term has not been translated yet

### Dependencies

- `PyYaml`

### Documentation

The documentation is hosted on GitHub Pages: <https://carpentries.github.io/glosario-py/>

### Credits
This package was created with Cookiecutter and the UBC-MDS/cookiecutter-ubc-mds project template, modified from the [pyOpenSci/cookiecutter-pyopensci](https://github.com/pyOpenSci/cookiecutter-pyopensci) project template and the [audreyr/cookiecutter-pypackage](https://github.com/audreyr/cookiecutter-pypackage).
