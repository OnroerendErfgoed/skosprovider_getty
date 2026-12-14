#!/usr/bin/python
"""
This script demonstrates using the TGNProvider to get the concept of
Flanders.

Only a single label (language `und`) is returned: multilingual labels are
temporarily not supported.
"""

from skosprovider_getty.providers import TGNProvider

tgn = TGNProvider(metadata={'id': 'TGN'})

flanders = tgn.get_by_id(7018236)

print(flanders.uri)
print(flanders.label().language + ': ' + flanders.label().label)
