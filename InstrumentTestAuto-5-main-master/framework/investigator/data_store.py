""" Simple helper for a key-values store

Guarantees that each item stored is a tuple, for consistent dereferencing.
"""

from __future__ import absolute_import
import copy

class DataStore:

    def __init__(self):
        self.__store = {}

    def store(self, name, value=None):
        """ Optionally store a value against a name

        If the value is neither list nor tuple, gets wrapped in a tuple before being stored

        If the value is a list, it is converted to a tuple

        If the value is None or unspecified, does not attempt to assign a value.

        Returns the tuple stored at that name.

        The following will be true

            assert store("one", 1) == (1,)
            assert store("one") == (1,)
            assert store("two", ["a", "b"]) == ("a", "b")

            assert store("three", None), "No such item (value was None, not pre-assigned)"

        @
        """
        if value != None:
            if not isinstance(value, (list,tuple)):
                value = (value,)
            if isinstance(value, list):
                value = tuple(value)

            self.__store[name] = value

        data = self.__store.get(name)

        if data is None:
            raise KeyError("No such stored item under name '{}'".format(name))

        return data


    def get_store_data(self):
        return copy.deepcopy(self.__store)


    def clear_store(self, *names):
        if not names:
            names = list(self.__store.keys())

        for N in names:
            del self.__store[N]