.. highlight:: shell

============
Contributing
============

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

You can contribute in many ways:

Types of Contributions
----------------------

Report Bugs
~~~~~~~~~~~

Report bugs at https://github.com/carpentries/glosario-py

If you are reporting a bug, please include:

* Your operating system name and version.
* Any details about your local setup that might be helpful in troubleshooting.
* Detailed steps to reproduce the bug.

Fix Bugs
~~~~~~~~

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help
wanted" is open to whoever wants to implement it.

Implement Features
~~~~~~~~~~~~~~~~~~

Look through the GitHub issues for features. Anything tagged with "enhancement"
and "help wanted" is open to whoever wants to implement it.

Write Documentation
~~~~~~~~~~~~~~~~~~~

`glosario` could always use more documentation, whether as part of the
official `glosario` docs, in docstrings, or even on the web in blog posts,
articles, and such.

Submit Feedback
~~~~~~~~~~~~~~~

The best way to send feedback is to file an issue at https://github.com/carpentries/glosario-py/issues.

If you are proposing a feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.
* Remember that this is a volunteer-driven project, and that contributions
  are welcome :)

Get Started!
------------

Ready to contribute? Here's how to set up `glosario` for local development.

1. Fork the `glosario-py` repo on GitHub.
2. Clone your fork locally::

    $ git clone git@github.com:your_name_here/glosario-py.git

3. Within the cloned repository dir, create a virtual environment and install
   the package with its development tools (this needs pip 25.1 or newer)::

    $ python -m venv .venv
    $ source .venv/bin/activate
    $ python -m pip install --upgrade pip
    $ python -m pip install -e . --group dev

4. Create a branch for local development::

    $ git checkout -b name-of-your-bugfix-or-feature

   Now you can make your changes locally.

5. When you're done making changes, check that your changes pass the linter
   and the tests::

    $ ruff check .
    $ pytest

6. Commit your changes and push your branch to GitHub::

    $ git add .
    $ git commit -m "Your detailed description of your changes."
    $ git push origin name-of-your-bugfix-or-feature

7. Submit a pull request through the GitHub website.

Building this documentation
---------------------------

The project's documentation can be found in the ``docs/`` dir and is built with
`sphinx <https://www.sphinx-doc.org/en/master/index.html>`_. Once you have a
local environment set up as described above, install the documentation tools
and build the site::

    $ python -m pip install -e ".[docs]"
    $ sphinx-build -b html -W docs docs/_build/html

This compiles the reStructuredText into HTML in ``docs/_build/html``. The same
build runs on every pull request, and the site is published to
https://carpentries.github.io/glosario-py/ when changes reach ``main``.

Pull Request Guidelines
-----------------------

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests.
2. If the pull request adds functionality, the docs should be updated. Put
   your new functionality into a function with a docstring, and add the
   feature to the list in README.md.
3. The pull request should work for every supported Python version (3.10 and
   newer). The ``build`` workflow tests them all on each pull request; make
   sure it passes.

Deploying
---------

A reminder for the maintainers on how to deploy. Update ``version`` in
``pyproject.toml``, merge that to ``main``, then tag the release::

    $ git tag v0.2.0  # must match the version in pyproject.toml
    $ git push origin v0.2.0

The ``release`` workflow builds the package and publishes it to PyPI.

Code of Conduct
---------------
Please note that the glosario project is released with a Contributor Code of Conduct. By contributing to this project you agree to abide by its terms.
