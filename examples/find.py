#!/usr/bin/python
"""
This script demonstrates using the AATProvider to find a concept by id or uri.
Free text search is temporarily not supported.
"""

from skosprovider_getty.providers import AATProvider

aat = AATProvider({'id': 'AAT', 'default_language': 'nl'})

print('Results')
print('------')
for query in ('300007466', 'http://vocab.getty.edu/aat/300007466', 'church'):
    print(query, aat.find({'label': query}))
