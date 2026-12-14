import json
from pathlib import Path

import pytest
from requests.exceptions import ConnectionError
from skosprovider.exceptions import ProviderUnavailableException
from skosprovider.skos import Collection
from skosprovider.skos import Concept
from skosprovider.skos import ConceptScheme

from skosprovider_getty.utils import do_get_request
from skosprovider_getty.utils import thing_from_json
from skosprovider_getty.utils import uri_to_id

FIXTURES = Path(__file__).parent / 'fixtures'


def load_fixture(name):
    return json.loads((FIXTURES / name).read_text())


class TestThingFromJson:
    def test_concept(self):
        cs = ConceptScheme('http://vocab.getty.edu/aat/')
        thing = thing_from_json(load_fixture('aat_300007466.json'), cs)
        assert isinstance(thing, Concept)
        assert thing.id == '300007466'
        assert thing.uri == 'http://vocab.getty.edu/aat/300007466'
        assert thing.concept_scheme is cs
        assert thing.label('nl').label == 'churches (buildings)'
        assert thing.label().type == 'prefLabel'
        assert thing.label().language == 'und'

    def test_facet_is_collection(self):
        cs = ConceptScheme('http://vocab.getty.edu/aat/')
        thing = thing_from_json(load_fixture('aat_300264092.json'), cs)
        assert isinstance(thing, Collection)
        assert thing.id == '300264092'
        assert thing.label().label == 'Objects Facet'

    def test_place(self):
        cs = ConceptScheme('http://vocab.getty.edu/tgn/')
        thing = thing_from_json(load_fixture('tgn_7018159.json'), cs)
        assert isinstance(thing, Concept)
        assert thing.uri == 'http://vocab.getty.edu/tgn/7018159'
        assert thing.label().label == 'Venezia'

    def test_person(self):
        cs = ConceptScheme('http://vocab.getty.edu/ulan/')
        thing = thing_from_json(load_fixture('ulan_500115588.json'), cs)
        assert isinstance(thing, Concept)
        assert thing.uri == 'http://vocab.getty.edu/ulan/500115588'
        assert thing.label().label == 'Gogh, Vincent van'

    def test_without_classified_as(self):
        cs = ConceptScheme('http://vocab.getty.edu/aat/')
        thing = thing_from_json(
            {'id': 'https://data.getty.edu/vocab/aat/1', '_label': 'x'}, cs
        )
        assert isinstance(thing, Concept)


class TestUtils:
    def test_uri_to_id(self):
        assert uri_to_id('http://example.com/aat/12') == '12'
        assert uri_to_id('http://example.com/aat/12/') == '12'
        assert uri_to_id('just-an-id') == 'just-an-id'

    def test_do_get_request_sets_encoding(self):
        class DummyResponse:
            status_code = 200
            encoding = None

        class DummySession:
            def get(self, *args, **kwargs):
                return DummyResponse()

        r = do_get_request('http://example.com', session=DummySession())
        assert r.encoding == 'utf-8'

    def test_do_get_request_errors(self):
        class FailingSession:
            def get(self, *args, **kwargs):
                raise ConnectionError()

        with pytest.raises(ProviderUnavailableException):
            do_get_request('http://example.com', session=FailingSession())

    def test_do_get_request_500(self):
        class ErrorResponse:
            status_code = 500
            content = b'boom'
            encoding = 'utf-8'

        class ErrorSession:
            def get(self, *args, **kwargs):
                return ErrorResponse()

        with pytest.raises(ProviderUnavailableException):
            do_get_request('http://example.com', session=ErrorSession())
