## glosario

[![Documentation Status](https://readthedocs.org/projects/glosario/badge/?version=latest)](https://glosario.readthedocs.io/en/latest/?badge=latest)

Package to define technical terms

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

The official documentation is hosted on Read the Docs: <https://glosario.readthedocs.io/en/latest/>

### Credits
This package was created with Cookiecutter and the UBC-MDS/cookiecutter-ubc-mds project template, modified from the [pyOpenSci/cookiecutter-pyopensci](https://github.com/pyOpenSci/cookiecutter-pyopensci) project template and the [audreyr/cookiecutter-pypackage](https://github.com/audreyr/cookiecutter-pypackage).
