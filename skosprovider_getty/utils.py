"""
This module contains utility functions for :mod:`skosprovider_getty`.
"""

import logging

import requests
from requests.exceptions import ConnectionError
from requests.exceptions import Timeout
from skosprovider.exceptions import ProviderUnavailableException
from skosprovider.skos import Collection
from skosprovider.skos import Concept
from skosprovider.skos import Label

log = logging.getLogger(__name__)


def thing_from_json(data, conceptscheme):
    """
    Convert a Getty Linked Art JSON-LD record into a
    :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection`.

    Only the id, uri, conceptscheme and a single label are filled in.

    :param dict data: The parsed JSON of a record (`{vocab}/{id}.json`).
    :param conceptscheme: The :class:`skosprovider.skos.ConceptScheme` the
        record belongs to. Its uri is used to build the uri of the record.
    """
    id = uri_to_id(data['id'])
    kwargs = {
        'uri': f'{conceptscheme.uri}{id}',
        'concept_scheme': conceptscheme,
        'labels': [Label(data['_label'], 'prefLabel', 'und')],
    }
    collection_types = {
        'http://vocab.getty.edu/aat/300386699',  # facets
        'http://vocab.getty.edu/aat/300458867',  # hierarchy names
        'http://vocab.getty.edu/aat/300386700',  # guide terms
    }
    if any(c.get('id') in collection_types for c in data.get('classified_as', [])):
        return Collection(id, **kwargs)
    return Concept(id, **kwargs)


def uri_to_id(uri):
    try:
        return uri.strip('/').rsplit('/', 1)[1]
    except IndexError:
        return uri


def do_get_request(url, session=None, headers=None, params=None):
    if not session:
        session = requests.Session()
    try:
        res = session.get(url, headers=headers, params=params)
    except ConnectionError:
        raise ProviderUnavailableException(
            f'Request could not be executed due to connection issues- Request: {url}'
        )
    except Timeout:  # pragma: no cover
        raise ProviderUnavailableException(
            f'Request could not be executed due to timeout - Request: {url}'
        )
    if res.status_code >= 500:
        raise ProviderUnavailableException(
            f'Request could not be executed due to server issues - Request: {url}. Response: {res.content}.'
        )
    if not res.encoding:
        res.encoding = 'utf-8'
    return res
