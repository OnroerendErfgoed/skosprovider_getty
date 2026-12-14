.. _general:

Introduction
============

This library offers an implementation of the 
:class:`skosprovider.providers.VocabularyProvider` interface based on the 
`Getty Vocabularies <http://vocab.getty.edu>`_. It reduces the complex 
vocabularies like :term:`AAT` and :term:`TGN` to a basic :term:`SKOS` version
of them.

.. note::

    Getty replaced its SKOS/GVP data with Linked Art. Since version 2.0.0
    this library only supports looking up a concept or collection by id or
    uri, with a single label. Free text search, hierarchies (top concepts,
    children, :meth:`~skosprovider_getty.providers.GettyProvider.expand`),
    collection and matches queries, notes, sources, relations and matches
    are temporarily not supported.

Supported Getty thesauri:

* The `Art & Architecture Thesaurus (AAT)` by use of the 
  :class:`skosprovider_getty.providers.AATProvider`.
* The `Getty Thesaurus of Geographic Names (TGN)` by use of the 
  :class:`skosprovider_getty.providers.TGNProvider`.
* The `Union List of Artist Names (ULAN)` by use of the
  :class:`skosprovider_getty.providers.ULANProvider`.

Installation
============

To be able to use this library you need to have a modern version of Python 
installed.

This easiest way to install this library is through pip.

.. code-block:: bash    
    
    $ pip install skosprovider_getty

This will download and install :mod:`skosprovider_getty` and a few libraries it 
depends on. 

Using the providers
===================

A provider provides access to a single thesaurus or conceptscheme. You can 
use the :class:`skosprovider_getty.providers.GettyProvider` directly
by passing it a set of configuration options. Or you can use the more specific
subclasses that come pre-configured with some of the configuration. For most
users, this is the preferred method.

Using AATProvider
-----------------

The :class:`~skosprovider_getty.providers.AATProvider` is a provider for 
the :term:`AAT`. Its use is identical to all other SKOSProviders, within
the limits described above.

.. literalinclude:: ../../examples/churches.py
   :language: python

Using TGNProvider
-----------------

The :class:`~skosprovider_getty.providers.TGNProvider` is a provider for 
the :term:`TGN`. Its use is identical to all other SKOSProviders, within
the limits described above.

.. literalinclude:: ../../examples/flanders.py
   :language: python

Using ULANProvider
------------------

The :class:`~skosprovider_getty.providers.ULANProvider` is a provider for 
the :term:`ULAN`. Its use is identical to all other SKOSProviders, within
the limits described above.

.. literalinclude:: ../../examples/tolkien.py
   :language: python


Finding concepts or collections
-------------------------------

Only looking up a concept or collection by id or uri is supported. Free text
search is temporarily not supported.

See the :meth:`skosprovider_getty.providers.GettyProvider.find` method for
a detailed description of how this works.

.. literalinclude:: ../../examples/find.py
   :language: python

Using expand()
--------------

:meth:`skosprovider_getty.providers.GettyProvider.expand` is temporarily not
supported and always returns `False`. The same goes for
:meth:`~skosprovider_getty.providers.GettyProvider.get_top_concepts`,
:meth:`~skosprovider_getty.providers.GettyProvider.get_top_display` and
:meth:`~skosprovider_getty.providers.GettyProvider.get_children_display`,
which always return an empty list.
