from __future__ import absolute_import
import os

###########################################
# Easy environment variable access

def getEachEnviron(keynames, require=True):
    """ Load each variable from os.environ[] into a new dictionary.

    Returns the new dictionary.

    If require is True, raises KeyError when a name is not found.
    Else, adds the key to the dictionary, with a value of None
    """
    envs = {}
    for keyname in keynames:
        value = os.getenv(keyname, default=None)
        if value == None and require:
            raise KeyError("No environment variable '{keyname}' was set".format(keyname=keyname) )
        envs[keyname] = value

    return envs

