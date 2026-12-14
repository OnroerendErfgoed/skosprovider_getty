#!/usr/bin/python
"""
This script demonstrates using the ULANProvider to get the concept of
J.R.R. Tolkien.

Only a single label (language `und`) is returned: multilingual labels are
temporarily not supported.
"""

from skosprovider_getty.providers import ULANProvider

ulan = ULANProvider(metadata={'id': 'ULAN'})

tolkien = ulan.get_by_id(500112201)

print(tolkien.uri)
print(tolkien.label().language + ': ' + tolkien.label().label)
