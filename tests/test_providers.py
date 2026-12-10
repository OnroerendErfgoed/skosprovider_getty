import json
from pathlib import Path

import pytest
import requests
from skosprovider.skos import Collection
from skosprovider.skos import Concept

from skosprovider_getty.providers import AATProvider
from skosprovider_getty.providers import GettyProvider
from skosprovider_getty.providers import TGNProvider
from skosprovider_getty.providers import ULANProvider

FIXTURES = Path(__file__).parent / 'fixtures'


class DummyResponse:
    def __init__(self, url):
        self.url = url
        name = url.removeprefix('http://vocab.getty.edu/').replace('/', '_')
        self.path = FIXTURES / name
        self.status_code = 200 if self.path.exists() else 404
        self.encoding = 'utf-8'

    def json(self):
        return json.loads(self.path.read_text())


class DummySession:
    """Serves the JSON fixtures in tests/fixtures; anything else is a 404."""

    def __init__(self):
        self.urls = []

    def get(self, url, headers=None, params=None):
        self.urls.append(url)
        return DummyResponse(url)


@pytest.fixture
def session():
    return DummySession()


@pytest.fixture
def aat(session):
    return AATProvider({'id': 'AAT'}, session=session)


class TestConfig:
    def test_set_custom_session(self):
        sess = requests.Session()
        provider = AATProvider({'id': 'AAT'}, session=sess)
        assert provider.session is sess

    def test_allowed_instance_scopes(self):
        provider = AATProvider({'id': 'AAT'})
        assert provider.allowed_instance_scopes == ['single', 'threaded_thread']

    def test_override_instance_scopes(self):
        provider = GettyProvider({'id': 'AAT'}, allowed_instance_scopes=['single'])
        assert provider.allowed_instance_scopes == ['single']

    def test_default_concept_scheme(self, session):
        provider = GettyProvider({'id': 'TGN'}, vocab_id='tgn', session=session)
        assert provider.concept_scheme.uri == 'http://vocab.getty.edu/tgn/'
        assert provider.get_vocabulary_uri() == 'http://vocab.getty.edu/tgn/'
        assert session.urls == []

    @pytest.mark.parametrize(
        'cls, uri, label, alt',
        [
            (
                AATProvider,
                'http://vocab.getty.edu/aat/',
                'Art and Architecture Thesaurus',
                'AAT',
            ),
            (
                TGNProvider,
                'http://vocab.getty.edu/tgn/',
                'Thesaurus of Geographic Names',
                'TGN',
            ),
            (
                ULANProvider,
                'http://vocab.getty.edu/ulan/',
                'Union List of Artist Names',
                'ULAN',
            ),
        ],
    )
    def test_concept_scheme(self, cls, uri, label, alt, session):
        provider = cls({'id': 'X'}, session=session)
        assert provider.concept_scheme.uri == uri
        assert provider.concept_scheme.label('en').label == label
        assert [
            lbl.label for lbl in provider.concept_scheme.labels if lbl.type == 'altLabel'
        ] == [alt]
        assert provider.get_vocabulary_uri() == uri
        assert session.urls == []


class TestGetById:
    def test_concept(self, aat, session):
        concept = aat.get_by_id('300007466')
        assert isinstance(concept, Concept)
        assert concept.id == '300007466'
        assert concept.uri == 'http://vocab.getty.edu/aat/300007466'
        assert concept.concept_scheme is aat.concept_scheme
        assert concept.label('nl').label == 'churches (buildings)'
        assert session.urls == ['http://vocab.getty.edu/aat/300007466.json']

    def test_int_id(self, aat):
        assert aat.get_by_id(300007466).id == '300007466'

    def test_collection(self, aat):
        collection = aat.get_by_id('300264092')
        assert isinstance(collection, Collection)
        assert collection.label().label == 'Objects Facet'

    def test_not_found(self, aat, session):
        assert aat.get_by_id('123') is False
        assert session.urls == ['http://vocab.getty.edu/aat/123.json']

    def test_not_numeric(self, aat, session):
        assert aat.get_by_id('church') is False
        assert aat.get_by_id('../x') is False
        assert session.urls == []

    def test_tgn(self, session):
        place = TGNProvider({'id': 'TGN'}, session=session).get_by_id('7018159')
        assert place.uri == 'http://vocab.getty.edu/tgn/7018159'
        assert place.label().label == 'Venezia'

    def test_ulan(self, session):
        person = ULANProvider({'id': 'ULAN'}, session=session).get_by_id('500115588')
        assert person.uri == 'http://vocab.getty.edu/ulan/500115588'
        assert person.label().label == 'Gogh, Vincent van'


class TestGetByUri:
    def test_own_scheme(self, aat, session):
        concept = aat.get_by_uri('http://vocab.getty.edu/aat/300007466')
        assert concept.id == '300007466'
        assert session.urls == ['http://vocab.getty.edu/aat/300007466.json']

    def test_not_found(self, aat):
        assert aat.get_by_uri('http://vocab.getty.edu/aat/123') is False

    @pytest.mark.parametrize(
        'uri',
        [
            'http://vocab.getty.edu/tgn/7018159',
            'https://id.erfgoed.net/thesauri/erfgoedtypes/1',
            'urn:x-skosprovider:test',
        ],
    )
    def test_foreign_uri(self, aat, session, uri):
        assert aat.get_by_uri(uri) is False
        assert session.urls == []


class TestFind:
    def test_by_id(self, aat):
        assert aat.find({'label': '300007466', 'type': 'all'}) == [
            {
                'id': '300007466',
                'uri': 'http://vocab.getty.edu/aat/300007466',
                'type': 'concept',
                'label': 'churches (buildings)',
            }
        ]

    def test_by_uri(self, aat):
        assert aat.find({'label': ' http://vocab.getty.edu/aat/300264092 '}) == [
            {
                'id': '300264092',
                'uri': 'http://vocab.getty.edu/aat/300264092',
                'type': 'collection',
                'label': 'Objects Facet',
            }
        ]

    def test_foreign_uri(self, aat, session):
        assert aat.find({'label': 'http://vocab.getty.edu/tgn/7018159'}) == []
        assert session.urls == []

    def test_not_found(self, aat):
        assert aat.find({'label': '123'}) == []

    def test_free_text(self, aat, session):
        assert aat.find({'label': 'church'}) == []
        assert aat.find({}) == []
        assert session.urls == []

    def test_type_filter(self, aat):
        assert aat.find({'label': '300007466', 'type': 'collection'}) == []
        assert len(aat.find({'label': '300007466', 'type': 'concept'})) == 1
        assert aat.find({'label': '300264092', 'type': 'concept'}) == []
        assert len(aat.find({'label': '300264092', 'type': 'collection'})) == 1

    def test_collection_and_matches(self, aat, session):
        assert aat.find({'label': '300007466', 'collection': {'id': '300264092'}}) == []
        assert aat.find({'matches': {'uri': 'http://example.com/1'}}) == []
        assert session.urls == []

    def test_wrong_type(self, aat):
        with pytest.raises(ValueError):
            aat.find({'type': 'collectie'})

    def test_no_collection_id(self, aat):
        with pytest.raises(ValueError):
            aat.find({'collection': {'depth': 'all'}})

    def test_wrong_collection_depth(self, aat):
        with pytest.raises(ValueError):
            aat.find({'collection': {'id': '1', 'depth': 'wrong'}})

    def test_matches_no_uri(self, aat):
        with pytest.raises(ValueError):
            aat.find({'matches': {'type': 'close'}})


class TestUnsupported:
    def test_unsupported(self, aat, session):
        assert aat.get_top_concepts() == []
        assert aat.get_top_display() == []
        assert aat.get_children_display('300264092') == []
        assert aat.expand('300007466') is False
        with pytest.warns(UserWarning):
            assert aat.get_all() is False
        assert session.urls == []
