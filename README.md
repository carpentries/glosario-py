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

```
>>> from glosario import glosario
>>> glosario.set_language('en')
>>> glosario.define('data frame')
```

### Features

- Defines technical terms in multiple languages
- Allows for setting multiple languages in one script (sequentially)
- Looks terms up by slug, term or acronym, ignoring case and separators
- Accepts close misspellings and suggests alternatives when a word is not found
- Falls back to the English definition when a term has not been translated yet

### Dependencies

- `PyYaml`

### Documentation

The documentation is hosted on GitHub Pages: <https://carpentries.github.io/glosario-py/>

### Credits
This package was created with Cookiecutter and the UBC-MDS/cookiecutter-ubc-mds project template, modified from the [pyOpenSci/cookiecutter-pyopensci](https://github.com/pyOpenSci/cookiecutter-pyopensci) project template and the [audreyr/cookiecutter-pypackage](https://github.com/audreyr/cookiecutter-pypackage).
