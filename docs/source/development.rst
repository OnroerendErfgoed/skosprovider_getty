.. _development:

Development
===========

Skosprovider_getty is being developed by the 
`Flanders Heritage Agency`_.

Since we place a lot of importance on code quality, we expect to have a good 
amount of code coverage present and run frequent unit tests. All commits and
pull requests are tested with `GitHub Actions`_, which also reports the code
coverage.

Locally you can run the unit tests with `pytest`_. The development
requirements are pinned per Python version in the `lockfiles` directory.

.. code-block:: bash

    # Setup for development
    $ pip install -r lockfiles/requirements-dev-py3.11.txt
    $ pip install -e .
    # No coverage
    $ pytest
    # Coverage
    $ pytest --cov skosprovider_getty --cov-report term-missing tests
    # Only run a subset of the tests
    $ pytest tests/test_providers.py

Please provide new unit tests to maintain a good coverage. If you send us a
pull request and this build doesn't function, please correct the issue at
hand or let us know why it's not working.

.. _Flanders Heritage Agency: https://www.onroerenderfgoed.be
.. _GitHub Actions: https://github.com/OnroerendErfgoed/skosprovider_getty/actions
.. _pytest: https://pytest.org
