#!/usr/bin/python
"""
This script demonstrates using the AATProvider to get the concept of
Churches.

Only a single label (language `und`) is returned: multilingual labels are
temporarily not supported.
"""

from skosprovider_getty.providers import AATProvider

aat = AATProvider(metadata={'id': 'AAT'})

churches = aat.get_by_id('300007466')

print(churches.uri)
print(churches.label().language + ': ' + churches.label().label)
