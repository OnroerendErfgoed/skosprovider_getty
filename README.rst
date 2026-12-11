skosprovider_getty
==================

.. image:: https://img.shields.io/pypi/v/skosprovider_getty.svg
        :target: https://pypi.python.org/pypi/skosprovider_getty
.. image:: https://zenodo.org/badge/DOI/10.5281/zenodo.7003715.svg
        :target: https://doi.org/10.5281/zenodo.7003715
.. image:: https://github.com/OnroerendErfgoed/skosprovider_getty/actions/workflows/skosprovider_getty.yaml/badge.svg
        :target: https://github.com/OnroerendErfgoed/skosprovider_getty/actions/workflows/skosprovider_getty.yaml
.. image:: https://coveralls.io/repos/github/OnroerendErfgoed/skosprovider_getty/badge.svg?branch=develop
        :target: https://coveralls.io/github/OnroerendErfgoed/skosprovider_getty?branch=develop

----

.. image:: https://readthedocs.org/projects/skosprovider_getty/badge/?version=latest
        :target: http://skosprovider-getty.readthedocs.io/en/latest/?badge=latest
        :alt: Documentation Status
.. image:: https://joss.theoj.org/papers/10.21105/joss.05040/status.svg
        :target: https://doi.org/10.21105/joss.05040

`Skosprovider <http://skosprovider.readthedocs.org>`_ implementation of the 
`Getty Vocabularies <http://vocab.getty.edu>`_, can be used in conjunction with the 
`Atramhasis SKOS editor <https://github.com/OnroerendErfgoed/atramhasis>`_ to allow 
linking your own vocabularies to the Getty thesauri and importing from them.

Supported Getty thesauri:

* `Art & Architecture Thesaurus (AAT)`__
* `The Getty Thesaurus of Geographic Names (TGN)`__
* `Union List of Artist Names (ULAN)`__


.. note::

   Since 2.0.0 this provider has limited functionality: Getty replaced its
   SKOS data with Linked Art. Only looking up a concept or collection by id
   or uri works, with a single label. Free text search, hierarchies, notes,
   relations and matches are temporarily not supported. See CHANGES.rst.

__ http://vocab.getty.edu/aat
__ http://vocab.getty.edu/tgn
__ http://vocab.getty.edu/ulan

