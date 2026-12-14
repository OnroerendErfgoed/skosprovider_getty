"""
This module contains classes that implement
:class:`skosprovider.providers.VocabularyProvider` against the LOD version of
the Getty Vocabularies (AAT, TGN and ULAN).

.. note::
    Getty replaced its SKOS/GVP data with Linked Art. This provider only
    supports looking up a single concept or collection by id or uri. Free
    text search, hierarchies, notes, relations and matches are temporarily
    not supported.
"""

import logging
import warnings

import requests
from skosprovider.providers import VocabularyProvider
from skosprovider.skos import ConceptScheme
from skosprovider.skos import Label

from skosprovider_getty.utils import do_get_request
from skosprovider_getty.utils import thing_from_json
from skosprovider_getty.utils import uri_to_id

log = logging.getLogger(__name__)


class GettyProvider(VocabularyProvider):
    """A provider that can work with the Getty Linked Art JSON of
    http://vocab.getty.edu/

    """

    def __init__(self, metadata, **kwargs):
        """Constructor of the :class:`skosprovider_getty.providers.GettyProvider`

        :param (dict) metadata: metadata of the provider
        :param kwargs: arguments defining the provider.
            * Typical arguments are  `base_url`, `vocab_id` and `url`.
                The `url` is a composition of the `base_url` and `vocab_id`
            * You can also pass a custom requests session with the session keyword.
            * The :class:`skosprovider_getty.providers.AATProvider`
                is the default :class:`skosprovider_getty.providers.GettyProvider`
        """
        if 'default_language' not in metadata:
            metadata['default_language'] = 'en'
        if 'subject' not in metadata:
            metadata['subject'] = []
        self.base_url = kwargs.get('base_url', 'http://vocab.getty.edu/')
        self.vocab_id = kwargs.get('vocab_id', 'aat')
        self.url = kwargs.get('url', self.base_url + self.vocab_id)
        if 'uri' not in metadata:
            metadata['uri'] = self.url + '/'
        self.metadata = metadata
        self.session = kwargs.get('session', requests.Session())
        self.allowed_instance_scopes = kwargs.get(
            'allowed_instance_scopes', ['single', 'threaded_thread']
        )
        self.concept_scheme = kwargs.get(
            'concept_scheme', ConceptScheme(uri=metadata['uri'])
        )

    def _get_language(self, **kwargs):
        if 'language' in kwargs:
            return kwargs['language']
        return self.metadata['default_language']

    def get_by_id(self, id, change_notes=False):
        """Get a :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection` by id

        Only the id, uri, concept_scheme and one label are filled in.

        :param (str) id: integer id of the :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection`
        :param change_notes: Ignored: change notes are temporarily not supported.
        :return: corresponding :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection`.
            Returns False if the id is not numeric or does not exist.
        """
        id = str(id)
        if not id.isdigit():
            return False
        res = do_get_request(f'{self.url}/{id}.json', self.session)
        if res.status_code == 404:
            log.debug(f'Failed to retrieve data for {self.url}/{id}.json')
            return False
        return thing_from_json(res.json(), self.concept_scheme)

    def get_by_uri(self, uri, change_notes=False):
        """Get a :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection` by uri

        :param (str) uri: string uri of the :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection`
        :param change_notes: Ignored: change notes are temporarily not supported.
        :return: corresponding :class:`skosprovider.skos.Concept` or :class:`skosprovider.skos.Collection`.
            Returns False if the uri does not belong to this provider or does not exist.
        """
        if not uri.startswith(self.concept_scheme.uri):
            return False
        return self.get_by_id(uri_to_id(uri), change_notes)

    def find(self, query, **kwargs):
        """Find a concept or collection by id or uri.

        Free text search is temporarily not supported: Getty no longer offers
        an index for it. The `label` key of the query is interpreted as an id or a uri
        of this conceptscheme. Anything else returns an empty list.

        .. code-block:: python

            provider.find({'label': '300007466'})
            provider.find({'label': 'http://vocab.getty.edu/aat/300007466'})

        :param query: A dict that can be used to express a query. The following
            keys are permitted:

            * `label`: An id or uri of a concept or collection.
            * `type`: Limit the search to certain SKOS elements. If not \
                present `all` is assumed: `concept`, `collection` or `all`.
            * `collection`: Validated, but temporarily not supported: returns an empty list.
            * `matches`: Validated, but temporarily not supported: returns an empty list.

        :returns: A :class:`list` with at most one dict with the keys
            `id`, `uri`, `type` and `label`.
        """
        type_c = query.get('type', 'all')
        if type_c not in ('all', 'concept', 'collection'):
            raise ValueError(
                "type: only the following values are allowed: 'all', 'concept', 'collection'"
            )
        if 'collection' in query:
            coll = query['collection']
            if 'id' not in coll:
                raise ValueError(
                    "collection: 'id' is required key if a collection-dictionary is given"
                )
            if coll.get('depth', 'members') not in ('members', 'all'):
                raise ValueError(
                    "collection - 'depth': only the following values are allowed: 'members', 'all'"
                )
            return []
        if 'matches' in query:
            if not query['matches'].get('uri', None):
                raise ValueError('Please provide a URI to match with.')
            return []

        label = query.get('label', '').strip()
        if label.startswith(self.concept_scheme.uri):
            thing = self.get_by_uri(label)
        else:
            thing = self.get_by_id(label)
        if not thing or type_c not in ('all', thing.type):
            return []
        return [
            {
                'id': thing.id,
                'uri': thing.uri,
                'type': thing.type,
                'label': thing.label(self._get_language(**kwargs)).label,
            }
        ]

    def get_all(self, **kwargs):
        """
        Not supported: This provider does not support this. The amount of results is too large
        """
        warnings.warn(
            'This provider does not support this. The amount of results is too large',
            UserWarning,
        )
        return False

    def get_top_concepts(self, **kwargs):
        """Temporarily not supported: always returns an empty list."""
        return []

    def get_top_display(self, **kwargs):
        """Temporarily not supported: always returns an empty list."""
        return []

    def get_children_display(self, id, **kwargs):
        """Temporarily not supported: always returns an empty list."""
        return []

    def expand(self, id):
        """Temporarily not supported: always returns False."""
        return False


class AATProvider(GettyProvider):
    """The Art & Architecture Thesaurus Provider
    A provider that can work with the GETTY AAT data of
    http://vocab.getty.edu/aat
    """

    def __init__(self, metadata, **kwargs):
        """Inherit functions of the getty provider using url http://vocab.getty.edu/aat"""
        GettyProvider.__init__(
            self,
            metadata,
            base_url='http://vocab.getty.edu/',
            vocab_id='aat',
            concept_scheme=ConceptScheme(
                uri='http://vocab.getty.edu/aat/',
                labels=[
                    Label('Art and Architecture Thesaurus', 'prefLabel', 'en'),
                    Label('AAT', 'altLabel', 'en'),
                ],
            ),
            **kwargs,
        )


class TGNProvider(GettyProvider):
    """The Getty Thesaurus of Geographic Names
    A provider that can work with the GETTY TGN data of
    http://vocab.getty.edu/tgn
    """

    def __init__(self, metadata, **kwargs):
        """Inherit functions of the getty provider using url http://vocab.getty.edu/tgn"""
        GettyProvider.__init__(
            self,
            metadata,
            base_url='http://vocab.getty.edu/',
            vocab_id='tgn',
            concept_scheme=ConceptScheme(
                uri='http://vocab.getty.edu/tgn/',
                labels=[
                    Label('Thesaurus of Geographic Names', 'prefLabel', 'en'),
                    Label('TGN', 'altLabel', 'en'),
                ],
            ),
            **kwargs,
        )


class ULANProvider(GettyProvider):
    """Union List of Artist Names

    A provider that can work with the GETTY ULAN data of
    http://vocab.getty.edu/ulan
    """

    def __init__(self, metadata, **kwargs):
        """Inherit functions of the getty provider using url http://vocab.getty.edu/ulan"""
        GettyProvider.__init__(
            self,
            metadata,
            base_url='http://vocab.getty.edu/',
            vocab_id='ulan',
            concept_scheme=ConceptScheme(
                uri='http://vocab.getty.edu/ulan/',
                labels=[
                    Label('Union List of Artist Names', 'prefLabel', 'en'),
                    Label('ULAN', 'altLabel', 'en'),
                ],
            ),
            **kwargs,
        )
